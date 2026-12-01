"""Valida as regras de test-last e autoria de testes com os papéis genéricos."""

from pathlib import Path

import pytest
import yaml


GITHUB = Path(__file__).resolve().parents[2] / ".github"
AGENTS = GITHUB / "agents"
SKILLS = GITHUB / "skills"


@pytest.mark.parametrize("stack", ["angular", "react"])
def test_frontend_context_selects_test_last_and_test_skills(stack):
    context_path = GITHUB / "instructions" / "stack-contexts" / f"{stack}.yaml"
    context = yaml.safe_load(context_path.read_text(encoding="utf-8"))
    assert context["ordem_testes"] == "test-last"
    assert f"{stack}-frontend-patterns" in context["skills"]["developer"]
    assert any(skill.startswith("test-implementation-") for skill in context["skills"]["test-engineer"])


def test_developer_preserves_authorship_and_pure_ui_exemption():
    content = (AGENTS / "developer.agent.md").read_text(encoding="utf-8")
    assert "A autoria de testes cabe ao test-engineer" in content
    assert "Test-Last" in content and "Implementation-First" in content
    assert "UI exclusivamente visual" in content and "isenta de testes unitários" in content
    assert "validação visual e compilação" in content


def test_feature_graph_keeps_tdd_default_and_documents_test_last_override():
    graph = yaml.safe_load((AGENTS / "routing-graph.yaml").read_text(encoding="utf-8"))
    workflow = next(w for w in graph["workflows"] if w["id"] == "WORKFLOW-FEATURE-DEVELOPMENT")
    red = next(stage for stage in workflow["estados"] if stage["nome"] == "red_test_authoring")
    green = next(stage for stage in workflow["estados"] if stage["nome"] == "green_implementation")
    assert red["etapa"] < green["etapa"]
    assert red["agent"] == "test-engineer" and green["agent"] == "developer"
    assert red["padrao"] == green["padrao"] == "contract_first_tdd"
    assert "test-last" in red["excecao_dominio_frontend"]
    assert "etapa 7 antes da 6" in red["excecao_dominio_frontend"]


@pytest.mark.parametrize("skill", ["angular-frontend-patterns/references/implementacao.md", "test-implementation-frontend/SKILL.md"])
def test_frontend_skills_document_test_last(skill):
    content = (SKILLS / skill).read_text(encoding="utf-8")
    assert "Test-Last" in content
