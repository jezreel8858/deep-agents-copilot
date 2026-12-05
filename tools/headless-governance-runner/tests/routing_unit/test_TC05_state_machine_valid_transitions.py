"""TC-05: Transições lícitas cobrindo workflows canônicos na máquina de estados.

Valida o avanço sequencial lícito (etapa n -> etapa n+1) e o ciclo de vida completo
de pelo menos 3 dos 9 workflows canônicos usando a TabelaTransicao real compilada
a partir de .github/agents/routing-graph.yaml.
Subtask 12 do PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md.
"""

from __future__ import annotations

from functools import partial

import pytest

from governance_runner.routing.model import (
    Evento,
    Fase,
    Sessao,
    TabelaTransicao,
    TipoEvento,
    Workflow,
)
from governance_runner.routing.state_machine import transicionar

transicionar_projecao = partial(transicionar, projection_only=True)


class TestTC05StateMachineValidTransitions:
    """Testes de transições lícitas em workflows canônicos contra o grafo real."""

    def test_deve_transicionar_com_sucesso_ciclo_completo_workflow_bug_fix(
        self, tabela_real: TabelaTransicao
    ) -> None:
        """Workflow 1/3: WORKFLOW-BUG-FIX percorre sequencialmente as 5 etapas até conclusão."""
        # 1. Originação a partir do router (R-037)
        sessao_0 = Sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
        ev_1 = Evento(
            origem="usuario",
            tipo=TipoEvento.DECISAO_ROTEAMENTO,
            workflow_solicitado=Workflow.BUG_FIX,
            agente_solicitado="debugger",
        )
        s1 = transicionar_projecao(sessao_0, ev_1, tabela_real)
        assert s1.fase is Fase.EM_WORKFLOW
        assert s1.workflow is Workflow.BUG_FIX
        assert s1.etapa == 1
        assert s1.agente_ativo == "debugger"

        # 2. Avanço para etapa 2 (test-engineer)
        ev_2 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=2,
            agente_solicitado="test-engineer",
        )
        s2 = transicionar_projecao(s1, ev_2, tabela_real)
        assert s2.etapa == 2
        assert s2.agente_ativo == "test-engineer"

        # 3. Avanço para etapa 3 (arch-advisor)
        ev_3 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=3,
            agente_solicitado="arch-advisor",
        )
        s3 = transicionar_projecao(s2, ev_3, tabela_real)
        assert s3.etapa == 3
        assert s3.agente_ativo == "arch-advisor"

        # 4. Avanço para etapa 4 (developer)
        ev_4 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=4,
            agente_solicitado="developer",
        )
        s4 = transicionar_projecao(s3, ev_4, tabela_real)
        assert s4.etapa == 4
        assert s4.agente_ativo == "developer"

        # 5. Avanço para etapa 5 (test-engineer)
        ev_5 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=5,
            agente_solicitado="test-engineer",
        )
        s5 = transicionar_projecao(s4, ev_5, tabela_real)
        assert s5.etapa == 5
        assert s5.agente_ativo == "test-engineer"

        # 6. Avanço para etapa 6 (code-review)
        ev_6 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=6,
            agente_solicitado="code-review",
        )
        s6 = transicionar_projecao(s5, ev_6, tabela_real)
        assert s6.etapa == 6
        assert s6.agente_ativo == "code-review"

        # 7. Conclusão da última etapa reseta mandatoriamente para o router (R-052)
        ev_fim = Evento(
            origem="usuario",
            tipo=TipoEvento.CONCLUSAO_WORKFLOW,
            etapa_solicitada=6,
            agente_solicitado="code-review",
        )
        s_fim = transicionar_projecao(s6, ev_fim, tabela_real)
        assert s_fim.fase is Fase.ROUTER
        assert s_fim.workflow is None
        assert s_fim.etapa == 0
        assert s_fim.agente_ativo == "agent-router"

    def test_deve_transicionar_com_sucesso_ciclo_completo_workflow_refactoring(
        self, tabela_real: TabelaTransicao
    ) -> None:
        """Workflow 2/3: WORKFLOW-REFACTORING percorre sequencialmente as 5 etapas até conclusão."""
        # 1. Originação
        sessao_0 = Sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
        ev_1 = Evento(
            origem="usuario",
            tipo=TipoEvento.DECISAO_ROTEAMENTO,
            workflow_solicitado=Workflow.REFACTORING,
            agente_solicitado="docs-engineer",
        )
        s1 = transicionar_projecao(sessao_0, ev_1, tabela_real)
        assert s1.workflow is Workflow.REFACTORING
        assert s1.etapa == 1
        assert s1.agente_ativo == "docs-engineer"

        # 2. Etapa 2 (codegraph-engine)
        ev_2 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=2,
            agente_solicitado="codegraph-engine",
        )
        s2 = transicionar_projecao(s1, ev_2, tabela_real)
        assert s2.etapa == 2

        # 3. Etapa 3 (arch-advisor, modo refactoring_planning)
        ev_3 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=3,
            agente_solicitado="arch-advisor",
        )
        s3 = transicionar_projecao(s2, ev_3, tabela_real)
        assert s3.etapa == 3

        # 4. Etapa 4 (arch-advisor)
        ev_4 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=4,
            agente_solicitado="arch-advisor",
        )
        s4 = transicionar_projecao(s3, ev_4, tabela_real)
        assert s4.etapa == 4

        # 5. Etapa 5 (developer)
        ev_5 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=5,
            agente_solicitado="developer",
        )
        s5 = transicionar_projecao(s4, ev_5, tabela_real)
        assert s5.etapa == 5

        # 6. Etapa 6 (docs-engineer)
        ev_6 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=6,
            agente_solicitado="docs-engineer",
        )
        s6 = transicionar_projecao(s5, ev_6, tabela_real)
        assert s6.etapa == 6

        # 7. Conclusão
        ev_fim = Evento(
            origem="usuario",
            tipo=TipoEvento.CONCLUSAO_WORKFLOW,
            etapa_solicitada=6,
            agente_solicitado="docs-engineer",
        )
        s_fim = transicionar_projecao(s6, ev_fim, tabela_real)
        assert s_fim.fase is Fase.ROUTER
        assert s_fim.workflow is None

    def test_deve_transicionar_com_sucesso_ciclo_completo_workflow_release_readiness(
        self, tabela_real: TabelaTransicao
    ) -> None:
        """Workflow 3/3: WORKFLOW-RELEASE-READINESS percorre sequencialmente as 5 etapas."""
        # 1. Originação
        sessao_0 = Sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
        ev_1 = Evento(
            origem="usuario",
            tipo=TipoEvento.DECISAO_ROTEAMENTO,
            workflow_solicitado=Workflow.RELEASE_READINESS,
            agente_solicitado="arch-advisor",
        )
        s1 = transicionar_projecao(sessao_0, ev_1, tabela_real)
        assert s1.workflow is Workflow.RELEASE_READINESS
        assert s1.etapa == 1

        # 2. Etapa 2 (preflight de banco pelo code-review)
        ev_2 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=2,
            agente_solicitado="code-review",
        )
        s2 = transicionar_projecao(s1, ev_2, tabela_real)
        assert s2.etapa == 2
        assert s2.agente_ativo == "code-review"

        # 3. Etapa 3 (security-reviewer)
        ev_3 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=3,
            agente_solicitado="security-reviewer",
        )
        s3 = transicionar_projecao(s2, ev_3, tabela_real)
        assert s3.etapa == 3

        # 4. Etapa 4 (pr-gatekeeper)
        ev_4 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=4,
            agente_solicitado="pr-gatekeeper",
        )
        s4 = transicionar_projecao(s3, ev_4, tabela_real)
        assert s4.etapa == 4

        # 5. Etapa 5 (code-review)
        ev_5 = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=5,
            agente_solicitado="code-review",
        )
        s5 = transicionar_projecao(s4, ev_5, tabela_real)
        assert s5.etapa == 5

        # 6. Conclusão
        ev_fim = Evento(
            origem="usuario",
            tipo=TipoEvento.CONCLUSAO_WORKFLOW,
            etapa_solicitada=5,
            agente_solicitado="code-review",
        )
        s_fim = transicionar_projecao(s5, ev_fim, tabela_real)
        assert s_fim.fase is Fase.ROUTER

    def test_deve_permitir_permanencia_na_mesma_etapa_com_agente_valido(
        self, tabela_real: TabelaTransicao
    ) -> None:
        """Permanecer na mesma etapa (etapa_solicitada == sessao.etapa) é transição lícita (R-050)."""
        # Arrange
        sessao = Sessao(
            fase=Fase.EM_WORKFLOW,
            workflow=Workflow.BUG_FIX,
            etapa=1,
            agente_ativo="debugger",
        )
        evento = Evento(
            origem="usuario",
            tipo=TipoEvento.AVANCO_ETAPA,
            etapa_solicitada=1,
            agente_solicitado="debugger",
        )

        # Act
        nova = transicionar_projecao(sessao, evento, tabela_real)

        # Assert
        assert nova.etapa == 1
        assert nova.fase is Fase.EM_WORKFLOW
        assert nova.agente_ativo == "debugger"


def test_headless_scoped_dispatch_requires_graph_receipt(tabela_real):
    from pathlib import Path
    from governance_runner.routing.model import GraphCompletion, GraphDispatch
    from governance_runner.routing.state_machine import TransicaoInvalidaError

    stage = {"n": 1, "nome": "graph_grounding", "agent": "@codegraph-engine", "gate": "none",
             "graph_requirement": {"level": "required", "mode": "context_grounding", "project": "api"}}
    pipeline = {"etapas": [stage], "ordem_execucao": [1]}
    dispatch = GraphDispatch(Path.cwd(), Workflow.BUG_FIX, pipeline)
    start = Evento(origem="usuario", tipo=TipoEvento.DECISAO_ROTEAMENTO, workflow_solicitado=Workflow.BUG_FIX,
                   agente_solicitado="codegraph-engine", graph_dispatch=dispatch)
    session = Sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
    started = transicionar_projecao(session, start, tabela_real)
    with pytest.raises(TransicaoInvalidaError, match="graph_evidence_required"):
        transicionar_projecao(started, Evento(origem="usuario", agente_solicitado="codegraph-engine",
                                     graph_completion=GraphCompletion(1, "@codegraph-engine", {})), tabela_real)


def test_headless_compiles_and_replans_from_the_checkout(tabela_real):
    from pathlib import Path

    from governance_runner.routing.model import GraphCompletion
    from governance_runner.routing.state_machine import TransicaoInvalidaError

    root = next(parent for parent in Path(__file__).resolve().parents if (parent / ".github/agents/workflows").is_dir())
    session = Sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
    with pytest.raises(TransicaoInvalidaError, match="graph_policy_unavailable"):
        transicionar(session, Evento(
            origem="usuario", tipo=TipoEvento.DECISAO_ROTEAMENTO, workflow_solicitado=Workflow.BUG_FIX,
            agente_solicitado="debugger",
        ), tabela_real)
    started = transicionar(session, Evento(
        origem="usuario", tipo=TipoEvento.DECISAO_ROTEAMENTO, workflow_solicitado=Workflow.BUG_FIX,
        agente_solicitado="debugger", workflow_root=root, execution_profile="FAST", workflow_trace_id="headless-rediscovery",
    ), tabela_real)
    assert started.graph_dispatch.pipeline["etapas"][0]["nome"] == "triagem_rca"
    assert started.graph_dispatch.pipeline["template_version"] == 3
    with pytest.raises(TransicaoInvalidaError, match="graph_step_out_of_order"):
        transicionar(started, Evento(origem="usuario", agente_solicitado="debugger"), tabela_real)
    def receipt(current, number, delta=None):
        stage = current.graph_dispatch.pipeline["etapas"][number - 1]
        return GraphCompletion(number, stage["agent"], delta or {}, handoff_seq=number,
                               agent_mode=stage["agent_mode"], agent_mode_contract=stage["agent_mode_contract"],
                               step_id=stage["step_id"], workflow_trace_id=current.graph_dispatch.trace)

    replanned = transicionar(started, Evento(
        origem="usuario", agente_solicitado="debugger", graph_completion=receipt(started, 1, {
            "structural_observation": {"project": "api", "endpoints": ["GET /orders"]},
        }),
    ), tabela_real)
    assert replanned.graph_progress == 1
    assert replanned.agente_ativo == "codegraph-engine"
    assert replanned.graph_dispatch.profile == "FAST"
    stages = replanned.graph_dispatch.pipeline["etapas"]
    assert replanned.agent_mode == "architecture_analysis"
    assert replanned.graph_dispatch.trace == "headless-rediscovery"
    assert [stage["step_id"] for stage in stages[:3]] == [
        "triagem_rca.pre_grounding", "graph_grounding", "triagem_rca",
    ]
    with pytest.raises(TransicaoInvalidaError, match="graph_evidence_required"):
        transicionar(replanned, Evento(
            origem="usuario", agente_solicitado="codegraph-engine",
            graph_completion=receipt(replanned, 2),
        ), tabela_real)


def test_headless_uses_host_project_and_verifies_non_code_basis(tabela_real):
    from dataclasses import replace
    from pathlib import Path

    from governance_runner.routing.state_machine import TransicaoInvalidaError

    root = next(parent for parent in Path(__file__).resolve().parents if (parent / ".github/agents/workflows").is_dir())
    session = Sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
    request = Evento(origem="host", tipo=TipoEvento.DECISAO_ROTEAMENTO, workflow_solicitado=Workflow.BUG_FIX,
                     workflow_root=root, execution_profile="STANDARD", authorized_project="api",
                     structural={"kind": "unknown"})
    known = transicionar(session, request, tabela_real)
    assert known.agente_ativo == "codegraph-engine"
    assert known.graph_dispatch.scope["project"] == "api"

    declared = replace(request, structural={"kind": "runtime", "non_code_basis": "environment_only"})
    scoped = transicionar(session, declared, tabela_real)
    assert scoped.agente_ativo == "codegraph-engine"
    confirmed = transicionar(session, replace(declared, verified_non_code_basis="environment_only"), tabela_real)
    assert confirmed.agente_ativo == "debugger"
    with pytest.raises(TransicaoInvalidaError, match="structural_project_changed"):
        transicionar(confirmed, Evento(origem="host", tipo=TipoEvento.REPLANEJAMENTO_ESTRUTURAL,
                                      authorized_project="other"), tabela_real)


def test_capability_completion_is_bound_to_headless_dispatch(tmp_path, monkeypatch):
    from dataclasses import replace

    from governance_runner.routing import state_machine
    from governance_runner.routing.model import Evento, Fase, GraphCompletion, GraphDispatch, Sessao, Workflow

    workflow = next(iter(Workflow))
    stage = {
        "n": 1, "step_id": "intake", "agent": "@arch-advisor", "gate": "none",
        "agent_mode": "requirements", "agent_mode_contract": 1,
        "agent_modes": {"@arch-advisor": "requirements"},
    }
    dispatch = GraphDispatch(root=tmp_path, workflow=workflow, pipeline={"etapas": [stage]}, trace="bound")
    session = Sessao(Fase.EM_WORKFLOW, workflow, 1, "arch-advisor", graph_dispatch=dispatch)
    monkeypatch.setattr(state_machine, "validate_step", lambda *args, **kw: {"reasonCode": "allowed"})

    def event(completion):
        return Evento(origem="fixture", agente_solicitado="arch-advisor", graph_completion=completion)

    legacy = GraphCompletion(1, "@arch-advisor", {}, handoff_seq=1)
    with pytest.raises(state_machine.TransicaoInvalidaError, match="receipt_mode_mismatch"):
        state_machine._advance_compiled(session, event(legacy))
    valid = replace(legacy, agent_mode="requirements", agent_mode_contract=1,
                    step_id="intake", workflow_trace_id="bound")
    with pytest.raises(state_machine.TransicaoInvalidaError, match="receipt_mode_mismatch"):
        state_machine._advance_compiled(session, event(replace(valid, workflow_trace_id="other")))
    advanced = state_machine._advance_compiled(session, event(valid))
    assert advanced.graph_progress == 1
    assert state_machine._advance_compiled(advanced, event(valid)) is advanced
    with pytest.raises(state_machine.TransicaoInvalidaError, match="receipt_replay_conflict"):
        state_machine._advance_compiled(advanced, event(replace(valid, delta={"different": True})))


@pytest.mark.parametrize(
    ("effect_class", "blocked_reason"),
    [
        ("read_only", None),
        ("documentation_write", "fast_profile_recheck_required"),
        ("unexpected_effect", "stage_effect_unavailable"),
    ],
)
def test_runner_fast_cannot_dispatch_compiled_effect(tabela_real, effect_class, blocked_reason):
    from dataclasses import replace
    from pathlib import Path

    from governance_runner.routing.model import GraphCompletion
    from governance_runner.routing.state_machine import TransicaoInvalidaError

    root = next(parent for parent in Path(__file__).resolve().parents if (parent / ".github/agents/workflows").is_dir())
    session = transicionar(Sessao(Fase.ROUTER, None, 0, "agent-router"), Evento(
        origem="fixture", tipo=TipoEvento.DECISAO_ROTEAMENTO, workflow_solicitado=Workflow.BUG_FIX,
        workflow_root=root, execution_profile="FAST", workflow_trace_id="fast-effect",
    ), tabela_real)
    dispatch = session.graph_dispatch
    first, *remaining = dispatch.pipeline["etapas"]
    assert not first.get("mutates")
    stage = {**first, "effect_class": effect_class}
    pipeline = {**dispatch.pipeline, "etapas": [stage, *remaining]}
    session = replace(session, graph_dispatch=replace(dispatch, pipeline=pipeline))
    event = Evento(origem="fixture", agente_solicitado=session.agente_ativo, graph_completion=GraphCompletion(
        1, stage["agent"], {}, handoff_seq=1, agent_mode=stage["agent_mode"],
        agent_mode_contract=stage["agent_mode_contract"], step_id=stage["step_id"],
        workflow_trace_id=dispatch.trace,
    ))
    if blocked_reason is None:
        assert transicionar(session, event, tabela_real).graph_progress == 1
    else:
        with pytest.raises(TransicaoInvalidaError, match=blocked_reason):
            transicionar(session, event, tabela_real)
        assert session.graph_progress == 0
        assert session.graph_completed == ()


def test_runner_critical_completion_corpus(tabela_real):
    import json
    from dataclasses import asdict
    from hashlib import sha256
    from pathlib import Path

    from governance_runner.routing.graph_policy import graph_json
    from governance_runner.routing.model import GraphCompletion
    from governance_runner.routing.state_machine import TransicaoInvalidaError

    root = next(parent for parent in Path(__file__).resolve().parents if (parent / ".github/agents/workflows").is_dir())
    cases = json.loads((root / "tests/fixtures/governance_receipt_critical_cases.json").read_text(encoding="utf-8"))["receipts"]
    start = Sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
    pending = transicionar(start, Evento(
        origem="fixture", tipo=TipoEvento.DECISAO_ROTEAMENTO, workflow_solicitado=Workflow.BUG_FIX,
        agente_solicitado="debugger", workflow_root=root, execution_profile="FAST",
        workflow_trace_id="runner-critical-corpus",
    ), tabela_real)
    stage = pending.graph_dispatch.pipeline["etapas"][0]
    keys = {
        "agent": "agent", "n": "number", "handoff_seq": "handoff_seq", "agent_mode": "agent_mode",
        "agent_mode_contract": "agent_mode_contract", "step_id": "step_id",
        "workflow_trace_id": "workflow_trace_id", "step_delta": "delta",
    }
    base = dict(number=stage["n"], agent=stage["agent"], delta={}, handoff_seq=stage["n"],
                agent_mode=stage["agent_mode"], agent_mode_contract=stage["agent_mode_contract"],
                step_id=stage["step_id"], workflow_trace_id=pending.graph_dispatch.trace)
    before = graph_json(pending.graph_dispatch.pipeline)
    for case in cases:
        if "runner" not in case:
            continue  # The Runner consumes typed completions, not YAML or negative receipt fields.
        fields = base | {keys[k]: v for k, v in case.get("receipt", {}).items()}
        event = Evento(origem="fixture", agente_solicitado=pending.agente_ativo,
                       graph_completion=GraphCompletion(**fields))
        if case["runner"] == "allowed":
            completed = transicionar(pending, event, tabela_real)
            assert completed.graph_progress == 1
            accepted = dict(completed.graph_completed)[stage["step_id"]]
            digest = sha256(graph_json(asdict(event.graph_completion)).encode("ascii")).hexdigest()
            assert accepted["receipt_digest"] == digest
            assert transicionar(completed, event, tabela_real) is completed
        else:
            with pytest.raises(TransicaoInvalidaError, match=case["runner"]):
                transicionar(pending, event, tabela_real)
        assert pending.graph_progress == 0 and not pending.graph_completed
        assert graph_json(pending.graph_dispatch.pipeline) == before
