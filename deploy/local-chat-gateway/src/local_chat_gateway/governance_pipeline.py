"""governance_pipeline — composicao pura sobre `governance.py` (Q-02/Q-03).

Carrega o contexto imutavel de governanca (Grafo + TabelaTransicao +
Catalogo) exigido pelo `lifespan` de `app.py`. Este modulo NUNCA
reimplementa logica de roteamento -- apenas orquestra chamadas a
`governance.carregar_grafo` / `governance.compilar_tabela_transicao`
(R-046). Validavel via:
    grep -r "def rotear" OR "def transicionar" em deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py

Nesta etapa (T3/PR-3), alem de `carregar_contexto_governanca` (T2),
tres novas funcoes publicas de composicao pura sao adicionadas:
`preparar_turno`, `avaliar_transicao` e `montar_contexto`. Nenhuma
delas reimplementa logica de roteamento/transicao/deriva -- apenas
compoem chamadas a `governance.rotear` / `governance.transicionar` /
`governance.detectar_deriva` (CA-01).
"""

from __future__ import annotations

import json
import logging
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from typing import Any

import governance_runner.routing as _routing_facade
from governance_runner.execution_profile import RiskAssessment, RiskEvidence, assess_execution
from governance_runner.routing.stack_context import StackContext, render_technical_delivery

from local_chat_gateway import governance
from local_chat_gateway.knowledge import KnowledgeContext
from local_chat_gateway.config import DEFAULT_GOVERNANCE_CONTEXT_BUDGET_BYTES, Settings

logger = logging.getLogger(__name__)

_SCHEMA_FILENAME = "routing-graph.schema.json"

# --- T3: injecao de contexto `.github/` (Secao 4 do Plano de Planejamento) ---
# Raiz do repositorio calculada a partir deste arquivo:
#   .../deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
# parents[0]=local_chat_gateway, [1]=src, [2]=local-chat-gateway, [3]=deploy, [4]=raiz.
_RAIZ_REPOSITORIO = Path(__file__).resolve().parents[4]
_GITHUB_DIR = _RAIZ_REPOSITORIO / ".github"
_SEGMENTO_PROIBIDO = "hooks"
# RK-03: `.github/hooks/` NUNCA e lido por `montar_contexto` -- causa raiz
# do bug de injecao cruzada de contexto de 2026-09-29. Qualquer caminho cujo
# segmento resolvido contenha "hooks" e bloqueado por `_caminho_contexto_seguro`
# antes de qualquer chamada ao `leitor_arquivo` injetavel.


class GovernanceGraphPathNaoConfiguradoError(RuntimeError):
    """Erro de dominio: `settings.governance_graph_path` ausente no startup.

    O lifespan do gateway exige um `routing-graph.yaml` valido para
    compilar a `TabelaTransicao` consumida pelo roteamento -- sem este
    caminho configurado (`GOVERNANCE_GRAPH_PATH`), o startup e recusado
    (fail-fast, mesma politica de Q-02).
    """


@dataclass(frozen=True)
class ContextoGovernanca:
    """Contexto imutavel de governanca, carregado uma unica vez no lifespan.

    Attributes:
        grafo: Grafo dirigido compilado por `governance.carregar_grafo`.
            Tipado como `Any` porque `Grafo` ainda nao faz parte da
            fachada publica `governance_runner.routing` (R-046) -- apenas
            `TabelaTransicao`/`Catalogo` sao reexportados.
        tabela_transicao: Tabela imutavel `(Workflow, etapa) -> EtapaSpec`.
        catalogo: Vista tipada de `catalog.yaml` (agentes, tools).
    """

    grafo: Any
    tabela_transicao: governance.TabelaTransicao
    catalogo: governance.Catalogo


def _resolver_schema_padrao() -> Path:
    """Resolve o schema JSON embutido no pacote `governance_runner.routing` (Q-03).

    Returns:
        Path: caminho absoluto de `routing-graph.schema.json`, co-localizado
        com o pacote de roteamento (nunca um submodulo interno -- apenas o
        `__file__` do pacote-fachada `governance_runner.routing`).
    """
    pacote_dir = Path(_routing_facade.__file__).resolve().parent
    return pacote_dir / _SCHEMA_FILENAME


def carregar_contexto_governanca(settings: Settings) -> ContextoGovernanca:
    """Carrega Grafo + TabelaTransicao + Catalogo uma unica vez (lifespan).

    Comportamento fail-fast (Q-02): se `carregar_grafo` levantar
    `GraphValidationError`, a mensagem estruturada e logada em nivel
    CRITICAL (com `graph_path`, `schema_path` e a causa original) e a
    excecao propaga sem captura -- o gateway NAO sobe em modo degradado.

    Args:
        settings: Configuracao resolvida do gateway (`Settings`).

    Returns:
        ContextoGovernanca: contexto imutavel pronto para `app.state`.

    Raises:
        GovernanceGraphPathNaoConfiguradoError: Se
            `settings.governance_graph_path` for `None`.
        governance.GraphValidationError: Se o grafo for invalido (fail-fast).
    """
    if settings.governance_graph_path is None:
        raise GovernanceGraphPathNaoConfiguradoError(
            "GOVERNANCE_GRAPH_PATH nao configurado -- settings.governance_graph_path "
            "e obrigatorio para o lifespan do gateway carregar o grafo de roteamento."
        )

    graph_path = Path(settings.governance_graph_path)
    schema_path = (
        Path(settings.governance_schema_path)
        if settings.governance_schema_path is not None
        else _resolver_schema_padrao()
    )

    try:
        grafo = governance.carregar_grafo(graph_path, schema_path)
        tabela_transicao = governance.compilar_tabela_transicao(grafo)
    except governance.GraphValidationError as exc:
        logger.critical(
            "Fail-fast (Q-02): grafo de governanca invalido no startup do gateway "
            "-- graph_path=%s schema_path=%s causa=%s",
            graph_path,
            schema_path,
            exc,
        )
        raise

    return ContextoGovernanca(
        grafo=grafo,
        tabela_transicao=tabela_transicao,
        catalogo=tabela_transicao.catalogo,
    )


# ---------------------------------------------------------------------------
# T3 — preparar_turno: decide se chama `rotear()` ou reaproveita o workflow
# persistido na sessao (AD-01, mitigacao de RK-01 -- "nao re-rotear a cada
# turno"). Composicao pura: nenhuma logica de roteamento propria (CA-01).
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DecisaoTurno:
    """Resultado de `preparar_turno` -- decisao de roteamento do turno atual.

    Attributes:
        workflow: Workflow ativo para o turno (persistido ou recem-roteado).
        agente_escolhido: Agente que deve atender o turno.
        roteou_novamente: `True` se `governance.rotear` foi chamado neste
            turno (sessao nova ou deriva detectada); `False` quando o
            workflow persistido na sessao foi reaproveitado (AD-01).
        nivel: Nivel da politica de cascata (`DecisaoRota.nivel.value`) usado
            quando `roteou_novamente=True`; `None` quando o turno reaproveitou
            o workflow persistido (T7/PR-7 -- telemetria do span
            `governance.route`).
        score: Score de confianca do roteamento (`DecisaoRota.score`) usado
            quando `roteou_novamente=True`; `None` caso contrario (T7/PR-7).
        drift_detectado: `True` quando o re-roteamento foi causado por deriva
            de intencao (`governance.detectar_deriva`); `False` no turno
            inicial (sessao sem workflow) ou quando nao houve re-roteamento
            (T7/PR-7).
    """

    workflow: governance.Workflow | None
    agente_escolhido: str
    roteou_novamente: bool
    nivel: str | None = None
    score: float | None = None
    drift_detectado: bool = False
    agente_exibido: str | None = None
    """Nome do agente a EXIBIR no badge "Agente Ativo" da UI (ver `routes.py`
    `agui_run`/`sdk_session.stream_chat_ag_ui`). Normalmente identico a
    `agente_escolhido` -- diverge apenas em overrides ou intake."""
    handoff_origem: str | None = None
    """Nome do agente de origem quando houve handoff/transicao neste turno
    (R-042 / `agent-contracts` § 0: `Handoff: <origem> -> <destino>`)."""
    handoff_motivo: str | None = None
    motivo_workflow: str | None = None
    """Motivo do handoff para exibicao transparente no chat (R-042)."""
    agent_mode: str | None = None
    risk_assessment: RiskAssessment = field(
        default_factory=lambda: assess_execution(RiskEvidence()), compare=False
    )


_SAUDACOES_PURAS: frozenset[str] = frozenset({
    "oi", "ola", "hello", "hi", "hey", "bom dia", "boa tarde", "boa noite",
    "e ai", "fala", "saudacoes", "opa", "salve", "help", "ajuda", "inicio",
    "comecar", "start",
})

_PADRAO_PERGUNTA_ROUTER = re.compile(
    r"^(oi|ola|hello|hi|hey|bom dia|boa tarde|boa noite|opa)?[\s,!?-]*"
    r"("
    r"(o que|oque)\s+(voce|vc)\s+(faz|sabe fazer|pode fazer)"
    r"|como\s+(voce|vc)\s+(funciona|opera)"
    r"|quem\s+e\s+(voce|vc)"
    r"|qual\s+(e\s+o\s+)?seu\s+papel"
    r"|quais\s+(sao\s+os\s+)?agentes"
    r")",
    re.IGNORECASE,
)

_TERMOS_TECNICOS_OU_DEMANDA: frozenset[str] = frozenset({
    "projeto", "codigo", "bug", "erro", "feature", "tela", "banco", "schema",
    "maturidade", "refatorar", "refatoracao", "teste", "testes", "deploy",
    "ci/cd", "pipeline", "service", "componente", "api", "endpoint", "classe",
})


def _normalizar_texto(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return sem_acento.lower().strip()


def eh_intake_ou_saudacao_router(mensagem: str) -> bool:
    """Identifica se a mensagem e uma saudacao ou pergunta geral de intake ao router.

    Mensagens que nao possuem demanda tecnica de desenvolvimento (ex.: "oi",
    "oi, o que vc faz?", "bom dia", "quem e voce?") devem manter o agent-router
    ativo no turno inicial sem abrir prematuramente workflows em especialistas.
    """
    norm = _normalizar_texto(mensagem)
    norm_clean = re.sub(r"[!?,.]+$", "", norm).strip()

    palavras = set(re.findall(r"\b\w+\b", norm_clean))
    if palavras & _TERMOS_TECNICOS_OU_DEMANDA:
        return False

    if norm_clean in _SAUDACOES_PURAS:
        return True
    if _PADRAO_PERGUNTA_ROUTER.search(norm_clean):
        return True
    return False


# Bug real de produção (2026-10-01): mensagens sem NENHUM sinal técnico (ex.:
# pedidos abertos como "faca uma analise") são classificadas `NivelRouting.OUT_OF_DOMAIN`
# por `governance.rotear` (nenhuma keyword casa). O fallback cego de `_escolher_fallback`
# escolhia diretamente um especialista caro -- `arch-advisor`.
# `.github/copilot-instructions.md` (R-041) determina o destino correto para
# pedido ambíguo/não-estruturado MID-WORKFLOW (drift detectado a partir de um
# especialista, origem != agent-router): `@arch-advisor (modo prompt_synthesis)` (etapa 1 de
# `WORKFLOW-PROMPT-SYNTHESIS`), com exibicao de handoff transparente ao usuario.
_WORKFLOW_FALLBACK_AMBIGUO = governance.Workflow.PROMPT_SYNTHESIS
_AGENTE_FALLBACK_AMBIGUO = "arch-advisor"
# Entry point canônico (routing-graph.yaml `nos[0].id`, `tipo: entry_point`,
# "nunca é destino, apenas origem") -- usado no router intake e em handoffs.
_AGENTE_ROUTER_ID = "agent-router"


def _destino_ambiguo_disponivel(tabela: governance.TabelaTransicao) -> bool:
    """Confirma que `_WORKFLOW_FALLBACK_AMBIGUO`/`_AGENTE_FALLBACK_AMBIGUO`
    existem de fato na `TabelaTransicao` compilada antes de usá-los como
    override (defensivo): fixtures reduzidas de teste (ex.:
    `tests/fixtures/valid_graph.yaml`) podem modelar apenas um subconjunto
    dos 9 workflows canônicos, sem declarar `WORKFLOW-PROMPT-SYNTHESIS` --
    nesse caso o override é pulado e `decisao_rota.escolhido`/`.workflow`
    originais (resolvidos por `_escolher_fallback`) são preservados, evitando
    uma transição de estado inválida (`TransicaoInvalidaError`) contra um
    workflow inexistente naquele grafo.
    """
    etapa_spec = tabela.etapas.get((_WORKFLOW_FALLBACK_AMBIGUO, 1))
    return etapa_spec is not None and _AGENTE_FALLBACK_AMBIGUO in etapa_spec.agent_permitidos


def _resolver_decisao_rota(
    decisao_rota: governance.DecisaoRota,
    tabela: governance.TabelaTransicao,
    *,
    drift_detectado: bool,
    origem_agente: str = _AGENTE_ROUTER_ID,
) -> DecisaoTurno:
    """Converte uma `DecisaoRota` crua em `DecisaoTurno`.

    Bug real de produção (2026-10-02): mensagens de triagem/meta ao próprio
    router (ex.: "qual a sua funcao?") classificadas `OUT_OF_DOMAIN` (nenhuma
    keyword técnica casa) eram sempre forçadas para `arch-advisor` --
    um especialista NUNCA pedido, divergindo do comportamento do plugin
    Copilot da IDE (onde o próprio modelo, com a persona completa do
    agent-router + tool `run_subagent`, responde diretamente ou delega por
    conta própria). Pesquisa (Tavily, 2026-10-02) confirma o padrão correto:
    Anthropic "Building Effective Agents" (workflow de Routing), OpenAI
    Agents SDK ("Handoffs" representados como tool-call do próprio modelo) e
    a documentação OFICIAL do GitHub Copilot CLI/SDK ("the main agent
    decide[s] when to delegate... reading each agent's description field")
    convergem: quando o classificador determinístico NÃO tem confiança
    suficiente (`OUT_OF_DOMAIN`) NO TURNO INICIAL (`origem_agente ==
    agent-router`), a decisão correta é NÃO adivinhar um especialista fixo
    -- é permanecer no `agent-router`, deixando o MODELO REAL (persona +
    `run_subagent` + catálogo de `custom_agents`, já wireados em
    `sdk_session.py`/RT-04) decidir se/para onde delegar, exatamente como no
    plugin oficial.

    O fallback histórico para `arch-advisor` é preservado APENAS para
    o caso mid-workflow (`origem_agente != agent-router`, i.e. deriva de
    intenção detectada a partir de um especialista já ativo sem uma
    reclassificação confiável) -- retornar ao `agent-router` nesse ponto
    exigiria modelar uma transição de "abort" ainda não coberta pela máquina
    de estados R-050, fora de escopo desta correção cirúrgica.
    """
    assessment = decisao_rota.risk_assessment or assess_execution(RiskEvidence())
    if decisao_rota.nivel is governance.NivelRouting.OUT_OF_DOMAIN:
        if origem_agente == _AGENTE_ROUTER_ID:
            return DecisaoTurno(
                workflow=None,
                agente_escolhido=_AGENTE_ROUTER_ID,
                roteou_novamente=False,
                nivel=decisao_rota.nivel.value,
                score=decisao_rota.score,
                drift_detectado=drift_detectado,
                agente_exibido=_AGENTE_ROUTER_ID,
                handoff_origem=None,
                handoff_motivo=None,
                risk_assessment=assessment,
            )
        if _destino_ambiguo_disponivel(tabela):
            handoff_origem = origem_agente if origem_agente != _AGENTE_FALLBACK_AMBIGUO else None
            handoff_motivo = (
                "solicitação ampla ou aberta — refinamento estruturado de prompt"
                if handoff_origem
                else None
            )
            return DecisaoTurno(
                workflow=_WORKFLOW_FALLBACK_AMBIGUO,
                agente_escolhido=_AGENTE_FALLBACK_AMBIGUO,
                roteou_novamente=True,
                nivel=decisao_rota.nivel.value,
                score=decisao_rota.score,
                drift_detectado=drift_detectado,
                agente_exibido=_AGENTE_FALLBACK_AMBIGUO,
                handoff_origem=handoff_origem,
                handoff_motivo=handoff_motivo,
                risk_assessment=assessment,
            )

    handoff_origem = origem_agente if origem_agente != decisao_rota.escolhido else None
    handoff_motivo = None
    if handoff_origem:
        if drift_detectado:
            handoff_motivo = "deriva de intenção detectada"
        elif origem_agente == _AGENTE_ROUTER_ID:
            handoff_motivo = f"triagem inicial — delegação para {decisao_rota.escolhido}"
        else:
            handoff_motivo = f"handoff para {decisao_rota.escolhido}"

    return DecisaoTurno(
        workflow=decisao_rota.workflow,
        agente_escolhido=decisao_rota.escolhido,
        roteou_novamente=True,
        nivel=decisao_rota.nivel.value,
        score=decisao_rota.score,
        drift_detectado=drift_detectado,
        agente_exibido=decisao_rota.escolhido,
        handoff_origem=handoff_origem,
        handoff_motivo=handoff_motivo,
        motivo_workflow=decisao_rota.motivo_workflow,
        agent_mode=decisao_rota.agent_mode,
        risk_assessment=assessment,
    )


def preparar_turno(
    sessao: governance.Sessao,
    mensagem: str,
    grafo: Any,
    tabela: governance.TabelaTransicao,
) -> DecisaoTurno:
    """Decide se o turno atual exige novo roteamento ou reaproveita a sessao.

    Regra (AD-01, RK-01): `governance.rotear` so e chamado quando a
    `Sessao` ainda nao tem `workflow` definido (turno inicial) OU quando
    `governance.detectar_deriva` sinaliza deriva de intencao explicita.
    Nos demais turnos, o workflow/agente ja persistidos na sessao sao
    reaproveitados sem reinvocar o roteador (evita sticky-agent quebrado
    por re-roteamento a cada mensagem).

    Se a mensagem no router for uma saudacao ou intake inicial (ex.: "oi",
    "oi, o que vc faz?"), o agent-router responde sem transicionar para
    nenhum workflow, permanecendo em Fase.ROUTER.

    Args:
        sessao: Estado imutavel da sessao de governanca no turno atual.
        mensagem: Texto bruto do turno do usuario (input do roteador/deriva).
        grafo: Grafo dirigido compilado (`governance.carregar_grafo`),
            tipado como `Any` pelo mesmo motivo documentado em
            `ContextoGovernanca.grafo`.
        tabela: `TabelaTransicao` compilada, cujo `.catalogo` alimenta
            `governance.detectar_deriva`.

    Returns:
        DecisaoTurno: workflow/agente a usar neste turno e se houve
        re-roteamento.
    """
    if sessao.workflow is None:
        if eh_intake_ou_saudacao_router(mensagem):
            return DecisaoTurno(
                workflow=None,
                agente_escolhido=_AGENTE_ROUTER_ID,
                roteou_novamente=False,
                nivel="router_intake",
                score=1.0,
                drift_detectado=False,
                agente_exibido=_AGENTE_ROUTER_ID,
                handoff_origem=None,
                handoff_motivo=None,
            )
        decisao_rota = governance.rotear(mensagem, grafo)
        return _resolver_decisao_rota(
            decisao_rota,
            tabela,
            drift_detectado=False,
            origem_agente=sessao.agente_ativo or _AGENTE_ROUTER_ID,
        )

    turno = governance.Turno(texto=mensagem)
    deriva = governance.detectar_deriva(sessao, turno, tabela.catalogo)
    if deriva.houve:
        decisao_rota = governance.rotear(mensagem, grafo)
        return _resolver_decisao_rota(
            decisao_rota,
            tabela,
            drift_detectado=True,
            origem_agente=sessao.agente_ativo,
        )

    return DecisaoTurno(
        workflow=sessao.workflow,
        agente_escolhido=sessao.agente_ativo,
        roteou_novamente=False,
        nivel=None,
        score=None,
        drift_detectado=False,
        agente_exibido=sessao.agente_ativo,
    )


# ---------------------------------------------------------------------------
# T3 — avaliar_transicao: wrapper fino e nao-excecional sobre
# `governance.transicionar`, para `routes.py` (T6) decidir a resposta HTTP
# controlada sem try/except espalhado (CA-05).
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ResultadoTransicao:
    """Resultado tipado (nao-excecional) de `avaliar_transicao`.

    Attributes:
        sucesso: `True` se `governance.transicionar` concluiu sem levantar
            `TransicaoInvalidaError`.
        sessao_atualizada: Nova `Sessao` apos a transicao, ou `None` em
            caso de falha.
        erro: Mensagem de `TransicaoInvalidaError` capturada, ou `None`
            em caso de sucesso.
        erro_tipo: Nome da classe da excecao capturada (ex.:
            `"TransicaoInvalidaError"`), ou `None` em caso de sucesso
            (T7/PR-7 -- atributo `error.type` do span
            `governance.workflow_transition`).
    """

    sucesso: bool
    sessao_atualizada: governance.Sessao | None
    erro: str | None
    erro_tipo: str | None = None


def gateway_graph_dispatch(root, workflow, profile, scope, trace, saved=None, dispatch_id=None, impacts=(),
                           *, requested_capability=None, authorized_project=None, verified_non_code_basis=None):
    from governance_runner.routing.graph_policy import PROFILES, compile_for_root

    history = saved if saved and saved["workflow"] == workflow else None
    if history:
        prior_authorization = history.get("authorized_project")
        if prior_authorization and authorized_project not in (None, prior_authorization):
            raise PermissionError("structural_project_changed")
        authorized_project = authorized_project or prior_authorization
        bound_project = history["scope"].get("project")
        if bound_project and scope.get("project", bound_project) != bound_project:
            raise PermissionError("structural_project_changed")
        pending_scope = history.get("pending_scope")
        if pending_scope:
            scope = {**scope, **pending_scope}
            if pending_scope.get("kind") != history["scope"].get("kind"):
                scope.pop("non_code_basis", None)
        trace = history["trace"]
    if history and history.get("locked"):
        profile = max(profile, history["profile"], key=PROFILES.index)
    compiled = compile_for_root(
        root, workflow, profile, impacts, scope, workflow_trace_id=trace,
        previous_scope=history["scope"] if history else None,
        previous_pipeline=history["pipeline"] if history else None,
        completed=history["completed"] if history else None,
        locked=history.get("locked", False) if history else False,
        requested_capability=requested_capability, authorized_project=authorized_project,
        verified_non_code_basis=verified_non_code_basis,
    )
    completed = compiled["completed"]
    pending = next((item for item in compiled["pipeline"]["etapas"] if item["step_id"] not in completed), None)
    state = {"trace": trace, "workflow": workflow, "profile": profile, "scope": compiled["normalized_scope"],
             "pipeline": compiled["pipeline"], "completed": completed, "dispatch_id": dispatch_id,
             "authorized_project": authorized_project, "structural_decision": compiled["structural_decision"],
             "locked": history.get("locked", False) if history else False,
             "candidate_plan_ref": history.get("candidate_plan_ref") if history else None}
    return state, pending


GATEWAY_FILE_WRITE_EFFECTS = frozenset({"workspace_write", "configuration_write", "test_write", "documentation_write"})

# Same stage-specific no-ops as receipt_mcp.js. RED conditions need additional
# evidence from the bound technical context or a recorded RED result.
_CONDITIONAL_WRITE_NO_OP = {
    "testes_red": "test_last",
    "testes_pos_implementacao": "tdd_ja_coberto",
    "characterization_tests": "cobertura_existente_suficiente",
    "adaptacao_breaking_changes": "compilacao_sem_quebra",
    "testes_caracterizacao": "cobertura_existente_suficiente",
    "documentacao_release": "documentacao_atualizada",
}


def _gateway_declared_targets(delta):
    targets = {}
    for kind in ("modified", "created"):
        entries = delta.get(f"files_{kind}", [])
        if not isinstance(entries, list):
            return None
        for entry in entries:
            path = entry.get("path") if isinstance(entry, dict) else entry
            if not isinstance(path, str) or not path or path in targets:
                return None
            targets[path] = kind
    return targets


def _gateway_no_op_condition_met(step_id, technical_delivery, completed):
    test_order = (technical_delivery or {}).get("context", {}).get("test_order")
    if step_id == "testes_red":
        return test_order == "test-last"
    if step_id == "testes_pos_implementacao":
        prior_red = completed.get("testes_red", {})
        return (test_order == "test-first" and prior_red.get("effect_evidence_source") == "host_observed"
                and bool(prior_red.get("write_evidence")))
    return True


def _gateway_effect_result(stage, delta, technical_delivery, operations, completed):
    """Evaluate only evidence supplied by the Gateway's bound write handler."""
    declared = _gateway_declared_targets(delta)
    if not operations:
        step_id = stage["step_id"]
        justification = delta.get("verification_command_output")
        if (stage.get("condicao") and not stage.get("output_contracts", {}).get(stage["agent"])
                and step_id in _CONDITIONAL_WRITE_NO_OP
                and delta.get("condition_not_applicable") == _CONDITIONAL_WRITE_NO_OP[step_id]
                and delta.get("files_modified") == [] and delta.get("files_created") == []
                and isinstance(justification, str) and justification.strip().lower() not in {
                    "", "n/a", "none", "<preencher_resultado_da_etapa>", "<id_emitido_pelo_delegado>",
                    "<valor_exato_do_banner_do_delegado>", "<veredito_real_do_delegado>", "<done | failed | blocked>",
                }
                and _gateway_no_op_condition_met(step_id, technical_delivery, completed)):
            return "canonical_no_op", declared
        return "write_operation_missing", declared
    statuses = {operation["status"] for operation in operations.values()}
    if "uncertain" in statuses:
        return "write_effect_uncertain", declared
    if "denied" in statuses:
        return "write_operation_denied", declared
    observed = {}
    for operation in operations.values():
        observed.setdefault(operation["target"], operation["kind"])
    if not observed or declared != observed:
        return "write_effect_target_mismatch", declared
    return "host_observed", declared


def gateway_graph_receipt(root, state, stage, content, *, technical_delivery=None, write_evidence=None):
    import re

    from yaml import YAMLError, load

    from local_chat_gateway.project_overlay import UniqueKeysLoader

    if len(content) > 65536:
        return None
    blocks = re.findall(r"```(?:yaml|yml)\s*\n(.*?)\n```", content, re.DOTALL)
    try:
        rows = [load(block, Loader=UniqueKeysLoader) for block in blocks]
    except YAMLError:
        return None
    receipts = [row["receipt"] for row in rows if isinstance(row, dict) and isinstance(row.get("receipt"), dict)]
    if len(receipts) != 1:
        return None
    receipt = receipts[0]
    requirement = stage.get("technical_context", {}).get(receipt.get("agent"))
    if requirement is not None and technical_delivery is None:
        return None
    if requirement is not None:
        context = technical_delivery["context"]
        if (technical_delivery["step_id"] != stage["step_id"] or technical_delivery["trace"] != state["trace"]
            or context["project"] != requirement["project"] or "@" + context["role"] != receipt["agent"]
            or context["mode"] != requirement["mode"] or context["operation_phases"] != requirement["phases"]):
            return None
    if technical_delivery is not None:
        delta = receipt.get("step_delta")
        if not isinstance(delta, dict) or delta.get("technical_context_digest") != technical_delivery["technical_context_digest"]:
            return None
    from governance_runner.routing.graph_policy import (
        compiled_effect_class, graph_json, receipt_dispatch_mode_reason, receipt_matches_dispatch,
        receipt_plan_conformance_reason,
    )

    recorded_stage = next((item for item in state["pipeline"]["etapas"]
                           if item["step_id"] == stage["step_id"]), None)
    if recorded_stage is None or not receipt_matches_dispatch(receipt, recorded_stage, state["trace"]):
        return None
    stage = recorded_stage
    digest = None
    if stage.get("agent_mode_contract") is not None:
        try:
            digest = sha256(graph_json(receipt).encode("ascii")).hexdigest()
        except (TypeError, ValueError):
            return None
        previous = state["completed"].get(stage["step_id"])
        if previous is not None:
            return state if previous.get("receipt_digest") == digest else None
        pending = next((item for item in state["pipeline"]["etapas"]
                        if item["step_id"] not in state["completed"]), None)
        if pending is None or pending["step_id"] != stage["step_id"]:
            return None
    if type(receipt.get("n")) is not int or type(receipt.get("handoff_seq")) is not int:
        return None
    if receipt.get("n") != stage["n"] or receipt.get("handoff_seq") != stage["n"] or (
        receipt.get("agent") not in (stage["agent"], *stage.get("alternativas", ())) or receipt.get("status") != "done"
    ):
        return None
    delta = receipt.get("step_delta")
    if not isinstance(delta, dict):
        return None
    if receipt_dispatch_mode_reason(delta.get("mode"), mutates=stage.get("mutates")) != "allowed":
        return None
    if receipt_plan_conformance_reason(delta.get("plan_conformance")) != "allowed":
        return None
    # Use the authorized recipient for validation and attribution without changing the pipeline.
    stage = {**stage, "agent": receipt["agent"]}
    accepted = accept_gateway_graph_step(root, state, stage, delta)
    if accepted is None:
        return None
    completion = accepted["completed"][stage["step_id"]]
    try:
        effect_class = compiled_effect_class(stage)
    except PermissionError:
        return None
    if effect_class not in {"read_only", "verification"}:
        completion["effect_evidence_source"] = "delegate_declared"
    if digest is not None:
        completion["receipt_digest"] = digest
        completion["agent_mode"] = receipt["agent_mode"]
    if write_evidence is not None and effect_class in GATEWAY_FILE_WRITE_EFFECTS:
        accepted.pop("write_evidence", None)
        result, declared = _gateway_effect_result(
            stage, delta, technical_delivery, write_evidence, state["completed"],
        )
        if result == "host_observed":
            completion["effect_evidence_source"] = result
            completion["write_evidence"] = write_evidence
        elif result == "canonical_no_op":
            completion["condition_evidence_source"] = "delegate_declared"
            completion["condition_not_applicable"] = delta["condition_not_applicable"]
        else:
            return {
                **state, "write_evidence": write_evidence,
                "pending_effect_receipt": {
                    "step_id": stage["step_id"], "reason": result, "digest": digest,
                    "effect_evidence_source": "delegate_declared", "declared_targets": declared,
                },
            }
    from governance_runner.routing.graph_policy import PLAN_REF, compile_for_root, structural_observation
    try:
        update = structural_observation(
            accepted["scope"], delta.get("structural_observation"), stage["agent"],
            completed=state["completed"], graph_inputs=stage.get("graph_inputs", ()),
        )
        if update:
            if update.get("project") and update["project"] != state["scope"].get("project"):
                return None
            checked = compile_for_root(
                root, state["workflow"], state["profile"], state["pipeline"].get("verified_impacts", ()), update,
                previous_scope=state["scope"], previous_pipeline=state["pipeline"], completed=accepted["completed"],
                workflow_trace_id=state["trace"], locked=state["locked"],
                authorized_project=state.get("authorized_project"),
            )
            if checked["replan_required"]:
                accepted["pending_scope"] = update
    except (PermissionError, ValueError):
        return None
    if stage.get("output_contracts", {}).get(receipt["agent"]) == "materialized_plan":
        plan_ref = delta["materialized_plan_ref"]
    else:
        plan_ref = receipt.get("plan_ref")
    if stage["agent"] in {"@docs-engineer", "@plan-critic"} and isinstance(plan_ref, str) and PLAN_REF.fullmatch(plan_ref):
        if stage["agent"] == "@plan-critic" and accepted.get("candidate_plan_ref") not in (None, plan_ref):
            return None
        accepted["candidate_plan_ref"] = plan_ref
    return accepted


def accept_gateway_graph_step(root, state, stage, delta, *, trusted_collector=False):
    from governance_runner.routing.graph_policy import validate_step

    completed = state["completed"]
    claims = {step_id: value["claim"] for step_id, value in completed.items() if value.get("claim")}
    verdict = validate_step(root, state["pipeline"], claims, stage["n"], stage["agent"], delta,
                            completed=completed, trusted_collector=trusted_collector)
    if verdict["reasonCode"] != "allowed":
        return None
    return {**state, "completed": {**completed, stage["step_id"]: {
        "agent": stage["agent"], "claim": verdict.get("claim"), "skip": verdict.get("skip"),
        "inconclusive": verdict.get("inconclusive", False),
        "inconclusive_evidence_ids": verdict.get("inconclusive_evidence_ids", []),
        "graph_dependencies": verdict.get("graph_dependencies", {}),
    }}}


def gateway_graph_approve(root, state, stage, impacts=(), roots=()):
    from governance_runner.routing.graph_policy import load_evidence_provider, prepare_baselines

    provider = load_evidence_provider(root)
    plan_ref = state.get("candidate_plan_ref")
    meta = provider.approved_plan(root, plan_ref)
    if meta.get("workflow_id", meta.get("workflow")) != state["workflow"] or not meta.get("allowed_files"):
        raise ValueError("approved plan scope")
    scope = {**state["scope"], "plan_ref": plan_ref, "allowed_files": meta["allowed_files"],
             **{key: meta[key] for key in ("affected_projects", "migration_batches") if key in meta}}
    updated, pending = gateway_graph_dispatch(
        root, state["workflow"], state["profile"], scope, state["trace"],
        {**state, "locked": False}, state["dispatch_id"], impacts,
    )
    if pending is None or pending["step_id"] != stage["step_id"]:
        raise ValueError("pending stage changed")
    prepare_baselines(root, updated["pipeline"], roots=roots, stage=pending)
    updated["locked"] = True
    return updated, pending


def gateway_graph_preflight(root, state, stage, roots=()):
    from governance_runner.routing.graph_policy import prepare_baselines, validate_step

    if stage.get("mutates"):
        try:
            prepare_baselines(root, state["pipeline"], roots=roots, stage=stage)
        except PermissionError as error:
            return str(error)

    completed = state["completed"]
    claims = {step_id: value["claim"] for step_id, value in completed.items() if value.get("claim")}
    check = validate_step(root, state["pipeline"], claims, stage["n"], stage["agent"], {},
                          completed=completed, preflight=True)
    return check["reasonCode"]


def gateway_graph_collect(root, requirement, roots):
    from governance_runner.routing.graph_policy import load_evidence_provider

    provider = load_evidence_provider(root)
    participants = requirement.get("affected_projects")
    requests = (
        [{**requirement, **scope, "project": name} for name, scope in sorted(participants.items())]
        if participants else
        [{**requirement, "mode": mode} for mode in requirement.get("modes", [requirement["mode"]])]
    )
    claims = [provider.result_for(
        root, item["project"], item["mode"], item.get("symbols", []),
        baseline=item.get("baseline"), roots=roots, allowed_files=item.get("allowed_files", []),
        selectors=item, comparison_scope=item.get("comparison_scope"),
        workflow_trace_id=item.get("workflow_trace_id"), plan_ref=item.get("plan_ref"), batch_id=item.get("batch_id"),
    ) for item in requests]
    return {"graph_evidence": claims if len(claims) > 1 else claims[0]}


def gateway_graph_storage(state, session_id, claims):
    """Keep accepted claim content in memory and persist its identity with the receipt."""
    from governance_runner.routing.graph_policy import graph_json

    if state is None:
        return None
    completed = {}
    for step_id, receipt in state["completed"].items():
        claim = receipt.get("claim")
        if not claim:
            completed[step_id] = receipt
            continue
        parts = claim if isinstance(claim, list) else [claim]
        ids = [item["evidence_id"] for item in parts]
        payload = graph_json(claim)
        digest = sha256(payload.encode("utf-8")).hexdigest()
        key = (session_id, state["trace"], step_id, tuple(ids), digest)
        claims[key] = payload
        claims.move_to_end(key)
        if len(claims) > 256:
            claims.popitem(last=False)
        completed[step_id] = {
            **receipt, "claim": None, "inline_evidence_ids": ids, "inline_evidence_digest": digest,
        }
    return {**state, "completed": completed}


def gateway_graph_restore(state, session_id, claims):
    if state is None:
        return None
    completed = {}
    for step_id, receipt in state["completed"].items():
        ids = receipt.get("inline_evidence_ids")
        if ids:
            digest = receipt.get("inline_evidence_digest")
            key = (session_id, state["trace"], step_id, tuple(ids), digest)
            payload = claims.get(key)
            if payload is None:
                raise PermissionError("graph_session_evidence_expired")
            if not isinstance(payload, str) or sha256(payload.encode("utf-8")).hexdigest() != digest:
                raise PermissionError("graph_evidence_invalid")
            claims.move_to_end(key)
            receipt = {**receipt, "claim": json.loads(payload)}
        completed[step_id] = receipt
    return {**state, "completed": completed}


def gateway_graph_context(state, stage):
    from governance_runner.routing.graph_policy import graph_dispatch_context

    return graph_dispatch_context(state["pipeline"], state["completed"], stage, state["trace"])


def avaliar_transicao(
    sessao: governance.Sessao,
    evento: governance.Evento,
    tabela: governance.TabelaTransicao,
) -> ResultadoTransicao:
    """Avalia uma transicao de estado sem propagar excecao ao chamador.

    Captura `governance.TransicaoInvalidaError` e converte em um
    `ResultadoTransicao` tipado, permitindo que `routes.py` decida a
    resposta HTTP controlada (sempre 200 com texto, nunca 500) sem
    try/except espalhado pelos handlers.

    Args:
        sessao: Estado atual da sessao de governanca.
        evento: Evento de entrada que dispara a tentativa de transicao.
        tabela: `TabelaTransicao` compilada usada para validar a transicao.

    Returns:
        ResultadoTransicao: `sucesso=True` com `sessao_atualizada`
        preenchida, ou `sucesso=False` com `erro` preenchido.
    """
    try:
        # O gateway persiste as fases canonicas e aplica seus guardas no despacho.
        nova_sessao = governance.transicionar(sessao, evento, tabela, projection_only=True)
    except governance.TransicaoInvalidaError as exc:
        return ResultadoTransicao(
            sucesso=False,
            sessao_atualizada=None,
            erro=str(exc),
            erro_tipo=type(exc).__name__,
        )
    return ResultadoTransicao(
        sucesso=True, sessao_atualizada=nova_sessao, erro=None, erro_tipo=None
    )


# ---------------------------------------------------------------------------
# T3 — montar_contexto: injecao explicita e deterministica de contexto
# `.github/` (allowlist fixa -- Secao 4 do Plano de Planejamento). NUNCA lê
# `.github/hooks/` (RK-03).
# ---------------------------------------------------------------------------


def _ler_arquivo_real(caminho: Path) -> str:
    """Leitor de arquivo real (default de `montar_contexto`).

    Args:
        caminho: Caminho absoluto do arquivo Markdown a ler.

    Returns:
        str: Conteudo UTF-8 do arquivo.
    """
    return caminho.read_text(encoding="utf-8")


def _caminho_contexto_seguro(caminho: Path, github_dir: Path) -> bool:
    """Guarda de allowlist: `caminho` deve resolver dentro de `github_dir` e
    nunca conter o segmento `hooks` (RK-03), reaproveitando o mesmo padrao
    de path traversal seguro de `sdk_session._caminho_escrita_seguro` /
    `permission_policy._caminho_permitido`.

    Args:
        caminho: Caminho candidato (ainda nao lido) a validar.
        github_dir: Raiz de `.github/` efetivamente usada nesta chamada
            (settings.governance_github_dir em producao, ou `_GITHUB_DIR`
            como fallback de ultimo recurso -- ver `montar_contexto`).

    Returns:
        bool: `True` se o caminho e seguro para leitura via allowlist.
    """
    resolvido = caminho.resolve()
    try:
        resolvido.relative_to(github_dir.resolve())
    except ValueError:
        return False
    if any(segment.casefold() == _SEGMENTO_PROIBIDO for segment in (*caminho.parts, *resolvido.parts)):
        return False
    return True


def _ler_artefato_allowlist(
    caminho: Path, leitor_arquivo: Callable[[Path], str], github_dir: Path
) -> str:
    """Le um artefato da allowlist `.github/` se e somente se for seguro.

    Args:
        caminho: Caminho candidato do artefato (persona ou nucleo).
        leitor_arquivo: Funcao injetavel de leitura (produção ou mock).
        github_dir: Raiz de `.github/` efetivamente usada nesta chamada.

    Returns:
        str: Conteudo lido, ou string vazia se o caminho for bloqueado pela
        allowlist (RK-03) ou o arquivo nao existir.
    """
    if not _caminho_contexto_seguro(caminho, github_dir):
        logger.warning(
            "montar_contexto: caminho bloqueado pela allowlist (RK-03): %s", caminho
        )
        return ""
    try:
        return leitor_arquivo(caminho)
    except FileNotFoundError:
        logger.warning("montar_contexto: artefato nao encontrado: %s", caminho)
        return ""


class ContextCompilationError(ValueError):
    """An essential block could not be compiled within the configured budget."""


@dataclass(frozen=True)
class CompiledContext:
    text: str
    bytes_used: int
    sources: tuple[str, ...]
    omissions: tuple[tuple[str, str], ...]


@lru_cache(maxsize=128)
def _ler_artefato_com_revisao(path: Path, revision: tuple[int, int, int, int]) -> str:
    return _ler_arquivo_real(path)


def _leitor_versionado(path: Path) -> str:
    stat = path.stat()
    revision = (stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size, stat.st_ino)
    return _ler_artefato_com_revisao(path.resolve(), revision)


def montar_contexto(
    agente: str,
    workflow: governance.Workflow | str | None,
    etapa: int,
    leitor_arquivo: Callable[[Path], str] | None = None,
    github_dir: Path | None = None,
    *,
    stack_context: StackContext | None = None,
    budget_bytes: int = DEFAULT_GOVERNANCE_CONTEXT_BUDGET_BYTES,
) -> str:
    """Compatibility entry point for consumers that only need the message."""
    return compilar_contexto(
        agente, workflow, etapa,
        leitor_arquivo=leitor_arquivo, github_dir=github_dir,
        stack_context=stack_context, budget_bytes=budget_bytes,
    ).text


def compilar_contexto(
    agente: str,
    workflow: governance.Workflow | str | None,
    etapa: int,
    *,
    leitor_arquivo: Callable[[Path], str] | None = None,
    github_dir: Path | None = None,
    stack_context: StackContext | None = None,
    budget_bytes: int = DEFAULT_GOVERNANCE_CONTEXT_BUDGET_BYTES,
    require_core: bool = False,
    selected_skills: frozenset[str] = frozenset(),
    knowledge: KnowledgeContext | None = None,
    technical_delivery: dict | None = None,
) -> CompiledContext:
    """Compile complete trusted blocks and keep omissions in separate metadata."""
    leitor = leitor_arquivo if leitor_arquivo is not None else _leitor_versionado
    base_github = (github_dir if github_dir is not None else _GITHUB_DIR).resolve()

    banner = f"Agente Ativo: {agente}\n[WORKFLOW: {workflow} / ETAPA: {etapa}]\n\n"

    # Nota especifica deste gateway headless (incidente real investigado
    # 2026-10-04): a governanca universal (`agent-router.agent.md` e
    # `copilot-instructions.md`, escritos para o plugin REAL da IDE)
    # instrui o "Orquestrador Raiz" a despachar a Delegacao Plana via UMA
    # chamada de `run_subagent` apos a decisao do router. No VS Code/
    # JetBrains real isso funciona porque o orquestrador da IDE tem
    # mecanismo proprio de delegacao com tools completas. Neste SDK
    # headless, porem, qualquer invocacao de agent NESTED (mid-turn, via
    # tool nativa `task` -- presente em `copilot.BUILTIN_TOOLS_ISOLATED`
    # e SEMPRE disponivel, independente do `tools:` configurado por
    # agent) resulta em toolset RESTRITO para o agent delegado (confirmado
    # em producao: `pr-gatekeeper` relatou ter apenas `grep`/`file_search`
    # quando invocado assim, 0 tool calls, retorno imediato). Isso NAO e
    # falta de ferramentas -- e uma limitacao arquitetural do mecanismo de
    # sub-tarefa do SDK. Instrucao valida APENAS para este ambiente:
    _NOTA_GATEWAY_HEADLESS = (
        "\n> ⚠️ **Nota especifica deste ambiente (gateway headless, nao a "
        "IDE)**: NUNCA use `run_subagent`/a tool nativa `task` para "
        "despachar a Delegacao Plana apos a decisao do router. Isso "
        "resulta em toolset RESTRITO (confirmado: apenas grep/busca) para "
        "o agent delegado, nao falta real de permissao. Em vez disso, "
        "apenas emita o bloco de decisao textual (`Agente Ativo`/"
        "`Delegado: @<agent>`) e PARE -- este gateway roteia "
        "automaticamente o PROXIMO turno para o agent escolhido, com "
        "acesso total as tools configuradas. Se precisar executar "
        "`git`/terminal voce mesmo (como `pr-gatekeeper`), use "
        "`run_in_terminal` diretamente -- nunca delegue para "
        "testar/confirmar o que voce mesmo ja pode executar.\n\n"
    )
    partes = [banner, _NOTA_GATEWAY_HEADLESS]
    used = sum(len(part.encode("utf-8")) for part in partes)
    sources: list[str] = []
    omissions: list[tuple[str, str]] = []
    seen: set[str] = set()

    core = (
        base_github / "agents" / f"{agente}.agent.md",
        base_github / "copilot-instructions.md",
    )
    for path in core:
        content = _ler_artefato_allowlist(path, leitor, base_github)
        if not content:
            if require_core:
                raise ContextCompilationError("required_context_missing")
            continue
        source = path.resolve().relative_to(base_github).as_posix()
        sources.append(source)
        if content not in seen:
            block = content + "\n\n"
            used += len(block.encode("utf-8"))
            partes.append(block)
            seen.add(content)

    if used > budget_bytes:
        raise ContextCompilationError("required_context_exceeds_budget")

    if technical_delivery is not None:
        block = render_technical_delivery(technical_delivery)
        used += len(block.encode("utf-8"))
        if used > budget_bytes:
            raise ContextCompilationError("required_context_exceeds_budget")
        partes.append(block)
        sources.extend(row["path"] for rows in technical_delivery["artifacts"].values() for row in rows)
    elif stack_context is not None:
        manifest = stack_context.manifest.resolve().relative_to(base_github).as_posix()
        sources.append(manifest)
        stack_block = (
            f"Stack: {stack_context.stack} | Papel: {stack_context.role} | "
            f"Ordem de testes: {stack_context.test_order}\n"
            f"Skills elegíveis: {', '.join(path.parent.name for path in stack_context.skills)}\n\n"
        )
        if stack_context.unavailable_tools:
            stack_block += "Ferramentas indisponíveis: " + ", ".join(stack_context.unavailable_tools) + "\n\n"
        used += len(stack_block.encode("utf-8"))
        if used > budget_bytes:
            raise ContextCompilationError("required_context_exceeds_budget")
        partes.append(stack_block)
        selected_paths = []
        for path in stack_context.skills:
            if path.parent.name in selected_skills:
                selected_paths.append(path)
            else:
                omissions.append((path.relative_to(base_github).as_posix(), "progressive_disclosure"))
        for path in (*stack_context.adapters, *selected_paths):
            if not _caminho_contexto_seguro(path, base_github):
                omissions.append(("optional_artifact", "outside_context_root"))
                continue
            source = path.resolve().relative_to(base_github).as_posix()
            content = _ler_artefato_allowlist(path, leitor, base_github)
            if not content:
                omissions.append((source, "unavailable"))
                continue
            if content in seen:
                omissions.append((source, "duplicate"))
                continue
            block = content + "\n\n"
            size = len(block.encode("utf-8"))
            if used + size > budget_bytes:
                omissions.append((source, "budget"))
                continue
            seen.add(content)
            used += size
            partes.append(block)
            sources.append(source)

    if knowledge is not None:
        omissions.extend(knowledge.omissions)
        for record in knowledge.records:
            source = f"knowledge:{record.citation}"
            if record.validation_status != "verified" or record.freshness_status != "current":
                omissions.append((source, "unverified_or_stale"))
                continue
            block = record.render()
            size = len(block.encode("utf-8"))
            if used + size > budget_bytes:
                omissions.append((source, "budget"))
                continue
            partes.append(block)
            used += size
            sources.append(source)

    return CompiledContext("".join(partes), used, tuple(sources), tuple(omissions))
