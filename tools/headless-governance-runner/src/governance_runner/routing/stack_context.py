"""Resolve technical context from a registered module and trusted manifests."""
from __future__ import annotations

import argparse
import hashlib
import json
import tomllib
import re
import sys
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path

import yaml

MAX_REQUIRED_BYTES = 24_000
DELIVERY_ROLES = frozenset({"arch-advisor", "developer", "test-engineer"})
_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class StackContextError(ValueError):
    """The module or its declared context could not be resolved safely."""


@dataclass(frozen=True)
class StackContext:
    project: str
    module: Path
    stack: str
    role: str
    test_order: str
    manifest: Path
    skills: tuple[Path, ...]
    adapters: tuple[Path, ...]
    unavailable_tools: tuple[str, ...] = ()
    required_skills: tuple[Path, ...] = ()
    evidence: tuple[Path, ...] = ()
    framework_version: str | None = None
    declared_version: str | None = None
    test_runner: str | None = None
    phase: str | None = None
    mode: str | None = None

    def handoff(self, github_dir: Path, project_root: Path) -> dict:
        """Context references for the destination. Selected does not imply loaded."""
        github = github_dir.resolve()
        return {
            "project": self.project,
            "module": self.module.relative_to(project_root.resolve()).as_posix(),
            "role": self.role,
            "phase": self.phase,
            "mode": self.mode,
            "stack": self.stack,
            "test_order": self.test_order,
            "manifest": self.manifest.relative_to(github.parent).as_posix(),
            "framework_version": self.framework_version,
            "declared_version": self.declared_version,
            "test_runner": self.test_runner,
            "required_skills": [path.relative_to(github.parent).as_posix() for path in self.required_skills],
            "selected_skills": [path.relative_to(github.parent).as_posix() for path in self.skills],
            "adapters": [path.relative_to(github.parent).as_posix() for path in self.adapters],
            "evidence_refs": [path.relative_to(self.module).as_posix() for path in self.evidence],
            "unavailable_tools": list(self.unavailable_tools),
        }


    def read_required(self, github_dir: Path) -> list[dict[str, str]]:
        """Read this phase's mandatory artifacts, with content identities."""
        root = _skills_root(github_dir.resolve())
        governance_root = github_dir.resolve().parent
        remaining = MAX_REQUIRED_BYTES
        artifacts = []
        for path in self.required_skills:
            source = _contained(path, root)
            with source.open("rb") as content:
                data = content.read(remaining + 1)
            if len(data) > remaining:
                raise StackContextError("required_skill_budget_exceeded")
            remaining -= len(data)
            artifacts.append({
                "path": source.relative_to(governance_root).as_posix(),
                "sha256": hashlib.sha256(data).hexdigest(),
                "content": data.decode("utf-8"),
            })
        return artifacts


def _contained(path: Path, root: Path) -> Path:
    resolved = path.resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise StackContextError("path_outside_context_root")
    return resolved


def _markers(module: Path) -> set[str]:
    stacks = set()
    if any(_contained(module / name, module).is_file() for name in ("pyproject.toml", "requirements.txt", "setup.py")):
        stacks.add("python")
    if _contained(module / "angular.json", module).is_file():
        stacks.add("angular")
    package = _contained(module / "package.json", module)
    pom = _contained(module / "pom.xml", module)
    try:
        if package.is_file():
            data = json.loads(package.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise StackContextError("invalid_module_manifest")
            dependencies = set(data.get("dependencies") or {}) | set(data.get("devDependencies") or {})
            if "react" in dependencies:
                stacks.add("react")
            if "@angular/core" in dependencies:
                stacks.add("angular")
        if pom.is_file():
            contents = pom.read_text(encoding="utf-8")
            if "spring-boot-starter-webflux" in contents:
                stacks.add("spring-reactive")
            elif "spring-boot-" in contents:
                stacks.add("spring-boot")
            if "struts" in contents:
                stacks.add("struts")
            if "<packaging>ejb</packaging>" in contents:
                stacks.add("ejb")
    except (OSError, UnicodeError, ValueError, TypeError) as exc:
        raise StackContextError("invalid_module_manifest") from exc
    if _contained(module / "flyway.toml", module).is_file():
        stacks.add("database")
    return stacks


def _reference_paths(values: object, root: Path, *, skills: bool) -> tuple[Path, ...]:
    if not isinstance(values, list):
        raise StackContextError("invalid_context_references")
    paths = []
    for value in values:
        if not isinstance(value, str):
            raise StackContextError("invalid_context_reference")
        if skills:
            if not _SLUG.fullmatch(value):
                raise StackContextError("invalid_context_reference")
            path = root / value / "SKILL.md"
        else:
            if not value.endswith(".instructions.md") or not _SLUG.fullmatch(value.removesuffix(".instructions.md")):
                raise StackContextError("invalid_context_reference")
            path = root / value
        resolved = _contained(path, root)
        if not resolved.is_file():
            raise StackContextError("missing_context_reference")
        paths.append(resolved)
    return tuple(dict.fromkeys(paths))


def _project_evidence(module: Path, stack: str) -> tuple[str | None, str | None, str | None, tuple[Path, ...]]:
    """Return installed/declared dependency evidence only when observable."""
    evidence: list[Path] = []

    def found(*names: str) -> Path | None:
        for name in names:
            path = _contained(module / name, module)
            if path.is_file():
                evidence.append(path)
                return path
        return None

    installed = declared = runner = None
    package = found("package.json")
    if stack in {"angular", "react"} and package:
        name = {"angular": "@angular/core", "react": "react"}[stack]
        data = json.loads(package.read_text(encoding="utf-8"))
        deps = {**(data.get("dependencies") or {}), **(data.get("devDependencies") or {})}
        declared = deps.get(name)
        installed_package = found(f"node_modules/{name}/package.json")
        if installed_package:
            installed = json.loads(installed_package.read_text(encoding="utf-8")).get("version")
        lock = found("package-lock.json", "npm-shrinkwrap.json", "pnpm-lock.yaml", "yarn.lock")
        if lock and lock.suffix == ".json" and not declared:
            declared = json.loads(lock.read_text(encoding="utf-8")).get("packages", {}).get(f"node_modules/{name}", {}).get("version")
        script = (data.get("scripts") or {}).get("test", "")
        matches = [value for value in ("vitest", "jest", "karma", "playwright") if re.search(rf"(?<![\w-]){value}(?![\w-])", script)]
        runner = matches[0] if len(matches) == 1 else None
    elif stack == "python":
        config = found("pyproject.toml")
        settings = tomllib.loads(config.read_text(encoding="utf-8")) if config else {}
        declared = settings.get("project", {}).get("requires-python")
        if found("pytest.ini") or "pytest" in settings.get("tool", {}):
            runner = "pytest"
    elif stack in {"spring-boot", "spring-reactive", "ejb", "struts"}:
        pom = found("pom.xml")
        if pom:
            xml_text = pom.read_text(encoding="utf-8")
            if "maven-surefire-plugin" in xml_text or "junit-jupiter" in xml_text:
                runner = "maven-surefire"
    elif stack == "database":
        found("flyway.toml", "liquibase.properties", "alembic.ini")
    if not all(
        value is None or (isinstance(value, str) and len(value) <= 100 and re.fullmatch(r"[A-Za-z0-9. +<>=~!^,*_|:-]+", value))
        for value in (installed, declared)
    ):
        raise StackContextError("invalid_module_manifest")
    return installed, declared, runner, tuple(evidence)


def _manifest_markers(root: Path, module: Path) -> set[str]:
    """Read optional, declarative relative marker files for additional stacks."""
    matches = set()
    for candidate in sorted(root.glob("*.yaml")):
        manifest = _contained(candidate, root)
        data = yaml.safe_load(manifest.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or "detection_files" not in data:
            continue
        files = data["detection_files"]
        if (
            not isinstance(files, list) or not files
            or not all(isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", name) for name in files)
        ):
            raise StackContextError("invalid_stack_detection")
        if all(_contained(module / name, module).is_file() for name in files):
            matches.add(candidate.stem)
    return matches


def _skills_root(github_dir: Path) -> Path:
    candidates = (github_dir / "skills", github_dir.parent / ".agents" / "skills", github_dir.parent / ".claude" / "skills")
    return next((_contained(path, github_dir.parent) for path in candidates if path.is_dir()), candidates[0])


def _required_skills(github_dir: Path, role: str, phase: str | None, mode: str | None) -> tuple[Path, ...]:
    if phase is None:
        return ()
    catalog = _contained(github_dir / "agents" / "catalog.yaml", github_dir)
    entry = yaml.safe_load(catalog.read_text(encoding="utf-8"))["agents"][role]
    phases = entry.get("skill_phases", {})
    if phase not in phases:
        raise StackContextError("unknown_skill_phase")
    names = phases[phase]
    if mode is not None and phase in {"parecer", "autoria"}:
        modes = entry.get("modes") or {}
        if mode not in modes:
            raise StackContextError("unknown_agent_mode")
        names = [*names, *(modes[mode].get("skills") or [])]
    return _reference_paths(names, _skills_root(github_dir), skills=True)


def resolve_stack_context(
    github_dir: Path,
    project_root: Path,
    module: Path,
    role: str,
    *,
    project: str,
    declared_stack: str | None = None,
    available_tools: Collection[str] | None = None,
    phase: str | None = None,
    mode: str | None = None,
    contextual_skills: Collection[str] = (),
) -> StackContext | None:
    """Resolve the nearest module marker, superseded by an explicit binding."""
    if role not in DELIVERY_ROLES:
        return None
    root = project_root.resolve()
    current = _contained(module, root)
    if not current.is_dir():
        raise StackContextError("module_unavailable")
    stack = declared_stack
    instructions = github_dir.resolve() / "instructions"
    manifest_root = _contained(instructions / "stack-contexts", github_dir)
    for directory in (current, *current.parents):
        if not directory.is_relative_to(root):
            break
        try:
            candidates = _markers(directory) | _manifest_markers(manifest_root, directory)
        except (OSError, UnicodeError, yaml.YAMLError) as exc:
            raise StackContextError("invalid_stack_context") from exc
        if candidates:
            if stack is not None and stack not in candidates:
                raise StackContextError("binding_stack_conflict")
            if stack is None and len(candidates) > 1:
                raise StackContextError("ambiguous_module_stack")
            stack = stack or candidates.pop()
            current = directory
            break
    if stack is None:
        return None
    if not _SLUG.fullmatch(stack):
        raise StackContextError("unknown_stack")
    manifest = _contained(instructions / "stack-contexts" / f"{stack}.yaml", github_dir)
    try:
        data = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise StackContextError("unknown_stack") from exc
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise StackContextError("invalid_stack_context") from exc
    if not isinstance(data, dict) or data.get("stack") != stack:
        raise StackContextError("invalid_stack_context")
    roles = data.get("skills")
    if not isinstance(roles, dict) or role not in roles:
        raise StackContextError("missing_role_context")
    order = data.get("ordem_testes", "test-first")
    if order not in ("test-first", "test-last"):
        raise StackContextError("unknown_test_order")
    required = _required_skills(github_dir, role, phase, mode)
    available_stack_skills = _reference_paths(roles[role], _skills_root(github_dir), skills=True)
    available_names = {path.parent.name for path in available_stack_skills}
    if not all(name in available_names for name in contextual_skills):
        raise StackContextError("contextual_skill_not_applicable")
    selected_names = set(contextual_skills)
    primary = data.get("primary_skill")
    if isinstance(primary, dict):
        primary = primary.get(role)
    if phase in {"parecer", "autoria"} and primary is not None:
        if not isinstance(primary, str) or primary not in available_names:
            raise StackContextError("invalid_primary_skill")
        selected_names.add(primary)
    stack_skills = (
        available_stack_skills if phase is None
        else tuple(path for path in available_stack_skills if path.parent.name in selected_names)
    )
    skills = tuple(dict.fromkeys((*required, *stack_skills)))
    adapters = _reference_paths(data.get("adapters", []), instructions, skills=False)
    if any(not path.is_relative_to(github_dir.resolve().parent) for path in (*skills, *adapters)):
        raise StackContextError("path_outside_context_root")
    required_tools = data.get("required_tools", {})
    if not isinstance(required_tools, dict) or not isinstance(required_tools.get(role, []), list):
        raise StackContextError("invalid_required_tools")
    names = required_tools.get(role, [])
    if not all(isinstance(name, str) for name in names):
        raise StackContextError("invalid_required_tools")
    unavailable = tuple(sorted(set(names) - set(available_tools))) if available_tools is not None else ()
    try:
        installed, declared, runner, evidence = _project_evidence(current, stack)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        raise StackContextError("invalid_module_evidence") from exc
    return StackContext(
        project, current, stack, role, order, manifest, skills, adapters,
        unavailable, required, evidence, installed, declared, runner, phase, mode,
    )


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--github-dir", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--module", type=Path, required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--role", choices=sorted(DELIVERY_ROLES), required=True)
    parser.add_argument("--declared-stack")
    parser.add_argument("--phase")
    parser.add_argument("--mode")
    parser.add_argument("--contextual-skill", action="append", default=[])
    parser.add_argument("--load-required", action="store_true")
    args = parser.parse_args()
    try:
        context = resolve_stack_context(
            args.github_dir, args.project_root, args.module, args.role,
            project=args.project, declared_stack=args.declared_stack, phase=args.phase, mode=args.mode,
            contextual_skills=args.contextual_skill,
        )
    except StackContextError as exc:
        print(json.dumps({"context_status": "blocked", "reason": str(exc)}))
        return 2
    if context is None:
        print(json.dumps({"context_status": "unresolved"}))
        return 2
    payload = context.handoff(args.github_dir, args.project_root)
    if args.load_required:
        if args.phase is None:
            print(json.dumps({"context_status": "blocked", "reason": "skill_phase_required"}))
            return 2
        try:
            payload["required_skill_artifacts"] = context.read_required(args.github_dir)
        except (StackContextError, OSError, UnicodeError):
            print(json.dumps({"context_status": "blocked", "reason": "required_skill_load_failed"}))
            return 2
    print(json.dumps(payload, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
