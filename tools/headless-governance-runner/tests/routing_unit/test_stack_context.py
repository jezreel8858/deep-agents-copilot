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

@pytest.mark.parametrize("mode,phase,reason", [
    ("unknown-mode", "entrada", "unknown_agent_mode"),
    ("business_rules:analyze", "autoria", "unknown_skill_phase"),
    (None, "absent-phase", "unknown_skill_phase"),
])
def test_mode_and_phase_validate_even_without_stack(tmp_path, mode, phase, reason):
    with pytest.raises(StackContextError, match=reason):
        resolve_stack_context(GITHUB, tmp_path, tmp_path, "arch-advisor", project="fixture", mode=mode, phase=phase)


@pytest.mark.parametrize("mode", [None, "default", "business_rules:analyze", "test_strategy"])
def test_catalog_mode_controls_explicit_delivery(tmp_path, mode):
    (tmp_path / "package.json").write_text('{"dependencies":{"react":"^19"}}', encoding="utf-8")
    context = resolve_stack_context(GITHUB, tmp_path, tmp_path, "arch-advisor", project="fixture", mode=mode, phase="parecer")
    artifacts = context.operation_artifacts(GITHUB)
    assert context.mode == (mode or "default")
    assert any("react-frontend-patterns" in row["path"] for row in artifacts["contextual_skill_artifacts"])
    assert len(artifacts["adapter_artifacts"]) == 1
    assert all("figma" not in row["path"] for rows in artifacts.values() for row in rows)
    if mode == "test_strategy":
        assert any("test-engineering-patterns" in item["path"] for item in artifacts["required_skill_artifacts"])


def test_missing_active_context_fails_but_missing_discoverable_skill_does_not(tmp_path):
    import shutil

    github = tmp_path / "policy" / ".github"
    shutil.copytree(GITHUB / "agents", github / "agents")
    shutil.copytree(GITHUB / "instructions", github / "instructions")
    for name in ("react-frontend-patterns", "software-engineering-patterns"):
        shutil.copytree(GITHUB / "skills" / name, github / "skills" / name)
    project = tmp_path / "project"
    project.mkdir()
    (project / "package.json").write_text('{"dependencies":{"react":"^19"}}', encoding="utf-8")
    resolve = lambda: resolve_stack_context(github, project, project, "developer", project="fixture", phase="autoria")
    assert resolve().operation_artifacts(github)["contextual_skill_artifacts"]
    (github / "skills/react-frontend-patterns/SKILL.md").unlink()
    with pytest.raises(StackContextError, match="missing_context_reference"):
        resolve()


def test_workspace_lock_conflict_distinguishes_resolved_and_installed_versions(tmp_path):
    import json

    module = tmp_path / "apps" / "ui"
    module.mkdir(parents=True)
    (module / "package.json").write_text('{"dependencies":{"react":"^19"}}', encoding="utf-8")
    (tmp_path / "package.json").write_text('{"workspaces":["apps/*"]}', encoding="utf-8")
    (tmp_path / "package-lock.json").write_text(json.dumps({"packages": {"node_modules/react": {"version": "19.1.0"}}}), encoding="utf-8")
    installed = tmp_path / "node_modules" / "react"
    installed.mkdir(parents=True)
    (installed / "package.json").write_text('{"version":"19.2.0"}', encoding="utf-8")
    context = resolve_stack_context(GITHUB, tmp_path, module, "developer", project="fixture", phase="autoria")
    assert context.versions["locked_version"] == "19.1.0"
    assert context.versions["framework_version"] == "19.2.0"
    assert context.versions["version_status"] == "installed_lock_conflict"
    assert "package-lock.json" in context.handoff(GITHUB, tmp_path)["evidence_refs"]


def test_database_config_yields_dialect_only(tmp_path):
    sentinel = "synthetic-secret-not-for-dispatch"
    (tmp_path / "flyway.toml").write_text(f'url = "jdbc:postgresql://user:{sentinel}@localhost/db"\n', encoding="utf-8")
    context = resolve_stack_context(GITHUB, tmp_path, tmp_path, "developer", project="fixture", phase="autoria")
    handoff = context.handoff(GITHUB, tmp_path)
    assert handoff["versions"]["database_dialect"] == "postgresql"
    assert handoff["versions"]["migration_tool"] == "flyway"
    assert sentinel not in str(handoff)

def test_gradle_literal_and_lock_are_distinct(tmp_path):
    (tmp_path / "build.gradle.kts").write_text(
        'plugins {\n    id("org.springframework.boot") version "3.4.0"\n}\n'
        'dependencies {\n    implementation("org.springframework.boot:spring-boot-starter-webflux")\n'
        '    testImplementation("org.junit.jupiter:junit-jupiter:5.10.0")\n}\n', encoding="utf-8",
    )
    (tmp_path / "gradle.lockfile").write_text(
        "org.springframework.boot:spring-boot-starter-webflux:3.4.2=runtimeClasspath\n", encoding="utf-8",
    )
    context = resolve_stack_context(GITHUB, tmp_path, tmp_path, "developer", project="fixture", phase="autoria")
    assert context.stack == "spring-reactive"
    assert context.versions["declared_version"] == "3.4.0"
    assert context.versions["locked_version"] == "3.4.2"
    assert context.framework_version is None
    assert context.test_runner == "gradle-test"


def test_maven_inheritance_does_not_invent_installed_version(tmp_path):
    (tmp_path / "pom.xml").write_text(
        "<project><artifactId>parent</artifactId><properties><java.version>21</java.version>"
        "<struts.version>7.0.1</struts.version></properties></project>", encoding="utf-8",
    )
    module = tmp_path / "web"
    module.mkdir()
    (module / "pom.xml").write_text(
        "<project><parent><artifactId>parent</artifactId></parent><dependencies><dependency>"
        "<artifactId>struts2-core</artifactId><version>${struts.version}</version>"
        "</dependency></dependencies></project>", encoding="utf-8",
    )
    context = resolve_stack_context(GITHUB, tmp_path, module, "arch-advisor", project="fixture", phase="parecer")
    assert context.stack == "struts"
    assert context.declared_version == "7.0.1"
    assert context.versions["language_requirement"] == "21"
    assert context.framework_version is None


def test_attested_skill_delivery_changes_with_module_or_phase(tmp_path):
    modules = (tmp_path / "a", tmp_path / "b")
    for module in modules:
        module.mkdir()
        (module / "package.json").write_text('{"dependencies":{"react":"^19"}}', encoding="utf-8")
    deliveries = []
    for module, phase in [(modules[0], "autoria"), (modules[1], "autoria"), (modules[0], "entrada")]:
        context = resolve_stack_context(GITHUB, tmp_path, module, "developer", project="fixture", phase=phase)
        deliveries.append(context.delivery(GITHUB, tmp_path, trace="trace", step_id="step"))
    assert len({row["technical_context_digest"] for row in deliveries}) == 3
    with pytest.raises(StackContextError, match="required_skill_budget_exceeded"):
        context.operation_artifacts(GITHUB, budget=1)

def test_pnpm_workspace_uses_only_lockfile_importer_for_bound_module(tmp_path):
    module = tmp_path / "packages" / "ui"
    module.mkdir(parents=True)
    (module / "package.json").write_text('{"dependencies":{"react":"^19"}}', encoding="utf-8")
    (tmp_path / "pnpm-workspace.yaml").write_text("packages: ['packages/*']\n", encoding="utf-8")
    (tmp_path / "pnpm-lock.yaml").write_text(
        "importers:\n  packages/ui:\n    dependencies:\n      react: {version: 19.0.0(peer@1)}\n"
        "  packages/other:\n    dependencies:\n      react: {version: 18.0.0}\n", encoding="utf-8",
    )
    context = resolve_stack_context(GITHUB, tmp_path, module, "developer", project="fixture", phase="autoria")
    assert context.versions["locked_version"] == "19.0.0"
    assert context.framework_version is None

def test_required_phases_are_derived_from_operation_without_loading_every_phase():
    from governance_runner.routing.graph_policy import technical_stage_requirement

    scope = {"kind": "local", "project": "api", "target_files": ["a.py", "b.py"]}
    stage = {"mutates": True}
    developer = technical_stage_requirement(
        stage, scope, "WORKFLOW-FEATURE-DEVELOPMENT", "@developer", "default", tools=("run_in_terminal",),
    )
    assert developer["phases"] == ["seguranca", "autoria", "gate_plano", "lote", "terminal", "resultado"]
    assert "terminal" not in technical_stage_requirement(
        stage, scope, "WORKFLOW-FEATURE-DEVELOPMENT", "@developer", "default", tools=("context-mode/ctx_search",),
    )["phases"]
    technical = technical_stage_requirement(
        {}, scope, "WORKFLOW-TECHNICAL-ANALYSIS", "@arch-advisor", "solution", tools=("context-mode/ctx_batch",),
    )
    assert technical["phases"] == ["seguranca", "parecer", "resultado"]
    validation = technical_stage_requirement(
        {"step_id": "validacao_green"}, scope, "WORKFLOW-BUG-FIX", "@test-engineer", "default",
        tools=("context-mode/ctx_execute",),
    )
    assert "terminal" in validation["phases"] and "gate_plano" not in validation["phases"]
    assert technical_stage_requirement({}, {**scope, "kind": "documentary", "target_files": ["README.md"]}, "WORKFLOW-TECHNICAL-ANALYSIS", "@arch-advisor", "solution") is None
    assert technical_stage_requirement({}, {**scope, "kind": "documentary"}, "WORKFLOW-TECHNICAL-ANALYSIS", "@arch-advisor", "solution") is not None


def test_missing_skill_of_active_phase_blocks_delivery(tmp_path):
    from shutil import copytree

    github = tmp_path / "governance" / ".github"
    for folder in ("agents", "instructions", "skills"):
        copytree(GITHUB / folder, github / folder)
    project = tmp_path / "project"
    project.mkdir()
    (project / "pyproject.toml").touch()
    (github / "skills/terminal-governance/SKILL.md").unlink()
    context = resolve_stack_context(github, project, project, "developer", project="api", phase="autoria")
    assert context.delivery(github, project, trace="t", step_id="s", phases=("resultado",))
    with pytest.raises(StackContextError, match="missing_context_reference"):
        context.delivery(github, project, trace="t", step_id="s", phases=("terminal", "resultado"))

def test_authorized_module_must_exist_instead_of_falling_back_to_project_root(tmp_path):
    from governance_runner.routing.stack_context import scoped_dispatch_context

    (tmp_path / "pyproject.toml").touch()
    scope = {"source": "binding", "project": "api", "target_modules": ["missing"]}
    dispatch = {"trace": "t", "step_id": "s", "agent_modes": {"@arch-advisor": "default"}}
    with pytest.raises(StackContextError, match="technical_module_unbound"):
        scoped_dispatch_context(GITHUB, tmp_path, scope, dispatch, "arch-advisor")

@pytest.mark.parametrize("filename", ["app.component.html", "app.css", "app.scss", "app.sass", "app.less"])
def test_bound_frontend_visual_changes_require_the_actual_module_context(tmp_path, filename):
    from governance_runner.routing.graph_policy import technical_stage_requirement
    from governance_runner.routing.stack_context import scoped_dispatch_context

    scope = {"kind": "cosmetic", "source": "binding", "project": "ui",
             "target_files": [f"src/app/{filename}"]}
    stage = {"mutates": False}
    workflow = "WORKFLOW-UI-LAYOUT"
    req = technical_stage_requirement(stage, scope, workflow, "@arch-advisor", "solution")
    assert req["target_files"] == scope["target_files"]
    assert technical_stage_requirement(stage, scope, "WORKFLOW-FEATURE-DEVELOPMENT", "@arch-advisor", "solution")
    (tmp_path / "angular.json").write_text("{}", encoding="utf-8")
    (tmp_path / "src/app").mkdir(parents=True)
    (tmp_path / scope["target_files"][0]).touch()
    delivery = scoped_dispatch_context(GITHUB, tmp_path, scope, {
        "step_id": "plano_ui", "trace": "fixture", "agent_modes": {"@arch-advisor": "solution"},
        "technical_context": {"@arch-advisor": req},
    }, "arch-advisor", phase="parecer")
    assert delivery["context"]["stack"] == "angular"
    assert any("angular-v21-frontend.instructions.md" in item["path"]
               for item in delivery["content"]["adapter_artifacts"])


@pytest.mark.parametrize("file", ["docs/guide.html", "docs/styles.css", "handbook.less"])
def test_documentary_assets_do_not_imply_frontend_implementation(file):
    from governance_runner.routing.graph_policy import technical_stage_requirement

    scope = {"kind": "documentary", "source": "binding", "project": "site", "target_files": [file]}
    assert technical_stage_requirement({}, scope, "WORKFLOW-UI-LAYOUT", "@arch-advisor", "solution") is None
    ambiguous = {**scope, "kind": "local", "source": "declared"}
    assert technical_stage_requirement({}, ambiguous, "WORKFLOW-TECHNICAL-ANALYSIS", "@arch-advisor", "solution") is None
