"""
test_r064_author_resolution.py — Autoria do plano no WORKFLOW-BUG-FIX (R-064).

A delegação é decidida pelo molde determinístico do pipeline, não por seção "Quando Delegar"
do especialista (delegação plana R-068). Garante que:
1. bug-triage não declara delegação própria;
2. o molde WORKFLOW-BUG-FIX materializa o plano via @docs-engineer e revisa via @plan-critic,
   sem @tech-solution-architect.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BUG_TRIAGE_FILE = REPO_ROOT / ".github" / "agents" / "bug-triage.agent.md"
TEMPLATES_FILE = REPO_ROOT / ".github" / "agents" / "workflows" / "pipeline-templates.json"


def test_bug_triage_nao_declara_delegacao_propria():
    assert "Quando Delegar" not in BUG_TRIAGE_FILE.read_text(encoding="utf-8")


def test_molde_bug_fix_materializa_plano_sem_tech_solution_architect():
    molde = json.loads(TEMPLATES_FILE.read_text(encoding="utf-8"))["workflows"]["WORKFLOW-BUG-FIX"]
    agents = [etapa["agent"] for etapa in molde["stages"]]
    assert "@tech-solution-architect" not in agents
    assert agents.index("@bug-triage") < agents.index("@docs-engineer") < agents.index("@plan-critic")
