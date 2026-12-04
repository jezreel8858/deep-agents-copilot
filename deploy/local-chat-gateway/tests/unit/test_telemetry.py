"""Testes unitários para `telemetry` (emissão OTLP GenAI Semconv v1.41+)."""

from __future__ import annotations

import asyncio
import json
from unittest.mock import MagicMock, patch

import pytest

from governance_runner.execution_profile import POLICY_VERSION, RiskEvidence, assess_execution
from local_chat_gateway.telemetry import (
    _build_otlp_payload,
    emit_chat_trace,
    emit_governance_health_check_span,
    emit_governance_route_span,
    emit_governance_workflow_transition_span,
)


def test_build_otlp_payload_estrutura_semconv() -> None:
    """Valida geracao correta de payload OTLP JSON com Semconv v1.41+."""
    payload = _build_otlp_payload(
        trace_id="trace123",
        root_span_id="span123",
        session_id="session-test",
        prompt="Pergunta do usuario",
        response_text="Resposta do modelo",
        tools_executed=["str_replace_editor", "grep"],
        start_time_ns=1000,
        end_time_ns=2000,
    )

    resource_spans = payload["resourceSpans"]
    assert len(resource_spans) == 1
    spans = resource_spans[0]["scopeSpans"][0]["spans"]

    root, = spans
    assert root["name"] == "chat: deep-agents/router"
    attrs = {a["key"]: a["value"] for a in root["attributes"]}
    assert attrs["gen_ai.operation.name"] == {"stringValue": "chat"}
    assert attrs["gen_ai.conversation.id"] == {"stringValue": "session-test"}
    assert attrs["gen_ai.agent.name"] == {"stringValue": "agent-router"}
    assert attrs["gen_ai.provider.name"] == {"stringValue": "github-copilot"}
    assert attrs["deep_agents.chat.reported_tool_names"] == {
        "stringValue": "str_replace_editor, grep"
    }


@pytest.mark.asyncio
async def test_emit_chat_trace_noop_quando_endpoint_vazio() -> None:
    """Quando endpoint e None ou vazio, emit_chat_trace nao faz nada."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        await emit_chat_trace(
            None,
            session_id="sessao",
            prompt="oi",
            response_text="ola",
            tools_executed=[],
            start_time_ns=1000,
        )
        mock_dispatch.assert_not_called()


@pytest.mark.asyncio
async def test_emit_chat_trace_dispara_quando_endpoint_presente() -> None:
    """Quando endpoint esta configurado, despacha payload para o worker."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        await emit_chat_trace(
            "http://otel-collector:4318",
            session_id="sessao",
            prompt="oi",
            response_text="ola",
            tools_executed=["view"],
            start_time_ns=1000,
        )
        # Permite que o executor do event loop rode
        await asyncio.sleep(0.01)
        mock_dispatch.assert_called_once()
        args = mock_dispatch.call_args[0]
        assert args[0] == "http://otel-collector:4318"
        assert "resourceSpans" in args[1]


def test_resolve_candidate_endpoints_traduz_localhost() -> None:
    """Valida resolucao de 127.0.0.1 para otel-collector e host.docker.internal."""
    from local_chat_gateway.telemetry import _resolve_candidate_endpoints

    cand = _resolve_candidate_endpoints("http://127.0.0.1:4318")
    assert cand == [
        "http://otel-collector:4318",
        "http://host.docker.internal:4318",
        "http://127.0.0.1:4318",
    ]

    cand_ext = _resolve_candidate_endpoints("https://meu-coletor.remoto:4318")
    assert cand_ext == ["https://meu-coletor.remoto:4318"]


def test_build_otlp_payload_usa_agent_name_dinamico_quando_fornecido() -> None:
    """T7/PR-7: `agent_name` parametrizavel substitui o hard-code de
    `gen_ai.agent.name`."""
    payload = _build_otlp_payload(
        trace_id="trace123",
        root_span_id="span123",
        session_id="session-test",
        prompt="Pergunta do usuario",
        response_text="Resposta do modelo",
        tools_executed=[],
        start_time_ns=1000,
        end_time_ns=2000,
        agent_name="python-developer",
    )

    root = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
    attrs = {a["key"]: a["value"]["stringValue"] for a in root["attributes"]}
    assert attrs["gen_ai.agent.name"] == "python-developer"


def test_build_otlp_payload_default_agent_name_preserva_regressao() -> None:
    """Regressao (T7/PR-7): sem `agent_name`, o default continua "agent-router"."""
    payload = _build_otlp_payload(
        trace_id="trace123",
        root_span_id="span123",
        session_id="session-test",
        prompt="oi",
        response_text="ola",
        tools_executed=[],
        start_time_ns=1000,
        end_time_ns=2000,
    )

    root = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
    attrs = {a["key"]: a["value"]["stringValue"] for a in root["attributes"]}
    assert attrs["gen_ai.agent.name"] == "agent-router"


@pytest.mark.asyncio
async def test_emit_chat_trace_repassa_agent_name_dinamico() -> None:
    """T7/PR-7: `emit_chat_trace` aceita `agent_name` e propaga ao payload."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        await emit_chat_trace(
            "http://otel-collector:4318",
            session_id="sessao",
            prompt="oi",
            response_text="ola",
            tools_executed=[],
            start_time_ns=1000,
            agent_name="security-reviewer",
        )
        await asyncio.sleep(0.01)
        mock_dispatch.assert_called_once()
        payload = mock_dispatch.call_args[0][1]
        root = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
        attrs = {a["key"]: a["value"]["stringValue"] for a in root["attributes"]}
        assert attrs["gen_ai.agent.name"] == "security-reviewer"


# ---------------------------------------------------------------------------
# T7/PR-7 — spans customizados de governanca (deep_agents.*)
# ---------------------------------------------------------------------------


def _atributos_do_unico_span(payload: dict[str, object]) -> dict[str, object]:
    resource_spans = payload["resourceSpans"]
    span = resource_spans[0]["scopeSpans"][0]["spans"][0]  # type: ignore[index]
    return {a["key"]: a["value"] for a in span["attributes"]}


@pytest.mark.asyncio
async def test_emit_governance_health_check_span_emite_atributos_deep_agents() -> None:
    """Valida atributos `deep_agents.health.*` do span `governance.health_check`."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        await emit_governance_health_check_span(
            "http://otel-collector:4318",
            session_id="healthz",
            graph_ok=True,
            sdk_token_ok=False,
            collector_ok=True,
            budget_ok=True,
        )
        await asyncio.sleep(0.01)
        mock_dispatch.assert_called_once()
        payload = mock_dispatch.call_args[0][1]
        span = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
        assert span["name"] == "governance.health_check"
        attrs = _atributos_do_unico_span(payload)
        assert attrs["deep_agents.health.graph_ok"] == {"boolValue": True}
        assert attrs["deep_agents.health.sdk_token_ok"] == {"boolValue": False}
        assert attrs["deep_agents.health.collector_ok"] == {"boolValue": True}
        assert attrs["deep_agents.health.budget_ok"] == {"boolValue": True}


@pytest.mark.asyncio
async def test_emit_governance_route_span_emite_atributos_deep_agents() -> None:
    """Valida atributos `deep_agents.routing.*` do span `governance.route`."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        await emit_governance_route_span(
            "http://otel-collector:4318",
            session_id="sessao-1",
            escolhido="python-developer",
            workflow="WORKFLOW-FEATURE-DEVELOPMENT",
            nivel="rule_based",
            score=0.95,
            drift_detectado=False,
            risk_assessment=assess_execution(RiskEvidence()),
        )
        await asyncio.sleep(0.01)
        mock_dispatch.assert_called_once()
        payload = mock_dispatch.call_args[0][1]
        span = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
        assert span["name"] == "governance.route"
        attrs = _atributos_do_unico_span(payload)
        assert attrs["deep_agents.routing.escolhido"] == {
            "stringValue": "python-developer"
        }
        assert attrs["deep_agents.routing.workflow"] == {
            "stringValue": "WORKFLOW-FEATURE-DEVELOPMENT"
        }
        assert attrs["deep_agents.routing.nivel"] == {"stringValue": "rule_based"}
        assert attrs["deep_agents.routing.score"] == {"doubleValue": 0.95}
        assert attrs["deep_agents.routing.drift_detectado"] == {"boolValue": False}
        assert attrs["governance.execution.profile"] == {"stringValue": "STRICT"}
        assert attrs["governance.risk.level"] == {"stringValue": "UNKNOWN"}
        assert attrs["governance.risk.assessment_status"] == {"stringValue": "PROVISIONAL"}
        assert attrs["governance.risk.reason_codes"] == {"stringValue": "INSUFFICIENT_EVIDENCE"}
        assert attrs["governance.policy.version"] == {"stringValue": POLICY_VERSION}


@pytest.mark.asyncio
async def test_emit_governance_route_span_omite_nivel_score_quando_none() -> None:
    """Quando nao houve re-roteamento, `nivel`/`score` (`None`) sao omitidos."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        await emit_governance_route_span(
            "http://otel-collector:4318",
            session_id="sessao-1",
            escolhido="python-developer",
            workflow=None,
            nivel=None,
            score=None,
            drift_detectado=False,
        )
        await asyncio.sleep(0.01)
        payload = mock_dispatch.call_args[0][1]
        attrs = _atributos_do_unico_span(payload)
        assert "deep_agents.routing.nivel" not in attrs
        assert "deep_agents.routing.score" not in attrs
        assert "deep_agents.routing.workflow" not in attrs
        assert "governance.execution.profile" not in attrs


@pytest.mark.asyncio
async def test_emit_workflow_transition_span_atributos_deep_agents() -> None:
    """Valida atributos `deep_agents.workflow.*` do span
    `governance.workflow_transition`."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        await emit_governance_workflow_transition_span(
            "http://otel-collector:4318",
            session_id="sessao-1",
            fase_origem="router",
            fase_destino="em_workflow",
            etapa=1,
            aprovacao_checkpoint=False,
        )
        await asyncio.sleep(0.01)
        mock_dispatch.assert_called_once()
        payload = mock_dispatch.call_args[0][1]
        span = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
        assert span["name"] == "governance.workflow_transition"
        attrs = _atributos_do_unico_span(payload)
        assert attrs["deep_agents.workflow.fase_origem"] == {"stringValue": "router"}
        assert attrs["deep_agents.workflow.fase_destino"] == {
            "stringValue": "em_workflow"
        }
        assert attrs["deep_agents.workflow.etapa"] == {"intValue": "1"}
        assert attrs["deep_agents.workflow.aprovacao_checkpoint"] == {
            "boolValue": False
        }
        assert "error.type" not in attrs


@pytest.mark.asyncio
async def test_emit_workflow_transition_span_inclui_error_type_na_falha() -> None:
    """Quando a transicao falha, `error.type` (namespace padrao OTel) e incluido."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        await emit_governance_workflow_transition_span(
            "http://otel-collector:4318",
            session_id="sessao-1",
            fase_origem="em_workflow",
            fase_destino="em_workflow",
            etapa=2,
            aprovacao_checkpoint=False,
            error_type="TransicaoInvalidaError",
        )
        await asyncio.sleep(0.01)
        payload = mock_dispatch.call_args[0][1]
        attrs = _atributos_do_unico_span(payload)
        assert attrs["error.type"] == {"stringValue": "TransicaoInvalidaError"}


@pytest.mark.asyncio
async def test_emit_governance_health_check_span_noop_quando_endpoint_vazio() -> None:
    """Sem `endpoint` configurado, nenhum span customizado e despachado (no-op)."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        await emit_governance_health_check_span(
            None,
            session_id="healthz",
            graph_ok=True,
            sdk_token_ok=True,
            collector_ok=True,
            budget_ok=True,
        )
        mock_dispatch.assert_not_called()


# ---------------------------------------------------------------------------
# Bug real de producao (2026-10-01): "muitos dados ausentes no Langfuse" —
# spans customizados (scope.name="local_chat_gateway") apareciam com
# Input/Output/Cost/Provided Model Name sempre "—" no dashboard, enquanto o
# span nativo do SDK (scope.name="github.copilot") exibia esses dados
# corretamente. Causa raiz confirmada via pesquisa da documentacao oficial
# do Langfuse (OTel ingestion v4, langfuse.com/integrations/native/
# opentelemetry): (1) `gen_ai.prompt`/`gen_ai.completion` como string plana
# NAO e o formato que o parser `extractInputAndOutput` reconhece (ele espera
# `gen_ai.prompt.<n>.*` indexado, convencao OpenLLMetry/Traceloop, ou os
# atributos nativos Langfuse); (2) sem `gen_ai.request.model`, o span nunca e
# classificado como "generation" (fica como "span" generico, sem Cost/Model);
# (3) para instrumentacao MANUAL (nosso caso), a documentacao recomenda
# explicitamente `langfuse.observation.input`/`langfuse.observation.output`/
# `langfuse.observation.type` -- atributos que SEMPRE tem precedencia sobre
# as convencoes `gen_ai.*` genericas.
# ---------------------------------------------------------------------------


def test_build_otlp_payload_inclui_atributos_langfuse_observation_no_root() -> None:
    """Root span (chat) inclui `langfuse.observation.input/output/type` e
    `gen_ai.request.model`/`gen_ai.response.finish_reason` -- necessarios
    para o Langfuse classificar o span como Generation com Input/Output/
    Model Name populados."""
    payload = _build_otlp_payload(
        trace_id="trace123",
        root_span_id="span123",
        session_id="session-test",
        prompt="Pergunta do usuario",
        response_text="Resposta do modelo",
        tools_executed=[],
        start_time_ns=1000,
        end_time_ns=2000,
        model="claude-sonnet-5",
    )

    root = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
    attrs = {a["key"]: a["value"] for a in root["attributes"]}
    assert attrs["langfuse.observation.type"] == {"stringValue": "generation"}
    assert attrs["langfuse.observation.input"] == {
        "stringValue": "Pergunta do usuario"
    }
    assert attrs["langfuse.observation.output"] == {
        "stringValue": "Resposta do modelo"
    }
    assert attrs["gen_ai.request.model"] == {"stringValue": "claude-sonnet-5"}
    assert attrs["gen_ai.response.finish_reason"] == {"stringValue": "stop"}


def test_build_otlp_payload_model_default_quando_nao_informado() -> None:
    """Sem `model` explicito (SDK usa default interno), `gen_ai.request.model`
    e emitido como "auto" -- nunca omitido (precisamos do marcador de
    Generation mesmo sem saber o modelo real resolvido pelo SDK)."""
    payload = _build_otlp_payload(
        trace_id="trace123",
        root_span_id="span123",
        session_id="session-test",
        prompt="oi",
        response_text="ola",
        tools_executed=[],
        start_time_ns=1000,
        end_time_ns=2000,
    )
    root = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
    attrs = {a["key"]: a["value"] for a in root["attributes"]}
    assert attrs["gen_ai.request.model"] == {"stringValue": "auto"}


def _payload_com_relatos(names: list[str]) -> dict:
    return _build_otlp_payload(
        trace_id="trace123",
        root_span_id="span123",
        session_id="session-test",
        prompt="oi",
        response_text="ola",
        tools_executed=names,
        start_time_ns=1000,
        end_time_ns=2000,
    )


def _span_e_atributos(payload: dict) -> tuple[dict, dict]:
    root, = payload["resourceSpans"][0]["scopeSpans"][0]["spans"]
    return root, {item["key"]: item["value"] for item in root["attributes"]}


def test_build_otlp_payload_preserva_nomes_do_sdk_sem_inventar_execucao() -> None:
    payload = _payload_com_relatos([
        "ctx_search", "mcp_context-mode_ctx_search", "context-mode/ctx_search",
        "governance-receipt/validate_step_receipt", "context-mode-ctx_resume",
        "subagent:developer", "grep", "grep",
        "/private/file", "context-mode/../ctx_search", "https://host/ctx_search",
        "grep -r dados", '{"tool":"grep"}', "context-mode/*",
    ])
    root, attrs = _span_e_atributos(payload)
    assert attrs["deep_agents.chat.reported_tool_names"] == {
        "stringValue": "context-mode/ctx_search, governance-receipt/validate_step_receipt, "
                       "context-mode/ctx_resume, subagent:developer, grep"
    }
    assert "tool.execution.status" not in attrs
    assert root["startTimeUnixNano"] == "1000"
    assert root["endTimeUnixNano"] == "2000"


def test_relatos_sensiveis_nao_entram_no_payload_otlp_serializado() -> None:
    from local_chat_gateway.telemetry import _dispatch_http

    synthetic_sensitive = [
        "ghp_" + "a9" * 18,
        "github_pat_" + "a9" * 40,
        "sk-proj-" + "a9" * 18,
        "sk-lf-" + "a9" * 18,
        "pk-lf-" + "a9" * 18,
        "eyJhbGciOiJub25lIn0.eyJzdWIiOiJmaXh0dXJlIn0.invalidSignature",
        "AKIA" + "TEST1234" * 2,
        "aB9c" * 10,
        "fixture_customer_private_reference",
        "mcp_context-mode_" + "b7" * 20,
        "subagent:" + "c3" * 20,
    ]
    payload = _payload_com_relatos(["grep", *synthetic_sensitive])
    response = MagicMock()
    response.__enter__.return_value.status = 200
    with patch("local_chat_gateway.telemetry.urllib.request.urlopen", return_value=response) as send:
        _dispatch_http("http://otel-collector:4318", payload)
    send.assert_called_once()
    request = send.call_args.args[0]
    serialized = request.data.decode()
    assert all(value not in serialized for value in synthetic_sensitive)
    _, attrs = _span_e_atributos(json.loads(serialized))
    assert attrs["deep_agents.chat.reported_tool_names"] == {"stringValue": "grep"}


@pytest.mark.parametrize("names", [[], ["desconhecida", "a" * 129]])
def test_build_otlp_payload_omite_relatos_sem_nome_conhecido(names: list[str]) -> None:
    _, attrs = _span_e_atributos(_payload_com_relatos(names))
    assert "deep_agents.chat.reported_tool_names" not in attrs


def test_build_otlp_payload_limita_nomes_distintos_mantendo_ordem(monkeypatch, tmp_path) -> None:
    from types import SimpleNamespace

    from local_chat_gateway import telemetry

    names = [f"tool_{index}" for index in range(20)]
    long_name = "tool_" + "a" * 125
    monkeypatch.setattr(telemetry, "get_settings", lambda: SimpleNamespace(governance_github_dir=tmp_path))
    monkeypatch.setattr(telemetry, "descobrir_custom_agents", lambda _: [
        {"name": "developer", "tools": [*names, long_name]}
    ])
    _, attrs = _span_e_atributos(_payload_com_relatos(
        ["desconhecida", long_name, names[0], names[0], *names[1:]]
    ))
    assert attrs["deep_agents.chat.reported_tool_names"] == {"stringValue": ", ".join(names[:16])}


@pytest.mark.asyncio
async def test_emit_chat_trace_preserva_turno_se_catalogo_estiver_indisponivel() -> None:
    with (
        patch("local_chat_gateway.telemetry._catalog_tool_labels", side_effect=OSError("fixture")),
        patch("local_chat_gateway.telemetry._schedule_background_dispatch") as schedule,
    ):
        await emit_chat_trace(
            "http://otel-collector:4318",
            session_id="sessao",
            prompt="oi",
            response_text="ola",
            tools_executed=["grep"],
            start_time_ns=1000,
        )

    schedule.assert_called_once()
    root, attrs = _span_e_atributos(schedule.call_args.args[1])
    assert root["startTimeUnixNano"] == "1000"
    assert "deep_agents.chat.reported_tool_names" not in attrs


@pytest.mark.asyncio
async def test_emit_chat_trace_repassa_model_para_payload() -> None:
    """`emit_chat_trace` aceita `model` e propaga a `gen_ai.request.model`."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        await emit_chat_trace(
            "http://otel-collector:4318",
            session_id="sessao",
            prompt="oi",
            response_text="ola",
            tools_executed=[],
            start_time_ns=1000,
            model="claude-sonnet-5",
        )
        await asyncio.sleep(0.01)
        mock_dispatch.assert_called_once()
        payload = mock_dispatch.call_args[0][1]
        root = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
        attrs = {a["key"]: a["value"] for a in root["attributes"]}
        assert attrs["gen_ai.request.model"] == {"stringValue": "claude-sonnet-5"}


def test_governance_custom_spans_marcados_como_event_type() -> None:
    """Spans customizados de governanca (`_build_custom_span_payload`) recebem
    `langfuse.observation.type=event` -- decisoes instantaneas, nao generations
    nem spans de duracao real."""
    from local_chat_gateway.telemetry import _build_custom_span_payload

    payload = _build_custom_span_payload(
        trace_id="trace123",
        span_id="span123",
        session_id="sessao-1",
        span_name="governance.route",
        attributes=[],
        start_time_ns=1000,
        end_time_ns=1000,
    )
    span = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
    attrs = {a["key"]: a["value"] for a in span["attributes"]}
    assert attrs["langfuse.observation.type"] == {"stringValue": "event"}


# ---------------------------------------------------------------------------
# Bug real de producao (2026-10-01, Addendum 4): spans emitidos a partir de
# requisicoes REAIS via /v1/chat/completions (governance.route/workflow_
# transition/chat root) eram perdidos de forma intermitente -- testes
# manuais isolados (script asyncio.run() dedicado, fora do processo Uvicorn)
# sempre funcionavam, mas o mesmo codigo rodando dentro do servidor
# persistente falhava sem erro visivel. Causa suspeita: `loop.run_in_
# executor(...)` descartado sem nenhuma referencia mantida (anti-padrao
# documentado do proprio asyncio -- "the event loop only keeps a weak
# reference"; Future pode ser coletado pelo GC antes de concluir). Corrigido
# com `_schedule_background_dispatch`, que retem o Future em um set
# module-level ate sua conclusao (`add_done_callback`).
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_emit_chat_trace_retem_referencia_forte_do_future_ate_concluir() -> None:
    """`emit_chat_trace` mantem o Future do despacho em `_background_dispatch_
    tasks` ate sua conclusao (nunca descartado sem referencia, eliminando risco
    de coleta prematura pelo GC)."""
    from local_chat_gateway import telemetry as telemetry_module

    telemetry_module._background_dispatch_tasks.clear()

    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        mock_dispatch.return_value = None
        await emit_chat_trace(
            "http://otel-collector:4318",
            session_id="sessao",
            prompt="oi",
            response_text="ola",
            tools_executed=[],
            start_time_ns=1000,
        )
        # Imediatamente apos o await, o Future deve estar retido no set
        # (ainda nao concluido -- a thread do executor roda em paralelo).
        assert len(telemetry_module._background_dispatch_tasks) == 1

        await asyncio.sleep(0.05)
        # Apos a conclusao, o callback deve te-lo removido do set (sem
        # vazamento de memoria indefinido).
        assert len(telemetry_module._background_dispatch_tasks) == 0


@pytest.mark.asyncio
async def test_emit_governance_route_span_retem_referencia_forte_do_future() -> None:
    """Mesma protecao de retencao de referencia aplicada aos spans
    customizados de governanca (`_emit_custom_governance_span`)."""
    from local_chat_gateway import telemetry as telemetry_module

    telemetry_module._background_dispatch_tasks.clear()

    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        mock_dispatch.return_value = None
        await emit_governance_route_span(
            "http://otel-collector:4318",
            session_id="sessao-1",
            escolhido="debugger",
            workflow="WORKFLOW-BUG-FIX",
            nivel="rule_based",
            score=0.9,
            drift_detectado=False,
        )
        assert len(telemetry_module._background_dispatch_tasks) == 1
        await asyncio.sleep(0.05)
        assert len(telemetry_module._background_dispatch_tasks) == 0




# ---------------------------------------------------------------------------
# Addendum 8 (2026-10-01) — bug real de producao: cada funcao de emissao de
# span (`emit_chat_trace`/`_emit_custom_governance_span`) gerava seu PROPRIO
# `trace_id = uuid.uuid4().hex`, fragmentando um unico turno de usuario em
# ate 4 traces desconectados no Langfuse (o span com input/output real do
# prompt, `chat: deep-agents/router`, ficava isolado numa arvore orfa,
# desconectado de `governance.route`/`governance.workflow_transition`).
# Correcao: `trace_id` passa a ser parametro OPCIONAL repassavel pelo
# chamador (gerado uma unica vez por turno em `routes.chat_completions`),
# com fallback para gerar um novo UUID quando nao fornecido (compatibilidade
# retroativa com chamadores existentes, ex.: os testes acima deste modulo).
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_caracterizacao_emit_chat_trace_sem_trace_id_gera_ids_distintos() -> None:
    """Teste de caracterizacao (safety net): SEM `trace_id` explicito, duas
    chamadas distintas de `emit_chat_trace` continuam gerando `trace_id`
    diferentes entre si (fallback de compatibilidade retroativa preservado)."""
    loop = asyncio.get_running_loop()
    sent: asyncio.Queue = asyncio.Queue()

    def dispatch(_endpoint, payload):
        loop.call_soon_threadsafe(sent.put_nowait, payload)

    with patch("local_chat_gateway.telemetry._dispatch_http", side_effect=dispatch) as mock_dispatch:
        await emit_chat_trace(
            "http://otel-collector:4318",
            session_id="sessao",
            prompt="oi",
            response_text="ola",
            tools_executed=[],
            start_time_ns=1000,
        )
        await emit_chat_trace(
            "http://otel-collector:4318",
            session_id="sessao",
            prompt="oi de novo",
            response_text="ola de novo",
            tools_executed=[],
            start_time_ns=2000,
        )
        payload_1 = await asyncio.wait_for(sent.get(), timeout=5)
        payload_2 = await asyncio.wait_for(sent.get(), timeout=5)
        assert mock_dispatch.call_count == 2
        trace_id_1 = payload_1["resourceSpans"][0]["scopeSpans"][0]["spans"][0]["traceId"]
        trace_id_2 = payload_2["resourceSpans"][0]["scopeSpans"][0]["spans"][0]["traceId"]
        assert trace_id_1 != trace_id_2


@pytest.mark.asyncio
async def test_emit_chat_trace_e_governance_spans_compartilham_trace_id_do_turno() -> None:
    """Red -> Green (Addendum 8): quando `emit_chat_trace`,
    `emit_governance_route_span` e `emit_governance_workflow_transition_span`
    sao chamadas para o MESMO turno com o MESMO `trace_id` explicito, o
    `traceId` despachado nos 3 payloads OTLP deve ser identico -- unificando
    a arvore de trace no Langfuse."""
    turno_trace_id = "turno-unificado-" + "a" * 16

    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        await emit_governance_route_span(
            "http://otel-collector:4318",
            session_id="sessao-turno",
            escolhido="python-developer",
            workflow="WORKFLOW-FEATURE-DEVELOPMENT",
            nivel="rule_based",
            score=0.95,
            drift_detectado=False,
            trace_id=turno_trace_id,
        )
        await emit_governance_workflow_transition_span(
            "http://otel-collector:4318",
            session_id="sessao-turno",
            fase_origem="router",
            fase_destino="em_workflow",
            etapa=1,
            aprovacao_checkpoint=False,
            trace_id=turno_trace_id,
        )
        await emit_chat_trace(
            "http://otel-collector:4318",
            session_id="sessao-turno",
            prompt="oi",
            response_text="ola",
            tools_executed=[],
            start_time_ns=1000,
            trace_id=turno_trace_id,
        )
        await asyncio.sleep(0.01)
        assert mock_dispatch.call_count == 3

        trace_ids = set()
        for chamada in mock_dispatch.call_args_list:
            payload = chamada[0][1]
            span = payload["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
            trace_ids.add(span["traceId"])

        assert trace_ids == {turno_trace_id}
