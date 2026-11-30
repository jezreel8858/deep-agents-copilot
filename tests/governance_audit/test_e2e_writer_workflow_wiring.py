from pathlib import Path

import pytest

from tests.governance_audit._helpers import read_stack_context, safe_load_yaml_unique


AGENTS = Path(__file__).resolve().parents[2] / ".github" / "agents"


@pytest.fixture(scope="module")
def feature_steps():
    graph = safe_load_yaml_unique((AGENTS / "routing-graph.yaml").read_text(encoding="utf-8"))
    workflow = next(w for w in graph["workflows"] if w["id"] == "WORKFLOW-FEATURE-DEVELOPMENT")
    return {step["nome"]: step for step in workflow["estados"]}


@pytest.mark.parametrize("stack", ["angular", "react"])
def test_frontend_encaminha_jornada_e2e_para_test_engineer(feature_steps, stack):
    context = read_stack_context(stack)
    assert "playwright-mcp" in context["skills"]["test-engineer"]
    step = feature_steps["e2e_journey_validation"]
    assert step["agent"] == "test-engineer"
    assert step["condicional"] is True
    assert "frontend" in step["aplicavel_quando"] and "binding" in step["aplicavel_quando"]
    assert "runner E2E" in step["nota"] and "skipped_by_router" in step["nota"]


def test_ordem_de_autoria_e_implementacao_tem_excecao_test_last(feature_steps):
    red = feature_steps["red_test_authoring"]
    green = feature_steps["green_implementation"]
    assert red["agent"] == "test-engineer" and green["agent"] == "developer"
    assert "etapa 7 antes da 6" in red["excecao_dominio_frontend"]
    assert "@test-engineer" in green["excecao_dominio_frontend"]
    assert green["requires_plan"] is True
