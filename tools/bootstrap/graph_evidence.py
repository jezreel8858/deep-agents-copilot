"""Read structural evidence from the existing CodeGraph publications."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "deploy/local-chat-gateway/src"))

from local_chat_gateway.knowledge_refresh import (
    KnowledgeRefreshError, generation_path, git, git_changes, load_publication, permitted_path,
)
from local_chat_gateway.project_overlay import OverlayError

from .projects import GRAPH_ROOT, graph_command, graph_runtime_stamp, graph_settings_stamp, run_codegraph, snapshot_path
from .storage import local_path, read_projects, read_state, write_atomic


MODES = {
    "context_grounding": "query", "impact_analysis": "fn-impact", "call_chain": "query",
    "dataflow": "dataflow", "architecture_analysis": "map", "cross_repo": None,
    "structural_delta": "export", "migration_validation": "export", "index_health": "stats",
}
SYMBOL_MODES = {"context_grounding", "impact_analysis", "call_chain", "dataflow"}
DELTA_MODES = {"structural_delta", "migration_validation"}
CACHE = Path(".context/bootstrap/evidence")
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SYMBOL = re.compile(r"[A-Za-z0-9_$.:/@#<>-]{1,200}")
SHA = re.compile(r"[a-f0-9]{40}(?:[a-f0-9]{24})?")
FINGERPRINT = re.compile(r"[a-f0-9]{64}")
MAX_CACHE = 128
MAX_FACTS = 100
SITE_TARGETS = ("target_files", "target_modules", "endpoints", "target_hints")
MAX_SELECTORS = 64
SAFE_FACT_KEYS = {
    "id", "name", "kind", "file", "line", "symbol", "qualified_name", "qualifiedName", "role",
    "callers", "callees", "functions", "module", "modules", "nodes", "edges", "targets", "results",
    "directCallers", "transitiveCallers", "direct", "transitive", "depth", "source", "target",
    "confidence", "cycles", "total", "count", "stats", "parameters", "mutations", "returns",
    "matches", "imports", "exports", "files", "byKind", "calls", "contains", "function", "class",
    "parameter", "flows_to", "mutates", "returns", "path", "topNodes", "top_nodes",
    "importedBy", "imported_by", "incoming", "outgoing",
}


class EvidenceUnavailable(ValueError):
    def __init__(self, code, status="unavailable"):
        super().__init__(code)
        self.status = status


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()).hexdigest()


def producer_hash():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def safe_graph(root, value):
    path = Path(value)
    if not path.is_relative_to(GRAPH_ROOT) or ".." in path.parts:
        raise EvidenceUnavailable("GRAPH_PATH_NOT_CONFINED")
    file = local_path(root, path)
    if not file.is_file() or file.stat().st_size == 0:
        raise EvidenceUnavailable("GRAPH_UNAVAILABLE")
    return file


def graph_identity(file):
    info = file.stat()
    return [file.name, info.st_size, info.st_mtime_ns]


def working_status(repo, commit):
    head = git(repo, "rev-parse", "HEAD").decode().strip()
    chunks = git(repo, "--no-optional-locks", "status", "--porcelain=v1", "-z", "--untracked-files=all").split(b"\0")
    entries = []
    for chunk in chunks:
        if not chunk:
            continue
        path = chunk.decode("utf-8", "replace")
        candidate = path[3:] if len(path) > 3 and path[2] == " " else path
        if snapshot_path(candidate):
            entries.append(candidate)
    return head, sorted(set(entries)), digest([head, commit, sorted(set(entries))])


def published_snapshot(root, project, roots=()):
    if not isinstance(project, str) or not ID.fullmatch(project):
        raise EvidenceUnavailable("INVALID_PROJECT")
    overlay = read_projects(root)
    entry = next((item for item in overlay["projetos"] if item["id"] == project), None)
    state = read_state(root)
    record = state.get("projects", {}).get(project)
    if not entry or not record or not record.get("graph"):
        raise EvidenceUnavailable("PROJECT_OR_GRAPH_UNAVAILABLE")
    repo = Path(entry["path_externo"])
    if repo != repo.resolve(strict=True) or repo != Path(record["path"]):
        raise EvidenceUnavailable("PROJECT_PATH_CHANGED", "stale")
    if roots and not any(repo.is_relative_to(allowed) for allowed in roots):
        raise EvidenceUnavailable("PROJECT_OUTSIDE_AUTHORIZED_ROOT")
    commit = record["commit"]
    branch = record["branch"]
    ref = f"refs/heads/{branch}"
    actual = git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    head, dirty, tree = working_status(repo, commit)
    if actual != commit or head != commit or dirty:
        raise EvidenceUnavailable("CODE_REVISION_OR_WORKTREE_CHANGED", "stale")
    file = safe_graph(root, record["graph"])
    publication = load_publication(file.parent.parent)
    if not publication or publication.current.commit != commit or publication.current.branch != branch:
        raise EvidenceUnavailable("GRAPH_PUBLICATION_CHANGED", "stale")
    if generation_path(file.parent.parent, publication.current) != file.parent:
        raise EvidenceUnavailable("GRAPH_GENERATION_CHANGED", "stale")
    runtime = state.get("graph_runtime", {})
    command = graph_command(root)
    if not command:
        raise EvidenceUnavailable("CODEGRAPH_RUNTIME_UNAVAILABLE")
    runtime_stamp = graph_runtime_stamp(command)
    config_hash = graph_settings_stamp(root)
    if runtime.get("stamp") != runtime_stamp or runtime.get("settings") != config_hash:
        raise EvidenceUnavailable("CODEGRAPH_CONFIGURATION_OR_RUNTIME_CHANGED", "stale")
    snapshot = {
        "project_id": project, "repository_id": digest(str(repo)), "commit_sha": commit,
        "working_tree_hash": tree, "graph_revision": publication.current.generation,
        "index_timestamp": datetime.fromtimestamp(file.stat().st_mtime, timezone.utc).isoformat(),
        "engine_version": record["graph_version"], "config_hash": config_hash, "runtime_hash": runtime_stamp,
        "graph_identity": graph_identity(file),
    }
    return snapshot, (state, repo, file, publication, command)


def graph_call(root, command, db, name, symbols):
    if db.stat().st_size > 96_000_000:
        raise EvidenceUnavailable("GRAPH_EXCEEDS_QUERY_BUDGET", "partial")
    args = [name, "--db", str(db)]
    if name == "export":
        args.extend(("--format", "json", "--functions"))
    else:
        args.append("--json")
    if name == "cycles":
        args.append("--exclude-speculative")
    if name in {"query", "fn-impact", "dataflow"}:
        args.extend(("--depth", "2", "--", *symbols))
    if name == "deps":
        args.extend(("--", *symbols))
    value = json.loads(run_codegraph(command, root, *args, timeout=20))
    if not isinstance(value, (list, dict)) or isinstance(value, dict) and value.get("error"):
        raise EvidenceUnavailable("CODEGRAPH_RESULT_UNAVAILABLE", "partial")
    return value


def safe_fact(value, depth=0):
    if depth > 8:
        return None
    if isinstance(value, dict):
        return {key: safe_fact(item, depth + 1) for key, item in value.items()
                if key in SAFE_FACT_KEYS or key.isdigit()}
    if isinstance(value, list):
        if len(value) > MAX_FACTS:
            raise EvidenceUnavailable("EVIDENCE_EXCEEDS_ITEM_BUDGET", "partial")
        return [safe_fact(item, depth + 1) for item in value]
    if isinstance(value, str):
        return value if SYMBOL.fullmatch(value) and not Path(value).is_absolute() and ".." not in value.split("/") else None
    return value if type(value) in (int, bool, float) else None


def graph_sets(data):
    if not isinstance(data, dict) or not isinstance(data.get("nodes"), list) or not isinstance(data.get("edges"), list):
        raise EvidenceUnavailable("GRAPH_EXPORT_UNRECOGNIZED", "partial")
    nodes = {}
    for node in data["nodes"]:
        file = node.get("file")
        name = node.get("name")
        if isinstance(file, str) and permitted_path(file) and isinstance(name, str) and SYMBOL.fullmatch(name):
            nodes[node["id"]] = (file, node["kind"], name, node.get("line"))
    edges = {
        (nodes[edge["source"]][:3], nodes[edge["target"]][:3], edge["kind"])
        for edge in data["edges"] if edge["source"] in nodes and edge["target"] in nodes
    }
    if len(nodes) != len(data["nodes"]) or len(edges) < len(data["edges"]) and any(
        edge["source"] not in nodes or edge["target"] not in nodes for edge in data["edges"]
    ):
        raise EvidenceUnavailable("GRAPH_EXPORT_OUTSIDE_EVIDENCE_COVERAGE", "partial")
    symbols = {row[:3]: row[3] for row in nodes.values()}
    if len(symbols) != len(nodes):
        raise EvidenceUnavailable("GRAPH_EXPORT_AMBIGUOUS_SYMBOL_IDENTITY", "partial")
    return symbols, edges


def cycles(root, context, db):
    _, _, _, _, command = context
    raw = graph_call(root, command, db, "cycles", ())
    data = raw.get("cycles") if isinstance(raw, dict) else raw
    if not isinstance(data, list):
        return None
    result = set()
    for item in data:
        row = item.get("nodes") if isinstance(item, dict) else item
        if not isinstance(row, list) or not all(isinstance(part, str) and permitted_path(part) for part in row):
            return None
        if not row or isinstance(item, dict) and item.get("speculative") is True:
            continue
        ring = row[:-1] if row[0] == row[-1] else row
        if ring:
            result.add(min(tuple(ring[index:] + ring[:index]) for index in range(len(ring))))
    return result


def absent_symbols(root, command, db, candidates):
    if len(candidates) > 6:
        raise EvidenceUnavailable("DELTA_SYMBOL_LOOKUP_BUDGET_EXCEEDED", "partial")
    absent = []
    for file, kind, name in sorted(candidates):
        output = graph_call(root, command, db, "query", [name])
        matches = output.get("results") if isinstance(output, dict) else None
        if not isinstance(matches, list):
            raise EvidenceUnavailable("DELTA_SYMBOL_LOOKUP_UNAVAILABLE", "partial")
        if not any((row.get("file"), row.get("kind"), row.get("name")) == (file, kind, name)
                   for row in matches if isinstance(row, dict)):
            absent.append((file, kind, name))
    return absent


def delta(root, context, baseline, allowed_files):
    _, repo, current, publication, command = context
    previous = publication.previous
    if not baseline or not previous or previous.commit != baseline or previous.branch != publication.current.branch:
        raise EvidenceUnavailable("BASELINE_GENERATION_UNAVAILABLE", "partial")
    old = generation_path(current.parent.parent, previous) / "graph.db"
    old = safe_graph(root, str(old.relative_to(root)))
    before, old_edges = graph_sets(graph_call(root, command, old, "export", ()))
    after, new_edges = graph_sets(graph_call(root, command, current, "export", ()))
    old_cycles = cycles(root, context, old)
    new_cycles = cycles(root, context, current)
    changes = git_changes(repo, baseline, publication.current.commit)
    changed = sorted({path for item in changes for path in (item.path, item.old_path) if path})
    filtered = {
        "added_symbols": absent_symbols(root, command, old, after.keys() - before.keys()),
        "removed_symbols": absent_symbols(root, command, current, before.keys() - after.keys()),
        "added_dependencies": sorted(new_edges - old_edges),
        "removed_dependencies": sorted(old_edges - new_edges),
        "changed_files": changed,
        "out_of_scope_files": [path for path in changed if allowed_files
                               and not any(fnmatch.fnmatchcase(path, mask) for mask in allowed_files)],
    }
    if old_cycles is not None and new_cycles is not None:
        filtered["new_cycles"] = sorted(new_cycles - old_cycles)
        filtered["resolved_cycles"] = sorted(old_cycles - new_cycles)
    else:
        filtered["new_cycles"] = None
        filtered["resolved_cycles"] = None
    removed = {tuple(symbol) for symbol in filtered["removed_symbols"]}
    filtered["removed_symbols_with_callers"] = sorted({target for source, target, kind in old_edges
                                                        if kind == "calls" and target in removed and source in after})
    coverage = ["dependency_edges", "changed_files", "connected_symbols_checked_by_query"]
    if filtered["new_cycles"] is not None:
        coverage.append("cycles")
    return filtered, coverage, graph_identity(old)


def endpoint_labels(row):
    route = row.get("route") or row.get("normalized_route") or row.get("address")
    method = row.get("method") or row.get("verb")
    return (route, f"{method} {route}" if method and route else None)


def cross_repo(root, project, state, roots, endpoints=()):
    from .__main__ import catalog_key

    records = state["projects"]
    if state.get("catalog_key") != catalog_key(root, records):
        raise EvidenceUnavailable("INTEGRATION_CATALOG_STALE", "stale")
    entries = state.get("catalog", {}).get("integrations", [])
    matches = []
    participants = {project}
    for edge in entries:
        pair = {edge["consumer"]["project"], edge["provider"]["project"]}
        if project in pair and (not endpoints or set(endpoints).intersection(endpoint_labels(edge))):
            matches.append(edge)
            participants.update(pair)
    if endpoints and not set(endpoints) <= {label for edge in matches for label in endpoint_labels(edge)}:
        raise EvidenceUnavailable("CROSS_REPO_TARGET_UNRESOLVED", "partial")
    revisions = {name: published_snapshot(root, name, roots)[0]["commit_sha"] for name in sorted(participants)}
    facts = []
    for edge in matches:
        if any(item["revision"] != revisions[item["project"]] for item in edge["evidence"]):
            raise EvidenceUnavailable("CROSS_REPO_REVISION_MISMATCH", "stale")
        facts.append({key: edge[key] for key in ("id", "protocol", "consumer", "provider", "status", "approval", "evidence")})
    return facts, revisions


def fact_paths(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key in {"file", "path", "module", "name"} and isinstance(child, str) and permitted_path(child):
                yield child
            elif isinstance(child, (dict, list)):
                yield from fact_paths(child)
    elif isinstance(value, list):
        for child in value:
            yield from fact_paths(child)


def architecture(root, context, scope, queries):
    from .integrations import parser_stamp

    state, repo, db, publication, command = context
    facts = {}
    targets = set(scope.get("target_files", []))
    endpoints = scope.get("endpoints", [])
    if endpoints:
        row = state.get("observations", {}).get(scope["project"], {})
        expected = hashlib.sha256(json.dumps([str(repo), publication.current.commit, parser_stamp(root), 2]).encode()).hexdigest()
        if row.get("key") != expected:
            raise EvidenceUnavailable("ENDPOINT_OBSERVATIONS_STALE", "stale")
        data = row["data"]
        observations = [*data.get("endpoints", []), *data.get("protocols", [])]
        for endpoint in endpoints:
            files = {item["file"] for item in observations if endpoint in endpoint_labels(item)}
            if not files:
                raise EvidenceUnavailable("ENDPOINT_TARGET_UNRESOLVED", "partial")
            targets.update(files)
    modules = scope.get("target_modules", [])
    if modules or not any(scope.get(key) for key in SITE_TARGETS):
        queries.append("map")
        structure = graph_call(root, command, db, "map", ())
        if modules:
            paths = set(fact_paths(structure))
            for module in modules:
                prefix = module.replace(".", "/").rstrip("/")
                matches = {file for file in paths if file == module or file.startswith(prefix + "/")
                           or "/" + prefix + "/" in file}
                if not matches:
                    raise EvidenceUnavailable("MODULE_TARGET_UNRESOLVED", "partial")
                targets.update(matches)
        else:
            facts["map"] = safe_fact(structure)
    if len(targets) > MAX_SELECTORS:
        raise EvidenceUnavailable("EVIDENCE_EXCEEDS_ITEM_BUDGET", "partial")
    for target in sorted(targets):
        if not permitted_path(target):
            raise EvidenceUnavailable("FILE_TARGET_INVALID")
        queries.append("deps")
        dependencies = graph_call(root, command, db, "deps", [target])
        # CodeGraph can return an empty result for an unknown path.
        if not dependencies or target not in set(fact_paths(dependencies)):
            raise EvidenceUnavailable("FILE_TARGET_UNRESOLVED", "partial")
        facts[target] = safe_fact(dependencies)
    for hint in sorted(set(scope.get("target_hints", [])) | set(scope.get("symbols", []))):
        queries.append("query")
        match = graph_call(root, command, db, "query", [hint])
        if not isinstance(match, dict) or not match.get("results"):
            raise EvidenceUnavailable("HINT_TARGET_UNRESOLVED", "partial")
        if targets and not targets.intersection(fact_paths(match["results"])):
            raise EvidenceUnavailable("SYMBOL_OUTSIDE_TARGET_FILES", "partial")
        facts[hint] = safe_fact(match)
    if not facts or any(not value for value in facts.values()):
        raise EvidenceUnavailable("CODEGRAPH_RESULT_SCHEMA_UNRECOGNIZED", "partial")
    return facts


def result_id(result):
    return digest({key: value for key, value in result.items() if key not in {"evidence_id", "cache_hit"}})


def result_for(root, project, mode, targets, baseline=None, persist=False, roots=(), allowed_files=(),
               *, selectors=None, comparison_scope=None, read_cache=True):
    scope = {"project": project, "symbols": sorted(set(targets)), "baseline": baseline,
             "allowed_files": sorted(set(allowed_files)),
             **{key: sorted(set(selectors[key])) for key in SITE_TARGETS if selectors and selectors.get(key)}}
    if comparison_scope == "release":
        scope["comparison_scope"] = comparison_scope
    result = {"schema_version": "1.0", "mode": mode, "scope": scope, "snapshot": None,
              "status": "unavailable", "facts": None, "coverage": {"supported": [], "limitations": []},
              "provenance": {"engine": "@optave/codegraph", "queries": [], "generated_at": timestamp(),
                             "producer_hash": producer_hash()},
              "cache_hit": False}
    try:
        snapshot, context = published_snapshot(root, project, roots)
        state, _, db, publication, command = context
        result["snapshot"] = snapshot
        baseline_setting = None
        if mode in DELTA_MODES and baseline and publication.previous and publication.previous.commit == baseline:
            previous = generation_path(db.parent.parent, publication.previous) / "graph.db"
            if previous.is_file():
                baseline_setting = [publication.previous.generation, graph_identity(previous)]
        peers = cross_repo(root, project, state, roots, scope.get("endpoints", [])) if mode == "cross_repo" else None
        cache_key = digest([producer_hash(), snapshot, mode, scope, baseline_setting, peers[1] if peers else None,
                            state.get("catalog_key") if peers else None])
        ref = CACHE / f"{cache_key}.json"
        cached_file = local_path(root, ref)
        if read_cache and cached_file.is_file():
            try:
                cached = open_claim(root, ref.as_posix())
            except (OSError, ValueError):
                cached = {}
            if cached.get("status") == "complete" and cached.get("provenance", {}).get("query_fingerprint") == cache_key:
                return {**cached, "cache_hit": True}
        result["provenance"]["query_fingerprint"] = cache_key
        queries = result["provenance"]["queries"]
        if mode in DELTA_MODES:
            queries.extend(["export --functions", "cycles", "query (verify changes in connected symbols)"])
            facts, capabilities, prior = delta(root, context, baseline, allowed_files)
            result["provenance"]["baseline_graph_identity"] = prior
            result["coverage"]["limitations"] = [
                "standalone_symbols_signatures_boundaries_and_dead_code_not_covered_by_export",
            ]
        elif mode == "cross_repo":
            facts, revisions = peers
            capabilities = ["bootstrap_catalog"]
            queries.append("bootstrap_catalog")
            result["provenance"]["peer_revisions"] = revisions
            result["coverage"]["limitations"] = ["no_claim_about_unobserved_or_undeclared_links"]
        elif mode == "architecture_analysis":
            facts = architecture(root, context, scope, queries)
            capabilities = [mode]
        elif mode in SYMBOL_MODES:
            if not targets:
                raise EvidenceUnavailable("TARGET_SYMBOL_REQUIRED", "partial")
            if mode == "dataflow":
                queries.append("stats")
                stats = graph_call(root, command, db, "stats", ())
                kinds = stats.get("edges", {}).get("byKind", {}) if isinstance(stats, dict) else {}
                if not any(kinds.get(kind, 0) for kind in ("flows_to", "returns", "mutates")):
                    raise EvidenceUnavailable("DATAFLOW_COVERAGE_UNVERIFIED", "partial")
            queries.extend([MODES[mode]] * len(scope["symbols"]))
            facts = {}
            for symbol in scope["symbols"]:
                raw = graph_call(root, command, db, MODES[mode], [symbol])
                if MODES[mode] == "query" and (not isinstance(raw, dict) or not raw.get("results")):
                    raise EvidenceUnavailable("SYMBOL_NOT_FOUND_IN_SCOPE", "partial")
                facts[symbol] = safe_fact(raw)
            if not all(value for value in facts.values()):
                raise EvidenceUnavailable("SYMBOL_OR_RESULT_UNRESOLVED", "partial")
            capabilities = [mode]
        else:
            queries.append(MODES[mode])
            raw = graph_call(root, command, db, MODES[mode], ())
            facts = safe_fact(raw)
            if isinstance(raw, dict) and raw and not facts:
                raise EvidenceUnavailable("CODEGRAPH_RESULT_SCHEMA_UNRECOGNIZED", "partial")
            capabilities = [mode]
        if len(json.dumps(facts)) > 20_000:
            raise EvidenceUnavailable("EVIDENCE_EXCEEDS_RESPONSE_BUDGET", "partial")
        after, _ = published_snapshot(root, project, roots)
        if after != snapshot:
            raise EvidenceUnavailable("SNAPSHOT_CHANGED_DURING_QUERY", "stale")
        result.update(status="complete", facts=facts)
        result["coverage"]["supported"] = capabilities
        if persist:
            persist_claim(root, ref, result)
    except EvidenceUnavailable as error:
        result["status"] = error.status
        result["coverage"]["limitations"].append(str(error))
    except (OSError, ValueError, KnowledgeRefreshError, KeyError, TypeError):
        result["status"] = "failed"
        result["coverage"]["limitations"].append("EVIDENCE_PROVIDER_FAILED")
    result["evidence_id"] = result_id(result)
    return result


def persist_claim(root, ref, result):
    file = local_path(root, ref)
    existing = list(file.parent.glob("*.json")) if file.parent.exists() else []
    if len(existing) >= MAX_CACHE and not file.exists():
        result["coverage"]["limitations"].append("EVIDENCE_CACHE_FULL")
        return
    payload = {**result, "evidence_ref": ref.as_posix()}
    payload["evidence_id"] = result_id(payload)
    write_atomic(file, json.dumps(payload, ensure_ascii=True) + "\n")
    result["evidence_ref"] = ref.as_posix()


def open_claim(root, ref):
    path = Path(ref)
    if path.parent != CACHE or not path.name.endswith(".json") or not FINGERPRINT.fullmatch(path.stem):
        raise EvidenceUnavailable("INVALID_EVIDENCE_REFERENCE")
    file = local_path(root, path)
    if not file.is_file() or file.stat().st_size > 32_768:
        raise EvidenceUnavailable("EVIDENCE_REFERENCE_UNAVAILABLE")
    obj = json.loads(file.read_text(encoding="utf-8"))
    if not isinstance(obj, dict) or obj.get("evidence_ref") != ref or obj.get("evidence_id") != result_id(obj):
        raise EvidenceUnavailable("EVIDENCE_INTEGRITY_MISMATCH")
    return obj


def verify(root, claim, expected):
    try:
        evidence = open_claim(root, claim) if isinstance(claim, str) else claim
        if not isinstance(evidence, dict) or evidence.get("schema_version") != "1.0" or evidence.get("evidence_id") != result_id(evidence):
            return "graph_evidence_invalid"
        if evidence.get("provenance", {}).get("producer_hash") != producer_hash():
            return "graph_evidence_stale"
        if evidence.get("mode") != expected["mode"] or evidence.get("scope", {}).get("project") != expected["project"]:
            return "graph_evidence_scope_mismatch"
        if evidence.get("status") != "complete" or evidence.get("facts") is None or not evidence.get("coverage", {}).get("supported"):
            return "graph_evidence_unavailable"
        current, context = published_snapshot(root, expected["project"])
        if current != evidence.get("snapshot"):
            return "graph_evidence_stale"
        scope = evidence["scope"]
        if expected.get("commit") and current["commit_sha"] != expected["commit"]:
            return "graph_evidence_scope_mismatch"
        if expected.get("symbols") and not set(expected["symbols"]) <= set(scope.get("symbols", [])):
            return "graph_evidence_scope_mismatch"
        selectors = SITE_TARGETS if evidence["mode"] == "architecture_analysis" else (
            ("endpoints",) if evidence["mode"] == "cross_repo" else ()
        )
        if any(not set(expected.get(key, [])) <= set(scope.get(key, [])) for key in selectors):
            return "graph_evidence_scope_mismatch"
        if expected.get("baseline") and scope.get("baseline") != expected["baseline"]:
            return "graph_evidence_scope_mismatch"
        if evidence["mode"] == "cross_repo":
            links, peers = cross_repo(root, expected["project"], context[0], (), scope.get("endpoints", []))
            if expected.get("modes") and not links:
                return "graph_evidence_partial"
            if evidence["provenance"].get("peer_revisions") != peers or digest(evidence["facts"]) != digest(links):
                return "graph_evidence_stale"
        elif expected.get("replay") and evidence["mode"] not in DELTA_MODES:
            observed = result_for(root, expected["project"], evidence["mode"], scope["symbols"],
                                  selectors=scope, read_cache=False)
            if observed["status"] != "complete" or digest(observed["facts"]) != digest(evidence["facts"]):
                return "graph_evidence_integrity_mismatch"
        if evidence["mode"] in DELTA_MODES:
            release = expected.get("comparison_scope") == "release"
            if release != (scope.get("comparison_scope") == "release"):
                return "graph_evidence_scope_mismatch"
            allowlist = expected.get("allowed_files", [])
            if release and not expected.get("baseline"):
                return "graph_evidence_scope_mismatch"
            if sorted(set(allowlist)) != scope.get("allowed_files"):
                return "graph_evidence_scope_mismatch"
            facts = evidence["facts"]
            if not isinstance(facts, dict) or "new_cycles" not in facts or facts["new_cycles"] is None:
                return "graph_evidence_partial"
            if facts.get("out_of_scope_files") or facts.get("new_cycles") or facts.get("removed_symbols_with_callers"):
                return "plan_drift_detected"
            previous = context[3].previous
            if not previous or previous.commit != scope.get("baseline"):
                return "graph_evidence_stale"
            prior = generation_path(context[2].parent.parent, previous) / "graph.db"
            if evidence["provenance"].get("baseline_graph_identity") != graph_identity(prior):
                return "graph_evidence_stale"
            changes = git_changes(context[1], previous.commit, current["commit_sha"])
            paths = sorted({path for item in changes for path in (item.path, item.old_path) if path})
            if paths != facts.get("changed_files") or not release and any(
                not any(fnmatch.fnmatchcase(path, mask) for mask in allowlist) for path in paths
            ):
                return "plan_drift_detected"
            if expected.get("replay"):
                observed, _, _ = delta(root, context, scope["baseline"], allowlist)
                if digest(observed) != digest(facts):
                    return "graph_evidence_integrity_mismatch"
        return "allowed"
    except EvidenceUnavailable as error:
        return "graph_evidence_stale" if error.status == "stale" else "graph_evidence_unavailable"
    except (OSError, ValueError, KnowledgeRefreshError, KeyError, TypeError):
        return "graph_evidence_unavailable"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["collect", "verify"])
    parser.add_argument("--project")
    parser.add_argument("--mode", choices=MODES, action="append")
    parser.add_argument("--symbol", action="append", default=[])
    parser.add_argument("--baseline")
    parser.add_argument("--target-file", action="append", default=[])
    parser.add_argument("--target-module", action="append", default=[])
    parser.add_argument("--endpoint", action="append", default=[])
    parser.add_argument("--target-hint", action="append", default=[])
    parser.add_argument("--comparison-scope", choices=["release"])
    parser.add_argument("--allow-root", action="append", default=[], type=Path)
    parser.add_argument("--allowed-file", action="append", default=[])
    parser.add_argument("--persist", action="store_true", help="store evidence only with prior R-009 consent")
    args = parser.parse_args(argv)
    if args.action == "verify":
        try:
            request = json.loads(sys.stdin.readline(65536))
            reason = verify(ROOT, request.get("claim"), request["expected"])
        except (OSError, ValueError, KeyError, TypeError):
            reason = "graph_evidence_invalid"
        print(json.dumps({"canAdvance": reason == "allowed", "reasonCode": reason}))
        return 0
    selectors = dict(zip(SITE_TARGETS, (args.target_file, args.target_module, args.endpoint, args.target_hint)))
    routing_source = ROOT / "tools/headless-governance-runner/src"
    # Load the same standalone module as the receipt server in an exported bundle.
    from runpy import run_path

    validate_scope = run_path(str(routing_source / "governance_runner/routing/graph_policy.py"))["validate_scope"]
    try:
        validate_scope({"project": args.project, "symbols": args.symbol,
                        "baseline": args.baseline, "allowed_files": args.allowed_file, **selectors})
    except ValueError as error:
        parser.error(str(error))
    if (not args.project or not args.mode or not args.allow_root
            or any(not SYMBOL.fullmatch(symbol) or symbol.startswith("-") for symbol in args.symbol)
            or args.baseline and not SHA.fullmatch(args.baseline)
            or any(not permitted_path(mask.replace("*", "x").replace("?", "x")) for mask in args.allowed_file)):
        parser.error("collect requires a project, authorized roots, modes and valid scope inputs")
    try:
        roots = tuple(path.resolve(strict=True) for path in args.allow_root)
    except OSError:
        parser.error("authorized root unavailable")
    results = [result_for(ROOT, args.project, mode, args.symbol, args.baseline, args.persist, roots, args.allowed_file,
                          selectors=selectors, comparison_scope=args.comparison_scope)
               for mode in dict.fromkeys(args.mode)]
    print(json.dumps(results[0] if len(results) == 1 else results, ensure_ascii=True))
    return int(any(result["status"] != "complete" for result in results))


if __name__ == "__main__":
    raise SystemExit(main())
