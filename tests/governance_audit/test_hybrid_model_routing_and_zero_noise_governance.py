"""
test_hybrid_model_routing_and_zero_noise_governance.py — Quality Gate Determinístico de Modelo Híbrido e Política Zero-Noise.

Valida as seguintes garantias de governança:
(a) Os papéis de execução seguem o perfil padrão de modelo;
(b) A autoria de testes cabe ao test-engineer;
(c) Os papéis de execução devem citar expressamente 'Zero-Noise Test Policy (terminal-governance/SKILL.md §3.1)';
(d) .github/copilot-instructions.md DEVE formalizar a regra R-021.2 (Retry-Rate Model Escalation).
"""
from __future__ import annotations

from pathlib import Path
import pytest
import yaml
from tests.governance_audit._helpers import load_profiles, remediation
from tools.model_profiles.resolver import resolve_profile, resolve_target_model

REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS_DIR = REPO_ROOT / ".github" / "agents"
COPILOT_INSTRUCTIONS = REPO_ROOT / ".github" / "copilot-instructions.md"

DELIVERY_EXECUTORS = {"developer", "test-engineer"}


def parse_frontmatter(content: str) -> dict:
    if not content.startswith("---"):
        return {}
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}
    try:
        return yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError:
        return {}


def get_executor_agent_files() -> list[Path]:
    return [AGENTS_DIR / f"{role}.agent.md" for role in sorted(DELIVERY_EXECUTORS)]


def test_delivery_executors_follow_execution_model_profile():
    profiles = load_profiles(REPO_ROOT)
    default = resolve_profile("default", profiles["profiles"])
    assert DELIVERY_EXECUTORS <= set(profiles["tier_map"]["execution"])
    catalog = yaml.safe_load((AGENTS_DIR / "catalog.yaml").read_text(encoding="utf-8"))["agents"]
    for file in get_executor_agent_files():
        role = file.name.removesuffix(".agent.md")
        frontmatter = parse_frontmatter(file.read_text(encoding="utf-8"))
        expected = resolve_target_model(role, "execution", default)
        assert frontmatter["model"] == catalog[role]["model"] == expected


def test_test_authoring_stays_with_test_engineer():
    tester = (AGENTS_DIR / "test-engineer.agent.md").read_text(encoding="utf-8")
    developer = (AGENTS_DIR / "developer.agent.md").read_text(encoding="utf-8")
    assert "Implemente testes" in tester
    assert "NÃO escrever teste" in developer
    assert "despacho ao test-engineer" in developer


def test_delivery_executors_cite_zero_noise_test_policy():
    """Valida conformidade textual da menção explícita à Zero-Noise Test Policy."""
    agent_files = get_executor_agent_files()
    expected_phrase = "Zero-Noise Test Policy (terminal-governance/SKILL.md §3.1)"
    for agent_file in agent_files:
        stem = agent_file.name.replace(".agent.md", "")
        content = agent_file.read_text(encoding="utf-8")
        assert expected_phrase in content, remediation(
            f"Agent '{stem}' não cita literalmente '{expected_phrase}'",
            fix_hint=f"Padronize o bullet de testes em {agent_file.relative_to(REPO_ROOT)} com '{expected_phrase}'"
        )


def test_copilot_instructions_has_retry_rate_escalation_rule():
    """Valida formalização da regra R-021.2 no arquivo normativo principal."""
    content = COPILOT_INSTRUCTIONS.read_text(encoding="utf-8")
    assert "R-021.2" in content, remediation(
        "Regra R-021.2 não encontrada em .github/copilot-instructions.md",
        fix_hint="Adicione a seção da Nota R-021.2 logo após R-021.1 em .github/copilot-instructions.md"
    )
    assert "Retry-Rate Escalation" in content, remediation(
        "Menção textual 'Retry-Rate Escalation' não encontrada em .github/copilot-instructions.md",
        fix_hint="Certifique-se de nomear a nota como 'Nota (R-021.2 — Retry-Rate Escalation)'"
    )
