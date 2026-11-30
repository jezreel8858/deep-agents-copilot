"""Resolve technical context from a registered module and trusted manifests."""
from __future__ import annotations

import json
import re
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path

import yaml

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


def resolve_stack_context(
    github_dir: Path,
    project_root: Path,
    module: Path,
    role: str,
    *,
    project: str,
    declared_stack: str | None = None,
    available_tools: Collection[str] | None = None,
) -> StackContext | None:
    """Resolve the nearest module marker, superseded by an explicit binding."""
    if role not in DELIVERY_ROLES:
        return None
    root = project_root.resolve()
    current = _contained(module, root)
    if not current.is_dir():
        raise StackContextError("module_unavailable")
    stack = declared_stack
    if stack is None:
        for directory in (current, *current.parents):
            if not directory.is_relative_to(root):
                break
            candidates = _markers(directory)
            if len(candidates) > 1:
                raise StackContextError("ambiguous_module_stack")
            if candidates:
                stack = candidates.pop()
                current = directory
                break
    if stack is None:
        return None
    if not _SLUG.fullmatch(stack):
        raise StackContextError("unknown_stack")
    instructions = github_dir.resolve() / "instructions"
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
    skills = _reference_paths(roles[role], github_dir / "skills", skills=True)
    adapters = _reference_paths(data.get("adapters", []), instructions, skills=False)
    if any(not path.is_relative_to(github_dir.resolve()) for path in (*skills, *adapters)):
        raise StackContextError("path_outside_context_root")
    required_tools = data.get("required_tools", {})
    if not isinstance(required_tools, dict) or not isinstance(required_tools.get(role, []), list):
        raise StackContextError("invalid_required_tools")
    names = required_tools.get(role, [])
    if not all(isinstance(name, str) for name in names):
        raise StackContextError("invalid_required_tools")
    unavailable = tuple(sorted(set(names) - set(available_tools))) if available_tools is not None else ()
    return StackContext(project, current, stack, role, order, manifest, skills, adapters, unavailable)
