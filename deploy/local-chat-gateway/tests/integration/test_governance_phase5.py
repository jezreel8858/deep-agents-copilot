"""Testes de integracao da Fase 5 (T6/PR-6 e T8/PR-8) -- Wiring de governanca e telemetria.

Valida:
1. Sessao nova com prompt canonico aciona `preparar_turno`/`avaliar_transicao`
   e persiste workflow/agente via `session_store.atualizar_estado_governanca`.
2. Segundo turno da mesma sessao, sem deriva, NAO re-chama `governance.rotear`
   (reuso do workflow persistido -- CA-04).
3. `TransicaoInvalidaError` (via `ResultadoTransicao(sucesso=False, ...)`)
   nunca gera HTTP 500 -- sempre HTTP 200 com texto controlado (CA-05).
4. Com `gateway_governance_permissions=False` (default): `permission_handler`
   repassado a `_real_or_stub_completion`/`_real_or_stub_stream` continua
   sendo `_conservative_permission_handler` (RK-06).
5. Com `gateway_governance_permissions=True`: `permission_handler` passa a ser
   um wrapper distinto que delega a `PermissionPolicyStub.autorizar_escrita`.
6. Spans `governance.route` e `governance.workflow_transition` emitidos em sessao nova.
7. Banner 'Agente Ativo:' presente no system_message repassado ao SDK (e2e).
8. Telemetria e2e: 3 spans emitidos com `gen_ai.agent.name` dinamico correspondente ao agente roteado.
9. CA-03: span `governance.route` com atributos nao-nulos por workflow.
10. CA-09: Fail-fast no startup com grafo invalido (log CRITICAL + GraphValidationError)
    e inicializacao normal com grafo valido.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Generator
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import local_chat_gateway.api.routes as routes_module
import local_chat_gateway.app as app_module
import local_chat_gateway.config as config_module
import local_chat_gateway.governance as governance
import local_chat_gateway.governance_pipeline as governance_pipeline
import local_chat_gateway.session_store as session_store_module
from local_chat_gateway.api.schemas import ChatCompletion, ChatCompletionChoice, ChatMessage, Usage
from local_chat_gateway.config import Settings
from local_chat_gateway.governance import GraphValidationError
from local_chat_gateway.session_store import SessionStore

_PROMPT_BUG = "Tenho um bug no sistema, pode me ajudar?"


def _stub_completion() -> ChatCompletion:
    return ChatCompletion(
        id="chatcmpl-test",
        created=0,
        model="deep-agents/router",
        choices=[
            ChatCompletionChoice(
                index=0,
                message=ChatMessage(role="assistant", content="ok"),
                finish_reason="stop",
            )
        ],
        usage=Usage(prompt_tokens=0, completion_tokens=0, total_tokens=0),
    )


@pytest.fixture
def telemetry_settings(fake_settings: Settings) -> Settings:
    """Configuracao com endpoint de telemetria ativo para testes OTLP."""
    return fake_settings.model_copy(
        update={"otel_exporter_otlp_endpoint": "http://otel-collector:4318"}
    )


@pytest.fixture
def telemetry_app(
    telemetry_settings: Settings, session_store: SessionStore
) -> FastAPI:
    """FastAPI app configurada com telemetria ativa."""
    application = app_module.create_app(settings=telemetry_settings)
    application.dependency_overrides[config_module.get_settings] = (
        lambda: telemetry_settings
    )
    application.dependency_overrides[
        session_store_module.get_session_store
    ] = lambda: session_store
    return application


@pytest.fixture
def telemetry_client(telemetry_app: FastAPI) -> Generator[TestClient, None, None]:
    """TestClient com telemetria ativada."""
    with TestClient(telemetry_app) as test_client:
        yield test_client


def test_sessao_nova_prompt_canonico_roteia_e_persiste(
    client: TestClient,
    session_store: SessionStore,
    auth_headers: dict[str, str],
) -> None:
    """(a) Sessao nova + prompt canonico -> DecisaoTurno nao nula, workflow persistido."""
    body = {"model": "deep-agents/router", "messages": [{"role": "user", "content": _PROMPT_BUG}], "stream": False}
    response = client.post(
        "/v1/chat/completions", json=body, headers={**auth_headers, "x-session-id": "sess-a"}
    )

    assert response.status_code == 200
    record = session_store.get_session("sess-a")
    assert record is not None
    assert record.workflow == "WORKFLOW-BUG-FIX"
    assert record.agente_ativo == "debugger"
    assert record.fase == "em_workflow"


def test_sessao_com_agente_removido_recomeca_sem_aprovacao_anterior(
    client: TestClient,
    session_store: SessionStore,
    auth_headers: dict[str, str],
) -> None:
    session_id = "sess-agente-obsoleto"
    headers = {**auth_headers, "x-session-id": session_id}
    session_store.create_session(session_id)
    session_store.atualizar_estado_governanca(
        session_id, "em_workflow", "WORKFLOW-BUG-FIX", 3, "python-developer", {"1": True}
    )
    session_store.record_checkpoint("cp-abcd", session_id, "Aprovar etapa antiga?")
    body = {"model": "deep-agents/router", "stream": False}

    with patch.object(routes_module, "_real_or_stub_completion", new_callable=AsyncMock) as sdk:
        response = client.post(
            "/v1/chat/completions",
            json={**body, "messages": [{"role": "user", "content": "1"}]},
            headers=headers,
        )
        sdk.assert_not_awaited()

    assert response.status_code == 200
    assert "Reenvie o objetivo" in response.json()["choices"][0]["message"]["content"]
    record = session_store.get_session(session_id)
    assert record is not None
    assert (record.fase, record.workflow, record.agente_ativo, record.aprovacoes) == (
        "router", None, None, None
    )
    assert not session_store.is_checkpoint_open(session_id)

    response = client.post(
        "/v1/chat/completions",
        json={**body, "messages": [{"role": "user", "content": _PROMPT_BUG}]},
        headers=headers,
    )
    assert response.status_code == 200
    record = session_store.get_session(session_id)
    assert record is not None
    assert record.agente_ativo == "debugger"
    assert not record.aprovacoes


def test_segundo_turno_sem_deriva_nao_roteia_novamente(
    client: TestClient,
    session_store: SessionStore,
    auth_headers: dict[str, str],
) -> None:
    """(b) 2o turno da mesma sessao, sem deriva -> governance.rotear NAO e chamado de novo."""
    headers = {**auth_headers, "x-session-id": "sess-b"}
    body = {"model": "deep-agents/router", "messages": [{"role": "user", "content": _PROMPT_BUG}], "stream": False}

    first = client.post("/v1/chat/completions", json=body, headers=headers)
    assert first.status_code == 200

    first_record = session_store.get_session("sess-b")
    assert first_record is not None
    assert first_record.workflow == "WORKFLOW-BUG-FIX"

    with patch(
        "local_chat_gateway.governance.rotear", wraps=governance.rotear
    ) as mock_rotear:
        second = client.post("/v1/chat/completions", json=body, headers=headers)
        assert second.status_code == 200
        mock_rotear.assert_not_called()


def test_transicao_invalida_retorna_200_texto_controlado(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    """(c) TransicaoInvalidaError (via ResultadoTransicao.sucesso=False) -> HTTP 200, nunca 500."""
    body = {"model": "deep-agents/router", "messages": [{"role": "user", "content": _PROMPT_BUG}], "stream": False}

    with patch(
        "local_chat_gateway.governance_pipeline.avaliar_transicao",
        return_value=governance_pipeline.ResultadoTransicao(
            sucesso=False, sessao_atualizada=None, erro="transicao simulada invalida"
        ),
    ):
        response = client.post(
            "/v1/chat/completions", json=body, headers={**auth_headers, "x-session-id": "sess-c"}
        )

    assert response.status_code == 200
    payload = response.json()
    assert "transicao simulada invalida" in payload["choices"][0]["message"]["content"]


def test_permission_handler_conservador_quando_flag_off(
    app: FastAPI,
    auth_headers: dict[str, str],
) -> None:
    """(d) gateway_governance_permissions=False (default) -> permission_handler inalterado."""
    with TestClient(app) as client:
        captured: dict[str, Any] = {}

        async def _fake_completion(*args: Any, **kwargs: Any) -> ChatCompletion:
            captured.update(kwargs)
            return _stub_completion()

        body = {"model": "deep-agents/router", "messages": [{"role": "user", "content": _PROMPT_BUG}], "stream": False}
        with patch.object(routes_module, "_real_or_stub_completion", new=AsyncMock(side_effect=_fake_completion)):
            response = client.post(
                "/v1/chat/completions", json=body, headers={**auth_headers, "x-session-id": "sess-d"}
            )

        assert response.status_code == 200
        handler = captured["permission_handler"]
        assert not handler("read_file", {})
        assert not handler("write", {"path": "main.py"})


def test_permission_handler_governanca_quando_flag_on(
    fake_settings: Settings,
    session_store: SessionStore,
    auth_headers: dict[str, str],
) -> None:
    """(e) gateway_governance_permissions=True -> permission_handler delega a PermissionPolicyStub."""
    settings_on = fake_settings.model_copy(update={"gateway_governance_permissions": True})
    application = app_module.create_app(settings=settings_on)
    application.dependency_overrides[config_module.get_settings] = lambda: settings_on
    application.dependency_overrides[session_store_module.get_session_store] = (
        lambda: session_store
    )

    with TestClient(application) as client:
        captured: dict[str, Any] = {}

        async def _fake_completion(*args: Any, **kwargs: Any) -> ChatCompletion:
            captured.update(kwargs)
            return _stub_completion()

        body = {"model": "deep-agents/router", "messages": [{"role": "user", "content": _PROMPT_BUG}], "stream": False}
        with patch.object(routes_module, "_real_or_stub_completion", new=AsyncMock(side_effect=_fake_completion)):
            response = client.post(
                "/v1/chat/completions", json=body, headers={**auth_headers, "x-session-id": "sess-e"}
            )

        assert response.status_code == 200
        handler = captured["permission_handler"]
        assert not handler("read_file", {})
        allowed = settings_on.governance_github_dir / "copilot-instructions.md"
        assert handler("read_file", {"path": str(allowed.resolve())})
        # Escrita bloqueada em modo read_only (default) -- 4 guardas de PermissionPolicyStub.
        assert handler("write_file", {"path": str(Path(settings_on.projects_root_path or "/workspaces") / "x.py")}) is False


# --- Novos testes Fase 5 (T8/PR-8) ---


def test_sessao_nova_emite_spans_route_e_workflow_transition(
    telemetry_client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    """1. Sessao nova emite spans governance.route e governance.workflow_transition."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        body = {
            "model": "deep-agents/router",
            "messages": [{"role": "user", "content": _PROMPT_BUG}],
            "stream": False,
        }
        response = telemetry_client.post(
            "/v1/chat/completions",
            json=body,
            headers={**auth_headers, "x-session-id": "sess-spans-route-wf"},
        )
        assert response.status_code == 200

        deadline = time.time() + 1.0
        while mock_dispatch.call_count < 2 and time.time() < deadline:
            time.sleep(0.01)

        span_names: set[str] = set()
        deep_agents_attrs: dict[str, dict[str, Any]] = {}

        for call in mock_dispatch.call_args_list:
            payload = call[0][1]
            resource_spans = payload.get("resourceSpans", [])
            for rs in resource_spans:
                for ss in rs.get("scopeSpans", []):
                    for sp in ss.get("spans", []):
                        name = sp.get("name")
                        if name in {"governance.route", "governance.workflow_transition"}:
                            span_names.add(name)
                            attrs = {
                                attr["key"]: attr["value"]
                                for attr in sp.get("attributes", [])
                                if attr.get("key", "").startswith("deep_agents.")
                            }
                            deep_agents_attrs[name] = attrs

        assert {"governance.route", "governance.workflow_transition"}.issubset(span_names)
        assert len(deep_agents_attrs.get("governance.route", {})) > 0
        assert len(deep_agents_attrs.get("governance.workflow_transition", {})) > 0

        for span_name, attrs in deep_agents_attrs.items():
            for key, val in attrs.items():
                assert val is not None, f"Atributo {key} em {span_name} e nulo"


def test_montar_contexto_banner_presente_no_system_message_e2e(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    """2. Banner 'Agente Ativo:' presente no system_message repassado ao SDK."""
    captured: dict[str, Any] = {}

    async def _fake_completion(*args: Any, **kwargs: Any) -> ChatCompletion:
        captured.update(kwargs)
        return _stub_completion()

    body = {
        "model": "deep-agents/router",
        "messages": [{"role": "user", "content": _PROMPT_BUG}],
        "stream": False,
    }
    with patch.object(
        routes_module, "_real_or_stub_completion", new=AsyncMock(side_effect=_fake_completion)
    ):
        response = client.post(
            "/v1/chat/completions",
            json=body,
            headers={**auth_headers, "x-session-id": "sess-banner"},
        )

    assert response.status_code == 200
    assert "system_message" in captured
    system_msg = captured["system_message"]
    assert isinstance(system_msg, str)
    assert "Agente Ativo:" in system_msg


def test_telemetria_e2e_tres_spans_mais_invoke_agent_com_agent_name_dinamico(
    telemetry_client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    """3. Telemetria e2e: 3 spans no lote com gen_ai.agent.name dinamico igual ao roteado."""
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        body = {
            "model": "deep-agents/router",
            "messages": [{"role": "user", "content": _PROMPT_BUG}],
            "stream": False,
        }
        response = telemetry_client.post(
            "/v1/chat/completions",
            json=body,
            headers={**auth_headers, "x-session-id": "sess-telemetry-e2e"},
        )
        assert response.status_code == 200

        deadline = time.time() + 1.0
        while mock_dispatch.call_count < 3 and time.time() < deadline:
            time.sleep(0.01)

        captured_spans: list[dict[str, Any]] = []
        for call in mock_dispatch.call_args_list:
            payload = call[0][1]
            for rs in payload.get("resourceSpans", []):
                for ss in rs.get("scopeSpans", []):
                    captured_spans.extend(ss.get("spans", []))

        span_names = {sp.get("name") for sp in captured_spans}
        assert "governance.route" in span_names
        assert "governance.workflow_transition" in span_names

        chat_spans = [
            sp for sp in captured_spans
            if sp.get("name") == "chat: deep-agents/router"
        ]
        assert len(chat_spans) >= 1
        chat_span = chat_spans[0]
        attrs = {
            attr["key"]: attr["value"].get("stringValue")
            for attr in chat_span.get("attributes", [])
        }
        # O prompt de bug roteia para "debugger", nao para "agent-router"
        assert attrs.get("gen_ai.agent.name") == "debugger"


@pytest.mark.parametrize(
    ("prompt", "workflow_esperado", "agente_esperado"),
    [
        ("Tenho um bug no sistema", "WORKFLOW-BUG-FIX", "debugger"),
        ("Preciso de analise tecnica de arquitetura", "WORKFLOW-TECHNICAL-ANALYSIS", "deep-search"),
    ],
)
def test_ca03_span_route_atributos_nao_nulos_por_workflow(
    telemetry_client: TestClient,
    auth_headers: dict[str, str],
    prompt: str,
    workflow_esperado: str,
    agente_esperado: str,
) -> None:
    """CA-03: span governance.route com atributos nao-nulos por workflow.

    Nota: Subconjunto representativo da fixture reduzida de teste valid_graph.yaml
    ('WORKFLOW-BUG-FIX' e 'WORKFLOW-TECHNICAL-ANALYSIS'), nao os 8 workflows canonicos completos.
    """
    with patch("local_chat_gateway.telemetry._dispatch_http") as mock_dispatch:
        body = {
            "model": "deep-agents/router",
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }
        session_id = f"sess-ca03-{workflow_esperado.lower()}"
        response = telemetry_client.post(
            "/v1/chat/completions",
            json=body,
            headers={**auth_headers, "x-session-id": session_id},
        )
        assert response.status_code == 200

        deadline = time.time() + 1.0
        while mock_dispatch.call_count < 1 and time.time() < deadline:
            time.sleep(0.01)

        route_spans: list[dict[str, Any]] = []
        for call in mock_dispatch.call_args_list:
            payload = call[0][1]
            for rs in payload.get("resourceSpans", []):
                for ss in rs.get("scopeSpans", []):
                    for sp in ss.get("spans", []):
                        if sp.get("name") == "governance.route":
                            route_spans.append(sp)

        assert len(route_spans) >= 1
        route_span = route_spans[0]
        attrs = {
            attr["key"]: (
                attr["value"].get("stringValue")
                if "stringValue" in attr["value"]
                else attr["value"].get("doubleValue", attr["value"].get("boolValue"))
            )
            for attr in route_span.get("attributes", [])
        }

        assert attrs.get("deep_agents.routing.workflow") == workflow_esperado
        assert attrs.get("deep_agents.routing.escolhido") == agente_esperado
        assert attrs.get("deep_agents.routing.nivel") is not None
        assert attrs.get("deep_agents.routing.score") is not None
        assert attrs.get("deep_agents.routing.drift_detectado") is not None


def test_create_app_fail_fast_grafo_invalido(
    fake_settings: Settings,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """CA-09: Fail-fast de startup com grafo invalido e log estruturado CRITICAL."""
    fixtures_dir = Path(__file__).resolve().parent.parent / "fixtures"
    grafo_invalido = fixtures_dir / "grafo_invalido_aresta_no_inexistente.yaml"

    settings_invalid = fake_settings.model_copy(
        update={"governance_graph_path": grafo_invalido}
    )
    application = app_module.create_app(settings=settings_invalid)

    with caplog.at_level(logging.CRITICAL):
        with pytest.raises(GraphValidationError) as exc_info:
            with TestClient(application):
                pass

    assert "no-fantasma" in str(exc_info.value)
    matching_records = [
        rec for rec in caplog.records
        if "graph_path=" in rec.message and "schema_path=" in rec.message and "causa=" in rec.message
    ]
    assert len(matching_records) >= 1
    assert any(rec.levelno >= logging.ERROR for rec in matching_records)


def test_create_app_startup_ok_com_grafo_valido(
    fake_settings: Settings,
) -> None:
    """CA-09: Startup bem-sucedido com grafo valido popula app.state."""
    fixtures_dir = Path(__file__).resolve().parent.parent / "fixtures"
    grafo_valido = fixtures_dir / "valid_graph.yaml"

    settings_valid = fake_settings.model_copy(
        update={"governance_graph_path": grafo_valido}
    )
    application = app_module.create_app(settings=settings_valid)

    with TestClient(application):
        assert application.state.grafo is not None
        assert application.state.tabela_transicao is not None
        assert application.state.catalogo is not None


def test_contexto_obrigatorio_acima_do_limite_nao_despacha(
    fake_settings: Settings,
    session_store: SessionStore,
    auth_headers: dict[str, str],
) -> None:
    settings = fake_settings.model_copy(update={"governance_context_budget_bytes": 128})
    application = app_module.create_app(settings=settings)
    application.dependency_overrides[config_module.get_settings] = lambda: settings
    application.dependency_overrides[session_store_module.get_session_store] = lambda: session_store
    with TestClient(application) as client, patch.object(
        routes_module, "_real_or_stub_completion", new_callable=AsyncMock
    ) as dispatch:
        response = client.post(
            "/v1/chat/completions",
            json={"model": "deep-agents/router", "messages": [{"role": "user", "content": _PROMPT_BUG}], "stream": False},
            headers={**auth_headers, "x-session-id": "no-context-budget"},
        )
    assert response.status_code == 200
    assert "orçamento configurado" in response.json()["choices"][0]["message"]["content"]
    dispatch.assert_not_called()
    record = session_store.get_session("no-context-budget")
    assert record is None or record.workflow is None


@pytest.mark.parametrize("prompt", ["Analise tecnicamente a arquitetura do sistema.", _PROMPT_BUG])
def test_payload_and_permission_handler_share_one_registered_project(
    tmp_path: Path, fake_settings: Settings, auth_headers: dict[str, str], prompt: str,
) -> None:
    from local_chat_gateway.projects_catalog import ProjetoRegistrado

    project = tmp_path / "active"
    project.mkdir()
    other = tmp_path / "other"
    other.mkdir()
    settings = fake_settings.model_copy(update={"gateway_workspace_dir": str(project)})
    application = app_module.create_app(settings=settings)
    application.dependency_overrides[config_module.get_settings] = lambda: settings
    registered = [
        ProjetoRegistrado("active", "Active", str(project)),
        ProjetoRegistrado("other", "Other", str(other)),
    ]
    with TestClient(application) as client, patch.object(
        routes_module, "carregar_projetos", return_value=registered
    ), patch.object(
        routes_module, "_real_or_stub_completion", new=AsyncMock(return_value=_stub_completion())
    ) as dispatch:
        response = client.post(
            "/v1/chat/completions",
            json={"model": "deep-agents/router", "messages": [{"role": "user", "content": prompt}], "stream": False},
            headers={**auth_headers, "x-session-id": "single-project-boundary"},
        )
    assert response.status_code == 200
    if prompt == _PROMPT_BUG:
        dispatch.assert_not_called()
        assert "project_graph_unavailable" in response.json()["choices"][0]["message"]["content"]
        return
    kwargs = dispatch.call_args.kwargs
    assert kwargs["additional_directories"] == (str(project.resolve()),)
    assert kwargs["permission_handler"]("read", {"path": str(project / "README.md")})
    assert not kwargs["permission_handler"]("read", {"path": str(other / "README.md")})


def test_troca_de_projeto_invalida_aprovacao_e_checkpoint_sem_despacho(
    tmp_path: Path, fake_settings: Settings, auth_headers: dict[str, str],
) -> None:
    from local_chat_gateway.projects_catalog import ProjetoRegistrado

    prompt = "Analise tecnicamente a arquitetura do sistema."

    anterior, outro = tmp_path / "anterior", tmp_path / "outro"
    anterior.mkdir()
    outro.mkdir()
    settings = fake_settings.model_copy(update={"gateway_workspace_dir": str(anterior)})
    application = app_module.create_app(settings=settings)
    application.dependency_overrides[config_module.get_settings] = lambda: settings
    registered = [
        ProjetoRegistrado("anterior", "Anterior", str(anterior)),
        ProjetoRegistrado("outro", "Outro", str(outro)),
    ]
    body = {
        "model": "deep-agents/router",
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }
    session_id = "mudanca-projeto"
    headers = {**auth_headers, "x-session-id": session_id}

    with TestClient(application) as client, patch.object(
        routes_module, "carregar_projetos", return_value=registered
    ), patch.object(
        routes_module, "_real_or_stub_completion", new=AsyncMock(return_value=_stub_completion())
    ) as dispatch:
        assert client.post("/v1/chat/completions", json=body, headers=headers).status_code == 200
        store = SessionStore(settings.gateway_db_path)
        store.atualizar_estado_governanca(
            session_id, None, None, None, None, {"2": True}
        )
        store.record_checkpoint("cp-2233", session_id, "Confirmar alteração?")
        settings.gateway_workspace_dir = str(outro)
        body["messages"][0]["content"] = "cp-2233 1"
        resposta = client.post("/v1/chat/completions", json=body, headers=headers)

    assert resposta.status_code == 200
    assert "O projeto mudou" in resposta.json()["choices"][0]["message"]["content"]
    assert dispatch.await_count == 1
    assert not store.is_checkpoint_open(session_id)
    registro = store.get_session(session_id)
    assert registro is not None
    assert registro.fase == "router" and registro.workflow is None
    assert registro.aprovacoes is None
    assert registro.projeto_escopo == f"outro:{outro.resolve()}"


def test_gateway_entrega_evidencia_apenas_do_projeto_vinculado(
    tmp_path: Path, fake_settings: Settings, auth_headers: dict[str, str],
) -> None:
    from local_chat_gateway.knowledge import KnowledgeContext, KnowledgeRecord
    from local_chat_gateway.projects_catalog import ProjetoRegistrado

    prompt = "Analise tecnicamente a arquitetura do sistema."

    root = tmp_path / "active"
    root.mkdir()
    settings = fake_settings.model_copy(update={"gateway_workspace_dir": str(root)})
    application = app_module.create_app(settings=settings)
    application.dependency_overrides[config_module.get_settings] = lambda: settings
    active = ProjetoRegistrado("active", "Active", str(root))
    record = KnowledgeRecord(
        "verified", "active", "repo", "main", "a" * 40, "docs/evidence.md",
        None, "documentation", "Regra local rastreada.", "git_document", 1, 1,
    )

    with TestClient(application) as client, patch.object(
        routes_module, "carregar_projetos", return_value=[active]
    ), patch.object(
        routes_module, "retrieve", return_value=KnowledgeContext((record,))
    ) as search, patch.object(
        routes_module, "_real_or_stub_completion", new=AsyncMock(return_value=_stub_completion())
    ) as dispatch:
        response = client.post(
            "/v1/chat/completions",
            json={"model": "deep-agents/router", "messages": [
                {"role": "user", "content": prompt}
            ], "stream": False},
            headers={**auth_headers, "x-session-id": "knowledge-boundary"},
        )

    assert response.status_code == 200
    assert search.call_args.args[1:] == (active, prompt)
    assert "Regra local rastreada." in dispatch.call_args.kwargs["system_message"]
    assert f"docs/evidence.md:1-1@{record.commit}" in dispatch.call_args.kwargs["system_message"]

@pytest.fixture
def architect_client(fake_settings, session_store):
    repo = Path(__file__).resolve().parents[4]
    settings = fake_settings.model_copy(update={
        "governance_graph_path": repo / ".github" / "agents" / "routing-graph.yaml",
    })
    application = app_module.create_app(settings=settings)
    application.dependency_overrides[config_module.get_settings] = lambda: settings
    application.dependency_overrides[session_store_module.get_session_store] = lambda: session_store
    with TestClient(application) as client:
        yield client


@pytest.mark.parametrize(
    ("message", "workflow", "agent", "approvals", "reroutes"),
    [
        ("Preciso implementar a alteração agora", "WORKFLOW-PROMPT-SYNTHESIS",
         "arch-advisor", {}, 1),
        ("continue", "WORKFLOW-TECHNICAL-ANALYSIS",
         "arch-advisor", {"1": True}, 0),
    ],
)
def test_arquitetura_e_retriagem_pelo_gateway(
    architect_client, session_store, auth_headers, message, workflow, agent, approvals, reroutes,
):
    session_id = "architect-drift"
    session_store.create_session(session_id)
    session_store.atualizar_estado_governanca(
        session_id, "em_workflow", "WORKFLOW-TECHNICAL-ANALYSIS", 1,
        "arch-advisor", {"1": True},
    )
    with patch.object(governance, "rotear", wraps=governance.rotear) as route, patch.object(
        routes_module, "_real_or_stub_completion", new=AsyncMock(return_value=_stub_completion())
    ) as dispatch:
        response = architect_client.post(
            "/v1/chat/completions",
            json={"model": "deep-agents/router", "stream": False,
                  "messages": [{"role": "user", "content": message}]},
            headers={**auth_headers, "x-session-id": session_id},
        )
    assert response.status_code == 200
    assert route.call_count == reroutes
    dispatch.assert_awaited_once()
    record = session_store.get_session(session_id)
    assert (record.workflow, record.agente_ativo, record.aprovacoes) == (workflow, agent, approvals)


def test_deriva_nao_herda_aprovacao_que_o_destino_exige(
    architect_client, session_store, auth_headers, monkeypatch,
):
    from dataclasses import replace

    session_id = "architect-drift-checkpoint"
    session_store.create_session(session_id)
    session_store.atualizar_estado_governanca(
        session_id, "em_workflow", "WORKFLOW-TECHNICAL-ANALYSIS", 1,
        "arch-advisor", {"1": True},
    )
    table = architect_client.app.state.tabela_transicao
    stage = (governance.Workflow.PROMPT_SYNTHESIS, 1)
    monkeypatch.setitem(table.etapas, stage, replace(table.etapas[stage], requer_aprovacao=True))
    with patch.object(routes_module, "_real_or_stub_completion", new_callable=AsyncMock) as dispatch:
        response = architect_client.post(
            "/v1/chat/completions",
            json={"model": "deep-agents/router", "stream": False, "messages": [
                {"role": "user", "content": "Preciso implementar a alteração agora"}
            ]},
            headers={**auth_headers, "x-session-id": session_id},
        )
    assert response.status_code == 200
    assert "exige checkpoint humano" in response.json()["choices"][0]["message"]["content"]
    dispatch.assert_not_awaited()
    record = session_store.get_session(session_id)
    assert (record.workflow, record.agente_ativo, record.aprovacoes) == (
        "WORKFLOW-TECHNICAL-ANALYSIS", "arch-advisor", {"1": True},
    )


@pytest.mark.parametrize(
    ("presented", "expected_status"),
    [(None, 403), ("test-real-key", 403), ("untrusted", 403), ("isolated-operator-secret", 200)],
)
def test_file_edit_approval_route_requires_independent_operator(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
    presented: str | None,
    expected_status: int,
) -> None:
    from pydantic import SecretStr

    client.app.state.settings = client.app.state.settings.model_copy(update={
        "gateway_operator_approval_token": SecretStr("isolated-operator-secret"),
    })
    resolved = []

    def resolve(request_id, *, aprovado, operator_proof):
        resolved.append((request_id, aprovado, bool(operator_proof)))
        return True

    monkeypatch.setattr(routes_module, "resolver_edicao_arquivo", resolve)
    headers = auth_headers.copy()
    if presented is not None:
        headers["X-Gateway-Operator-Approval"] = presented
    response = client.post("/v1/file-edit/pending/respond", headers=headers, json={"action": "approve"})
    assert response.status_code == expected_status
    if expected_status == 403:
        assert not resolved
        headers["X-Gateway-Operator-Approval"] = "isolated-operator-secret"
        response = client.post("/v1/file-edit/pending/respond", headers=headers, json={"action": "approve"})
    assert response.json() == {"status": "ok"}
    assert resolved == [("pending", True, True)]


@pytest.mark.parametrize("approve", [True, False])
def test_gateway_environment_exception_is_confirmed_by_session(tmp_path, fake_settings, auth_headers, approve):
    import json
    import shutil

    from local_chat_gateway.projects_catalog import ProjetoRegistrado

    project = tmp_path / "active"
    project.mkdir()
    github = tmp_path / "governance" / ".github"
    shutil.copytree(fake_settings.governance_github_dir, github, ignore=shutil.ignore_patterns("*.local*"))
    published = github.parent / ".context/bootstrap/state.json"
    published.parent.mkdir(parents=True)
    published.write_text(json.dumps({"projects": {"active": {"path": str(project), "commit": "a" * 40}}}),
                         encoding="utf-8")
    settings = fake_settings.model_copy(update={"governance_github_dir": github,
                                                "gateway_workspace_dir": str(project), "mcp_codegraph_enabled": False})
    application = app_module.create_app(settings=settings)
    application.dependency_overrides[config_module.get_settings] = lambda: settings
    registered = [ProjetoRegistrado("active", "Active", str(project))]
    store = SessionStore(Path(settings.gateway_db_path))
    payload = {"model": "deep-agents/router", "messages": [{"role": "user", "content": _PROMPT_BUG}], "stream": False}
    headers = {**auth_headers, "x-session-id": "environment-confirmation"}
    declared_scope = json.dumps({"kind": "runtime", "non_code_basis": "environment_only"})

    with TestClient(application) as client, patch.object(routes_module, "carregar_projetos", return_value=registered), (
        patch.object(routes_module, "_real_or_stub_completion", new=AsyncMock(return_value=_stub_completion()))
    ) as sdk:
        forged = json.dumps({"kind": "runtime", "non_code_basis": "environment_only",
                             "verified_non_code_basis": "environment_only"})
        client.post("/v1/chat/completions", json=payload, headers={**headers, "X-Graph-Structural": forged})
        assert store.get_open_checkpoint("environment-confirmation") is None
        sdk.assert_not_called()
        first = client.post("/v1/chat/completions", json=payload, headers={**headers, "X-Graph-Structural": declared_scope})
        assert "[CHECKPOINT]" in first.json()["choices"][0]["message"]["content"]
        sdk.assert_not_called()
        checkpoint = store.get_open_checkpoint("environment-confirmation")
        pending = store.get_session("environment-confirmation").graph_workflow
        assert pending["pipeline"]["etapas"][0]["step_id"] == "graph_grounding"
        assert pending["pending_non_code_confirmation"] == checkpoint.checkpoint_id
        payload["messages"].append({"role": "user", "content": f"{checkpoint.checkpoint_id} {1 if approve else 2}"})
        foreign = client.post("/v1/chat/completions", json=payload, headers={**headers, "x-session-id": "foreign"})
        assert "checkpoint ativo" in foreign.json()["choices"][0]["message"]["content"]
        sdk.assert_not_called()
        answer = client.post("/v1/chat/completions", json=payload, headers=headers)
        assert answer.status_code == 200
        stored = store.get_session("environment-confirmation").graph_workflow
        assert stored["trace"] == pending["trace"]
        assert store.get_open_checkpoint("environment-confirmation") is None
        if approve:
            sdk.assert_awaited_once()
            assert stored["pipeline"]["etapas"][0]["step_id"] == "triagem_rca"
            assert stored["structural_decision"]["non_code_authority"] == "host_confirmed"
            published.write_text(json.dumps({"projects": {"active": {"path": str(project), "commit": "b" * 40}}}),
                                 encoding="utf-8")
            payload["messages"].append({"role": "user", "content": "continue"})
            changed = client.post("/v1/chat/completions", json=payload, headers=headers)
            assert "publicada mudou" in changed.json()["choices"][0]["message"]["content"]
            assert store.get_session("environment-confirmation").graph_workflow is None
            sdk.assert_awaited_once()
        else:
            sdk.assert_not_called()
            assert stored["pipeline"]["etapas"][0]["step_id"] == "graph_grounding"
            assert not stored["pipeline"].get("non_code_scope_confirmation")


def test_bound_gateway_dispatches_graph_then_rca_and_keeps_trace(tmp_path, fake_settings, auth_headers):
    import json
    import shutil
    from types import SimpleNamespace

    from local_chat_gateway.projects_catalog import ProjetoRegistrado

    project = tmp_path / "active-project"
    project.mkdir()
    github = tmp_path / "governance" / ".github"
    shutil.copytree(fake_settings.governance_github_dir, github, ignore=shutil.ignore_patterns("*.local*"))
    state = github.parent / ".context/bootstrap/state.json"
    state.parent.mkdir(parents=True)
    state.write_text(json.dumps({"projects": {"active": {"path": str(project), "commit": "a" * 40}}}),
                     encoding="utf-8")
    settings = fake_settings.model_copy(update={"governance_github_dir": github, "gateway_workspace_dir": str(project),
                                                "mcp_codegraph_enabled": True})
    application = app_module.create_app(settings=settings)
    application.dependency_overrides[config_module.get_settings] = lambda: settings
    registered = [ProjetoRegistrado("active", "Active", str(project))]
    evidence_id = "a" * 64

    def collect_proof(root, requirement, roots):
        return {"graph_evidence": {"evidence_id": evidence_id, "status": "complete",
                                   "facts": {"map": {"symbols": ["approvedTarget"]}},
                                   "provenance": {"details": "x" * 8000},
                                   "scope": {"project": "active", "workflow_trace_id": requirement["workflow_trace_id"]},
                                   "mode": requirement["mode"]}}

    from contextlib import nullcontext

    provider = SimpleNamespace(verify=lambda *_, **kwargs: "allowed", verification_budget=nullcontext)
    with TestClient(application, raise_server_exceptions=False) as client, patch.object(
        routes_module, "carregar_projetos", return_value=registered,
    ), patch.object(routes_module, "retrieve", return_value=None), patch.object(
        governance_pipeline, "gateway_graph_collect", side_effect=collect_proof,
    ) as collect, patch("governance_runner.routing.graph_policy.load_evidence_provider", return_value=provider), patch.object(
        routes_module, "_real_or_stub_completion", new=AsyncMock(return_value=_stub_completion()),
    ) as sdk:
        headers = {**auth_headers, "x-session-id": "bound-graph"}
        payload = {"model": "deep-agents/router", "messages": [{"role": "user", "content": _PROMPT_BUG}], "stream": False}
        first = client.post("/v1/chat/completions", json=payload, headers=headers)
        assert first.status_code == 200
        assert "graph_grounding" in first.json()["choices"][0]["message"]["content"]
        sdk.assert_not_called()
        assert collect.call_args.args[1]["project"] == "active"
        store = SessionStore(Path(settings.gateway_db_path))
        first_state = store.get_session("bound-graph").graph_workflow
        stored = first_state["completed"]["graph_grounding"]
        assert stored["claim"] is None
        assert stored["inline_evidence_ids"] == [evidence_id]
        assert "approvedTarget" not in json.dumps(first_state)
        pending = next(item for item in first_state["pipeline"]["etapas"]
                       if item["step_id"] not in first_state["completed"])
        payload["messages"][0]["content"] = f"/graph-evidence {pending['step_id']} {evidence_id} 0"
        page = client.post("/v1/chat/completions", json=payload, headers=headers)
        page_data = json.loads(page.json()["choices"][0]["message"]["content"])
        assert page_data["evidence_id"] == evidence_id and page_data["next_offset"] == 2048

        claims = application.state.graph_claims
        (cache_key, accepted_content), = claims.items()
        assert cache_key[-1] == stored["inline_evidence_digest"]
        changed_content = accepted_content.replace("x" * 8000, "y" * 8000)
        assert changed_content != accepted_content
        claims[cache_key] = changed_content
        payload["messages"][0]["content"] = f"/graph-evidence {pending['step_id']} {evidence_id} 2048"
        changed_page = client.post("/v1/chat/completions", json=payload, headers=headers)
        assert changed_page.status_code == 200
        message = changed_page.json()["choices"][0]["message"]["content"]
        assert "graph_evidence_invalid" in message
        payload["messages"][0]["content"] = "continue"
        changed_dispatch = client.post("/v1/chat/completions", json=payload, headers=headers)
        assert changed_dispatch.status_code == 200
        assert "graph_evidence_invalid" in changed_dispatch.json()["choices"][0]["message"]["content"]
        sdk.assert_not_called()
        assert collect.call_count == 1
        assert store.get_session("bound-graph").graph_workflow == first_state
        claims[cache_key] = accepted_content
        payload["messages"][0]["content"] = f"/graph-evidence {pending['step_id']} {evidence_id} 2048"
        restored_page = client.post("/v1/chat/completions", json=payload, headers=headers)
        assert restored_page.status_code == 200
        restored_page_data = json.loads(restored_page.json()["choices"][0]["message"]["content"])
        assert restored_page_data["evidence_id"] == evidence_id
        assert restored_page_data["json_fragment"] == accepted_content[2048:4096]

        payload["messages"][0]["content"] = f"/graph-evidence {pending['step_id']} {evidence_id} 0"
        denied = client.post("/v1/chat/completions", json=payload, headers={**headers, "x-session-id": "unrelated"})
        assert "indisponível" in denied.json()["choices"][0]["message"]["content"]
        payload["messages"][0]["content"] = "continue"
        second = client.post("/v1/chat/completions", json=payload, headers=headers)
        assert second.status_code == 200
        assert sdk.call_args is not None, second.json()["choices"][0]["message"]["content"]
        assert sdk.call_args.kwargs["agent_name"] == "debugger"
        assert "approvedTarget" in sdk.call_args.kwargs["system_message"]
        assert collect.call_count == 1
        assert store.get_session("bound-graph").graph_workflow["trace"] == first_state["trace"]

        async def finish_rca(*args, **kwargs):
            row = {"n": pending["n"], "handoff_seq": pending["n"], "agent": pending["agent"], "status": "done",
                   "agent_mode_contract": pending["agent_mode_contract"], "step_id": pending["step_id"],
                   "agent_mode": pending["agent_mode"], "workflow_trace_id": first_state["trace"],
                   "step_delta": {"mode": "readonly_analysis", "plan_conformance": {"within_allowed_files": True}}}
            callback = kwargs["graph_receipt"]
            await callback("```yaml\nreceipt: " + json.dumps(row) + "\n```")
            assert pending["step_id"] not in store.get_session("bound-graph").graph_workflow["completed"]
            row["step_delta"]["consumed_graph_evidence_ids"] = [evidence_id]
            row["step_delta"]["graph_delivery_digest"] = "0" * 64
            await callback("```yaml\nreceipt: " + json.dumps(row) + "\n```")
            assert pending["step_id"] not in store.get_session("bound-graph").graph_workflow["completed"]
            delivery = json.loads(next(line for line in kwargs["system_message"].splitlines()
                                       if line.startswith('{"agent":')))
            row["step_delta"]["graph_delivery_digest"] = delivery["graph_delivery_digest"]
            assert delivery["structural_context"]["evidence"][0]["facts"] == {"map": {"symbols": ["approvedTarget"]}}
            previous = store.get_session("bound-graph").graph_workflow["completed"].copy()
            corpus_path = Path(__file__).resolve().parents[4] / "tests/operational_flow/governance_kernel_cases.json"
            corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
            for case in corpus["receipt_plan_conformance"] + corpus["receipt_dispatch_mode"]:
                if case["expected"] == "allowed":
                    continue
                delta = {**row["step_delta"], "mode": case.get("mode", "readonly_analysis")}
                if "input" in case:
                    delta["plan_conformance"] = case["input"]
                if case.get("omit"):
                    delta.pop("plan_conformance")
                await callback("```yaml\nreceipt: " + json.dumps({**row, "step_delta": delta}) + "\n```")
                assert store.get_session("bound-graph").graph_workflow["completed"] == previous, case["id"]
            row["step_delta"]["plan_conformance"]["out_of_scope_files"] = []
            await callback("```yaml\nreceipt: " + json.dumps(row) + "\n```")
            return _stub_completion()

        projections = []

        async def submit_malformed_receipt(*args, **kwargs):
            projections.append(store.get_session("bound-graph").graph_workflow)
            await kwargs["graph_receipt"](raw_receipt)
            return _stub_completion()

        sdk.side_effect = submit_malformed_receipt
        for raw_receipt, expected_status in [
            ("```yaml\nreceipt: [unclosed\n```", 200),
            ("```yaml\nreceipt:\n  verdict_from_agent: PASS\n  verdict_from_agent: FAIL\n```", 500),
        ]:
            response = client.post("/v1/chat/completions", json=payload, headers=headers)
            assert response.status_code == expected_status, response.text
            before_receipt = projections[-1]
            assert before_receipt["trace"] == first_state["trace"]
            assert before_receipt["completed"] == first_state["completed"]
            assert store.get_session("bound-graph").graph_workflow == before_receipt

        sdk.side_effect = finish_rca
        third = client.post("/v1/chat/completions", json=payload, headers=headers)
        assert third.status_code == 200
        assert pending["step_id"] in store.get_session("bound-graph").graph_workflow["completed"]

        before_restart = store.get_session("bound-graph")
        sdk.reset_mock()
        collect.reset_mock()
        restarted = app_module.create_app(settings=settings)
        restarted.dependency_overrides[config_module.get_settings] = lambda: settings

        with TestClient(restarted) as restarted_client:
            resumed = restarted_client.post("/v1/chat/completions", json=payload, headers=headers)

        assert resumed.status_code == 200
        assert "graph_session_evidence_expired" in resumed.json()["choices"][0]["message"]["content"]
        sdk.assert_not_called()
        collect.assert_not_called()
        after_restart = store.get_session("bound-graph")
        assert after_restart.graph_workflow == before_restart.graph_workflow
        assert after_restart.etapa == before_restart.etapa
        assert after_restart.write_revision == before_restart.write_revision


@pytest.mark.parametrize("claimed_source", [None, "host_observed"])
def test_gateway_persists_effect_as_declared_without_host_observation(tmp_path, claimed_source):
    from yaml import safe_dump

    target = tmp_path / "example.txt"
    original = b"original bytes"
    target.write_bytes(original)
    stage = {
        "n": 1, "step_id": "implementacao", "nome": "implementacao", "agent": "@developer",
        "agent_mode_contract": 1, "agent_mode": "default", "agent_modes": {"@developer": "default"},
        "gate": "none", "mutates": True, "effect_class": "workspace_write", "agent_skills": {},
    }
    state = {
        "dispatch_id": "dispatch-1", "trace": "gateway-effect", "workflow": "WORKFLOW-FEATURE-DEVELOPMENT",
        "profile": "STANDARD", "locked": True, "scope": {"allowed_files": [target.name]},
        "pipeline": {"etapas": [stage], "workflow_trace_id": "gateway-effect"}, "completed": {},
    }
    delta = {
        "mode": "mutation", "files_modified": [{"path": target.name}],
        "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []},
    }
    if claimed_source:
        delta["effect_evidence_source"] = claimed_source
    receipt = {"receipt": {
        "n": 1, "handoff_seq": 1, "agent": "@developer", "agent_mode": "default", "agent_mode_contract": 1,
        "step_id": stage["step_id"], "workflow_trace_id": state["trace"], "status": "done", "step_delta": delta,
    }}
    content = "```yaml\n" + safe_dump(receipt, sort_keys=False) + "```"
    store = SessionStore(tmp_path / "gateway.db")
    record = store.create_session("gateway-effect")
    assert store.persistir_estado_turno(
        record, checkpoint_id=None, fase="em_workflow", workflow=state["workflow"],
        etapa=1, agente_ativo="developer", aprovacoes={}, graph_workflow=state, write_revision="turn-1",
    )

    accepted = governance_pipeline.gateway_graph_receipt(tmp_path, state, stage, content)
    assert accepted is not None
    assert store.persist_graph_receipt(record.session_id, state["dispatch_id"], accepted)
    persisted = SessionStore(tmp_path / "gateway.db").get_session(record.session_id).graph_workflow
    assert persisted["completed"][stage["step_id"]]["effect_evidence_source"] == "delegate_declared"
    assert governance_pipeline.gateway_graph_receipt(tmp_path, persisted, stage, content) is persisted
    assert target.read_bytes() == original


@pytest.mark.parametrize(("case", "reason", "source"), [
    ("denied", "write_operation_denied", None),
    ("missing", "write_operation_missing", None),
    ("forged", "write_operation_missing", None),
    ("observed", None, "host_observed"),
    ("divergent", "write_effect_target_mismatch", None),
    ("uncertain", "write_effect_uncertain", None),
    ("replay", None, "host_observed"),
    ("read", None, None),
    ("no_op", None, "delegate_declared"),
    ("mandatory_no_op", "write_operation_missing", None),
    ("placeholder_no_op", "write_operation_missing", None),
])
def test_observed_gateway_effect_must_match_receipt(tmp_path, fake_settings, auth_headers, monkeypatch, case, reason, source):
    import asyncio
    import json
    import re
    import shutil
    import sys
    from datetime import UTC, datetime, timedelta
    from types import ModuleType, SimpleNamespace

    from pydantic import SecretStr
    from yaml import safe_dump

    from local_chat_gateway import sdk_session
    from local_chat_gateway.projects_catalog import ProjetoRegistrado

    project = (tmp_path / "active").resolve()
    project.mkdir()
    target = project / "approved.txt"
    target.write_bytes(b"before")
    github = tmp_path / "governance" / ".github"
    shutil.copytree(fake_settings.governance_github_dir, github, ignore=shutil.ignore_patterns("*.local*"))
    published = github.parent / ".context/bootstrap/state.json"
    published.parent.mkdir(parents=True)
    published.write_text(json.dumps({"projects": {"active": {"path": str(project), "commit": "a" * 40}}}),
                         encoding="utf-8")
    settings = fake_settings.model_copy(update={
        "governance_github_dir": github, "gateway_workspace_dir": str(project),
        "gateway_governance_permissions": True, "gateway_permission_mode": "apply",
        "gateway_operator_approval_token": SecretStr("test-operator"),
        "gateway_approved_plan_attestations_path": tmp_path / "attestation.json",
        "mcp_codegraph_enabled": False,
    })
    application = app_module.create_app(settings=settings)
    application.dependency_overrides[config_module.get_settings] = lambda: settings
    store = SessionStore(Path(settings.gateway_db_path))
    monkeypatch.setattr(routes_module, "carregar_projetos", lambda **_: [ProjetoRegistrado("active", "Active", str(project))])
    monkeypatch.setattr(routes_module, "retrieve", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(routes_module, "read_sdk_token", lambda _: "controlled-sdk")
    plan_ref = "docs/plans/implementation/controlled.md"
    attestation = SimpleNamespace(plan_ref=plan_ref, allowed_files=[target.name],
                                  expires_at=datetime.now(UTC) + timedelta(minutes=5))
    monkeypatch.setattr(routes_module, "load_plan_attestation", lambda _settings, **kw: (
        attestation if kw["relative_target"] == target.name else None
    ))

    readonly = case == "read"
    conditional = case in {"no_op", "placeholder_no_op"}
    no_op = conditional or case == "mandatory_no_op"
    first = {
        "n": 1, "step_id": "documentacao_release" if conditional else "implementacao",
        "nome": "documentacao_release" if conditional else "implementacao",
        "agent": "@developer", "agent_mode_contract": 1, "agent_mode": "default",
        "agent_modes": {"@developer": "default"}, "agent_skills": {"@developer": []},
        "gate": "none", "mutates": not readonly,
        "effect_class": "read_only" if readonly else "workspace_write",
    }
    if conditional:
        first.update(condicao="Se a documentação precisar de atualização", effect_class="documentation_write")
    following = {**first, "n": 2, "step_id": "revisao", "nome": "revisao", "mutates": False, "effect_class": "read_only"}

    def dispatch(_root, workflow, _profile, scope, trace, saved, dispatch_id, *_args, **_kwargs):
        trace = saved["trace"] if saved else trace
        completed = saved["completed"] if saved else {}
        state = {
            "dispatch_id": dispatch_id, "trace": trace, "workflow": workflow, "profile": "STANDARD", "locked": True,
            "scope": {**scope, "allowed_files": [target.name], "plan_ref": plan_ref},
            "pipeline": {"etapas": [first, following], "workflow_trace_id": trace},
            "completed": completed,
        }
        return state, following if first["step_id"] in completed else first

    monkeypatch.setattr(governance_pipeline, "gateway_graph_dispatch", dispatch)

    class ControlledEvents(ModuleType):
        def __getattr__(self, name):
            if name.startswith("_"):
                raise AttributeError(name)
            event = type(name, (SimpleNamespace,), {})
            setattr(self, name, event)
            return event

    events = ControlledEvents("copilot.session_events")
    rpc = ControlledEvents("copilot.generated.rpc")
    monkeypatch.setitem(sys.modules, "copilot.session_events", events)
    monkeypatch.setitem(sys.modules, "copilot.generated.rpc", rpc)
    monkeypatch.setattr(sdk_session, "construir_mcp_servers", lambda _: {})
    applied = []
    sdk_calls = []
    consumed = []
    real_consume = SessionStore.consume_write_revision

    def consume(self, **kwargs):
        result = real_consume(self, **kwargs)
        if result:
            consumed.append(kwargs["nonce"])
        return result

    monkeypatch.setattr(SessionStore, "consume_write_revision", consume)

    def guarded_write(_request, path, effect):
        applied.append(path)
        path.write_bytes(effect.after.encode("utf-8"))
        if case == "uncertain":
            raise OSError("controlled executor stopped after writing")
        return rpc.PermissionDecisionApproveOnce()

    with TestClient(application) as client:
        class ControlledSession:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *_exc):
                return None

            def on(self, callback):
                self.emit = callback

            async def send(self, _prompt, **_kwargs):
                sdk_calls.append(True)
                if len(sdk_calls) == 1 and case in {"denied", "observed", "divergent", "uncertain", "replay"}:
                    request = events.PermissionRequestWrite(
                        resolved_path=str(target), new_file_contents="after", tool_call_id="write-1",
                    )
                    decision = asyncio.create_task(self.permission(request, {}))
                    if case != "denied":
                        for _ in range(200):
                            if sdk_session._EDICOES_ARQUIVO_PENDENTES or decision.done():
                                break
                            await asyncio.sleep(0.01)
                        assert not decision.done(), decision.result() if decision.done() else None
                        request_id = next(iter(sdk_session._EDICOES_ARQUIVO_PENDENTES))
                        response = await asyncio.to_thread(
                            client.post, f"/v1/file-edit/{request_id}/respond",
                            json={"action": "approve"},
                            headers={**auth_headers, "X-Gateway-Operator-Approval": "test-operator"},
                        )
                        assert response.status_code == 200, response.text
                    result = await asyncio.wait_for(decision, 3)
                    expected = rpc.PermissionDecisionReject if case in {"denied", "uncertain"} else rpc.PermissionDecisionApproveOnce
                    assert isinstance(result, expected), result
                    if case == "replay":
                        duplicate = await asyncio.wait_for(self.permission(request, {}), 3)
                        assert isinstance(duplicate, rpc.PermissionDecisionReject)
                record = store.get_session("controlled-effects")
                graph = record.graph_workflow
                delta = {
                    "mode": "readonly_analysis" if readonly else "mutation",
                    "files_modified": [] if readonly or no_op else [
                        {"path": "other.txt" if case == "divergent" else target.name},
                    ],
                    "files_created": [],
                    "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []},
                }
                if self.digest:
                    delta["technical_context_digest"] = self.digest
                if no_op:
                    delta.update(condition_not_applicable="documentacao_atualizada",
                                 verification_command_output=(
                                     "<preencher_resultado_da_etapa>" if case == "placeholder_no_op"
                                     else "Documentação do release já atualizada."
                                 ))
                if case == "forged":
                    delta["effect_evidence_source"] = "host_observed"
                receipt = {"receipt": {
                    "n": 1, "handoff_seq": 1, "step_id": first["step_id"], "workflow_trace_id": graph["trace"],
                    "agent": "@developer", "agent_mode_contract": 1, "agent_mode": "default",
                    "status": "done", "step_delta": delta,
                }}
                self.emit(SimpleNamespace(data=events.AssistantMessageData(
                    content="```yaml\n" + safe_dump(receipt, sort_keys=False) + "```",
                )))
                self.emit(SimpleNamespace(data=events.AssistantIdleData()))

        class ControlledClient(ControlledSession):
            def __init__(self, **_kwargs):
                pass

            async def create_session(self, *, on_permission_request, system_message, **_kwargs):
                session = ControlledSession()
                session.permission = on_permission_request
                match = re.search(r'"technical_context_digest": "([0-9a-f]{64})"', system_message["content"])
                session.digest = match[1] if match else None
                return session

        monkeypatch.setattr(sdk_session, "_import_copilot", lambda: SimpleNamespace(CopilotClient=ControlledClient))
        if case in {"observed", "divergent", "uncertain", "replay"}:
            # Keep the production handler. Supply the existing executor seam
            # only in this test, with deterministic writes in the test workspace.
            def stream_with_executor(**kwargs):
                return sdk_session.stream_chat_ag_ui(**kwargs, guarded_write=guarded_write)

            monkeypatch.setattr(routes_module, "stream_chat_ag_ui", stream_with_executor)

        payload = {
            "threadId": "controlled-effects", "runId": "turn-1", "state": {}, "tools": [], "context": [],
            "forwardedProps": {}, "messages": [{"id": "prompt-1", "role": "user", "content": _PROMPT_BUG}],
        }
        response = client.post("/v2/agent", json=payload, headers=auth_headers)
        assert response.status_code == 200 and "RUN_ERROR" not in response.text, response.text
        stored = store.get_session("controlled-effects")
        graph = stored.graph_workflow
        assert graph["dispatch_id"] is None
        if reason is None:
            assert stored.etapa == 2
            assert graph["completed"][first["step_id"]].get("effect_evidence_source") == source
            if case == "no_op":
                assert graph["completed"][first["step_id"]]["condition_evidence_source"] == "delegate_declared"
        else:
            assert stored.etapa == 1 and not graph["completed"]
            pending = graph["pending_effect_receipt"]
            assert pending["reason"] == reason
            assert pending["effect_evidence_source"] == "delegate_declared"
        executed = case in {"observed", "divergent", "uncertain", "replay"}
        assert len(applied) == len(consumed) == int(executed)
        assert target.read_bytes() == (b"after" if executed else b"before")
        if case == "replay":
            response = client.post("/v2/agent", json={**payload, "runId": "turn-2"}, headers=auth_headers)
            assert response.status_code == 200 and "RUN_ERROR" not in response.text, response.text
            replayed = store.get_session("controlled-effects")
            assert replayed.etapa == 2 and replayed.graph_workflow["completed"] == graph["completed"]
            assert len(sdk_calls) == 2 and len(applied) == len(consumed) == 1
        if case in {"uncertain", "divergent"}:
            response = client.post("/v2/agent", json={**payload, "runId": "turn-2"}, headers=auth_headers)
            assert "pendente de reconciliação" in response.text
            assert len(sdk_calls) == len(applied) == len(consumed) == 1
            assert store.get_session("controlled-effects").graph_workflow == graph
