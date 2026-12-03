"""Exercise graph evidence against native CodeGraph and the shared workflow policy."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from time import perf_counter

import jsonschema
import pytest

from test_ecosystem import ROOT, fixture_root, git, invoke, repo

from tools.bootstrap.graph_evidence import CACHE, result_for, retain_baseline, verify
from tools.bootstrap.projects import graph_command
from governance_runner.routing.graph_policy import compile_pipeline, validate_step


TEMPLATES = ROOT / ".github/agents/workflows/pipeline-templates.json"


def compile_for(workflow, kind, **fields):
    return compile_pipeline(json.loads(TEMPLATES.read_text(encoding="utf-8")), f"WORKFLOW-{workflow}",
                            "STANDARD", [], {"kind": kind, **fields})["pipeline"]


def test_graph_policy_orders_first_and_last_and_leaves_runtime_debug_first():
    bug = compile_for("BUG-FIX", "structural", project="service", symbols=["loadConfig"])
    stages = bug["etapas"]
    assert stages[0]["agent"] == "@codegraph-engine"
    assert stages[1]["agent"] == "@debugger"
    gate = next(row for row in stages if row["nome"] == "structural_impact_gate")
    review = next(row for row in stages if row["nome"] == "revisao_codigo")
    assert gate["n"] < review["n"] and gate["graph_requirement"]["mode"] == "structural_delta"
    assert [row["nome"] for row in stages if row["gate"] == "human_explicit"] == ["red_test_caracterizacao"]
    assert compile_for("BUG-FIX", "runtime")["etapas"][0]["agent"] == "@debugger"
    cosmetic = compile_for("BUG-FIX", "cosmetic")
    assert cosmetic["operational_workflow"] == "WORKFLOW-UI-LAYOUT"
    assert any(item["nome"] == "loop_vfl" for item in cosmetic["etapas"])
    assert not any(item.get("graph_requirement") for item in cosmetic["etapas"])
    assert compile_for("BUG-FIX", "structural")["etapas"][0]["agent"] == "@debugger"

    feature = compile_for("FEATURE-DEVELOPMENT", "cross_repo", project="api")
    before_blueprint = next(row for row in feature["etapas"] if row["nome"] == "graph_grounding")
    assert before_blueprint["graph_requirement"]["modes"] == ["architecture_analysis", "cross_repo"]
    assert before_blueprint["n"] < next(row["n"] for row in feature["etapas"] if row["nome"] == "blueprint_tecnico")


@pytest.mark.parametrize("workflow,kind,active", [
    ("REFACTORING", "structural", True), ("TECHNICAL-ANALYSIS", "conceptual", False),
    ("TECHNICAL-ANALYSIS", "structural", True), ("GOVERNANCE-MAINTENANCE", "documentary", False),
    ("GOVERNANCE-MAINTENANCE", "structural", True), ("FRAMEWORK-MIGRATION", "structural", True),
    ("RELEASE-READINESS", "structural", True), ("DEPENDENCY-VULNERABILITY-REMEDIATION", "structural", True),
    ("PROMPT-SYNTHESIS", "conceptual", False), ("PROMPT-SYNTHESIS", "structural", True),
    ("UI-LAYOUT", "cosmetic", False), ("UI-LAYOUT", "structural", True),
])
def test_remaining_workflows_use_proportionate_grounding(workflow, kind, active):
    selectors = {"symbols": ["loadConfig"]} if active else {}
    stages = compile_for(workflow, kind, project="api", **selectors)["etapas"]
    assert any(row.get("graph_requirement") for row in stages) is active
    if workflow == "DEPENDENCY-VULNERABILITY-REMEDIATION":
        assert stages[0]["nome"] == "triagem_vulnerabilidade"


def test_shared_completion_rejects_missing_required_evidence_and_drift():
    pipeline = compile_for("BUG-FIX", "structural", project="api", symbols=["loadConfig"])
    first, second = pipeline["etapas"][:2]
    assert validate_step(ROOT, pipeline, {}, 1, first["agent"], {})["reasonCode"] == "graph_evidence_required"
    assert validate_step(ROOT, pipeline, {}, 2, second["agent"], {})["reasonCode"] == "graph_prerequisite_missing"
    assert validate_step(ROOT, pipeline, {}, 1, first["agent"], {"graph_evidence_ref": "bad"},
                         verify=lambda *_: "graph_evidence_stale")["reasonCode"] == "graph_evidence_stale"


@pytest.mark.parametrize("target", [{}, {"symbols": ["getOrder"]}, {"target_files": ["src/orders.ts"]},
                                     {"target_modules": ["orders"]}, {"endpoints": ["GET /orders"]}])
def test_fast_bug_grounding_preserves_non_symbol_targets(target):
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    result = compile_pipeline(templates, "WORKFLOW-BUG-FIX", "FAST", [],
                              {"kind": "structural", "project": "api", **target})
    first = result["pipeline"]["etapas"][0]
    assert first["agent"] == "@codegraph-engine"
    assert first["graph_requirement"]["level"] == "required"
    assert first["graph_requirement"]["mode"] == ("context_grounding" if "symbols" in target else "architecture_analysis")
    assert all(first["graph_requirement"][key] == value for key, value in target.items())


def test_technical_analysis_fast_can_end_at_graph_when_only_facts_are_requested():
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    scope = {"kind": "local", "project": "api", "target_modules": ["orders"]}
    result = compile_pipeline(templates, "WORKFLOW-TECHNICAL-ANALYSIS", "FAST", [], scope)
    assert [stage["agent"] for stage in result["pipeline"]["etapas"]] == ["@codegraph-engine", "@arch-advisor"]
    factual = compile_pipeline(templates, "WORKFLOW-TECHNICAL-ANALYSIS", "FAST", [], scope | {"facts_only": True})
    assert [stage["agent"] for stage in factual["pipeline"]["etapas"]] == ["@codegraph-engine"]


def test_cross_repo_requires_both_modes():
    pipeline = compile_for("BUG-FIX", "cross_repo", project="api", symbols=["getOrder"])
    stage = pipeline["etapas"][0]
    calls = []

    def verify_claim(root, claim, requirement):
        calls.append(requirement["mode"])
        return "allowed" if claim == requirement["mode"] else "graph_evidence_scope_mismatch"

    def validate(claim):
        return validate_step(ROOT, pipeline, {}, 1, stage["agent"], {"graph_evidence": claim}, verify=verify_claim)

    assert validate("context_grounding")["reasonCode"] == "graph_evidence_required"
    assert validate(["context_grounding", "cross_repo"])["reasonCode"] == "allowed"
    assert calls == ["context_grounding", "cross_repo"]


def test_cross_repo_only_verifies_participants_of_the_selected_endpoint(monkeypatch):
    from tools.bootstrap import __main__, graph_evidence

    revisions = {"frontend": {"commit_sha": "a"}, "api": {"commit_sha": "b"}}
    edge = {"id": "orders", "protocol": "http", "consumer": {"project": "frontend"},
            "provider": {"project": "api"}, "route": "/orders", "method": "GET",
            "status": "observed", "approval": "pending",
            "evidence": [{"project": "frontend", "revision": "a"}, {"project": "api", "revision": "b"}]}
    state = {"projects": {name: {} for name in ("frontend", "api", "unrelated")}, "catalog_key": "resolved",
             "catalog": {"integrations": [edge, edge | {"provider": {"project": "unrelated"}, "route": "/other"}]}}
    monkeypatch.setattr(__main__, "catalog_key", lambda *_: "resolved")
    monkeypatch.setattr(graph_evidence, "snapshot_state", lambda root, name, roots: (revisions[name], None))
    facts, peers = graph_evidence.cross_repo(ROOT, "frontend", state, (), ["GET /orders"])
    assert [fact["id"] for fact in facts] == ["orders"]
    assert peers == {"frontend": "a", "api": "b"}


def test_scope_normalization_preserves_target_and_expands_verified_impact():
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    bug = compile_pipeline(templates, "WORKFLOW-BUG-FIX", "FAST", [],
                           {"kind": "unknown", "project": "api"})["pipeline"]
    assert bug["etapas"][0]["agent"] == "@codegraph-engine"
    assert compile_for("BUG-FIX", "runtime", project="api")["etapas"][0]["agent"] == "@debugger"
    for kind, workflow, file in [
        ("documentary", "GOVERNANCE-MAINTENANCE", "README.md"),
        ("cosmetic", "UI-LAYOUT", "button.component.scss"),
    ]:
        stages = compile_for(workflow, kind, project="api", target_files=[file])["etapas"]
        assert not any(stage.get("graph_requirement") for stage in stages)
    impacted = compile_pipeline(templates, "WORKFLOW-BUG-FIX", "FAST", ["HIGH_BLAST_RADIUS"],
                                {"kind": "local", "project": "api"})["pipeline"]
    assert any(stage.get("graph_requirement", {}).get("mode") == "structural_delta"
               for stage in impacted["etapas"])


def test_inconclusive_attempt_unlocks_only_readonly_rca():
    pipeline = compile_for("BUG-FIX", "structural", project="api", symbols=["unresolved"])
    first, debugger, planning = pipeline["etapas"][:3]
    claim = {"status": "partial"}

    def verify_attempt(root, evidence, requirement):
        assert requirement["allow_inconclusive"]
        return "graph_attempt_verified"

    attempt = validate_step(ROOT, pipeline, {}, first["n"], first["agent"], {"graph_evidence": claim},
                            verify=verify_attempt, completed={})
    assert attempt == {"reasonCode": "allowed", "claim": claim, "inconclusive": True}
    completed = {first["step_id"]: attempt}
    receipts = {first["step_id"]: claim}
    assert validate_step(ROOT, pipeline, receipts, debugger["n"], debugger["agent"], {},
                         completed=completed)["reasonCode"] == "allowed"
    completed[debugger["step_id"]] = {}
    assert validate_step(ROOT, pipeline, receipts, planning["n"], planning["agent"], {},
                         completed=completed)["reasonCode"] == "graph_evidence_inconclusive"


def test_completed_grounding_is_historical_at_first_mutation_receipt():
    pipeline = compile_for("BUG-FIX", "structural", project="api")
    first = pipeline["etapas"][0]
    mutation = next(item for item in pipeline["etapas"] if item.get("mutates"))
    steps = [first, {**mutation, "n": 2}]
    historical = {first["step_id"]: {"claim": "accepted before red test"}}
    verdict = validate_step(
        ROOT, {"etapas": steps}, {first["step_id"]: "accepted before red test"}, 2, mutation["agent"], {},
        verify=lambda *_: "graph_evidence_stale", completed=historical,
    )
    assert verdict["reasonCode"] == "allowed"


def test_verified_impact_cannot_disappear_after_workflow_lock():
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    scope = {"kind": "local", "project": "api", "allowed_files": ["src/**"], "baseline": "a" * 40,
             "plan_ref": "docs/plans/implementation/scope.md"}
    started = compile_pipeline(templates, "WORKFLOW-BUG-FIX", "STANDARD", ["PUBLIC_CONTRACT_BREAK"], scope)
    locked = compile_pipeline(templates, "WORKFLOW-BUG-FIX", "STANDARD", [], scope,
                              previous_scope=started["normalized_scope"], previous_pipeline=started["pipeline"],
                              locked=True, workflow_trace_id="locked-risk")
    assert locked["pipeline"]["verified_impacts"] == ["PUBLIC_CONTRACT_BREAK"]
    delta = next(item["graph_requirement"] for item in locked["pipeline"]["etapas"]
                 if item.get("graph_requirement", {}).get("mode") == "structural_delta")
    assert delta["plan_ref"] == scope["plan_ref"] and delta["workflow_trace_id"] == "locked-risk"


def test_migration_interleaves_grounding_and_delta_for_each_named_batch():
    stages = compile_for("FRAMEWORK-MIGRATION", "structural", project="api",
                         migration_batches=[{"id": "base", "target_files": ["src/base.ts"]},
                                            {"id": "api", "target_files": ["src/api.ts"]}])["etapas"]
    ids = [item["step_id"] for item in stages]
    ordered = ["blast_radius_lote.base", "reescrita_codemod.base", "validacao_incremental_lote.base",
               "blast_radius_lote.api", "reescrita_codemod.api", "validacao_incremental_lote.api",
               "structural_impact_gate", "auditoria_reversa"]
    assert sorted(ordered, key=ids.index) == ordered
    requirements = {item["step_id"]: item.get("graph_requirement", {}) for item in stages}
    assert requirements["blast_radius_lote.api"]["target_files"] == ["src/api.ts"]
    assert requirements["validacao_incremental_lote.api"]["mode"] == "migration_validation"


def verify_native_receipt_via_mcp(root, published_evidence):
    node = shutil.which("node")
    if node is None:
        return
    # Start the real stdio server with the fixture's published project and the same files shipped in the bundle.
    modules = [
        "tools/headless-governance-runner/src/governance_runner/execution_profile.py",
        "tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py",
        ".github/agents/workflows/pipeline-templates.json",
        *[file.relative_to(ROOT).as_posix() for file in (ROOT / "tools/bootstrap").glob("*.py")],
        *[f"deploy/local-chat-gateway/src/local_chat_gateway/{file}" for file in
          ("__init__.py", "knowledge_refresh.py", "project_overlay.py", "projects_catalog.py")],
    ]
    for name in modules:
        destination = root / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, destination)
    trace = "native-mcp"
    evidence = {"mutates": False, "scope_verified": True, "high_confidence": True, "impacts": []}
    scope = {"kind": "local", "project": "api", "facts_only": True, "target_files": ["main.ts"]}
    receipt = {
        "receipt_id": "native", "n": 1, "agent": "@codegraph-engine", "banner_ref": "codegraph-engine",
        "handoff_seq": 1, "artefato": "N/A", "plan_ref": "N/A", "gate_resolucao": "none",
        "verdict_from_agent": "graph complete", "status": "done",
        "step_delta": {"mode": "readonly_analysis", "graph_evidence": published_evidence,
                       "notes_for_next_step": "Perfil: FAST | Risco: LOW | Status: CONFIRMED",
                       "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []}},
    }
    text = 'Agente Ativo: codegraph-engine\n\n' + '```yaml\n' + "receipt: " + json.dumps(receipt) + '\n```'
    calls = [
        ("assess_execution_profile", {"trace": trace, "workflow": "WORKFLOW-TECHNICAL-ANALYSIS",
                                      "evidence": evidence, "structural": scope}),
        ("validate_step_receipt", {"trace": trace, "n": 1, "agent": "@codegraph-engine",
                                   "handoff_seq": 1, "text": text}),
    ]
    requests = [{"jsonrpc": "2.0", "id": i, "method": "tools/call",
                 "params": {"name": name, "arguments": arguments}}
                for i, (name, arguments) in enumerate(calls, 1)]
    process = subprocess.run([node, str(root / "tools/hooks/receipt_mcp.js")], cwd=root,
                             input="\n".join(map(json.dumps, requests)) + "\n", text=True, encoding="utf-8",
                             env=os.environ | {"DAC_PYTHON": sys.executable}, capture_output=True, timeout=65, check=True)
    assessment, verdict = [json.loads(json.loads(line)["result"]["content"][0]["text"])
                           for line in process.stdout.splitlines()]
    assert assessment["pipeline"]["etapas"][0]["agent"] == "@codegraph-engine"
    assert verdict["canAdvance"] is True, verdict


@pytest.mark.skipif(not graph_command(), reason="native CodeGraph unavailable")
def test_native_evidence_tracks_baseline_consent_and_dirty_tree(tmp_path, capsys):
    root = fixture_root(tmp_path)
    files = {"main.ts": "export function add(a: number) { return a + 1; }\n"
                        "export function run() { return add(2); }\n"}
    project = repo(tmp_path / "project", files)
    scope = ("--allow-root", str(tmp_path))
    command = ("add", *scope, "--id", "api", "--path", str(project))
    proposal = invoke(root, capsys, *command)
    token = proposal["pending_actions"][0]["approval_token"]
    ready = invoke(root, capsys, *command, "--confirmed", "--approval-token", token)
    assert ready["projects"]["graphs_ready"] == 1
    roots = (tmp_path,)
    first = result_for(root, "api", "index_health", (), roots=roots)
    assert first["status"] == "complete", first
    assert not (root / CACHE).exists()
    schema = json.loads((ROOT / ".github/schemas/graph-evidence.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(first, schema)
    start = perf_counter()
    stored = result_for(root, "api", "context_grounding", ["add"], persist=True, roots=roots)
    cold = perf_counter() - start
    assert stored["status"] == "complete", stored
    assert stored["evidence_ref"].startswith(CACHE.as_posix())
    expect = {"project": "api", "mode": "context_grounding", "symbols": ["add"]}
    assert verify(root, stored["evidence_ref"], expect) == "allowed"
    start = perf_counter()
    warm = result_for(root, "api", "context_grounding", ["add"], roots=roots)
    elapsed = perf_counter() - start
    assert warm["cache_hit"] and warm["evidence_id"] == stored["evidence_id"]
    with capsys.disabled():
        print(f"graph evidence native_ms={cold * 1000:.0f} cached_ms={elapsed * 1000:.0f}")
    assert verify(root, warm, {**expect, "project": "other"}) == "graph_evidence_scope_mismatch"
    assert verify(root, warm, {**expect, "symbols": ["missing"]}) == "graph_evidence_scope_mismatch"
    missing = result_for(root, "api", "context_grounding", ["missing"], roots=roots)
    assert missing["status"] == "partial" and missing["facts"] is None
    assert verify(root, missing, {**expect, "symbols": ["missing"], "allow_inconclusive": True}) == "graph_attempt_verified"
    for mode, symbols in (("call_chain", ["add"]), ("impact_analysis", ["add"]),
                          ("architecture_analysis", []), ("cross_repo", [])):
        other = result_for(root, "api", mode, symbols, roots=roots)
        assert other["status"] == "complete", other
    targeted = result_for(root, "api", "architecture_analysis", (), roots=roots,
                          selectors={"target_files": ["main.ts"]})
    assert targeted["status"] == "complete", targeted
    jsonschema.validate(targeted, schema)
    assert verify(root, targeted, {"project": "api", "mode": "architecture_analysis",
                                   "target_files": ["main.ts"], "replay": True}) == "allowed"
    verify_native_receipt_via_mcp(root, targeted)
    flow = result_for(root, "api", "dataflow", ["add"], roots=roots)
    assert flow["status"] in {"complete", "partial"}, flow

    baseline = first["snapshot"]["commit_sha"]
    trace = "active-test-run"
    plan_ref = "docs/plans/implementation/active-test.md"
    plan = root / plan_ref
    plan.parent.mkdir(parents=True)
    plan.write_text(f"---\nstatus: APPROVED\napproved: true\nplan_ref: {plan_ref}\n---\n", encoding="utf-8")
    assert retain_baseline(root, "api", baseline, trace, plan_ref, roots, consent=True)["pinned"]
    (project / "new.ts").write_text("export const dirty = true;\n", encoding="utf-8")
    dirty = result_for(root, "api", "index_health", (), roots=roots, persist=True)
    assert dirty["status"] == "complete", dirty
    assert dirty["snapshot"]["snapshot_kind"] == "working_tree"
    assert verify(root, warm, expect) == "graph_evidence_stale"
    assert result_for(root, "api", "index_health", (), roots=roots)["cache_hit"]
    (project / "new.ts").write_text("export const dirty = null;\n", encoding="utf-8")
    edited = result_for(root, "api", "index_health", (), roots=roots)
    assert not edited["cache_hit"] and edited["snapshot"]["working_tree_hash"] != dirty["snapshot"]["working_tree_hash"]
    assert verify(root, dirty, {"project": "api", "mode": "index_health"}) == "graph_evidence_stale"
    working_delta = result_for(root, "api", "structural_delta", (), baseline, roots=roots,
                               allowed_files=["new.ts"], workflow_trace_id=trace, plan_ref=plan_ref)
    assert working_delta["status"] == "complete", working_delta
    assert working_delta["facts"]["changed_files"] == ["new.ts"]
    (project / "new.ts").unlink()
    (project / "main.ts").write_text(files["main.ts"].replace("add(2)", "sub(2)") +
                                      "export function sub(a: number) { return a - 1; }\n", encoding="utf-8")
    git(project, "add", ".")
    git(project, "commit", "--no-gpg-sign", "-m", "change direct dependency")
    second = invoke(root, capsys, "reconcile", *scope)
    assert second["projects"]["graphs_ready"] == 1
    baseline = first["snapshot"]["commit_sha"]
    proof = result_for(root, "api", "structural_delta", (), baseline, roots=roots, allowed_files=["main.ts"])
    assert proof["status"] == "complete", proof
    assert proof["facts"]["added_dependencies"]
    assert proof["facts"]["changed_files"] == ["main.ts"]
    verified = {"project": "api", "mode": "structural_delta", "baseline": baseline, "allowed_files": ["main.ts"]}
    assert not proof["facts"]["removed_symbols"]
    assert verify(root, proof, {**verified, "replay": True}) == "allowed", proof
    release = result_for(root, "api", "structural_delta", (), baseline, roots=roots, comparison_scope="release")
    assert verify(root, release, {"project": "api", "mode": "structural_delta", "baseline": baseline,
                                  "comparison_scope": "release", "replay": True}) == "allowed"
    migration = result_for(root, "api", "migration_validation", (), baseline, roots=roots,
                           allowed_files=["elsewhere.ts"])
    assert migration["facts"]["out_of_scope_files"] == ["main.ts"]
    assert verify(root, migration, {**verified, "mode": "migration_validation", "allowed_files": ["elsewhere.ts"]}
                  ) == "plan_drift_detected"

    before_cycle = proof["snapshot"]["commit_sha"]
    (project / "a.ts").write_text('import { b } from "./b"; export function a() { return b(); }', encoding="utf-8")
    (project / "b.ts").write_text('import { a } from "./a"; export function b() { return a(); }', encoding="utf-8")
    git(project, "add", ".")
    git(project, "commit", "--no-gpg-sign", "-m", "introduce cycle")
    assert invoke(root, capsys, "reconcile", *scope)["projects"]["graphs_ready"] == 1
    cycle = result_for(root, "api", "structural_delta", (), before_cycle, roots=roots, allowed_files=["*.ts"])
    assert cycle["status"] == "complete", cycle
    assert cycle["facts"]["new_cycles"], cycle
    assert verify(root, cycle, {**verified, "baseline": before_cycle, "allowed_files": ["*.ts"]}) == "plan_drift_detected"
    older = result_for(root, "api", "structural_delta", (), baseline, roots=roots,
                       allowed_files=["*.ts"], workflow_trace_id=trace, plan_ref=plan_ref)
    assert older["status"] == "complete", older
    assert set(older["facts"]["changed_files"]) == {"a.ts", "b.ts", "main.ts"}
    cycle_commit = cycle["snapshot"]["commit_sha"]
    assert retain_baseline(root, "api", cycle_commit, "rename-trace", plan_ref, roots, consent=True)["pinned"]
    git(project, "mv", "a.ts", "moved.ts")
    (project / "b.ts").unlink()
    renamed = result_for(root, "api", "structural_delta", (), cycle_commit, roots=roots,
                         allowed_files=["*.ts"], workflow_trace_id="rename-trace", plan_ref=plan_ref)
    assert renamed["status"] == "complete", renamed
    assert renamed["snapshot"]["snapshot_kind"] == "working_tree"
    assert set(renamed["facts"]["changed_files"]) == {"a.ts", "b.ts", "moved.ts"}
    assert retain_baseline(root, "api", baseline, trace, plan_ref, roots, consent=True, release=True)["released"]
    discarded = result_for(root, "api", "structural_delta", (), baseline, roots=roots,
                           allowed_files=["*.ts"], workflow_trace_id=trace, plan_ref=plan_ref)
    assert discarded["status"] == "partial"
