"""Verifica autoria exclusiva de testes e handoff de produção."""

from pathlib import Path


def test_developer_has_test_authoring_prohibition_and_handoff():
    agent = Path(__file__).resolve().parents[2] / ".github/agents/developer.agent.md"
    content = agent.read_text(encoding="utf-8")
    policy = content.split("## Autoria de testes", 1)[1].split("## ", 1)[0]
    assert "NÃO escrever teste unitário, de integração, de componente ou E2E" in policy
    assert "agent-router para despacho ao test-engineer" in policy
