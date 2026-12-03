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
from governance_runner.routing.graph_policy import compile_pipeline, graph_dispatch_context, validate_step
from governance_runner.routing.model import Fase, GraphDispatch, Sessao, Workflow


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
    monkeypatch.setattr(graph_evidence, "published_snapshot", lambda root, name, roots, **_: (revisions[name], None))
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


def test_cross_repo_attempt_requires_verification_of_all_modes_before_rca():
    pipeline = compile_for("BUG-FIX", "cross_repo", project="api", symbols=["unresolved"])
    first, debugger, planning = pipeline["etapas"][:3]
    claims = [{"mode": "context_grounding"}, {"mode": "cross_repo"}]
    attempted = []

    def verify_attempt(root, proof, expected):
        attempted.append(expected["mode"])
        assert proof["mode"] == expected["mode"]
        return "graph_attempt_verified" if proof["mode"] == "cross_repo" else "allowed"

    rejected = validate_step(ROOT, pipeline, {}, first["n"], first["agent"], {"graph_evidence": claims[:1]},
                             verify=verify_attempt, completed={})
    assert rejected["reasonCode"] == "graph_evidence_required"
    accepted = validate_step(ROOT, pipeline, {}, first["n"], first["agent"], {"graph_evidence": claims},
                             verify=verify_attempt, completed={})
    assert attempted == ["context_grounding", "cross_repo"] and accepted["inconclusive"]
    done = {first["step_id"]: accepted}
    receipts = {first["step_id"]: claims}
    assert validate_step(ROOT, pipeline, receipts, debugger["n"], debugger["agent"], {},
                         completed=done)["reasonCode"] == "allowed"
    done[debugger["step_id"]] = {}
    assert validate_step(ROOT, pipeline, receipts, planning["n"], planning["agent"], {},
                         completed=done)["reasonCode"] == "graph_evidence_inconclusive"


def test_federation_checks_live_unbound_identity_against_retained_start(monkeypatch):
    from tools.bootstrap import graph_evidence

    snapshot = {"snapshot_kind": "working_tree"}
    monkeypatch.setattr(graph_evidence, "snapshot_state", lambda *_: (snapshot, ({},)))
    start = {"api": {"head": "api-head", "changes": "clean"},
             "peer": {"head": "peer-head", "changes": "clean"}}
    monkeypatch.setattr(graph_evidence, "cross_repo", lambda *_: ([], dict.fromkeys(start)))
    scope = {"project": "api", "baseline": "a" * 40, "allowed_files": ["a.ts"]}
    evidence = {"schema_version": "1.0", "mode": "structural_delta", "scope": scope, "status": "complete",
                "snapshot": snapshot, "facts": {"new_cycles": []}, "coverage": {"supported": ["delta"]},
                "provenance": {"producer_hash": graph_evidence.producer_hash()}}
    evidence["evidence_id"] = graph_evidence.result_id(evidence)
    expected = {**scope, "mode": "structural_delta", "origin_project": "api",
                "affected_projects": {"api": {}}, "federation_start": start}
    for changed in ({"head": "peer-head", "changes": "local-edit"}, {"head": "advance", "changes": "clean"}):
        monkeypatch.setattr(graph_evidence, "federation_identity", lambda *_, changed=changed: changed)
        assert graph_evidence.verify(ROOT, evidence, expected) == "graph_federated_participant_unbound"
    monkeypatch.setattr(graph_evidence, "cross_repo", lambda *_: ([], {"api": None, "peer": None, "new": None}))
    assert graph_evidence.verify(ROOT, evidence, expected) == "graph_federated_membership_changed"



def test_verification_reuses_one_isolated_index_under_a_shared_budget(monkeypatch, tmp_path):
    from contextlib import ExitStack
    from types import SimpleNamespace

    from tools.bootstrap import graph_evidence

    snapshot = {"snapshot_kind": "working_tree", "repository_id": "repo", "working_tree_hash": "content"}
    publication = SimpleNamespace(current=SimpleNamespace(commit="base"))
    context = ({}, tmp_path, tmp_path / "published.db", publication, [])
    monkeypatch.setattr(graph_evidence, "snapshot_state", lambda *_, **__: (snapshot, context))
    monkeypatch.setattr(graph_evidence, "tracked_changes", lambda *_: [])
    builds = []

    def build(root, original, stage, source, *, seed):
        builds.append(stage)
        assert 0 < graph_evidence.graph_timeout(120) <= 120
        return stage / "graph.db"

    monkeypatch.setattr(graph_evidence, "build_index", build)
    with graph_evidence.verification_budget():
        with ExitStack() as first:
            one = graph_evidence.prepare_worktree(ROOT, "api", (), snapshot, context, first)
        with ExitStack() as second:
            two = graph_evidence.prepare_worktree(ROOT, "api", (), snapshot, context, second)
        assert one[2] == two[2] and len(builds) == 1 and builds[0].exists()
    assert not builds[0].exists()


def test_graph_prompt_persists_only_when_consented():
    content = (ROOT / ".github/agents/codegraph-engine.agent.md").read_text(encoding="utf-8")
    assert "Com consentimento R-009, persista" in content
    assert "DEVE ser persistido via" not in content
    assert "Indexar ou persistir" in content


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


def write_scoped_plan(root, plan_ref, project, trace, baseline, files, workflow="WORKFLOW-BUG-FIX", **extra):
    import yaml

    reference_plan = next((ROOT / "docs/plans/implementation").glob("*graph-first-hardening.md"))
    meta = yaml.safe_load(reference_plan.read_text(encoding="utf-8").split("---", 2)[1])
    meta.update(plan_ref=plan_ref, project=project, workflow_trace_id=trace, baseline=baseline,
                workflow_id=workflow, allowed_files=files, **extra)
    path = root / plan_ref
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\n" + yaml.safe_dump(meta, sort_keys=False) + "---\n", encoding="utf-8")


def test_pin_authorization_binds_plan_semantics_instead_of_document_bytes(tmp_path):
    from tools.bootstrap.graph_evidence import EvidenceUnavailable, plan_binding

    ref = "docs/plans/implementation/semantic-binding.md"
    project = "api"
    trace = "workflow-authorized"
    baseline = "a" * 40
    write_scoped_plan(tmp_path, ref, project, trace, baseline, ["src/**"])
    accepted = plan_binding(tmp_path, ref, project, trace, baseline)
    plan = tmp_path / ref
    text = plan.read_text(encoding="utf-8")
    plan.write_text(text.replace("status: APPROVED", "status: IN_PROGRESS") + "\n# Note\n", encoding="utf-8")
    assert plan_binding(tmp_path, ref, project, trace, baseline) == accepted
    for args in (("alien", trace, baseline), (project, "alien-trace", baseline), (project, trace, "b" * 40)):
        with pytest.raises(EvidenceUnavailable, match="BASELINE_PLAN_SCOPE_INVALID"):
            plan_binding(tmp_path, ref, *args)
    plan.write_text(text.replace("src/**", "tests/**"), encoding="utf-8")
    changed = plan_binding(tmp_path, ref, project, trace, baseline)
    assert changed["plan_scope_sha256"] != accepted["plan_scope_sha256"]


def install_fixture_mcp(root):
    node = shutil.which("node")
    if node is None:
        return
    # Start the real stdio server with the fixture's published project and the same files shipped in the bundle.
    modules = [
        "tools/headless-governance-runner/src/governance_runner/execution_profile.py",
        "tools/plan_lineage_query/schema.py",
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
    return node


def verify_native_receipt_via_mcp(root, published_evidence):
    node = install_fixture_mcp(root)
    if node is None:
        return
    trace = published_evidence["scope"]["workflow_trace_id"]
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


@pytest.mark.parametrize("profile", ["FAST", "STANDARD", "STRICT"])
def test_compiled_workflows_keep_structural_dispatch_across_intermediate_steps(profile):
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    seen = set()
    for workflow in templates["workflows"]:
        trace = f"test-{workflow}"
        result = compile_pipeline(templates, workflow, profile, [],
                                  {"kind": "structural", "project": "api", "target_files": ["main.ts"]},
                                  workflow_trace_id=trace)
        pipeline, completed = result["pipeline"], {}
        for stage in pipeline["etapas"]:
            projected, _ = graph_dispatch_context(pipeline, completed, stage, trace)
            assert projected["step_id"] == stage["step_id"]
            assert projected["gate"] == stage["gate"]
            if projected["structural_context"]["evidence"] and stage["agent"] in {
                "@debugger", "@arch-advisor", "@agent-auditor", "@code-review"
            }:
                seen.add(stage["agent"])
                assert all(item["facts"]["file"] == "main.ts" for item in projected["structural_context"]["evidence"])
            policy = stage.get("graph_requirement")
            receipt = {"agent": stage["agent"]}
            if policy:
                receipt["claim"] = {
                    "evidence_id": f"{stage['n']:064x}", "scope": {"project": "api", "workflow_trace_id": trace},
                    "mode": policy["mode"], "facts": {"file": "main.ts"},
                }
            completed[stage["step_id"]] = receipt
    assert len(templates["workflows"]) == 10
    assert seen == {"@debugger", "@arch-advisor", "@agent-auditor", "@code-review"}


def test_headless_federated_context_survives_replan_and_pages_inline_evidence(tmp_path):
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    scope = {"kind": "cross_repo", "project": "api", "target_files": ["main.ts"]}
    trace = "workflow-federated"
    initial = compile_pipeline(templates, "WORKFLOW-FEATURE-DEVELOPMENT", "STANDARD", [], scope,
                               workflow_trace_id=trace)
    stages = initial["pipeline"]["etapas"]
    producer = next(stage for stage in stages if stage.get("graph_requirement"))
    claims = [
        {"evidence_id": f"{number:064x}", "mode": mode, "status": "complete",
         "scope": {"project": "api", "workflow_trace_id": trace},
         "facts": {"symbol": "CreateOrder", "details": "a" * 9000}}
        for number, mode in enumerate(producer["graph_requirement"]["modes"], 1)
    ]
    completed = {stage["step_id"]: {"agent": stage["agent"]} for stage in stages if stage["n"] < producer["n"]}
    completed[producer["step_id"]] = {"agent": producer["agent"], "claim": claims}
    revised = compile_pipeline(templates, "WORKFLOW-FEATURE-DEVELOPMENT", "STRICT", [], scope,
                               previous_scope=scope, previous_pipeline=initial["pipeline"], completed=completed,
                               workflow_trace_id=trace)
    pipeline = revised["pipeline"]
    completed = revised["completed"]
    pending = next(stage for stage in pipeline["etapas"] if stage["step_id"] not in completed)
    session = Sessao(Fase.EM_WORKFLOW, Workflow.FEATURE_DEVELOPMENT, pending["n"], pending["agent"],
                     graph_dispatch=GraphDispatch(tmp_path, Workflow.FEATURE_DEVELOPMENT, pipeline, trace=trace),
                     graph_progress=pending["n"] - 1, graph_completed=tuple(completed.items()))
    context = session.next_dispatch["structural_context"]
    assert pending["agent"] == "@arch-advisor"
    assert {item["mode"] for item in context["evidence"]} == {claim["mode"] for claim in claims}
    assert {item["evidence_id"] for item in context["evidence"]} == set(context["required_evidence_ids"])
    assert all(item["truncated"] and item["facts"] == {"symbol": "CreateOrder"} for item in context["evidence"])
    assert len(json.dumps(context, ensure_ascii=True)) <= 4800
    selected = claims[0]["evidence_id"]
    page = session.read_graph_evidence_page(pending["step_id"], selected, 0)
    assert page["next_offset"] == 2048
    assert session.read_graph_evidence_page(producer["step_id"], selected, 0)["reasonCode"] == "graph_evidence_not_dispatched"
    delta = {"consumed_graph_evidence_ids": context["required_evidence_ids"]}
    receipts = {producer["step_id"]: claims}
    assert validate_step(tmp_path, pipeline, receipts, pending["n"], pending["agent"], delta,
                         verify=lambda *_: "allowed", completed=completed)["reasonCode"] == "allowed"
    _, foreign = graph_dispatch_context(pipeline, completed, pending, "other-trace")
    assert foreign == {}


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
    targeted = result_for(root, "api", "architecture_analysis", (), roots=roots, workflow_trace_id="native-mcp",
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
    write_scoped_plan(root, plan_ref, "api", trace, baseline, ["*.ts"])
    assert retain_baseline(root, "api", baseline, trace, plan_ref, roots, consent=True)["pinned"]
    published_branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=project, text=True).strip()
    git(project, "switch", "-c", "development/worktree-proof")
    git(project, "commit", "--allow-empty", "--no-gpg-sign", "-m", "advance development branch")
    dev_tip = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=project, text=True).strip()
    dev_plan = "docs/plans/implementation/development-tip.md"
    write_scoped_plan(root, dev_plan, "api", "development-tip", dev_tip, ["*.ts"])
    assert retain_baseline(root, "api", dev_tip, "development-tip", dev_plan, roots, consent=True)["pinned"]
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
                               allowed_files=["*.ts"], workflow_trace_id=trace, plan_ref=plan_ref)
    assert working_delta["status"] == "complete", working_delta
    assert working_delta["facts"]["changed_files"] == ["new.ts"]
    (project / "new.ts").unlink()
    git(project, "switch", published_branch)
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
    rename_plan = "docs/plans/implementation/rename-test.md"
    write_scoped_plan(root, rename_plan, "api", "rename-trace", cycle_commit, ["*.ts"])
    assert retain_baseline(root, "api", cycle_commit, "rename-trace", rename_plan, roots, consent=True)["pinned"]
    git(project, "mv", "a.ts", "moved.ts")
    (project / "b.ts").unlink()
    renamed = result_for(root, "api", "structural_delta", (), cycle_commit, roots=roots,
                         allowed_files=["*.ts"], workflow_trace_id="rename-trace", plan_ref=rename_plan)
    assert renamed["status"] == "complete", renamed
    assert renamed["snapshot"]["snapshot_kind"] == "working_tree"
    assert set(renamed["facts"]["changed_files"]) == {"a.ts", "b.ts", "moved.ts"}
    assert retain_baseline(root, "api", baseline, trace, plan_ref, roots, consent=True, release=True)["released"]
    discarded = result_for(root, "api", "structural_delta", (), baseline, roots=roots,
                           allowed_files=["*.ts"], workflow_trace_id=trace, plan_ref=plan_ref)
    assert discarded["status"] == "partial"


@pytest.mark.skipif(not graph_command() or not shutil.which("node"), reason="native CodeGraph and Node required")
def test_bug_fix_mcp_red_green_lock_delta_and_review(tmp_path, capsys):
    root = fixture_root(tmp_path)
    project = repo(tmp_path / "api", {
        "main.ts": "export function add(a: number) { return a + 1; }\n"
                   "export function run() { return add(2); }\n",
    })
    roots = (tmp_path,)
    command = ("add", "--allow-root", str(tmp_path), "--id", "api", "--path", str(project))
    first = invoke(root, capsys, *command)
    approval = first["pending_actions"][0]["approval_token"]
    invoke(root, capsys, *command, "--confirmed", "--approval-token", approval)
    trace = "bug-native-mcp"
    native = result_for(root, "api", "architecture_analysis", (), roots=roots, workflow_trace_id=trace,
                        selectors={"target_files": ["main.ts"]})
    assert native["status"] == "complete", native
    plan_ref = "docs/plans/implementation/bug-native-mcp.md"
    base = native["snapshot"]["commit_sha"]
    files = ["*.ts"]
    write_scoped_plan(root, plan_ref, "api", trace, base, files)
    assert retain_baseline(root, "api", base, trace, plan_ref, roots, consent=True)["pinned"]

    node = install_fixture_mcp(root)
    executable = [node, str(root / "tools/hooks/receipt_mcp.js")]
    with subprocess.Popen(executable, cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                          env=os.environ | {"DAC_PYTHON": sys.executable}) as process:
        def call(name, arguments):
            process.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                            "params": {"name": name, "arguments": arguments}}) + "\n")
            process.stdin.flush()
            return json.loads(json.loads(process.stdout.readline())["result"]["content"][0]["text"])

        structural = {"kind": "structural", "project": "api", "target_files": ["main.ts"],
                      "baseline": base, "allowed_files": files, "plan_ref": plan_ref}
        request = {"trace": trace, "workflow": "WORKFLOW-BUG-FIX", "structural": structural,
                   "evidence": {"mutates": True, "scope_verified": True, "high_confidence": True, "impacts": []}}
        assessment = call("assess_execution_profile", request)
        completed = set()
        next_dispatch = assessment["next_dispatch"]
        saw_red = saw_green = saw_delta = saw_review = False
        while True:
            step = next((row for row in assessment["pipeline"]["etapas"] if row["step_id"] not in completed), None)
            if step is None:
                break
            name, n, agent = step["nome"], step["n"], step["agent"]
            if step["gate"] == "human_explicit":
                assessment = call("assess_execution_profile", request | {"locked": True})
                assert assessment["locked"] is True, assessment
                step = next(row for row in assessment["pipeline"]["etapas"] if row["step_id"] not in completed)
                assert step["nome"] == name
                n, agent = step["n"], step["agent"]
                next_dispatch = assessment["next_dispatch"]
            assert (next_dispatch["step_id"], next_dispatch["agent"]) == (step["step_id"], agent)
            graph_context = next_dispatch["structural_context"]
            delta = {"mode": "mutation" if step.get("mutates") else "readonly_analysis",
                     "notes_for_next_step": assessment["profile_note"],
                     "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []}}
            delta["consumed_graph_evidence_ids"] = graph_context["required_evidence_ids"]
            if agent == "@debugger":
                assert "main.ts" in json.dumps(graph_context["evidence"][0]["facts"])
                assert native["evidence_id"] in graph_context["required_evidence_ids"]
                page = {"step_id": step["step_id"], "evidence_id": native["evidence_id"], "offset": 0}
                foreign = call("validate_step_receipt", {"trace": "unknown", "evidence_page": page})
                assert foreign["reasonCode"] == "graph_evidence_not_dispatched"
                fragments = []
                while page["offset"] is not None:
                    chunk = call("validate_step_receipt", {"trace": trace, "evidence_page": page})
                    fragments.append(chunk["json_fragment"])
                    page["offset"] = chunk["next_offset"]
                assert json.loads("".join(fragments)) == native
            if name == "graph_grounding":
                delta["graph_evidence"] = native
            elif name == "red_test_caracterizacao":
                (project / "regression.ts").write_text(
                    'import assert from "node:assert/strict"; import { run } from "./main.ts"; assert.equal(run(), 4);',
                    encoding="utf-8",
                )
                red = subprocess.run([node, "--experimental-strip-types", "regression.ts"], cwd=project,
                                     capture_output=True, text=True, check=False)
                assert red.returncode == 1 and "ERR_ASSERTION" in red.stderr, red.stderr
                saw_red = True
            elif name == "correcao_minima":
                source = project / "main.ts"
                source.write_text(source.read_text(encoding="utf-8").replace("a + 1", "a + 2"), encoding="utf-8")
            elif name == "validacao_green":
                subprocess.run([node, "--experimental-strip-types", "regression.ts"], cwd=project,
                               capture_output=True, check=True)
                saw_green = True
            elif name == "structural_impact_gate":
                proof = result_for(root, "api", "structural_delta", (), base, roots=roots, allowed_files=files,
                                   workflow_trace_id=trace, plan_ref=plan_ref)
                assert proof["status"] == "complete" and proof["snapshot"]["snapshot_kind"] == "working_tree", proof
                delta["graph_evidence"] = proof
                saw_delta = True
            elif name == "revisao_codigo":
                assert graph_context["evidence"][0]["evidence_id"] == proof["evidence_id"]
                assert not graph_context["evidence"][0]["historical"]
                assert any(item["evidence_id"] == native["evidence_id"] and item["historical"]
                           for item in graph_context["evidence"])
                saw_review = True
            receipt = {"receipt_id": f"bug-{n}", "n": n, "agent": agent, "banner_ref": agent[1:],
                       "handoff_seq": n, "artefato": "N/A", "plan_ref": plan_ref, "gate_resolucao": "none",
                       "verdict_from_agent": "done", "status": "done", "step_delta": delta}
            def submit(value):
                return call("validate_step_receipt", {"trace": trace, "n": n, "agent": agent, "handoff_seq": n,
                            "text": "```yaml\nreceipt: " + json.dumps(value) + "\n```"})
            if agent == "@debugger":
                incomplete = {**receipt, "step_delta": {**delta, "consumed_graph_evidence_ids": []}}
                assert submit(incomplete)["reasonCode"] == "graph_evidence_ack_required"
            result = submit(receipt)
            assert result["canAdvance"] is True, (name, result)
            next_dispatch = result.get("next_dispatch")
            completed.add(step["step_id"])
        assert saw_red and saw_green and saw_delta and saw_review
        assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=project, text=True).strip() == base
        process.stdin.close()
        assert process.wait(timeout=10) == 0


@pytest.mark.skipif(not graph_command(), reason="native CodeGraph required")
def test_migration_pins_each_batch_and_detects_cross_batch_edits(tmp_path, capsys):
    from tools.bootstrap.graph_evidence import pin_location
    from governance_runner.routing.graph_policy import prepare_baselines

    root = fixture_root(tmp_path)
    project = repo(tmp_path / "api", {"a.ts": "export function a() { return 1; }",
                                    "b.ts": "export function b() { return 2; }"})
    roots = (tmp_path,)
    command = ("add", "--allow-root", str(tmp_path), "--id", "api", "--path", str(project))
    approval = invoke(root, capsys, *command)["pending_actions"][0]["approval_token"]
    invoke(root, capsys, *command, "--confirmed", "--approval-token", approval)
    baseline = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=project, text=True).strip()
    trace = "native-migration-batches"
    ref = "docs/plans/implementation/native-migration.md"
    workflow = "WORKFLOW-FRAMEWORK-MIGRATION"
    batches = [{"id": "first", "target_files": ["a.ts"]}, {"id": "second", "target_files": ["b.ts"]}]
    scope = {"project": "api", "kind": "structural", "baseline": baseline, "allowed_files": ["a.ts", "b.ts"],
             "plan_ref": ref, "migration_batches": batches}
    write_scoped_plan(root, ref, "api", trace, baseline, scope["allowed_files"], workflow, migration_batches=batches)
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    pipeline = compile_pipeline(templates, workflow, "STANDARD", [], scope, workflow_trace_id=trace)["pipeline"]
    with pytest.raises(PermissionError, match="baseline_pin_required"):
        prepare_baselines(root, pipeline, roots=roots)
    pinned = retain_baseline(root, "api", baseline, trace, ref, roots, consent=True)
    assert pinned["pinned"]
    prepare_baselines(root, pipeline, roots=roots)
    change = {"first": "a.ts", "second": "b.ts"}
    for batch in change:
        assert retain_baseline(root, "api", baseline, trace, ref, roots, consent=True, batch_id=batch)["pinned"]
        stage = next(item for item in pipeline["etapas"] if item["step_id"] == f"reescrita_codemod.{batch}")
        prepare_baselines(root, pipeline, roots=roots, stage=stage)
        file = change[batch]
        (project / file).write_text(f"export function {file[0]}() {{ return 8; }}", encoding="utf-8")
        if batch == "second":
            (project / "a.ts").write_text("export function a() { return 9; }", encoding="utf-8")
            with pytest.raises(PermissionError, match="migration_batch_outside_plan"):
                prepare_baselines(root, pipeline, roots=roots, stage=stage, receipt=True)
            (project / "a.ts").write_text("export function a() { return 8; }", encoding="utf-8")
        proof = result_for(root, "api", "migration_validation", (), baseline, roots=roots,
                           allowed_files=[file], workflow_trace_id=trace, plan_ref=ref, batch_id=batch)
        assert proof["status"] == "complete", proof
        assert proof["facts"]["changed_files"] == [file]
    cumulative = result_for(root, "api", "migration_validation", (), baseline, roots=roots,
                            allowed_files=scope["allowed_files"], workflow_trace_id=trace, plan_ref=ref)
    assert cumulative["status"] == "complete", cumulative
    assert cumulative["facts"]["changed_files"] == ["a.ts", "b.ts"]
    corrupt = pin_location(root, "api", trace, ref) / "graph.db"
    with corrupt.open("ab") as stream:
        stream.write(b"tampered")
    with pytest.raises(PermissionError, match="baseline_index_changed"):
        prepare_baselines(root, pipeline, roots=roots)
