"""
sdk_adapter — Adaptador do Copilot SDK: sessão, custom tool `delegar()` e
permission handler read-only para o caso de uso `agent-audit`.

Contrato (BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md §5.2 / §9 RK-01, RK-05):
este módulo NUNCA importa o pacote real do Copilot SDK no escopo do módulo
(top-level) — o import é feito de forma tardia (lazy) dentro de
`criar_cliente_sdk_real`, permitindo que testes injetem um dublê/mock de
`CopilotSDKClient` sem que o SDK real esteja instalado.

Permission handler read-only (RK-05 — prompt injection): nega
categoricamente qualquer tool de escrita, shell ou rede; permite apenas
leitura de arquivos dentro do escopo do diff auditado e a tool customizada
`delegar()`.
"""

from __future__ import annotations

import asyncio
import os
import importlib
import inspect
import json
import logging
import tempfile
from dataclasses import dataclass, field
from pathlib import Path, PureWindowsPath
from typing import Any, Callable, Mapping, Protocol, Sequence

from governance_runner.policy import (
    GovernanceDecision,
    decide_handoff,
    decide_operation,
    decide_path_scope,
)
from governance_runner.routing.handoff import HandoffPayloadInvalidoError, validar_handoff
from governance_runner.routing.model import DecisaoRota, HandoffPayload, Sessao
from governance_runner.routing.stack_context import (
    DELIVERY_ROLES, StackContext, StackContextError, render_technical_delivery, scoped_dispatch_context,
)

logger = logging.getLogger(__name__)

__all__ = [
    "SDKRequest",
    "SDKResponse",
    "CopilotSDKClient",
    "SDKAuthenticationError",
    "SDKAdapterUnavailableError",
    "SessaoLimiteExcedidoError",
    "PermissaoDecisao",
    "DelegacaoResultado",
    "DelegacaoNaoAutorizadaError",
    "criar_delegar_tool",
    "construir_permission_handler_read_only",
    "criar_cliente_sdk_real",
]

# Timeout de segurança para uma sessão do Copilot SDK real (evita hang
# indefinido em CI caso o evento `SessionIdleData` nunca seja emitido —
# API confirmada via @deep-search, mas sem SLA documentado de latência).
_TIMEOUT_SESSAO_PADRAO_SEGUNDOS = 120.0
_ENV_TIMEOUT_SESSAO = "GOVERNANCE_RUNNER_SDK_TIMEOUT_S"


def _timeout_sessao_segundos() -> float:
    """Timeout da sessão SDK; `GOVERNANCE_RUNNER_SDK_TIMEOUT_S` sobrescreve o padrão.

    Modelos de raciocínio longo (ex.: Opus em blueprint completo) podem passar de 120s.
    Valor inválido ou não positivo cai no padrão.
    """
    bruto = os.environ.get(_ENV_TIMEOUT_SESSAO, "").strip()
    try:
        valor = float(bruto) if bruto else _TIMEOUT_SESSAO_PADRAO_SEGUNDOS
    except ValueError:
        return _TIMEOUT_SESSAO_PADRAO_SEGUNDOS
    return valor if valor > 0 else _TIMEOUT_SESSAO_PADRAO_SEGUNDOS


_TIMEOUT_SESSAO_SEGUNDOS = _TIMEOUT_SESSAO_PADRAO_SEGUNDOS

# Marcadores textuais de falha de autenticação (401/403/token invalido).
# Fallback pragmático: a API real ainda não expõe (confirmado via
# @deep-search) uma classe de exceção dedicada para 401/403 no SDK Python.
_MARCADORES_ERRO_AUTENTICACAO: tuple[str, ...] = (
    "401",
    "403",
    "unauthorized",
    "forbidden",
    "invalid token",
    "invalid_token",
    "authentication",
    "expired",
)


def _parece_erro_autenticacao(exc: BaseException) -> bool:
    """Heurística textual para classificar uma exceção do SDK como falha de autenticação."""
    texto = str(exc).lower()
    return any(marcador in texto for marcador in _MARCADORES_ERRO_AUTENTICACAO)


class SDKAuthenticationError(Exception):
    """Levantada quando a autenticação do Copilot SDK falha (401/403/token expirado)."""


class SessaoLimiteExcedidoError(RuntimeError):
    """Sessão isolada excedeu o teto de chamadas ao modelo e foi abortada (proteção de custo)."""


# Opções de `create_session` que isolam uma sessão de avaliação do ambiente local:
# sem ferramentas, sem MCP do usuário, sem instruções/skills/agents do repositório
# e com diretório de trabalho temporário. `available_tools` é obrigatória (fail-closed).
_OPCOES_ISOLAMENTO_OBRIGATORIAS: tuple[str, ...] = ("available_tools",)


class SDKSessionError(RuntimeError):
    """O serviço recusou a execução da sessão."""


class SDKAdapterUnavailableError(RuntimeError):
    """Uma sessão SDK não pôde confirmar a execução do adapter."""

    def __init__(self, detalhe: str | None = None) -> None:
        self.decision = decide_operation(adapter_available=False)
        self.detalhe = detalhe
        mensagem = self.decision.reason_code
        if detalhe:
            mensagem = f"{mensagem} ({detalhe[:300]})"
        super().__init__(mensagem)


# Nomes de tools categoricamente negados no permission handler read-only
# (RK-05): qualquer escrita em disco, execução de shell ou acesso de rede.
_PREFIXOS_TOOLS_NEGADAS: tuple[str, ...] = (
    "write_",
    "edit_",
    "create_",
    "delete_",
    "shell",
    "run_",
    "exec_",
    "network_",
    "http_",
    "fetch_",
    "subprocess",
    "escrever_",
    "gravar_",
    "criar_",
    "apagar_",
    "deletar_",
    "executar_",
)

_TOOLS_LEITURA_PERMITIDAS: tuple[str, ...] = (
    "read_file",
    "ler_arquivo",
    "grep_search",
    "list_dir",
    "file_search",
)


@dataclass(frozen=True)
class PermissaoDecisao:
    """Decisão binária do permission handler para uma chamada de tool."""

    permitido: bool
    motivo: str


@dataclass(frozen=True)
class SDKRequest:
    """Requisição enviada à sessão do Copilot SDK para um caso de uso do runner."""

    prompt: str
    ferramentas_permitidas: tuple[str, ...]
    permission_handler: Callable[[str, Mapping[str, Any]], PermissaoDecisao]
    modelo: str | None = None
    system_prompt: str | None = None
    delegar: Callable[[str, Mapping[str, Any]], DelegacaoResultado] | None = None
    # Sessão isolada: sem tools/MCP/instruções locais; system_prompt vira system message nativa.
    sessao_isolada: bool = False
    # Teto de chamadas ao modelo por sessão (eventos de uso); excedido => sessão abortada.
    max_chamadas_modelo: int | None = None
    graph_session: Sessao | None = None
    technical_project_root: Path | None = None


@dataclass(frozen=True)
class ModelCall:
    model: str | None
    provider: str | None = None
    reasoning_effort: str | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_multiplier: float | None = None

    @classmethod
    def from_usage(cls, event: Any) -> ModelCall:
        return cls(
            model=getattr(event, "response_model", None) or getattr(event, "model", None),
            provider=getattr(event, "model_provider", None) or getattr(event, "provider", None),
            reasoning_effort=getattr(event, "reasoning_effort", None),
            input_tokens=getattr(event, "input_tokens", None),
            output_tokens=getattr(event, "output_tokens", None),
            cost_multiplier=getattr(event, "cost", None),
        )


@dataclass(frozen=True)
class SDKResponse:
    """Resposta estruturada da sessão do Copilot SDK.

    `achados` segue o contrato de item de achado descrito em
    BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md §5.4:
    `{arquivo, linha, regra, severidade, mensagem}`.
    """

    achados: tuple[dict[str, Any], ...]
    premium_requests_consumidos: int
    turnos_consumidos: int = 1
    # Texto bruto da resposta (retrocompativel: default vazio) e eventos de
    # ferramenta capturados da sessao (ex.: {"tool": "delegar", "para": "x"}).
    texto: str = ""
    tool_events: tuple[dict[str, Any], ...] = ()
    requested_model: str | None = None
    model_calls: tuple[ModelCall, ...] = ()
    technical_delivery: Mapping[str, Any] | None = field(default=None, kw_only=True)
    _delegation_decision: GovernanceDecision | None = field(
        default=None, kw_only=True, repr=False, compare=False
    )


    @property
    def effective_model(self) -> str | None:
        observed = {call.model for call in self.model_calls}
        if len(observed) == 1:
            return next(iter(observed))
        return None

    @property
    def model_identity(self) -> str:
        # Comparação literal: aliases de cliente requerem mapeamento verificado.
        if self.requested_model and any(call.model and call.model != self.requested_model
                                        for call in self.model_calls):
            return "mismatch"
        if self.requested_model and self.effective_model == self.requested_model:
            return "confirmed"
        return "unconfirmed"


class CopilotSDKClient(Protocol):
    """Porta (Protocol) do cliente do Copilot SDK — permite injeção de dublê/mock.

    Nenhuma implementação real do SDK é importada por este módulo; apenas o
    contrato estrutural. A implementação real deve ser obtida via
    `criar_cliente_sdk_real` (import tardio) e nunca no topo do módulo
    (RK-01 — vendor lock-in / testabilidade sem o pacote instalado).
    """

    def invoke(self, request: SDKRequest) -> SDKResponse:
        """Invoca a sessão do SDK com a requisição informada e retorna a resposta estruturada."""
        ...


@dataclass(frozen=True)
class DelegacaoResultado:
    """Resultado de uma delegação aceita pela tool customizada `delegar()`."""

    para: str
    payload: HandoffPayload


class DelegacaoNaoAutorizadaError(Exception):
    """Levantada quando `delegar()` recebe um destino fora dos candidatos da `DecisaoRota`."""


def criar_delegar_tool(
    decisao: DecisaoRota,
    *,
    emissor_confiavel: str | None = None,
    technical_context: StackContext | None = None,
    governance_github: Path | None = None,
    project_root: Path | None = None,
) -> Callable[[str, Mapping[str, Any]], DelegacaoResultado]:
    """Restringe o handoff ao destino escolhido e ao emissor definido pelo host.

    A ausência do argumento de emissor mantém a API de validação estrutural
    para clientes legados. Adaptadores produtivos passam o emissor do host.
    """
    destinos_validos = {decisao.escolhido}

    def delegar(para: str, payload: Mapping[str, Any]) -> DelegacaoResultado:
        raw_handoff = dict(payload)
        if isinstance(raw_handoff.get("contexto"), Mapping):
            context = dict(raw_handoff["contexto"])
            context.pop("technical_context", None)
            raw_handoff["contexto"] = context
        handoff_validado = validar_handoff(raw_handoff)
        declarado = handoff_validado["emissor"]["nome"]
        decisao_handoff = decide_handoff(
            actor=declarado if emissor_confiavel is None else emissor_confiavel,
            claimed_emitter=declarado,
            requested_target=para,
            payload_target=handoff_validado["para"],
            allowed_targets=destinos_validos,
        )
        if not decisao_handoff.allowed:
            logger.info("governance_decision: %s", decisao_handoff.reason_code)
            if decisao_handoff.reason_code == "handoff_identity_mismatch":
                raise DelegacaoNaoAutorizadaError(decisao_handoff.reason_code)
            raise DelegacaoNaoAutorizadaError(
                f"{decisao_handoff.reason_code}: destino nao pertence aos candidatos da DecisaoRota "
                "ou difere do destino solicitado no payload"
            )
        if technical_context is not None:
            if para.lstrip("@") not in DELIVERY_ROLES or technical_context.role != para.lstrip("@"):
                raise DelegacaoNaoAutorizadaError("technical_context_role_mismatch")
            if governance_github is None or project_root is None or technical_context.unavailable_tools:
                raise DelegacaoNaoAutorizadaError("technical_context_unavailable")
            context = dict(handoff_validado["contexto"])
            context["technical_context"] = technical_context.handoff(governance_github, project_root)
            handoff_validado = validar_handoff({**handoff_validado, "contexto": context})
        return DelegacaoResultado(para=para, payload=handoff_validado)

    return delegar


def _resolver_caminho_de_leitura(caminho: str, resolvido_sdk: object, raiz: Path) -> str | None:
    """Devolve o alvo físico relativo após verificar a raiz e o caminho do SDK."""
    portavel = PureWindowsPath(caminho)
    if portavel.anchor or ".." in portavel.parts or "\x00" in caminho:
        return None
    try:
        resolvido = (raiz / caminho).resolve()
        relativo = resolvido.relative_to(raiz)
        if resolvido_sdk is not None and (
            not isinstance(resolvido_sdk, (str, Path)) or (raiz / resolvido_sdk).resolve() != resolvido
        ):
            return None
        return relativo.as_posix()
    except (OSError, RuntimeError, ValueError):
        return None


def construir_permission_handler_read_only(
    arquivos_em_escopo: Sequence[str],
    strict_empty_scope: bool = True,
) -> Callable[[str, Mapping[str, Any]], PermissaoDecisao]:
    """Permite apenas delegação validada e leitura dos caminhos exatos do diff."""
    escopo = frozenset(arquivos_em_escopo)
    escopo_portavel = frozenset(caminho.replace("\\", "/") for caminho in escopo)
    raiz = Path.cwd().resolve()

    def handler(tool_name: str, parametros: Mapping[str, Any]) -> PermissaoDecisao:
        nome_normalizado = tool_name.lower()
        if nome_normalizado == "delegar":
            return PermissaoDecisao(True, "tool de delegacao permitida (read-only)")
        if nome_normalizado in _TOOLS_LEITURA_PERMITIDAS:
            caminho = parametros.get("path") or parametros.get("arquivo") or ""
            if strict_empty_scope and not escopo:
                return PermissaoDecisao(False, "leitura negada: escopo vazio em modo strict_empty_scope")
            if not isinstance(caminho, str) or not caminho:
                return PermissaoDecisao(False, "leitura negada: caminho ausente")
            alvo_fisico = _resolver_caminho_de_leitura(caminho, parametros.get("resolved_path"), raiz)
            decisao = decide_path_scope(
                contained=alvo_fisico is not None,
                in_allowed_files=not escopo or (caminho in escopo and alvo_fisico in escopo_portavel),
            )
            if not decisao.allowed:
                logger.info("governance_decision: %s", decisao.reason_code)
            return PermissaoDecisao(decisao.allowed, decisao.reason_code)

        restrita = nome_normalizado.startswith(_PREFIXOS_TOOLS_NEGADAS)
        decisao = decide_operation(mutates=restrita, read_only=True, capability_available=restrita)
        logger.info("governance_decision: %s", decisao.reason_code)
        return PermissaoDecisao(decisao.allowed, decisao.reason_code)

    return handler


def criar_cliente_sdk_real(token: str, *, modelo: str | None = None) -> CopilotSDKClient:
    """Cria o cliente real do Copilot SDK (import tardio, RK-01/RK-06).

    API confirmada via @deep-search (github/copilot-sdk, pacote PyPI
    `github-copilot-sdk`, módulo importável `copilot`) nesta sessão —
    ver BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md, nota de pendencia de
    verificacao externa (agora resolvida).

    Args:
        token: Token de autenticação (`COPILOT_SDK_TOKEN`).
        modelo: Override opcional de modelo (menor multiplicador de custo).

    Raises:
        RuntimeError: Se o pacote do SDK não estiver instalado no extra
            `[sdk]` (mensagem descritiva, nunca falha silenciosa).
    """
    try:
        import copilot  # type: ignore[import-not-found]  # noqa: F401  (import tardio proposital)
    except ImportError as exc:  # pragma: no cover - depende de dependencia externa opcional
        raise RuntimeError(
            "Pacote do Copilot SDK nao instalado. Instale o extra "
            "'tools/headless-governance-runner[sdk]' ou injete um duble de "
            "CopilotSDKClient para testes locais."
        ) from exc

    return _ClienteSDKReal(token=token, modelo=modelo)


def _avaliar_permissao_sdk(
    request: SDKRequest, tool_name: str, params: Mapping[str, Any]
) -> PermissaoDecisao:
    from governance_runner.routing.graph_policy import requires_jira_write_authorization

    if requires_jira_write_authorization(tool_name):
        return PermissaoDecisao(False, "jira_scoped_authorization_unavailable")
    if request.graph_session is not None and tool_name.lower() not in _TOOLS_LEITURA_PERMITIDAS:
        return PermissaoDecisao(False, "graph_headless_read_only")
    try:
        return request.permission_handler(tool_name, params)
    except Exception:
        decisao = decide_operation(adapter_available=False)
        logger.warning("governance_decision: %s", decisao.reason_code)
        return PermissaoDecisao(decisao.allowed, decisao.reason_code)


class _ClienteSDKReal:
    """Ponte síncrona (`CopilotSDKClient.invoke`) sobre a API assíncrona nativa
    do pacote `github-copilot-sdk` (`copilot.CopilotClient`).

    Escopo PoC (subtask 26): 1 sessão descartável por chamada `invoke()`,
    sem streaming, com timeout de segurança `_TIMEOUT_SESSAO_SEGUNDOS`.
    `premium_requests_consumidos` é aproximado como `1` por turno nesta
    fase — a API do SDK ainda não expõe (confirmado via @deep-search) um
    contador de uso/billing granular por resposta.
    """

    def __init__(self, token: str, *, modelo: str | None = None) -> None:
        self._token = token
        self._modelo = modelo

    def invoke(self, request: SDKRequest) -> SDKResponse:
        try:
            return asyncio.run(self._invoke_async(request))
        except (SDKAuthenticationError, SessaoLimiteExcedidoError):
            raise
        except SDKSessionError:
            raise
        except Exception as exc:  # noqa: BLE001 - reclassifica ou repropaga
            if _parece_erro_autenticacao(exc):
                raise SDKAuthenticationError("authentication failed") from exc
            raise SDKAdapterUnavailableError(f"{exc.__class__.__name__}: {exc}") from exc

    def avaliar(self, prompt: str, *, modelo: str | None = None) -> SDKResponse:
        return self.avaliar_com_instrucoes(prompt, modelo=modelo)

    def avaliar_com_instrucoes(
        self,
        prompt: str,
        *,
        instrucoes: str | None = None,
        modelo: str | None = None,
        isolado: bool = False,
        max_chamadas_modelo: int | None = None,
    ) -> SDKResponse:
        """Evaluate a routing decision without authorizing repository operations.

        `isolado=True` remove ferramentas, MCP e instruções locais da sessão e usa
        `instrucoes` como system message nativa (avaliação de agents/paridade).
        """
        def negar_operacoes(_tool: str, _params: Mapping[str, Any]) -> PermissaoDecisao:
            return PermissaoDecisao(False, "avaliacao_sintetica_sem_operacoes")

        return self.invoke(SDKRequest(
            prompt=prompt,
            ferramentas_permitidas=(),
            permission_handler=negar_operacoes,
            modelo=modelo,
            system_prompt=instrucoes,
            sessao_isolada=isolado,
            max_chamadas_modelo=max_chamadas_modelo,
        ))

    async def _invoke_async(self, request: SDKRequest) -> SDKResponse:
        import copilot
        session_events = importlib.import_module("copilot.session_events")
        idle_types = tuple(
            tipo for nome in ("AssistantIdleData", "SessionIdleData")
            if isinstance(tipo := getattr(session_events, nome, None), type)
        )
        try:
            from copilot.generated.rpc import PermissionDecisionApproveOnce, PermissionDecisionReject
        except ImportError:
            PermissionDecisionApproveOnce = PermissionDecisionReject = None

        def _bridge_permissao(perm_request: Any, invocation: Mapping[str, Any]) -> Any:
            tool_name = str(
                getattr(perm_request, "tool_name", None)
                or invocation.get("toolName")
                or invocation.get("tool_name")
                or ""
            )
            params = dict(invocation)
            args = getattr(perm_request, "args", None)
            if isinstance(args, Mapping):
                params.update(args)
            if type(perm_request).__name__ == "PermissionRequestRead":
                tool_name = "ler_arquivo"
                params["path"] = getattr(perm_request, "path", None) or params.get("path")
                params["resolved_path"] = getattr(perm_request, "resolved_path", None)
            decisao = _avaliar_permissao_sdk(request, tool_name, params)
            if PermissionDecisionApproveOnce is not None and PermissionDecisionReject is not None:
                if decisao.permitido:
                    return PermissionDecisionApproveOnce()
                return PermissionDecisionReject(feedback=decisao.motivo)
            return {"permissionDecision": "allow" if decisao.permitido else "deny"}

        fragmentos_resposta: list[str] = []
        eventos_ferramenta: list[dict[str, Any]] = []
        model_calls: list[ModelCall] = []
        concluido = asyncio.Event()
        tipo_uso = getattr(session_events, "AssistantUsageData", None)
        tipo_falha = getattr(session_events, "SessionErrorData", None)
        falhas_sessao: list[tuple[str, int | None]] = []
        contagem = {"chamadas_modelo": 0, "limite_excedido": 0}

        def _on_event(event: Any) -> None:
            dado = getattr(event, "data", None)
            if isinstance(dado, session_events.AssistantMessageData):
                fragmentos_resposta.append(str(dado.content))
            elif isinstance(tipo_falha, type) and isinstance(dado, tipo_falha):
                code = getattr(dado, "error_code", None) or getattr(dado, "error_type", None)
                falhas_sessao.append((code or "session_error", getattr(dado, "status_code", None)))
                concluido.set()
            elif isinstance(dado, idle_types):
                concluido.set()
            elif isinstance(tipo_uso, type) and isinstance(dado, tipo_uso):
                contagem["chamadas_modelo"] += 1
                model_calls.append(ModelCall.from_usage(dado))
                limite = request.max_chamadas_modelo
                if limite is not None and contagem["chamadas_modelo"] > limite:
                    contagem["limite_excedido"] = 1
                    concluido.set()
            elif dado is not None and "tool" in type(dado).__name__.lower():
                # Best-effort: API de eventos de ferramenta nao documentada; se
                # ausente, tool_events fica vazio (fallback text_banner no evaluator).
                nome = getattr(dado, "tool_name", None) or getattr(dado, "name", None)
                args = getattr(dado, "arguments", None) or getattr(dado, "args", None)
                evento: dict[str, Any] = {"tool": str(nome or "")}
                if isinstance(args, Mapping):
                    evento.update({str(k): v for k, v in args.items()})
                eventos_ferramenta.append(evento)

        opcoes_tools: dict[str, Any] = {}
        delegacao_indisponivel = None
        if not request.ferramentas_permitidas or request.delegar is not None:
            opcoes_tools["excluded_tools"] = ["task"]
        with tempfile.TemporaryDirectory(prefix="gov-eval-") as dir_isolado:
            return await self._executar_sessao(
                copilot, request, _bridge_permissao, _on_event, opcoes_tools, concluido,
                contagem, fragmentos_resposta, eventos_ferramenta, delegacao_indisponivel,
                dir_isolado, model_calls, falhas_sessao,
            )

    async def _executar_sessao(
        self,
        copilot: Any,
        request: SDKRequest,
        bridge_permissao: Callable[..., Any],
        on_event: Callable[[Any], None],
        opcoes_tools: dict[str, Any],
        concluido: asyncio.Event,
        contagem: dict[str, int],
        fragmentos_resposta: list[str],
        eventos_ferramenta: list[dict[str, Any]],
        delegacao_indisponivel: GovernanceDecision | None,
        dir_isolado: str,
        model_calls: list[ModelCall],
        falhas_sessao: list[tuple[str, int | None]],
    ) -> SDKResponse:
        delivery = {}
        prompt = _compor_prompt(request, delivery_metadata=delivery)
        opcoes_cliente: dict[str, Any] = {"github_token": self._token}
        if request.sessao_isolada:
            opcoes_cliente["working_directory"] = dir_isolado
        async with copilot.CopilotClient(
            **_filtrar_opcoes(copilot.CopilotClient, opcoes_cliente, obrigatorias=("github_token",))
        ) as client:
            if request.delegar is not None and "delegar" in request.ferramentas_permitidas:
                tool = _registrar_delegacao(copilot, request, client.create_session)
                if tool is None:
                    delegacao_indisponivel = decide_operation(capability_available=False)
                    logger.warning("runtime_delegacao_indisponivel: %s", delegacao_indisponivel.reason_code)
                else:
                    opcoes_tools["tools"] = [tool]
            opcoes_sessao: dict[str, Any] = {
                "on_permission_request": bridge_permissao,
                "model": request.modelo or self._modelo,
                **opcoes_tools,
            }
            obrigatorias: tuple[str, ...] = ("on_permission_request",)
            if request.sessao_isolada:
                opcoes_sessao.pop("excluded_tools", None)
                opcoes_sessao.update(_opcoes_sessao_isolada(request, dir_isolado))
                obrigatorias = (*obrigatorias, *_OPCOES_ISOLAMENTO_OBRIGATORIAS)
            async with await client.create_session(
                **_filtrar_opcoes(client.create_session, opcoes_sessao, obrigatorias=obrigatorias)
            ) as session:
                session.on(on_event)
                await session.send(prompt)
                try:
                    timeout = _timeout_sessao_segundos()
                    await asyncio.wait_for(concluido.wait(), timeout=timeout)
                except asyncio.TimeoutError as exc:
                    await _abortar_silenciosamente(session)
                    raise RuntimeError(
                        f"Sessao do Copilot SDK nao concluiu em {timeout}s "
                        "(timeout de seguranca — possivel travamento de rede/runtime)."
                    ) from exc
                if falhas_sessao:
                    code, status = falhas_sessao[0]
                    status_text = f" (HTTP {status})" if status is not None else ""
                    raise SDKSessionError(f"{code}{status_text}")
                if contagem["limite_excedido"]:
                    await _abortar_silenciosamente(session)
                    raise SessaoLimiteExcedidoError(
                        f"sessao abortada: {contagem['chamadas_modelo']} chamadas ao modelo "
                        f"(limite {request.max_chamadas_modelo})"
                    )

        texto_resposta = "\n".join(fragmentos_resposta)
        return SDKResponse(
            achados=_parsear_achados(texto_resposta),
            premium_requests_consumidos=max(1, contagem["chamadas_modelo"]),
            turnos_consumidos=max(1, contagem["chamadas_modelo"]),
            texto=texto_resposta,
            tool_events=tuple(eventos_ferramenta),
            requested_model=request.modelo or self._modelo,
            model_calls=tuple(model_calls),
            technical_delivery={**delivery, "provenance": "sdk_session_send"} if delivery else None,
            _delegation_decision=delegacao_indisponivel,
        )



def _opcoes_sessao_isolada(request: SDKRequest, dir_isolado: str) -> dict[str, Any]:
    """Opções que impedem a sessão de herdar ferramentas, MCP, instruções e skills locais."""
    opcoes: dict[str, Any] = {
        "available_tools": [],
        "mcp_servers": {},
        "enable_config_discovery": False,
        "skip_custom_instructions": True,
        "enable_skills": False,
        "custom_agents_local_only": True,
        "working_directory": dir_isolado,
    }
    if request.system_prompt:
        opcoes["system_message"] = {"mode": "replace", "content": request.system_prompt}
    return opcoes


def _filtrar_opcoes(
    alvo: Callable[..., Any], opcoes: Mapping[str, Any], *, obrigatorias: Sequence[str] = ()
) -> dict[str, Any]:
    """Mantém só as opções aceitas pela versão instalada do SDK; falha se faltar uma obrigatória."""
    try:
        parametros = inspect.signature(alvo).parameters
    except (TypeError, ValueError):
        return dict(opcoes)
    if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in parametros.values()):
        return dict(opcoes)
    aceitas = {k: v for k, v in opcoes.items() if k in parametros}
    ignoradas = sorted(set(opcoes) - set(aceitas))
    faltando = [k for k in obrigatorias if k in opcoes and k not in aceitas]
    if faltando:
        raise RuntimeError(f"SDK instalado nao suporta opcoes obrigatorias: {faltando}")
    if ignoradas:
        logger.warning("opcoes de sessao nao suportadas pelo SDK instalado: %s", ignoradas)
    return aceitas


async def _abortar_silenciosamente(session: Any) -> None:
    abortar = getattr(session, "abort", None)
    if callable(abortar):
        try:
            resultado = abortar()
            if inspect.isawaitable(resultado):
                await resultado
        except Exception:  # noqa: BLE001 - abort é best-effort
            logger.warning("falha ao abortar sessao do SDK", exc_info=True)


def _registrar_delegacao(
    copilot: Any, request: SDKRequest, criar_sessao: Callable[..., Any]
) -> Any:
    try:
        parametros = inspect.signature(criar_sessao).parameters
    except (TypeError, ValueError):
        parametros = {}
    aceita_tools = "tools" in parametros or any(
        parametro.kind == inspect.Parameter.VAR_KEYWORD for parametro in parametros.values()
    )
    sdk_tool = getattr(copilot, "Tool", None)
    tool_result = getattr(copilot, "ToolResult", None)
    if not aceita_tools or not callable(sdk_tool) or not callable(tool_result):
        return None
    delegar = request.delegar
    assert delegar is not None

    def executar(invocation: Any) -> Any:
        argumentos = getattr(invocation, "arguments", None)
        if not isinstance(argumentos, Mapping):
            return tool_result(result_type="failure", text_result_for_llm="Handoff inválido.")
        para, payload = argumentos.get("para"), argumentos.get("payload")
        if not _avaliar_permissao_sdk(request, "delegar", argumentos).permitido:
            return tool_result(result_type="denied", text_result_for_llm="Handoff não autorizado.")
        if not isinstance(para, str) or not isinstance(payload, Mapping):
            return tool_result(result_type="failure", text_result_for_llm="Handoff inválido.")
        try:
            resultado = delegar(para, payload)
        except (DelegacaoNaoAutorizadaError, HandoffPayloadInvalidoError):
            return tool_result(result_type="failure", text_result_for_llm="Handoff rejeitado.")
        return tool_result(text_result_for_llm=f"Handoff validado para {resultado.para}.")

    try:
        return sdk_tool(
            name="delegar",
            description="Valida um handoff de auditoria para o destino selecionado.",
            handler=executar,
            parameters={
                "type": "object",
                "properties": {"para": {"type": "string"}, "payload": {"type": "object"}},
                "required": ["para", "payload"],
                "additionalProperties": False,
            },
        )
    except (TypeError, ValueError):
        return None


_DELIM_SYSTEM_INICIO = "<<<SYSTEM_PROMPT>>>"
_DELIM_SYSTEM_FIM = "<<<END_SYSTEM_PROMPT>>>"


def _require_registered_project(governance_root: Path, project: str | None, candidate: Path) -> Path:
    import yaml

    github = (governance_root / ".github").resolve()
    registry = github / "projects.local.yaml"
    if not project or registry.is_symlink() or not github.is_relative_to(governance_root.resolve()):
        raise PermissionError("technical_project_binding_required")
    try:
        data = yaml.safe_load(registry.read_text(encoding="utf-8"))
        entries = [row for row in data["projetos"] if isinstance(row, dict) and row.get("id") == project]
        if len(entries) == 1:
            registered = Path(entries[0]["path_externo"])
            if registered.is_absolute() and registered.is_dir() and registered.resolve() == candidate.resolve():
                return registered.resolve()
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
        raise PermissionError("technical_project_binding_required") from exc
    raise PermissionError("technical_project_binding_required")


def _compor_prompt(request: SDKRequest, *, delivery_metadata: dict | None = None) -> str:
    """Compoe o prompt enviado a sessao.

    Fallback documentado: a API `system_message` da sessao nao esta confirmada
    no SDK; `system_prompt` vai como prefixo delimitado deterministico.
    Sem `system_prompt`, retorna `request.prompt` inalterado (retrocompativel).
    """
    prompt = request.prompt
    if request.graph_session is not None:
        from governance_runner.routing.graph_policy import (
            format_graph_dispatch, stage_has_possible_effect, technical_stage_requirement,
        )

        dispatch = request.graph_session.next_dispatch
        if not dispatch:
            raise PermissionError("graph_dispatch_unavailable")
        if dispatch.get("reasonCode"):
            raise PermissionError(dispatch["reasonCode"])
        if stage_has_possible_effect(dispatch) or request.delegar is not None:
            raise PermissionError("graph_headless_read_only")
        agent = "@" + request.graph_session.agente_ativo.lstrip("@")
        prompt += format_graph_dispatch(dispatch, agent)
        graph = request.graph_session.graph_dispatch
        if graph is not None:
            requirement = dispatch.get("technical_context", {}).get(agent)
            if requirement is None:
                requirement = technical_stage_requirement(
                    dispatch, graph.scope, graph.workflow, agent, dispatch.get("agent_modes", {}).get(agent),
                )
            if requirement is not None:
                if request.technical_project_root is None:
                    raise PermissionError("technical_project_binding_required")
                root = _require_registered_project(graph.root, requirement.get("project"), request.technical_project_root)
                dispatch = {**dispatch, "technical_context": {agent: requirement}}
                try:
                    technical = scoped_dispatch_context(
                        graph.root / ".github", root, {**requirement, "source": "binding"}, dispatch, agent.removeprefix("@"),
                        available_tools=request.ferramentas_permitidas,
                    )
                except StackContextError as exc:
                    raise PermissionError(str(exc)) from exc
                if technical is None:
                    raise PermissionError("technical_delivery_required")
                prompt += render_technical_delivery(technical)
                if delivery_metadata is not None:
                    delivery_metadata.update({key: technical[key] for key in (
                        "trace", "step_id", "step_attempt_id", "technical_context_digest",
                    ) if key in technical})
    if not request.system_prompt or request.sessao_isolada:
        return prompt
    return f"{_DELIM_SYSTEM_INICIO}\n{request.system_prompt}\n{_DELIM_SYSTEM_FIM}\n\n{prompt}"


def _parsear_achados(resposta_bruta: str) -> tuple[dict[str, Any], ...]:
    """Extrai achados estruturados da resposta textual do SDK (best-effort).

    Contrato esperado (BLUEPRINT §5.4): lista JSON de objetos
    `{arquivo, linha, regra, severidade, mensagem}`. Se a resposta não for
    JSON válido (agente não seguiu o formato solicitado no prompt), retorna
    um único achado informativo envolvendo o texto bruto — nunca lança
    exceção nem descarta silenciosamente o conteúdo da resposta.
    """
    texto = resposta_bruta.strip()
    if not texto:
        return ()
    try:
        dados = json.loads(texto)
    except (json.JSONDecodeError, ValueError):
        return (
            {
                "arquivo": "",
                "linha": None,
                "regra": "RESPOSTA_NAO_ESTRUTURADA",
                "severidade": "info",
                "mensagem": texto[:2000],
            },
        )
    if isinstance(dados, dict):
        dados = [dados]
    if not isinstance(dados, list):
        return ()
    return tuple(item for item in dados if isinstance(item, dict))

