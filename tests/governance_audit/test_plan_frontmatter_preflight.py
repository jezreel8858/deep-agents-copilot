"""Regressões do portão que antecede cada submissão ao plan-critic."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
import yaml

from tools.plan_lineage_query.preflight import CATEGORIES, validate_draft

ROOT = Path(__file__).resolve().parents[2]
GOVERNANCE = "docs/plans/governance/20261201-120000-revisao.md"
IMPLEMENTATION = "docs/plans/implementation/20261201-120000-governance-maintenance-revisao.md"


@pytest.fixture
def draft():
    return {
        "status": "DRAFT",
        "approved": False,
        "author": "@agent-auditor",
        "plan_type": "governance",
        "created_at": "2026-12-01",
        "related-planning-doc": "N/A",
        "allowed_files": ["tools/to-create.py"],
        "review_rounds": 0,
        "review_verdict": "PENDING",
        "review_tier1": "PENDING",
        "reviewer": None,
        "session_id": "sess-revisao",
        "workflow_id": "WORKFLOW-GOVERNANCE-MAINTENANCE",
        "workflow_trace_id": "workflow-revisao",
        "parent_plan_ref": "N/A — plano raiz",
        "critic_rubric_gaps": [],
        "critic_findings_summary": {
            "rounds": 0, "blockers": 0, "majors": 0, "minors": 0, "nits": 0,
            "last_verdict": None, "author_ref": "@agent-auditor",
        },
    }


def markdown(frontmatter, body="# Plano\n"):
    return f"---\n{yaml.safe_dump(frontmatter, allow_unicode=True)}---\n{body}".encode()


@pytest.mark.parametrize("category", sorted(CATEGORIES))
def test_all_categories_can_pass_before_the_file_exists(tmp_path, draft, category):
    path = GOVERNANCE.replace("/governance/", f"/{category}/")
    draft["plan_type"] = category
    if category == "implementation":
        draft.update(tier="light", plan_ref=path, rollback_plan="Restaurar o patch do lote.")
    assert validate_draft(markdown(draft, "# TODO no corpo para o crítico\n"), path, tmp_path) == []


@pytest.mark.parametrize(("field", "value", "code"), [
    ("approved", "false", "T1-2"),
    ("author", "@plan-critic", "T1-2"),
    ("plan_type", "feature", "T1-3"),
    ("created_at", "2026-02-30", "T1-2"),
    ("created_at", "20261201", "T1-2"),
    ("related-planning-doc", "../outro.md", "T1-2"),
    ("allowed_files", "scripts/*.py", "T1-2"),
    ("allowed_files", ["Q:/fixture/script.py"], "T1-2"),
    ("allowed_files", ["../script.py"], "T1-2"),
    ("allowed_files", [".github/instructions/local/*.md"], "C10"),
    ("session_id", "sess-revisao\n", "T1-8"),
    ("workflow_id", ["WORKFLOW-BUG-FIX"], "T1-8"),
    ("critic_rubric_gaps", [{}], "T1-8"),
    ("parent_plan_ref", GOVERNANCE, "T1-8"),
    ("reviewer", "@plan-critic", "R064-REVIEW"),
    ("review_verdict", "PASS", "R064-REVIEW"),
    ("review_rounds", True, "R064-REVIEW"),
])
def test_bad_metadata_returns_diagnostics(tmp_path, draft, field, value, code):
    draft[field] = value
    assert any(error.startswith(code) or f"] {code} " in error
               for error in validate_draft(markdown(draft), GOVERNANCE, tmp_path))


def test_metadata_rejects_duplicate_keys(tmp_path, draft):
    payload = markdown(draft).replace(b"---\n# Plano", b"approved: true\n---\n# Plano")
    assert any("duplicada" in error for error in validate_draft(payload, GOVERNANCE, tmp_path))


def test_implementation_requires_execution_fields(tmp_path, draft):
    parent = tmp_path / GOVERNANCE
    parent.parent.mkdir(parents=True)
    parent.write_bytes(markdown(draft))
    draft.update(
        plan_type="implementation", parent_plan_ref=GOVERNANCE,
        tier="unknown", plan_ref=GOVERNANCE, rollback_plan="Restaurar <commit-do-lote>.",
    )
    errors = validate_draft(markdown(draft), IMPLEMENTATION, tmp_path)
    assert len(errors) == 3 and all(error.startswith("T1-4") for error in errors)
    draft.update(tier="full", plan_ref=IMPLEMENTATION, rollback_plan={
        "estrategia": "Restaurar somente o diff do lote.",
        "arquivos_afetados": ["tools/to-create.py"],
    })
    assert validate_draft(markdown(draft), IMPLEMENTATION, tmp_path) == []
    draft["session_id"] = "sess-divergente"
    assert any("herança" in error for error in validate_draft(markdown(draft), IMPLEMENTATION, tmp_path))


def test_legacy_cutoff_and_opt_in(tmp_path, draft):
    draft["created_at"] = "2026-11-14"
    for key in ("session_id", "workflow_id", "workflow_trace_id", "parent_plan_ref",
                "critic_rubric_gaps", "critic_findings_summary"):
        draft.pop(key)
    assert validate_draft(markdown(draft), GOVERNANCE, tmp_path) == []
    draft["session_id"] = "sess-legado"
    assert any("chaves v2" in error for error in validate_draft(markdown(draft), GOVERNANCE, tmp_path))


def test_resubmission_preserves_real_review_metadata(tmp_path, draft):
    draft.update(review_rounds=1, review_verdict="NEEDS_REVISION", reviewer="@plan-critic", review_tier1="PASS")
    draft["critic_rubric_gaps"] = ["T2-MICRO-TASKS", "T2-RCA"]
    draft["critic_findings_summary"].update(rounds=1, blockers=2, last_verdict="NEEDS_REVISION")
    assert validate_draft(markdown(draft), GOVERNANCE, tmp_path, expected_rounds=1) == []
    errors = validate_draft(markdown(draft), GOVERNANCE, tmp_path, expected_rounds=0)
    assert any("contagem de pareceres" in error for error in errors)
    draft["review_tier1"] = "FAIL"
    assert validate_draft(markdown(draft), GOVERNANCE, tmp_path, expected_rounds=1) == []
    draft.update(review_verdict="PASS")
    assert any("Tier 1" in error for error in validate_draft(markdown(draft), GOVERNANCE, tmp_path))
    draft.update(review_verdict="NEEDS_REVISION")
    draft["critic_findings_summary"]["rounds"] = 2
    assert any("diverge" in error for error in validate_draft(markdown(draft), GOVERNANCE, tmp_path))


def test_cli_blocks_changed_bytes_before_reviewer_sees_document(tmp_path, draft):
    path = tmp_path / GOVERNANCE
    path.parent.mkdir(parents=True)
    payload = markdown(draft).replace(b"\n", b"\r\n")
    command = [sys.executable, "-m", "tools.plan_lineage_query.preflight", GOVERNANCE]
    env = {**os.environ, "PYTHONPATH": str(ROOT)}

    def run(*options, data=None):
        process = subprocess.run(command + list(options), cwd=tmp_path, input=data,
                                 capture_output=True, env=env, check=False)
        if process.returncode == 0 and "--snapshot" in options:
            return process.returncode, process.stdout
        return process.returncode, json.loads(process.stdout)

    code, result = run("--stdin", "--expect-rounds", "0", data=payload)
    assert code == 0 and result["status"] == "PASS" and not path.exists()
    path.write_bytes(payload)
    args = ("--expect-sha256", result["sha256"], "--snapshot")
    code, result = run(*args)
    assert code == 0 and result == payload
    path.write_bytes(payload + b"Ajuste depois do preflight")
    code, result = run(*args)
    assert code == 1 and result["status"] == "FAIL" and "markdown" not in result
    assert any(error.startswith("R064-SHA256") for error in result["errors"])


def test_workflows_and_direct_dispatch_require_preflight():
    agents = ROOT / ".github/agents"
    workflows = agents / "workflows"
    protocol = (workflows / "invariantes-e-protocolos.md").read_text(encoding="utf-8")
    assert "tools.plan_lineage_query.preflight <plan_path>" in protocol
    assert "sem parecer nem incremento de `review_rounds`" in protocol
    for workflow in workflows.glob("workflow-*.md"):
        text = workflow.read_text(encoding="utf-8")
        if "@plan-critic" in text:
            assert "§ 10.7" in text, workflow
    dispatch = (agents / "agent-router.agent.md").read_text(encoding="utf-8")
    assert "antes de todo dispatch (direto ou via workflow), executar o preflight Python R-064" in dispatch
    critic = (agents / "plan-critic.agent.md").read_text(encoding="utf-8")
    assert "--expect-sha256 <hash> --snapshot" in critic
    assert "PREFLIGHT_REQUIRED" in critic


def test_templates_seed_pending_and_zero_rounds():
    templates = ROOT / ".github/skills"
    checked = 0
    for template in templates.rglob("plan-template*.md"):
        text = template.read_text(encoding="utf-8")
        if "critic_findings_summary:" not in text:
            continue
        yaml_example = text.split("\n---\n", 2)[1]
        metadata = yaml.safe_load(yaml_example)
        assert metadata["status"] == "DRAFT"
        assert metadata["approved"] is False
        assert metadata["reviewer"] is None
        assert metadata["review_rounds"] == 0
        assert metadata["review_tier1"] == metadata["review_verdict"] == "PENDING"
        assert metadata["critic_findings_summary"]["last_verdict"] is None
        checked += 1
    assert checked == 7
