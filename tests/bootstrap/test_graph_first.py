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

from tools.bootstrap import graph_evidence
from tools.bootstrap.graph_evidence import CACHE, result_for, retain_baseline, verify
from tools.bootstrap.projects import graph_command
from governance_runner.routing.graph_policy import compile_pipeline, graph_dispatch_context, graph_json, validate_step
from governance_runner.routing.model import Fase, GraphDispatch, Sessao, Workflow


TEMPLATES = ROOT / ".github/agents/workflows/pipeline-templates.json"


def compile_for(workflow, kind, *, verified_non_code_basis=None, **fields):
    return compile_pipeline(json.loads(TEMPLATES.read_text(encoding="utf-8")), f"WORKFLOW-{workflow}",
                            "STANDARD", [], {"kind": kind, **fields},
                            verified_non_code_basis=verified_non_code_basis)["pipeline"]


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
    cosmetic = compile_for("BUG-FIX", "cosmetic", non_code_basis="visual_only", verified_non_code_basis="visual_only")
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
    assert compile_for("BUG-FIX", "runtime", project="api")["etapas"][0]["agent"] == "@codegraph-engine"
    assert compile_for("BUG-FIX", "runtime", project="api", non_code_basis="environment_only",
                       verified_non_code_basis="environment_only")["etapas"][0]["agent"] == "@debugger"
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
    claim = delivered_claim(1, first["graph_requirement"], None, status="partial")

    def verify_attempt(root, evidence, requirement):
        assert requirement["allow_inconclusive"]
        return "graph_attempt_verified"

    attempt = validate_step(ROOT, pipeline, {}, first["n"], first["agent"], {"graph_evidence": claim},
                            verify=verify_attempt, completed={})
    assert attempt == {"reasonCode": "allowed", "claim": claim, "inconclusive": True,
                       "inconclusive_evidence_ids": [claim["evidence_id"]]}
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
    claims = [delivered_claim(number, {**first["graph_requirement"], "mode": mode}, None)
              for number, mode in enumerate(first["graph_requirement"]["modes"], 1)]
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
    assert accepted["inconclusive_evidence_ids"] == [claims[1]["evidence_id"]]
    done = {first["step_id"]: accepted}
    receipts = {first["step_id"]: claims}
    payload, _ = graph_dispatch_context(pipeline, done, debugger, None)
    assert {item["mode"]: item["inconclusive"] for item in payload["structural_context"]["evidence"]} == {
        "context_grounding": False, "cross_repo": True,
    }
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
    claim = delivered_claim(1, first["graph_requirement"], None)
    historical = {first["step_id"]: {"claim": claim}}
    reduced = {"etapas": steps}
    delivered, _ = graph_dispatch_context(reduced, historical, steps[1], None)
    verdict = validate_step(
        ROOT, reduced, {first["step_id"]: claim}, 2, mutation["agent"], acknowledgement(delivered),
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
        ".github/agents/catalog.yaml",
        *[file.relative_to(ROOT).as_posix() for file in (ROOT / "tools/bootstrap").glob("*.py")],
        *[f"deploy/local-chat-gateway/src/local_chat_gateway/{file}" for file in
          ("__init__.py", "knowledge_refresh.py", "project_overlay.py", "projects_catalog.py")],
    ]
    skill_descriptors = (ROOT / ".github/skills").glob("*/SKILL.md")
    modules.extend(descriptor.relative_to(ROOT).as_posix() for descriptor in skill_descriptors)
    modules.extend([
        ".github/skills/code-tracing/references/diagnostic-workflow.md",
        ".github/skills/plan-conformance-patterns/references/pre-hitl-skeptical-review-rubric.md",
    ])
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
        "workflow_trace_id": trace, "step_id": "mapeamento_estrutural", "agent_mode_contract": 1,
        "agent_mode": "architecture_analysis",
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


def delivered_claim(number, policy, trace, facts=None, **fields):
    mode = policy["mode"]
    if facts is None:
        if mode in {"structural_delta", "migration_validation"}:
            facts = {key: [] for key in ("changed_files", "out_of_scope_files", "added_symbols", "removed_symbols",
                                         "added_dependencies", "removed_dependencies")}
        elif mode == "cross_repo":
            facts = {"integrations": [], "participants": {}}
        else:
            facts = {key: {"results": [{"file": key}]} for key in
                     policy.get("target_files", []) + policy.get("symbols", []) or ["map"]}
    return {
        "evidence_id": f"{number:064x}", "scope": {
            "project": policy["project"], "workflow_trace_id": trace,
            **{key: policy[key] for key in ("target_files", "symbols", "batch_id") if key in policy},
        },
        "mode": mode, "status": "complete", "facts": facts, **fields,
    }


def acknowledgement(dispatch, agent=None):
    required = dispatch["structural_context"]["required_evidence_ids"]
    return {
        "consumed_graph_evidence_ids": required,
        **({"graph_delivery_digest": dispatch["delivery_digests"][agent or dispatch["agent"]]} if required else {}),
    }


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
            if stage.get("graph_inputs"):
                seen.add(stage["agent"])
                ids = projected["structural_context"]["required_evidence_ids"]
                assert ids
                assert all("facts" in item for item in projected["structural_context"]["evidence"]
                           if item["evidence_id"] in ids)
            policy = stage.get("graph_requirement")
            receipt = {"agent": stage["agent"]}
            if policy:
                receipt["claim"] = delivered_claim(stage["n"], policy, trace)
            completed[stage["step_id"]] = receipt
    assert len(templates["workflows"]) == 10
    assert {"@debugger", "@arch-advisor", "@agent-auditor", "@code-review", "@developer",
            "@test-engineer", "@plan-critic", "@docs-engineer"} <= seen


def test_headless_federated_context_survives_replan_and_pages_inline_evidence(tmp_path):
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    scope = {"kind": "cross_repo", "project": "api", "target_files": ["main.ts"]}
    trace = "workflow-federated"
    initial = compile_pipeline(templates, "WORKFLOW-FEATURE-DEVELOPMENT", "STANDARD", [], scope,
                               workflow_trace_id=trace)
    stages = initial["pipeline"]["etapas"]
    producer = next(stage for stage in stages if stage.get("graph_requirement"))
    claims = [
        delivered_claim(number, {**producer["graph_requirement"], "mode": mode}, trace,
                        provenance={"detail": "a" * 9000})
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
    assert [item["facts"] for item in context["evidence"]] == [claim["facts"] for claim in claims]
    assert all("provenance" not in item for item in context["evidence"])
    assert len(graph_json(context)) <= 4800
    selected = claims[0]["evidence_id"]
    page = session.read_graph_evidence_page(pending["step_id"], selected, 0)
    assert page["next_offset"] == 2048
    assert session.read_graph_evidence_page(producer["step_id"], selected, 0)["reasonCode"] == "graph_evidence_not_dispatched"
    delta = acknowledgement(session.next_dispatch)
    receipts = {producer["step_id"]: claims}
    assert validate_step(tmp_path, pipeline, receipts, pending["n"], pending["agent"], delta,
                         verify=lambda *_: "allowed", completed=completed)["reasonCode"] == "allowed"
    _, foreign = graph_dispatch_context(pipeline, completed, pending, "other-trace")
    assert foreign == {}


def test_migration_delivers_blast_radius_per_codemod_and_all_deltas_to_parity():
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    trace = "migration-delivery"
    migration = compile_pipeline(templates, "WORKFLOW-FRAMEWORK-MIGRATION", "STANDARD", [], {
        "kind": "structural", "project": "api", "target_files": ["one.ts", "two.ts"],
        "migration_batches": [{"id": "one", "target_files": ["one.ts"]},
                              {"id": "two", "target_files": ["two.ts"]}],
    }, workflow_trace_id=trace)["pipeline"]
    completed = {}
    for stage in migration["etapas"]:
        key = stage["step_id"]
        receipt = {"agent": stage["agent"]}
        if policy := stage.get("graph_requirement"):
            receipt["claim"] = delivered_claim(stage["n"], policy, trace)
            if key.startswith("validacao_incremental_lote."):
                receipt["claim"]["facts"]["changed_files"] = stage["migration_batch"]["target_files"]
        if key.startswith("reescrita_codemod."):
            batch = stage["migration_batch"]["id"]
            payload, _ = graph_dispatch_context(migration, completed, stage, trace)
            context = payload["structural_context"]
            assert stage["agent"] == "@developer"
            assert context["required_evidence_ids"] == [completed[f"blast_radius_lote.{batch}"]["claim"]["evidence_id"]]
            assert context["evidence"][0]["facts"] == {f"{batch}.ts": {"results": [{"file": f"{batch}.ts"}]}}
        if key == "testes_paridade":
            payload, _ = graph_dispatch_context(migration, completed, stage, trace)
            context = payload["structural_context"]
            assert stage["agent"] == "@test-engineer"
            assert {row["step_id"]: row["facts"]["changed_files"] for row in context["evidence"]
                    if row["evidence_id"] in context["required_evidence_ids"]} == {
                "validacao_incremental_lote.one": ["one.ts"], "validacao_incremental_lote.two": ["two.ts"],
            }
            assert len(graph_json(context)) <= 4800
            without_one = {key: value for key, value in completed.items() if key != "validacao_incremental_lote.one"}
            denied, _ = graph_dispatch_context(migration, without_one, stage, trace)
            assert denied["reasonCode"] == "graph_prerequisite_missing"
            assert migration["etapas"][stage["n"]]["step_id"] == "structural_impact_gate"
        completed[key] = receipt


def test_graph_replan_invalidates_dependencies_without_replaying_mutation():
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    trace = "transitive-delivery"
    workflow = "WORKFLOW-REFACTORING"
    scope = {"kind": "structural", "project": "api", "target_files": ["old.ts"]}
    pipeline = compile_pipeline(templates, workflow, "STRICT", [], scope, workflow_trace_id=trace)["pipeline"]
    stages = {stage["step_id"]: stage for stage in pipeline["etapas"]}
    producer = "dependency_blast_radius"
    completed = {
        producer: {"agent": stages[producer]["agent"], "claim": delivered_claim(1, stages[producer]["graph_requirement"], trace)},
        "refactor_plan": {"agent": stages["refactor_plan"]["agent"]},
        "plan_review": {"agent": stages["plan_review"]["agent"]},
        "refactor_execution": {"agent": stages["refactor_execution"]["agent"]},
        "ground_truth_validation": {"agent": stages["ground_truth_validation"]["agent"]},
    }
    history = {"previous_pipeline": pipeline, "previous_scope": scope, "completed": completed,
               "workflow_trace_id": trace}
    same = compile_pipeline(templates, workflow, "STRICT", [], scope, **history)
    assert set(same["completed"]) == set(completed)
    changed = compile_pipeline(templates, workflow, "STRICT", [], {**scope, "target_files": ["new.ts"]}, **history)
    assert set(changed["completed"]) == {"refactor_execution", "ground_truth_validation"}
    assert changed["pipeline"]["graph_revalidation_required"] == ["refactor_execution"]
    assert sum(item["step_id"] == "refactor_execution" for item in changed["pipeline"]["etapas"]) == 1
    assert next(item for item in changed["pipeline"]["etapas"] if item["step_id"] == "refactor_execution")["historical"]
    blocked, _ = graph_dispatch_context(changed["pipeline"], changed["completed"],
                                        next(item for item in changed["pipeline"]["etapas"] if item["step_id"] == producer), trace)
    assert blocked["reasonCode"] == "graph_revalidation_required"


def test_current_delivery_binds_semantic_facts_agent_sequence_and_replan(tmp_path):
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    trace, workflow = "delivery-binding", "WORKFLOW-TECHNICAL-ANALYSIS"
    scope = {"kind": "structural", "project": "api", "target_files": ["one.ts"]}
    pipeline = compile_pipeline(templates, workflow, "STANDARD", [], scope, workflow_trace_id=trace)["pipeline"]
    producer, consumer = pipeline["etapas"]
    claim = delivered_claim(1, producer["graph_requirement"], trace)
    completed = {producer["step_id"]: {"claim": claim}}
    receipts = {producer["step_id"]: claim}
    agent = consumer["agent"]
    dispatch, _ = graph_dispatch_context(pipeline, completed, consumer, trace)
    ack = acknowledgement(dispatch)
    make_verdict = lambda current, delta, role=agent, seq=consumer["n"]: validate_step(
        tmp_path, current, receipts, consumer["n"], role, delta,
        completed=completed, verify=lambda *_: "allowed", handoff_seq=seq,
    )["reasonCode"]
    assert make_verdict(pipeline, ack) == "allowed"
    assert make_verdict(pipeline, ack, seq=42) == "graph_delivery_mismatch"
    assert make_verdict(pipeline, ack, role="@deep-search") == "graph_delivery_mismatch"
    assert make_verdict(pipeline, acknowledgement(dispatch, "@deep-search"), role="@deep-search") == "allowed"
    revised = compile_pipeline(templates, workflow, "STRICT", ["SECURITY"], scope,
                               previous_scope=scope, previous_pipeline=pipeline, completed=completed,
                               workflow_trace_id=trace)["pipeline"]
    fresh, _ = graph_dispatch_context(revised, completed, revised["etapas"][1], trace)
    assert make_verdict(revised, ack) == "graph_delivery_mismatch"
    assert make_verdict(revised, acknowledgement(fresh)) == "allowed"
    denied, _ = graph_dispatch_context(pipeline, completed, consumer, trace, budget=120)
    assert denied["reasonCode"] == "graph_context_budget_exceeded"
    claim["facts"] = {"one.ts": {"dependencies": ["x" * 5000]}}
    assert make_verdict(pipeline, ack) == "graph_context_budget_exceeded"
    claim["facts"] = {}
    assert make_verdict(pipeline, ack) == "graph_context_facts_missing"


def test_empty_delta_is_a_conclusive_fact_in_the_parity_payload():
    trace = "empty-delta"
    policy = {"level": "required", "mode": "migration_validation", "project": "api"}
    producer = {"n": 1, "step_id": "lote", "graph_requirement": policy}
    consumer = {"n": 2, "step_id": "parity", "nome": "parity", "agent": "@test-engineer",
                "graph_inputs": ["lote"]}
    pipeline = {"etapas": [producer, consumer]}
    claim = delivered_claim(1, policy, trace)
    completed = {"lote": {"claim": claim}}
    delivered, _ = graph_dispatch_context(pipeline, completed, consumer, trace)
    assert delivered["structural_context"]["required_evidence_ids"] == [claim["evidence_id"]]
    assert delivered["structural_context"]["evidence"][0]["facts"]["changed_files"] == []
    del claim["facts"]["changed_files"]
    denied, _ = graph_dispatch_context(pipeline, completed, consumer, trace)
    assert denied["reasonCode"] == "graph_context_facts_missing"


def test_complementary_evidence_and_semantically_inconclusive_grounding():
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    trace = "complementary-delivery"
    pipeline = compile_pipeline(templates, "WORKFLOW-BUG-FIX", "FAST", [],
                                {"kind": "structural", "project": "api", "target_files": ["one.ts"]},
                                workflow_trace_id=trace)["pipeline"]
    producer, rca = pipeline["etapas"][:2]
    claims = [delivered_claim(number, {**producer["graph_requirement"], "target_files": [path]}, trace)
              for number, path in enumerate(("one.ts", "two.ts"), 1)]
    completed = {producer["step_id"]: {"claim": claims}}
    dispatch, _ = graph_dispatch_context(pipeline, completed, rca, trace)
    assert len(dispatch["structural_context"]["required_evidence_ids"]) == 2
    assert [set(item["facts"]) for item in dispatch["structural_context"]["evidence"]] == [{"one.ts"}, {"two.ts"}]
    completed[producer["step_id"]]["inconclusive"] = True
    fallback, _ = graph_dispatch_context(pipeline, completed, rca, trace)
    assert fallback["structural_context"]["required_evidence_ids"] == []
    assert all(item["inconclusive"] for item in fallback["structural_context"]["evidence"])
    implementation = next(item for item in pipeline["etapas"] if item["step_id"] == "correcao_minima")
    blocked, _ = graph_dispatch_context(pipeline, completed, implementation, trace)
    assert blocked["reasonCode"] == "graph_evidence_inconclusive"


def test_nonstructural_or_omitted_producers_do_not_require_confirmation():
    templates = json.loads(TEMPLATES.read_text(encoding="utf-8"))
    trace = "conditional-delivery"
    workflow = "WORKFLOW-TECHNICAL-ANALYSIS"
    templates["workflows"][workflow]["stages"][0]["graph_optional"] = True
    for kind in ("conceptual", "local"):
        pipeline = compile_pipeline(templates, workflow, "FAST", [], {"kind": kind, "project": "api"},
                                    workflow_trace_id=trace)["pipeline"]
        pending = next(item for item in pipeline["etapas"] if item["step_id"] == "parecer_tecnico")
        assert not pending.get("graph_inputs")
        dispatch, _ = graph_dispatch_context(pipeline, {}, pending, trace)
        assert dispatch["structural_context"]["required_evidence_ids"] == []
    included = compile_pipeline(templates, workflow, "STRICT", ["SECURITY"], {"kind": "local", "project": "api"},
                                workflow_trace_id=trace)["pipeline"]
    producer, pending = included["etapas"][:2]
    assert producer["graph_requirement"]["level"] == "optional"
    available = {producer["step_id"]: {"claim": delivered_claim(1, producer["graph_requirement"], trace)}}
    dispatch, _ = graph_dispatch_context(included, available, pending, trace)
    assert dispatch["structural_context"]["evidence"]
    assert dispatch["structural_context"]["required_evidence_ids"] == []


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
    assert verify(root, warm, {**expect, "selector_status": "pending_graph_confirmation", "replay": True}) == "allowed"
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
    false_file = result_for(root, "api", "architecture_analysis", (), roots=roots,
                            selectors={"target_files": ["definitely-absent.ts"]})
    assert false_file["status"] == "partial"
    assert verify(root, false_file, {"project": "api", "mode": "architecture_analysis",
                                    "target_files": ["definitely-absent.ts"],
                                    "selector_status": "pending_graph_confirmation"}) == "graph_evidence_unavailable"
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
        assert "next_dispatch" in assessment, assessment.get("pipeline_error", assessment)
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
            delta.update(acknowledgement(next_dispatch))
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
            elif next_dispatch.get("output_contracts", {}).get(agent) == "materialized_plan":
                draft_ref = "docs/plans/implementation/20261203-130000-bug-native-draft.md"
                original = (root / plan_ref).read_text(encoding="utf-8")
                draft = original.replace(plan_ref, draft_ref).replace("status: APPROVED", "status: DRAFT")
                (root / draft_ref).write_text(draft.replace("approved: true", "approved: false"), encoding="utf-8")
                delta["materialized_plan_ref"] = draft_ref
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
                       "verdict_from_agent": "done", "status": "done", "step_delta": delta,
                       "workflow_trace_id": trace, "step_id": step["step_id"],
                       "agent_mode_contract": step["agent_mode_contract"], "agent_mode": step["agent_mode"]}
            def submit(value):
                return call("validate_step_receipt", {"trace": trace, "n": n, "agent": agent, "handoff_seq": n,
                            "text": "```yaml\nreceipt: " + json.dumps(value) + "\n```"})
            if agent == "@debugger":
                incomplete = {**receipt, "step_delta": {**delta, "consumed_graph_evidence_ids": []}}
                assert submit(incomplete)["reasonCode"] == "graph_evidence_ack_required"
                wrong_delivery = {**receipt, "step_delta": {**delta, "graph_delivery_digest": "0" * 64}}
                assert submit(wrong_delivery)["reasonCode"] == "graph_delivery_mismatch"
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

def test_lexical_graph_identity_preserves_homonyms_and_edge_integrity_across_snapshots():
    first = "def alpha():\n    def worker(): pass\ndef beta():\n    def worker(): pass\n"
    second = "\n" + first.replace("pass", "return 1", 1)
    def exported(lines, ids):
        return {"nodes": [
            {"id": number, "name": "worker", "kind": "function", "file": "src/jobs.py", "line": line}
            for number, line in zip(ids, lines)
        ], "edges": [{"source": ids[0], "target": ids[1], "kind": "calls"}]}
    before, after = exported([2, 4], [1, 2]), exported([3, 5], [50, 40])
    collisions = graph_evidence.ambiguous_graph_keys(before, after)
    old = graph_evidence.graph_sets(before, graph_evidence.graph_identity_resolver(collisions, lambda _: first))
    new = graph_evidence.graph_sets(after, graph_evidence.graph_identity_resolver(collisions, lambda _: second))
    assert set(old[0]) == set(new[0]) == {
        ("src/jobs.py", "function", "alpha.worker"), ("src/jobs.py", "function", "beta.worker")
    }
    assert old[1] == new[1] == {
        (("src/jobs.py", "function", "alpha.worker"), ("src/jobs.py", "function", "beta.worker"), "calls")
    }
    after["edges"][0]["target"] = 999
    with pytest.raises(graph_evidence.EvidenceUnavailable, match="OUTSIDE_EVIDENCE_COVERAGE"):
        graph_evidence.graph_sets(after, graph_evidence.graph_identity_resolver(collisions, lambda _: second))


def test_lexical_graph_identity_keeps_true_same_scope_duplicates_blocked():
    source = "def work(): pass\ndef work(): pass\n"
    data = {"nodes": [
        {"id": i, "file": "src/jobs.py", "kind": "function", "name": "work", "line": i}
        for i in (1, 2)
    ], "edges": []}
    collisions = graph_evidence.ambiguous_graph_keys(data)
    resolve = graph_evidence.graph_identity_resolver(collisions, lambda _: source)
    with pytest.raises(graph_evidence.EvidenceUnavailable, match="GRAPH_EXPORT_AMBIGUOUS_SYMBOL_IDENTITY"):
        graph_evidence.graph_sets(data, resolve)

def test_python_overload_identity_depends_on_signature_and_not_body_or_location():
    overloads = "@overload\ndef get(key: int): ...\n@overload\ndef get(key: str): ...\n"
    prior = graph_evidence.lexical_python_names(overloads)
    shifted = graph_evidence.lexical_python_names("\n" + overloads.replace("...", "return 0"))
    assert set(prior.values()) == set(shifted.values())
    assert len(set(prior.values())) == 2


def test_business_rules_snapshot_checks_baseline_coverage_and_scoped_source_lines(tmp_path, monkeypatch):
    from governance_runner.routing.graph_policy import validate_business_rules_result

    project = repo(tmp_path / "api", {"other.py": "print('unrelated')\n"})
    files = {
        "src/orders.py": "class Order: pass\n",
        "docs/business-rules/business-rules-orders.md": (
            "---\nsource_files: [src/orders.py]\n---\n## BR-001 Order\n## BR-002 Customer\n"
        ),
    }
    for name, content in files.items():
        path = project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    git(project, "add", ".")
    git(project, "commit", "--no-gpg-sign", "-m", "rules baseline")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=project, text=True).strip()
    monkeypatch.setattr(graph_evidence, "snapshot_state", lambda *_args, **_kwargs: (
        {"snapshot_kind": "published", "commit_sha": head}, (None, project, None, None, None)
    ))
    scope = {"project": "api", "baseline": head, "target_files": ["src/orders.py"], "allowed_files": ["src/*"]}
    row = {"verdict": "preserved", "category": "DOM", "evidence_refs": ["src/orders.py:1"]}
    rows = [{**row, "rule_id": key} for key in ("BR-001", "BR-002")]
    receipt = {"assessment": "validated", "verdict": "APROVADO", "rule_results": rows}
    assert graph_evidence.validate_business_rules_snapshot(tmp_path, scope, receipt, validate_business_rules_result)
    assert not graph_evidence.validate_business_rules_snapshot(
        tmp_path, scope, {**receipt, "rule_results": rows[:1]}, validate_business_rules_result
    )
    rows[0]["evidence_refs"] = ["other.py:1"]
    assert not graph_evidence.validate_business_rules_snapshot(tmp_path, scope, receipt, validate_business_rules_result)


@pytest.mark.parametrize("profile", ["FAST", "STANDARD", "STRICT"])
@pytest.mark.parametrize(("fields", "mode"), [
    ({}, "architecture_analysis"),
    ({"kind": "unknown"}, "architecture_analysis"),
    ({"kind": "runtime"}, "architecture_analysis"),
    ({"kind": "runtime", "non_code_basis": "environment_only"}, "architecture_analysis"),
    ({"kind": "documentary", "non_code_basis": "documentation_only"}, "architecture_analysis"),
    ({"kind": "cosmetic", "non_code_basis": "visual_only"}, "architecture_analysis"),
    ({"kind": "conceptual", "non_code_basis": "conceptual_only"}, "architecture_analysis"),
    ({"kind": "runtime", "non_code_basis": "environment_only", "symbols": ["loadConfig"]}, "context_grounding"),
    ({"kind": "runtime", "endpoints": ["/api/orders"]}, "architecture_analysis"),
    ({"kind": "local", "target_files": ["src/orders.py"]}, "architecture_analysis"),
])
def test_bug_fix_known_project_enforces_grounding_in_all_profiles(profile, fields, mode):
    from governance_runner.routing.graph_policy import compile_for_root

    result = compile_for_root(ROOT, "WORKFLOW-BUG-FIX", profile, [], {"project": "api", **fields})
    first, triage, *_ = result["pipeline"]["etapas"]
    assert first["step_id"] == "graph_grounding"
    assert first["agent_modes"]["@codegraph-engine"] == first["graph_requirement"]["mode"] == mode
    assert "codegraph-optave-usage" in first["agent_skills"]["@codegraph-engine"]
    assert triage["graph_inputs"] == ["graph_grounding"]


@pytest.mark.parametrize(("kind", "basis", "first"), [
    ("runtime", "environment_only", "triagem_rca"),
    ("documentary", "documentation_only", "triagem_rca"),
    ("cosmetic", "visual_only", "loop_vfl"),
    ("conceptual", "conceptual_only", "triagem_rca"),
])
def test_bug_fix_verified_non_code_scope_preserves_exception(kind, basis, first):
    from governance_runner.routing.graph_policy import compile_for_root

    scope = {"kind": kind, "non_code_basis": basis}
    result = compile_for_root(ROOT, "WORKFLOW-BUG-FIX", "STANDARD", [], scope,
                              authorized_project="api", verified_non_code_basis=basis, workflow_trace_id="trusted")
    stages = result["pipeline"]["etapas"]
    assert stages[0]["step_id"] == first or kind == "cosmetic" and any(s["step_id"] == first for s in stages)
    assert result["structural_decision"]["non_code_authority"] == "host_confirmed"
    assert result["structural_decision"]["project_authority"] == "host_binding"
    assert not any("graph_requirement" in stage for stage in stages)

    replayed = compile_for_root(ROOT, "WORKFLOW-BUG-FIX", "STANDARD", [], scope, authorized_project="api",
                                workflow_trace_id="independent", previous_scope=result["normalized_scope"],
                                previous_pipeline=result["pipeline"])
    assert replayed["pipeline"]["etapas"][0]["step_id"] == "graph_grounding"
    assert replayed["structural_decision"]["scope_reason"] == "non_code_scope_unverified"

    expanded = compile_for_root(
        ROOT, "WORKFLOW-BUG-FIX", "STANDARD", [], {**scope, "allowed_files": ["src/*.ts"]},
        authorized_project="api", workflow_trace_id="trusted", previous_scope=result["normalized_scope"],
        previous_pipeline=result["pipeline"],
    )
    assert expanded["pipeline"]["etapas"][0]["step_id"] == "graph_grounding"
    assert expanded["structural_decision"]["scope_reason"] == "non_code_scope_conflicts_with_code"


def test_provisional_symbol_requires_exact_graph_fact(monkeypatch):
    snapshot = {"commit_sha": "a" * 40}
    monkeypatch.setattr(graph_evidence, "snapshot_state", lambda *_: (snapshot, None))
    expected = {"mode": "context_grounding", "project": "api", "symbols": ["missing"],
                "selector_status": "pending_graph_confirmation", "replay": True}
    claim = {"schema_version": "1.0", "status": "complete", "snapshot": snapshot, "mode": "context_grounding",
             "scope": {"project": "api", "symbols": ["missing"]}, "coverage": {"supported": True},
             "provenance": {"producer_hash": graph_evidence.producer_hash()}}
    for name, verdict in [("missingHandler", "graph_observed_symbol_unconfirmed"), ("missing", "allowed")]:
        claim["facts"] = {"missing": {"name": "missing", "results": [{"name": name, "file": "src/orders.ts"}]}}
        claim["evidence_id"] = graph_evidence.result_id(claim)
        monkeypatch.setattr(graph_evidence, "result_for", lambda *args, **kwargs: claim)
        assert verify(ROOT, claim, expected) == verdict


def test_codegraph_dependency_path_does_not_prove_file_exists(tmp_path, monkeypatch):
    project = repo(tmp_path / "api", {"main.ts": "export const answer = 42;\n"})
    commit = graph_evidence.git(project, "rev-parse", "HEAD").decode().strip()
    snapshot = {"snapshot_kind": "published", "commit_sha": commit}
    context = ({}, project, tmp_path / "graph.db", None, [])
    monkeypatch.setattr(graph_evidence, "graph_call",
                        lambda root, command, db, operation, targets: {"file": targets[0]})

    (project / "main.ts").unlink()
    facts = graph_evidence.architecture(ROOT, context, snapshot, {"target_files": ["main.ts"]}, [])
    assert facts["main.ts"]["file"] == "main.ts"
    with pytest.raises(graph_evidence.EvidenceUnavailable, match="FILE_TARGET_UNRESOLVED"):
        graph_evidence.architecture(ROOT, context, snapshot, {"target_files": ["absent.ts"]}, [])

    source = tmp_path / "source"
    source.mkdir()
    (source / "added.ts").write_text("export const added = true;\n", encoding="utf-8")
    (project / "added.ts").write_text("export const added = true;\n", encoding="utf-8")
    (source / ".codegraphrc.json").write_text("{}", encoding="utf-8")
    tree = {**snapshot, "snapshot_kind": "working_tree"}
    assert "added.ts" in graph_evidence.architecture(ROOT, context, tree, {"target_files": ["added.ts"]}, [])
    with pytest.raises(graph_evidence.EvidenceUnavailable, match="FILE_TARGET_UNRESOLVED"):
        graph_evidence.architecture(ROOT, context, tree, {"target_files": ["main.ts"]}, [])
    with pytest.raises(graph_evidence.EvidenceUnavailable, match="FILE_TARGET_UNRESOLVED"):
        graph_evidence.architecture(ROOT, context, tree, {"target_files": [".codegraphrc.json"]}, [])


@pytest.mark.parametrize("architecture_mode", [False, True])
def test_fuzzy_symbol_attempt_allows_read_only_recovery(monkeypatch, tmp_path, architecture_mode):
    from governance_runner.routing.graph_policy import compile_for_root, structural_observation

    trace = "bug-fuzzy-symbol-recovery"
    workflow = "WORKFLOW-BUG-FIX"
    project = repo(tmp_path / "api", {"main.ts": "export const answer = 42;\n"})
    commit = graph_evidence.git(project, "rev-parse", "HEAD").decode().strip()
    snapshot = {"snapshot_kind": "published", "commit_sha": commit}
    monkeypatch.setattr(graph_evidence, "snapshot_state",
                        lambda *args, **kwargs: (snapshot, ({}, project, tmp_path / "graph.db", None, [])))

    def query_result(root, command, db, operation, targets):
        if operation == "deps":
            return {"file": targets[0]}
        assert operation == "query"
        symbol = targets[0]
        match = "saveOrderHandler" if symbol == "saveOrder" else symbol
        return {"name": symbol, "results": [{"name": match, "file": "main.ts", "callers": [{"name": symbol}]}]}

    monkeypatch.setattr(graph_evidence, "graph_call", query_result)
    scope = {"project": "api", "kind": "structural", "source": "step_observed", "symbols": ["loadOrder", "saveOrder"]}
    if architecture_mode:
        scope["target_files"] = ["main.ts"]

    def collect(producer):
        policy = producer["graph_requirement"]
        return result_for(ROOT, "api", policy["mode"], policy["symbols"], selectors=policy,
                          workflow_trace_id=trace, read_cache=False)

    initial = compile_for_root(ROOT, workflow, "STANDARD", [], scope, workflow_trace_id=trace)
    pipeline = initial["pipeline"]
    producer, triage, planning = pipeline["etapas"][:3]
    attempt = collect(producer)
    assert attempt["status"] == "partial" and attempt["facts"] is None
    assert "SYMBOL_NOT_FOUND_IN_SCOPE:saveOrder" in attempt["coverage"]["limitations"]
    assert verify(ROOT, attempt, producer["graph_requirement"]) == "graph_evidence_unavailable"
    receipt = validate_step(ROOT, pipeline, {}, producer["n"], producer["agent"],
                            {"graph_evidence": attempt}, completed={})
    assert receipt["reasonCode"] == "allowed"
    assert receipt["inconclusive_evidence_ids"] == [attempt["evidence_id"]]
    completed = {producer["step_id"]: receipt}
    claims = {producer["step_id"]: attempt}
    dispatch, _ = graph_dispatch_context(pipeline, completed, triage, trace)
    assert dispatch["mutates"] is False
    assert dispatch["structural_context"]["required_evidence_ids"] == []
    assert dispatch["structural_context"]["evidence"][0]["inconclusive"] is True

    observation = {"symbols": ["saveOrderHandler"]}
    accepted = validate_step(ROOT, pipeline, claims, triage["n"], triage["agent"],
                             {"structural_observation": observation}, completed=completed)
    assert accepted["reasonCode"] == "allowed"
    completed[triage["step_id"]] = accepted
    assert validate_step(ROOT, pipeline, claims, planning["n"], planning["agent"], {},
                         completed=completed)["reasonCode"] == "graph_evidence_inconclusive"
    mutation = next(stage for stage in pipeline["etapas"] if stage.get("mutates"))
    assert validate_step(ROOT, pipeline, claims, mutation["n"], mutation["agent"], {},
                         completed=completed)["reasonCode"] != "allowed"

    unverified = structural_observation(scope, observation, triage["agent"])
    assert unverified["symbols"] == ["loadOrder", "saveOrder", "saveOrderHandler"]
    update = structural_observation(scope, observation, triage["agent"], completed=completed,
                                    graph_inputs=triage["graph_inputs"])
    assert update["symbols"] == ["loadOrder", "saveOrderHandler"]
    recovery = compile_for_root(ROOT, workflow, "STANDARD", [], update, workflow_trace_id=trace,
                                previous_scope=initial["normalized_scope"], previous_pipeline=pipeline,
                                completed=completed)
    assert recovery["replan_required"] and not recovery["completed"]
    pipeline = recovery["pipeline"]
    producer, triage, planning = pipeline["etapas"][:3]
    assert producer["graph_requirement"]["workflow_trace_id"] == trace
    assert next(stage for stage in pipeline["etapas"] if stage.get("mutates"))["gate"] == "human_explicit"
    proof = collect(producer)
    assert proof["status"] == "complete"
    assert set(proof["scope"]["symbols"]) == {"loadOrder", "saveOrderHandler"}
    accepted = validate_step(ROOT, pipeline, {}, producer["n"], producer["agent"],
                             {"graph_evidence": proof}, completed={})
    assert accepted["reasonCode"] == "allowed" and not accepted.get("inconclusive")
    completed = {producer["step_id"]: accepted}
    claims = {producer["step_id"]: proof}
    dispatch, _ = graph_dispatch_context(pipeline, completed, triage, trace)
    fresh_rca = validate_step(ROOT, pipeline, claims, triage["n"], triage["agent"],
                              acknowledgement(dispatch), completed=completed)
    assert fresh_rca["reasonCode"] == "allowed"
    completed[triage["step_id"]] = fresh_rca
    dispatch, _ = graph_dispatch_context(pipeline, completed, planning, trace)
    assert dispatch["structural_context"]["required_evidence_ids"] == [proof["evidence_id"]]
