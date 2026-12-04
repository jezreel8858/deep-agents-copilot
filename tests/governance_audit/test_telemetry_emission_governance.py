"""
Auditoria de Governança: Emissão Obrigatória de Telemetria de Handoff (R-042 / handoff-governance).

Verifica a conformidade contratual entre agents declarantes de 'run_subagent' e a
obrigatoriedade de emissão de 'telemetry_entry' (tag [HANDOFF], session_id, sequence_index).

Quality Gate Bloqueante (R-042 / R-046):
Garante contrato de telemetria de handoff ('telemetry_entry', [HANDOFF], session_id, sequence_index)
nas skills de governança e nas declarações de execution protocol/routers, impedindo deriva silenciosa.
"""

from __future__ import annotations
import sys
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

HANDOFF_SKILL = REPO_ROOT / ".github" / "skills" / "handoff-governance" / "SKILL.md"
CONTRACTS_SKILL = REPO_ROOT / ".github" / "skills" / "agent-contracts" / "SKILL.md"
MEMORY_SKILL = REPO_ROOT / ".github" / "skills" / "agent-memory-policy" / "SKILL.md"
EVALS_SKILL = REPO_ROOT / ".github" / "skills" / "agent-evals-lab" / "SKILL.md"


def test_telemetry_schema_and_contracts_declared_in_governance_skills():
    """
    Garante que as skills estruturantes definem formalmente a obrigação de telemetria,
    os novos campos de sessão (session_id, sequence_index, call_stack_depth, outcome_summary)
    e a política de retenção condicional por tag.
    """
    handoff_text = HANDOFF_SKILL.read_text(encoding="utf-8")
    assert "telemetry_entry:" in handoff_text
    assert "session_id:" in handoff_text
    assert "sequence_index:" in handoff_text
    assert "call_stack_depth:" in handoff_text
    assert "outcome_summary:" in handoff_text
    assert "sessionStart" in handoff_text

    contracts_text = CONTRACTS_SKILL.read_text(encoding="utf-8")
    assert "Emissão Obrigatória de Telemetria de Handoff (R-042" in contracts_text
    assert "telemetry_entry" in contracts_text
    assert "session_id" in contracts_text

    memory_text = MEMORY_SKILL.read_text(encoding="utf-8")
    assert "handoff-telemetry:*" in memory_text
    assert "[SUCCESS]" in memory_text
    assert "[INTENT_DRIFT]" in memory_text
    assert "[LOOP_LIMIT]" in memory_text

    evals_text = EVALS_SKILL.read_text(encoding="utf-8")
    assert "session_id" in evals_text
    assert "outcome_summary" in evals_text
    assert "call_stack_depth" in evals_text


def test_handoff_skill_and_router_preserve_telemetry_ownership():
    skill = HANDOFF_SKILL.read_text(encoding="utf-8")
    assert "correlation_context" in skill and "sequence_index" in skill
    for artifact in ("templates/router-agent.md", "agent-router.agent.md"):
        router = (REPO_ROOT / ".github" / "agents" / artifact).read_text(encoding="utf-8")
        assert "Telemetria de Handoff (Decisão de Baseline R-054" in router
        assert "AGENT RECEPTOR / DELEGADO" in router
    codegraph = REPO_ROOT / ".github" / "agents" / "codegraph-engine.agent.md"
    assert ".github/skills/handoff-governance/SKILL.md" in codegraph.read_text(encoding="utf-8")
