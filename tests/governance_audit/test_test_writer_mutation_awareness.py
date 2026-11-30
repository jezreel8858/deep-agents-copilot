from pathlib import Path

import pytest

from tests.governance_audit._helpers import read_stack_context


@pytest.mark.parametrize("stack", ["angular", "ejb", "python", "react", "spring-boot", "spring-reactive", "struts"])
def test_stack_preserva_guardas_de_cobertura_para_test_engineer(stack):
    assert "test-coverage-governance" in read_stack_context(stack)["skills"]["test-engineer"]


def test_test_engineer_exige_casos_limite_e_prova_de_sensibilidade():
    agent = Path(__file__).resolve().parents[2] / ".github/agents/test-engineer.agent.md"
    text = agent.read_text(encoding="utf-8").lower()
    assert "limites de fronteira" in text
    assert "válidas, inválidas e valores limítrofes" in text
    assert "mutação ou uma variação explícita da condição" in text
    assert "detecta a regressão" in text
