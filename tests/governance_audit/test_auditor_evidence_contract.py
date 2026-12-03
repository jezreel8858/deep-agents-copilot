"""Contrato Evidence-First do @agent-auditor (T01–T21, sensores determinísticos).

Cada sensor é exercitado contra fixture válida (aceita) e mutações negativas
(rejeitadas), usando um mini-repositório sintético e anonimizado.
"""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import pytest

from tools.agent_protocol_sync import sync_execution_protocol as sync
from tools.governance_audit_findings.validate_findings import (
    discover_smell_ids,
    validate_post_exec,
    validate_report,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "auditor_findings"
MINI_REPO = FIXTURES / "repo"
AUDITOR = REPO_ROOT / ".github" / "agents" / "agent-auditor.agent.md"
SKILL = REPO_ROOT / ".github" / "skills" / "governance-audit-patterns" / "SKILL.md"
EVIDENCE_GATE = SKILL.parent / "references" / "evidence-gate.md"
HARDCODED_RANGE_RE = re.compile(r"2\.1`?\s*(?:a|até|–|-)\s*`?2\.\d+")


@pytest.fixture()
def report() -> dict:
    return json.loads((FIXTURES / "valid_report.json").read_text(encoding="utf-8"))


def _confirmed(rep: dict) -> dict:
    return rep["findings"][0]


def test_relatorio_valido_e_aceito(report):
    assert validate_report(report, MINI_REPO) == []


NEGATIVE_MUTATIONS = {
    "T01_confirmed_sem_evidencia": lambda r: _confirmed(r).pop("evidence_excerpt"),
    "T02_regra_inexistente": lambda r: _confirmed(r).update(normative_reference="R-999"),
    "T03_smell_inexistente": lambda r: _confirmed(r).update(smell_id="2.99"),
    "T04_artefato_inexistente": lambda r: _confirmed(r).update(affected_artifact=".github/agents/fantasma.agent.md"),
    "T04_artefato_fora_do_escopo": lambda r: _confirmed(r).update(affected_artifact="../fora.md"),
    "T05_localizacao_invalida": lambda r: _confirmed(r).update(evidence_location="leitor.agent.md#L3"),
    "T05_linha_fora_do_arquivo": lambda r: _confirmed(r).update(evidence_location=".github/agents/leitor.agent.md:999"),
    "T06_trecho_incompativel": lambda r: _confirmed(r).update(evidence_excerpt="'replace_string_in_file'"),
    "T07_snapshot_divergente": lambda r: _confirmed(r).update(snapshot_ref="def5678"),
    "T07_hash_divergente": lambda r: _confirmed(r).update(evidence_sha256="0" * 64),
    "T08_tarefa_de_unknown": lambda r: r["tasks"].append({"id": "T-02", "finding_id": "F-02"}),
    "T09_opportunity_com_severidade": lambda r: r["findings"][2].update(severity="HIGH"),
    "T09_tarefa_de_opportunity_fora_de_plano_evolutivo": lambda r: r["tasks"].append({"id": "T-03", "finding_id": "F-03"}),
    "T12_severidade_legada": lambda r: _confirmed(r).update(severity="Bloqueador"),
    "T13_executor_inexistente": lambda r: _confirmed(r).update(remediation_executor="@agente-fantasma"),
    "T19_finding_duplicado": lambda r: r["findings"].append({**copy.deepcopy(r["findings"][0]), "finding_id": "F-04"}),
    "T19_tarefa_duplicada": lambda r: r["tasks"].append({"id": "T-04", "finding_id": "F-01"}),
    "id_duplicado": lambda r: r["findings"].append({**copy.deepcopy(r["findings"][1])}),
    "status_epistemologico_invalido": lambda r: r["findings"][1].update(status="PROVAVEL"),
    "contagem_inconsistente": lambda r: r["summary"].update(CONFIRMED=3),
    "findings_confirmed_sem_confirmed": lambda r: r["findings"][0].update(status="UNKNOWN") or r.update(tasks=[]),
}


@pytest.mark.parametrize("mutation", sorted(NEGATIVE_MUTATIONS))
def test_relatorio_invalido_e_rejeitado(report, mutation):
    NEGATIVE_MUTATIONS[mutation](report)
    assert validate_report(report, MINI_REPO), f"mutação {mutation} deveria ser rejeitada"


def test_t09_opportunity_permitida_em_plano_evolutivo(report):
    report["plan_intent"] = "evolutivo"
    report["tasks"].append({"id": "T-03", "finding_id": "F-03"})
    assert validate_report(report, MINI_REPO) == []


def _no_findings(report: dict) -> dict:
    report.update(audit_status="NO_FINDINGS", findings=[], tasks=[], summary={})
    return report


def test_t10_no_findings_valido_sem_plano(report):
    assert validate_report(_no_findings(report), MINI_REPO) == []


@pytest.mark.parametrize(
    "mutation",
    [
        lambda r: r.update(plan_ref="docs/plans/governance/x.md"),
        lambda r: r.update(plan_ref="docs/plans/governance/x.md", tasks=[]),
    ],
    ids=["T10_no_findings_com_plano", "T10_plano_vazio"],
)
def test_t10_no_findings_nao_origina_plano(report, mutation):
    rep = _no_findings(report)
    mutation(rep)
    assert validate_report(rep, MINI_REPO)


def test_t11_cobertura_parcial_nao_e_no_findings(report):
    rep = _no_findings(report)
    rep["scope"]["not_verified"] = [".github/prompts/"]
    assert any("PARTIAL" in e for e in validate_report(rep, MINI_REPO))
    rep["audit_status"] = "PARTIAL"
    assert validate_report(rep, MINI_REPO) == []


def test_t14_t15_smells_descobertos_dinamicamente(tmp_path):
    skill = tmp_path / ".github" / "skills" / "governance-audit-patterns" / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("### 2.1 — A\n### 2.40 — B\n", encoding="utf-8")
    assert discover_smell_ids(tmp_path) == {"2.1", "2.40"}
    skill.write_text(skill.read_text(encoding="utf-8") + "### 2.41 — Novo\n", encoding="utf-8")
    assert "2.41" in discover_smell_ids(tmp_path)


def test_t14_catalogo_real_inclui_smell_mais_recente():
    assert {"2.34", "2.35"} <= discover_smell_ids(REPO_ROOT)


@pytest.mark.parametrize("artifact", [AUDITOR, SKILL], ids=["agent-auditor", "skill"])
def test_t15_sem_intervalo_fixo_de_smells(artifact):
    hits = HARDCODED_RANGE_RE.findall(artifact.read_text(encoding="utf-8"))
    assert not hits, f"{artifact.name}: intervalo fixo de smells {hits} — usar descoberta dinâmica"


def test_t12_taxonomia_de_severidade_canonica():
    text = AUDITOR.read_text(encoding="utf-8")
    assert "CRITICAL | HIGH | MEDIUM | LOW" in text
    assert not re.search(r"Bloqueador\s*[|/]\s*Alto|Sugestão\s*:\s*N", text)
    skill = SKILL.read_text(encoding="utf-8")
    assert "`Bloqueador` → `CRITICAL`" in skill and "`OPPORTUNITY`" in skill


def test_t13_executores_citados_existem():
    agents_dir = REPO_ROOT / ".github" / "agents"
    cited = set(re.findall(r"`@([a-z][a-z0-9-]+)`", AUDITOR.read_text(encoding="utf-8")))
    missing = sorted(a for a in cited if not (agents_dir / f"{a}.agent.md").is_file())
    assert not missing, f"executores inexistentes citados no agent-auditor: {missing}"


def _agent(tmp_path: Path, name: str, tools: str) -> Path:
    path = tmp_path / f"{name}.agent.md"
    path.write_text(f"---\nname: {name}\ntools: [{tools}]\n---\n# {name}\n", encoding="utf-8")
    return path


def test_t17_sync_nao_injeta_mutacao_em_compute_readonly(tmp_path):
    fragments = sync.load_canonical_fragments()
    ro = _agent(tmp_path, "agent-auditor", "'context-mode/ctx_execute', 'context-mode/ctx_batch'")
    rw = _agent(tmp_path, "executor-sintetico", "'context-mode/ctx_execute', 'create_file'")
    assert fragments["CLAUSE_MUTATION"] not in sync.build_execution_protocol_block(ro, fragments)
    assert fragments["CLAUSE_MUTATION"] in sync.build_execution_protocol_block(rw, fragments)


@pytest.mark.parametrize(
    ("artifact", "can_mutate"),
    [
        ("agents/debugger.agent.md", False),
        ("agents/code-review.agent.md", False),
        ("agents/developer.agent.md", True),
        ("agents/docs-engineer.agent.md", True),
    ],
)
def test_t17_sync_respeita_autorizacao_de_mutacao_em_perfis_reais(artifact, can_mutate):
    path = REPO_ROOT / ".github" / artifact
    fragments = sync.load_canonical_fragments()
    block = sync.build_execution_protocol_block(path, fragments)
    assert (fragments["CLAUSE_MUTATION"] in block) is can_mutate

AFFIRMATIVE_MUTATION_RE = re.compile(
    r"Pós-Mutação|Execute mutações|leituras e modificações|modificações compulsoriamente", re.IGNORECASE
)


# UNKNOWN (R-055 Q1): possui get_errors e não há evidência conclusiva de que não grava
# documentos; mantido fora do sensor até decisão de perfil própria.
T16_UNKNOWN_PROFILE = {"docs-engineer"}


def test_t16_compute_readonly_sem_clausula_afirmativa_de_mutacao():
    agents_dir = REPO_ROOT / ".github" / "agents"
    offenders = []
    for name in sorted(sync.COMPUTE_READONLY_AGENTS - T16_UNKNOWN_PROFILE):
        path = agents_dir / f"{name}.agent.md"
        if path.is_file() and AFFIRMATIVE_MUTATION_RE.search(path.read_text(encoding="utf-8")):
            offenders.append(name)
    assert not offenders, f"COMPUTE_READONLY com cláusula afirmativa de mutação: {offenders}"


def test_t18_handoffs_canonicos_preservados():
    text = AUDITOR.read_text(encoding="utf-8")
    for motivo in (
        "plano_materializacao_pendente",
        "revisao_conformidade_pos_execucao",
        "conformidade_reprovada_retorno_execucao",
        "deriva_de_intencao",
    ):
        assert motivo in text, f"handoff {motivo} removido do agent-auditor"


POST_EXEC_OK = {
    "post_exec_review_verdict": "PASS",
    "diff_ref": "git diff abc1234",
    "q3_sensor": "tests/governance_audit/test_x.py",
    "tests": [{"name": "suite", "state": "aprovado", "snapshot_ref": "abc1234"}],
}


@pytest.mark.parametrize(
    "patch",
    [
        {"diff_ref": None},
        {"q3_sensor": ""},
        {"tests": []},
        {"tests": [{"name": "suite", "state": "não executado", "snapshot_ref": "abc1234"}]},
        {"tests": [{"name": "suite", "state": "aprovado", "snapshot_ref": "velho"}]},
    ],
    ids=["sem_diff", "sem_q3", "sem_testes", "teste_nao_executado", "teste_de_outro_snapshot"],
)
def test_t20_pos_execucao_sem_evidencia_nao_aprova(patch):
    assert validate_post_exec({**POST_EXEC_OK, **patch}, "abc1234")


def test_t20_pos_execucao_com_evidencia_aprova():
    assert validate_post_exec(POST_EXEC_OK, "abc1234") == []


def test_evidence_gate_reference_e_carregada_pela_skill():
    assert EVIDENCE_GATE.is_file()
    assert "references/evidence-gate.md" in SKILL.read_text(encoding="utf-8")
    assert "evidence-gate.md" in AUDITOR.read_text(encoding="utf-8")
