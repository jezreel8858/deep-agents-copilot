"""Verifica classificação de falhas e limite de correções no papel de teste."""

from pathlib import Path


POLICY = Path(__file__).resolve().parents[2] / ".github/agents/test-engineer.agent.md"


def _diagnosis_policy() -> str:
    return POLICY.read_text(encoding="utf-8").split("## Diagnóstico e correção de testes", 1)[1].split("## ", 1)[0]


def test_test_fixer_classifies_application_bugs_and_test_failures():
    policy = _diagnosis_policy()
    assert "bug real na aplicação" in policy
    assert "handoff para developer" in policy
    assert "drift de implementação ou flakiness" in policy
    assert "corrija somente o teste autorizado" in policy


def test_test_fixer_caps_retries_and_escalates():
    policy = _diagnosis_policy()
    assert "no máximo 2 novas tentativas" in policy
    assert "total de 3 tentativas (R-053)" in policy
    assert "router para escalar a bug-triage" in policy
