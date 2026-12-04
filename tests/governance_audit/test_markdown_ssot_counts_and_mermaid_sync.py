"""Suíte determinística de paridade SSOT em Markdown e blocos Mermaid de workflows (R-015 / R-033 / R-055 / R-064)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from tests.governance_audit._helpers import catalog_agent_ids

import pytest
import yaml

from tools.governance_sync.core import SyncOptions
from tools.governance_sync.sync_docs_counts_and_mermaid import (
    CANONICAL_AGENT_COVERAGE_DOCS,
    EXCLUDED_HISTORICAL_PATHS,
    MONITORED_MARKDOWN_FILES,
    REMOVED_GHOST_AGENTS,
    REPO_ROOT,
    check_catalog_agent_coverage,
    check_or_sync_markdown_counts,
    check_workflow_mermaid_blocks,
    collect_ssot_counts,
    extract_mermaid_blocks,
    is_excluded_historical_path,
    load_catalog_agent_names,
    main,
    run_sync,
    validate_mermaid_block_syntax,
)
from tools.governance_sync.workflow_rendering import load_workflow_documentation


ALVOS_COM_CRITICO_PRE_HITL = (
    ".github/agents/workflows.md",
    ".github/agents/workflows/workflow-feature-development.md",
    ".github/agents/workflows/workflow-bug-fix.md",
    ".github/agents/workflows/workflow-refactoring.md",
    ".github/agents/workflows/workflow-ui-layout.md",
    ".github/agents/workflows/workflow-framework-migration.md",
    ".github/agents/workflows/workflow-dependency-vulnerability-remediation.md",
    ".github/agents/workflows/workflow-release-readiness.md",
    ".github/agents/workflows/workflow-technical-analysis.md",
    ".github/agents/workflows/workflow-governance-maintenance.md",
)


def test_ssot_counts_match_canonical_repository_topology() -> None:
    """1) Paridade dinâmica das contagens SSOT contra os diretórios e catálogos reais."""
    counts = collect_ssot_counts(REPO_ROOT)

    assert counts.total_agent_files == counts.root_agent_files + counts.stack_agent_files
    catalog_ids = catalog_agent_ids()
    assert counts.total_agent_files == counts.catalog_root_entries == counts.routing_graph_nodes == len(catalog_ids)
    skills = REPO_ROOT / ".github" / "skills"
    assert counts.total_skills == len(list(skills.glob("*/SKILL.md")))
    assert counts.tier1_skills + counts.tier2_skills + counts.tier3_skills == counts.total_skills
    assert counts.total_canonical_workflows == 10
    assert counts.generic_instructions == 6


def test_monitored_markdown_files_have_zero_count_drift() -> None:
    """1b) Todos os documentos .md vivos monitorados estão alinhados com o SSOT real."""
    counts = collect_ssot_counts(REPO_ROOT)
    checked, updated, issues = check_or_sync_markdown_counts(
        repo_root=REPO_ROOT,
        counts=counts,
        apply=False,
    )
    assert len(checked) == len(MONITORED_MARKDOWN_FILES)
    assert updated == []
    assert issues == [], f"Desvios de contagem SSOT detectados: {issues}"


@pytest.mark.parametrize("historical_path", [
    "docs/plans/governance/20261114-120000-plan-critic-mermaid-counts-sync-enforcement.md",
    "CHANGELOG.md",
    "docs/adr/ADR-0014-pre-hitl-skeptical-plan-review-gate.md",
])
def test_historical_paths_are_excluded_from_mutation(historical_path: str) -> None:
    """Garante que artefatos históricos imutáveis são excluídos da sincronização."""
    assert is_excluded_historical_path(historical_path) is True
    for prefix in EXCLUDED_HISTORICAL_PATHS:
        assert is_excluded_historical_path(prefix) is True


def test_catalog_agents_100_percent_present_in_canonical_docs_and_no_ghosts() -> None:
    """2) 100% dos agents de catalog.yaml (incluindo plan-critic) constam em README.md e .github/agents/README.md, sem refactor-executor."""
    catalog_agents = load_catalog_agent_names(REPO_ROOT)
    assert "plan-critic" in catalog_agents
    for ghost in REMOVED_GHOST_AGENTS:
        assert ghost not in catalog_agents

    issues = check_catalog_agent_coverage(REPO_ROOT, CANONICAL_AGENT_COVERAGE_DOCS)
    assert issues == [], f"Falha de cobertura documental de agents: {issues}"


@pytest.mark.parametrize("workflow_rel_path", ALVOS_COM_CRITICO_PRE_HITL)
def test_r064_workflows_have_plan_critic_in_valid_mermaid_blocks(workflow_rel_path: str) -> None:
    """3) Presença de plan-critic e integridade sintática nos dez alvos R-064."""
    workflow_path = REPO_ROOT / workflow_rel_path
    assert workflow_path.is_file(), f"Arquivo de workflow ausente: {workflow_rel_path}"

    text = workflow_path.read_text(encoding="utf-8")
    blocks = extract_mermaid_blocks(text)
    assert len(blocks) >= 1, f"Nenhum bloco mermaid encontrado em {workflow_rel_path}"
    assert any("plan-critic" in b for b in blocks), (
        f"plan-critic ausente nos blocos mermaid de {workflow_rel_path}"
    )

    for block in blocks:
        assert validate_mermaid_block_syntax(block) == []


def test_workflow_mermaid_exemptions_and_batch_checker() -> None:
    """3b) Verifica isenção explícita de workflow-prompt-synthesis.md e validação em lote sem erros."""
    documentacao = load_workflow_documentation(REPO_ROOT)
    assert documentacao is not None
    assert set(ALVOS_COM_CRITICO_PRE_HITL) <= {
        caminho
        for caminho, obrigatorio in documentacao.mermaid_policy.items()
        if obrigatorio
    }
    p_synthesis = ".github/agents/workflows/workflow-prompt-synthesis.md"
    assert documentacao.mermaid_policy[p_synthesis] is False
    assert documentacao.mermaid_exemptions[p_synthesis].strip()
    assert check_workflow_mermaid_blocks(REPO_ROOT) == []


def test_governance_sync_cli_check_mode_exits_zero() -> None:
    """4) Execução limpa (exit_code == 0 / zero pendências) de tools.governance_sync em modo --check."""
    exit_code = main(["--check"])
    assert exit_code == 0

    report = run_sync(SyncOptions(mode="check"), repo_root=REPO_ROOT)
    assert getattr(report, "issues", []) == []


def test_governance_sync_detects_and_repairs_synthetic_drift_in_tmp_path(tmp_path: Path) -> None:
    """4b) Teste unitário de detecção de drift sintético e auto-reparo (--apply) em tmp_path."""
    counts = collect_ssot_counts(REPO_ROOT)
    sample_doc = tmp_path / "README.md"
    sample_doc.write_text(
        "# Repo\n"
        "Temos 62 arquivos `.agent.md` (30 na raiz + 32 em `stacks/`), "
        "38 nós no `routing-graph.yaml`, 80 skills ativas e 9 workflows canônicos.\n",
        encoding="utf-8",
    )

    checked, updated, issues = check_or_sync_markdown_counts(
        repo_root=tmp_path,
        counts=counts,
        apply=False,
        monitored_files=("README.md",),
    )
    assert checked == ["README.md"]
    assert updated == []
    assert len(issues) >= 4

    # Agora aplica auto-reparo (--apply)
    _, updated_apply, _ = check_or_sync_markdown_counts(
        repo_root=tmp_path,
        counts=counts,
        apply=True,
        monitored_files=("README.md",),
    )
    assert updated_apply == ["README.md"]

    # Revalida após apply: zero issues
    _, _, issues_after = check_or_sync_markdown_counts(
        repo_root=tmp_path,
        counts=counts,
        apply=False,
        monitored_files=("README.md",),
    )
    assert issues_after == []
    repaired_text = sample_doc.read_text(encoding="utf-8")
    assert f"{counts.total_agent_files} arquivos `.agent.md`" in repaired_text
    assert f"{counts.routing_graph_nodes} nós no `routing-graph.yaml`" in repaired_text


def test_plan_critic_routing_eval_cases_present() -> None:
    """5) Presença de casos de roteamento para plan-critic em .github/agents/evals/casos-roteamento.yaml."""
    evals_path = REPO_ROOT / ".github" / "agents" / "evals" / "casos-roteamento.yaml"
    assert evals_path.is_file(), "casos-roteamento.yaml ausente"

    raw_text = evals_path.read_text(encoding="utf-8")
    assert "plan-critic" in raw_text, "plan-critic ausente em casos-roteamento.yaml"

    data = yaml.safe_load(raw_text)
    cases = []
    if isinstance(data, list):
        cases = data
    elif isinstance(data, dict):
        for v in data.values():
            if isinstance(v, list):
                cases.extend(v)
    plan_critic_cases = [
        c for c in cases
        if isinstance(c, dict) and "plan-critic" in str(c)
    ]
    assert len(plan_critic_cases) >= 1, "Nenhum caso de teste de roteamento encontrado para plan-critic"

def test_document_report_is_read_only_and_uses_stable_candidate_ids(tmp_path) -> None:
    import hashlib
    import json
    import subprocess

    from tools.governance_audit_findings.validate_findings import validate_report
    from tools.governance_sync.sync_docs_counts_and_mermaid import document_audit_report

    subprocess.run(["git", "init", "--quiet"], cwd=tmp_path, check=True)
    source = tmp_path / "README.md"
    source.write_text(
        "[Missing](missing.md)\n[Existing](existing.md)\n"
        "```md\n[Example](ignored.md)\n```\n",
        encoding="utf-8",
    )
    (tmp_path / "existing.md").write_text("", encoding="utf-8")
    (tmp_path / ".coverage").write_bytes(b"fixture")
    subprocess.run(["git", "add", "--", ".coverage", "existing.md"], cwd=tmp_path, check=True)
    snapshot = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (source, tmp_path / ".coverage", tmp_path / ".git/index")}

    initial = document_audit_report(tmp_path)
    assert initial["audit_status"] == "PARTIAL"
    assert not validate_report(initial, tmp_path)
    assert json.dumps(document_audit_report(tmp_path)) == json.dumps(initial)
    assert {f["candidate"] for f in initial["findings"]} == {"missing.md", ".coverage"}
    assert snapshot == {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (source, tmp_path / ".coverage", tmp_path / ".git/index")}

    source.write_text("\n" + source.read_text(encoding="utf-8"), encoding="utf-8")
    moved = document_audit_report(tmp_path)
    assert moved["snapshot_ref"] != initial["snapshot_ref"]
    assert {f["finding_id"] for f in moved["findings"]} == {
        f["finding_id"] for f in initial["findings"]
    }


def test_document_report_uses_partial_for_unreadable_markdown(tmp_path) -> None:
    import subprocess

    from tools.governance_sync.sync_docs_counts_and_mermaid import document_audit_report

    subprocess.run(["git", "init", "--quiet"], cwd=tmp_path, check=True)
    (tmp_path / "README.md").write_bytes(b"\xff")
    report = document_audit_report(tmp_path)
    assert report["audit_status"] == "PARTIAL"
    assert "leitura: README.md" in report["scope"]["not_verified"]
    assert report["documents_scanned"] == 0

@pytest.mark.parametrize("path,content,expected,has_problem", [
    ("docs/plans/README.md", "", "active", False),
    ("docs/plans/implementation/README.md", "", "active", False),
    ("docs/adr/README.md", "", "active", False),
    ("docs/plans/governance/example.md", "", "historical", False),
    ("docs/guides/templates/demo.md", "", "example", False),
    ("docs/guides/example.md", "---\nlifecycle: draft\n---\n", "draft", False),
    ("docs/guides/example.md", "---\nlifecycle: superseded\n---\n", "superseded", True),
    ("README.md", "---\nlifecycle: historical\n---\n", "active", True),
])
def test_document_lifecycle_protects_normative_sources(path, content, expected, has_problem) -> None:
    from tools.governance_sync.sync_docs_counts_and_mermaid import document_lifecycle

    lifecycle, problems = document_lifecycle(path, content)
    assert lifecycle == expected
    assert bool(problems) is has_problem


def test_document_report_checks_plan_indexes_but_preserves_history(tmp_path) -> None:
    import subprocess

    from tools.governance_sync.sync_docs_counts_and_mermaid import document_audit_report

    subprocess.run(["git", "init", "--quiet"], cwd=tmp_path, check=True)
    plans = tmp_path / "docs/plans"
    plans.mkdir(parents=True)
    active = plans / "README.md"
    history = plans / "prior.md"
    active.write_text("[Missing](index-target.md)\n", encoding="utf-8")
    history.write_text("[Historical](historical-target.md)\n", encoding="utf-8")
    report = document_audit_report(tmp_path)

    assert report["document_lifecycle"] == {"active": 1, "historical": 1}
    assert {f["candidate"] for f in report["findings"]} == {"docs/plans/index-target.md"}

def test_nonactive_metadata_cannot_disable_checks_on_a_live_path(tmp_path) -> None:
    import subprocess

    from tools.governance_sync.sync_docs_counts_and_mermaid import document_audit_report

    subprocess.run(["git", "init", "--quiet"], cwd=tmp_path, check=True)
    (tmp_path / "guide.md").write_text(
        "---\nlifecycle: historical\n---\n[Missing](target.md)\n", encoding="utf-8"
    )
    report = document_audit_report(tmp_path)
    assert report["document_lifecycle"] == {"historical": 1}
    assert {finding["candidate"] for finding in report["findings"]} == {"target.md"}

def test_repo_map_inventory_preserves_manual_content_and_is_idempotent(tmp_path) -> None:
    import subprocess

    from tools.governance_sync.sync_docs_counts_and_mermaid import (
        INVENTORY_BEGIN, INVENTORY_END, _project_repo_inventory,
    )

    subprocess.run(["git", "init", "--quiet"], cwd=tmp_path, check=True)
    src = tmp_path / "tools"
    src.mkdir()
    (src / "pyproject.toml").write_text("", encoding="utf-8")
    subprocess.run(["git", "add", "--", "tools/pyproject.toml"], cwd=tmp_path, check=True)
    original = (f"Manual before\r\n{INVENTORY_BEGIN}\r\n"
                f"stale\r\n{INVENTORY_END}\r\nManual after\r\n").encode()
    counts = collect_ssot_counts(REPO_ROOT)

    result = _project_repo_inventory(tmp_path, original, counts)
    assert result.startswith(b"Manual before\r\n")
    assert result.endswith(b"Manual after\r\n")
    assert b"| Manifestos de componentes | 1 |" in result
    assert b"`tools/`" in result
    assert b"stale" not in result
    assert _project_repo_inventory(tmp_path, result, counts) == result

    malformed = original + f"{INVENTORY_END}\r\n".encode()
    with pytest.raises(ValueError, match="marcadores"):
        _project_repo_inventory(tmp_path, malformed, counts)


@pytest.mark.parametrize("corrupt", [
    lambda s, begin, end: s.replace(begin + "\n", ""),
    lambda s, begin, end: s.replace(end + "\n", ""),
    lambda s, begin, end: s.replace(begin + "\n", "").replace(end + "\n", ""),
    lambda s, begin, end: s.replace(f"{begin}\nstale\n{end}\n", ""),
    lambda s, begin, end: s.replace(begin, begin + "\n" + begin),
    lambda s, begin, end: s.replace(end, end + "\n" + end),
    lambda s, begin, end: s.replace("repo-inventory", "legacy-inventory"),
], ids=["missing-begin", "missing-end", "missing-both", "missing-region",
        "duplicate-begin", "duplicate-end", "changed-id"])
def test_repo_inventory_rejects_ambiguous_regions(tmp_path, corrupt) -> None:
    from tools.governance_sync.sync_docs_counts_and_mermaid import (
        INVENTORY_BEGIN, INVENTORY_END, _project_repo_inventory,
    )

    begin, end = INVENTORY_BEGIN, INVENTORY_END
    s = f"Manual before\n{begin}\nstale\n{end}\nManual after\n"
    with pytest.raises(ValueError, match="marcadores"):
        _project_repo_inventory(tmp_path, corrupt(s, begin, end).encode(),
                                collect_ssot_counts(REPO_ROOT))


def test_repo_inventory_rejects_inverted_markers(tmp_path) -> None:
    from tools.governance_sync.sync_docs_counts_and_mermaid import (
        INVENTORY_BEGIN, INVENTORY_END, _project_repo_inventory,
    )

    inverted = f"{INVENTORY_END}\nstale\n{INVENTORY_BEGIN}\n".encode()
    with pytest.raises(ValueError, match="marcadores"):
        _project_repo_inventory(tmp_path, inverted, collect_ssot_counts(REPO_ROOT))


def test_canonical_documentation_uses_live_indexes_and_no_obsolete_cli_flags() -> None:
    map_text = (REPO_ROOT / "docs/repo-map.md").read_text(encoding="utf-8")
    assert "repo-inventory" in map_text
    assert not re.search(r"\b(?:40|64) agents\b|\b82 skills\b", map_text, re.IGNORECASE)
    for name in ("docs/plans/README.md", "docs/plans/implementation/README.md"):
        text = (REPO_ROOT / name).read_text(encoding="utf-8")
        assert "REVIEW_PENDING" in text
        assert "--validate-v2" not in text
        assert "@<stack>-arch-advisor" not in text


def test_document_gate_distinguishes_confirmed_and_ambiguous_references(documentary_git_repo):
    import subprocess

    from tools.governance_audit_findings.validate_findings import validate_report
    from tools.governance_sync.sync_docs_counts_and_mermaid import (
        document_audit_report, document_gate_violations,
    )

    _, tmp_path = documentary_git_repo
    _track_document(tmp_path, "guide.md", "[Possível](later.md)\n")
    (tmp_path / "README.md").write_text(
        "[Environment][local]\n\n[local]: file:///C:/work/generated.md\n"
        "[Outside](../outside.md)\n[Bad line](README.md#L9000)\n"
        "[External](https://example.com/a)\n"
        "```md\n[Example](D:/sample/foo.md)\n```\n",
        encoding="utf-8",
    )
    subprocess.run(["git", "add", "--", "CLAUDE.md", "README.md"], cwd=tmp_path, check=True)
    report = document_audit_report(tmp_path)

    assert report["audit_status"] == "PARTIAL"
    assert report["summary"] == {"CONFIRMED": 3, "UNKNOWN": 1}
    assert not validate_report(report, tmp_path)
    assert len(document_gate_violations(report)) == 3
    assert "later.md" not in " ".join(document_gate_violations(report))


def test_document_governance_completed_plans_have_real_review_metadata() -> None:
    import yaml

    for path in (REPO_ROOT / "docs/plans/implementation").glob("*-documentation-governance-*.md"):
        metadata = yaml.safe_load(path.read_text(encoding="utf-8").split("---", 2)[1])
        if metadata["status"] != "COMPLETED":
            continue
        assert metadata["approved"] is True, path
        assert metadata["progress"] == 100, path
        assert metadata["post_exec_review_verdict"] in {"PASS", "PASS_WITH_WARNINGS"}, path
        assert metadata["post_exec_reviewer"], path
        assert metadata["post_exec_reviewed_at"], path


@pytest.mark.parametrize("destination", ["docs/archive/old.md", "docs/examples/old.md",
                                         "docs/reference/old.md"])
def test_declared_normative_source_cannot_bypass_gate_by_moving(documentary_git_repo, destination):
    import subprocess

    from tools.governance_audit_findings.validate_findings import validate_report
    from tools.governance_sync.sync_docs_counts_and_mermaid import (
        document_audit_report, document_gate_violations,
    )

    _, tmp_path = documentary_git_repo
    (tmp_path / "README.md").write_text(
        f"---\nsource_of_truth:\n  - {destination}\n---\n"
        f"[Consulta histórica]({destination})\n", encoding="utf-8",
    )
    target = tmp_path / destination
    target.parent.mkdir(parents=True)
    target.write_text("---\nlifecycle: historical\n---\n", encoding="utf-8")
    subprocess.run(["git", "add", "--", "CLAUDE.md", "README.md", destination],
                   cwd=tmp_path, check=True)
    report = document_audit_report(tmp_path)
    assert not validate_report(report, tmp_path)
    assert len(document_gate_violations(report)) == 1
    assert "noncurrent_normative_source" in document_gate_violations(report)[0]


def test_comparison_flags_new_worsened_and_resolved_without_allowing_debt():
    from tools.governance_sync.sync_docs_counts_and_mermaid import compare_document_findings

    def finding(path, kind, severity, fid):
        return {"status": "CONFIRMED", "affected_artifact": path, "finding_type": kind,
                "severity": severity, "finding_id": fid}

    previous = {"snapshot_ref": "baseline", "findings": [
        finding("old.md", "anchor", "LOW", "old"),
        finding("removed.md", "link", "HIGH", "removed"),
        finding("appendix.md", "path", "HIGH", "old-path"),
    ]}
    current = {"snapshot_ref": "result", "findings": [
        finding("renamed.md", "anchor", "HIGH", "renamed"),
        finding("new.md", "link", "HIGH", "new"),
        finding("appendix.md", "path", "HIGH", "new-path"),
    ]}
    comparison = compare_document_findings(previous, current, {"old.md": "renamed.md"})
    assert comparison["new"] == ["new"]
    assert comparison["resolved"] == ["removed"]
    assert comparison["worsened"] == ["renamed"]


@pytest.fixture
def documentary_git_repo(tmp_path, monkeypatch):
    import importlib
    import subprocess

    sync = importlib.import_module("tools.governance_sync.sync_docs_counts_and_mermaid")
    subprocess.run(["git", "init", "--quiet"], cwd=tmp_path, check=True)
    _track_document(tmp_path, "CLAUDE.md", "- **R-033**: Documentação viva.\n- **R-043**: Overlay local.\n")
    _track_document(tmp_path, ".github/agents/catalog.yaml",
                    "agents: {fixture-agent: {modes: {analyse: {}}}}\n")
    _track_document(tmp_path, ".github/agents/fixture-agent.agent.md", "# Fixture agent\n")
    _track_document(tmp_path, ".github/agents/routing-graph.yaml",
                    "workflows: [{id: WORKFLOW-FIXTURE}]\n")
    _track_document(tmp_path, ".github/agents/workflows/workflow-fixture.md", "# Fixture workflow\n")
    _track_document(tmp_path, ".github/skills/.index.json",
                    '{"skills":[{"name":"fixture-skill","path":".github/skills/fixture-skill/SKILL.md"}]}')
    _track_document(tmp_path, ".github/skills/fixture-skill/SKILL.md", "# Fixture skill\n")
    monkeypatch.setattr(sync, "REPO_ROOT", tmp_path)
    return sync, tmp_path


def _track_document(root, path, content):
    import subprocess

    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    subprocess.run(["git", "add", "--", path], cwd=root, check=True)


@pytest.mark.parametrize("lifecycle", ["draft", "historical", "deprecated", "superseded"])
def test_document_gate_cannot_be_disabled_by_self_declared_lifecycle(documentary_git_repo, lifecycle):
    sync, root = documentary_git_repo
    _track_document(root, "guide.md", "[Local](file:///Z:/synthetic-fixture/failure.md)\n")
    assert sync.main(["--gate"]) == 1

    _track_document(root, "guide.md",
                    f"---\nlifecycle: {lifecycle}\n---\n[Local](file:///Z:/synthetic-fixture/failure.md)\n")
    report = sync.document_audit_report(root)
    assert any(f["status"] == "CONFIRMED" for f in report["findings"])
    assert sync.main(["--gate"]) == 1


@pytest.mark.parametrize("destination", [
    "docs/archive/guide.md", "docs/examples/guide.md",
    "docs/guides/templates/guide.md", "tests/fixtures/guide.md",
])
def test_document_gate_cannot_be_disabled_by_moving_a_nonportable_link(documentary_git_repo,
                                                                          destination):
    import subprocess

    sync, root = documentary_git_repo
    _track_document(root, "guide.md", "[Local](file:///Z:/synthetic-fixture/failure.md)\n")
    assert sync.main(["--gate"]) == 1
    (root / destination).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "mv", "--", "guide.md", destination], cwd=root, check=True)
    assert sync.main(["--gate"]) == 1

    _track_document(root, destination,
                    "```md\n[Exemplo](file:///C:/illustrative/demo)\n```\n[Consulta](old.md)\n")
    assert sync.main(["--gate"]) == 0


@pytest.mark.parametrize("source", [None, "Texto que só menciona R-033.\n",
                                    "- **R-033**: Uma regra.\n- **R-033**: Outra regra.\n"])
def test_document_gate_fails_closed_with_invalid_normative_source(documentary_git_repo, source):
    sync, root = documentary_git_repo
    if source is None:
        (root / "CLAUDE.md").unlink()
    else:
        _track_document(root, "CLAUDE.md", source)
    assert sync.main(["--gate"]) == 1
    _track_document(root, "guide.md", "[Local](file:///Z:/synthetic-fixture/failure.md)\n")
    report = sync.document_audit_report(root)
    assert report["normative_errors"]
    assert any(f["status"] == "CONFIRMED" for f in report["findings"])
    assert sync.main(["--gate"]) == 1


@pytest.mark.parametrize("declaration", [
    "source_of_truth: docs/reference/target.md",
    "source_of_truth: [null, 42]",
    "source_of_truth: [does-not-exist.md]",
    "lifecycle: superseded\nsuperseded_by: does-not-exist.md",
    "lifecycle: archived",
])
def test_document_gate_validates_declared_normative_fields(documentary_git_repo, declaration):
    sync, root = documentary_git_repo
    _track_document(root, "guide.md", f"---\n{declaration}\n---\n# Guide\n")
    assert sync.main(["--gate"]) == 1


def test_document_gate_validates_canonical_entities_links_and_schema(documentary_git_repo):
    sync, root = documentary_git_repo
    _track_document(root, ".github/agents/catalog.yaml",
                    "agents:\n  arch-advisor:\n    modes: {solution: {}}\n")
    _track_document(root, ".github/agents/arch-advisor.agent.md", "# Agent\n")
    _track_document(root, ".github/skills/.index.json",
                    '{"skills":[{"name":"missing-skill","path":".github/skills/missing-skill/SKILL.md"}]}')
    _track_document(root, ".github/agents/routing-graph.yaml",
                    "workflows: [{id: WORKFLOW-BUG-FIX}]\n")
    _track_document(root, ".github/agents/workflows/workflow-bug-fix.md", "# Bug Fix\n")
    _track_document(root, "broken.schema.json", '{"type": 42}')
    (root / "untracked.md").write_text("# Local\n", encoding="utf-8")
    _track_document(root, "README.md",
                    "`@arch-advisor` (modo `solution`)\n`@arch-advisor:solution`\n"
                    "`@arch-advisor` (modo `absent`)\n`@arch-advisor:missing`\n"
                    "`@missing-agent`\n`skills/missing-skill`\n`WORKFLOW-MISSING`\n"
                    "[Broken](missing.md)\n[Untracked](untracked.md)\n"
                    "[Schema](broken.schema.json)\n[Anchor](#missing-heading)\n")
    types = {f["finding_type"].split(":")[0] for f in sync.document_audit_report(root)["findings"]
             if f["status"] == "CONFIRMED"}
    assert types == {
        "unresolved_mode_reference", "unresolved_agent_reference", "unresolved_skill_reference",
        "unresolved_workflow_reference", "unresolved_relative_link", "local_only_destination",
        "invalid_json_schema", "unresolved_markdown_anchor",
    }
    assert sync.main(["--gate"]) == 1


def test_baseline_comparison_uses_real_reports_and_git_rename(documentary_git_repo, monkeypatch, capsys):
    import json
    import subprocess

    sync, root = documentary_git_repo
    _track_document(root, "old.md", "[Same](file:///Z:/synthetic-fixture/unchanged.md)\n")
    _track_document(root, "removed.md", "[Resolved](file:///Z:/synthetic-fixture/resolved.md)\n")
    subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                    "commit", "--quiet", "-m", "baseline"], cwd=root, check=True)
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    assert sync.main(["--report"]) == 0
    baseline = root / "baseline.json"
    baseline.write_text(capsys.readouterr().out, encoding="utf-8")
    subprocess.run(["git", "mv", "--", "old.md", "renamed.md"], cwd=root, check=True)
    _track_document(root, "removed.md", "# Reference fixed\n")
    _track_document(root, "added.md", "[New](file:///Z:/synthetic-fixture/new.md)\n")
    monkeypatch.setitem(sync.DOCUMENT_FINDING_SEVERITY, "environment_absolute_link", "CRITICAL")

    assert sync.main(["--report", "--compare-baseline", str(baseline), "--rename-from", revision]) == 0
    current = json.loads(capsys.readouterr().out)
    assert {key: len(current["comparison"][key]) for key in ("new", "resolved", "worsened")} == {
        "new": 1, "resolved": 1, "worsened": 1,
    }
    assert sync.main(["--gate"]) == 1
    with pytest.raises(SystemExit) as incompatible:
        sync.main(["--gate", "--compare-baseline", str(baseline)])
    assert incompatible.value.code == 2


@pytest.mark.parametrize("optional_first", [True, False])
def test_document_report_promotes_same_link_to_strongest_evidence(documentary_git_repo, optional_first):
    sync, root = documentary_git_repo
    _track_document(root, ".gitignore", "binding.local.yaml\n")
    _track_document(root, "binding.local.yaml.example", "project: sample\n")
    optional = (
        "> [Binding local](binding.local.yaml), R-043.\n"
        "> [Template](binding.local.yaml.example)\n"
    )
    required = "[Exemplo de requisito obrigatório](binding.local.yaml)\n"
    blocks = [optional, required] if optional_first else [required, optional]
    _track_document(root, "README.md", "\n".join(blocks))
    report = sync.document_audit_report(root)
    candidates = [f for f in report["findings"] if f["candidate"] == "binding.local.yaml"]
    assert len(candidates) == 1
    assert candidates[0]["status"] == "CONFIRMED"
    assert "optional_overlay" not in candidates[0]
    expected = next(i for i, line in enumerate((root / "README.md").read_text(encoding="utf-8").splitlines(), 1)
                    if "requisito obrigatório" in line)
    assert candidates[0]["evidence_location"] == f"README.md:{expected}"
    assert sync.main(["--gate"]) == 1


def test_finding_consolidation_has_deterministic_strength_and_no_duplicates():
    from itertools import permutations

    from tools.governance_sync.sync_docs_counts_and_mermaid import _merge_report_finding

    observations = [
        {"finding_id": "same", "status": "UNKNOWN", "evidence_location": "README.md:1"},
        {"finding_id": "same", "status": "CONFIRMED", "severity": "LOW",
         "evidence_location": "README.md:2", "evidence_excerpt": "first", "evidence_sha256": "a"},
        {"finding_id": "same", "status": "CONFIRMED", "severity": "HIGH",
         "evidence_location": "README.md:3", "evidence_excerpt": "strong", "evidence_sha256": "b"},
    ]
    for sequence in permutations(observations):
        selected = {}
        for finding in sequence:
            _merge_report_finding(selected, finding)
        assert selected == {"same": observations[-1]}


@pytest.mark.parametrize("label", ["Exemplo", "example", "placeholder", "opcional"])
def test_words_and_ignore_alone_do_not_exempt_canonical_references(documentary_git_repo, label):
    sync, root = documentary_git_repo
    _track_document(root, ".gitignore", "required.md\n")
    _track_document(root, "README.md", f"{label}: [requisito](required.md)\n")
    assert sync.main(["--gate"]) == 1


def test_document_gate_preserves_proven_local_overlay_and_fenced_examples(documentary_git_repo):
    sync, root = documentary_git_repo
    _track_document(root, ".gitignore", "binding.local.yaml\n")
    _track_document(root, "binding.local.yaml.example", "project: sample\n")
    _track_document(root, "README.md",
                    "> [Binding local](binding.local.yaml), R-043.\n"
                    "> [Template](binding.local.yaml.example)\n\n"
                    "```markdown\n[example](missing.md)\n```\n")
    report = sync.document_audit_report(root)
    assert [f["status"] for f in report["findings"]] == ["UNKNOWN"]
    assert report["findings"][0]["optional_overlay"]["template"] == "binding.local.yaml.example"
    assert sync.main(["--gate"]) == 0


def test_report_snapshot_includes_effective_sources_and_finding_evidence(documentary_git_repo):
    sync, root = documentary_git_repo
    _track_document(root, "README.md", "[Reference](file:///Z:/synthetic-fixture/invalid.md)\n"
                                  "[Schema](docs/schemas/a.schema.json)\n")
    _track_document(root, "docs/schemas/a.schema.json", '{"type":"string"}\n')
    _track_document(root, "unused.txt", "irrelevant\n")
    initial = sync.document_audit_report(root)
    by_path = {entry["path"] for entry in initial["evidence_sources"]}
    assert {"CLAUDE.md", "docs/schemas/a.schema.json", ".github/agents/catalog.yaml",
            ".github/agents/routing-graph.yaml", ".github/agents/fixture-agent.agent.md",
            ".github/skills/.index.json", ".github/skills/fixture-skill/SKILL.md"} <= by_path
    assert "unused.txt" not in by_path
    _track_document(root, "unused.txt", "changed but still irrelevant\n")
    assert sync.document_audit_report(root) == initial

    for path in (".github/agents/catalog.yaml", ".github/agents/routing-graph.yaml",
                 ".github/skills/.index.json", "docs/schemas/a.schema.json",
                 ".github/agents/fixture-agent.agent.md", "CLAUDE.md", "README.md"):
        previous = sync.document_audit_report(root)
        target = root / path
        payload = target.read_text(encoding="utf-8")
        _track_document(root, path, "\n" + payload if path == "README.md" else payload + "\n")
        updated = sync.document_audit_report(root)
        assert updated["snapshot_ref"] != previous["snapshot_ref"], path
        assert [f["finding_id"] for f in updated["findings"]] == [
            f["finding_id"] for f in previous["findings"]
        ]


def test_snapshot_consumes_ignore_rule_only_when_used_as_evidence(documentary_git_repo):
    sync, root = documentary_git_repo
    _track_document(root, ".gitignore", "binding.local.yaml\n")
    _track_document(root, "binding.local.yaml.example", "project: sample\n")
    before = sync.document_audit_report(root)
    assert ".gitignore" not in {s["path"] for s in before["evidence_sources"]}
    _track_document(root, "README.md", "> [Binding](binding.local.yaml), R-043.\n"
                    "> [Template](binding.local.yaml.example)\n")
    first = sync.document_audit_report(root)
    assert ".gitignore" in {s["path"] for s in first["evidence_sources"]}
    _track_document(root, ".gitignore", "# documented ignore rule\nbinding.local.yaml\n")
    second = sync.document_audit_report(root)
    assert second["snapshot_ref"] != first["snapshot_ref"]
    assert second["findings"][0]["finding_id"] == first["findings"][0]["finding_id"]


@pytest.mark.parametrize("source,content,reason,coverage", [
    (".github/agents/catalog.yaml", None, "source_missing", "agent"),
    (".github/agents/catalog.yaml", "agents: [fixture-agent]\n", "invalid_agents_mapping", "agent"),
    (".github/agents/catalog.yaml", "agents: {missing-agent: {}}\n", "definition_not_versioned", "mode"),
    (".github/agents/routing-graph.yaml", "workflows: [broken\n", "source_parse_error", "workflow"),
    (".github/agents/routing-graph.yaml", "workflows: {bad: entry}\n", "invalid_workflow_lists", "workflow"),
    (".github/skills/.index.json", "{broken", "source_parse_error", "skill"),
    (".github/skills/.index.json", '{"skills":[{"name":"unlisted","path":".github/skills/unlisted/SKILL.md"}]}',
     "definition_not_versioned", "skill"),
])
def test_document_gate_reports_discovery_breaks_without_silently_disabling_coverage(
    documentary_git_repo, source, content, reason, coverage
):
    sync, root = documentary_git_repo
    assert sync.main(["--gate"]) == 0
    if content is None:
        (root / source).unlink()
    else:
        _track_document(root, source, content)
    report = sync.document_audit_report(root)
    matching = [issue for issue in report["discovery_errors"]
                if issue["source"] == source and issue["reason"] == reason]
    assert matching and coverage in matching[0]["coverage"]
    assert matching[0]["status"] == "UNKNOWN"
    assert report["audit_status"] == "PARTIAL"
    assert sync.main(["--gate"]) == 1


def test_snapshot_changes_when_same_finding_changes_severity(documentary_git_repo, monkeypatch):
    sync, root = documentary_git_repo
    _track_document(root, "README.md", "[Absolute](file:///Z:/synthetic-fixture/test.md)\n")
    first = sync.document_audit_report(root)
    monkeypatch.setitem(sync.DOCUMENT_FINDING_SEVERITY, "environment_absolute_link", "CRITICAL")
    second = sync.document_audit_report(root)
    assert first["evidence_sources"] == second["evidence_sources"]
    assert first["findings"][0]["finding_id"] == second["findings"][0]["finding_id"]
    assert second["findings"][0]["severity"] == "CRITICAL"
    assert first["snapshot_ref"] != second["snapshot_ref"]


def test_document_gate_reports_unversioned_mandatory_sources(documentary_git_repo):
    import subprocess

    sync, root = documentary_git_repo
    path = ".github/skills/.index.json"
    subprocess.run(["git", "rm", "--cached", "--", path], cwd=root, check=True)
    assert (root / path).is_file()
    report = sync.document_audit_report(root)
    assert any(issue["source"] == path and issue["reason"] == "source_not_versioned"
               for issue in report["discovery_errors"])
    assert sync.main(["--gate"]) == 1


def test_repo_hygiene_agent_contract_uses_validated_snapshot_and_residual_tier_two(
    documentary_git_repo, capsys
):
    import json
    import yaml

    from tools.governance_audit_findings.validate_findings import validate_report

    sync, root = documentary_git_repo
    _track_document(root, "README.md", "[Invalid](file:///Z:/synthetic-fixture/missing.md)\n")
    assert sync.main(["--report"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert validate_report(report, root) == []
    assert report["audit_status"] == "PARTIAL"
    assert report["findings"][0]["status"] == "CONFIRMED"
    assert report["findings"][0]["snapshot_ref"] == report["snapshot_ref"]
    sources = {source["path"]: source["sha256"] for source in report["evidence_sources"]}
    assert sources["README.md"] == report["findings"][0]["evidence_sha256"]

    mode = yaml.safe_load((REPO_ROOT / ".github/agents/catalog.yaml").read_text(encoding="utf-8")
                          )["agents"]["agent-auditor"]["modes"]["repo_hygiene"]
    agent = (REPO_ROOT / ".github/agents/agent-auditor.agent.md").read_text(encoding="utf-8")
    section = agent.split("## Modo `repo_hygiene`", 1)[1].split("## Evidence-First", 1)[0]
    skill = (REPO_ROOT / ".github/skills/repository-hygiene-patterns/SKILL.md").read_text(encoding="utf-8")
    assert "repository-hygiene-patterns" in mode["skills"]
    for term in ("Governance Sync --report", "validate_report", "Tier 2", "NO_FINDINGS", "PARTIAL"):
        assert term in mode["saida"]
    for term in ("governance_sync --report", "validate_report", "snapshot_ref", "evidence_sources",
                 "discovery_errors", "Não repita verificações determinísticas", "projeto externo"):
        assert term in section
    for term in ("somente leitura", "contrato de findings", "Tier 1", "Tier 2", "NO_FINDINGS",
                 "PARTIAL", "handoffs autorizados"):
        assert term in skill

    _track_document(root, "README.md", "# Source changed after collection\n")
    assert any("evidência desatualizada" in error for error in validate_report(report, root))


def test_repo_hygiene_does_not_treat_discovery_failures_as_clean(documentary_git_repo, capsys):
    import json

    from tools.governance_audit_findings.validate_findings import validate_report

    sync, root = documentary_git_repo
    (root / ".github/skills/.index.json").unlink()
    assert sync.main(["--report"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert validate_report(report, root) == []
    assert report["audit_status"] == "PARTIAL"
    assert report["discovery_errors"][0]["status"] == "UNKNOWN"
    assert "skill" in report["discovery_errors"][0]["coverage"]
    assert report["findings"] == []
    assert validate_report({**report, "audit_status": "NO_FINDINGS"}, root)
    assert validate_report({"audit_status": "NO_FINDINGS", "scope": {"not_verified": []},
                            "findings": []}, root) == []


def test_repo_hygiene_preserves_sensor_receipt_boundary_and_residual_findings():
    import yaml

    agent = (REPO_ROOT / ".github/agents/agent-auditor.agent.md").read_text(encoding="utf-8")
    front = yaml.safe_load(agent.split("---", 2)[1])
    assert set(front["tools"]) == {
        "grep_search", "file_search", "list_dir", "context-mode/ctx_search",
        "context-mode/ctx_execute", "context-mode/ctx_batch", "context-mode/ctx_index",
        "context-mode/ctx_resume",
    }
    general_tier1 = next(line for line in agent.splitlines() if "NÃO usar `ctx_execute`" in line)
    assert "Sensores Tier 1 comprovadamente read-only" in general_tier1
    assert "checkout isolado" in general_tier1
    assert "recibo do executor autorizado para o mesmo snapshot" in general_tier1
    assert "Sensores comprovadamente read-only podem ser executados" in agent
    assert "consuma somente o receipt do executor autorizado no mesmo snapshot" in agent
    assert "Pode descobrir um problema novo fora da cobertura" in agent
    assert "preserve o relatório, o snapshot, a proveniência e as evidências do Tier 1" in agent
    skill = (REPO_ROOT / ".github/skills/repository-hygiene-patterns/SKILL.md").read_text(encoding="utf-8")
    assert "Consuma receipts do executor" in skill
    for term in ("licenciamento", "segurança de versionamento", "higiene de segredos",
                 "lockfiles", "qualidade de CI/CD", "maturidade por categoria"):
        assert term in skill


def test_routing_graph_preserves_reviewers_and_business_rule_responsibilities():
    graph = yaml.safe_load((REPO_ROOT / ".github/agents/routing-graph.yaml").read_text(encoding="utf-8"))
    reviewers = next(block for block in graph["documentacao_workflows"]["blocos"] if block["id"] == "revisores-r064")
    reviewer_rows = yaml.safe_dump(reviewers)
    assert "@developer" in reviewer_rows
    assert "@test-engineer" in reviewer_rows
    assert all(slug not in reviewer_rows for slug in ("@java-developer", "@java-test-engineer", "@qa-automation"))

    workflows = {workflow["id"]: workflow for workflow in graph["workflows"]}
    refactor = {stage["nome"]: stage for stage in workflows["WORKFLOW-REFACTORING"]["estados"]}
    assert refactor["ground_truth_rules_extraction"]["agent"] == "docs-engineer | arch-advisor"
    validate = refactor["ground_truth_validation_and_review"]
    assert validate["agent"] == "docs-engineer"
    assert validate["co_agentes"] == ["code-review"]
    templates = json.loads((REPO_ROOT / ".github/agents/workflows/pipeline-templates.json").read_text(encoding="utf-8"))
    stages = templates["workflows"]["WORKFLOW-REFACTORING"]["stages"]
    assert ("@docs-engineer", "business_rules:extract") in {(stage["agent"], stage["agent_mode"]) for stage in stages}
    assert ("@code-review", "business_rules:validate") in {(stage["agent"], stage["agent_mode"]) for stage in stages}
    assert refactor["incremental_batch_execution"]["requires_plan"] is True
    assert "decide_escopo_readonly) -> developer por nó" in validate["circuit_breaker"]

    migration = workflows["WORKFLOW-FRAMEWORK-MIGRATION"]
    dual_verification = migration["estados"][4]
    assert dual_verification["gate"].startswith("dual_verification_gate")
    assert "arch-advisor com contexto de origem (modo business_rules:analyze)" in dual_verification["co_agentes"]
    assert "code-review (modo business_rules:validate)" in dual_verification["co_agentes"]

def test_repo_entrypoints_are_derived_from_tracked_launch_sources(tmp_path) -> None:
    from tools.governance_sync.sync_docs_counts_and_mermaid import _repo_entrypoints

    sources = {
        "sample/__main__.py": "",
        "pyproject.toml": '[project.scripts]\ncli = "sample.cli:main"\n',
        "web/package.json": '{"bin":{"tool":"./cli.js"},"scripts":{"start":"node cli.js"}}',
        "web/Dockerfile": (
            'FROM node\nHEALTHCHECK --interval=30s ' + '\\' + '\n'
            '    CMD ["node", "health.js"]\nCMD ["node", ' + '\\' + '\n'
            '    "cli.js"]\n'
        ),
    }
    for name, content in sources.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    (tmp_path / "Dockerfile").write_text("CMD ignored", encoding="utf-8")

    assert _repo_entrypoints(tmp_path, [*reversed(sources), "missing/__main__.py"]) == [
        ("pyproject.toml", "scripts", "cli → sample.cli:main"),
        ("sample/__main__.py", "Módulo Python", "python -m sample"),
        ("web/Dockerfile", "CMD", '["node", "cli.js"]'),
        ("web/package.json", "bin Node.js", "tool → ./cli.js"),
        ("web/package.json", "script de início Node.js", "node cli.js"),
    ]
