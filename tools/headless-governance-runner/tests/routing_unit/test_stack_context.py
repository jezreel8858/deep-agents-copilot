from pathlib import Path

import pytest

from governance_runner.routing.stack_context import StackContextError, resolve_stack_context

GITHUB = Path(__file__).resolve().parents[4] / ".github"


@pytest.mark.parametrize("stack", [
    "angular", "react", "python", "spring-boot", "spring-reactive", "ejb", "struts", "database",
])
@pytest.mark.parametrize("role", ["arch-advisor", "developer", "test-engineer"])
def test_resolve_registered_stacks(tmp_path, stack, role):
    context = resolve_stack_context(GITHUB, tmp_path, tmp_path, role, project="fixture", declared_stack=stack)
    assert context is not None
    assert (context.stack, context.role, context.project) == (stack, role, "fixture")
    assert context.test_order == ("test-last" if stack in {"angular", "react"} else "test-first")
    assert context.skills and all(path.is_file() for path in context.skills)
    assert context.manifest.name == f"{stack}.yaml"


def test_resolve_mixed_repository_by_module(tmp_path):
    api = tmp_path / "api"
    ui = tmp_path / "ui"
    api.mkdir()
    ui.mkdir()
    (api / "pyproject.toml").touch()
    (ui / "package.json").write_text('{"dependencies":{"react":"1"}}', encoding="utf-8")
    assert resolve_stack_context(GITHUB, tmp_path, api, "developer", project="mixed").stack == "python"
    assert resolve_stack_context(GITHUB, tmp_path, ui, "test-engineer", project="mixed").stack == "react"
    assert resolve_stack_context(GITHUB, tmp_path, tmp_path, "developer", project="mixed") is None
    (ui / "angular.json").touch()
    with pytest.raises(StackContextError, match="ambiguous_module_stack"):
        resolve_stack_context(GITHUB, tmp_path, ui, "developer", project="mixed")
    assert resolve_stack_context(
        GITHUB, tmp_path, ui, "developer", project="mixed", declared_stack="react"
    ).stack == "react"


def test_unknown_stack_and_outside_module_are_rejected(tmp_path):
    with pytest.raises(StackContextError, match="unknown_stack"):
        resolve_stack_context(GITHUB, tmp_path, tmp_path, "developer", project="fixture", declared_stack="unlisted")
    with pytest.raises(StackContextError, match="path_outside_context_root"):
        resolve_stack_context(GITHUB, tmp_path, tmp_path.parent, "developer", project="fixture")


def test_required_tools_and_missing_skill(tmp_path):
    manifests = tmp_path / "instructions/stack-contexts"
    manifests.mkdir(parents=True)
    manifest = manifests / "fixture.yaml"
    manifest.write_text(
        "stack: fixture\nskills: {developer: [missing]}\nrequired_tools: {developer: [context-mode]}\n",
        encoding="utf-8",
    )
    with pytest.raises(StackContextError, match="missing_context_reference"):
        resolve_stack_context(tmp_path, tmp_path, tmp_path, "developer", project="fixture", declared_stack="fixture")
    manifest.write_text(
        "stack: fixture\nskills: {developer: []}\nrequired_tools: {developer: [context-mode]}\n",
        encoding="utf-8",
    )
    result = resolve_stack_context(
        tmp_path, tmp_path, tmp_path, "developer", project="fixture", declared_stack="fixture", available_tools=(),
    )
    assert result.unavailable_tools == ("context-mode",)


def test_rejects_a_circular_reference_list(tmp_path):
    manifest = tmp_path / "instructions/stack-contexts/fixture.yaml"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        "stack: fixture\nskills: {developer: &recursive [*recursive]}\n", encoding="utf-8"
    )
    with pytest.raises(StackContextError, match="invalid_context_reference"):
        resolve_stack_context(
            tmp_path, tmp_path, tmp_path, "developer", project="fixture", declared_stack="fixture"
        )
