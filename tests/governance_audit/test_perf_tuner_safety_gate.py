from pathlib import Path
import re

import pytest

from tests.governance_audit._helpers import read_stack_context


@pytest.mark.parametrize("stack", ["ejb", "python", "spring-boot", "spring-reactive", "struts"])
def test_performance_skill_vinculada_ao_developer(stack):
    skills = read_stack_context(stack)["skills"]["developer"]
    assert "performance-engineering-patterns" in skills


def test_otimizacao_exige_baseline_e_validacao_antes_de_propor_rollout():
    agent = Path(__file__).resolve().parents[2] / ".github/agents/developer.agent.md"
    text = agent.read_text(encoding="utf-8")
    assert re.search(r"baseline antes da mudança[^.]+medição depois", text, re.I)
    assert re.search(r"rollout em produção[^.]+exija validação prévia em staging ou canary[^.]+rollback", text, re.I)
