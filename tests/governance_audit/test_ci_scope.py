"""Coverage for the changed-file decisions used by GitHub Actions."""
import subprocess

import pytest

from tools.ci import resolve_scope


@pytest.mark.parametrize(
    ("paths", "expected"),
    [
        (["apps/web/package-lock.json"], {"web"}),
        (["tools/otel-langfuse/telemetry.py"], {"routing", "runner"}),
        (["deploy/local-chat-gateway/pyproject.toml"], {"routing", "gateway", "runner"}),
        (["tools/headless-governance-runner/pyproject.toml"], {"routing", "gateway", "runner"}),
        (["tools/hooks/validate_step_receipt.js"], {"routing", "runner"}),
        ([".github/agents/routing-graph.yaml"], {"routing", "runner"}),
        ([".a2a/agentcards/agentcards.index.json", "AGENTS.md"], {"routing"}),
        (["model-profiles.local.yaml.example"], {"routing", "models"}),
        (["tests/model_allowlist/test_parse.py"], {"routing", "models"}),
        (["tests/requirements.txt"], {"routing", "models", "gateway", "runner"}),
        ([".github/workflows/routing-quality-gate.yml"], {"routing", "models", "workflows"}),
        ([".github/workflows/ci-subprojects.yml"], {"workflows", "web", "gateway", "runner"}),
        ([".github/workflows/governance-agent-audit.yml"], {"routing", "workflows", "runner"}),
        ([".github/workflows/model-allowlist-refresh.yml"], {"routing", "workflows", "models"}),
        (["docs/guides/github-actions.md"], set()),
        (["docs/plans/implementation/plan.md"], {"routing"}),
        (["pytest.ini", "apps/web/package.json"], {"routing", "models", "web", "gateway", "runner"}),
        (["apps/web/package.json"], {"web", "routing"}),
        (["apps/web/config/schema.schema.json"], {"web", "routing"}),
        ([".github/instructions/stack.instructions.md"], {"routing"}),
        ([".github/schemas/shared.schema.json"], {"routing", "runner"}),
        (["docs/repo-map.md"], {"routing"}),
        (["unclassified-config"], resolve_scope.JOBS),
    ],
)
def test_scope_covers_workflow_dependencies(paths, expected):
    assert resolve_scope.classify(paths) == expected


def test_git_diff_includes_deleted_paths_and_both_sides_of_renames():
    paths = resolve_scope.diff_paths(b"R100\0tools/old.py\0apps/web/new name.ts\0D\0pytest.ini\0")
    assert paths == ["tools/old.py", "apps/web/new name.ts", "pytest.ini"]
    assert resolve_scope.classify(paths) == resolve_scope.JOBS - {"workflows"}


def test_large_diff_includes_a_relevant_file_at_the_end():
    raw = b"M\0docs/guides/github-actions.md\0" * 3500 + b"M\0apps/web/package.json\0"
    assert resolve_scope.classify(resolve_scope.diff_paths(raw)) == {"web", "routing"}


@pytest.mark.parametrize("event_name,separator", [("pull_request", "..."), ("push", "..")])
def test_git_diff_uses_the_event_revisions(monkeypatch, event_name, separator):
    base, head = "1" * 40, "2" * 40
    event = {"before": base, "after": head, "pull_request": {"base": {"sha": base}, "head": {"sha": head}}}

    def fake_run(args, **kwargs):
        assert args[-2:] == [base + separator + head, "--"]
        assert kwargs["check"] is True
        return subprocess.CompletedProcess(args, 0, stdout=b"M\0apps/web/package.json\0")

    monkeypatch.setattr(resolve_scope.subprocess, "run", fake_run)
    assert resolve_scope.resolve(event_name, event) == ({"web", "routing"}, "git_diff")


@pytest.mark.parametrize("raw", [b"R100\0only-one-path\0", b"invalid\0file\0"])
def test_invalid_git_output_is_rejected(raw):
    with pytest.raises(ValueError):
        resolve_scope.diff_paths(raw)


def test_unknown_history_and_missing_base_select_the_full_suite(monkeypatch):
    def missing_git_objects(*args, **kwargs):
        raise subprocess.CalledProcessError(128, args[0])

    monkeypatch.setattr(resolve_scope.subprocess, "run", missing_git_objects)
    for event in ({"before": "1" * 40, "after": "2" * 40}, {"before": "0" * 40, "after": "2" * 40}, {}):
        assert resolve_scope.resolve("push", event) == (resolve_scope.JOBS, "full_fallback")


@pytest.mark.parametrize("raw, expected", [
    (b"A\0apps/web/package.json\0", {"web", "routing"}),
    (b"D\0.github/schemas/shared.schema.json\0", {"routing", "runner"}),
    (b"R100\0apps/web/package.json\0docs/reference/example.md\0", {"web", "routing"}),
    (b"M\0docs/repo-map.md\0", {"routing"}),
    (b"M\0apps/web/package-lock.json\0", {"web"}),
])
def test_documentation_dependency_scope_preserves_job_boundaries(raw, expected):
    assert resolve_scope.classify(resolve_scope.diff_paths(raw)) == expected
