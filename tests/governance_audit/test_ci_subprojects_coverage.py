from pathlib import Path

import yaml

_ROOT = Path(__file__).resolve().parents[2] / ".github" / "workflows"


def _workflow(name):
    return yaml.safe_load((_ROOT / name).read_text(encoding="utf-8"))


def _commands(job):
    return "\n".join(step.get("run", "") for step in job["steps"])


def test_subproject_workflow_preserves_checks_and_covers_both_os():
    workflow = _workflow("ci-subprojects.yml")
    jobs = workflow["jobs"]
    web = jobs["web-lint-build"]
    gateway = jobs["gateway-tests"]
    assert web["name"] == "apps/web · lint & build"
    assert gateway["name"] == "local-chat-gateway · pytest"
    assert {job["runs-on"] for job in jobs.values()} >= {"ubuntu-latest", "windows-latest"}
    for job in (web, jobs["windows-subprojects"]):
        commands = _commands(job)
        for script in ("lint", "type-check", "test", "build"):
            assert f"npm run {script}" in commands
    assert "deploy/local-chat-gateway/tests" in _commands(gateway)
    for job in (jobs["runner-tests"], jobs["windows-subprojects"]):
        assert "tests/evals tests/otel_langfuse" in _commands(job)
        for suite in ("tests/codegraph_visualizer", "tests/context_insight_visualizer"):
            assert any(step.get("run", "").endswith(suite) for step in job["steps"])
        assert any(step.get("working-directory") == "tools/headless-governance-runner"
                   and "pytest" in step.get("run", "") for step in job["steps"])
    assert "evolution_pair_eval" in _commands(jobs["runner-tests"])
    triggers = workflow["on"] if "on" in workflow else workflow[True]
    for trigger in ("push", "pull_request"):
        assert "tests/evals/**" in triggers[trigger]["paths"]
        assert "tools/headless-governance-runner/**" in triggers[trigger]["paths"]


def test_canonical_governance_suites_are_run_in_windows_and_ubuntu():
    jobs = _workflow("routing-quality-gate.yml")["jobs"]
    for os_name in ("ubuntu-latest", "windows-latest"):
        assert any(
            job["runs-on"] == os_name
            and all(suite in _commands(job) for suite in (
                "tests/routing_gate", "tests/governance_audit", "tests/operational_flow",
            ))
            for job in jobs.values()
        )
