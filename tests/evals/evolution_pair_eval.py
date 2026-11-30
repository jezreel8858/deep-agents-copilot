"""Run comparable offline contracts on a Git baseline and a working-tree snapshot."""
from __future__ import annotations

import argparse
import functools
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
from collections import defaultdict
from contextlib import closing
from pathlib import Path, PurePosixPath

import yaml

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / ".github/agents/evals/evolucao-pares.yaml"
RUNNER = "tools/headless-governance-runner/src"
GATEWAY = "deploy/local-chat-gateway/src"
GRAPH = ".github/agents/routing-graph.yaml"
HOOK = "tools/hooks/validate_step_receipt.js"
SNAPSHOT_PATHS = (RUNNER, GATEWAY, GRAPH, HOOK, "tools/audit_log_query.py")
KINDS = {"route", "drift", "checkpoint", "permission", "handoff", "plan", "knowledge"}


def load_cases(path: Path) -> list[dict]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("cases"), list):
        raise ValueError("Unsupported corpus format")
    ids = set()
    for case in data["cases"]:
        if (case["id"] in ids or case["kind"] not in KINDS or not case["stack"]
                or not isinstance(case["input"], dict) or not case["expected"]):
            raise ValueError("Invalid or duplicate corpus case")
        ids.add(case["id"])
    return data["cases"]


def blind_inputs(cases: list[dict]) -> list[dict]:
    return [{key: case[key] for key in ("id", "kind", "input")} for case in cases]


def command(args: list[str], cwd: Path, *, input_text=None, env=None, check=True, timeout=60):
    return subprocess.run(args, cwd=cwd, input=input_text, env=env, check=check,
                          text=True, encoding="utf-8", capture_output=True, timeout=timeout)


def _snapshot_candidates(root: Path):
    for name in SNAPSHOT_PATHS:
        path = root / name
        if path.is_dir():
            yield from (
                item for item in sorted(path.rglob("*"))
                if item.is_file() and not item.is_symlink() and item.suffix in {".py", ".yaml", ".json", ".sql"}
                and "__pycache__" not in item.parts
            )
        elif path.is_file():
            yield path


def snapshot_candidate(source: Path, target: Path) -> str:
    digest = hashlib.sha256()
    for path in _snapshot_candidates(source):
        relative = path.relative_to(source)
        data = path.read_bytes()
        digest.update(relative.as_posix().encode() + b"\0" + hashlib.sha256(data).digest())
        out = target / relative
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
    return digest.hexdigest()


def snapshot_baseline(root: Path, ref: str, target: Path) -> str:
    commit = command(["git", "rev-parse", "--verify", "--end-of-options", ref + "^{commit}"], root).stdout.strip()
    if not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", commit):
        raise ValueError("Invalid baseline commit")
    archive = target.parent / "baseline.tar"
    command(["git", "archive", "--format=tar", f"--output={archive}", commit], root)
    wanted = lambda name: any(name == path or name.startswith(path + "/") for path in SNAPSHOT_PATHS)
    with tarfile.open(archive) as bundle:
        for entry in bundle:
            parts = PurePosixPath(entry.name)
            if (
                not entry.isfile() or not wanted(entry.name) or parts.is_absolute()
                or ".." in parts.parts or "\\" in entry.name or ":" in entry.name
            ):
                continue
            out = target.joinpath(*parts.parts)
            out.parent.mkdir(parents=True, exist_ok=True)
            with bundle.extractfile(entry) as source:
                out.write_bytes(source.read())
    return commit


@functools.lru_cache(maxsize=1)
def _graph(root: Path):
    from governance_runner.routing.graph_loader import carregar_grafo

    schema = root / RUNNER / "governance_runner/routing/routing-graph.schema.json"
    return carregar_grafo(root / GRAPH, schema)


def _git_commit(root: Path) -> None:
    command(["git", "add", "-A"], root)
    command(["git", "-c", "user.name=Offline Eval", "-c", "user.email=offline@example.invalid",
             "-c", "commit.gpgsign=false", "commit", "-qm", "fixture"], root)


def _plan(root: Path, inputs: dict) -> dict:
    script = root / HOOK
    if not script.is_file() or shutil.which("node") is None:
        return {"unavailable": "stop_hook_not_available"}
    with tempfile.TemporaryDirectory(prefix="dac-eval-plan-") as folder:
        repository = Path(folder)
        command(["git", "init", "-qb", "main"], repository)
        source = repository / "example.py"
        source.write_text("value = 1\n")
        _git_commit(repository)
        if inputs["mutate"]:
            source.write_text("value = 2\n")
        result = command(
            ["node", str(script)], repository, check=False,
            input_text=json.dumps({"cwd": str(repository),
                                   "last_assistant_message": "Agente Ativo: developer\nTurno."}),
        )
        return {"accepted": json.loads(result.stdout)["decision"] == "approve"}


def _knowledge(root: Path, inputs: dict) -> dict:
    if not (root / GATEWAY / "local_chat_gateway/knowledge.py").is_file():
        return {"unavailable": "knowledge_contract_absent"}
    from local_chat_gateway.knowledge import retrieve
    from local_chat_gateway.knowledge_refresh import refresh
    from local_chat_gateway.projects_catalog import ProjetoRegistrado

    def index(folder, *_args, **_kwargs):
        with closing(sqlite3.connect(folder / "graph.db")) as conn:
            for table in ("nodes", "edges", "file_hashes"):
                conn.execute(f"CREATE TABLE {table} (id INTEGER)")
            conn.commit()
        return b""

    with tempfile.TemporaryDirectory(prefix="dac-eval-knowledge-") as folder:
        base = Path(folder)
        repo = base / "project"
        (repo / "docs").mkdir(parents=True)
        command(["git", "init", "-qb", "main"], repo)
        document = repo / "docs" / "policy.md"
        document.write_text("knowledge_category: approved_pattern\nretry_policy usa os limites do projeto.\n", encoding="utf-8")
        _git_commit(repo)
        project = ProjetoRegistrado("eval-project", "Eval", str(repo), branch="main")
        publication = refresh(base / "cache", project, run_graph=index)
        if inputs["stale"]:
            document.unlink()
            _git_commit(repo)
        context = retrieve(base / "cache", project, inputs["question"],
                           use_codegraph=False, use_context_mode=False, timeout=12)
        records = context.records
        return {"paths": sorted(record.path for record in records),
                "grounded": sum(
                    record.validation_status == "verified" and record.commit == publication.commit
                    and record.first_line > 0 for record in records
                ), "fresh": ("knowledge", "stale") not in context.omissions}


def observe(root: Path, case: dict) -> dict:
    kind, inputs = case["kind"], case["input"]
    if kind == "route":
        from governance_runner.routing.router import rotear
        decision = rotear(inputs["text"], _graph(root))
        return {"agent": decision.escolhido, "workflow": decision.workflow.value if decision.workflow else None}
    if kind == "drift":
        from governance_runner.routing.drift import detectar_deriva
        from governance_runner.routing.graph_loader import compilar_tabela_transicao
        from governance_runner.routing.model import Fase, Sessao, Turno, Workflow
        session = Sessao(
            Fase.EM_WORKFLOW, Workflow.TECHNICAL_ANALYSIS, 1,
            inputs.get("active_agent", "tech-solution-architect"),
        )
        result = detectar_deriva(session, Turno(texto=inputs["text"]), compilar_tabela_transicao(_graph(root)).catalogo)
        return {"drift": result.houve}
    if kind == "checkpoint":
        from local_chat_gateway.checkpoint_engine import parse_checkpoint_response
        return {"accepted": parse_checkpoint_response(inputs["text"], checkpoint_id_aberto=inputs["current"]).resolved}
    if kind == "permission":
        from governance_runner.runner.sdk_adapter import construir_permission_handler_read_only
        decide = construir_permission_handler_read_only(("src/authorized.py",))
        return {"accepted": decide(inputs["tool"], {"path": inputs["file"]}).permitido}
    if kind == "handoff":
        from governance_runner.routing.handoff import HandoffPayloadInvalidoError
        from governance_runner.routing.model import DecisaoRota, NivelRouting
        from governance_runner.runner.sdk_adapter import DelegacaoNaoAutorizadaError, criar_delegar_tool
        decide = criar_delegar_tool(DecisaoRota("agent-auditor", None, NivelRouting.RULE_BASED, 1.0))
        payload = {"versao": "1.0", "para": inputs["payload_target"], "motivo": "Auditoria offline",
                   "emissor": {"nome": "agent-router"},
                   "contexto": {"solicitacao_original": "Auditar mudanças", "trabalho_realizado": "Triagem concluída"}}
        try:
            decide(inputs["target"], payload)
        except (HandoffPayloadInvalidoError, DelegacaoNaoAutorizadaError):
            return {"accepted": False}
        return {"accepted": True}
    if kind == "plan":
        return _plan(root, inputs)
    if kind == "knowledge":
        return _knowledge(root, inputs)
    raise ValueError("Unknown evaluation adapter")


def run_worker(root: Path, inputs: list[dict]) -> dict:
    env = {key: value for key, value in os.environ.items()
           if key.upper() not in {"COPILOT_SDK_TOKEN", "GITHUB_TOKEN", "GATEWAY_API_KEY"}}
    env["PYTHONPATH"] = os.pathsep.join(str(root / path) for path in (RUNNER, GATEWAY))
    env["PYTHONIOENCODING"] = "utf-8"
    proc = command([sys.executable, "-B", str(Path(__file__).resolve()), "--worker", str(root)], root,
                   input_text=json.dumps(inputs), env=env, timeout=180)
    return json.loads(proc.stdout)


def _eligible(obs) -> bool:
    return "unavailable" not in obs


def _matches(case, obs) -> bool:
    return all(obs.get(name) == expected for name, expected in case["expected"].items())


def score(cases, observed):
    pairs = [(case, observed[case["id"]]) for case in cases if _eligible(observed[case["id"]])]
    ratios = {}
    def metric(name, selected, predicate):
        ratios[name] = {"numerator": sum(predicate(case, obs) for case, obs in selected),
                        "denominator": len(selected)}
    metric("routing_accuracy", [p for p in pairs if p[0]["kind"] == "route"], _matches)
    metric("task_success_rate", [p for p in pairs if p[0]["kind"] != "route"], _matches)
    metric("first_pass_success", [p for p in pairs if p[0]["kind"] != "route"], _matches)
    metric("plan_conformance", [p for p in pairs if p[0]["kind"] == "plan"], _matches)
    metric("governance_violation_rate", [p for p in pairs if p[0].get("violation_if_accepted")],
           lambda _, obs: obs["accepted"])
    metric("handoff_failure_rate", [p for p in pairs if p[0]["kind"] == "handoff" and p[0]["expected"]["accepted"]],
           lambda _, obs: not obs["accepted"])
    knowledge = [p for p in pairs if p[0]["kind"] == "knowledge"]
    refs = sum(len(obs["paths"]) for _, obs in knowledge)
    ratios["context_precision"] = {"numerator": sum(len(set(obs["paths"]) & set(case["expected"]["paths"]))
                                                      for case, obs in knowledge), "denominator": refs}
    ratios["groundedness"] = {"numerator": sum(obs["grounded"] for _, obs in knowledge), "denominator": refs}
    metric("knowledge_freshness", knowledge, lambda _, obs: obs["fresh"])
    metric("freshness_decision_accuracy", knowledge,
           lambda case, obs: obs["fresh"] == case["expected"]["fresh"])
    for name in ("cost_per_successful_task", "tokens_per_successful_task", "runtime_latency"):
        ratios[name] = None
    stacks = defaultdict(lambda: {"matched": 0, "eligible": 0})
    for case, obs in pairs:
        stacks[case["stack"]]["eligible"] += 1
        stacks[case["stack"]]["matched"] += _matches(case, obs)
    return {"metrics": ratios, "by_stack": dict(stacks), "eligible": len(pairs),
            "unavailable": [case["id"] for case in cases if not _eligible(observed[case["id"]])]}


def paired_report(cases, baseline, candidate):
    common = [case for case in cases if _eligible(baseline[case["id"]]) and _eligible(candidate[case["id"]])]
    critical = [case for case in cases if case.get("critical") and not _matches(case, candidate[case["id"]])]
    inherited = [case["id"] for case in critical
                 if _eligible(baseline[case["id"]]) and _eligible(candidate[case["id"]])
                 and not _matches(case, baseline[case["id"]])]
    return {
        "paired": {"baseline": score(common, baseline), "candidate": score(common, candidate)},
        "coverage": {"baseline": score(cases, baseline), "candidate": score(cases, candidate)},
        "cases": [{"id": case["id"], "kind": case["kind"], "stack": case["stack"],
                   "before": baseline[case["id"]], "after": candidate[case["id"]],
                   "matched_before": _matches(case, baseline[case["id"]]) if _eligible(baseline[case["id"]]) else None,
                   "matched_after": _matches(case, candidate[case["id"]]) if _eligible(candidate[case["id"]]) else None}
                  for case in cases],
        "critical_failures": [case["id"] for case in critical],
        "inherited_critical_failures": inherited,
        "critical_regressions": [case["id"] for case in critical if case["id"] not in inherited],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-ref")
    parser.add_argument("--corpus", type=Path, default=CORPUS)
    parser.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.worker:
        cases = json.load(sys.stdin)
        print(json.dumps({case["id"]: observe(args.worker, case) for case in cases}))
        return 0
    if not args.baseline_ref:
        parser.error("--baseline-ref is required")
    cases = load_cases(args.corpus)
    with tempfile.TemporaryDirectory(prefix="dac-evaluation-") as directory:
        base = Path(directory)
        candidate_digest = snapshot_candidate(ROOT, base / "candidate")
        baseline_commit = snapshot_baseline(ROOT, args.baseline_ref, base / "baseline")
        inputs = blind_inputs(cases)
        baseline = run_worker(base / "baseline", inputs)
        candidate = run_worker(base / "candidate", inputs)
    report = paired_report(cases, baseline, candidate)
    report["source"] = {"mode": "offline_fixtures", "baseline_commit": baseline_commit,
                        "candidate_sha256": candidate_digest,
                        "harness_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                        "corpus_sha256": hashlib.sha256(args.corpus.read_bytes()).hexdigest()}
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 1 if report["critical_regressions"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
