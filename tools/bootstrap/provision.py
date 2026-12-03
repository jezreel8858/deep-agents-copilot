"""Plan and apply explicitly approved workspace-local MCP package provisioning."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from local_chat_gateway.project_overlay import OverlayError

from .storage import local_path, write_atomic


MCP_ROOT = Path(".context/bootstrap/mcp")
REGISTRY = MCP_ROOT / "codegraph-registry.json"
NPM_PACKAGES = {
    "codegraph": ("@optave/codegraph", "3.17.0"),
    "context-mode": ("context-mode", "2.1.10"),
    "playwright": ("@playwright/mcp", "0.0.83"),
    "tavily": ("tavily-mcp", "0.2.22"),
}


def installed_dir(root: Path, name: str) -> Path:
    package, version = NPM_PACKAGES[name]
    return local_path(root, MCP_ROOT / "packages" / f"{name}-{version}" / "node_modules" / package)


def installed_package(root: Path, name: str) -> dict:
    directory = installed_dir(root, name)
    manifest = directory / "package.json"
    if not manifest.is_file() or manifest.is_symlink():
        return {}
    data = json.loads(manifest.read_text(encoding="utf8"))
    package, version = NPM_PACKAGES[name]
    if not isinstance(data, dict) or (data.get("name"), data.get("version")) != (package, version):
        raise OverlayError("unexpected provisioned package version")
    return data


def local_command(root: Path, name: str) -> list[str] | None:
    package = installed_package(root, name)
    if not package:
        return None
    executable = package.get("bin")
    if isinstance(executable, dict):
        executable = executable.get(name) or (next(iter(executable.values())) if len(executable) == 1 else None)
    if not isinstance(executable, str) or Path(executable).is_absolute() or ".." in Path(executable).parts:
        raise OverlayError("provisioned MCP entry point is invalid")
    entry = installed_dir(root, name) / executable
    if not entry.is_file() or entry.resolve() != entry:
        raise OverlayError("provisioned MCP entry point is unavailable")
    node = shutil.which("node")
    return [node, str(entry)] if node else None


def npm_command() -> list[str] | None:
    executable = shutil.which("npm")
    if not executable:
        return None
    path = Path(executable)
    if os.name == "nt" and path.suffix.lower() in {".cmd", ".bat"}:
        cli = path.parent / "node_modules/npm/bin/npm-cli.js"
        node = shutil.which("node")
        return [node, str(cli)] if node and cli.is_file() else None
    return [str(path)]


def plan_install(root: Path, names: list[str], client: str) -> tuple[list[str], dict]:
    targets = sorted(set(names))
    packages = [
        {"name": name, "package": NPM_PACKAGES[name][0], "version": NPM_PACKAGES[name][1],
         "installed": bool(local_command(root, name))}
        for name in targets
    ]
    scope = {"packages": packages, "client": client, "targets": [MCP_ROOT.as_posix()]}
    token = hashlib.sha256(json.dumps([str(root), scope], sort_keys=True).encode()).hexdigest()
    return targets, {"operation": "provision-mcp", **scope, "approval_token": token}


def install_package(root: Path, name: str, npm: list[str]) -> bool:
    if local_command(root, name):
        return False
    package, version = NPM_PACKAGES[name]
    destination = local_path(root, MCP_ROOT / "packages" / f"{name}-{version}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".npm-", dir=destination.parent) as directory:
        stage = Path(directory) / "prefix"
        stage.mkdir()
        env = {key: value for key, value in os.environ.items()
               if key.upper() != "NODE_TLS_REJECT_UNAUTHORIZED" and not key.upper().startswith("NPM_CONFIG_")}
        env["npm_config_cache"] = str(Path(directory) / "cache")
        env["npm_config_strict_ssl"] = "true"
        run = subprocess.run(
            [*npm, "install", "--ignore-scripts", "--no-audit", "--no-fund", "--save-exact",
             "--prefix", ".", f"{package}@{version}"],
            cwd=stage, env=env, capture_output=True, timeout=180,
        )
        if run.returncode:
            raise OverlayError("pinned MCP installation failed")
        manifest = stage / "node_modules" / package / "package.json"
        metadata = json.loads(manifest.read_text(encoding="utf-8"))
        if (metadata.get("name"), metadata.get("version")) != (package, version):
            raise OverlayError("installed MCP version did not match proposal")
        stage.rename(destination)
    return True


def prepare_profile(root: Path, names: list[str], client: str, template: dict) -> bool:
    path = local_path(root, MCP_ROOT / f"{client}.json")
    servers_key = "mcpServers" if client == "cline" else "servers"
    profile = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {servers_key: {}}
    servers = profile[servers_key]
    for name in names:
        if name in servers:
            continue
        command = local_command(root, name)
        if not command:
            raise OverlayError("MCP launch entry point missing after setup")
        source = template.get(name, {})
        args = source.get("args", [])
        package = "@".join(NPM_PACKAGES[name])
        if name == "codegraph":
            options = ["mcp", "--multi-repo"]
        elif package in args:
            options = args[args.index(package) + 1:]
        else:
            options = []
        settings = {"command": command[0], "args": [*command[1:], *options]}
        # The generated profile inherits credentials from the IDE's process environment.
        if name == "codegraph":
            registry = local_path(root, REGISTRY)
            if not registry.exists():
                write_atomic(registry, json.dumps({"repos": {}}) + "\n")
            settings["env"] = {"CODEGRAPH_REGISTRY_PATH": str(registry)}
        if name == "context-mode":
            settings["env"] = {"CONTEXT_MODE_DATA_DIR": str(local_path(root, MCP_ROOT / "context-mode"))}
        servers[name] = settings
    if "governance-receipt" not in servers:
        servers["governance-receipt"] = {
            "command": "node", "args": [str(root / "tools/hooks/receipt_mcp.js")],
        }
    return write_atomic(path, json.dumps(profile, ensure_ascii=True, indent=2) + "\n")



def publish_native_registry(root: Path, records: dict) -> bool:
    registry = local_path(root, REGISTRY)
    if not registry.exists():
        return False
    repos = {}
    for name, record in records.items():
        if not record.get("graph") or record.get("graph_version") != NPM_PACKAGES["codegraph"][1]:
            continue
        relative = Path(record["graph"])
        if not relative.is_relative_to(".context/bootstrap/graphs") or ".." in relative.parts:
            continue
        graph = local_path(root, relative)
        if not graph.is_file():
            continue
        repos[name] = {
            "path": str(graph.parent), "dbPath": str(graph),
            "addedAt": datetime.fromtimestamp(graph.stat().st_mtime, timezone.utc).isoformat(),
        }
    return write_atomic(registry, json.dumps({"repos": repos}, ensure_ascii=True, indent=2) + "\n")
