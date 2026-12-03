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

def test_context_distinguishes_installed_dependency_from_manifest(tmp_path):
    installed = tmp_path / "node_modules" / "react"
    installed.mkdir(parents=True)
    (installed / "package.json").write_text('{"version":"19.1.1"}', encoding="utf-8")
    (tmp_path / "package.json").write_text(
        '{"dependencies":{"react":"^19"},"scripts":{"test":"vitest run"}}', encoding="utf-8",
    )
    context = resolve_stack_context(GITHUB, tmp_path, tmp_path, "developer", project="fixture", phase="autoria")
    assert context.framework_version == "19.1.1"
    assert context.declared_version == "^19"
    assert context.test_runner == "vitest"
    assert {path.parent.name for path in context.required_skills} == {"software-engineering-patterns"}
    with pytest.raises(StackContextError, match="binding_stack_conflict"):
        resolve_stack_context(GITHUB, tmp_path, tmp_path, "developer", project="fixture", declared_stack="angular")


def test_synthetic_stack_can_register_a_marker_without_changing_roles(tmp_path):
    github = tmp_path / ".github"
    manifests = github / "instructions" / "stack-contexts"
    manifests.mkdir(parents=True)
    (manifests / "synthetic.yaml").write_text(
        "stack: synthetic\ndetection_files: [synthetic.toml]\nskills: {developer: []}\n", encoding="utf-8",
    )
    project = tmp_path / "example"
    project.mkdir()
    (project / "synthetic.toml").touch()
    context = resolve_stack_context(github, project, project, "developer", project="fixture")
    assert context.stack == "synthetic"
    assert context.test_runner is None
    assert resolve_stack_context(github, project, project, "other-role", project="fixture") is None
