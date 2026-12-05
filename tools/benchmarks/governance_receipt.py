"""Reproducible, payload-free measurements of Governance Receipt over stdio."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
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
from threading import Thread
import time

ROOT = Path(__file__).resolve().parents[2]
SERVER = Path("tools/hooks/receipt_mcp.js")
CORPUS = "receipt-stdio-v1"
EVIDENCE = {"mutates": False, "scope_verified": True, "high_confidence": True, "impacts": []}
PROBE = """
const fs = require('node:fs');
const cp = require('node:child_process');
const original = cp.spawnSync;
cp.spawnSync = (...args) => {
  const start = performance.now();
  try { return original(...args); }
  finally { fs.appendFileSync(process.argv[2], String(performance.now() - start) + '\\n'); }
};
require(process.argv[1]);
"""


def benchmark_record(*, fixture, operation, repetition, sample, elapsed_ms,
                     outcome, request_bytes, response_bytes, spawns=()):
    """Build the allowlisted record. Request/response payloads never reach this boundary."""
    return {
        "schema_version": 1, "fixture": fixture, "operation": operation,
        "repetition": repetition, "sample": sample, "elapsed_ms": round(elapsed_ms, 4),
        "outcome": outcome, "request_bytes": request_bytes, "response_bytes": response_bytes,
        "python_spawns": len(spawns) if spawns is not None else None,
        "python_sync_ms": round(sum(spawns), 4) if spawns is not None else None,
    }


class Stdio:
    def __init__(self, process, probe, records, repetition, timeout):
        self.process = process
        self.probe = probe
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
        elapsed = (time.perf_counter_ns() - start) / 1e6
        spawns = None
        if self.probe is not None:
            with self.probe.open("rb") as probe:
                probe.seek(self.instrument_offset)
                spawns = [float(value) for value in probe]
                self.instrument_offset = probe.tell()
        self.records.append(benchmark_record(
            fixture=fixture, operation=operation, repetition=self.repetition, sample=sample,
            elapsed_ms=elapsed, outcome=outcome, request_bytes=len(wire),
            response_bytes=len(reply), spawns=spawns,
        ))
        if outcome != "ok":
            raise RuntimeError(f"{fixture}/{operation}: {outcome}")
        return result

    def tool(self, fixture, operation, sample, name, arguments, check):
        return self.call(fixture, operation, sample, "tools/call",
                         {"name": name, "arguments": arguments}, check=check)


@contextmanager
def run_server(node, root, records, repetition, timeout, instrument):
    with TemporaryDirectory(prefix="dac-receipt-bench-") as directory:
        isolated = Path(directory)
        probe = isolated / "probe" if instrument else None
        server = str(root / SERVER)
        command = [node, server]
        if probe is not None:
            probe.touch()
            command = [node, "-e", PROBE, server, str(probe)]
        env = os.environ | {
            "DAC_PYTHON": sys.executable, "DAC_AUDIT_DIR": str(isolated / "audit"),
            "DAC_PROJECTS_FILE": str(isolated / "projects.yaml"),
            "DAC_RECEIPT_STATE_DIR": str(isolated / "state"),
        }
        start = time.perf_counter_ns()
        with subprocess.Popen(command, cwd=isolated, env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
            client = Stdio(process, probe, records, repetition, timeout)
            try:
                client.call("cold", "initialize", repetition, "initialize",
                            {"protocolVersion": "2025-03-26"}, start=start,
                            check=lambda r: r.get("protocolVersion") == "2025-03-26")
                client.call("cold", "tools/list", repetition, "tools/list",
                            check=lambda r: {t["name"] for t in r["tools"]} >= {
                                "assess_execution_profile", "validate_step_receipt"})
                yield client
            finally:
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
    parser.add_argument("--lifecycle-version", type=int)
    args = parser.parse_args()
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
        "schema_version": 1, "commit": revision, "corpus": CORPUS,
        "server_sha256": hashlib.sha256((root / SERVER).read_bytes()).hexdigest(),
        "tracked_diff_sha256": hashlib.sha256(
            subprocess.check_output(["git", "diff", "--binary", "HEAD"], cwd=root)
        ).hexdigest(),
        "os": platform.system(), "release": platform.release(), "architecture": platform.machine(),
        "logical_cpus": os.cpu_count(), "python": platform.python_version(),
        "node": subprocess.check_output([node, "--version"], text=True).strip(),
        "samples": args.samples, "repetitions": args.repetitions, "timeout_s": args.timeout,
        "instrument": args.instrument, "lifecycle_version": args.lifecycle_version,
        "started_at": datetime.now(timezone.utc).isoformat(),
    }
    output.mkdir(parents=True)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    records = []
    try:
        benchmark_stdio(node, root, records, samples=args.samples, repetitions=args.repetitions,
                        timeout=args.timeout, instrument=args.instrument,
                        lifecycle_version=args.lifecycle_version)
    finally:
        (output / "samples.jsonl").write_text(
            "".join(json.dumps(row) + "\n" for row in records), encoding="utf-8")
        (output / "summary.json").write_text(
            json.dumps(summarize(records), indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
