"""Inspect declared MCP configuration and validate the trusted local Receipt."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import os
import queue
import shutil
import subprocess
import tempfile
import threading
from time import monotonic
from pathlib import Path


CLIENTS = {
    "idea": ".config/idea_mcp.json",
    "vscode": ".config/vscode_mcp.json",
    "cline": ".config/cline_mcp_settings.json",
}
REQUIRED = {"governance-receipt", "context-mode", "codegraph"}
RECEIPT_TOOLS = {"assess_execution_profile", "resolve_target_project"}
PERMISSION_KEYS = ("API_KEY", "TOKEN", "PASSWORD", "SECRET", "APIKEY")


def read_template(root: Path, client: str) -> dict:
    path = root / CLIENTS[client]
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    return data.get("servers", data.get("mcpServers", {}))


def inspect_mcps(root: Path, client: str, *, verify: bool, full: bool = False) -> dict:
    servers = read_template(root, client)
    result = {}
    for name in sorted(REQUIRED | servers.keys()):
        config = servers.get(name)
        result[name] = inspect_server(name, config)
    receipt = result["governance-receipt"]
    tasks = []
    temp_ctx = tempfile.TemporaryDirectory(prefix="dac-mcp-") if full else None
    try:
        if verify and receipt["status"] == "CONFIGURED":
            tasks.append((receipt, (
                ["node", str(root / "tools/hooks/receipt_mcp.js")], root, RECEIPT_TOOLS,
            ), {"smoke_tool": "resolve_target_project", "environment": {"DAC_PROJECTS_FILE": str(root / ".github/projects.local.yaml")}}))
        if full and temp_ctx is not None:
            from .projects import graph_command
            from .provision import local_command
            local = Path(temp_ctx.name)
            graph = graph_command(root)
            context = local_command(root, "context-mode") or context_mode_command()
            disposable = {
                "CODEGRAPH_REGISTRY_PATH": str(local / "registry.json"),
                "CONTEXT_MODE_DATA_DIR": str(local / "context-mode"),
            }
            if graph and result["codegraph"]["status"] == "CONFIGURED":
                tasks.append((result["codegraph"], ([*graph, "mcp", "--multi-repo"], local, {"query"}), {"environment": disposable}))
            if context and result["context-mode"]["status"] == "CONFIGURED":
                tasks.append((result["context-mode"], ([*context, "server", "--agent", "copilot-cli"], local, {"ctx_index", "ctx_search"}), {"environment": disposable}))
        if len(tasks) > 1:
            with ThreadPoolExecutor(max_workers=len(tasks)) as pool:
                futs = [(target, pool.submit(probe, *pargs, **pkwargs)) for target, pargs, pkwargs in tasks]
                for target, fut in futs:
                    target.update(fut.result())
        elif len(tasks) == 1:
            target, pargs, pkwargs = tasks[0]
            target.update(probe(*pargs, **pkwargs))
    finally:
        if temp_ctx is not None:
            temp_ctx.cleanup()
    return result


def inspect_server(name: str, config: dict | None) -> dict:
    outcome = {"status": "NOT_VERIFIED", "ide_status": "NOT_VERIFIED", "required": name in REQUIRED}
    if not isinstance(config, dict):
        return {**outcome, "reason": "MCP_CONFIGURATION_MISSING"}
    if config.get("disabled"):
        return {**outcome, "reason": "MCP_DISABLED"}
    environment = config.get("env", {})
    if not isinstance(environment, dict) or str(environment.get("NODE_TLS_REJECT_UNAUTHORIZED")) == "0":
        return {**outcome, "status": "BLOCKED", "reason": "MCP_UNSAFE_TLS"}
    if not isinstance(config.get("command"), str) and not isinstance(config.get("url"), str):
        return {**outcome, "status": "BLOCKED", "reason": "MCP_CONFIGURATION_INVALID"}
    command = config.get("command")
    if command and not shutil.which(command):
        return {**outcome, "reason": "MCP_COMMAND_UNAVAILABLE"}
    if any(any(term in key.upper() for term in PERMISSION_KEYS) and not value and not os.environ.get(key)
           for key, value in environment.items()):
        return {**outcome, "status": "AUTH_REQUIRED", "reason": "MCP_CREDENTIAL_REQUIRED"}
    return {**outcome, "status": "CONFIGURED"}


def context_mode_command() -> list[str] | None:
    executable = shutil.which("context-mode")
    if not executable:
        return None
    path = Path(executable)
    if os.name == "nt" and path.suffix.lower() in {".bat", ".cmd"}:
        cli = path.parent / "node_modules/context-mode/cli.mjs"
        node = shutil.which("node")
        return [node, str(cli)] if node and cli.is_file() else None
    return [str(path)]


def probe(
    command: list[str], root: Path, expected: set[str], *,
    environment: dict | None = None, smoke_tool: str | None = None,
) -> dict:
    env = {key: value for key, value in os.environ.items() if key != "NODE_TLS_REJECT_UNAUTHORIZED"}
    env.update(environment or {})
    try:
        with subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, encoding="utf-8", cwd=root, env=env,
        ) as server:
            lines = queue.Queue()

            def collect():
                try:
                    for line in server.stdout:
                        lines.put(line)
                finally:
                    lines.put(None)

            reader = threading.Thread(target=collect, daemon=True)
            reader.start()
            deadline = monotonic() + 10

            def exchange(method, request_id=None, params=None):
                message = {"jsonrpc": "2.0", "method": method}
                if request_id is not None:
                    message["id"] = request_id
                if params is not None:
                    message["params"] = params
                server.stdin.write(json.dumps(message) + "\n")
                server.stdin.flush()
                if request_id is None:
                    return {}
                while monotonic() < deadline:
                    line = lines.get(timeout=max(0, deadline - monotonic()))
                    if line is None:
                        break
                    reply = json.loads(line)
                    if isinstance(reply, dict) and reply.get("id") == request_id:
                        return reply.get("result", {})
                return {}

            try:
                initialize = exchange("initialize", 1, {
                    "protocolVersion": "2024-11-05", "capabilities": {},
                    "clientInfo": {"name": "ecosystem-bootstrap", "version": "1"},
                })
                if not initialize.get("protocolVersion"):
                    return {"status": "BLOCKED", "reason": "MCP_HANDSHAKE_FAILED"}
                exchange("notifications/initialized")
                tools = exchange("tools/list", 2).get("tools", [])
                if not expected <= {tool["name"] for tool in tools}:
                    return {"status": "CONNECTED", "reason": "MCP_EXPECTED_TOOLS_UNVERIFIED"}
                if smoke_tool:
                    test = exchange("tools/call", 3, {"name": smoke_tool, "arguments": {}})
                    if not test.get("isError") and test.get("content"):
                        return {"status": "FUNCTIONAL"}
                    return {"status": "CONNECTED", "reason": "MCP_SMOKE_TEST_UNVERIFIED"}
            finally:
                if server.poll() is None:
                    server.terminate()
                reader.join(timeout=2)
    except (OSError, ValueError, TypeError, KeyError, queue.Empty):
        return {"status": "BLOCKED", "reason": "MCP_HANDSHAKE_FAILED"}
    return {"status": "CONNECTED"}
