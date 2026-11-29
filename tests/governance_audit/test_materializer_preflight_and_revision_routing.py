"""Sensor determinístico do preflight do materializador e roteamento de revisão.

Cobre as invariantes somente-leitura do sensor Q3 (T-19) definidas no plano de
implementação sobre checklist P1..P12, rubrica M1..M12, destinos forma/conteudo,
paridade prosa-Mermaid e alinhamento de listas fixadas.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]

CHECKLIST_REL = (
    ".github/skills/plan-conformance-patterns/references/"
    "materializer-preflight-checklist.md"
)
RUBRIC_REL = (
    ".github/skills/plan-conformance-patterns/references/"
    "pre-hitl-skeptical-review-rubric.md"
)
DOCS_ENGINEER_REL = ".github/agents/docs-engineer.agent.md"
PLAN_CRITIC_REL = ".github/agents/plan-critic.agent.md"
AGENT_ROUTER_REL = ".github/agents/agent-router.agent.md"
ROUTING_GRAPH_REL = ".github/agents/routing-graph.yaml"
HANDOFF_SKILL_REL = ".github/skills/handoff-governance/SKILL.md"
WORKFLOW_GOV_MAINT_REL = (
    ".github/agents/workflows/workflow-governance-maintenance.md"
)
INVARIANTES_PROTOCOLOS_REL = (
    ".github/agents/workflows/invariantes-e-protocolos.md"
)

LIST_A_FILES: tuple[str, ...] = (
    ".github/agents/agent-auditor.agent.md",
    ".github/agents/feature-planner.agent.md",
    ".github/agents/refactor-planner.agent.md",
    ".github/agents/test-strategy.agent.md",
    ".github/agents/governance-factory.agent.md",
    ".github/agents/backend/database/database-arch-advisor.agent.md",
    ".github/agents/backend/ejb/ejb-arch-advisor.agent.md",
    ".github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md",
    ".github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md",
    ".github/agents/backend/struts/struts-arch-advisor.agent.md",
    ".github/agents/frontend/angular/angular-arch-advisor.agent.md",
    ".github/agents/frontend/react/react-arch-advisor.agent.md",
)

LIST_B_FILES: tuple[str, ...] = (
    ".github/agents/feature-planner.agent.md",
    ".github/agents/refactor-planner.agent.md",
    ".github/agents/test-strategy.agent.md",
    ".github/agents/backend/database/database-arch-advisor.agent.md",
    ".github/agents/backend/ejb/ejb-arch-advisor.agent.md",
    ".github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md",
    ".github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md",
    ".github/agents/backend/struts/struts-arch-advisor.agent.md",
    ".github/agents/frontend/angular/angular-arch-advisor.agent.md",
    ".github/agents/frontend/react/react-arch-advisor.agent.md",
    ".github/agents/backend/database/database-router.agent.md",
    ".github/agents/backend/ejb/ejb-router.agent.md",
    ".github/agents/backend/python/python-router.agent.md",
    ".github/agents/backend/spring-boot/spring-boot-router.agent.md",
    ".github/agents/backend/spring-reactive/spring-reactive-router.agent.md",
    ".github/agents/backend/struts/struts-router.agent.md",
    ".github/agents/frontend/angular/angular-router.agent.md",
    ".github/agents/frontend/react/react-router.agent.md",
)

MOTIVO_TARGET_FILES: tuple[str, ...] = (
    PLAN_CRITIC_REL,
    AGENT_ROUTER_REL,
    ROUTING_GRAPH_REL,
    HANDOFF_SKILL_REL,
)

WORKFLOW_PARITY_FILES: tuple[str, ...] = (
    WORKFLOW_GOV_MAINT_REL,
    INVARIANTES_PROTOCOLOS_REL,
)

P11_V2_KEYS: tuple[str, ...] = (
    "review_rounds",
    "review_verdict",
    "critic_findings_summary",
)
V2_KEYS_RE: re.Pattern[str] = re.compile(
    r"\b(?:review_rounds|review_verdict|critic_findings_summary)\b"
)
DIVERGENT_CEILING_RE: re.Pattern[str] = re.compile(
    r"[Tt]eto\s+(?:de\s+)?(?:1|[4-9]|\d{2,})x"
)


def _read_utf8(rel: str) -> str:
    """Lê arquivo UTF-8 relativo a REPO_ROOT validando existência física."""
    file_path = REPO_ROOT / rel
    assert file_path.is_file(), f"Arquivo esperado não encontrado: {rel}"
    return file_path.read_text(encoding="utf-8")


def test_deve_existir_todos_arquivos_quando_listas_fixadas_inv00() -> None:
    """Garante existência física das 20 entradas distintas da união A∪B."""
    assert len(LIST_A_FILES) == 12
    assert len(LIST_B_FILES) == 18
    overlap = set(LIST_A_FILES) & set(LIST_B_FILES)
    union_files = sorted(set(LIST_A_FILES) | set(LIST_B_FILES))
    assert len(overlap) == 10
    assert len(union_files) == 20
    for rel_path in union_files:
        target = REPO_ROOT / rel_path
        assert target.is_file(), f"Arquivo ausente em A∪B: {rel_path}"


def test_deve_validar_limites_e_itens_p1_a_p12_quando_checklist_lido_inv01() -> None:
    """Valida teto de bytes/linhas e presença de P1..P12 com [F] e [C]."""
    checklist_path = REPO_ROOT / CHECKLIST_REL
    assert checklist_path.is_file(), f"Checklist não encontrado: {CHECKLIST_REL}"
    size_bytes = len(checklist_path.read_bytes())
    assert size_bytes <= 2048, (
        f"{CHECKLIST_REL} excedeu 2048 bytes: {size_bytes}"
    )
    content = _read_utf8(CHECKLIST_REL)
    lines = content.splitlines()
    assert len(lines) <= 40, (
        f"{CHECKLIST_REL} excedeu 40 linhas: {len(lines)}"
    )
    for item_num in range(1, 13):
        marker = f"- **P{item_num}:**"
        matched = [line for line in lines if marker in line]
        assert len(matched) == 1, (
            f"Marcador {marker} ausente ou duplicado em {CHECKLIST_REL}"
        )
        assert "[F]" in matched[0] and "[C]" in matched[0], (
            f"Item {marker} sem [F] e [C] em {CHECKLIST_REL}"
        )


def test_deve_conter_tokens_matriz_e_teto_ciclo_quando_rubrica_lida_inv02() -> None:
    """Valida tokens canônicos da matriz M1..M12 e teto do ciclo na rubrica."""
    content = _read_utf8(RUBRIC_REL)
    expected_tokens = (
        "M1",
        "M12",
        "tipo",
        "owner_sugerido",
        "Teto 2x",
        "3x",
        "teto do ciclo inteiro",
    )
    for token in expected_tokens:
        assert token in content, (
            f"Token canônico '{token}' ausente em {RUBRIC_REL}"
        )


def test_deve_respeitar_pointer_e_vedacao_quando_docs_engineer_lido_inv03() -> None:
    """Valida limite de 200 chars do pointer e literal de vedação D-06."""
    content = _read_utf8(DOCS_ENGINEER_REL)
    lines = content.splitlines()
    pointer_lines = [
        line for line in lines if "materializer-preflight-checklist.md" in line
    ]
    assert pointer_lines, (
        f"Pointer para checklist ausente em {DOCS_ENGINEER_REL}"
    )
    for line in pointer_lines:
        assert len(line) <= 200, (
            f"Linha com pointer excedeu 200 chars ({len(line)}) em "
            f"{DOCS_ENGINEER_REL}"
        )
    vedacao_literal = "vedado ao `@docs-engineer` alterar conteúdo"
    vedacao_lines = [line for line in lines if vedacao_literal in line]
    assert vedacao_lines, (
        f"Literal de vedação ausente em {DOCS_ENGINEER_REL}"
    )
    assert any("plano_revisao_conteudo" in line for line in vedacao_lines), (
        f"Token plano_revisao_conteudo ausente junto à vedação em "
        f"{DOCS_ENGINEER_REL}"
    )


@pytest.mark.parametrize("rel_path", MOTIVO_TARGET_FILES)
def test_deve_conter_motivo_revisao_quando_artefato_roteamento_lido_inv04(
    rel_path: str,
) -> None:
    """Garante presença de plano_revisao_conteudo nos 4 artefatos de rota."""
    content = _read_utf8(rel_path)
    assert "plano_revisao_conteudo" in content, (
        f"Token plano_revisao_conteudo ausente em {rel_path}"
    )


def test_deve_declarar_destinos_revisao_quando_router_e_critic_lidos_inv05() -> None:
    """Valida destinos de forma e conteudo em agent-router e plan-critic."""
    router_lines = _read_utf8(AGENT_ROUTER_REL).splitlines()
    has_forma_route = any(
        "forma" in line
        and "->" in line
        and "@docs-engineer" in line
        and "plano_materializacao_pendente" in line
        for line in router_lines
    )
    assert has_forma_route, (
        f"Rota de forma para @docs-engineer ausente em {AGENT_ROUTER_REL}"
    )
    has_conteudo_route = any(
        "conteudo" in line
        and "author" in line
        and "plano_revisao_conteudo" in line
        for line in router_lines
    )
    assert has_conteudo_route, (
        f"Rota de conteudo para author ausente em {AGENT_ROUTER_REL}"
    )
    critic_content = _read_utf8(PLAN_CRITIC_REL)
    for token in ("tipo: forma | conteudo", "owner_sugerido"):
        assert token in critic_content, (
            f"Token '{token}' ausente em {PLAN_CRITIC_REL}"
        )


@pytest.mark.parametrize("rel_path", WORKFLOW_PARITY_FILES)
def test_deve_manter_paridade_prosa_mermaid_quando_workflow_lido_inv06(
    rel_path: str,
) -> None:
    """Exige plano_revisao_conteudo em >=1 linha Mermaid (-->) e >=1 prosa."""
    lines = _read_utf8(rel_path).splitlines()
    mermaid_lines = [
        line
        for line in lines
        if "plano_revisao_conteudo" in line and "-->" in line
    ]
    prose_lines = [
        line
        for line in lines
        if "plano_revisao_conteudo" in line and "-->" not in line
    ]
    assert len(mermaid_lines) >= 1, (
        f"Ausência de linha Mermaid com plano_revisao_conteudo em {rel_path}"
    )
    assert len(prose_lines) >= 1, (
        f"Ausência de linha de prosa com plano_revisao_conteudo em {rel_path}"
    )


def test_deve_ter_escalated_hitl_sem_create_file_quando_critic_lido_inv07() -> None:
    """Valida ESCALATED_HITL e ausência de create_file no frontmatter."""
    content = _read_utf8(PLAN_CRITIC_REL)
    assert "ESCALATED_HITL" in content, (
        f"Token ESCALATED_HITL ausente em {PLAN_CRITIC_REL}"
    )
    parts = content.split("---", 2)
    assert len(parts) >= 3, (
        f"Delimitadores de frontmatter ausentes em {PLAN_CRITIC_REL}"
    )
    frontmatter = yaml.safe_load(parts[1])
    assert isinstance(frontmatter, dict), (
        f"Frontmatter inválido em {PLAN_CRITIC_REL}"
    )
    tools = frontmatter.get("tools")
    assert isinstance(tools, list), (
        f"Lista tools ausente no frontmatter de {PLAN_CRITIC_REL}"
    )
    assert "create_file" not in tools, (
        f"Tool create_file não permitida em {PLAN_CRITIC_REL}"
    )


def test_deve_citar_parecer_e_chaves_v2_quando_p11_checklist_lido_inv08() -> None:
    """Valida citação da seção de parecer R-064 e chaves v2 no checklist."""
    content = _read_utf8(CHECKLIST_REL)
    parecer_heading = "Parecer do Revisor Cético Pré-HITL (R-064)"
    assert parecer_heading in content, (
        f"Seção '{parecer_heading}' ausente em {CHECKLIST_REL}"
    )
    p11_lines = [
        line for line in content.splitlines() if "- **P11:**" in line
    ]
    assert len(p11_lines) == 1, f"Item P11 ausente em {CHECKLIST_REL}"
    found_keys = set(V2_KEYS_RE.findall(p11_lines[0]))
    for key in P11_V2_KEYS:
        assert key in found_keys, (
            f"Chave v2 '{key}' ausente no item P11 de {CHECKLIST_REL}"
        )


@pytest.mark.parametrize("rel_path", LIST_A_FILES)
def test_deve_conter_motivo_revisao_quando_lista_a_lida_inv09(
    rel_path: str,
) -> None:
    """Invariante 9a: cada arquivo de LIST_A existe e contém motivo."""
    content = _read_utf8(rel_path)
    assert "plano_revisao_conteudo" in content, (
        f"Token plano_revisao_conteudo ausente em {rel_path}"
    )


@pytest.mark.parametrize("rel_path", LIST_B_FILES)
def test_deve_conter_cadeia_pos_plano_quando_lista_b_lida_inv09(
    rel_path: str,
) -> None:
    """Invariante 9b: cada arquivo de LIST_B cita Cadeia Pós-Plano."""
    content = _read_utf8(rel_path)
    expected = "Cadeia Pós-Plano Obrigatória"
    assert expected in content, f"Token '{expected}' ausente em {rel_path}"


@pytest.mark.parametrize("rel_path", LIST_B_FILES)
def test_deve_rejeitar_teto_divergente_quando_lista_b_lida_inv09(
    rel_path: str,
) -> None:
    """Invariante 9c: nenhum item de LIST_B contém teto divergente."""
    content = _read_utf8(rel_path)
    match = DIVERGENT_CEILING_RE.search(content)
    assert match is None, (
        f"Teto divergente '{match.group(0)}' encontrado em {rel_path}"
    )
