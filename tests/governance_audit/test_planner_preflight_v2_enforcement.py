"""Sensor determinístico de enforcement do preflight R-064 e Schema v2 (T-07 / T-06).

Valida os quatro contratos canônicos do plano de implementação:
- (a) Presença de planner-preflight-checklist.md nos 15 emissores nominais D-01A
      (mantendo governance-factory.agent.md fora da constante nominal obrigatória);
- (b) Marcadores atômicos T-01, target_files e verification_command nos templates
      plan-template-implementation.md e plan-template-refactor.md;
- (c) Cláusula Hard-Stop Schema v2 (validate_plan_v2_frontmatter e política
      V2_CUTOFF_DATE = "2026-11-15") em docs-engineer.agent.md e
      governance-maintainer.agent.md, além do SSoT V2_CUTOFF_DATE == "2026-11-15";
- (d) Presença das 6 chaves V2_KEYS no planner-preflight-checklist.md e nos dois
      templates atômicos, mais validação unitária em memória de valores de fronteira
      em validate_plan_v2_frontmatter.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from tools.plan_lineage_query.schema import (
    V2_CUTOFF_DATE,
    V2_KEYS,
    validate_plan_v2_frontmatter,
)

REPO_ROOT: Path = Path(__file__).resolve().parents[2]

PREFLIGHT_CHECKLIST_REL: str = (
    ".github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md"
)
TEMPLATE_IMPLEMENTATION_REL: str = (
    ".github/skills/specialist-hybrid-advisory-implementation-patterns/"
    "references/plan-template-implementation.md"
)
TEMPLATE_REFACTOR_REL: str = (
    ".github/skills/refactoring-planning-patterns/references/plan-template-refactor.md"
)
GOVERNANCE_FACTORY_REL: str = ".github/agents/governance-factory.agent.md"

EMISSORES_D01A_RELATIVOS: tuple[str, ...] = (
    ".github/agents/agent-auditor.agent.md",
    ".github/agents/backend/database/database-arch-advisor.agent.md",
    ".github/agents/backend/ejb/ejb-arch-advisor.agent.md",
    ".github/agents/backend/python/python-arch-advisor.agent.md",
    ".github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md",
    ".github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md",
    ".github/agents/backend/struts/struts-arch-advisor.agent.md",
    ".github/agents/bug-triage.agent.md",
    ".github/agents/feature-planner.agent.md",
    ".github/agents/frontend/angular/angular-arch-advisor.agent.md",
    ".github/agents/frontend/react/react-arch-advisor.agent.md",
    ".github/agents/refactor-planner.agent.md",
    ".github/agents/requirements-analyst.agent.md",
    ".github/agents/tech-solution-architect.agent.md",
    ".github/agents/test-strategy.agent.md",
)

TEMPLATES_ATOMICOS_RELATIVOS: tuple[str, ...] = (
    TEMPLATE_IMPLEMENTATION_REL,
    TEMPLATE_REFACTOR_REL,
)

MARCADORES_MICRO_TAREFAS: tuple[str, ...] = (
    "T-01",
    "target_files",
    "verification_command",
)

AGENTES_MATERIALIZADORES_HARD_STOP: tuple[str, ...] = (
    ".github/agents/docs-engineer.agent.md",
    ".github/agents/governance-maintainer.agent.md",
)

LITERAIS_HARD_STOP_V2: tuple[str, ...] = (
    "validate_plan_v2_frontmatter",
    'V2_CUTOFF_DATE = "2026-11-15"',
    'created_at >= "2026-11-15"',
    "V2_KEYS",
)

ARTEFATOS_CONTRATO_D_RELATIVOS: tuple[str, ...] = (
    PREFLIGHT_CHECKLIST_REL,
    TEMPLATE_IMPLEMENTATION_REL,
    TEMPLATE_REFACTOR_REL,
)

CHAVES_V2_ESPERADAS: set[str] = {
    "session_id",
    "workflow_id",
    "workflow_trace_id",
    "parent_plan_ref",
    "critic_rubric_gaps",
    "critic_findings_summary",
}


def _construir_frontmatter_v2_valido(created_at: str = "2026-11-15") -> dict[str, Any]:
    """Constrói dicionário de frontmatter Schema v2 válido em memória para testes puros."""
    return {
        "status": "DRAFT",
        "approved": False,
        "author": "@python-arch-advisor",
        "reviewer": "@plan-critic",
        "review_verdict": "PASS",
        "plan_type": "implementation",
        "created_at": created_at,
        "allowed_files": [
            "tests/governance_audit/test_planner_preflight_v2_enforcement.py"
        ],
        "related-planning-doc": "N/A",
        "session_id": "sess-20261128-preflight-sensor-001",
        "workflow_id": "WORKFLOW-GOVERNANCE-MAINTENANCE",
        "workflow_trace_id": "wf-governance-plan-critic-v2-001",
        "parent_plan_ref": "N/A — plano raiz",
        "critic_rubric_gaps": [],
        "critic_findings_summary": {
            "rounds": 1,
            "blockers": 0,
            "majors": 0,
            "minors": 0,
            "nits": 0,
            "last_verdict": "PASS",
            "author_ref": "@python-arch-advisor",
        },
    }


# ---------------------------------------------------------------------------
# Contrato (a) — 15 Emissores Nominais D-01A
# ---------------------------------------------------------------------------


def test_deve_manter_cardinalidade_e_fronteira_d01a_dos_15_emissores() -> None:
    """Garante exatamente 15 emissores únicos em D-01A e governance-factory fora do sensor."""
    assert len(EMISSORES_D01A_RELATIVOS) == 15, (
        f"Esperados 15 emissores nominais D-01A, obtidos {len(EMISSORES_D01A_RELATIVOS)}."
    )
    assert len(set(EMISSORES_D01A_RELATIVOS)) == 15, (
        "A constante EMISSORES_D01A_RELATIVOS não deve conter caminhos duplicados."
    )
    assert GOVERNANCE_FACTORY_REL not in EMISSORES_D01A_RELATIVOS, (
        "Fronteira D-01A violada: governance-factory.agent.md deve permanecer fora "
        "da constante nominal obrigatória dos 15 emissores."
    )
    assert (REPO_ROOT / PREFLIGHT_CHECKLIST_REL).is_file(), (
        f"Checklist canônico ausente em disco: {PREFLIGHT_CHECKLIST_REL}"
    )


@pytest.mark.parametrize("emissor_rel", EMISSORES_D01A_RELATIVOS)
def test_deve_referenciar_planner_preflight_checklist_nos_15_emissores_d01a(
    emissor_rel: str,
) -> None:
    """Valida existência física e referência literal a planner-preflight-checklist.md."""
    caminho_emissor = REPO_ROOT / emissor_rel
    assert caminho_emissor.is_file(), (
        f"Agente emissor D-01A inexistente em disco: {emissor_rel}"
    )
    conteudo = caminho_emissor.read_text(encoding="utf-8")
    assert "planner-preflight-checklist.md" in conteudo, (
        f"Emissor {emissor_rel} não referencia literalmente 'planner-preflight-checklist.md'."
    )


# ---------------------------------------------------------------------------
# Contrato (b) — Templates Atômicos (implementation e refactor)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("template_rel", TEMPLATES_ATOMICOS_RELATIVOS)
@pytest.mark.parametrize("marcador", MARCADORES_MICRO_TAREFAS)
def test_deve_exigir_marcadores_atomicos_nos_templates_implementation_e_refactor(
    template_rel: str,
    marcador: str,
) -> None:
    """Valida presença obrigatória de T-01, target_files e verification_command nos templates."""
    caminho_template = REPO_ROOT / template_rel
    assert caminho_template.is_file(), (
        f"Template canônico ausente em disco: {template_rel}"
    )
    conteudo = caminho_template.read_text(encoding="utf-8")
    assert marcador in conteudo, (
        f"Marcador obrigatório '{marcador}' ausente no template {template_rel}."
    )


# ---------------------------------------------------------------------------
# Contrato (c) — Hard-Stop Schema v2 e SSoT V2_CUTOFF_DATE
# ---------------------------------------------------------------------------


def test_deve_preservar_v2_cutoff_date_canonica_no_ssot_schema() -> None:
    """Confirma que V2_CUTOFF_DATE permanece ancorada em '2026-11-15' no SSoT."""
    assert V2_CUTOFF_DATE == "2026-11-15", (
        f"V2_CUTOFF_DATE divergiu do valor canônico '2026-11-15': {V2_CUTOFF_DATE!r}"
    )


@pytest.mark.parametrize("agente_rel", AGENTES_MATERIALIZADORES_HARD_STOP)
def test_deve_declarar_hard_stop_schema_v2_nos_agentes_materializadores(
    agente_rel: str,
) -> None:
    """Valida os literais de Hard-Stop Schema v2 em docs-engineer e governance-maintainer."""
    caminho_agente = REPO_ROOT / agente_rel
    assert caminho_agente.is_file(), (
        f"Agente materializador ausente em disco: {agente_rel}"
    )
    conteudo = caminho_agente.read_text(encoding="utf-8")
    for literal in LITERAIS_HARD_STOP_V2:
        assert literal in conteudo, (
            f"Literal obrigatório {literal!r} ausente em {agente_rel}."
        )

    linhas_hard_stop = [
        linha
        for linha in conteudo.splitlines()
        if all(literal in linha for literal in LITERAIS_HARD_STOP_V2)
    ]
    assert len(linhas_hard_stop) >= 1, (
        f"{agente_rel} deve concentrar a cláusula Hard-Stop Schema v2 contendo "
        f"simultaneamente os literais {LITERAIS_HARD_STOP_V2}."
    )


# ---------------------------------------------------------------------------
# Contrato (d) — 6 Chaves V2_KEYS e Validação Unitária em Memória (Fronteiras)
# ---------------------------------------------------------------------------


def test_deve_expor_exatamente_as_seis_chaves_canonicas_em_v2_keys() -> None:
    """Garante integridade do conjunto SSoT V2_KEYS sem adição nem remoção silenciosa."""
    assert len(V2_KEYS) == 6, f"Esperadas 6 chaves em V2_KEYS, obtidas {len(V2_KEYS)}."
    assert V2_KEYS == CHAVES_V2_ESPERADAS, (
        f"Conjunto V2_KEYS inesperado: {sorted(V2_KEYS)} != {sorted(CHAVES_V2_ESPERADAS)}"
    )


@pytest.mark.parametrize("artefato_rel", ARTEFATOS_CONTRATO_D_RELATIVOS)
@pytest.mark.parametrize("chave_v2", sorted(CHAVES_V2_ESPERADAS))
def test_deve_conter_seis_chaves_v2_no_checklist_e_nos_templates_atomicos(
    artefato_rel: str,
    chave_v2: str,
) -> None:
    """Valida presença das 6 chaves V2_KEYS no preflight checklist e nos 2 templates."""
    caminho_artefato = REPO_ROOT / artefato_rel
    assert caminho_artefato.is_file(), (
        f"Artefato normativo ausente em disco: {artefato_rel}"
    )
    conteudo = caminho_artefato.read_text(encoding="utf-8")
    assert chave_v2 in conteudo, (
        f"Chave obrigatória Schema v2 '{chave_v2}' ausente em {artefato_rel}."
    )


def test_deve_isentar_plano_legado_um_dia_antes_do_cutoff_sem_opt_in_v2(
    tmp_path: Path,
) -> None:
    """Fronteira inferior (2026-11-14 < V2_CUTOFF_DATE): plano legado sem V2_KEYS é isento."""
    frontmatter_legado: dict[str, Any] = {
        "status": "COMPLETED",
        "approved": True,
        "author": "@python-arch-advisor",
        "plan_type": "implementation",
        "created_at": "2026-11-14",
        "allowed_files": ["tests/governance_audit/exemplo.py"],
        "related-planning-doc": "N/A",
    }
    erros = validate_plan_v2_frontmatter(
        frontmatter_legado,
        "docs/plans/implementation/20261114-235959-legado.md",
        tmp_path,
    )
    assert erros == [], f"Plano legado anterior ao cutoff deveria ser isento: {erros}"


def test_deve_exigir_v2_keys_na_fronteira_exata_do_cutoff_date(
    tmp_path: Path,
) -> None:
    """Fronteira exata (2026-11-15 == V2_CUTOFF_DATE): ausência de V2_KEYS gera erro T1-8."""
    frontmatter_incompleto: dict[str, Any] = {
        "status": "DRAFT",
        "approved": False,
        "author": "@python-arch-advisor",
        "plan_type": "implementation",
        "created_at": V2_CUTOFF_DATE,
    }
    erros = validate_plan_v2_frontmatter(
        frontmatter_incompleto,
        "docs/plans/implementation/20261115-000000-novo-sem-v2.md",
        tmp_path,
    )
    assert len(erros) > 0, "Plano com created_at == V2_CUTOFF_DATE sem V2_KEYS deve falhar."
    texto_erros = " | ".join(erros)
    assert "T1-8" in texto_erros
    for chave in V2_KEYS:
        assert chave in texto_erros, f"Chave ausente '{chave}' deve ser reportada em T1-8."


def test_deve_rejeitar_insercao_parcial_de_v2_keys_em_plano_legado_regra_d02(
    tmp_path: Path,
) -> None:
    """Fronteira D-02: plano legado (< cutoff) com opt-in parcial de V2_KEYS deve falhar."""
    frontmatter_parcial: dict[str, Any] = {
        "status": "COMPLETED",
        "approved": True,
        "author": "@python-arch-advisor",
        "plan_type": "implementation",
        "created_at": "2026-11-14",
        "session_id": "sess-20261114-parcial-001",
    }
    erros = validate_plan_v2_frontmatter(
        frontmatter_parcial,
        "docs/plans/implementation/20261114-120000-legado-parcial.md",
        tmp_path,
    )
    assert len(erros) > 0, "Inserção parcial de V2_KEYS em plano legado deve ser rejeitada."
    assert any("chaves v2 obrigatórias ausentes" in erro for erro in erros)


def test_deve_aprovar_frontmatter_v2_completo_e_rejeitar_mutacao_de_campo(
    tmp_path: Path,
) -> None:
    """Valida aprovação de payload v2 íntegro e detecção de violação reviewer == author."""
    frontmatter_valido = _construir_frontmatter_v2_valido(created_at=V2_CUTOFF_DATE)
    erros_valido = validate_plan_v2_frontmatter(
        frontmatter_valido,
        "docs/plans/implementation/20261115-120000-valido.md",
        tmp_path,
    )
    assert erros_valido == [], f"Frontmatter v2 válido não deveria gerar erros: {erros_valido}"

    frontmatter_invalido = dict(frontmatter_valido)
    frontmatter_invalido["reviewer"] = frontmatter_valido["author"]
    erros_segregacao = validate_plan_v2_frontmatter(
        frontmatter_invalido,
        "docs/plans/implementation/20261115-120000-invalido.md",
        tmp_path,
    )
    assert any("segregação de funções" in erro for erro in erros_segregacao), (
        f"Esperado erro de segregação de funções (reviewer == author), obtido: {erros_segregacao}"
    )
