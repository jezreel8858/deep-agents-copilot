"""Reproducible, payload-free measurements of Governance Receipt over stdio."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import platform
from queue import Empty, Queue
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Event, Lock, Thread
import time

ROOT = Path(__file__).resolve().parents[2]
SERVER = Path("tools/hooks/receipt_mcp.js")
CORPUS = "receipt-stdio-v1"
RSS_PROCESS_API = ContextVar("receipt_benchmark_rss_process_api", default=None)
EVIDENCE = {"mutates": False, "scope_verified": True, "high_confidence": True, "impacts": []}
PROBE = """
const fs = require('node:fs');
const cp = require('node:child_process');
const Module = require('node:module');
const crypto = require('node:crypto');
const stringify = JSON.stringify;
const counters = { hash_ms: 0, serialize_ms: 0 };
const emit = (type, value) => fs.appendFileSync(process.argv[2], stringify([type, value]) + '\\n');
const count = (name, fn) => {
  const start = performance.now();
  try { return fn(); }
  finally { counters[name] += performance.now() - start; }
};
JSON.stringify = (...args) => count('serialize_ms', () => stringify(...args));
const createHash = crypto.createHash;
crypto.createHash = (...args) => {
  const hash = createHash(...args);
  for (const name of ['update', 'digest']) {
    const original = hash[name].bind(hash);
    hash[name] = (...values) => count('hash_ms', () => original(...values));
  }
  return hash;
};
const timed = (type, fn) => {
  const start = performance.now();
  try { return fn(); }
  finally { emit(type, performance.now() - start); }
};
const original = cp.spawnSync;
cp.spawnSync = (...args) => timed('python', () => original(...args));
const load = Module._load;
Module._load = function (name, ...args) {
  const result = load.call(this, name, ...args);
  if (name !== 'node:sqlite') return result;
  return { ...result, DatabaseSync: class extends result.DatabaseSync {
    exec(sql) { return timed('sqlite', () => super.exec(sql)); }
    prepare(sql) {
      const statement = super.prepare(sql);
      const operations = ['get', 'run'];
      for (const method of operations) {
        const delegated = statement[method].bind(statement);
        statement[method] = (...values) => timed('sqlite', () => delegated(...values));
      }
      return statement;
    }
  } };
};
const write = process.stdout.write;
process.stdout.write = function (...args) {
  emit('rss', process.memoryUsage.rss());
  emit('costs', counters);
  counters.hash_ms = counters.serialize_ms = 0;
  return write.apply(this, args);
};
require(process.argv[1]);
"""


def benchmark_record(*, fixture, operation, repetition, sample, elapsed_ms,
                     outcome, request_bytes, response_bytes, spawns=(), sqlite_ms=None, rss=None, costs=None):
    """Build the allowlisted record. Request/response payloads never reach this boundary."""
    return {
        "schema_version": 1, "fixture": fixture, "operation": operation,
        "repetition": repetition, "sample": sample, "elapsed_ms": round(elapsed_ms, 4),
        "outcome": outcome, "request_bytes": request_bytes, "response_bytes": response_bytes,
        "python_spawns": len(spawns) if spawns is not None else None,
        "python_sync_ms": round(sum(spawns), 4) if spawns is not None else None,
        "sqlite_ms": sqlite_ms, "node_rss_bytes": rss,
        "hash_ms": costs["hash_ms"] if costs else None,
        "serialize_ms": costs["serialize_ms"] if costs else None,
    }


class ProcessTreeSampler:
    """Sample RSS of acknowledged live processes in each RPC window."""

    def __init__(self, pid, process_api):
        self.root = process_api.Process(pid)
        self.process_error = process_api.Error
        self.stop = Event()
        self.guard = Lock()
        self.measurements = []
        self.worker = Thread(target=self._sample, daemon=True)
        self.worker.start()

    def _sample(self):
        while not self.stop.is_set():
            try:
                processes = [self.root, *self.root.children(recursive=True)]
                total = 0
                for process in processes:
                    try:
                        total += process.memory_info().rss
                    except self.process_error:
                        continue
                measured = time.perf_counter_ns()
                if total:
                    with self.guard:
                        self.measurements.append((measured, total))
            except self.process_error:
                pass
            self.stop.wait(0.015)

    def read_window(self, start, end):
        with self.guard:
            values = [rss for when, rss in self.measurements if start <= when <= end]
            self.measurements = [(when, rss) for when, rss in self.measurements if when > end]
        return {"aggregate_rss_bytes": max(values, default=None), "aggregate_rss_samples": len(values)}

    def close(self):
        self.stop.set()
        self.worker.join(timeout=3)


class Stdio:
    def __init__(self, process, probe, records, repetition, timeout, rss_sampler):
        self.process = process
        self.probe = probe
        self.rss_sampler = rss_sampler
        self.records = records
        self.repetition = repetition
        self.timeout = timeout
        self.replies = Queue()
        self.request_id = 0
        self.instrument_offset = 0
        self.notifications = Thread(target=self._read, daemon=True)
        self.notifications.start()

    def _read(self):
        for line in self.process.stdout:
            self.replies.put(line)
        self.replies.put(b"")

    def call(self, fixture, operation, sample, method, params=None, check=None, start=None):
        self.request_id += 1
        request = {"jsonrpc": "2.0", "id": self.request_id, "method": method}
        if params is not None:
            request["params"] = params
        wire = (json.dumps(request, separators=(",", ":")) + "\n").encode()
        start = time.perf_counter_ns() if start is None else start
        reply = b""
        outcome = "ok"
        result = None
        try:
            self.process.stdin.write(wire)
            self.process.stdin.flush()
            reply = self.replies.get(timeout=self.timeout)
            message = json.loads(reply)
            if message.get("id") != self.request_id or "error" in message:
                outcome = "protocol_error"
            else:
                result = message["result"]
                if method == "tools/call":
                    result = json.loads(result["content"][0]["text"])
                if check is not None and not check(result):
                    outcome = "unexpected_result"
        except Empty:
            outcome = "timeout"
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            outcome = "protocol_error"
        end = time.perf_counter_ns()
        elapsed = (end - start) / 1e6
        spawns = sqlite_ms = rss = costs = None
        if self.probe is not None:
            with self.probe.open("rb") as probe:
                probe.seek(self.instrument_offset)
                events = [json.loads(value) for value in probe]
                self.instrument_offset = probe.tell()
            spawns = [value for event, value in events if event == "python"]
            sqlite_ms = round(sum(value for event, value in events if event == "sqlite"), 4)
            rss = max((value for event, value in events if event == "rss"), default=None)
            costs = next((value for event, value in events if event == "costs"), None)
        record = benchmark_record(
            fixture=fixture, operation=operation, repetition=self.repetition, sample=sample,
            elapsed_ms=elapsed, outcome=outcome, request_bytes=len(wire),
            response_bytes=len(reply), spawns=spawns, sqlite_ms=sqlite_ms, rss=rss, costs=costs,
        )
        if self.rss_sampler is not None:
            record.update(self.rss_sampler.read_window(start, end))
        self.records.append(record)
        if outcome != "ok":
            raise RuntimeError(f"{fixture}/{operation}: {outcome}")
        return result

    def tool(self, fixture, operation, sample, name, arguments, check):
        return self.call(fixture, operation, sample, "tools/call",
                         {"name": name, "arguments": arguments}, check=check)


@contextmanager
def run_server(node, root, records, repetition, timeout, instrument, *, shared=None, fixture_register=False):
    with TemporaryDirectory(prefix="dac-receipt-bench-") as directory:
        isolated = Path(directory)
        shared = shared or isolated
        probe = isolated / "probe" if instrument else None
        registry = shared / "projects.yaml"
        if fixture_register and not registry.exists():
            for name in ("api", "ui"):
                module = shared / name
                module.mkdir()
                (module / "pyproject.toml").write_text("[tool.pytest.ini_options]\n", encoding="utf-8")
                (module / "service.py").touch()
            registry.write_text("projetos:\n  - id: fixture\n    path_externo: "
                                + json.dumps(str(shared)) + "\n", encoding="utf-8")
        server = str(root / SERVER)
        command = [node, server]
        if probe is not None:
            probe.touch()
            command = [node, "-e", PROBE, server, str(probe)]
        env = os.environ | {
            "DAC_PYTHON": sys.executable, "DAC_AUDIT_DIR": str(shared / "audit"),
            "DAC_PROJECTS_FILE": str(registry),
            "DAC_RECEIPT_STATE_DIR": str(shared / "state"),
        }
        start = time.perf_counter_ns()
        with subprocess.Popen(command, cwd=isolated, env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
            api = RSS_PROCESS_API.get()
            sampler = ProcessTreeSampler(process.pid, api) if api is not None else None
            client = Stdio(process, probe, records, repetition, timeout, sampler)
            try:
                client.call("cold", "initialize", repetition, "initialize",
                            {"protocolVersion": "2025-03-26"}, start=start,
                            check=lambda r: r.get("protocolVersion") == "2025-03-26")
                listed = client.call("cold", "tools/list", repetition, "tools/list",
                            check=lambda r: {t["name"] for t in r["tools"]} >= {
                                "assess_execution_profile", "validate_step_receipt"})
                client.assessment_schema = next(t["inputSchema"]["properties"] for t in listed["tools"]
                                                if t["name"] == "assess_execution_profile")
                client.resolution_schema = next(t["inputSchema"]["properties"] for t in listed["tools"]
                                                if t["name"] == "resolve_target_project")
                client.fixture_root = shared
                yield client
            finally:
                if sampler is not None:
                    sampler.close()
                process.stdin.close()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                client.notifications.join(timeout=3)


def benchmark_stdio(node, root, records, *, samples, repetitions, timeout, instrument,
                    lifecycle_version=None):
    for repetition in range(repetitions):
        with run_server(node, root, records, repetition, timeout, instrument) as client:
            for sample in range(samples):
                client.tool("advisory", "assessment", sample, "assess_execution_profile",
                            {"evidence": EVIDENCE}, lambda r: r.get("execution_profile") == "FAST")
                args = {"workflow": "WORKFLOW-PROMPT-SYNTHESIS", "evidence": EVIDENCE,
                        "structural": {"kind": "conceptual"}}
                if lifecycle_version is not None:
                    args["lifecycle_version"] = lifecycle_version
                result = client.tool(
                    "prompt_synthesis", "assessment", sample, "assess_execution_profile", args,
                    lambda r: bool(r.get("trace") and r.get("next_dispatch")),
                )
                query = {"trace": result["trace"], "dispatch_query": True,
                         "expected_pipeline_revision": result["pipeline_revision"]}
                client.tool(
                    "prompt_synthesis", "dispatch_query", sample, "validate_step_receipt", query,
                    lambda r: r.get("can_invoke") is False and bool(r.get("receipt_yaml")),
                )


def _safe_receipt(envelope, *, drift=False):
    template = envelope["receipt_yaml"]
    text = template.replace("<id_emitido_pelo_delegado>", "benchmark-receipt")
    text = text.replace("<valor_exato_do_banner_do_delegado>", "benchmark")
    text = text.replace("<veredito_real_do_delegado>", "done").replace("<done | failed | blocked>", "done")
    if drift:
        text = text.replace("within_allowed_files: true", "within_allowed_files: false")
    step = envelope["next_dispatch"]
    return {"n": step["n"], "agent": step["agent"], "handoff_seq": step["handoff_seq"], "text": text}


LIFECYCLE_FIXTURES = {
    "bug_fast": ("WORKFLOW-BUG-FIX", {**EVIDENCE, "mutates": True, "light_eligible": True}, "unknown"),
    "bug_standard": ("WORKFLOW-BUG-FIX", {**EVIDENCE, "mutates": True}, "unknown"),
    "bug_strict": ("WORKFLOW-BUG-FIX", {**EVIDENCE, "mutates": True, "impacts": ["SECURITY"]}, "unknown"),
    "feature": ("WORKFLOW-FEATURE-DEVELOPMENT", {**EVIDENCE, "mutates": True}, "unknown"),
    "governance": ("WORKFLOW-GOVERNANCE-MAINTENANCE", {**EVIDENCE, "mutates": True}, "documentary"),
    "technical_analysis": ("WORKFLOW-TECHNICAL-ANALYSIS", EVIDENCE, "conceptual"),
}


def _lifecycle_assessment(client, fixture, sample, *, workflow="WORKFLOW-PROMPT-SYNTHESIS",
                          evidence=EVIDENCE, scope=None, prepare_first=False, **extra):
    args = {"workflow": workflow, "evidence": evidence, "structural": scope or {"kind": "conceptual"},
            "lifecycle_version": 1, **extra}
    if prepare_first and "prepare_first" in client.assessment_schema:
        args["prepare_first"] = True
    return client.tool(fixture, "assess", sample, "assess_execution_profile", args,
                       lambda r: bool(r.get("pipeline") and r.get("trace") and r.get("lifecycle_version") == 1))


def _lifecycle_prepare(client, fixture, sample, trace, assessment):
    return client.tool(fixture, "prepare", sample, "validate_step_receipt",
                       {"trace": trace, "prepare_step": True,
                        "expected_state_revision": assessment["state_revision"]},
                       lambda r: bool(r.get("step_attempt_id") and r.get("status") == "prepared"))


def _lifecycle_complete(client, fixture, sample, trace, envelope, *, drift=False):
    args = {"trace": trace, **_safe_receipt(envelope, drift=drift),
            "step_attempt_id": envelope["step_attempt_id"],
            "expected_state_revision": envelope["state_revision"]}
    result = client.tool(fixture, "drift_receipt" if drift else "complete", sample, "validate_step_receipt",
                         args, lambda r: r.get("reasonCode") == ("plan_drift_detected" if drift else "allowed"))
    return result, args


def _technical_sample(client, sample):
    def registered():
        return client.tool("registered_project", "resolve_project", sample, "resolve_target_project",
                           {"id": "fixture"}, lambda r: bool(r.get("project_binding")))["project_binding"]

    bound = registered()
    resolved = _lifecycle_assessment(
        client, "registered_project", sample, workflow="WORKFLOW-TECHNICAL-ANALYSIS",
        scope={"project": "fixture", "kind": "runtime", "source": "binding",
               "target_files": ["api/service.py"]}, **bound,
    )
    trace = resolved["trace"]
    prepared = _lifecycle_prepare(client, "registered_project", sample, trace, resolved)
    stage = prepared["next_dispatch"]
    technical = stage.get("technical_context", {}).get(stage["agent"])
    if technical:
        args = {"id": "fixture", "trace": trace, "step_id": stage["step_id"], "load_required": True,
                "module": "api", "role": stage["agent"].removeprefix("@"), "mode": stage["agent_mode"]}
        if "step_attempt_id" in client.resolution_schema:
            args["step_attempt_id"] = prepared["step_attempt_id"]
        for phase in technical["phases"]:
            client.tool("skill_phases", phase, sample, "resolve_target_project", {**args, "phase": phase},
                        lambda r: r.get("technical_context", {}).get("context_status") == "resolved")

    bound = registered()
    _lifecycle_assessment(
        client, "multi_module_graph_scope", sample, workflow="WORKFLOW-TECHNICAL-ANALYSIS",
        scope={"project": "fixture", "kind": "structural", "source": "binding",
               "target_files": ["api/service.py", "ui/service.py"]}, **bound,
    )


def _concurrent_sample(node, root, records, repetition, timeout, instrument):
    with TemporaryDirectory(prefix="dac-receipt-shared-") as directory:
        shared = Path(directory)
        options = {"repetition": repetition, "timeout": timeout, "instrument": instrument,
                   "shared": shared, "fixture_register": False}
        with run_server(node, root, records, **options) as worker, run_server(node, root, records, **options) as peer:
            one = _lifecycle_assessment(worker, "cross_process", 0)
            two = _lifecycle_assessment(peer, "cross_process", 1)
            with ThreadPoolExecutor(max_workers=2) as executor:
                parallel = list(executor.map(
                    lambda item: _lifecycle_prepare(item[0], "independent_traces", item[1],
                                                    item[2]["trace"], item[2]),
                    [(worker, 0, one), (peer, 1, two)],
                ))
            assert parallel[0]["step_attempt_id"] != parallel[1]["step_attempt_id"]
            third = _lifecycle_assessment(worker, "contended_trace", 0)
            args = {"trace": third["trace"], "prepare_step": True,
                    "expected_state_revision": third["state_revision"]}
            with ThreadPoolExecutor(max_workers=2) as executor:
                contenders = list(executor.map(
                    lambda c: c.tool("contended_trace", "prepare", 0, "validate_step_receipt", args,
                                     lambda r: bool(r.get("step_attempt_id")
                                                    or r.get("reasonCode") == "state_revision_mismatch")),
                    [worker, peer],
                ))
            if sum(bool(r.get("step_attempt_id")) for r in contenders) != 1:
                raise RuntimeError("contended_trace: exactly one reservation expected")
        with run_server(node, root, records, **options) as restarted:
            restarted.tool("restart_active_trace", "query", 0, "validate_step_receipt",
                           {"trace": third["trace"], "dispatch_query": True},
                           lambda r: r.get("status") in ("candidate", "reconciliation_required")
                           and r.get("can_invoke") is False)


def benchmark_lifecycle(node, root, records, *, samples, repetitions, timeout, instrument, core_only=False, replay=True):
    """Exercise equal lifecycle operations; distinguish coverage of assessment from completion."""
    for repetition in range(repetitions):
        with run_server(node, root, records, repetition, timeout, instrument, fixture_register=True) as client:
            for sample in range(0 if replay else -1, samples):
                if replay:
                    client.tool("advisory", "assessment", sample, "assess_execution_profile",
                                {"evidence": EVIDENCE}, lambda r: r.get("execution_profile") == "FAST")
                start = len(records)
                first = _lifecycle_assessment(client, "prompt_lifecycle", sample, prepare_first=not replay)
                trace = first["trace"]
                prepared = first if first.get("step_attempt_id") else _lifecycle_prepare(
                    client, "prompt_lifecycle", sample, trace, first)
                result, original = _lifecycle_complete(client, "prompt_lifecycle", sample, trace, prepared)
                if replay:
                    client.tool("prompt_lifecycle", "replay", sample, "validate_step_receipt", original,
                                lambda r: r.get("replayed") is True and r.get("tracking_status") == "done")
                second = result if result.get("step_attempt_id") else _lifecycle_prepare(
                    client, "prompt_lifecycle", sample, trace, result)
                _lifecycle_complete(client, "prompt_lifecycle", sample, trace, second)
                calls = records[start:]
                records.append({**benchmark_record(
                    fixture="prompt_lifecycle", operation="workflow_total", repetition=repetition,
                    sample=sample, elapsed_ms=sum(row["elapsed_ms"] for row in calls), outcome="ok",
                    request_bytes=sum(row["request_bytes"] for row in calls),
                    response_bytes=sum(row["response_bytes"] for row in calls), spawns=None,
                ), "calls": len(calls)})
                if sample == -1:
                    for row in records[start:]:
                        row["operation"] += "_warmup"

                if core_only:
                    continue
                for fixture, (workflow, evidence, kind) in LIFECYCLE_FIXTURES.items():
                    _lifecycle_assessment(client, fixture, sample, workflow=workflow,
                                          evidence=evidence, scope={"kind": kind})
            # The reviewed implementation reports drift but cannot replan an active attempt;
            # measure the differing outcome as such rather than comparing successful latencies.
            if core_only:
                continue
            _technical_sample(client, 0)
            first = _lifecycle_assessment(client, "drift_replanning", 0)
            trace = first["trace"]
            prepared = _lifecycle_prepare(client, "drift_replanning", 0, trace, first)
            result, _ = _lifecycle_complete(client, "drift_replanning", 0, trace, prepared, drift=True)
            supported = "expected_state_revision" in client.assessment_schema
            arguments = {"trace": trace, "workflow": "WORKFLOW-PROMPT-SYNTHESIS", "evidence": EVIDENCE,
                         "structural": {"kind": "conceptual"}, "lifecycle_version": 1}
            if supported:
                arguments["expected_state_revision"] = result["state_revision"]
            client.tool("drift_replanning", "replan" if supported else "replan_rejected", 0,
                        "assess_execution_profile", arguments,
                        lambda r: bool(r.get("pipeline")) if supported
                        else r.get("pipeline_error") == "step_attempt_active")
        _concurrent_sample(node, root, records, repetition, timeout, instrument)


def benchmark_legacy_transitions(node, root, records, *, samples, repetitions, timeout, instrument, replay=True):
    """Run the same two workflow steps on the original, unversioned public contract."""
    for repetition in range(repetitions):
        with run_server(node, root, records, repetition, timeout, instrument) as client:
            for sample in range(0 if replay else -1, samples):
                if replay:
                    client.tool("advisory", "assessment", sample, "assess_execution_profile",
                                {"evidence": EVIDENCE}, lambda r: r.get("execution_profile") == "FAST")
                start = len(records)
                evaluation = client.tool(
                    "prompt_lifecycle", "assess", sample, "assess_execution_profile",
                    {"workflow": "WORKFLOW-PROMPT-SYNTHESIS", "evidence": EVIDENCE,
                     "structural": {"kind": "conceptual"}},
                    lambda r: bool(r.get("pipeline") and r.get("trace")),
                )
                trace = evaluation["trace"]
                for number in (1, 2):
                    dispatch = client.tool("prompt_lifecycle", "legacy_dispatch_query", sample,
                                           "validate_step_receipt", {"trace": trace, "dispatch_query": True},
                                           lambda r: r.get("next_dispatch", {}).get("n") == number)
                    args = {"trace": trace, **_safe_receipt(dispatch)}
                    client.tool("prompt_lifecycle", "complete", sample, "validate_step_receipt", args,
                                lambda r: r.get("canAdvance") is True)
                    if replay and number == 1:
                        client.tool("prompt_lifecycle", "replay", sample, "validate_step_receipt", args,
                                    lambda r: r.get("replayed") is True)
                calls = records[start:]
                records.append({**benchmark_record(
                    fixture="prompt_lifecycle", operation="workflow_total", repetition=repetition,
                    sample=sample, elapsed_ms=sum(r["elapsed_ms"] for r in calls), outcome="ok",
                    request_bytes=sum(r["request_bytes"] for r in calls),
                    response_bytes=sum(r["response_bytes"] for r in calls), spawns=None,
                ), "calls": len(calls)})
                if sample == -1:
                    for row in records[start:]:
                        row["operation"] += "_warmup"


def benchmark_technical_phases(node, root, records, *, samples, repetitions, timeout, instrument,
                               lifecycle_version=None):
    """Keep the same attempt while its real, synthetic lockfile changes."""
    for repetition in range(repetitions):
        with run_server(node, root, records, repetition, timeout, instrument, fixture_register=True) as client:
            for sample in range(samples):
                bound = client.tool("registered_phases", "resolve_project", sample, "resolve_target_project",
                                    {"id": "fixture"}, lambda r: bool(r.get("project_binding")))["project_binding"]
                arguments = {"workflow": "WORKFLOW-TECHNICAL-ANALYSIS", "evidence": EVIDENCE, **bound,
                             "structural": {"project": "fixture", "kind": "runtime", "source": "binding",
                                            "target_files": ["api/service.py"]}}
                if lifecycle_version is not None:
                    arguments["lifecycle_version"] = lifecycle_version
                resolved = client.tool("registered_phases", "assess", sample, "assess_execution_profile",
                                       arguments, lambda r: bool(r.get("next_dispatch")))
                trace = resolved["trace"]
                envelope = (_lifecycle_prepare(client, "registered_phases", sample, trace, resolved)
                            if lifecycle_version else resolved)
                stage = envelope["next_dispatch"]
                required = stage["technical_context"][stage["agent"]]["phases"]
                request = {"id": "fixture", "trace": trace, "step_id": stage["step_id"], "load_required": True,
                           "module": "api", "role": stage["agent"].removeprefix("@"), "mode": stage["agent_mode"]}
                if lifecycle_version:
                    request["step_attempt_id"] = envelope["step_attempt_id"]

                def phase(name, regime):
                    return client.tool("registered_phases", f"{regime}_{name}", sample, "resolve_target_project",
                                       {**request, "phase": name},
                                       lambda r: r.get("technical_context", {}).get("context_status") == "resolved")

                for name in required:
                    phase(name, "cold")
                primary = stage["technical_context"][stage["agent"]]["phase"]
                previous = phase(primary, "warm")["technical_context"]["technical_context_digest"]
                lockfile = client.fixture_root / "api" / "uv.lock"
                lockfile.write_text(f'version = 1\n[[package]]\nname = "pytest"\nversion = "8.{sample + 1}.0"\n',
                                    encoding="utf-8")
                for name in required:
                    result = phase(name, "invalidated")
                    if name == primary and result["technical_context"]["technical_context_digest"] == previous:
                        raise RuntimeError("registered_phases: lockfile update did not change delivery digest")


def benchmark_receipt_hook(node, root, records, *, samples, repetitions, timeout):
    """Measure the existing stop-hook process against a clean, temporary real repository."""
    script = str(root / "tools/hooks/validate_step_receipt.js")
    with TemporaryDirectory(prefix="dac-receipt-hook-") as directory:
        subprocess.run(["git", "init", "-q", directory], check=True, capture_output=True)
        for repetition in range(repetitions):
            for sample in range(samples):
                trace = f"receipt-bench-{repetition}-{sample}"
                receipt = {
                    "receipt_id": trace, "n": 1, "agent": "@arch-advisor", "banner_ref": "arch-advisor",
                    "handoff_seq": 1, "artefato": "N/A", "plan_ref": "N/A", "gate_resolucao": "none",
                    "verdict_from_agent": "PASS", "status": "done",
                    "step_delta": {"mode": "readonly_analysis",
                                   "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []},
                                   "notes_for_next_step": "Perfil: FAST | Risco: LOW | Status: CONFIRMED"},
                }
                text = 'Agente Ativo: arch-advisor\n```yaml\nreceipt: ' + json.dumps(receipt) + '\n```'
                wire = json.dumps({"cwd": directory, "workflow_trace_id": trace,
                                   "last_assistant_message": text}).encode()
                start = time.perf_counter_ns()
                reply = b""
                outcome = "ok"
                try:
                    process = subprocess.run([node, script], cwd=directory, input=wire,
                                             capture_output=True, timeout=timeout)
                    reply = process.stdout
                    if process.returncode != 0 or json.loads(reply).get("decision") != "approve":
                        outcome = "unexpected_result"
                except subprocess.TimeoutExpired:
                    outcome = "timeout"
                except (OSError, ValueError):
                    outcome = "protocol_error"
                records.append(benchmark_record(
                    fixture="standalone_hook", operation="hook", repetition=repetition, sample=sample,
                    elapsed_ms=(time.perf_counter_ns() - start) / 1e6, outcome=outcome,
                    request_bytes=len(wire), response_bytes=len(reply), spawns=None,
                ))


def benchmark_startup(node, root, records, *, samples, repetitions, timeout, instrument):
    for repetition in range(repetitions):
        for sample in range(samples):
            start = len(records)
            with run_server(node, root, records, repetition, timeout, instrument):
                pass
            for row in records[start:]:
                row["sample"] = sample


def benchmark_assessments(node, root, records, *, samples, repetitions, timeout, instrument,
                          fixture, lifecycle_version=None):
    """Measure one class per process so throughput isn't diluted by other fixtures."""
    expected_profiles = {"advisory": "FAST", "bug_fast": "FAST",
                         "bug_standard": "STANDARD", "bug_strict": "STRICT"}
    for repetition in range(repetitions):
        with run_server(node, root, records, repetition, timeout, instrument) as client:
            arguments = {"evidence": EVIDENCE}
            if fixture != "advisory":
                workflow, evidence, kind = LIFECYCLE_FIXTURES[fixture]
                arguments = {"workflow": workflow, "evidence": evidence, "structural": {"kind": kind}}
                if lifecycle_version is not None:
                    arguments["lifecycle_version"] = lifecycle_version
            expected = expected_profiles.get(fixture)

            def valid(result):
                return (not expected or result.get("execution_profile") == expected) and (
                    fixture == "advisory" or bool(result.get("trace") and result.get("pipeline"))
                )

            client.tool(fixture, "assessment_warmup", 0, "assess_execution_profile", arguments, valid)
            start = time.perf_counter_ns()
            offset = len(records)
            try:
                for sample in range(samples):
                    client.tool(fixture, "assessment", sample, "assess_execution_profile", arguments, valid)
            finally:
                elapsed_ms = (time.perf_counter_ns() - start) / 1e6
                received = records[offset:]
                records.append({**benchmark_record(
                    fixture=fixture, operation="batch_wall", repetition=repetition, sample=0,
                    elapsed_ms=elapsed_ms, outcome="ok" if len(received) == samples
                    and all(row["outcome"] == "ok" for row in received) else "incomplete",
                    request_bytes=sum(row["request_bytes"] for row in received),
                    response_bytes=sum(row["response_bytes"] for row in received), spawns=None,
                ), "calls": len(received)})


def summarize(records):
    groups = {}
    for record in records:
        key = (record["fixture"], record["operation"])
        groups.setdefault(key, []).append(record)
    return [
        {
            "fixture": fixture, "operation": operation, "count": len(rows),
            "outcomes": {outcome: sum(r["outcome"] == outcome for r in rows)
                         for outcome in sorted({r["outcome"] for r in rows})},
            **{f"p{percent}": round(ordered[math.ceil(len(ordered) * percent / 100) - 1], 3)
               for percent in (50, 95, 99)},
            "sqlite_ms": round(sum(r["sqlite_ms"] or 0 for r in rows), 3) if rows[0]["sqlite_ms"] is not None else None,
            "calls": sum(r.get("calls", 1) for r in rows),
            "throughput_per_second": round(1000 * sum(r.get("calls", 1) for r in rows)
                                           / sum(r["elapsed_ms"] for r in rows), 3)
            if operation == "batch_wall" and sum(r["elapsed_ms"] for r in rows) > 0 else None,
            "hash_ms": round(sum(r.get("hash_ms") or 0 for r in rows), 3) if rows[0].get("hash_ms") is not None else None,
            "serialize_ms": round(sum(r.get("serialize_ms") or 0 for r in rows), 3)
            if rows[0].get("serialize_ms") is not None else None,
            "node_rss_max_bytes": max((r["node_rss_bytes"] for r in rows if r["node_rss_bytes"]), default=None),
            "aggregate_rss_max_bytes": max((r["aggregate_rss_bytes"] for r in rows if r.get("aggregate_rss_bytes")), default=None),
            "aggregate_rss_samples": sum(r.get("aggregate_rss_samples", 0) for r in rows),
            "request_bytes": sum(r["request_bytes"] for r in rows),
            "response_bytes": sum(r["response_bytes"] for r in rows),
            "python_spawns": (sum(r["python_spawns"] for r in rows)
                              if rows[0]["python_spawns"] is not None else None),
        }
        for (fixture, operation), rows in sorted(groups.items())
        for ordered in [sorted(r["elapsed_ms"] for r in rows)]
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--timeout", type=float, default=195)
    parser.add_argument("--instrument", action="store_true")
    parser.add_argument("--aggregate-rss", action="store_true", help="sample Node and descendants; requires psutil")
    parser.add_argument("--lifecycle-version", type=int)
    parser.add_argument("--corpus", choices=("stdio", "lifecycle", "transitions", "legacy-transitions",
                                            "startup", "assessments", "technical-phases", "hooks"), default="stdio")
    parser.add_argument("--fixture", choices=("advisory", *LIFECYCLE_FIXTURES), default="advisory")
    parser.add_argument("--ordinary", action="store_true", help="exclude deliberate replay from transition totals")
    args = parser.parse_args()
    if args.aggregate_rss:
        try:
            import psutil
        except ImportError:
            parser.error("--aggregate-rss requires psutil in the benchmark Python environment")
        RSS_PROCESS_API.set(psutil)
    if not (1 <= args.samples <= 120 and 1 <= args.repetitions <= 500 and args.timeout > 0):
        parser.error("invalid sample, repetition or timeout budget")
    root = args.root.resolve()
    output = args.output.resolve()
    if output.is_relative_to(root):
        parser.error("output must be outside the measured checkout")
    if output.exists():
        parser.error("output must be a new directory")
    node = shutil.which("node")
    if not node:
        parser.error("Node.js is not available")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    manifest = {
        "schema_version": 1, "commit": revision, "corpus": CORPUS if args.corpus == "stdio" else f"receipt-{args.corpus}-v1",
        "server_sha256": hashlib.sha256((root / SERVER).read_bytes()).hexdigest(),
        "tracked_diff_sha256": hashlib.sha256(
            subprocess.check_output(["git", "diff", "--binary", "HEAD"], cwd=root)
        ).hexdigest(),
        "os": platform.system(), "release": platform.release(), "architecture": platform.machine(),
        "logical_cpus": os.cpu_count(), "python": platform.python_version(),
        "node": subprocess.check_output([node, "--version"], text=True).strip(),
        "samples": args.samples, "repetitions": args.repetitions, "timeout_s": args.timeout,
        "instrument": args.instrument, "lifecycle_version": args.lifecycle_version,
        "fixture": args.fixture, "ordinary": args.ordinary,
        "aggregate_rss_sample_interval_ms": 15 if args.aggregate_rss else None,
        "started_at": datetime.now(timezone.utc).isoformat(),
    }
    output.mkdir(parents=True)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    records = []
    try:
        if args.corpus == "hooks":
            benchmark_receipt_hook(node, root, records, samples=args.samples, repetitions=args.repetitions, timeout=args.timeout)
        elif args.corpus == "startup":
            benchmark_startup(node, root, records, samples=args.samples, repetitions=args.repetitions,
                              timeout=args.timeout, instrument=args.instrument)
        elif args.corpus == "technical-phases":
            benchmark_technical_phases(node, root, records, samples=args.samples, repetitions=args.repetitions,
                                       timeout=args.timeout, instrument=args.instrument, lifecycle_version=args.lifecycle_version)
        elif args.corpus == "assessments":
            benchmark_assessments(node, root, records, samples=args.samples, repetitions=args.repetitions,
                                  timeout=args.timeout, instrument=args.instrument, fixture=args.fixture,
                                  lifecycle_version=args.lifecycle_version)
        elif args.corpus == "legacy-transitions":
            benchmark_legacy_transitions(node, root, records, samples=args.samples, repetitions=args.repetitions,
                                         timeout=args.timeout, instrument=args.instrument, replay=not args.ordinary)
        elif args.corpus != "stdio":
            benchmark_lifecycle(node, root, records, samples=args.samples, repetitions=args.repetitions,
                                timeout=args.timeout, instrument=args.instrument,
                                core_only=args.corpus == "transitions", replay=not args.ordinary)
        else:
            benchmark_stdio(node, root, records, samples=args.samples, repetitions=args.repetitions,
                            timeout=args.timeout, instrument=args.instrument, lifecycle_version=args.lifecycle_version)
    finally:
        (output / "samples.jsonl").write_text(
            "".join(json.dumps(row) + "\n" for row in records), encoding="utf-8")
        (output / "summary.json").write_text(
            json.dumps(summarize(records), indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
