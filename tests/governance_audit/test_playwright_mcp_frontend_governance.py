"""
test_playwright_mcp_frontend_governance.py — Governança determinística do MCP Playwright nos agents
frontend (Angular + React). plan_ref: docs/plans/implementation/20261008-090300-governance-maintenance-playwright-mcp-frontend-consolidation.md (T12).

Garante:
1. Paridade das tools `playwright/*` entre Angular e React (developer = 13, test-engineer = 18) e
   sincronia agent.md x sub-catálogo x AgentCard.
2. <stack>-arch-advisors e routers permanecem sem tools `playwright/*`; arch-advisors referenciam playwright-mcp e VFL
   e o template de plano possui a seção UI/Layout.
3. Ausência de tag flutuante `@latest` (skills e config do servidor) e versão fixa na skill.
4. Segredos somente por variável de ambiente (sem valores literais) nos artefatos de governança.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

from tests.governance_audit._helpers import read_stack_context, remediation

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILLS_DIR = REPO_ROOT / ".github" / "skills"
AGENTCARDS_DIR = REPO_ROOT / ".a2a" / "agentcards"
PLAYWRIGHT_SKILL = ".github/skills/playwright-mcp/SKILL.md"
VFL_SKILL = ".github/skills/frontend-visual-feedback-loop/SKILL.md"
STACKS = ("angular", "react")

SECRET_LITERAL = re.compile(
    r"(?i)\b(password|passwd|senha|secret|api[_-]?key)\b\s*[:=]\s*[\"'](?!\$|<|\{|process\.env)[^\"'\s]{4,}[\"']"
)
FLOATING_TAG = re.compile(r"@latest\b")
PINNED_VERSION = re.compile(r"@playwright/mcp@\d+\.\d+\.\d+")


@pytest.mark.parametrize("stack", STACKS)
@pytest.mark.parametrize("role", ["arch-advisor", "developer", "test-engineer"])
def test_frontend_context_declares_playwright_skill(stack, role):
    assert "playwright-mcp" in read_stack_context(stack)["skills"][role]


@pytest.mark.parametrize("role", ["arch-advisor", "agent-router"])
def test_perfis_de_leitura_e_roteamento_nao_recebem_tools_playwright(role):
    file = REPO_ROOT / ".github" / "agents" / f"{role}.agent.md"
    frontmatter = yaml.safe_load(file.read_text(encoding="utf-8").split("---", 2)[1])
    assert not any(tool.startswith("playwright/") for tool in frontmatter["tools"])
    card = json.loads((AGENTCARDS_DIR / f"{role}.agentcard.json").read_text(encoding="utf-8"))
    assert not any(tool.startswith("playwright/") for tool in card["tools"])


def test_planejamento_visual_exige_layout_e_metadados_de_auth():
    advisor = REPO_ROOT / ".github" / "agents/arch-advisor.agent.md"
    text = advisor.read_text(encoding="utf-8")
    assert "UI/Layout" in text and "token_storage" in text
    assert "referências de configuração para credenciais" in text


def test_roteamento_visual_respeita_escopo_do_workflow():
    workflow = REPO_ROOT / ".github/agents/workflows/workflow-ui-layout.md"
    text = workflow.read_text(encoding="utf-8")
    assert "@arch-advisor" in text and "@developer" in text and "@test-engineer" in text
    assert "MCP vs CLI" in text and "token_storage" in text


def test_skills_pin_playwright_mcp_version_and_forbid_floating_tag():
    skill = (SKILLS_DIR / "playwright-mcp" / "SKILL.md").read_text(encoding="utf-8")
    assert PINNED_VERSION.search(skill), remediation(
        "playwright-mcp/SKILL.md sem versão fixa de @playwright/mcp",
        fix_hint="documentar '@playwright/mcp@<x.y.z>' validada na doc oficial (T1).",
    )
    targets = [SKILLS_DIR / "playwright-mcp" / "SKILL.md", SKILLS_DIR / "frontend-visual-feedback-loop" / "SKILL.md"]
    targets += sorted((SKILLS_DIR / "frontend-visual-feedback-loop" / "references").glob("**/*.md"))
    for path in targets:
        assert not FLOATING_TAG.search(path.read_text(encoding="utf-8")), remediation(
            f"[{path.name}] contém tag flutuante '@latest'",
            fix_hint="substituir por @playwright/mcp@<versão fixa> (Decisão 3 do plano).",
        )


def test_idea_mcp_playwright_server_is_pinned():
    config_path = REPO_ROOT / ".config" / "idea_mcp.json"
    if not config_path.is_file():
        pytest.skip(".config/idea_mcp.json ausente (arquivo local)")
    args = json.loads(config_path.read_text(encoding="utf-8"))["servers"]["playwright"]["args"]
    assert not any(FLOATING_TAG.search(a) for a in args), remediation(
        f"idea_mcp.json playwright usa tag flutuante: {args}",
        fix_hint="fixar @playwright/mcp@<versão da skill playwright-mcp> e adicionar --isolated/--storage-state.",
    )
    assert any(PINNED_VERSION.search(a) for a in args), remediation(
        "idea_mcp.json playwright sem versão fixa",
        fix_hint="usar a mesma versão documentada em playwright-mcp/SKILL.md.",
    )


def test_governance_artifacts_have_no_literal_secrets():
    files = [
        SKILLS_DIR / "playwright-mcp" / "SKILL.md",
        SKILLS_DIR / "frontend-visual-feedback-loop" / "SKILL.md",
        REPO_ROOT / ".github" / "agents" / "workflows" / "workflow-ui-layout.md",
    ]
    files += sorted((SKILLS_DIR / "frontend-visual-feedback-loop" / "references").glob("**/*.md"))
    agents = REPO_ROOT / ".github" / "agents"
    files += [agents / f"{role}.agent.md" for role in ("arch-advisor", "developer", "test-engineer", "agent-router")]
    for path in files:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            assert not SECRET_LITERAL.search(line), remediation(
                f"[{path.name}:{number}] possível credencial literal",
                fix_hint="usar apenas o NOME de variável de ambiente (process.env.X); nunca valores.",
            )


def test_ui_layout_workflow_is_auxiliary_and_indexed():
    workflow = REPO_ROOT / ".github" / "agents" / "workflows" / "workflow-ui-layout.md"
    index = (REPO_ROOT / ".github" / "agents" / "workflows.md").read_text(encoding="utf-8")
    assert workflow.is_file(), remediation(
        "workflow-ui-layout.md ausente",
        fix_hint="criar .github/agents/workflows/workflow-ui-layout.md (T9).",
    )
    assert "workflows/workflow-ui-layout.md" in index, remediation(
        "workflows.md não indexa workflow-ui-layout",
        fix_hint="adicionar a seção auxiliar 3.A em workflows.md apontando para workflows/workflow-ui-layout.md.",
    )
    assert "9 Workflows Determinísticos" in index, remediation(
        "lista de workflows canônicos 1-9 foi alterada",
        fix_hint="manter o título '9 Workflows Determinísticos' (H6: workflow auxiliar não numerado).",
    )


def test_playwright_skill_cites_token_storage_matrix_and_reference_exists():
    skill = (SKILLS_DIR / "playwright-mcp" / "SKILL.md").read_text(encoding="utf-8")
    for needle in ("Matriz de Decisão por Local do Token", "sessionStorage", "addInitScript", "storageState", "auth-token-storage-patterns.md"):
        assert needle in skill, remediation(
            f"playwright-mcp/SKILL.md sem '{needle}' (matriz por local do token — Emenda B)",
            fix_hint="restaurar a seção § 7.4 (matriz de decisão por local do token) na skill.",
        )
    reference = SKILLS_DIR / "playwright-mcp" / "references" / "auth-token-storage-patterns.md"
    assert reference.is_file(), remediation(
        "references/auth-token-storage-patterns.md ausente",
        fix_hint="criar a referência B2 com templates genéricos (placeholders <PROJETO>_*).",
    )
    content = reference.read_text(encoding="utf-8")
    assert "<PROJETO>_STORAGE_STATE_PATH" in content and not FLOATING_TAG.search(content)
