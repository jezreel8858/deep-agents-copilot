"""
Auditoria de Governança: Emissão Obrigatória de Telemetria de Handoff (R-042 / handoff-governance).

Verifica a conformidade contratual entre agents declarantes de 'run_subagent' e a
obrigatoriedade de emissão de 'telemetry_entry' (tag [HANDOFF], session_id, sequence_index).

Quality Gate Bloqueante (R-042 / R-046):
Garante contrato de telemetria de handoff ('telemetry_entry', [HANDOFF], session_id, sequence_index)
nas skills de governança e nas declarações dos pontos de despacho, impedindo deriva silenciosa.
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


@pytest.mark.parametrize(
    ("rule", "replacement"),
    [
        ("A cada despacho real", "Quando conveniente"),
        ("DEVE", "pode"),
        ("uma única", "várias"),
        ("session_id", "identifier"),
        ("sequence_index", "timestamp"),
        ("inalterada", "recalculada"),
    ],
)
def test_handoff_obligation_detects_regression(rule, replacement):
    section = HANDOFF_SKILL.read_text(encoding="utf-8").split("### 2.4) Indexação Semântica", 1)[1]
    obligation = next(line for line in section.splitlines() if line.startswith("A cada despacho real"))
    required = (
        "A cada despacho real", "DEVE", "uma única", "telemetry_entry", "[HANDOFF]",
        "session_id", "sequence_index", "workflow e plano inalterada",
    )
    def valid(text):
        return all(fragment in text for fragment in required)
    assert valid(obligation)
    assert not valid(obligation.replace(rule, replacement))
    assert "não duplicar" in section
    assert "sem fabricar evento ou IDs" in section


def test_native_prompt_handoff_declarations_follow_declared_capability():
    import yaml

    for path in sorted((REPO_ROOT / ".github/prompts").glob("*.prompt.md")):
        text = path.read_text(encoding="utf-8")
        _, frontmatter, body = text.split("---", 2)
        tools = yaml.safe_load(frontmatter).get("tools", [])
        if "run_subagent" not in tools:
            continue
        if "context-mode/ctx_index" in tools:
            assert "Em despacho real, registre uma única" in body, path
            assert all(key in body for key in ("[HANDOFF]", "session_id", "sequence_index")), path
        else:
            assert "receptor" in body and "correlation_context" in body, path
            assert "Em despacho real, registre" not in body, path


def test_agent_contract_does_not_give_specialists_delegation_or_duplicate_handoffs():
    contracts = CONTRACTS_SKILL.read_text(encoding="utf-8")
    duty = next(line for line in contracts.splitlines() if line.startswith("Em cada despacho real observado"))
    assert all(word in duty for word in ("uma única", "session_id", "sequence_index", "correlação intacta",
                                         "handoff-governance § 2.4", "R-054", "reutiliza o evento existente",
                                         "sem fabricar IDs ou evidências"))
    assert "próprio dos papéis orquestradores autorizados" in contracts
    assert "sem nova delegação" in contracts
    assert "Se faltar uma capability obrigatória, interromper" in contracts
    profiles = contracts.split("### Capacidades por perfil", 1)[1].split("\n##", 1)[0]
    dispatch_profiles = [line for line in profiles.splitlines() if "`run_subagent`" in line]
    assert len(dispatch_profiles) == 1
    assert dispatch_profiles[0].startswith("| Orquestração autorizada |")
