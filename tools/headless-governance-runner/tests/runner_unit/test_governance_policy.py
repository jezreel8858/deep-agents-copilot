from __future__ import annotations

import json
from dataclasses import FrozenInstanceError
from datetime import datetime
from pathlib import Path

import pytest

from governance_runner.policy import (
    decide_approval,
    decide_checkpoint,
    decide_handoff,
    decide_operation,
    decide_path_scope,
)
from governance_runner.routing.model import (
    Catalogo,
    DecisaoRota,
    EtapaSpec,
    Evento,
    Fase,
    NivelRouting,
    Sessao,
    TabelaTransicao,
    Workflow,
)
from governance_runner.routing.state_machine import TransicaoInvalidaError, transicionar
from governance_runner.runner.sdk_adapter import (
    DelegacaoNaoAutorizadaError,
    construir_permission_handler_read_only,
    criar_delegar_tool,
)

FIXTURES = Path(__file__).resolve().parents[4] / "tests/operational_flow/governance_kernel_cases.json"
CASES = json.loads(FIXTURES.read_text(encoding="utf-8"))["cases"]
POLICIES = {
    "approval": decide_approval,
    "checkpoint": decide_checkpoint,
    "handoff": decide_handoff,
    "operation": decide_operation,
    "path": decide_path_scope,
}


def test_shared_fixture_has_unique_ids_and_all_mandatory_cases() -> None:
    ids = {case["id"] for case in CASES}
    assert len(ids) == len(CASES)
    assert {
        "read_only_write",
        "mutation_without_approved_plan",
        "unauthorized_handoff",
        "invalid_transition",
        "checkpoint_other_project",
        "approval_expired",
        "approval_reused",
        "path_traversal",
        "outside_allowed_files",
        "scope_changed",
        "capability_unavailable",
        "adapter_failure",
    } <= ids


@pytest.mark.parametrize(
    "case", [item for item in CASES if item["policy"] != "transition"], ids=lambda case: case["id"]
)
def test_shared_kernel_decision_is_deterministic(case: dict) -> None:
    inputs = dict(case["inputs"])
    if case["policy"] == "approval":
        inputs["expires_at"] = datetime.fromisoformat(inputs["expires_at"])
        inputs["now"] = datetime.fromisoformat(inputs["now"])
    decision = POLICIES[case["policy"]](**inputs)
    assert decision.allowed is case["expected"]["allowed"]
    assert decision.reason_code == case["expected"]["reason_code"]
    assert decision.policy_id
    assert decision == POLICIES[case["policy"]](**inputs)
    with pytest.raises(FrozenInstanceError):
        decision.allowed = False


@pytest.mark.parametrize("fields,allowed", [
    ({"status": "done"}, True),
    ({"status": "blocked", "block_reason_code": "alvo_divergente", "block_reason_detail": "Outro alvo"}, True),
    ({"status": "failed", "block_reason_code": "PREFLIGHT_REQUIRED", "block_reason_detail": "Falta prova"}, True),
    ({"status": "done", "block_reason_code": "alvo_divergente", "block_reason_detail": "Outro alvo"}, False),
    ({"status": "blocked", "block_reason_code": "alvo_divergente"}, False),
    ({"status": "blocked", "block_reason_detail": "Sem código"}, False),
    ({"status": "failed", "block_reason_code": [], "block_reason_detail": "Inválido"}, False),
    ({"status": "blocked", "block_reason_code": "alvo_divergente", "block_reason_detail": "  "}, False),
])
def test_shared_python_receipt_rejects_contradictory_block_fields(fields, allowed):
    from governance_runner.routing.graph_policy import receipt_matches_dispatch
    from governance_runner.routing.model import GraphCompletion

    stage = {"step_id": "parecer", "agent_mode_contract": 1, "agent_modes": {"@arch-advisor": "solution"}}
    identity = {"workflow_trace_id": "wf-proof", "step_id": "parecer", "agent": "@arch-advisor",
                "agent_mode_contract": 1, "agent_mode": "solution"}
    assert receipt_matches_dispatch(identity | fields, stage, "wf-proof") is allowed
    if fields["status"] != "done" or "block_reason_code" in fields:
        # Runner's graph completion is a typed success input, not a receipt lifecycle.
        with pytest.raises(TypeError):
            GraphCompletion(number=1, delta={}, **identity, **fields)


def test_receipt_schema_requires_canonical_plan_conformance_fields():
    import yaml

    schema_file = FIXTURES.parents[2] / (
        ".github/skills/agent-contracts/references/receipt-step-delta-schema.yaml"
    )
    schema = yaml.safe_load(schema_file.read_text(encoding="utf-8"))
    delta = schema["schema"]["receipt"]["step_delta"]["fields"]
    assert delta["plan_conformance"]["required"] is True
    fields = delta["plan_conformance"]["fields"]
    assert fields["within_allowed_files"]["required"] is True
    assert fields["within_allowed_files"]["type"] == "boolean"
    assert fields["out_of_scope_files"]["required"] is True
    assert fields["out_of_scope_files"]["type"] == "list[string]"
    assert delta["technical_context_digest"]["type"] == "string"


@pytest.mark.parametrize(
    "case", json.loads(FIXTURES.read_text(encoding="utf-8"))["receipt_plan_conformance"], ids=lambda case: case["id"],
)
def test_shared_receipt_conformance_matches_canonical_cases(case):
    from governance_runner.routing.graph_policy import receipt_plan_conformance_reason

    assert receipt_plan_conformance_reason(case.get("input")) == case["expected"]


def _receipt_transition_cases():
    corpus = json.loads(FIXTURES.read_text(encoding="utf-8"))
    return corpus["receipt_plan_conformance"] + corpus["receipt_dispatch_mode"]


@pytest.mark.parametrize("case", _receipt_transition_cases(), ids=lambda case: case["id"])
def test_headless_completion_applies_receipt_policy_before_progress(case, tmp_path):
    from governance_runner.routing.model import GraphCompletion, GraphDispatch
    from governance_runner.routing.state_machine import _advance_compiled

    workflow = Workflow.TECHNICAL_ANALYSIS
    trace = "receipt-conformance"
    agent = "@arch-advisor"
    stage = {
        "n": 1, "step_id": "analysis", "agent": agent, "gate": "none", "agent_mode_contract": 1,
        "agent_mode": "solution", "agent_modes": {agent: "solution"}, "agent_skills": {agent: []},
        "mutates": case.get("mutates", False),
    }
    dispatch = GraphDispatch(
        root=tmp_path, workflow=workflow, trace=trace,
        pipeline={"etapas": [stage], "workflow_trace_id": trace},
    )
    state = Sessao(Fase.EM_WORKFLOW, workflow, 1, "arch-advisor", graph_dispatch=dispatch)

    def event(delta):
        completion = GraphCompletion(
            1, agent, delta, handoff_seq=1, agent_mode="solution", agent_mode_contract=1,
            step_id="analysis", workflow_trace_id=trace,
        )
        return Evento(origem="fixture", agente_solicitado="arch-advisor", graph_completion=completion)

    valid = {"mode": "readonly_analysis",
             "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []}}
    delta = {**valid, "mode": case.get("mode", valid["mode"])}
    if "input" in case:
        delta["plan_conformance"] = case["input"]
    if case.get("omit"):
        delta.pop("plan_conformance")

    if case["expected"] != "allowed":
        with pytest.raises(TransicaoInvalidaError, match=f'^{case["expected"]}$'):
            _advance_compiled(state, event(delta))
        assert state.graph_progress == 0
        assert state.graph_completed == ()
        assert state.graph_receipts == ()
    advanced = _advance_compiled(state, event(valid))
    assert advanced.graph_progress == 1
    assert dict(advanced.graph_completed)["analysis"]["agent"] == agent


def test_approval_without_time_evidence_is_denied() -> None:
    decision = decide_approval(
        scope_matches=True, expires_at=None, now=datetime.fromisoformat("2026-01-02T11:00:00Z")
    )
    assert not decision.allowed
    assert decision.reason_code == "approval_missing"
    assert decision.required_gate == "human_approval"


def test_plan_evidence_is_bounded_to_status_markers() -> None:
    decision = decide_operation(mutates=True, plan_required=True, plan_approved=True)
    assert decision.evidence == ("approved_plan_verified",)


def test_fixture_invalid_transition_exercises_existing_state_machine() -> None:
    case = next(item for item in CASES if item["id"] == "invalid_transition")
    workflow = Workflow.BUG_FIX
    spec = EtapaSpec(agent_permitidos=frozenset({"developer"}))
    transicoes = TabelaTransicao(etapas={(workflow, 3): spec}, catalogo=Catalogo())
    sessao = Sessao(Fase.EM_WORKFLOW, workflow, case["inputs"]["current_step"], "developer")
    with pytest.raises(TransicaoInvalidaError, match="R-050"):
        transicionar(
            sessao,
            Evento(
                origem="developer",
                agente_solicitado="developer",
                etapa_solicitada=case["inputs"]["requested_step"],
            ),
            transicoes,
        )


@pytest.mark.parametrize(
    "case", [item for item in CASES if "headless" in item.get("host_inputs", {})],
    ids=lambda case: case["id"]
)
def test_headless_permission_adapter_conforms_to_shared_fixture(case: dict) -> None:
    source = case["host_inputs"]["headless"]
    handler = construir_permission_handler_read_only(source["allowed_files"])
    result = handler(source["tool"], {"path": source["path"]})
    assert result.permitido is case["expected"]["allowed"]
    assert result.motivo == case["expected"]["reason_code"]


@pytest.mark.parametrize(
    "case", [item for item in CASES if item["policy"] == "handoff"], ids=lambda case: case["id"]
)
def test_headless_handoff_adapter_uses_host_actor_and_target(case: dict) -> None:
    data = case["inputs"]
    route = DecisaoRota(data["allowed_targets"][0], None, NivelRouting.RULE_BASED, 1.0)
    delegate = criar_delegar_tool(route, emissor_confiavel=data["actor"])
    payload = {
        "versao": "1.0",
        "para": data["payload_target"],
        "motivo": "auditoria",
        "emissor": {"nome": data["claimed_emitter"]},
        "contexto": {"solicitacao_original": "Auditar", "trabalho_realizado": "Seleção do destino"},
    }

    if case["expected"]["allowed"]:
        assert delegate(data["requested_target"], payload).para == data["requested_target"]
    else:
        with pytest.raises(DelegacaoNaoAutorizadaError, match=case["expected"]["reason_code"]):
            delegate(data["requested_target"], payload)
