from __future__ import annotations

import sys
from types import SimpleNamespace

import pytest

from governance_runner.runner import sdk_adapter
from governance_runner.runner.sdk_adapter import (
    SDKRequest,
    SDKResponse,
    construir_permission_handler_read_only,
)

LEITURA = sdk_adapter._TOOLS_LEITURA_PERMITIDAS[0]
ESCRITA = sdk_adapter._PREFIXOS_TOOLS_NEGADAS[0]


def _handler_vazio(nome: str, params: object) -> sdk_adapter.PermissaoDecisao:
    return sdk_adapter.PermissaoDecisao(True, "ok")


def test_sdk_request_system_prompt_retrocompativel() -> None:
    legado = SDKRequest(prompt="p", ferramentas_permitidas=(), permission_handler=_handler_vazio)
    assert legado.system_prompt is None and legado.modelo is None
    novo = SDKRequest(prompt="p", ferramentas_permitidas=("delegar",), permission_handler=_handler_vazio,
                      system_prompt="sistema")
    assert novo.system_prompt == "sistema"


def test_sdk_response_defaults_retrocompativeis() -> None:
    r = SDKResponse(achados=(), premium_requests_consumidos=1)
    assert r.texto == "" and r.tool_events == () and r.turnos_consumidos == 1
    r2 = SDKResponse(achados=(), premium_requests_consumidos=0, texto="x",
                     tool_events=({"tool": "delegar", "para": "a"},))
    assert r2.tool_events[0]["para"] == "a"


def test_agent_audit_default_nega_leitura_com_escopo_vazio() -> None:
    h = construir_permission_handler_read_only([])
    assert not h(LEITURA, {"path": "qualquer.py"}).permitido is True


def test_strict_empty_scope_false_preserva_opt_in_legado() -> None:
    h = construir_permission_handler_read_only([], strict_empty_scope=False)
    assert h(LEITURA, {"path": "a.py"}).permitido is True


def test_strict_empty_scope_true_nega_leitura_vazia() -> None:
    h = construir_permission_handler_read_only([], strict_empty_scope=True)
    d = h(LEITURA, {"path": "a.py"})
    assert d.permitido is False and "strict" in d.motivo


def test_strict_nao_afeta_escopo_preenchido() -> None:
    h = construir_permission_handler_read_only(["a.py"], strict_empty_scope=True)
    assert h(LEITURA, {"path": "a.py"}).permitido is True
    assert h(LEITURA, {"path": "b.py"}).permitido is False


def test_delegar_sempre_permitido_e_escrita_sempre_negada() -> None:
    for strict in (False, True):
        h = construir_permission_handler_read_only([], strict_empty_scope=strict)
        assert h("delegar", {}).permitido is True
        assert h(ESCRITA + "_x", {}).permitido is False
        assert h("ferramenta_desconhecida", {}).permitido is False


def test_compor_prompt_com_e_sem_system_prompt() -> None:
    sem = SDKRequest(prompt="PEDIDO", ferramentas_permitidas=(), permission_handler=_handler_vazio)
    com = SDKRequest(prompt="PEDIDO", ferramentas_permitidas=(), permission_handler=_handler_vazio,
                     system_prompt="REGRAS")
    assert sdk_adapter._DELIM_SYSTEM_INICIO not in sdk_adapter._compor_prompt(sem)
    composto = sdk_adapter._compor_prompt(com)
    assert sdk_adapter._DELIM_SYSTEM_INICIO in composto and "REGRAS" in composto and "PEDIDO" in composto


def test_permission_read_requires_target_and_explicit_audit_scope():
    handler = construir_permission_handler_read_only(["README.md"], strict_empty_scope=True)
    assert handler("ler_arquivo", {"path": "README.md"}).permitido
    assert not handler("ler_arquivo", {}).permitido
    assert not handler("ler_arquivo", {"path": "other.md"}).permitido
    empty = construir_permission_handler_read_only([], strict_empty_scope=True)
    assert not empty("ler_arquivo", {"path": "README.md"}).permitido


def test_technical_evaluation_reuses_session_with_no_repository_permissions(monkeypatch):
    from governance_runner.runner.sdk_adapter import SDKResponse, _ClienteSDKReal

    seen = []
    def invoke(_client, request):
        seen.append(request)
        return SDKResponse(achados=(), premium_requests_consumidos=1, texto="Delegado: @developer")

    monkeypatch.setattr(_ClienteSDKReal, "invoke", invoke)
    adapter = _ClienteSDKReal("offline")
    result = adapter.avaliar_com_instrucoes("pedido", instrucoes="diretrizes", modelo="modelo")
    assert result.texto == "Delegado: @developer"
    request = seen[0]
    assert request.prompt == "pedido" and request.system_prompt == "diretrizes"
    assert request.modelo == "modelo" and request.ferramentas_permitidas == ()
    assert not request.permission_handler("read_file", {"path": "README.md"}).permitido
    assert not request.permission_handler("delegar", {"para": "developer"}).permitido



@pytest.mark.parametrize("registration", ["unsupported", "incompatible"])
def test_missing_sdk_delegation_is_reported_without_registering_a_tool(
    monkeypatch, grafo_agent_audit, registration
) -> None:
    from governance_runner.runner.budget import Budget
    from governance_runner.runner.use_cases import executar_agent_audit

    class Idle:
        pass

    class Session:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return False

        def on(self, callback):
            self.callback = callback

        async def send(self, _prompt):
            self.callback(SimpleNamespace(data=Idle()))

    options = {}

    class Client:
        def __init__(self, **_):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return False

        async def create_session(self, **kwargs):
            options.update(kwargs)
            return Session()

    def tool_with_incompatible_contract(**_):
        raise TypeError("incompatible registration")

    sdk = SimpleNamespace(CopilotClient=Client)
    if registration == "incompatible":
        sdk.Tool = tool_with_incompatible_contract
        sdk.ToolResult = SimpleNamespace
    monkeypatch.setitem(sys.modules, "copilot", sdk)
    monkeypatch.setitem(
        sys.modules,
        "copilot.session_events",
        SimpleNamespace(AssistantMessageData=type("AssistantMessage", (), {}), AssistantIdleData=Idle),
    )

    report = executar_agent_audit(
        "develop", sdk_adapter._ClienteSDKReal("test-token"), Budget(), grafo_agent_audit
    )
    assert report.veredito == "neutral"
    assert report.motivo == "capability_unavailable"
    assert report.achados == ()
    assert "tools" not in options
    assert "task" in options["excluded_tools"]


@pytest.mark.parametrize("case", ["read_only", "insufficient", "mutation", "plan_materialization", "technical", "technical-developer", "technical-test-engineer", "technical-unbound", "technical-wrong-root"])
def test_sdk_transports_graph_facts_and_keeps_read_only_permissions(monkeypatch, tmp_path, case):
    import json

    from governance_runner.routing.model import Fase, GraphDispatch, Sessao, Workflow

    from pathlib import Path

    technical = case.startswith("technical")
    role = {"technical-developer": "developer", "technical-test-engineer": "test-engineer"}.get(case, "arch-advisor")
    trace, evidence_id = "headless-delivery", "a" * 64
    producer = {"n": 1, "step_id": "grounding", "agent": "@codegraph-engine", "gate": "none",
                "graph_requirement": {"level": "required", "mode": "architecture_analysis", "project": "api"}}
    stage = {"n": 2, "step_id": "parecer", "nome": "parecer", "agent": "@" + role, "gate": "none",
             "graph_inputs": ["grounding"], "mutates": case == "mutation"}
    if case == "plan_materialization":
        stage["effect_class"] = "plan_materialization"
    claim = {"evidence_id": evidence_id, "mode": "architecture_analysis",
             "scope": {"project": "api", "workflow_trace_id": trace, "target_files": ["service.py"]},
             "facts": {"service.py": {"dependencies": ["policy.py"]}}, "provenance": {"verbose": "x" * 8000}}
    if case == "insufficient":
        claim["facts"] = {}
    if technical:
        (tmp_path / "pyproject.toml").write_text("[tool.pytest.ini_options]\n", encoding="utf-8")
    scope = {"source": "binding", "project": "api", "target_files": ["service.py"]} if technical else {}
    governance_root = tmp_path
    if technical:
        from shutil import copytree

        source = Path(__file__).resolve().parents[4] / ".github"
        governance_root = tmp_path / "governance"
        for folder in ("agents", "instructions", "skills"):
            copytree(source / folder, governance_root / ".github" / folder)
        (governance_root / ".github/projects.local.yaml").write_text(
            json.dumps({"projetos": [{"id": "api", "path_externo": str(tmp_path)}]}), encoding="utf-8",
        )
    graph_dispatch = GraphDispatch(governance_root, Workflow.TECHNICAL_ANALYSIS,
                                   {"etapas": [producer, stage], "workflow_trace_id": trace}, scope=scope, trace=trace)
    graph_session = Sessao(Fase.EM_WORKFLOW, Workflow.TECHNICAL_ANALYSIS, 2, role,
                           graph_dispatch=graph_dispatch, graph_progress=1,
                           graph_completed=(("grounding", {"claim": claim}),))
    payloads, options = [], {}

    class Idle:
        pass

    class Session:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return False

        def on(self, callback):
            self.callback = callback

        async def send(self, prompt):
            payloads.append(prompt)
            self.callback(SimpleNamespace(data=Idle()))

    class Client:
        def __init__(self, **_):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return False

        async def create_session(self, **kwargs):
            options.update(kwargs)
            return Session()

    monkeypatch.setitem(sys.modules, "copilot.generated.rpc", None)
    monkeypatch.setitem(sys.modules, "copilot", SimpleNamespace(CopilotClient=Client))
    monkeypatch.setitem(sys.modules, "copilot.session_events",
                        SimpleNamespace(AssistantMessageData=type("AssistantMessage", (), {}), AssistantIdleData=Idle))
    request = SDKRequest("Analise servico", ("ler_arquivo",),
                         sdk_adapter.construir_permission_handler_read_only(("service.py",)),
                         graph_session=graph_session, technical_project_root=(
                             governance_root if case == "technical-wrong-root" else
                             tmp_path if technical and case != "technical-unbound" else None
                         ))
    client = sdk_adapter._ClienteSDKReal("test-token")
    if case in {"insufficient", "mutation", "plan_materialization", "technical-unbound", "technical-wrong-root"}:
        reason = {"insufficient": "graph_context_facts_missing", "mutation": "graph_headless_read_only", "plan_materialization": "graph_headless_read_only",
                  "technical-unbound": "technical_project_binding_required",
                  "technical-wrong-root": "technical_project_binding_required"}[case]
        with pytest.raises(sdk_adapter.SDKAdapterUnavailableError, match=reason):
            client.invoke(request)
        assert payloads == []
        return
    client.invoke(request)
    assert len(payloads) == 1
    lines = payloads[0].splitlines()
    payload = json.loads(lines[-1] if not technical else next(line for line in lines if line.startswith('{"agent"')))
    if technical:
        delivered = json.loads(lines[-1])
        assert delivered["trace"] == trace and delivered["context"]["role"] == role
        assert delivered["context"]["test_runner"] == "pytest"
        assert {"seguranca", "resultado"} <= set(delivered["context"]["operation_phases"])
        assert any("verification-before-completion" in row["path"] for row in delivered["content"]["phase_resultado"])
        assert any("python-backend-patterns" in row["path"] for row in delivered["content"]["contextual_skill_artifacts"])
        assert any("python-backend.instructions.md" in row["path"] for row in delivered["content"]["adapter_artifacts"])
    assert payload["trace"] == trace and payload["agent"] == "@" + role and payload["handoff_seq"] == 2
    assert payload["structural_context"]["evidence"][0]["facts"] == claim["facts"]
    assert "x" * 8000 not in payloads[0]
    assert payload["graph_delivery_digest"] == graph_session.next_dispatch["delivery_digests"]["@" + role]
    bridge = options["on_permission_request"]
    assert bridge(SimpleNamespace(tool_name="write_file"), {"path": "service.py"})["permissionDecision"] == "deny"
    assert bridge(SimpleNamespace(tool_name="ler_arquivo"), {"path": "service.py"})["permissionDecision"] == "allow"


def test_adapter_failure_keeps_cli_exit_code_and_only_reports_safe_reason(
    monkeypatch, capsys, grafo_agent_audit
) -> None:
    from governance_runner import cli

    async def unavailable(_client, _request):
        raise OSError("detalhe-sensivel-do-adapter")

    monkeypatch.setattr(sdk_adapter._ClienteSDKReal, "_invoke_async", unavailable)
    monkeypatch.setenv(cli.COPILOT_SDK_TOKEN_ENV, "test-token")
    monkeypatch.setattr(cli, "carregar_grafo", lambda *_: grafo_agent_audit)
    monkeypatch.setattr(cli, "criar_cliente_sdk_real", sdk_adapter._ClienteSDKReal)

    assert cli.main(["--use-case", "agent-audit", "--base", "develop"]) == 2
    captured = capsys.readouterr()
    assert "adapter_unavailable" in captured.err
    assert "detalhe-sensivel-do-adapter" not in captured.err
    assert not captured.out


def test_sdk_read_scope_compares_resolved_target_and_original_request(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "scoped").mkdir()
    file = tmp_path / "scoped" / "owned.py"
    other = tmp_path / "other.py"
    file.touch()
    other.touch()
    handler = construir_permission_handler_read_only(("scoped/owned.py",))
    assert handler(LEITURA, {"path": "scoped/owned.py", "resolved_path": str(file)}).permitido
    rejected = handler(LEITURA, {"path": "scoped/owned.py", "resolved_path": str(other)})
    assert not rejected.permitido
    assert rejected.motivo == "path_outside_scope"



def test_permission_bridge_rejects_on_adapter_failure(caplog) -> None:
    def unavailable(_tool_name, _params):
        raise OSError("detalhe-sensivel-do-adapter")

    request = SDKRequest(prompt="audit", ferramentas_permitidas=(), permission_handler=unavailable)
    result = sdk_adapter._avaliar_permissao_sdk(request, LEITURA, {"path": "src/owned.py"})
    assert not result.permitido
    assert result.motivo == "adapter_unavailable"
    assert "adapter_unavailable" in caplog.text
    assert "detalhe-sensivel-do-adapter" not in caplog.text



def test_read_scope_checks_the_physical_file_when_the_requested_name_is_a_link(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.chdir(tmp_path)
    target = tmp_path / "target.py"
    target.touch()
    try:
        (tmp_path / "alias.py").symlink_to(target)
    except OSError:
        pytest.skip("a plataforma não concedeu criação de links simbólicos")

    handler = construir_permission_handler_read_only(("alias.py",))
    result = handler(LEITURA, {"path": "alias.py", "resolved_path": str(target)})
    assert not result.permitido
    assert result.motivo == "outside_allowed_files"

    both_in_scope = construir_permission_handler_read_only(("alias.py", "target.py"))
    assert both_in_scope(LEITURA, {"path": "alias.py", "resolved_path": str(target)}).permitido


def test_deve_usar_timeout_do_ambiente_quando_variavel_valida(monkeypatch: pytest.MonkeyPatch) -> None:
    from governance_runner.runner import sdk_adapter

    monkeypatch.setenv("GOVERNANCE_RUNNER_SDK_TIMEOUT_S", "300")
    assert sdk_adapter._timeout_sessao_segundos() == 300.0


@pytest.mark.parametrize("valor", ["", "abc", "0", "-5"])
def test_deve_usar_timeout_padrao_quando_variavel_invalida(monkeypatch: pytest.MonkeyPatch, valor: str) -> None:
    from governance_runner.runner import sdk_adapter

    monkeypatch.setenv("GOVERNANCE_RUNNER_SDK_TIMEOUT_S", valor)
    assert sdk_adapter._timeout_sessao_segundos() == sdk_adapter._TIMEOUT_SESSAO_PADRAO_SEGUNDOS


def test_deve_preservar_causa_quando_adapter_indisponivel() -> None:
    from governance_runner.runner.sdk_adapter import SDKAdapterUnavailableError

    exc = SDKAdapterUnavailableError("RuntimeError: Sessao do Copilot SDK nao concluiu em 120.0s")
    assert str(exc).startswith("adapter_unavailable")
    assert "nao concluiu" in str(exc)
    assert str(SDKAdapterUnavailableError()) == "adapter_unavailable"


def test_model_identity_distinguishes_confirmation_mismatch_and_missing_evidence():
    from types import SimpleNamespace

    from governance_runner.runner.sdk_adapter import ModelCall, SDKResponse

    def response(*models):
        return SDKResponse((), 1, requested_model="model-a", model_calls=tuple(models))

    observed = ModelCall.from_usage(SimpleNamespace(
        model="requested", response_model="model-a", model_provider="provider-a",
        reasoning_effort="medium", input_tokens=10, output_tokens=2, cost=0.5,
    ))
    assert observed == ModelCall("model-a", "provider-a", "medium", 10, 2, 0.5)
    assert response(observed).effective_model == "model-a"
    assert response(observed).model_identity == "confirmed"
    assert response(observed, ModelCall("model-b")).model_identity == "mismatch"
    assert response(observed, ModelCall(None)).model_identity == "unconfirmed"
    assert response().effective_model is None
    assert response().model_identity == "unconfirmed"


def test_sdk_quota_failure_is_not_an_empty_success(monkeypatch):
    class SessionError:
        error_code = "quota_exceeded"
        status_code = 402

    class Session:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return False

        def on(self, callback):
            self.callback = callback

        async def send(self, _):
            self.callback(SimpleNamespace(data=SessionError()))

    class Client:
        def __init__(self, **_):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return False

        async def create_session(self, **_):
            return Session()

    monkeypatch.setitem(sys.modules, "copilot", SimpleNamespace(CopilotClient=Client))
    monkeypatch.setitem(sys.modules, "copilot.session_events", SimpleNamespace(
        AssistantMessageData=type("Message", (), {}), AssistantIdleData=type("Idle", (), {}),
        SessionErrorData=SessionError,
    ))
    with pytest.raises(sdk_adapter.SDKSessionError, match=r"quota_exceeded \(HTTP 402\)"):
        sdk_adapter._ClienteSDKReal("test-token").avaliar("Test")
