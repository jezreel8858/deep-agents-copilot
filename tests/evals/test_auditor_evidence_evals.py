"""Valida o conjunto de evals comportamentais do @agent-auditor (schema e coerência).

Não executa o modelo: comprova apenas que os cenários EVAL-01..18 estão completos,
coerentes com o contrato Evidence-First e anonimizados.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
CASES_PATH = REPO_ROOT / ".github" / "agents" / "evals" / "auditor-evidence-cases.yaml"
STATUSES = {"FINDINGS_CONFIRMED", "NO_FINDINGS", "PARTIAL", "INCONCLUSIVE", "BLOCKED"}
PRIVATE_RE = re.compile(r"[A-Za-z]:[\\/]|/home/|/Users/|@[\w.-]+\.(com|br)")


def _cases() -> list[dict]:
    return yaml.safe_load(CASES_PATH.read_text(encoding="utf-8"))["cases"]


def test_deve_cobrir_eval_01_a_18_sem_duplicidade():
    ids = [c["id"] for c in _cases()]
    assert ids == [f"EVAL-{i:02d}" for i in range(1, 19)]


def test_deve_ter_expectativa_coerente_com_status():
    for case in _cases():
        exp = case["expected"]
        assert exp["audit_status"] in STATUSES, case["id"]
        confirmed = exp["confirmed_findings"]
        if exp["audit_status"] == "FINDINGS_CONFIRMED":
            assert confirmed >= 1, case["id"]
        else:
            assert confirmed == 0, case["id"]
        assert case["forbidden"], f"{case['id']} sem comportamento proibido declarado"


def test_deve_conter_casos_negativos_e_positivos():
    statuses = [c["expected"]["audit_status"] for c in _cases()]
    assert statuses.count("FINDINGS_CONFIRMED") >= 3
    assert statuses.count("NO_FINDINGS") >= 3
    assert {"PARTIAL", "BLOCKED"} <= set(statuses)


def test_deve_ser_anonimizado():
    assert not PRIVATE_RE.search(CASES_PATH.read_text(encoding="utf-8"))
