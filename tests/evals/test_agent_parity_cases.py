"""
Contrato do catálogo de casos de paridade (D4) da consolidação de agents.

Valida tests/evals/agent_parity_cases.yaml contra o repositório real com o
mesmo validador usado pelo runner (governance_runner.synth.agent_parity).
"""

from __future__ import annotations

from pathlib import Path

import yaml
from governance_runner.synth.agent_parity import (
    MIN_CASOS_POR_AGENT,
    carregar_casos_paridade,
    validar_casos_paridade,
)

RAIZ = Path(__file__).resolve().parents[2]
CASOS = RAIZ / "tests" / "evals" / "agent_parity_cases.yaml"

# Onda 1 do plano docs/plans/governance/20261202-010338-...-consolidacao-agents-onda-0.md
# adr-sentinel (D7 revisado): diff e blueprint ad-hoc -> code-review:adr; plano materializado -> plan-critic (T2-5).
ONDA_1 = {
    "performance-agent": {"code-review"},
    "compliance-guardrails": {"code-review"},
    "devops-engineer": {"code-review"},
    "adr-sentinel": {"code-review"},
    "repo-hygiene-auditor": {"agent-auditor"},
    "governance-factory": {"governance-maintainer"},
}
# Onda 2 (plano 20261202-060200): tech-solution-architect exige 5 casos e paridade no Sonnet (D1).
ONDA_2 = {
    "requirements-analyst": {"arch-advisor"},
    "refactor-planner": {"arch-advisor"},
    "test-strategy": {"arch-advisor"},
    "ddd-bounded-context-mapper": {"arch-advisor"},
    "tech-solution-architect": {"arch-advisor"},
}
CATALOGO = RAIZ / ".github" / "agents" / "catalog.yaml"


def test_casos_de_paridade_sao_validos_contra_o_repositorio() -> None:
    casos, _ = carregar_casos_paridade(CASOS)
    erros = validar_casos_paridade(
        casos, agents_dir=RAIZ / ".github" / "agents", skills_dir=RAIZ / ".github" / "skills",
        exigir_source_no_worktree=False,
    )
    assert erros == []


def test_onda_1_cobre_todos_os_agents_com_destino_do_plano() -> None:
    casos, _ = carregar_casos_paridade(CASOS, wave=1)
    por_agent: dict[str, set[str]] = {}
    for c in casos:
        por_agent.setdefault(c.source_agent, set()).add(c.target_agent)
    assert set(por_agent) == set(ONDA_1)
    for origem, destino in ONDA_1.items():
        assert por_agent[origem] == destino
        assert sum(1 for c in casos if c.source_agent == origem) >= MIN_CASOS_POR_AGENT


def test_onda_2_cobre_todos_os_agents_com_destino_do_plano() -> None:
    casos, _ = carregar_casos_paridade(CASOS, wave=2)
    por_agent: dict[str, set[str]] = {}
    for c in casos:
        por_agent.setdefault(c.source_agent, set()).add(c.target_agent)
    assert set(por_agent) == set(ONDA_2)
    for origem, destino in ONDA_2.items():
        assert por_agent[origem] == destino
        minimo = 5 if origem == "tech-solution-architect" else MIN_CASOS_POR_AGENT
        assert sum(1 for c in casos if c.source_agent == origem) >= minimo


def test_deve_carregar_as_skills_do_modo_quando_caso_tem_target_mode() -> None:
    agents = yaml.safe_load(CATALOGO.read_text(encoding="utf-8"))["agents"]
    casos, _ = carregar_casos_paridade(CASOS)
    for c in casos:
        if not c.target_mode:
            continue
        modo = (agents[c.target_agent].get("modes") or {}).get(c.target_mode)
        assert modo is not None, f"{c.case_id}: modo {c.target_agent}:{c.target_mode} ausente no catálogo"
        assert list(c.target_skills) == list(modo["skills"]), c.case_id


def test_prompts_nao_revelam_a_rubrica_ao_modelo() -> None:
    casos, _ = carregar_casos_paridade(CASOS)
    for c in casos:
        texto = c.prompt.lower()
        assert "required_clauses" not in texto and "rubrica" not in texto, c.case_id
        assert "resultado esperado" not in texto, c.case_id
