"""Reconcile authorized Git projects through the Gateway's CodeGraph lifecycle."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path, PurePosixPath

from local_chat_gateway.knowledge_refresh import (
    KnowledgeRefreshError, generation_path, load_publication, permitted_path,
    project_index, refresh,
)
from local_chat_gateway.project_overlay import OverlayError
from local_chat_gateway.projects_catalog import ProjetoRegistrado

from .storage import local_path


SOURCE_EXTENSIONS = {".ts", ".tsx", ".js", ".jsx", ".java", ".kt", ".go", ".py", ".rs", ".cs", ".php", ".rb", ".c", ".h", ".cpp"}
SUPPORTED_CONFIG = {"include", "exclude", "ignoreDirs", "ignoreAdditionalDirs", "extensions", "excludeTests", "aliases"}
STACKS = {"angular": "angular", "spring-boot": "spring-boot", "spring-reactive": "spring-reactive", "ejb-legacy": "ejb-legacy"}
CONFIG_ROOT = Path("docs/agent-context/templates/codegraph")
GRAPH_ROOT = Path(".context/bootstrap/graphs")
VERSION_RE = re.compile(r"\b(\d+\.\d+\.\d+)\b")
SENSITIVE_BLOBS = re.compile(
    rb"-----BEGIN [A-Z ]*PRIVATE KEY-----"
    rb"|\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"
    rb"""|\b(?:password|secret|api[_-]?key|access[_-]?token)\b\s*[:=]\s*["'][^"'\r\n]{8,}["']""",
    re.IGNORECASE,
)


def allowed_path(value: str, roots: tuple[Path, ...]) -> Path:
    configured = Path(value)
    if not configured.is_absolute():
        raise OverlayError("project path is unavailable on this host")
    path = configured.resolve(strict=True)
    if path != configured or not path.is_dir() or not any(path.is_relative_to(root) for root in roots):
        raise OverlayError("project path outside authorized roots or redirected")
    return path


def project_model(entry: dict, roots: tuple[Path, ...]) -> ProjetoRegistrado:
    path = allowed_path(entry["path_externo"], roots)
    return ProjetoRegistrado(
        id=entry["id"], nome=entry.get("name") or entry["id"],
        path_container=str(path), stack=entry.get("stack"), branch=entry.get("branch"),
    )


def graph_command(root: Path | None = None) -> list[str] | None:
    if root is not None:
        from .provision import local_command
        managed = local_command(root, "codegraph")
        if managed:
            return managed
    executable = shutil.which("codegraph")
    if not executable:
        return None
    path = Path(executable)
    if os.name == "nt" and path.suffix.lower() in {".bat", ".cmd"}:
        package_cli = path.parent / "node_modules/@optave/codegraph/dist/cli.js"
        node = shutil.which("node")
        return [node, str(package_cli)] if node and package_cli.is_file() else None
    return [str(path)]


def graph_version(command: list[str] | None, root: Path) -> str | None:
    if not command:
        return None
    try:
        run = subprocess.run([*command, "--version"], cwd=root, capture_output=True, timeout=10)
        match = VERSION_RE.search(run.stdout.decode("utf-8", errors="replace"))
        return match[1] if run.returncode == 0 and match else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def graph_runtime_stamp(command: list[str]) -> str:
    inputs = []
    for value in command:
        binary = Path(value)
        status = binary.stat()
        inputs.append((value, status.st_size, status.st_mtime_ns))
    return hashlib.sha256(json.dumps(inputs).encode()).hexdigest()


def graph_settings_stamp(root: Path) -> str:
    inputs = sorted((root / CONFIG_ROOT).glob("*.json"))
    return hashlib.sha256(b"".join(path.read_bytes() for path in inputs)).hexdigest()


def snapshot_path(value: str) -> bool:
    path = PurePosixPath(value)
    name = path.name.casefold()
    return permitted_path(value) and (
        path.suffix.casefold() in SOURCE_EXTENSIONS | {".proto"}
        or name in {"angular.json", "package.json", "pom.xml", "tsconfig.json", ".codegraphrc.json", "grpc-contracts.json"}
        or name in {f"{kind}{suffix}" for kind in ("openapi", "swagger", "asyncapi") for suffix in (".json", ".yaml", ".yml")}
    ) and not any(token in name for token in ("credential", "secret", "password"))


def indexable_blob(content: bytes) -> bool:
    return len(content) <= 2_097_152 and b"\x00" not in content and not SENSITIVE_BLOBS.search(content)


def graph_config(root: Path, source: Path, stack: str | None) -> dict:
    project_config = source / ".codegraphrc.json"
    if stack is None:
        if (source / "angular.json").is_file():
            stack = "angular"
        elif (source / "pom.xml").is_file():
            pom = (source / "pom.xml").read_text(encoding="utf-8", errors="replace")
            if "spring-boot" in pom:
                stack = "spring-boot"
    baseline = {}
    if stack in STACKS:
        preset = root / CONFIG_ROOT / f"{STACKS[stack]}.codegraphrc.json"
        baseline = json.loads(preset.read_text(encoding="utf-8"))
    if project_config.is_file():
        existing = json.loads(project_config.read_text(encoding="utf-8"))
        if not isinstance(existing, dict):
            raise OverlayError("invalid committed CodeGraph config")
        baseline.update(existing)
    config = {key: value for key, value in baseline.items() if key in SUPPORTED_CONFIG}
    for key in ("include", "exclude", "ignoreDirs", "ignoreAdditionalDirs", "extensions"):
        value = config.get(key, [])
        if not isinstance(value, list) or any(not isinstance(part, str) or not safe_pattern(part) for part in value):
            raise OverlayError("unsupported CodeGraph path pattern")
    aliases = config.get("aliases", {})
    if not isinstance(aliases, dict) or any(
        not isinstance(value, str) or not safe_pattern(value) for value in aliases.values()
    ):
        raise OverlayError("unsupported CodeGraph alias")
    return config


def safe_pattern(value: str) -> bool:
    return not (value.startswith(("/", "~")) or ":" in value or "\\" in value or ".." in value.split("/"))


def reconcile_graph(root: Path, project: ProjetoRegistrado, version: str, command: list[str], *, clear=False) -> dict:
    config_inputs = hashlib.sha256(
        json.dumps([version, project.stack, graph_settings_stamp(root), 2]).encode()
    ).hexdigest()[:16]
    cache = local_path(root, GRAPH_ROOT / config_inputs)

    def run_graph(cwd, *args, timeout=30):
        if args and args[0] == "build":
            source = cwd / "source"
            config = graph_config(root, source, project.stack)
            (source / ".codegraphrc.json").write_text(json.dumps(config), encoding="utf-8")
        return run_codegraph(command, cwd, *args, timeout=timeout)

    result = refresh(
        cache, project, run_graph=run_graph, permit=snapshot_path,
        validate_existing=clear, filter_blob=indexable_blob,
    )
    index = project_index(cache, project)
    publication = load_publication(index)
    if publication is None:
        raise KnowledgeRefreshError("missing_graph_publication")
    db = generation_path(index, publication.current) / "graph.db"
    return {
        "graph": str(db.relative_to(root).as_posix()),
        "graph_version": version, "strategy": result.strategy,
    }


def run_codegraph(command: list[str], cwd: Path, *args: str, timeout=30) -> bytes:
    with tempfile.TemporaryDirectory(prefix="dac-registry-") as temp:
        environment = {key: value for key, value in os.environ.items() if not key.startswith("CODEGRAPH_")}
        environment["CODEGRAPH_REGISTRY_PATH"] = str(Path(temp) / "registry.json")
        try:
            result = subprocess.run(
                [*command, *args], cwd=cwd, env=environment, capture_output=True, timeout=timeout,
            )
        except (OSError, subprocess.TimeoutExpired):
            raise KnowledgeRefreshError("codegraph_unavailable_or_timeout") from None
    if result.returncode:
        raise KnowledgeRefreshError("codegraph_command_failed")
    return result.stdout
