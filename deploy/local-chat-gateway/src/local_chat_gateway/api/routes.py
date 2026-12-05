"""routes — `/healthz`, `/v1/models`, `/v1/chat/completions`.

Fase 3: integracao real (opcional) com o SDK do Copilot via
`sdk_session.stream_chat`, com fallback automatico para o stub
deterministico (Fase 1) quando o extra `[sdk]` nao esta instalado ou o
token nao esta configurado (`SDKUnavailableError`). Lobe Chat
envia `stream=true` por padrao -- ambos os caminhos (real e stub)
suportam streaming SSE.

O diretório de execução configurado vincula o turno a um projeto registrado.
O SDK recebe somente a raiz desse projeto em `additional_directories`.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import time
import uuid
from collections import OrderedDict
from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any, Final, Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.exc import SQLAlchemyError

from governance_runner.execution_profile import Impact
from governance_runner.routing.graph_policy import compiled_effect_class, execution_tool_kind, graph_json
from governance_runner.routing.stack_context import (
    operation_phase,
    StackContextError,
    resolve_stack_context,
    scoped_dispatch_context,
)

from local_chat_gateway import governance, governance_pipeline
from local_chat_gateway.prompts_catalog import resolver_skill_legada
from local_chat_gateway.knowledge import retrieve
from local_chat_gateway.api.schemas import (
    AgentCatalogItem,
    AgentCatalogResponse,
    ChatCompletion,
    ChatCompletionChoice,
    ChatCompletionChunk,
    ChatCompletionChunkChoice,
    ChatCompletionChunkDelta,
    ChatCompletionRequest,
    ChatMessage,
    CommandCatalogItem,
    CommandCatalogResponse,
    Model,
    ModelList,
    Usage,
    WorkspaceFileItem,
    WorkspaceFilesResponse,
)
from local_chat_gateway.auth import require_bearer_token
from local_chat_gateway.checkpoint_engine import parse_checkpoint_response
from local_chat_gateway.config import Settings, get_settings, operator_credential_fingerprint
from local_chat_gateway.permission_policy import (
    READ_ONLY_TOOL_PREFIXES,
    decidir_chamada_escopada,
    resolver_caminho_escopado,
    PermissionMode,
    PermissionPolicyStub,
    tool_call_nao_escrita_e_segura,
)
from local_chat_gateway.plan_attestation import load_plan_attestation
from local_chat_gateway.projects_catalog import carregar_projetos, resolver_vinculo_modulo
from local_chat_gateway.sdk_session import (
    PROMPT_TESTE_ELICITATION,
    SDKUnavailableError,
    WriteAuthorization,
    WriteAuthorizer,
    read_sdk_token,
    resolver_edicao_arquivo,
    resolver_elicitacao,
    resolver_pergunta_usuario,
    simular_elicitation_teste,
    stream_chat,
    stream_chat_ag_ui,
)
from local_chat_gateway.session_store import (
    SessionRecord,
    SessionStore,
    get_session_store,
)
from local_chat_gateway.telemetry import (
    emit_chat_trace,
    emit_governance_health_check_span,
    emit_governance_route_span,
    emit_governance_workflow_transition_span,
)
from local_chat_gateway.workspace_catalog import listar_arquivos_workspace

router = APIRouter()
logger = logging.getLogger(__name__)

_MODEL_ID: Final[Literal["deep-agents/router"]] = "deep-agents/router"
_STUB_CONTENT: Final[str] = (
    "stub: SDK real do Copilot ainda nao integrado nesta fase (RT-01)."
)
_STUB_COMPLETION_ID: Final[str] = "chatcmpl-stub"

# Handler de permissao conservador desta fase (nao-escopo -- ver docstring
# de `sdk_session.stream_chat`): nega toda tool exceto leitura simples e
# tools/comandos classificados como seguros por `permission_policy.
# tool_call_nao_escrita_e_segura` (ex.: `git --no-pager status/diff/log`
# via `run_in_terminal`), coerente com GATEWAY_PERMISSION_MODE=read_only
# default. Wiring completo com `PermissionPolicyStub` real (sessao/
# checkpoint) fica para fase futura.
#
# Bug real corrigido (2026-10-02): `pr-gatekeeper` (e qualquer outro agent
# que precise inspecionar o repositorio via `run_in_terminal`, ex.:
# `git --no-pager diff`/`git --no-pager log`) recebia "Negado pela politica
# local (GATEWAY_PERMISSION_MODE)." mesmo com `GATEWAY_PERMISSION_MODE=apply`
# no `.env` -- este handler so liberava tools cujo NOME comecasse com os
# prefixos de leitura abaixo, nunca inspecionando o COMANDO de uma tool de
# shell. A logica de classificacao foi centralizada (R-055) em
# `permission_policy.tool_call_nao_escrita_e_segura`, reaproveitada aqui E
# por `_governance_permission_handler`, para que a correcao beneficie
# TODOS os agents (nao apenas `pr-gatekeeper`) que dependam de
# `run_in_terminal` para operacoes read-only (git, ls, cat, etc.).
_READ_ONLY_TOOL_PREFIXES: Final[tuple[str, ...]] = READ_ONLY_TOOL_PREFIXES
"""Alias retrocompativel -- fonte real agora e
`permission_policy.READ_ONLY_TOOL_PREFIXES`."""


def _conservative_permission_handler(tool_name: str, params: Mapping[str, Any]) -> bool:
    """Handler de permissao conservador (Fase 3) -- leitura + comandos seguros."""
    return tool_call_nao_escrita_e_segura(tool_name, params)


# Marcador textual emitido por `sdk_session.stream_chat` quando o evento
# dedicado `SubagentStartedData` (RT-03, introspecao real confirmada via
# wheel `github_copilot_sdk==1.0.15`) dispara -- carrega o NOME REAL do
# agent invocado (`agent_display_name`/`agent_name`, ex.: `python-developer`),
# nao mais o nome literal da tool `run_subagent`. `_extrair_nome_tool_do_delta`
# precisa reconhecer este padrao para que `tools_executed` (telemetria
# `emit_chat_trace`) registre QUAL agent foi delegado, nao apenas que uma
# delegacao ocorreu.
_MARCADOR_SUBAGENT_INVOCADO: Final[str] = "**Subagent invocado:** `"
_PREFIXO_TELEMETRIA_SUBAGENT: Final[str] = "subagent:"


def _extrair_nome_tool_do_delta(delta: str) -> str | None:
    """Extrai o nome da tool/agent de um delta de inicio de execucao, se houver.

    Reconhece 2 padroes emitidos por `sdk_session.stream_chat`:
    1. Generico: `"tool: <nome> (iniciando)"` (`ToolExecutionStartData`) --
       retorna `<nome>` sem prefixo.
    2. Delegacao de agent: `"**Subagent invocado:** `<nome>`"`
       (`SubagentStartedData`, RT-03) -- retorna `"subagent:<nome>"`
       (prefixado) para que `tools_executed` distinga na telemetria um
       handoff de agent real (ex.: `subagent:python-developer`) de uma
       tool comum, sem perder QUAL agent foi invocado.

    Args:
        delta: Fragmento de texto (`delta.content`) recebido de `stream_chat`.

    Returns:
        str | None: Nome extraido (com prefixo `subagent:` no caso 2), ou
        `None` se `delta` nao for um evento de inicio reconhecido.
    """
    if _MARCADOR_SUBAGENT_INVOCADO in delta:
        resto = delta.split(_MARCADOR_SUBAGENT_INVOCADO, 1)[1]
        nome_agent = resto.split("`", 1)[0].strip()
        if nome_agent:
            return f"{_PREFIXO_TELEMETRIA_SUBAGENT}{nome_agent}"
        return None
    if "tool:" in delta and "(iniciando)" in delta:
        partes = delta.split("tool:")
        if len(partes) > 1:
            nome = partes[1].split("(")[0].strip()
            return nome or None
    return None


_AGENTE_ROUTER_PADRAO: Final[str] = "agent-router"


def _sessao_atual(record: SessionRecord | None) -> governance.Sessao:
    """Reconstroi a `governance.Sessao` imutavel a partir do `SessionRecord` persistido (T6/PR-6).

    Sessao sem registro ainda persistido (1o turno) ou sem `workflow` comeca
    sempre na `Fase.ROUTER` (AD-01) -- unica origem legal de um workflow (R-037).

    Guarda de invariante auto-corretiva (RK-06, bug real de producao
    2026-10-01, Addendum 7): `Fase.ROUTER` SEMPRE implica `workflow=None`
    (unica origem legal de workflow -- `_transicionar_a_partir_do_router`
    nunca retorna `Fase.ROUTER` com workflow preenchido). Linhas gravadas
    em `sessions` ANTES do fix do Addendum 6 (ou por qualquer outra via
    nao antecipada) podem conter `fase='router'` com `workflow`/`etapa`/
    `agente_ativo` residuais de um turno anterior -- um estado que o
    `governance_pipeline.preparar_turno` interpreta como "workflow ja
    ativo" (pois so checa `sessao.workflow is None`), gerando
    `TipoEvento.AVANCO_ETAPA` em vez de `DECISAO_ROTEAMENTO` e sendo
    rejeitado por `TransicaoInvalidaError` (R-037: "a partir da
    Fase.ROUTER so e aceita uma decisao de roteamento explicita").
    Sessoes com esse estado ficam travadas indefinidamente: como o TTL e
    renovado a cada `touch_session` (toda nova tentativa do usuario),
    `create_session` (que agora reseta corretamente) nunca e re-invocado
    enquanto a sessao continuar "viva". Esta funcao corrige a leitura
    (sem exigir migracao de dados) forcando `workflow=None`/`etapa=0`/
    `agente_ativo=padrao` sempre que `fase` resolver para `Fase.ROUTER`,
    independentemente do que estiver persistido no banco.
    """
    if record is None:
        return governance.Sessao(
            fase=governance.Fase.ROUTER,
            workflow=None,
            etapa=0,
            agente_ativo=_AGENTE_ROUTER_PADRAO,
        )
    try:
        fase = governance.Fase(record.fase)
    except ValueError:
        fase = governance.Fase.ROUTER

    if fase is governance.Fase.ROUTER:
        return governance.Sessao(
            fase=governance.Fase.ROUTER,
            workflow=None,
            etapa=0,
            agente_ativo=_AGENTE_ROUTER_PADRAO,
            aprovacoes=frozenset((record.aprovacoes or {}).keys()),
        )

    workflow: governance.Workflow | None = None
    if record.workflow is not None:
        try:
            workflow = governance.Workflow(record.workflow)
        except ValueError:
            workflow = None
    return governance.Sessao(
        fase=fase,
        workflow=workflow,
        etapa=record.etapa or 0,
        agente_ativo=record.agente_ativo or _AGENTE_ROUTER_PADRAO,
        aprovacoes=frozenset((record.aprovacoes or {}).keys()),
    )


def _governance_permission_handler(
    *,
    sessao: governance.Sessao,
    evento: governance.Evento,
    tabela: governance.TabelaTransicao,
    catalogo: governance.Catalogo,
    checkpoint_aberto: bool,
    workspace_root: Path | None,
    permission_mode: str,
    governance_root: Path,
    working_directory: Path,
    enable_workflow_writes: bool,
    compiled_stage_approved: bool | None = None,
    technical_phases: frozenset[str] | None = None,
    verification_authorizer: Callable[[str, Path], bool] | None = None,
) -> Callable[[str, Mapping[str, Any]], bool]:
    """Use the same scoped authorization regardless of the governance flag."""
    policy = (
        PermissionPolicyStub(mode=PermissionMode(permission_mode), workspace_root=workspace_root)
        if enable_workflow_writes and workspace_root is not None
        else None
    )

    role = sessao.agente_ativo.removeprefix("@")
    verification_enabled = (verification_authorizer is not None and role in {"developer", "test-engineer"}
                            and permission_mode == "apply" and compiled_stage_approved is True and not checkpoint_aberto)

    def verify(command: str, cwd: Path) -> bool:
        if not verification_enabled or verification_authorizer is None:
            return False
        if role == "test-engineer" and command not in {"npm test", "npm run test"}:
            return False
        return verification_authorizer(command, cwd)

    def _handler(tool_name: str, params: Mapping[str, Any]) -> bool:
        execution = execution_tool_kind(tool_name)
        if technical_phases is not None:
            if execution is not None and "terminal" not in technical_phases:
                return False
            if (execution == "batch" and enable_workflow_writes and isinstance(params.get("commands"), list)
                and len(params["commands"]) > 1 and "lote" not in technical_phases):
                return False
            if tool_name == "write" and "gate_plano" not in technical_phases:
                return False
        if tool_name != "write":
            return decidir_chamada_escopada(
                tool_name, params, workspace_root=workspace_root, governance_root=governance_root,
                working_directory=working_directory,
                verification_authorizer=verify if verification_enabled else None,
            ).allowed
        if policy is None:
            return False
        path = resolver_caminho_escopado(params.get("path"), workspace_root, relative_to=working_directory)
        if path is None:
            return False
        return policy.autorizar_escrita(
            sessao=sessao, evento=evento, tabela=tabela, catalogo=catalogo,
            checkpoint_aberto=checkpoint_aberto, caminho_destino=path,
            compiled_stage_approved=compiled_stage_approved,
        ).allowed

    _handler.allows_attested_verification = verification_enabled
    return _handler


def _session_store_configurado(
    settings: Settings = Depends(get_settings),
) -> SessionStore:
    """Dependencia FastAPI que instancia o `SessionStore` com os valores REAIS
    de `Settings` (`gateway_db_path`, `gateway_session_ttl_s`,
    `gateway_max_premium_per_day`).

    Bug real de producao encontrado em 2026-10-02: os 3 endpoints usavam
    `Depends(get_session_store)` DIRETO -- FastAPI invoca a dependencia sem
    nenhum argumento quando ela nao declara seus proprios `Depends(...)`,
    entao `get_session_store()` SEMPRE caia nos defaults hardcoded da
    funcao (`db_path=None` -> `/app/data/gateway.db`, `max_premium_per_day=
    100`), IGNORANDO silenciosamente `GATEWAY_DB_PATH`/
    `GATEWAY_SESSION_TTL_S`/`GATEWAY_MAX_PREMIUM_PER_DAY` configurados via
    `.env`/`dev_watch.py`. No Windows, o path hardcoded `/app/data/
    gateway.db` resolve (via `pathlib`) para `<DRIVE_ATUAL>:\\app\\data\\
    gateway.db` -- um banco SQLite paralelo, nunca limpo entre sessoes de
    teste, que acumulava o teto diario (`budget_daily`) de TODAS as
    execucoes anteriores do dia, até estourar `GATEWAY_MAX_PREMIUM_PER_DAY`
    e devolver 429 ("Teto diario de requisicoes atingido") mesmo em uma
    instancia de gateway recem-reiniciada -- o chat "nao respondia nada"
    silenciosamente. Esta funcao fecha o wiring: o `SessionStore` agora
    sempre usa o `db_path`/TTL/teto diario resolvidos de `Settings`.
    """
    return get_session_store(
        settings.gateway_db_path,
        session_ttl_s=settings.gateway_session_ttl_s,
        max_premium_per_day=settings.gateway_max_premium_per_day,
    )


@router.get("/healthz")
async def healthz(
    request: Request,
    settings: Settings = Depends(get_settings),
    session_store: SessionStore = Depends(_session_store_configurado),
) -> dict[str, str]:
    """Healthcheck sem autenticacao — nunca chama o Copilot SDK.

    T7/PR-7: emite (fire-and-forget, nao bloqueia a resposta) o span
    customizado `governance.health_check` com os 4 sinais de saude agregados
    (`deep_agents.health.*`): grafo de roteamento carregado, token do SDK
    legivel, coletor OTel configurado e teto diario nao esgotado.
    """
    graph_ok = getattr(request.app.state, "grafo", None) is not None
    sdk_token_ok = False
    try:
        read_sdk_token(settings.copilot_sdk_token_file)
        sdk_token_ok = True
    except Exception:
        sdk_token_ok = False
    collector_ok = bool(settings.otel_exporter_otlp_endpoint)
    hoje = time.strftime("%Y-%m-%d", time.gmtime())
    budget_ok = not session_store.is_daily_budget_exhausted(hoje)
    await emit_governance_health_check_span(
        settings.otel_exporter_otlp_endpoint,
        session_id="healthz",
        graph_ok=graph_ok,
        sdk_token_ok=sdk_token_ok,
        collector_ok=collector_ok,
        budget_ok=budget_ok,
    )
    return {"status": "ok"}


@router.get("/v1/models", dependencies=[Depends(require_bearer_token)])
async def list_models() -> ModelList:
    """Lista apenas `deep-agents/router` (R-037 — sem modelo por agent)."""
    return ModelList(data=[Model(id=_MODEL_ID)])


_LIMITE_ARQUIVOS_PADRAO: Final[int] = 30
_LIMITE_ARQUIVOS_MAXIMO: Final[int] = 200


@router.get("/v1/workspace/files", dependencies=[Depends(require_bearer_token)])
async def list_workspace_files(
    q: str = "",
    limit: int = _LIMITE_ARQUIVOS_PADRAO,
    settings: Settings = Depends(get_settings),
) -> WorkspaceFilesResponse:
    """Picker `#` do composer (paridade com "Select File, Folder or Tool" da
    IDE) -- lista arquivos do(s) projeto(s) registrados em
    `projects.local.yaml`, com fallback para `gateway_workspace_dir` quando
    nenhum projeto esta registrado (mesmo fallback de
    o catálogo de projetos registrado).
    """
    projetos = carregar_projetos(
        projects_yaml_path=settings.projects_local_yaml,
        projects_root_path_host=settings.projects_root_path,
    )
    raizes: list[tuple[str, Path]] = [
        (p.nome, Path(p.path_container)) for p in projetos
    ] or [("workspace", Path(settings.gateway_workspace_dir))]
    limite_seguro = max(1, min(limit, _LIMITE_ARQUIVOS_MAXIMO))
    arquivos, truncado = listar_arquivos_workspace(
        raizes=raizes, query=q, limit=limite_seguro
    )
    return WorkspaceFilesResponse(
        files=[
            WorkspaceFileItem(path=a.path, project=a.project, name=a.name)
            for a in arquivos
        ],
        truncated=truncado,
    )


@router.get("/v1/workspace/agents", dependencies=[Depends(require_bearer_token)])
async def list_workspace_agents(request: Request) -> AgentCatalogResponse:
    """Picker `@` do composer (paridade com a listagem de agents da IDE) --
    devolve o mesmo catalogo de custom agents ja descoberto no lifespan
    (`app.state.custom_agents`, ver `agent_catalog.descobrir_custom_agents`)
    para que o frontend monte a lista de mencoes sem duplicar a descoberta.
    """
    custom_agents = getattr(request.app.state, "custom_agents", None) or []
    return AgentCatalogResponse(
        agents=[
            AgentCatalogItem(
                name=str(agente.get("name") or ""),
                display_name=agente.get("display_name"),
                description=agente.get("description"),
            )
            for agente in custom_agents
            if agente.get("name")
        ]
    )


_LIMITE_TURNS_PADRAO: Final[int] = 50
_LIMITE_TURNS_MAXIMO: Final[int] = 500


_LIMITE_COMANDOS_PADRAO: int = 200


@router.get("/v1/workspace/commands", dependencies=[Depends(require_bearer_token)])
async def list_workspace_commands(request: Request) -> CommandCatalogResponse:
    """Picker `/` do composer (paridade com o picker de slash commands/prompts
    da IDE, pedido explicito do usuario 2026-10-02) -- devolve o catalogo de
    prompts (`.github/prompts/*.prompt.md`) e skills (`.github/skills/**/
    SKILL.md`) ja descoberto no lifespan (`app.state.commands_catalog`, ver
    `prompts_catalog.descobrir_comandos`) para que o frontend monte a lista
    sem duplicar a descoberta nem reimplementar o parsing de frontmatter.
    """
    comandos = getattr(request.app.state, "commands_catalog", None) or []
    return CommandCatalogResponse(
        commands=[
            CommandCatalogItem(
                name=str(comando.get("name") or ""),
                kind=comando.get("kind", "prompt"),
                description=comando.get("description"),
            )
            for comando in comandos[:_LIMITE_COMANDOS_PADRAO]
            if comando.get("name")
        ]
    )


@router.get("/v1/turns", dependencies=[Depends(require_bearer_token)])
async def list_turns(
    session_id: str | None = None,
    limit: int = _LIMITE_TURNS_PADRAO,
    session_store: SessionStore = Depends(_session_store_configurado),
) -> list[dict[str, Any]]:
    """Historico DURAVEL de turnos (tabela `turns`, `turn_recorder.py`) --
    insumo de analise continua de melhoria de workflow/agent (pedido
    explicito do usuario, 2026-10-02).

    Read-only: consumido por `tests/evals`/`agent-evals-lab` (fechamento do
    loop "trace real -> dataset de avaliacao -> regressao") ou por
    consulta manual/dashboard externo. Cada registro contem prompt/
    resposta, agent/workflow/etapa/score de roteamento, tools/subagents
    executados, retries, falhas de model call, tokens/custo reais e sinais
    de estouro de contexto (truncamento/compactacao) -- ver
    `session_store.TurnRecord` para o schema completo.

    Args:
        session_id: Filtra por 1 sessao especifica; `None` lista de TODAS
            as sessoes (mais recentes primeiro).
        limit: Teto de registros retornados (capado em
            `_LIMITE_TURNS_MAXIMO` para evitar payloads descontrolados).

    Returns:
        list[dict]: 1 entrada por turno, serializado via `dataclasses.
        asdict` (mesmos campos de `TurnRecord`).
    """
    limite_seguro = max(1, min(limit, _LIMITE_TURNS_MAXIMO))
    registros = session_store.get_turns(session_id, limit=limite_seguro)
    return [asdict(registro) for registro in registros]


async def _stub_stream_chunks() -> AsyncIterator[str]:
    """Gera os chunks SSE do stub deterministico (fallback sem SDK real).

    Yields:
        str: linhas `data: <json>\\n\\n` no formato `ChatCompletionChunk`,
        encerrando com `data: [DONE]\\n\\n`.
    """
    created = int(time.time())
    role_chunk = ChatCompletionChunk(
        id=_STUB_COMPLETION_ID,
        created=created,
        model=_MODEL_ID,
        choices=[
            ChatCompletionChunkChoice(
                index=0,
                delta=ChatCompletionChunkDelta(role="assistant"),
                finish_reason=None,
            )
        ],
    )
    yield f"data: {role_chunk.model_dump_json()}\n\n"

    content_chunk = ChatCompletionChunk(
        id=_STUB_COMPLETION_ID,
        created=created,
        model=_MODEL_ID,
        choices=[
            ChatCompletionChunkChoice(
                index=0,
                delta=ChatCompletionChunkDelta(content=_STUB_CONTENT),
                finish_reason=None,
            )
        ],
    )
    yield f"data: {content_chunk.model_dump_json()}\n\n"

    stop_chunk = ChatCompletionChunk(
        id=_STUB_COMPLETION_ID,
        created=created,
        model=_MODEL_ID,
        choices=[
            ChatCompletionChunkChoice(
                index=0,
                delta=ChatCompletionChunkDelta(),
                finish_reason="stop",
            )
        ],
    )
    yield f"data: {stop_chunk.model_dump_json()}\n\n"

    yield "data: [DONE]\n\n"


async def _local_text_stream(texto: str) -> AsyncIterator[str]:
    """Emite texto local via SSE sem chamar o SDK (Invariante 11 / custo zero)."""
    created = int(time.time())
    role_chunk = ChatCompletionChunk(
        id="chatcmpl-checkpoint",
        created=created,
        model=_MODEL_ID,
        choices=[
            ChatCompletionChunkChoice(
                index=0,
                delta=ChatCompletionChunkDelta(role="assistant"),
                finish_reason=None,
            )
        ],
    )
    yield f"data: {role_chunk.model_dump_json()}\n\n"

    content_chunk = ChatCompletionChunk(
        id="chatcmpl-checkpoint",
        created=created,
        model=_MODEL_ID,
        choices=[
            ChatCompletionChunkChoice(
                index=0,
                delta=ChatCompletionChunkDelta(content=texto),
                finish_reason=None,
            )
        ],
    )
    yield f"data: {content_chunk.model_dump_json()}\n\n"

    stop_chunk = ChatCompletionChunk(
        id="chatcmpl-checkpoint",
        created=created,
        model=_MODEL_ID,
        choices=[
            ChatCompletionChunkChoice(
                index=0,
                delta=ChatCompletionChunkDelta(),
                finish_reason="stop",
            )
        ],
    )
    yield f"data: {stop_chunk.model_dump_json()}\n\n"

    yield "data: [DONE]\n\n"


def _local_text_completion(texto: str) -> ChatCompletion:
    """Retorna resposta nao-streaming para mensagem local (custo zero)."""
    return ChatCompletion(
        id="chatcmpl-checkpoint",
        created=int(time.time()),
        model=_MODEL_ID,
        choices=[
            ChatCompletionChoice(
                index=0,
                message=ChatMessage(role="assistant", content=texto),
                finish_reason="stop",
            )
        ],
        usage=Usage(prompt_tokens=0, completion_tokens=0, total_tokens=0),
    )


async def _real_or_stub_stream(
    payload: ChatCompletionRequest,
    settings: Settings,
    *,
    session_id: str,
    checkpoint_aberto: bool,
    permission_handler: Callable[[str, Mapping[str, Any]], bool],
    system_message: str | None = None,
    agent_name: str = _AGENTE_ROUTER_PADRAO,
    trace_id: str | None = None,
    custom_agents: list[Mapping[str, Any]] | None = None,
    additional_directories: tuple[str, ...] = (),
    graph_receipt: Callable[[str], Any] | None = None,
    on_write_denied: Callable[[str], None] | None = None,
) -> AsyncIterator[str]:
    """Tenta o SDK real; recua para o stub em `SDKUnavailableError`."""
    start_time_ns = int(time.time() * 1_000_000_000)
    prompt_texto = (payload.messages[-1].content or "") if payload.messages else ""
    conteudo_acumulado = ""
    tools_executadas: list[str] = []

    try:
        token = read_sdk_token(settings.copilot_sdk_token_file)
        finish_chunk = None
        async for chunk in stream_chat(
            token=token,
            model=settings.copilot_model,
            messages=payload.messages,
            permission_handler=permission_handler,
            working_directory=settings.gateway_workspace_dir,
            additional_directories=list(additional_directories),
            session_id=session_id,
            permission_mode=settings.gateway_permission_mode,
            checkpoint_aberto=checkpoint_aberto,
            system_message=system_message,
            custom_agents=custom_agents,
            on_write_denied=on_write_denied,
        ):
            delta = chunk.choices[0].delta.content or ""
            if delta:
                conteudo_acumulado += delta
                nome_tool = _extrair_nome_tool_do_delta(delta)
                if nome_tool and nome_tool not in tools_executadas:
                    tools_executadas.append(nome_tool)
            if graph_receipt is not None and chunk.choices[0].finish_reason:
                finish_chunk = chunk
            else:
                yield f"data: {chunk.model_dump_json()}\n\n"
        diagnostic = await graph_receipt(conteudo_acumulado) if graph_receipt is not None else None
        if diagnostic:
            choice = ChatCompletionChunkChoice(index=0, delta=ChatCompletionChunkDelta(content=diagnostic))
            notice = ChatCompletionChunk(
                id=finish_chunk.id if finish_chunk else "chatcmpl-sdk",
                created=finish_chunk.created if finish_chunk else int(time.time()),
                model=_MODEL_ID, choices=[choice],
            )
            yield f"data: {notice.model_dump_json()}\n\n"
            conteudo_acumulado += diagnostic
        if finish_chunk is not None:
            yield f"data: {finish_chunk.model_dump_json()}\n\n"
        yield "data: [DONE]\n\n"
        await emit_chat_trace(
            settings.otel_exporter_otlp_endpoint,
            session_id=session_id,
            prompt=prompt_texto,
            response_text=conteudo_acumulado,
            tools_executed=tools_executadas,
            start_time_ns=start_time_ns,
            agent_name=agent_name,
            model=settings.copilot_model,
            trace_id=trace_id,
        )
    except SDKUnavailableError as exc:
        logger.warning("sdk_unavailable_fallback_to_stub: %s", exc)
        async for line in _stub_stream_chunks():
            yield line
        await emit_chat_trace(
            settings.otel_exporter_otlp_endpoint,
            session_id=session_id,
            prompt=prompt_texto,
            response_text=_STUB_CONTENT,
            tools_executed=[],
            start_time_ns=start_time_ns,
            agent_name=agent_name,
            model=settings.copilot_model,
            trace_id=trace_id,
        )


async def _real_or_stub_completion(
    payload: ChatCompletionRequest,
    settings: Settings,
    *,
    session_id: str,
    checkpoint_aberto: bool,
    permission_handler: Callable[[str, Mapping[str, Any]], bool],
    system_message: str | None = None,
    agent_name: str = _AGENTE_ROUTER_PADRAO,
    trace_id: str | None = None,
    custom_agents: list[Mapping[str, Any]] | None = None,
    additional_directories: tuple[str, ...] = (),
    graph_receipt: Callable[[str], Any] | None = None,
    on_write_denied: Callable[[str], None] | None = None,
) -> ChatCompletion:
    """Versao nao-streaming: acumula os deltas do SDK real ou usa o stub."""
    start_time_ns = int(time.time() * 1_000_000_000)
    prompt_texto = (payload.messages[-1].content or "") if payload.messages else ""
    conteudo = ""
    tools_executadas: list[str] = []
    try:
        token = read_sdk_token(settings.copilot_sdk_token_file)
        async for chunk in stream_chat(
            token=token,
            model=settings.copilot_model,
            messages=payload.messages,
            permission_handler=permission_handler,
            working_directory=settings.gateway_workspace_dir,
            additional_directories=list(additional_directories),
            session_id=session_id,
            permission_mode=settings.gateway_permission_mode,
            checkpoint_aberto=checkpoint_aberto,
            system_message=system_message,
            custom_agents=custom_agents,
            on_write_denied=on_write_denied,
        ):
            delta = chunk.choices[0].delta.content or ""
            if delta:
                conteudo += delta
                nome_tool = _extrair_nome_tool_do_delta(delta)
                if nome_tool and nome_tool not in tools_executadas:
                    tools_executadas.append(nome_tool)
        if graph_receipt is not None:
            conteudo += await graph_receipt(conteudo) or ""
        await emit_chat_trace(
            settings.otel_exporter_otlp_endpoint,
            session_id=session_id,
            prompt=prompt_texto,
            response_text=conteudo,
            tools_executed=tools_executadas,
            start_time_ns=start_time_ns,
            agent_name=agent_name,
            model=settings.copilot_model,
            trace_id=trace_id,
        )
        return ChatCompletion(
            id="chatcmpl-sdk",
            created=int(time.time()),
            model=_MODEL_ID,
            choices=[
                ChatCompletionChoice(
                    index=0,
                    message=ChatMessage(role="assistant", content=conteudo),
                    finish_reason="stop",
                )
            ],
            usage=Usage(prompt_tokens=0, completion_tokens=0, total_tokens=0),
        )
    except SDKUnavailableError as exc:
        logger.warning("sdk_unavailable_fallback_to_stub: %s", exc)
        await emit_chat_trace(
            settings.otel_exporter_otlp_endpoint,
            session_id=session_id,
            prompt=prompt_texto,
            response_text=_STUB_CONTENT,
            tools_executed=[],
            start_time_ns=start_time_ns,
            agent_name=agent_name,
            model=settings.copilot_model,
            trace_id=trace_id,
        )
        reply = ChatMessage(role="assistant", content=_STUB_CONTENT)
        choice = ChatCompletionChoice(index=0, message=reply, finish_reason="stop")
        return ChatCompletion(
            id=_STUB_COMPLETION_ID,
            created=int(time.time()),
            model=_MODEL_ID,
            choices=[choice],
            usage=Usage(prompt_tokens=0, completion_tokens=0, total_tokens=0),
        )


@dataclass(frozen=True)
class _ContextoTurno:
    """Resultado da preparacao de governanca de 1 turno (Fase 2 -- AG-UI).

    Extraido de `chat_completions` (T6/PR-6) para ser reaproveitado pelo novo
    endpoint AG-UI nativo (`agui_run`) sem duplicar roteamento/transicao/
    checkpoint/budget (R-046 -- composicao, nao reimplementacao).
    """

    system_message: str
    permission_handler: Callable[[str, Mapping[str, Any]], bool]
    agent_name: str
    agent_name_exibido: str
    checkpoint_aberto: bool
    custom_agents: list[Mapping[str, Any]] | None
    graph_receipt: Callable[[str], Any] | None = None
    on_write_denied: Callable[[str], None] | None = None
    additional_directories: tuple[str, ...] = ()
    write_authorizer: WriteAuthorizer | None = None
    handoff_origem: str | None = None
    handoff_motivo: str | None = None
    # Campos aditivos (pedido do usuario, 2026-10-02): dados de governanca
    # ja calculados aqui, repassados a `stream_chat_ag_ui` para persistir o
    # historico duravel do turno na tabela `turns` (`turn_recorder.py`) sem
    # duplicar a logica de roteamento/transicao de workflow.
    workflow: str | None = None
    etapa: int | None = None
    score_roteamento: float | None = None
    drift_detectado: bool | None = None


def _build_write_authorizer(
    read_settings: Callable[[], Settings],
    store: SessionStore,
    *,
    session_id: str,
    revision: str,
    project_id: str,
    project_root: Path,
    workflow: str,
    agent: str,
    dispatch_id: str | None = None,
) -> WriteAuthorizer:
    project_scope = f"{project_id}:{project_root}"
    initial_workspace = Path(read_settings().gateway_workspace_dir).resolve()

    def authorize(
        path: Path,
        expected: WriteAuthorization | None = None,
        nonce: str | None = None,
    ) -> WriteAuthorization | None:
        nonlocal revision
        try:
            settings_now = read_settings()
            operator = operator_credential_fingerprint(settings_now)
            current_workspace = Path(settings_now.gateway_workspace_dir).resolve()
            if (
                operator is None
                or settings_now.gateway_permission_mode != "apply"
                or not settings_now.gateway_governance_permissions
                or current_workspace != initial_workspace
            ):
                return None
            projects = carregar_projetos(
                projects_yaml_path=settings_now.projects_local_yaml,
                projects_root_path_host=settings_now.projects_root_path,
            )
            binding = resolver_vinculo_modulo(projects, settings_now.gateway_workspace_dir)
            if binding is None or binding[0].id != project_id:
                return None
            if Path(binding[0].path_container).resolve() != project_root:
                return None
            session = store.get_session(session_id)
            if (
                session is None
                or session.projeto_escopo != project_scope
                or session.workflow != workflow
                or session.agente_ativo != agent
                or session.write_revision != revision
                or store.is_session_expired(session_id)
                or store.is_checkpoint_open(session_id)
            ):
                return None
            relative = path.relative_to(project_root).as_posix()
            # The deployment's common SDK working directory may contain additional workspaces.
            workspace_roots = (
                current_workspace,
                *(Path(project.path_container) for project in projects),
            )
            attestation = load_plan_attestation(
                settings_now,
                project_id=project_id,
                project_root=project_root,
                workspace_roots=workspace_roots,
                workflow=workflow,
                agent=agent,
                relative_target=relative,
            )
            if attestation is None:
                return None
            graph = session.graph_workflow
            if graph is not None and (
                not graph.get("locked") or graph.get("scope", {}).get("plan_ref") != attestation.plan_ref
                or tuple(sorted(graph.get("scope", {}).get("allowed_files", []))) != tuple(sorted(attestation.allowed_files))
            ):
                return None
            dispatch_binding = {}
            if dispatch_id is not None:
                if not graph or graph.get("dispatch_id") != dispatch_id or graph.get("workflow") != workflow:
                    return None
                stage = next((item for item in graph["pipeline"]["etapas"]
                              if item["step_id"] not in graph["completed"]), None)
                recipient = "@" + agent.lstrip("@")
                if (not stage or stage["n"] != session.etapa or stage["agent"] != recipient
                        or not graph.get("trace")):
                    return None
                effect_class = compiled_effect_class(stage)
                if graph.get("profile") == "FAST" and effect_class not in {"read_only", "verification"}:
                    return None
                dispatch_binding = {
                    "dispatch_id": dispatch_id, "workflow_trace_id": graph["trace"],
                    "pipeline_revision": hashlib.sha256(graph_json(graph["pipeline"]).encode("ascii")).hexdigest(),
                    "step_id": stage["step_id"], "agent_mode": stage.get("agent_mode"),
                    "effect_class": effect_class, "relative_target": relative,
                }
            current = WriteAuthorization(attestation, operator, revision, **dispatch_binding)
            if expected is None:
                return current
            if nonce is None or expected != current or not store.consume_write_revision(
                session_id=session_id,
                project_scope=project_scope,
                workflow=workflow,
                agent=agent,
                revision=revision,
                nonce=nonce,
                expected_graph=graph if dispatch_id is not None else None,
            ):
                return None
            revision = nonce
            return current
        except (KeyError, OSError, RuntimeError, TypeError, ValueError, SQLAlchemyError):
            logger.warning("write_decision: allowed=False reason=adapter_unavailable")
            return None

    return authorize


def _build_verification_authorizer(
    plan_authorizer: WriteAuthorizer,
    store: SessionStore,
    *,
    session_id: str,
    step_id: str,
    agent: str,
    project_root: Path,
    module: Path,
    stage_targets: tuple[str, ...],
) -> Callable[[str, Path], bool]:
    def authorize(command: str, cwd: Path) -> bool:
        if cwd != module:
            return False
        session = store.get_session(session_id)
        graph = session.graph_workflow if session is not None else None
        if not graph or not graph.get("locked"):
            return False
        stage = next((item for item in graph["pipeline"]["etapas"]
                      if item["step_id"] not in graph["completed"]), None)
        if stage is None or stage["step_id"] != step_id:
            return False
        rule = stage.get("technical_context", {}).get("@" + agent)
        if rule is None or tuple(rule["target_files"]) != stage_targets:
            return False

        approvals = {}
        for target in stage_targets:
            path = resolver_caminho_escopado(target, project_root, relative_to=project_root)
            if path is not None and path == project_root / target and path.is_relative_to(module):
                approval = plan_authorizer(path, None, None)
                if approval is not None:
                    approvals[target] = approval
        for approval in set(approvals.values()):
            for task in approval.plan.verification_commands:
                if (task.owner_agent == approval.plan.agent == agent and task.command == command
                        and all(
                            (target_approval := approvals.get(target)) is not None
                            and replace(target_approval, relative_target=approval.relative_target) == approval
                            for target in task.target_files
                        )):
                    return True
        return False

    return authorize

async def _preparar_turno_de_governanca(
    *,
    request: Request,
    settings: Settings,
    session_store: SessionStore,
    session_id: str,
    mensagem_atual: str,
    turno_trace_id: str,
) -> _ContextoTurno | str:
    """Budget diario, checkpoint humano, roteamento/transicao e `system_message`.

    Returns:
        _ContextoTurno: pronto para dispatch real/stub (stream ou nao).
        str: texto controlado a devolver IMEDIATAMENTE (sem tocar o SDK) --
        reemissao de checkpoint nao resolvido OU transicao de governanca
        invalida (CA-05: nunca HTTP 500, sempre 200 com texto).

    Raises:
        HTTPException: 429 se `GATEWAY_MAX_PREMIUM_PER_DAY` foi atingido.
    """
    catalogo = request.app.state.catalogo
    record = session_store.get_session(session_id)
    agente_anterior = record.agente_ativo if record is not None else None
    stored_graph = record.graph_workflow if record else None
    compiled_agents = {stage["agent"].lstrip("@") for stage in (stored_graph or {}).get("pipeline", {}).get("etapas", [])}
    if (
        agente_anterior
        and agente_anterior not in catalogo.agentes
        and agente_anterior not in compiled_agents
        and session_store.reiniciar_workflow_obsoleto(session_id, agente_anterior)
    ):
        return (
            "[GOVERNANCA] O agente anterior desta sessao saiu do catalogo. "
            "Reenvie o objetivo do turno para um novo roteamento. "
            "O fluxo anterior e suas aprovacoes foram encerrados."
        )

    hoje = time.strftime("%Y-%m-%d", time.gmtime())
    if not session_store.reservar_premium_request(hoje):
        raise HTTPException(
            status_code=429,
            detail="Teto diario de requisicoes atingido (GATEWAY_MAX_PREMIUM_PER_DAY)",
        )

    if session_store.is_session_expired(session_id):
        checkpoint_expirado = session_store.get_open_checkpoint(session_id)
        session_store.create_session(session_id, somente_se_expirada=True)
        if checkpoint_expirado is not None and parse_checkpoint_response(mensagem_atual).resolved:
            return "[CHECKPOINT] A sessão anterior expirou. Reenvie o objetivo do turno."
    else:
        session_store.touch_session(session_id)

    checkpoint = session_store.get_open_checkpoint(session_id)
    if checkpoint is None and parse_checkpoint_response(mensagem_atual).checkpoint_id is not None:
        return "[CHECKPOINT] Esta resposta não corresponde a um checkpoint ativo."
    estado_esperado = session_store.get_session(session_id)
    if estado_esperado is None:
        return "[GOVERNANCA] A sessão mudou. Reenvie o objetivo do turno."
    try:
        projects = carregar_projetos(
            projects_yaml_path=settings.projects_local_yaml,
            projects_root_path_host=settings.projects_root_path,
        )
        binding = resolver_vinculo_modulo(projects, settings.gateway_workspace_dir)
        projeto = binding[0] if binding is not None else None
        projeto_escopo = (
            f"{projeto.id}:{Path(projeto.path_container).resolve()}" if projeto is not None else None
        )
    except (OSError, RuntimeError, ValueError):
        logger.warning("preparacao_contexto_rejeitada: invalid_project_binding")
        return "[GOVERNANCA] Não foi possível validar o vínculo do projeto."

    if estado_esperado.projeto_escopo != projeto_escopo and (
        estado_esperado.projeto_escopo is not None or estado_esperado.aprovacoes or checkpoint
    ):
        session_store.reiniciar_workflow_por_projeto(estado_esperado, projeto_escopo)
        return "[GOVERNANCA] O projeto mudou. Reenvie o objetivo para iniciar um novo fluxo."

    checkpoint_aberto = checkpoint is not None
    checkpoint_id_para_resolver = None
    res = None
    if checkpoint is not None:
        res = parse_checkpoint_response(
            mensagem_atual, checkpoint_id_aberto=checkpoint.checkpoint_id
        )
        if not res.resolved:
            return (
                f"[CHECKPOINT] Resposta nao reconhecida para o checkpoint "
                f"aberto [{checkpoint.checkpoint_id}]:\n\n"
                f"{checkpoint.question}\n\n"
                f"Por favor responda com o numero da opcao (ex: '1', '2') "
                f"ou '0: sua resposta'."
            )
        checkpoint_id_para_resolver = checkpoint.checkpoint_id
        checkpoint_aberto = False

    grafo = request.app.state.grafo
    tabela_transicao = request.app.state.tabela_transicao
    sessao_atual = _sessao_atual(estado_esperado)
    decisao = governance_pipeline.preparar_turno(
        sessao_atual, mensagem_atual, grafo, tabela_transicao
    )
    await emit_governance_route_span(
        settings.otel_exporter_otlp_endpoint,
        session_id=session_id,
        escolhido=decisao.agente_escolhido,
        workflow=decisao.workflow.value if decisao.workflow is not None else None,
        nivel=decisao.nivel,
        score=decisao.score,
        drift_detectado=decisao.drift_detectado,
        trace_id=turno_trace_id,
        risk_assessment=decisao.risk_assessment,
    )
    graph_root = settings.governance_github_dir.resolve().parent
    graph_state = graph_stage = None
    graph_roots = tuple(Path(item.path_container).resolve() for item in projects)
    graph_receipt = on_write_denied = None
    graph_dispatch_id = uuid.uuid4().hex
    # Only an actual, bound bootstrap publication enables executable graph dispatch.
    # Existing unbound/legacy sessions continue to expose the canonical phase projection.
    bootstrap_state = graph_root / ".context/bootstrap/state.json"
    scope_header = request.headers.get("X-Graph-Structural")
    registered = None
    if binding is not None and bootstrap_state.is_file():
        try:
            if bootstrap_state.resolve() != bootstrap_state or bootstrap_state.stat().st_size > 2_097_152:
                raise ValueError("invalid bootstrap state")
            registered = json.loads(bootstrap_state.read_text(encoding="utf-8"))["projects"].get(binding[0].id)
        except (OSError, TypeError, KeyError, ValueError):
            return "[GRAPH-FIRST] N?o foi poss?vel verificar o estado publicado do projeto."
    graph_claims = getattr(request.app.state, "graph_claims", None)
    if graph_claims is None:
        graph_claims = request.app.state.graph_claims = OrderedDict()

    def restore_graph(saved):
        return governance_pipeline.gateway_graph_restore(saved, session_id, graph_claims)

    def store_graph(graph):
        return governance_pipeline.gateway_graph_storage(graph, session_id, graph_claims)

    page_request = mensagem_atual.strip().split(maxsplit=4)
    if page_request and page_request[0] == "/graph-evidence":
        from governance_runner.routing.graph_policy import graph_evidence_page

        saved = estado_esperado.graph_workflow
        if not (registered and saved and saved["scope"].get("project") == binding[0].id
                and Path(registered["path"]).resolve() == Path(binding[0].path_container).resolve()):
            return "[GRAPH-FIRST] Evidência indisponível nesta sessão."
        try:
            saved = restore_graph(saved)
        except PermissionError as exc:
            return f"[GRAPH-FIRST] Evidência indisponível nesta sessão ({exc})."
        if saved.get("pending_scope"):
            return "[GRAPH-FIRST] Replanejamento estrutural pendente."
        pending = next((item for item in saved["pipeline"]["etapas"]
                        if item["step_id"] not in saved["completed"]), None)
        if (len(page_request) != 4 or not pending or page_request[1] != pending["step_id"]
                or not page_request[3].isascii() or not page_request[3].isdecimal() or len(page_request[3]) > 6):
            return "[GRAPH-FIRST] Use /graph-evidence <step_id> <evidence_id> <offset> para a etapa pendente."
        _, selected = governance_pipeline.gateway_graph_context(saved, pending)
        return json.dumps(graph_evidence_page(selected, page_request[2], int(page_request[3])), ensure_ascii=True)
    if binding is not None and decisao.workflow is not None and (
        registered or estado_esperado.graph_workflow or scope_header or decisao.workflow.value == "WORKFLOW-BUG-FIX"
    ):
        try:
            project_id = binding[0].id
            saved = None if decisao.drift_detectado else restore_graph(estado_esperado.graph_workflow)
            if registered and Path(registered["path"]).resolve() != Path(binding[0].path_container).resolve():
                raise ValueError("project binding changed")
            baseline = registered["commit"] if registered else None
            scope = {"project": project_id, "baseline": baseline, "source": "binding"}
            if saved:
                if saved["scope"].get("project") != project_id:
                    raise ValueError("project binding changed")
                scope = saved["scope"]
                if saved["pipeline"].get("non_code_scope_confirmation") and scope.get("baseline") != baseline:
                    session_store.reiniciar_workflow_por_projeto(estado_esperado, projeto_escopo)
                    return "[GRAPH-FIRST] A revisão publicada mudou. Reenvie o objetivo."
            elif scope_header:
                if len(scope_header) > 8192:
                    raise ValueError("invalid structural scope")
                supplied = json.loads(scope_header)
                if not isinstance(supplied, dict) or set(supplied) - {
                    "kind", "symbols", "target_files", "target_modules", "endpoints", "target_hints", "facts_only", "non_code_basis"
                }:
                    raise ValueError("invalid structural scope")
                scope = {**scope, **supplied}
            verified_codes = {item.value for item in Impact}
            impacts = tuple(code for code in decisao.risk_assessment.reason_codes if code in verified_codes)
            selected_capability = (
                {"agent": decisao.agente_escolhido, "mode": decisao.agent_mode}
                if decisao.agent_mode and decisao.workflow.value == "WORKFLOW-TECHNICAL-ANALYSIS"
                else None
            )
            pending_confirmation = saved.get("pending_non_code_confirmation") if saved else None
            verified_basis = None
            profile = decisao.risk_assessment.execution_profile.value
            if pending_confirmation:
                if checkpoint_id_para_resolver != pending_confirmation or scope["baseline"] != baseline:
                    session_store.reiniciar_workflow_por_projeto(estado_esperado, projeto_escopo)
                    return "[GRAPH-FIRST] O escopo ou o checkpoint mudou. Reenvie o objetivo."
                if res is not None and res.option == 1:
                    verified_basis = scope["non_code_basis"]
                profile = saved["profile"]
                impacts = saved["pipeline"].get("verified_impacts", ())
            graph_state, graph_stage = governance_pipeline.gateway_graph_dispatch(
                graph_root, decisao.workflow.value, profile, scope, turno_trace_id, saved, graph_dispatch_id, impacts,
                authorized_project=project_id, requested_capability=selected_capability,
                verified_non_code_basis=verified_basis,
            )
            if (saved is None and checkpoint is None and scope.get("non_code_basis") and graph_stage
                    and graph_state["structural_decision"].get("scope_reason") == "non_code_scope_unverified"):
                basis = scope["non_code_basis"]
                question = (
                    f"Confirma que o problema em {project_id} está exclusivamente no escopo {basis}? "
                    "Responda 1 para confirmar ou 2 para prosseguir com Graph-First."
                )
                exception_checkpoint = "cp-noncode-" + uuid.uuid4().hex
                graph_state["pending_non_code_confirmation"] = exception_checkpoint
                persisted = session_store.persistir_estado_turno(
                    estado_esperado, checkpoint_id=None, fase=governance.Fase.EM_WORKFLOW.value,
                    workflow=decisao.workflow.value, etapa=graph_stage["n"],
                    agente_ativo=graph_stage["agent"].lstrip("@"), aprovacoes={}, projeto_escopo=projeto_escopo,
                    graph_workflow=store_graph(graph_state), new_checkpoint=(exception_checkpoint, question),
                )
                if not persisted:
                    return "[GOVERNANCA] A sessão ou o checkpoint mudou. Reenvie o objetivo do turno."
                return f"[CHECKPOINT] [{exception_checkpoint}] {question}"
            if not registered and not graph_state["pipeline"].get("non_code_scope_confirmation"):
                if pending_confirmation:
                    session_store.reiniciar_workflow_por_projeto(estado_esperado, projeto_escopo)
                return "[GRAPH-FIRST] CodeGraph indisponível para o projeto vinculado (project_graph_unavailable)."
            if graph_stage is None:
                return "[GRAPH-FIRST] Pipeline conclu?do. Envie um novo objetivo para iniciar outro workflow."
            gate = graph_stage["gate"] == "human_explicit"
            if gate and not graph_state["locked"]:
                step_key = graph_stage["step_id"]
                key = hashlib.sha256(f'{graph_state["trace"]}:{step_key}'.encode()).hexdigest()[:16]
                checkpoint_prefix = f"cp-{key}-"
                if not (checkpoint_id_para_resolver or "").startswith(checkpoint_prefix):
                    question = (
                        f"Aprovar o plano e a etapa Graph-First {step_key}? "
                        "Confirme o plano aprovado e a baseline retida. Responda 1 para aprovar, 2 para recusar."
                    )
                    if checkpoint is None:
                        gate_id = checkpoint_prefix + uuid.uuid4().hex[:8]
                        session_store.record_checkpoint(gate_id, session_id, question)
                    return f"[CHECKPOINT] {question}"
                if res is None or res.option != 1:
                    session_store.resolve_checkpoint(checkpoint_id_para_resolver)
                    return "[GRAPH-FIRST] Etapa n?o aprovada."
                graph_state, graph_stage = await asyncio.to_thread(
                    governance_pipeline.gateway_graph_approve, graph_root, graph_state, graph_stage, impacts, graph_roots,
                )
                sessao_transicao_aprovacoes = sessao_atual.aprovacoes | {step_key}
            else:
                sessao_transicao_aprovacoes = sessao_atual.aprovacoes
            effect_class = compiled_effect_class(graph_stage)
            requires_authorized_effect = effect_class not in {"read_only", "verification", "plan_materialization"}
            if graph_state["profile"] == "FAST" and requires_authorized_effect:
                return "[GRAPH-FIRST] Despacho bloqueado: fast_profile_recheck_required."
            if requires_authorized_effect and not graph_state["locked"]:
                return "[GRAPH-FIRST] A etapa mutativa precisa de aprova??o e baseline retida."
            preflight = await asyncio.to_thread(
                governance_pipeline.gateway_graph_preflight, graph_root, graph_state, graph_stage, graph_roots,
            )
            if preflight not in {"allowed", "graph_evidence_required"}:
                return f"[GRAPH-FIRST] Despacho bloqueado: {preflight}."
        except PermissionError as exc:
            return f"[GRAPH-FIRST] Evidência indisponível nesta sessão ({exc})."
        except (ImportError, OSError, TypeError, KeyError, ValueError, RuntimeError):
            return "[GRAPH-FIRST] Pipeline estrutural indispon?vel para o projeto vinculado."

    sessao_transicao = sessao_atual
    if decisao.drift_detectado:
        sessao_transicao = governance.transicionar(
            sessao_atual,
            governance.Evento(
                origem="chat_completions",
                tipo=governance.TipoEvento.DERIVA_DETECTADA,
            ),
            tabela_transicao,
        )
        if decisao.workflow != sessao_atual.workflow:
            sessao_transicao = replace(sessao_transicao, aprovacoes=frozenset())

    if graph_state is not None:
        assert graph_stage is not None and decisao.workflow is not None
        agente = graph_stage["agent"].lstrip("@")
        sessao_nova = replace(sessao_transicao, fase=governance.Fase.EM_WORKFLOW, workflow=decisao.workflow,
                              etapa=graph_stage["n"], agente_ativo=agente, aprovacoes=sessao_transicao_aprovacoes)
        evento_turno = governance.Evento(origem="chat_completions", agente_solicitado=agente)
    elif decisao.workflow is None and sessao_transicao.fase is governance.Fase.ROUTER:
        # Permanece no agent-router em Fase.ROUTER (intake / saudacao) sem transicionar workflow
        sessao_nova = sessao_transicao
        evento_turno = governance.Evento(
            origem="chat_completions",
            turno=governance.Turno(texto=mensagem_atual),
            tipo=governance.TipoEvento.AVANCO_ETAPA,
            agente_solicitado=decisao.agente_escolhido,
            workflow_solicitado=None,
        )
    else:
        evento_turno = governance.Evento(
            origem="chat_completions",
            turno=governance.Turno(texto=mensagem_atual),
            tipo=(
                governance.TipoEvento.DECISAO_ROTEAMENTO
                if decisao.roteou_novamente
                else governance.TipoEvento.AVANCO_ETAPA
            ),
            agente_solicitado=decisao.agente_escolhido,
            workflow_solicitado=decisao.workflow if decisao.roteou_novamente else None,
        )
        resultado_transicao = governance_pipeline.avaliar_transicao(
            sessao_transicao, evento_turno, tabela_transicao
        )
        await emit_governance_workflow_transition_span(
            settings.otel_exporter_otlp_endpoint,
            session_id=session_id,
            fase_origem=sessao_atual.fase.value,
            fase_destino=(
                resultado_transicao.sessao_atualizada.fase.value
                if resultado_transicao.sucesso
                and resultado_transicao.sessao_atualizada is not None
                else sessao_atual.fase.value
            ),
            etapa=(
                resultado_transicao.sessao_atualizada.etapa
                if resultado_transicao.sucesso
                and resultado_transicao.sessao_atualizada is not None
                else sessao_atual.etapa
            ),
            aprovacao_checkpoint=evento_turno.aprovacao_concedida,
            error_type=resultado_transicao.erro_tipo,
            trace_id=turno_trace_id,
        )
        if not resultado_transicao.sucesso:
            return (
                "[GOVERNANCA] Nao foi possivel avancar o turno de governanca "
                f"(sessao preservada no estado anterior): {resultado_transicao.erro}"
            )

        sessao_nova = resultado_transicao.sessao_atualizada
        assert (
            sessao_nova is not None
        )  # garantido por `sucesso=True` em ResultadoTransicao
    role = sessao_nova.agente_ativo if graph_state is not None else (decisao.agente_exibido or sessao_nova.agente_ativo)
    graph_context = ""
    if graph_state and graph_stage and not graph_stage.get("graph_requirement"):
        from governance_runner.routing.graph_policy import format_graph_dispatch

        projected, _ = governance_pipeline.gateway_graph_context(graph_state, graph_stage)
        try:
            graph_context = format_graph_dispatch(projected, graph_stage["agent"])
        except PermissionError as exc:
            return f"[GRAPH-FIRST] Contexto estrutural indisponível ({exc})."
    try:
        stack_context = None
        technical_delivery = None
        knowledge = None
        technical_rule = graph_stage.get("technical_context", {}).get("@" + role) if graph_stage else None
        if technical_rule is not None and binding is None:
            raise StackContextError("technical_project_binding_required")
        if binding is not None:
            projeto, modulo, stack = binding
            available_tools = {
                name for name, enabled in (
                    ("context-mode", settings.mcp_context_mode_enabled),
                    ("codegraph", settings.mcp_codegraph_enabled),
                ) if enabled
            }
            project_root = Path(projeto.path_container)
            stage_mode = graph_stage.get("agent_modes", {}).get("@" + role) if graph_stage else None
            if technical_rule is not None:
                if technical_rule["project"] != projeto.id:
                    raise StackContextError("technical_project_binding_required")
                technical_delivery = scoped_dispatch_context(
                    settings.governance_github_dir, project_root.resolve(), {**technical_rule, "source": "binding"},
                    {**graph_stage, "trace": graph_state["trace"]}, role, available_tools=available_tools,
                    module=modulo if modulo.resolve() != project_root.resolve() else None, declared_stack=stack,
                    budget=settings.governance_context_budget_bytes,
                )
                if technical_delivery is None:
                    raise StackContextError("technical_delivery_required")
            else:
                stack_context = resolve_stack_context(
                    settings.governance_github_dir, project_root, modulo, role,
                    project=projeto.id, available_tools=available_tools,
                    phase=operation_phase(role), mode=stage_mode,
                )
                if stack_context is not None:
                    technical_delivery = stack_context.delivery(
                        settings.governance_github_dir, project_root,
                        trace=graph_state["trace"] if graph_state else None,
                        step_id=graph_stage["step_id"] if graph_stage else None,
                        phases=("seguranca", "resultado"),
                    )
            knowledge = await asyncio.to_thread(
                retrieve, Path(settings.gateway_db_path).resolve().parent / "knowledge",
                projeto, mensagem_atual, use_codegraph=settings.mcp_codegraph_enabled,
                use_context_mode=settings.mcp_context_mode_enabled,
            )
        compiled = governance_pipeline.compilar_contexto(
            role, sessao_nova.workflow, sessao_nova.etapa,
            github_dir=settings.governance_github_dir,
            stack_context=stack_context,
            technical_delivery=technical_delivery,
            knowledge=knowledge,
            budget_bytes=settings.governance_context_budget_bytes - len(graph_context.encode("utf-8")),
            require_core=True,
        )
    except (StackContextError, governance_pipeline.ContextCompilationError) as exc:
        logger.warning("preparacao_contexto_rejeitada: %s", exc)
        return f"[GOVERNANCA] Contexto técnico indisponível ou acima do orçamento configurado ({exc})."
    except (OSError, RuntimeError, ValueError):
        logger.warning("preparacao_contexto_rejeitada: invalid_project_binding")
        return "[GOVERNANCA] Não foi possível validar o vínculo do projeto."

    logger.info(
        "contexto_governanca: bytes=%s fontes=%s omissoes=%s",
        compiled.bytes_used, compiled.sources, compiled.omissions,
    )
    system_message = compiled.text + graph_context
    write_revision = uuid.uuid4().hex
    persistiu = session_store.persistir_estado_turno(
        estado_esperado,
        checkpoint_id=checkpoint_id_para_resolver,
        fase=sessao_nova.fase.value,
        workflow=(
            sessao_nova.workflow.value if sessao_nova.workflow is not None else None
        ),
        etapa=sessao_nova.etapa,
        agente_ativo=sessao_nova.agente_ativo,
        aprovacoes={nome: True for nome in sessao_nova.aprovacoes},
        projeto_escopo=projeto_escopo,
        write_revision=write_revision,
        graph_workflow=store_graph(graph_state),
    )
    if not persistiu:
        return "[GOVERNANCA] A sessão ou o checkpoint mudou. Reenvie o objetivo do turno."

    if graph_state is not None and graph_stage is not None:
        if requirement := graph_stage.get("graph_requirement"):
            try:
                if settings.mcp_codegraph_enabled:
                    delta = await asyncio.to_thread(
                        governance_pipeline.gateway_graph_collect, graph_root, requirement, graph_roots,
                    )
                elif requirement["level"] == "optional":
                    delta = {"graph_skip_reason": "unsupported_capability"}
                else:
                    return "[GRAPH-FIRST] CodeGraph está desabilitado para a etapa estrutural obrigatória."
                accepted = await asyncio.to_thread(
                    governance_pipeline.accept_gateway_graph_step, graph_root, graph_state, graph_stage, delta,
                    trusted_collector=True,
                )
            except (ImportError, OSError, ValueError, RuntimeError):
                return "[GRAPH-FIRST] Provedor de evid?ncia estrutural indispon?vel."
            if accepted is None:
                return "[GRAPH-FIRST] Etapa bloqueada. A evid?ncia estrutural n?o satisfez o pipeline."
            if not session_store.persist_graph_receipt(session_id, graph_dispatch_id, store_graph(accepted)):
                return "[GRAPH-FIRST] O despacho mudou enquanto a evid?ncia era validada."
            attempt = accepted["completed"][graph_stage["step_id"]].get("inconclusive")
            suffix = " Grounding inconclusivo registrado." if attempt else ""
            return f"[GRAPH-FIRST] Evid?ncia aceita para {graph_stage['step_id']}.{suffix}"

        write_denial = None

        def on_write_denied(reason: str) -> None:
            nonlocal write_denial
            if write_denial is None:
                write_denial = reason

        async def graph_receipt(content):
            # Neither deployed HTTP route supplies a guarded project writer.
            # An actual denial also rules out claiming a no-op in this dispatch.
            if compiled_write_ready and write_denial is not None:
                return (
                    f"\n\n[GOVERNANÇA] Escrita recusada pelo Gateway. {write_denial} "
                    f"Etapa {graph_stage['step_id']} pendente. Use um host autorizado para aplicar a mudança."
                )
            accepted = await asyncio.to_thread(
                governance_pipeline.gateway_graph_receipt, graph_root, graph_state, graph_stage, content,
                technical_delivery=technical_delivery, require_write_no_op=compiled_write_ready,
            )
            if accepted is not None:
                if not session_store.persist_graph_receipt(session_id, graph_dispatch_id, store_graph(accepted)):
                    return "\n\n[GOVERNANÇA] O despacho mudou enquanto o receipt era validado."
            elif compiled_write_ready:
                return (
                    f"\n\n[GOVERNANÇA] HOST_LIMITATION. Etapa {graph_stage['step_id']} pendente. "
                    "Esta rota não aplica escritas de projeto. Use um host autorizado para aplicar a mudança."
                )
            return None

        system_message += (
            f"\n\nEtapa Graph-First {graph_stage['n']} ({graph_stage['step_id']}). "
            f"Emita um receipt YAML com n={graph_stage['n']}, handoff_seq={graph_stage['n']}, "
            f"agent={graph_stage['agent']}, status=done, step_delta.mode e "
            "step_delta.plan_conformance (within_allowed_files e out_of_scope_files)."
        )
    project_root = Path(projeto.path_container).resolve() if projeto is not None else None
    compiled_write_ready = (
        graph_stage is not None and compiled_effect_class(graph_stage)
        in {"workspace_write", "configuration_write", "test_write", "documentation_write"}
        and graph_state["locked"]
    )
    phases = frozenset(technical_delivery["context"]["operation_phases"]) if technical_rule is not None else None
    verification_ready = bool(phases and "terminal" in phases and role in {"developer", "test-engineer"}
                              and graph_state["locked"] and not checkpoint_aberto)
    custom_agents = getattr(request.app.state, "custom_agents", None)
    plan_authorizer = None
    if (
        settings.gateway_permission_mode == "apply"
        and settings.gateway_governance_permissions
        and settings.gateway_approved_plan_attestations_path is not None
        and operator_credential_fingerprint(settings) is not None
        and (compiled_write_ready or verification_ready)
        and role in {"developer", "test-engineer", "docs-engineer", "governance-maintainer"}
        and projeto is not None
        and project_root is not None
        and sessao_nova.workflow is not None
    ):
        plan_authorizer = _build_write_authorizer(
            lambda: request.app.state.settings,
            session_store,
            session_id=session_id,
            revision=write_revision,
            project_id=projeto.id,
            project_root=project_root,
            workflow=sessao_nova.workflow.value,
            agent=sessao_nova.agente_ativo,
            dispatch_id=graph_dispatch_id,
        )

    authorize_verification = None
    if verification_ready and plan_authorizer is not None:
        module = resolver_caminho_escopado(
            technical_delivery["context"]["module"], project_root, relative_to=project_root,
        )
        if module is not None:
            authorize_verification = _build_verification_authorizer(
                plan_authorizer, session_store, session_id=session_id,
                step_id=graph_stage["step_id"], agent=role, project_root=project_root,
                module=module, stage_targets=tuple(technical_rule["target_files"]),
            )

    permission_handler = _governance_permission_handler(
        sessao=sessao_nova, evento=evento_turno, tabela=tabela_transicao, catalogo=catalogo,
        checkpoint_aberto=checkpoint_aberto,
        workspace_root=project_root,
        permission_mode=settings.gateway_permission_mode,
        governance_root=settings.governance_github_dir,
        working_directory=Path(settings.gateway_workspace_dir),
        enable_workflow_writes=settings.gateway_governance_permissions and compiled_write_ready,
        compiled_stage_approved=graph_state["locked"] if graph_stage is not None and graph_state is not None else None,
        technical_phases=phases,
        verification_authorizer=authorize_verification,
    )
    write_authorizer = plan_authorizer if compiled_write_ready else None

    return _ContextoTurno(
        system_message=system_message,
        permission_handler=permission_handler,
        agent_name=sessao_nova.agente_ativo,
        agent_name_exibido=role,
        graph_receipt=graph_receipt,
        on_write_denied=on_write_denied,
        checkpoint_aberto=checkpoint_aberto,
        custom_agents=custom_agents,
        additional_directories=(str(project_root),) if project_root is not None else (),
        write_authorizer=write_authorizer,
        handoff_origem=decisao.handoff_origem,
        handoff_motivo=decisao.handoff_motivo,
        workflow=(
            sessao_nova.workflow.value if sessao_nova.workflow is not None else None
        ),
        etapa=sessao_nova.etapa,
        score_roteamento=decisao.score,
        drift_detectado=decisao.drift_detectado,
    )


@router.post(
    "/v1/chat/completions",
    dependencies=[Depends(require_bearer_token)],
    response_model=None,
)
async def chat_completions(
    payload: ChatCompletionRequest,
    request: Request,
    settings: Settings = Depends(get_settings),
    session_store: SessionStore = Depends(_session_store_configurado),
) -> ChatCompletion | StreamingResponse:
    """Integracao real com governanca multi-turno, checkpoint engine e teto diario."""
    # 1. Identificacao da sessao (header ou hash da 1a mensagem)
    session_id = (
        request.headers.get("x-session-id")
        or request.headers.get("x-conversation-id")
        or (
            hashlib.sha256(
                (payload.messages[0].content or "").encode("utf-8")
            ).hexdigest()[:16]
            if payload.messages
            else "default-session"
        )
    )

    # 1b. Addendum 8 -- trace_id UNICO por turno (bug: cada span de
    # telemetria gerava seu proprio trace_id, fragmentando o turno em ate
    # 4 traces desconectados no Langfuse). Gerado uma unica vez aqui e
    # repassado a todas as funcoes de emissao de span deste turno.
    turno_trace_id = uuid.uuid4().hex
    mensagem_atual = (payload.messages[-1].content or "") if payload.messages else ""
    if payload.messages and payload.messages[-1].role == "user":
        referencias = getattr(request.app.state, "skill_legacy_references", {})
        prompt = resolver_skill_legada(mensagem_atual, referencias)
        if prompt != mensagem_atual:
            atualizada = payload.messages[-1].model_copy(update={"content": prompt})
            payload = payload.model_copy(update={"messages": [*payload.messages[:-1], atualizada]})
            mensagem_atual = prompt


    contexto = await _preparar_turno_de_governanca(
        request=request,
        settings=settings,
        session_store=session_store,
        session_id=session_id,
        mensagem_atual=mensagem_atual,
        turno_trace_id=turno_trace_id,
    )
    if isinstance(contexto, str):
        if payload.stream:
            return StreamingResponse(
                _local_text_stream(contexto), media_type="text/event-stream"
            )
        return _local_text_completion(contexto)

    if payload.stream:
        return StreamingResponse(
            _real_or_stub_stream(
                payload,
                settings,
                session_id=session_id,
                checkpoint_aberto=contexto.checkpoint_aberto,
                permission_handler=contexto.permission_handler,
                system_message=contexto.system_message,
                agent_name=contexto.agent_name,
                trace_id=turno_trace_id,
                custom_agents=contexto.custom_agents,
                additional_directories=contexto.additional_directories,
                graph_receipt=contexto.graph_receipt,
                on_write_denied=contexto.on_write_denied,
            ),
            media_type="text/event-stream",
        )
    return await _real_or_stub_completion(
        payload,
        settings,
        session_id=session_id,
        checkpoint_aberto=contexto.checkpoint_aberto,
        permission_handler=contexto.permission_handler,
        system_message=contexto.system_message,
        agent_name=contexto.agent_name,
        trace_id=turno_trace_id,
        custom_agents=contexto.custom_agents,
        additional_directories=contexto.additional_directories,
        graph_receipt=contexto.graph_receipt,
        on_write_denied=contexto.on_write_denied,
    )


def _resolver_modelo_agent(
    nome_agent: str | None, custom_agents: list[Mapping[str, Any]] | None
) -> str | None:
    """Resolve o `model:` declarado no frontmatter do `.agent.md` ativo.

    Usado para exibir o modelo (ex.: "Claude Sonnet 5.5") ao lado do nome do
    agent no badge "Agente Ativo" do chat (`sdk_session.stream_chat_ag_ui`,
    parametro `agent_model`) -- paridade com a informacao ja disponivel no
    catalogo (`agent_catalog.CustomAgentConfig["model"]`, campo opcional
    `NotRequired`) sem reimplementar o parsing de frontmatter aqui.

    Args:
        nome_agent: Nome tecnico do agent ativo (`sessao_nova.agente_ativo`,
            equivalente ao `name:` do frontmatter, ex.: "agent-router").
        custom_agents: Catalogo ja carregado em `request.app.state.
            custom_agents` (lista de `CustomAgentConfig`, ver
            `agent_catalog.descobrir_custom_agents`).

    Returns:
        str | None: valor de `model` do agent correspondente, ou `None` se
        o agent nao foi encontrado no catalogo ou nao declara `model:` no
        frontmatter (campo opcional).
    """
    if not nome_agent or not custom_agents:
        return None
    for agente in custom_agents:
        if str(agente.get("name") or "") == nome_agent:
            modelo = agente.get("model")
            return str(modelo) if isinstance(modelo, str) and modelo.strip() else None
    return None


def _extrair_texto_e_anexos(mensagem: Any) -> tuple[str, list[dict[str, Any]]]:
    """Extrai texto plano + anexos (imagem/documento/audio/video) de 1
    mensagem AG-UI (`ag_ui.core.UserMessage.content: str | list[ContentPart]`).

    Suporte a anexos (imagens/arquivos no chat, paridade com o Copilot IDE):
    o `<CopilotChat attachments={{enabled:true}}>`/`<CopilotSidebar>` do
    CopilotKit v2 le cada arquivo anexado pelo usuario como base64 e monta
    `content: [{"type":"text",...}, {"type":"image"|"document"|...,
    "source":{"type":"data","value":base64,"mimeType":...}}, ...]`
    (ver docs.copilotkit.ai/multimodal-attachments) -- exatamente o shape
    `ImagePart`/`DocumentPart`/`AudioPart`/`VideoPart` com `source:
    DataSource` ja validado por `ag_ui.core.UserMessage` (introspeccao real
    via `ctx_execute`, 2026-10-02). Cada parte de midia e convertida para o
    formato `BlobAttachment` aceito por `CopilotSession.send(attachments=
    [...])` do Copilot SDK (`{"type": "blob", "data": base64, "mimeType":
    str, "displayName"?: str}` -- chaves EM camelCase, confirmado por
    introspecao real de `copilot.session.BlobAttachment`).

    Fontes `UrlSource` (`onUpload` customizado devolvendo URL em vez de
    base64 inline) NAO sao suportadas nesta fase (o gateway nao faz
    download de URL remota) -- um aviso textual e anexado ao prompt para o
    modelo/usuario entenderem que o arquivo nao foi processado.

    Returns:
        tuple[str, list[dict]]: texto plano (para `mensagem_atual`/governanca
        e para o historico `_joined_prompt`) + lista de `BlobAttachment`
        prontos para `stream_chat_ag_ui(attachments=...)`.
    """
    conteudo = getattr(mensagem, "content", None)
    if conteudo is None or isinstance(conteudo, str):
        return (conteudo or ""), []

    textos: list[str] = []
    anexos: list[dict[str, Any]] = []
    avisos: list[str] = []
    for parte in conteudo:
        tipo = str(getattr(parte, "type", ""))
        if tipo == "text":
            textos.append(str(getattr(parte, "text", "")))
            continue
        if tipo not in ("image", "document", "audio", "video"):
            continue
        origem = getattr(parte, "source", None)
        origem_tipo = str(getattr(origem, "type", "")) if origem is not None else ""
        if origem_tipo != "data":
            avisos.append(
                f"[anexo '{tipo}' via origem '{origem_tipo or 'desconhecida'}' "
                "nao suportado nesta fase -- apenas anexos em base64 inline]"
            )
            continue
        metadata = getattr(parte, "metadata", None)
        nome_arquivo = (
            metadata.get("filename") if isinstance(metadata, Mapping) else None
        )
        anexo: dict[str, Any] = {
            "type": "blob",
            "data": str(getattr(origem, "value", "")),
            "mimeType": str(
                getattr(origem, "mime_type", None) or "application/octet-stream"
            ),
        }
        if nome_arquivo:
            anexo["displayName"] = str(nome_arquivo)
        anexos.append(anexo)

    texto_final = " ".join(t for t in textos if t).strip()
    if avisos:
        texto_final = (texto_final + "\n" + "\n".join(avisos)).strip()
    if not texto_final and anexos:
        texto_final = "(arquivo anexado sem comentário adicional)"
    return texto_final, anexos


@router.post(
    "/v2/agent",
    dependencies=[Depends(require_bearer_token)],
    response_model=None,
)
async def agui_run(
    payload: dict[str, Any],
    request: Request,
    settings: Settings = Depends(get_settings),
    session_store: SessionStore = Depends(_session_store_configurado),
) -> StreamingResponse:
    """Endpoint AG-UI nativo (Fase 2 -- paridade visual com o plugin Copilot da IDE).

    Aceita um `RunAgentInput` (protocolo AG-UI -- docs.ag-ui.com) e devolve um
    stream SSE de eventos REAIS do protocolo (`RunStartedEvent`,
    `TextMessageStart/Content/EndEvent`, `ToolCallStart/End/ResultEvent`,
    `SubagentStarted/Finished/ErrorEvent` -- AG-UI 1.0) via
    `sdk_session.stream_chat_ag_ui`, em vez do texto markdown achatado de
    `/v1/chat/completions` -- permite que o frontend (CopilotKit v2 +
    `HttpAgent`, ver `apps/web/app/api/copilotkit/[[...path]]/route.ts`)
    renderize subagent como card nativo (AG-UI 1.0 "subagent support") e tool
    calls estruturados, em vez de texto literal.

    `payload` e tipado como `dict[str, Any]` (nao `RunAgentInput` diretamente)
    para tolerar campos adicionais que o CopilotKit `HttpAgent` possa enviar
    sem quebrar o parse -- validado manualmente via `RunAgentInput(**payload)`
    logo abaixo, com o mesmo efeito de uma dependencia FastAPI tipada.

    Nao-escopo desta 1a iteracao (RT-05, spike pendente): `ask_questions`
    como `useHumanInTheLoop` real no frontend -- requer introspeccao do
    mecanismo exato pelo qual o SDK real expoe a tool nativa `ask_questions`
    em sessao headless (sem TTY), ainda nao confirmada por teste ao vivo
    (mesma metodologia RT-01..RT-04 ja usada para `run_subagent`/subagent
    events). Ate la, `ask_questions` continua fluindo como texto normal do
    assistente (sem pausa real de turno) -- mesmo comportamento de hoje.
    """
    from ag_ui.core import RunAgentInput, RunErrorEvent
    from ag_ui.encoder import EventEncoder

    run_input = RunAgentInput(**payload)
    session_id = run_input.thread_id or run_input.run_id
    mensagem_atual, anexos_turno_atual = next(
        (
            _extrair_texto_e_anexos(m)
            for m in reversed(run_input.messages)
            if m.role == "user"
        ),
        ("", []),
    )
    referencias = getattr(request.app.state, "skill_legacy_references", {})
    mensagem_atual = resolver_skill_legada(mensagem_atual, referencias)
    turno_trace_id = uuid.uuid4().hex

    encoder = EventEncoder(accept=request.headers.get("accept"))

    if mensagem_atual.strip() == PROMPT_TESTE_ELICITATION:
        # Atalho de QA (ver nota em `sdk_session.PROMPT_TESTE_ELICITATION`):
        # bypassa SDK/modelo e dispara uma elicitation REAL de teste, para
        # exercitar `ElicitationBridge.tsx` fim-a-fim a partir do proprio
        # chat -- hoje o modelo NUNCA invoca a elicitation nativa (sempre
        # usa `ask_user`/`AskUserBridge.tsx`, ver RT-05).
        async def _gerar_teste_elicitation() -> AsyncIterator[str]:
            async for ag_ui_event in simular_elicitation_teste(
                thread_id=session_id, run_id=run_input.run_id
            ):
                yield encoder.encode(ag_ui_event)

        return StreamingResponse(
            _gerar_teste_elicitation(), media_type=encoder.get_content_type()
        )

    contexto = await _preparar_turno_de_governanca(
        request=request,
        settings=settings,
        session_store=session_store,
        session_id=session_id,
        mensagem_atual=mensagem_atual,
        turno_trace_id=turno_trace_id,
    )

    async def _gerar() -> AsyncIterator[str]:
        if isinstance(contexto, str):
            # Checkpoint nao resolvido / transicao invalida -- devolve texto
            # controlado como 1 unica mensagem AG-UI (sem tocar o SDK),
            # preservando CA-05 (nunca falha o run, sempre texto controlado).
            from ag_ui.core import (
                RunFinishedEvent,
                RunStartedEvent,
                TextMessageContentEvent,
                TextMessageEndEvent,
                TextMessageStartEvent,
            )

            msg_id = uuid.uuid4().hex
            yield encoder.encode(
                RunStartedEvent(thread_id=session_id, run_id=run_input.run_id)
            )
            yield encoder.encode(
                TextMessageStartEvent(message_id=msg_id, role="assistant")
            )
            yield encoder.encode(
                TextMessageContentEvent(message_id=msg_id, delta=contexto)
            )
            yield encoder.encode(TextMessageEndEvent(message_id=msg_id))
            yield encoder.encode(
                RunFinishedEvent(thread_id=session_id, run_id=run_input.run_id)
            )
            return

        try:
            token = read_sdk_token(settings.copilot_sdk_token_file)
        except SDKUnavailableError as exc:
            yield encoder.encode(RunErrorEvent(message=str(exc)))
            return

        from ag_ui.core import RunFinishedEvent, TextMessageStartEvent, TextMessageContentEvent, TextMessageEndEvent

        graph_text = []
        async for ag_ui_event in stream_chat_ag_ui(
            token=token,
            model=settings.copilot_model,
            messages=[
                ChatMessage(role=m.role, content=_extrair_texto_e_anexos(m)[0])
                for m in run_input.messages
            ],
            attachments=anexos_turno_atual or None,
            permission_handler=contexto.permission_handler,
            write_authorizer=contexto.write_authorizer,
            on_write_denied=contexto.on_write_denied,
            thread_id=session_id,
            run_id=run_input.run_id,
            working_directory=settings.gateway_workspace_dir,
            additional_directories=list(contexto.additional_directories),
            session_id=session_id,
            permission_mode=settings.gateway_permission_mode,
            checkpoint_aberto=contexto.checkpoint_aberto,
            system_message=contexto.system_message,
            custom_agents=contexto.custom_agents,
            agent_name=contexto.agent_name_exibido,
            agent_model=_resolver_modelo_agent(
                contexto.agent_name, contexto.custom_agents
            ),
            handoff_origem=contexto.handoff_origem,
            handoff_motivo=contexto.handoff_motivo,
            turn_recorder_store=session_store,
            turno_trace_id=turno_trace_id,
            prompt_usuario=mensagem_atual,
            workflow=contexto.workflow,
            etapa=contexto.etapa,
            score_roteamento=contexto.score_roteamento,
            drift_detectado=contexto.drift_detectado,
        ):
            if contexto.graph_receipt is not None:
                if isinstance(ag_ui_event, TextMessageContentEvent):
                    graph_text.append(ag_ui_event.delta)
                elif isinstance(ag_ui_event, RunFinishedEvent):
                    diagnostic = await contexto.graph_receipt("".join(graph_text))
                    if diagnostic:
                        message_id = uuid.uuid4().hex
                        yield encoder.encode(TextMessageStartEvent(message_id=message_id, role="assistant"))
                        yield encoder.encode(TextMessageContentEvent(message_id=message_id, delta=diagnostic))
                        yield encoder.encode(TextMessageEndEvent(message_id=message_id))
            yield encoder.encode(ag_ui_event)

    return StreamingResponse(_gerar(), media_type=encoder.get_content_type())


_ACOES_ELICITACAO_VALIDAS: Final[frozenset[str]] = frozenset(
    {"accept", "decline", "cancel"}
)


@router.post(
    "/v1/elicitation/{request_id}/respond",
    dependencies=[Depends(require_bearer_token)],
)
async def elicitation_respond(
    request_id: str, payload: dict[str, Any]
) -> dict[str, str]:
    """Resolve uma elicitation MCP pendente (ex.: `ask_questions`) com a
    resposta real do usuario (RT-05 -- ver nota de modulo em
    `sdk_session.stream_chat_ag_ui`).

    Chamado pelo frontend (`apps/web/app/api/elicitation/[requestId]/route.ts`
    -> `apps/web/copilot/ElicitationBridge.tsx`) apos o usuario preencher (ou
    cancelar) o formulario renderizado a partir do `CustomEvent(name=
    "elicitation_requested")` recebido no stream AG-UI. NAO inicia um novo
    turno/run -- apenas desbloqueia a coroutine `_bridge_elicitacao`, que
    continua pausada dentro do MESMO stream AG-UI ja aberto no browser.

    Args:
        request_id: Identificador recebido em `CustomEvent.value.request_id`.
        payload: `{"action": "accept"|"decline"|"cancel", "content"?: dict}`.

    Returns:
        dict[str, str]: `{"status": "ok"}` em caso de sucesso.

    Raises:
        HTTPException: 400 se `action` ausente/invalida; 404 se `request_id`
        desconhecido, ja resolvido ou expirado (o usuario demorou demais).
    """
    action = str(payload.get("action") or "")
    if action not in _ACOES_ELICITACAO_VALIDAS:
        raise HTTPException(
            status_code=400,
            detail=f"action invalida: {action!r} (esperado um de {sorted(_ACOES_ELICITACAO_VALIDAS)})",
        )
    content = payload.get("content")
    resolvido = resolver_elicitacao(
        request_id,
        action=action,
        content=dict(content) if isinstance(content, Mapping) else None,
    )
    if not resolvido:
        raise HTTPException(
            status_code=404,
            detail="elicitation desconhecida, ja resolvida ou expirada",
        )
    return {"status": "ok"}


@router.post(
    "/v1/ask-user/{request_id}/respond",
    dependencies=[Depends(require_bearer_token)],
)
async def ask_user_respond(request_id: str, payload: dict[str, Any]) -> dict[str, str]:
    """Resolve uma pergunta `ask_user` pendente com a resposta real do usuario
    (RT-05 -- mecanismo LEGADO confirmado como o unico funcional por teste
    isolado via sandbox, 2026-10-02; ver nota de modulo em
    `sdk_session.stream_chat_ag_ui`).

    Chamado pelo frontend (`apps/web/app/api/ask-user/[requestId]/route.ts`
    -> `apps/web/copilot/AskUserBridge.tsx`) apos o usuario escolher uma
    opcao (ou responder em texto livre) para o `CustomEvent(name=
    "ask_user_requested")` recebido no stream AG-UI. NAO inicia um novo
    turno/run -- apenas desbloqueia a coroutine `_bridge_user_input`, que
    continua pausada dentro do MESMO stream AG-UI ja aberto no browser.

    Args:
        request_id: Identificador recebido em `CustomEvent.value.request_id`.
        payload: `{"answer": str, "was_freeform"?: bool}`. `was_freeform`
            default `False` (resposta veio de uma das `choices` oferecidas).

    Returns:
        dict[str, str]: `{"status": "ok"}` em caso de sucesso.

    Raises:
        HTTPException: 400 se `answer` ausente/vazia; 404 se `request_id`
        desconhecido, ja resolvido ou expirado (o usuario demorou demais).
    """
    answer = str(payload.get("answer") or "")
    if not answer:
        raise HTTPException(
            status_code=400, detail="answer e obrigatoria e nao pode ser vazia"
        )
    resolvido = resolver_pergunta_usuario(
        request_id,
        answer=answer,
        was_freeform=bool(payload.get("was_freeform", False)),
    )
    if not resolvido:
        raise HTTPException(
            status_code=404,
            detail="pergunta ask_user desconhecida, ja resolvida ou expirada",
        )
    return {"status": "ok"}


_ACOES_EDICAO_ARQUIVO_VALIDAS: Final[frozenset[str]] = frozenset({"approve", "reject"})


@router.post(
    "/v1/file-edit/{request_id}/respond",
    dependencies=[Depends(require_bearer_token)],
)
async def file_edit_respond(
    request_id: str, payload: dict[str, Any], request: Request
) -> dict[str, str]:
    """Resolve uma edicao de arquivo pendente de aprovacao humana no chat
    (`PermissionRequestWrite`) com a decisao real do usuario -- feature
    pedida explicitamente pelo usuario (2026-10-02) para visualizar o DIFF
    de um arquivo que o agent quer alterar (paridade com o plugin Copilot
    da IDE) ANTES da escrita real ocorrer no disco (ver nota de modulo em
    `sdk_session.stream_chat_ag_ui`, bloco `_bridge_edicao_arquivo`).

    Chamado pelo frontend (`apps/web/app/api/file-edit/[requestId]/route.ts`
    -> `apps/web/copilot/FileEditBridge.tsx`) apos o usuario revisar TODAS
    as linhas do diff renderizado a partir do `CustomEvent(name=
    "file_edit_requested")` recebido no stream AG-UI, e clicar em "Aplicar
    alterações" ou "Ignorar". NAO inicia um novo turno/run -- apenas
    desbloqueia a coroutine `_bridge_edicao_arquivo`, que continua pausada
    dentro do MESMO stream AG-UI ja aberto no browser.

    Args:
        request_id: Identificador recebido em `CustomEvent.value.request_id`.
        payload: `{"action": "approve"|"reject"}`.

    Returns:
        dict[str, str]: `{"status": "ok"}` em caso de sucesso.

    Raises:
        HTTPException: 400 se `action` ausente/invalida; 404 se `request_id`
        desconhecido, ja resolvido ou expirado (o usuario demorou demais --
        fail-safe: a escrita e tratada como rejeitada neste caso).
    """
    action = str(payload.get("action") or "")
    if action not in _ACOES_EDICAO_ARQUIVO_VALIDAS:
        raise HTTPException(
            status_code=400,
            detail=f"action invalida: {action!r} (esperado um de {sorted(_ACOES_EDICAO_ARQUIVO_VALIDAS)})",
        )
    proof = None
    if action == "approve":
        proof = operator_credential_fingerprint(
            request.app.state.settings, request.headers.get("X-Gateway-Operator-Approval", "")
        )
        if proof is None:
            logger.warning("write_decision: allowed=False reason=operator_unauthorized")
            raise HTTPException(status_code=403, detail="aprovação de operador indisponível")
    resolvido = resolver_edicao_arquivo(
        request_id, aprovado=(action == "approve"), operator_proof=proof
    )
    if not resolvido:
        raise HTTPException(
            status_code=404,
            detail="edicao de arquivo desconhecida, ja resolvida ou expirada",
        )
    return {"status": "ok"}
