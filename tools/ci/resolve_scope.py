"""Resolve which CI jobs are affected by the GitHub event's file changes."""
from __future__ import annotations

import json
import os
import re
import subprocess
from collections.abc import Iterable, Mapping
from pathlib import Path

JOBS = frozenset({"routing", "models", "workflows", "web", "gateway", "runner"})
PYTHON_JOBS = frozenset({"routing", "models", "gateway", "runner"})
SUBPROJECTS = frozenset({"web", "gateway", "runner"})
SHARED_PYTHON = {"pytest.ini", "pyproject.toml", "uv.lock", "tests/requirements.txt", "conftest.py", "tests/conftest.py"}
ROUTING_INPUTS = {"AGENTS.md", "CLAUDE.md", "README.md", "CONTRIBUTING.md", ".github/copilot-instructions.md"}
MODEL_INPUTS = {
    "model-allowlist.yaml", "model-capabilities.yaml",
    "model-profiles.yaml", "model-profiles.local.yaml.example",
}
INDEPENDENT_DOCS = {"docs/guides/github-actions.md"}
COMMIT_SHA = re.compile(r"[0-9a-f]{40}")


def classify(paths: Iterable[str]) -> set[str]:
    affected: set[str] = set()
    for path in paths:
        if path in INDEPENDENT_DOCS:
            continue
        if path in SHARED_PYTHON:
            affected.update(PYTHON_JOBS)
        elif path in MODEL_INPUTS or path.startswith(
            ("tools/model_allowlist/", "tools/model_profiles/", "tests/model_allowlist/", "tests/model_profiles/")
        ):
            affected.update({"routing", "models"})
        elif path == ".github/workflows/ci-subprojects.yml":
            affected.update(SUBPROJECTS | {"workflows"})
        elif path == ".github/workflows/routing-quality-gate.yml":
            affected.update({"routing", "models", "workflows"})
        elif path.startswith(".github/workflows/") or path == ".github/dependabot.yml":
            affected.update({"routing", "workflows"})
            if path == ".github/workflows/model-allowlist-refresh.yml":
                affected.add("models")
            if path == ".github/workflows/governance-agent-audit.yml":
                affected.add("runner")
        elif path.startswith("tools/ci/") or path == "tests/governance_audit/test_ci_scope.py":
            affected.update(JOBS)
        elif path.startswith("apps/web/"):
            affected.add("web")
            if Path(path).name in {"package.json", "pyproject.toml"} or path.endswith(
                (".schema.json", ".prompt.md")
            ):
                affected.add("routing")
        elif path.startswith(("deploy/local-chat-gateway/", "tools/headless-governance-runner/")):
            affected.update({"routing", "gateway", "runner"})
        elif path.startswith(
            (
                "tests/evals/", "tests/otel_langfuse/", "tools/otel-langfuse/",
                "tests/codegraph_visualizer/", "tests/context_insight_visualizer/",
                "tools/codegraph-visualizer/", "tools/context-insight-visualizer/",
                "tools/bootstrap/", "tests/bootstrap/", ".github/schemas/",
                ".github/agents/evals/", "tools/hooks/",
            )
        ) or path in {".github/agents/routing-graph.yaml", "tools/audit_log_query.py"}:
            affected.update({"routing", "runner"})
        elif path in ROUTING_INPUTS or path.startswith(
            (".a2a/", ".github/agents/", ".github/prompts/", ".github/skills/", "docs/", "tools/",
             ".github/instructions/", ".github/schemas/",
             "tests/routing_gate/", "tests/governance_audit/", "tests/operational_flow/")
        ):
            affected.add("routing")
        else:
            affected.update(JOBS)
    return affected


def diff_paths(raw: bytes) -> list[str]:
    fields = iter(raw.decode("utf-8", errors="surrogateescape").rstrip("\0").split("\0"))
    paths = []
    for status in fields:
        if not status and not raw:
            break
        if not re.fullmatch(r"[ACDMRTUXB][0-9]*", status):
            raise ValueError("unexpected git diff status")
        for _ in range(2 if status.startswith(("R", "C")) else 1):
            path = next(fields, "")
            if not path:
                raise ValueError("missing git diff path")
            paths.append(path)
    return paths


def event_revisions(event_name: str, event: Mapping) -> tuple[str, str, str]:
    if event_name == "pull_request":
        pr = event["pull_request"]
        return pr["base"]["sha"], pr["head"]["sha"], "..."
    if event_name == "push":
        return event["before"], event["after"], ".."
    raise ValueError("event has no comparable revisions")


def resolve(event_name: str, event: Mapping) -> tuple[set[str], str]:
    try:
        base, head, separator = event_revisions(event_name, event)
        if not all(isinstance(ref, str) and COMMIT_SHA.fullmatch(ref) and int(ref, 16) for ref in (base, head)):
            raise ValueError("missing or invalid commit SHA")
        diff = subprocess.run(
            ["git", "diff", "--name-status", "-z", "--find-renames", f"{base}{separator}{head}", "--"],
            check=True, capture_output=True, timeout=45,
        )
        return classify(diff_paths(diff.stdout)), "git_diff"
    except (KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError):
        return set(JOBS), "full_fallback"


def main() -> None:
    try:
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
        selected, reason = resolve(os.environ["GITHUB_EVENT_NAME"], event)
    except (KeyError, OSError, ValueError):
        selected, reason = set(JOBS), "full_fallback"

    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        for job in sorted(JOBS):
            print(f"{job}={'true' if job in selected else 'false'}", file=output)

    summary = f"CI scope ({reason}): {', '.join(sorted(selected)) or 'no applicable checks'}"
    print(summary)
    if summary_path := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(summary_path).open("a", encoding="utf-8") as output:
            print(summary, file=output)


if __name__ == "__main__":
    main()
