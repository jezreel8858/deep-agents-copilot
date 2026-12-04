"""Deterministic workspace bootstrap and revision-scoped integration queries."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path
from time import perf_counter
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "deploy/local-chat-gateway/src"))

from local_chat_gateway.knowledge_refresh import KnowledgeRefreshError, project_revision
from local_chat_gateway.project_overlay import OverlayError, PROJECT_ID

from tools.runtime_readiness import readiness

from .integrations import catalog, make_edge, parser_stamp
from . import compatibility, telemetry
from .protocols import label
from .mcp import CLIENTS, inspect_mcps, read_template
from .projects import (
    GRAPH_ROOT, graph_command, graph_runtime_stamp, graph_settings_stamp, graph_version,
    project_model, reconcile_graph, run_codegraph,
)
from .provision import (
    NPM_PACKAGES, install_package, npm_command, plan_install, prepare_profile, publish_native_registry,
)
from .storage import (
    OVERLAY, STATE, local_path, publish_state, read_projects, read_state,
    recover_state, update_overlay, workspace_lock,
)


MODES = ("reconcile", "full", "repair", "status", "dry-run", "add", "remove", "connect", "query", "setup-mcp", "contracts")
REQUIRED_FILES = [
    "CLAUDE.md", ".github/copilot-instructions.md", ".github/projects.local.yaml.example",
    ".github/instructions/README.md", "tools/hooks/receipt_mcp.js",
]


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("mode", choices=MODES, nargs="?", default="reconcile")
    command.add_argument("--server", choices=NPM_PACKAGES, action="append", default=[])
    command.add_argument("--client", choices=CLIENTS, default="idea")
    command.add_argument("--allow-root", action="append", default=[], type=Path)
    command.add_argument("--id")
    command.add_argument("--path", type=Path)
    command.add_argument("--stack")
    command.add_argument("--branch")
    command.add_argument("--origin", action="append", default=[])
    command.add_argument("--confirmed", action="store_true", help="apply the previously displayed scoped change")
    command.add_argument("--approval-token", help="token displayed in the read-only binding proposal")
    command.add_argument("--approve-integration")
    command.add_argument("--project", help="filter a federated query by project ID")
    command.add_argument("--trace-file", type=Path, help="OTLP JSON export under .context")
    command.add_argument("--environment", help="deployment environment in the trace export")
    command.add_argument("--fail-unverified", action="store_true", help="return 2 when compatibility cannot be verified")
    command.add_argument("--baseline-ref", help="local baseline Git ref for contract comparison")
    command.add_argument("--symbol", help="query the selected project's structural graph")
    return command


def canonical_origin(value: str) -> str:
    uri = urlsplit(value)
    uri.port
    if (
        uri.scheme not in {"http", "https"} or not uri.hostname or uri.username is not None
        or uri.path not in {"", "/"} or uri.query or uri.fragment
    ):
        raise OverlayError("invalid HTTP origin")
    return f"{uri.scheme}://{uri.netloc.lower()}"


def http_rewrites(entry: dict) -> list[dict]:
    rewrites = []
    for rule in entry.get("http_rewrites", []):
        if not isinstance(rule, dict) or set(rule) != {"origin", "external_prefix", "service_prefix"}:
            raise OverlayError("invalid gateway rewrite")
        normalized = {"origin": canonical_origin(rule["origin"])}
        for key in ("external_prefix", "service_prefix"):
            value = rule[key]
            if (
                not isinstance(value, str) or not value.startswith("/") or "//" in value
                or ".." in value.split("/") or any(char in value for char in "?*#\\")
            ):
                raise OverlayError("invalid gateway prefix")
            normalized[key] = value.rstrip("/")
        rewrites.append(normalized)
    return rewrites


def validate_project(root: Path, entry: dict, roots: tuple[Path, ...]) -> dict:
    project = project_model(entry, roots)
    _, branch, commit = project_revision(project)
    adapter = entry.get("adapter_local")
    services = entry.get("trace_services", [entry["id"]])
    if not isinstance(services, list) or not services or not all(label(service) for service in services):
        raise OverlayError("invalid trace service aliases")
    return {
        "path": project.path_container, "branch": branch, "commit": commit, "stack": project.stack,
        "http_rewrites": http_rewrites(entry), "trace_services": sorted(set(services)),
        "origins": sorted({canonical_origin(origin) for origin in entry.get("origins", [])}),
        "adapter_status": ("VALID" if adapter and local_path(root, Path(adapter)).is_file()
                           else "MISSING" if adapter else "NOT_CONFIGURED"),
    }


def check_projects(root, entries, roots, issues):
    if len(entries) <= 1:
        projects = {}
        for entry in entries:
            try:
                projects[entry["id"]] = validate_project(root, entry, roots)
            except (OSError, ValueError, KnowledgeRefreshError, TypeError):
                issues.append({"code": "PROJECT_UNAVAILABLE", "project": entry["id"]})
        return projects

    def _check_one(entry):
        try:
            return entry["id"], validate_project(root, entry, roots), None
        except (OSError, ValueError, KnowledgeRefreshError, TypeError):
            return entry["id"], None, {"code": "PROJECT_UNAVAILABLE", "project": entry["id"]}

    projects = {}
    workers = min(len(entries), max(2, os.cpu_count() or 4), 8)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for pid, proj, issue in pool.map(_check_one, entries):
            if issue is not None:
                issues.append(issue)
            else:
                projects[pid] = proj
    return projects


def catalog_key(root: Path, projects: dict) -> str:
    inputs = {
        name: {key: value[key] for key in ("path", "branch", "commit", "origins", "http_rewrites", "trace_services")}
        for name, value in projects.items()
    }
    return hashlib.sha256(json.dumps([parser_stamp(root), inputs], sort_keys=True).encode()).hexdigest()


def build_result(args) -> dict:
    return {
        "schema_version": 1, "mode": args.mode, "status": "NOT_VERIFIED",
        "startup": "UNKNOWN", "environment": {"os": platform.system().lower(), "ide": args.client},
        "governance": {}, "mcps": {}, "projects": {}, "integrations": {},
        "execution": {"files_modified": 0, "graphs_rebuilt": 0, "packages_installed": 0, "llm_resolution_calls": 0},
        "issues": [], "pending_actions": [],
    }


def binding_change(root, args, result, data, roots):
    if args.mode not in {"add", "remove"}:
        return None
    if not args.id or not PROJECT_ID.fullmatch(args.id):
        raise OverlayError("invalid or missing project ID")
    entry = next((entry for entry in data["projetos"] if entry["id"] == args.id), None)
    if args.mode == "add":
        if not args.path or not args.path.is_absolute():
            raise OverlayError("onboarding requires an absolute project path")
        if entry is not None:
            if Path(entry["path_externo"]) != args.path:
                raise OverlayError("project ID already bound to a different path")
            return None
        entry = {"id": args.id, "name": args.id, "path_externo": str(args.path)}
        if args.stack:
            entry["stack"] = args.stack
        if args.branch:
            entry["branch"] = args.branch
        if args.origin:
            entry["origins"] = sorted({canonical_origin(origin) for origin in args.origin})
        validate_project(root, entry, roots)
    if not entry:
        return None
    overlay = local_path(root, OVERLAY)
    overlay_hash = hashlib.sha256(overlay.read_bytes() if overlay.exists() else b"").hexdigest()
    scope = {"operation": args.mode, "entry": entry, "overlay_sha256": overlay_hash}
    token = hashlib.sha256(json.dumps(scope, sort_keys=True).encode()).hexdigest()
    if not args.confirmed:
        result["status"] = "PENDING_APPROVAL"
        result["pending_actions"].append({
            "operation": args.mode, "project": entry["id"],
            "targets": [OVERLAY.as_posix(), STATE.as_posix(), ".context/bootstrap/graphs/"],
            "revision_source": "committed_git", "approval_token": token,
        })
        return False
    if args.approval_token != token:
        raise OverlayError("binding proposal changed or approval token is missing")
    return entry, overlay_hash


def usable_graph(root: Path, graph: str | None) -> bool:
    if not graph:
        return False
    path = Path(graph)
    return path.is_relative_to(GRAPH_ROOT) and ".." not in path.parts and local_path(root, path).is_file()


def query(root, args, result, state, projects, registered):
    if len(projects) != registered or not state or state.get("catalog_key") != catalog_key(root, projects):
        result["status"] = "NOT_VERIFIED"
        result["issues"].append({"code": "CATALOG_STALE_OR_UNAVAILABLE"})
        return
    if args.project and args.project not in projects:
        raise OverlayError("unknown project")
    known = state["catalog"]
    visible_edges = [*known["integrations"]]
    if args.trace_file:
        observed = telemetry.runtime_edges(root, args.trace_file, projects, args.environment, make_edge)
        visible_edges.extend(observed)
        if not observed:
            result["issues"].append({"code": "NO_MATCHING_RUNTIME_EVIDENCE"})
    result["integrations"] = {
        **known, "integrations": [edge for edge in visible_edges if not args.project or args.project in {
            edge["consumer"]["project"], edge["provider"]["project"],
        }],
    }
    result["projects"] = {"registry": {
        name: {key: value[key] for key in ("branch", "commit", "graph", "graph_version") if key in value}
        for name, value in state["projects"].items() if not args.project or name == args.project
    }}
    if args.symbol:
        if not args.project or not graph_command(root):
            raise OverlayError("structural query requires a project and CodeGraph")
        graph = state["projects"][args.project].get("graph")
        if not usable_graph(root, graph):
            raise OverlayError("project graph unavailable")
        response = run_codegraph(graph_command(root), root, "query", "--db", graph, "--json", "--", args.symbol)
        result["projects"]["graph_query"] = json.loads(response)
    result["status"] = "READY"


def setup_mcp(root: Path, args, result) -> None:
    names, proposal = plan_install(root, args.server, args.client)
    if not args.confirmed:
        result["status"] = "PENDING_APPROVAL"
        result["pending_actions"].append(proposal)
        return
    if args.approval_token != proposal["approval_token"]:
        raise OverlayError("MCP setup approval does not match current plan")
    npm = npm_command()
    if not npm and any(not row["installed"] for row in proposal["packages"]):
        result["status"] = "BLOCKED"
        result["issues"].append({"code": "NPM_UNAVAILABLE"})
        return
    for name in names:
        result["execution"]["packages_installed"] += int(install_package(root, name, npm))
    changed = prepare_profile(root, names, args.client, read_template(root, args.client))
    result["execution"]["files_modified"] += int(changed)
    result["pending_actions"].append({"operation": "load-managed-profile", "client": args.client})
    result["status"] = "CONFIGURED"


def perform(root: Path, args, result, roots):
    data = read_projects(root)
    if args.mode == "repair":
        state, saved = recover_state(root)
        result["execution"]["files_modified"] += int(saved)
        if saved:
            result["issues"].append({"code": "CORRUPT_STATE_PRESERVED"})
    else:
        state = read_state(root)
    result["startup"] = "WARM" if state else "COLD"
    governed = readiness(root, files=REQUIRED_FILES, executables=["git", "node"], ports=[])
    result["governance"] = {
        "status": "READY" if governed["status"] == "PASS" else "BLOCKED",
        "binding_valid": True, "receipt_sha256": governed["checks_sha256"],
    }
    writes = args.mode not in {"status", "dry-run", "query", "contracts"}
    proposal = not args.confirmed and (args.mode in {"add", "remove"} or bool(args.approve_integration))
    result["mcps"] = inspect_mcps(
        root, args.client, verify=writes and not proposal, full=args.mode in {"full", "repair"},
    )
    if governed["status"] != "PASS" or (writes and not proposal and
        result["mcps"]["governance-receipt"]["status"] != "FUNCTIONAL"
    ):
        result["status"] = "BLOCKED"
        return
    binding = binding_change(root, args, result, data, roots)
    if binding is False:
        return
    original = data
    if binding:
        entry, _ = binding
        rows = data["projetos"]
        if args.mode == "add":
            rows = [*rows, entry]
        else:
            rows = [row for row in rows if row["id"] != entry["id"]]
        data = {**data, "projetos": rows}
    projects = check_projects(root, data["projetos"], roots, result["issues"])
    if args.mode == "contracts":
        if args.project and args.project not in projects:
            raise OverlayError("unknown project")
        selected = {name: record for name, record in projects.items() if not args.project or name == args.project}
        reports = compatibility.compare_projects(root, projects, args.baseline_ref, selected, state)
        result["integrations"] = {"compatibility": reports}
        severities = {item["severity"] for report in reports for item in report["findings"]}
        if "BREAKING" in severities:
            result["status"] = "BLOCKED"
        elif not reports or severities & {"UNVERIFIED", "POTENTIAL_BREAKING"} or len(projects) != len(data["projetos"]):
            result["status"] = "NOT_VERIFIED"
        else:
            result["status"] = "READY"
        return
    if args.mode == "query":
        query(root, args, result, state, projects, len(data["projetos"]))
        return
    result["projects"] = {"registered": len(data["projetos"]), "accessible": len(projects), "graphs_ready": 0}
    if args.approve_integration:
        if state.get("catalog_key") != catalog_key(root, projects) or len(projects) != len(data["projetos"]):
            raise OverlayError("reconcile the integration catalog before approval")
        match = next((row for row in state["catalog"]["integrations"] if row["id"] == args.approve_integration), None)
        if not match or match["status"] != "confirmed":
            raise OverlayError("integration lacks current confirmation evidence")
        if not args.confirmed:
            result["status"] = "PENDING_APPROVAL"
            result["pending_actions"].append({"operation": "approve-integration", "integration": match["id"]})
            return
        match["approval"] = "approved"
        result["execution"]["files_modified"] += int(publish_state(root, state))
        result["status"] = "DEGRADED"
        return
    if not writes or proposal:
        result["status"] = "NOT_VERIFIED"
        for name, record in projects.items():
            saved = state.get("projects", {}).get(name, {})
            if saved.get("commit") == record["commit"] and usable_graph(root, saved.get("graph")):
                result["projects"]["graphs_ready"] += 1
        if args.mode == "dry-run":
            result["pending_actions"].append({
                "operation": "reconcile", "targets": [STATE.as_posix(), ".context/bootstrap/graphs/"],
            })
        return

    command = graph_command(root) if projects else None
    runtime = graph_runtime_stamp(command) if command else None
    settings = graph_settings_stamp(root) if command else None
    previous_runtime = state.get("graph_runtime", {})
    version = None
    if command:
        if runtime == previous_runtime.get("stamp") and args.mode not in {"repair", "full"}:
            version = previous_runtime.get("version")
        if not version:
            version = graph_version(command, root)
    to_reconcile = []
    for entry in data["projetos"]:
        name = entry["id"]
        if name not in projects:
            continue
        if not version:
            result["issues"].append({"code": "CODEGRAPH_UNAVAILABLE", "project": name})
            continue
        saved = state.get("projects", {}).get(name, {})
        current = projects[name]
        if (
            args.mode not in {"repair", "full"}
            and (runtime, settings, version) == (
                previous_runtime.get("stamp"), previous_runtime.get("settings"), saved.get("graph_version"),
            )
            and all(saved.get(key) == current[key] for key in ("path", "branch", "commit", "stack"))
            and usable_graph(root, saved.get("graph"))
        ):
            current.update(graph=saved["graph"], graph_version=version)
            result["projects"]["graphs_ready"] += 1
        else:
            to_reconcile.append(entry)

    if to_reconcile:
        clear_flag = args.mode in {"full", "repair"}
        def _reconcile_one(entry):
            name = entry["id"]
            try:
                project = project_model(entry, roots)
                outcome = reconcile_graph(root, project, version, command, clear=clear_flag)
                if project_revision(project)[2] != projects[name]["commit"]:
                    raise KnowledgeRefreshError("revision_changed_during_reconciliation")
                return name, outcome, None
            except (OSError, ValueError, KnowledgeRefreshError) as exc:
                reason = str(exc) if isinstance(exc, KnowledgeRefreshError) else type(exc).__name__
                return name, None, {"code": "GRAPH_RECONCILIATION_FAILED", "project": name, "reason": reason}

        workers = min(len(to_reconcile), max(2, (os.cpu_count() or 4) // 2), 4)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for name, outcome, issue in pool.map(_reconcile_one, to_reconcile):
                if issue is not None:
                    result["issues"].append(issue)
                else:
                    result["execution"]["graphs_rebuilt"] += int(outcome.pop("strategy") != "unchanged")
                    projects[name].update(outcome)
                    result["projects"]["graphs_ready"] += 1

    if binding and args.mode == "add" and not projects.get(args.id, {}).get("graph"):
        result["status"] = "BLOCKED"
        result["issues"].append({"code": "BINDING_NOT_PUBLISHED", "project": args.id})
        return
    evidence_key = catalog_key(root, projects)
    old_catalog = state.get("catalog", {})
    cache = state.get("observations", {})
    scanned = 0
    if state.get("catalog_key") == evidence_key and args.mode not in {"full", "repair"}:
        current = old_catalog
    else:
        prior = {} if args.mode in {"full", "repair"} else cache
        current, cache, scanned = catalog(root, projects, old_catalog, prior)
    updated = {
        "schema_version": 1, "catalog_key": evidence_key, "catalog": current, "projects": projects, "observations": cache,
        "graph_runtime": {"stamp": runtime, "settings": settings, "version": version},
    }
    if binding:
        entry, overlay_hash = binding
        overlay = local_path(root, OVERLAY)
        current_hash = hashlib.sha256(overlay.read_bytes() if overlay.exists() else b"").hexdigest()
        if current_hash != overlay_hash:
            raise OverlayError("project overlay changed during reconciliation")
    result["execution"]["files_modified"] += int(publish_state(root, updated))
    if binding:
        changed = update_overlay(
            root, original, add=entry if args.mode == "add" else None,
            remove=args.id if args.mode == "remove" else None, expected_hash=overlay_hash,
        )
        result["execution"]["files_modified"] += int(changed)
    result["execution"]["files_modified"] += int(publish_native_registry(root, projects))
    result["integrations"] = {"projects_rescanned": scanned, "counts": {
        key: sum(edge["status"] == key for edge in current["integrations"])
        for key in ("candidate", "confirmed", "ambiguous")
    }}
    required_verified = all(
        not check["required"] or check["ide_status"] == "IDE_READY" for check in result["mcps"].values()
    )
    if result["projects"]["graphs_ready"] < result["projects"]["registered"]:
        result["status"] = "BLOCKED"
    else:
        result["status"] = "READY" if required_verified and not result["issues"] else "DEGRADED"


def main(argv=None, root=ROOT) -> int:
    command = parser()
    args = command.parse_args(argv)
    if bool(args.server) != (args.mode == "setup-mcp"):
        command.error("setup-mcp requires one or more --server options")
    if args.approve_integration and args.mode != "connect":
        command.error("--approve-integration requires connect")
    if args.fail_unverified and args.mode != "contracts":
        command.error("--fail-unverified requires contracts")
    if bool(args.baseline_ref) != (args.mode == "contracts"):
        command.error("contracts requires --baseline-ref")
    if (args.trace_file or args.environment) and not (args.mode == "query" and args.trace_file and label(args.environment)):
        command.error("runtime evidence requires query --trace-file and --environment")
    if args.symbol and args.mode != "query":
        command.error("--symbol requires query")
    result = build_result(args)
    start = perf_counter()
    try:
        root = root.resolve(strict=True)
        roots = tuple(path.resolve(strict=True) for path in args.allow_root)
        may_write = args.mode not in {"status", "dry-run", "query", "contracts"} and not (
            not args.confirmed and (args.mode in {"add", "remove"} or args.approve_integration)
        )
        if args.mode == "setup-mcp":
            if args.confirmed:
                with workspace_lock(root):
                    setup_mcp(root, args, result)
            else:
                setup_mcp(root, args, result)
        elif may_write:
            with workspace_lock(root):
                perform(root, args, result, roots)
        else:
            perform(root, args, result, roots)
    except (OSError, ValueError, KnowledgeRefreshError, KeyError, TypeError, subprocess.TimeoutExpired):
        result["status"] = "BLOCKED"
        result["issues"].append({"code": "BOOTSTRAP_INPUT_OR_STATE_INVALID"})
    result["execution"]["elapsed_ms"] = round((perf_counter() - start) * 1000)
    print(json.dumps(result, ensure_ascii=True))
    if args.fail_unverified and result["status"] == "NOT_VERIFIED":
        return 2
    return int(result["status"] == "BLOCKED")


if __name__ == "__main__":
    raise SystemExit(main())
