"""Shared reader for the local project overlay used by the CLI, Receipt and Gateway."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path, PurePosixPath, PureWindowsPath

import yaml


PROJECT_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
ADAPTER_ROOT = PurePosixPath(".github/instructions/local")


class OverlayError(ValueError):
    pass


class UniqueKeysLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        self.flatten_mapping(node)
        keys = [self.construct_object(key, deep=deep) for key, _ in node.value]
        try:
            if len(set(keys)) != len(keys):
                raise OverlayError("duplicate YAML key")
        except TypeError:
            raise OverlayError("invalid YAML key") from None
        return super().construct_mapping(node, deep=deep)


def load_overlay(path: Path, *, skip_incomplete: bool = False) -> dict:
    """Validate the overlay without rewriting user fields or accessing project paths."""
    try:
        if path.stat().st_size > 1_048_576:
            raise OverlayError("project overlay too large")
        data = yaml.load(path.read_text(encoding="utf-8-sig"), Loader=UniqueKeysLoader)
    except yaml.YAMLError:
        raise OverlayError("invalid project YAML") from None
    if not isinstance(data, dict) or not isinstance(data.get("projetos"), list):
        raise OverlayError("project overlay requires a projetos list")
    entries, ids = [], set()
    for entry in data["projetos"]:
        if not isinstance(entry, dict):
            raise OverlayError("invalid project entry")
        item = dict(entry)
        project_id = item.get("id")
        if skip_incomplete and (not project_id or not (item.get("path_externo") or item.get("path"))):
            continue
        if not isinstance(project_id, str) or not PROJECT_ID.fullmatch(project_id) or project_id in ids:
            raise OverlayError("invalid or duplicate project ID")
        ids.add(project_id)
        for canonical, alias in (("path_externo", "path"), ("descricao", "description"), ("adapter_local", "adapter")):
            if alias in item:
                if canonical in item and item[canonical] != item[alias]:
                    raise OverlayError("conflicting project field aliases")
                item[canonical] = item.pop(alias)
            if canonical in item and not isinstance(item[canonical], str):
                raise OverlayError("invalid project field")
        project_path = item.get("path_externo")
        if not project_path or not valid_project_path(project_path):
            raise OverlayError("invalid project path")
        adapter = item.get("adapter_local")
        if adapter and not valid_adapter(adapter):
            raise OverlayError("invalid adapter path")
        entries.append(item)
    return {**data, "projetos": entries}


def valid_project_path(value: str) -> bool:
    if not value or any(ord(char) < 32 for char in value):
        return False
    path = PureWindowsPath(value) if "\\" in value or value[1:2] == ":" else PurePosixPath(value)
    return path.is_absolute() and ".." not in path.parts


def valid_adapter(value: str) -> bool:
    path = PurePosixPath(value)
    return (
        "\\" not in value
        and ".." not in path.parts
        and path.parent == ADAPTER_ROOT
        and path.name.endswith(".instructions.md")
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("overlay", type=Path)
    args = parser.parse_args()
    try:
        data = load_overlay(args.overlay)
        projects = [
            {key: p[key] for key in ("id", "name", "tipo", "descricao", "path_externo", "adapter_local")
             if isinstance(p.get(key), str)}
            for p in data["projetos"]
        ]
        print(json.dumps(projects, ensure_ascii=True))
    except (OSError, UnicodeError, OverlayError):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
