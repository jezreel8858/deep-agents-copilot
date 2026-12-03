"""
router — Roteamento rule-based com política de cascata.

Contrato (BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md §7.2 / `politica_cascata`):
aplica os thresholds 0.9 (rule-based) / 0.7 (semantic) / 0.5 (llm-assisted) /
0.0 (out-of-domain), com `ambiguity_zone` Δ≤0.05, para escolher o agente/
workflow de destino a partir de uma solicitação em texto livre.

Algoritmo de scoring (determinístico, sem LLM/embeddings), subtask 5 do
PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md:

1. Para cada `Aresta` cuja origem seja um nó `entry_point` (tipicamente
   `agent-router`) e que declare ao menos 1 keyword em `condicoes.keywords`,
   calcula-se `score = matches / total_keywords`, onde `matches` é o número
   de keywords da aresta encontradas como substring na solicitação
   normalizada (lowercase, sem acentuação). Arestas sem keywords (health
   check, mandatory pre-step, security gate, sinais semânticos puros) não
   são candidatas desta função — são tratadas por lógica de infraestrutura
   fora do router puro.
2. Escolhe-se a aresta de maior score; se as 2 melhores arestas tiverem
   score dentro de 0.05 uma da outra E ambas ultrapassarem 0.5
   (`ambiguity_zone`), o desempate é feito pela maior `prioridade`
   declarada nas arestas candidatas dessa zona. Em empate de prioridade,
   prevalece a ordem de declaração no YAML (primeira encontrada).
3. O score final é mapeado para `NivelRouting` pelos thresholds de
   cascata. Se `OUT_OF_DOMAIN`, o `escolhido` passa a ser o nó `fallback`
   do grafo (o de maior `prioridade` nas arestas que apontam para ele,
   quando houver mais de um fallback declarado).
4. Se o `escolhido` corresponder ao agente da etapa 1 de algum
   `WorkflowSpec`, o `Workflow` correspondente é associado à decisão.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import replace

from governance_runner.execution_profile import (
    AssessmentStatus,
    ExecutionProfile,
    RiskEvidence,
    RiskLevel,
    assess_execution,
)
from governance_runner.routing.model import (
    Aresta,
    DecisaoRota,
    Grafo,
    NivelRouting,
    TipoNo,
    Workflow,
)

_AMBIGUITY_DELTA = 0.05
_EPSILON = 1e-9  # tolerância de ponto flutuante para comparações de score
_AMBIGUITY_FLOOR = 0.5

_THRESHOLD_RULE_BASED = 0.9
_THRESHOLD_SEMANTIC = 0.7
_THRESHOLD_LLM_ASSISTED = 0.5


class RoteamentoError(Exception):
    """Erro de domínio: grafo não possui estrutura mínima para rotear (ex.: sem fallback)."""


def _normalizar(texto: str) -> str:
    """Normaliza texto para comparação determinística: lowercase, sem acentuação."""
    sem_acento = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return sem_acento.lower()


def _nos_entry_point(grafo: Grafo) -> frozenset[str]:
    return frozenset(n.id for n in grafo.nos_por_id if n.tipo is TipoNo.ENTRY_POINT)


def _e_candidata(aresta: Aresta, origens_validas: frozenset[str]) -> bool:
    if not set(aresta.origens) & origens_validas:
        return False
    return len(aresta.condicoes.keywords) > 0


def _score_aresta(aresta: Aresta, solicitacao_normalizada: str) -> float:
    keywords = aresta.condicoes.keywords
    total = len(keywords)
    matches = sum(
        1 for kw in keywords if _normalizar(kw) in solicitacao_normalizada
    )
    if matches == 0:
        return 0.0
    return matches / total


def _escolher_melhor_aresta(
    candidatos: list[tuple[float, Aresta]],
) -> tuple[float, Aresta | None]:
    if not candidatos:
        return 0.0, None
    if len(candidatos) == 1:
        return candidatos[0]

    # Ordenação estável por score desc — preserva ordem de declaração em empates.
    ordenados = sorted(candidatos, key=lambda item: item[0], reverse=True)
    melhor_score = ordenados[0][0]
    segundo_score = ordenados[1][0]

    zona_ambiguidade = (
        (melhor_score - segundo_score) <= _AMBIGUITY_DELTA + _EPSILON
        and segundo_score > _AMBIGUITY_FLOOR - _EPSILON
    )
    if not zona_ambiguidade:
        return ordenados[0]

    zona = [
        item
        for item in ordenados
        if (melhor_score - item[0]) <= _AMBIGUITY_DELTA + _EPSILON
        and item[0] > _AMBIGUITY_FLOOR - _EPSILON
    ]
    # max() com stable sort preserva a primeira aresta declarada em empate de prioridade.
    return max(zona, key=lambda item: item[1].prioridade)


def _nivel_para_score(score: float) -> NivelRouting:
    if score >= _THRESHOLD_RULE_BASED:
        return NivelRouting.RULE_BASED
    if score >= _THRESHOLD_SEMANTIC:
        return NivelRouting.SEMANTIC
    if score >= _THRESHOLD_LLM_ASSISTED:
        return NivelRouting.LLM_ASSISTED
    return NivelRouting.OUT_OF_DOMAIN


def _escolher_fallback(grafo: Grafo) -> str:
    fallback_ids = [n.id for n in grafo.nos_por_id if n.tipo is TipoNo.FALLBACK]
    if not fallback_ids:
        raise RoteamentoError("Grafo não possui nó 'fallback' declarado — roteamento impossível")
    if len(fallback_ids) == 1:
        return fallback_ids[0]

    origens_validas = _nos_entry_point(grafo)
    melhor_id = fallback_ids[0]
    melhor_prioridade: float | None = None
    for fid in fallback_ids:
        prioridades = [
            a.prioridade
            for a in grafo.arestas
            if a.para == fid and set(a.origens) & origens_validas
        ]
        if not prioridades:
            continue
        prioridade_max = max(prioridades)
        if melhor_prioridade is None or prioridade_max > melhor_prioridade:
            melhor_prioridade = prioridade_max
            melhor_id = fid
    return melhor_id


def _corresponde_gatilho(gatilho: str, solicitacao: str) -> bool:
    normalizado = " ".join(_normalizar(gatilho).split())
    if not normalizado:
        return False
    literal = re.escape(normalizado)
    if normalizado.startswith("/"):
        return re.search(rf"(?<!\S){literal}(?!\S)", solicitacao) is not None
    return re.search(rf"(?<!\w){literal}(?!\w)", solicitacao) is not None


_CITACOES = re.compile(r'[\x60]{3}[\s\S]*?[\x60]{3}|[\x60][^\x60\n]*[\x60]|"[^"\n]*"|“[^”\n]*”')
_NEGACAO_INTENCAO = re.compile(
    r"^(?:(?:por favor|por gentileza|eu|nos)[ ,]+)?(?:nao|nunca|jamais)\b|"
    r"\b(?:nao|nunca|jamais)\s+(?:quero|preciso|vou|vamos|devo|deve|desejo|gostaria|pretendo|"
    r"corrigir|corrija|consertar|conserte|criar|crie|implementar|implemente|"
    r"refatorar|refatore|revisar|revise|planejar|planeje|extrair|extraia|otimizar|otimize|"
    r"e\s+para|tente|faca|adicionar|adicione|medir|meca|mapear|mapeie|investigar|investigue)\b"
    r"|\bsem\s+(?:intencao|querer|precisar)\b"
)
_MENCAO_INFORMATIVA = re.compile(
    r"^(?:o que (?:e|significa|quer dizer)|qual (?:e|a diferenca)|"
    r"explique|me explica|defina|descreva|pode (?:me )?explicar|estou lendo|exemplo de|"
    r"documentacao sobre)\b"
)


def _destino_por_intencao(
    grafo: Grafo, origens_validas: frozenset[str], solicitacao_normalizada: str,
) -> str | None:
    """Procura um único destino com intenção declarada após o fallback lexical."""
    sem_citacoes = _CITACOES.sub(" ", solicitacao_normalizada)
    trechos = [" ".join(trecho.split()) for trecho in re.split(r"[.!?;\n]+", sem_citacoes)]
    elegiveis = tuple(
        trecho for trecho in trechos
        if trecho and not _NEGACAO_INTENCAO.search(trecho)
        and not _MENCAO_INFORMATIVA.match(trecho)
    )
    destinos = {
        aresta.para
        for aresta in grafo.arestas
        if origens_validas.intersection(aresta.origens)
        and any(
            all(_corresponde_gatilho(termo, trecho) for termo in grupo)
            for grupo in aresta.condicoes.sinais_intencao
            for trecho in elegiveis
        )
    }
    return next(iter(destinos)) if len(destinos) == 1 else None


def _workflow_para_agente(
    grafo: Grafo, escolhido: str, solicitacao_normalizada: str | None = None
) -> tuple[Workflow | None, str]:
    elegiveis = [
        spec
        for spec in grafo.workflows
        if spec.etapas and escolhido in spec.etapas[0].agent_permitidos
    ]
    if not elegiveis:
        return None, "sem_workflow_elegivel"
    if solicitacao_normalizada is None:
        no = next((n for n in grafo.nos_por_id if n.id == escolhido), None)
        preferido = no.workflow_fallback if no is not None else None
        if preferido is not None and any(spec.id is preferido for spec in elegiveis):
            return preferido, "fallback_fora_de_dominio"
        return elegiveis[0].id, "fallback_fora_de_dominio"
    if len(elegiveis) == 1:
        return elegiveis[0].id, "unico_workflow_elegivel"

    solicitacao = " ".join(solicitacao_normalizada.split())
    correspondencias = [
        spec
        for spec in elegiveis
        if any(_corresponde_gatilho(gatilho, solicitacao) for gatilho in spec.gatilhos)
    ]
    if len(correspondencias) == 1:
        return correspondencias[0].id, "gatilho_declarado"
    if correspondencias:
        return elegiveis[0].id, "gatilhos_conflitantes_ordem_declarada"
    return elegiveis[0].id, "sem_gatilho_ordem_declarada"


def rotear(
    solicitacao: str,
    grafo: Grafo,
    *,
    risk_evidence: RiskEvidence | None = None,
) -> DecisaoRota:
    """Anexa avaliação observacional aos resultados do roteamento existente.

    Evidências estruturadas são opcionais e exclusivas do chamador confiável.
    Texto do usuário e score lexical nunca são prova de baixo risco.
    """
    decisao = _rotear(solicitacao, grafo)
    assessment = assess_execution(RiskEvidence() if risk_evidence is None else risk_evidence)
    reason = None
    if (
        decisao.nivel is NivelRouting.OUT_OF_DOMAIN
        or decisao.workflow is None
        or decisao.motivo_workflow in {
            "gatilhos_conflitantes_ordem_declarada", "sem_gatilho_ordem_declarada",
        }
    ):
        reason = "UNRESOLVED_ROUTE"
    elif decisao.workflow in {
        Workflow.GOVERNANCE_MAINTENANCE,
        Workflow.FRAMEWORK_MIGRATION,
        Workflow.DEPENDENCY_VULN,
    }:
        reason = "SENSITIVE_WORKFLOW"
    if reason is not None:
        if assessment.risk_level in {RiskLevel.LOW, RiskLevel.MODERATE}:
            assessment = replace(
                assessment, risk_level=RiskLevel.UNKNOWN,
                assessment_status=AssessmentStatus.PROVISIONAL,
            )
        assessment = replace(
            assessment,
            execution_profile=ExecutionProfile.STRICT,
            reason_codes=(*assessment.reason_codes, reason),
        )
    return replace(decisao, risk_assessment=assessment)


def _rotear(solicitacao: str, grafo: Grafo) -> DecisaoRota:
    """Roteia uma solicitação em texto livre para um agente/workflow, aplicando a política de cascata.

    Args:
        solicitacao: Texto bruto da solicitação do usuário a ser roteada.
        grafo: Grafo dirigido compilado por `graph_loader.carregar_grafo`.

    Returns:
        DecisaoRota: Decisão de roteamento contendo o agente escolhido, o
        workflow associado (quando aplicável), o nível de roteamento
        aplicado (`NivelRouting`) e o score calculado.

    Raises:
        ValueError: Se `solicitacao` for string vazia.
    """
    if not solicitacao or not solicitacao.strip():
        raise ValueError("'solicitacao' não pode ser vazia")

    solicitacao_normalizada = _normalizar(solicitacao)
    origens_validas = _nos_entry_point(grafo)

    candidatos = [
        (_score_aresta(aresta, solicitacao_normalizada), aresta)
        for aresta in grafo.arestas
        if _e_candidata(aresta, origens_validas)
    ]
    candidatos = [item for item in candidatos if item[0] > 0.0]

    melhor_score, melhor_aresta = _escolher_melhor_aresta(candidatos)
    nivel = _nivel_para_score(melhor_score)

    motivo_rota = None
    if nivel is NivelRouting.OUT_OF_DOMAIN:
        destino = _destino_por_intencao(grafo, origens_validas, solicitacao_normalizada)
        if destino is None:
            escolhido = _escolher_fallback(grafo)
            workflow, motivo_workflow = _workflow_para_agente(grafo, escolhido)
            return DecisaoRota(
                escolhido=escolhido,
                workflow=workflow,
                nivel=nivel,
                score=melhor_score,
                motivo_workflow=motivo_workflow,
            )
        escolhido = destino
        melhor_score = _THRESHOLD_LLM_ASSISTED
        nivel = _nivel_para_score(melhor_score)
        motivo_rota = "sinal_explicito_de_intencao"
    else:
        assert melhor_aresta is not None
        escolhido = melhor_aresta.para

    workflow, motivo_workflow = _workflow_para_agente(grafo, escolhido, solicitacao_normalizada)
    return DecisaoRota(
        escolhido=escolhido,
        workflow=workflow,
        nivel=nivel,
        score=melhor_score,
        motivo_workflow=motivo_workflow,
        motivo_rota=motivo_rota,
        agent_mode=melhor_aresta.agent_mode if melhor_aresta and motivo_rota is None else None,
    )
