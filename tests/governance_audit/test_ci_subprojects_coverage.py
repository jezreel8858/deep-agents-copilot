from pathlib import Path

import yaml


_ROOT = Path(__file__).resolve().parents[2] / ".github" / "workflows"
_PLATFORMS = {"ubuntu-latest", "windows-latest"}


def _workflow(name):
    return yaml.safe_load((_ROOT / name).read_text(encoding="utf-8"))


def _commands(job):
    return "\n".join(step.get("run", "") for step in job["steps"])


def _platforms(job):
    assert job["runs-on"] == "${{ matrix.os }}"
    matrix = job["strategy"]["matrix"]
    if "include" in matrix:
        return {entry["os"] for entry in matrix["include"]}
    return set(matrix["os"])


def _assert_gate_tracks_jobs(workflow, *required_jobs):
    assert {"push", "pull_request"} <= workflow.get("on", workflow.get(True)).keys()
    jobs = workflow["jobs"]
    assert {"scope", *required_jobs} <= set(jobs["gate"]["needs"])
    for name in required_jobs:
        assert jobs[name]["needs"] == "scope"
        assert f"needs.scope.outputs.{name} == 'true'" in jobs[name]["if"]


def test_subproject_workflow_preserves_checks_and_covers_both_os():
    workflow = _workflow("ci-subprojects.yml")
    _assert_gate_tracks_jobs(workflow, "web", "gateway", "runner")
    jobs = workflow["jobs"]
    assert all(_platforms(jobs[name]) == _PLATFORMS for name in ("web", "gateway", "runner"))

    web_commands = _commands(jobs["web"]).splitlines()
    assert "npm ci" in web_commands
    for script in ("lint", "type-check", "test", "build"):
        assert f"npm run {script}" in web_commands
    assert "deploy/local-chat-gateway/tests" in _commands(jobs["gateway"])

    runner = jobs["runner"]
    commands = _commands(runner)
    for suite in (
        "tests/evals tests/otel_langfuse", "tests/codegraph_visualizer", "tests/context_insight_visualizer",
    ):
        assert any("pytest" in cmd and suite in cmd for cmd in commands.splitlines())
    assert any(
        step.get("working-directory") == "tools/headless-governance-runner"
        and "pytest" in step.get("run", "")
        for step in runner["steps"]
    )
    assert "tests.evals.evolution_pair_eval" in commands


def test_canonical_governance_suites_are_run_in_windows_and_ubuntu():
    workflow = _workflow("routing-quality-gate.yml")
    _assert_gate_tracks_jobs(workflow, "routing", "models", "workflows")
    routing = workflow["jobs"]["routing"]
    assert _platforms(routing) == _PLATFORMS
    suites = ("tests/routing_gate", "tests/governance_audit", "tests/operational_flow")
    assert any(
        "pytest" in step.get("run", "") and not step.get("if")
        and all(suite in step["run"] for suite in suites)
        and '-m "slow or not slow"' in step["run"]
        for step in routing["steps"]
    )
