"""Read structural evidence from the existing CodeGraph publications."""

from __future__ import annotations

import ast
from collections import Counter
from functools import lru_cache

import argparse
import fnmatch
import hashlib
import json
import os
import shutil
import tempfile
from contextvars import ContextVar
from time import monotonic
from contextlib import ExitStack, contextmanager
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "deploy/local-chat-gateway/src"))

from local_chat_gateway.knowledge_refresh import (
    KnowledgeRefreshError, _backup_index, _publication_lock, _validate_index, generation_path, git, git_changes,
    load_publication, permitted_path, snapshot_source,
)
from local_chat_gateway.project_overlay import OverlayError

from .projects import (GRAPH_ROOT, graph_command, graph_config, graph_runtime_stamp, graph_settings_stamp,
                       indexable_blob, run_codegraph, snapshot_path)
from .storage import local_path, read_projects, read_state, write_atomic


MODES = {
    "context_grounding": "query", "impact_analysis": "fn-impact", "call_chain": "query",
    "dataflow": "dataflow", "architecture_analysis": "map", "cross_repo": None,
    "structural_delta": "export", "migration_validation": "export", "index_health": "stats",
}
SYMBOL_MODES = {"context_grounding", "impact_analysis", "call_chain", "dataflow"}
DELTA_MODES = {"structural_delta", "migration_validation"}
CACHE = Path(".context/bootstrap/evidence")
PINS = Path(".context/bootstrap/baselines")
REPLAY_BUDGET_SECONDS = 145
_deadline = ContextVar("graph_evidence_deadline", default=None)
_verification_indexes = ContextVar("graph_verification_indexes", default=None)
MAX_PINS = 32
MAX_PIN_BYTES = 512 * 1024 * 1024
MAX_SNAPSHOT_BYTES = 128 * 1024 * 1024
MAX_SNAPSHOT_FILES = 20_000
TRACE = re.compile(r"[a-zA-Z0-9._-]{1,128}")
PLAN = re.compile(r"docs/plans/(?:implementation|governance)/[a-zA-Z0-9._-]+[.]md")
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SYMBOL = re.compile(r"[A-Za-z0-9_$.:/@#<>-]{1,200}")
SHA = re.compile(r"[a-f0-9]{40}(?:[a-f0-9]{24})?")
FINGERPRINT = re.compile(r"[a-f0-9]{64}")
MAX_CACHE = 128
MAX_FACTS = 100
INCONCLUSIVE_RESULTS = {
    "SYMBOL_NOT_FOUND_IN_SCOPE", "SYMBOL_OR_RESULT_UNRESOLVED", "FILE_TARGET_UNRESOLVED",
    "MODULE_TARGET_UNRESOLVED", "HINT_TARGET_UNRESOLVED", "SYMBOL_OUTSIDE_TARGET_FILES",
    "CROSS_REPO_TARGET_UNRESOLVED",
}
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
    def __init__(self, code, status="unavailable", *, symbol=None):
        super().__init__(code)
        self.status = status
        self.symbol = symbol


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
    # YAML/JSON receipts cross JavaScript; nanosecond timestamps exceed its safe integer range.
    return [file.name, info.st_size, str(info.st_mtime_ns)]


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


def published_snapshot(root, project, roots=(), *, allow_worktree=False):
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
        if not allow_worktree:
            raise EvidenceUnavailable("CODE_REVISION_OR_WORKTREE_CHANGED", "stale")
        checked_out = git(repo, "symbolic-ref", "--quiet", "HEAD").decode().strip()
        if not checked_out.startswith("refs/heads/") or git(
            repo, "rev-parse", "--verify", "--end-of-options", checked_out + "^{commit}"
        ).decode().strip() != head:
            raise EvidenceUnavailable("WORKTREE_BRANCH_UNVERIFIED", "stale")
        if git(repo, "merge-base", commit, head).decode().strip() != commit:
            raise EvidenceUnavailable("WORKTREE_OUTSIDE_PUBLICATION_HISTORY", "stale")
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
        "snapshot_kind": "published",
        "working_tree_hash": tree, "graph_revision": publication.current.generation,
        "index_timestamp": datetime.fromtimestamp(file.stat().st_mtime, timezone.utc).isoformat(),
        "engine_version": record["graph_version"], "config_hash": config_hash, "runtime_hash": runtime_stamp,
        "graph_identity": graph_identity(file),
    }
    return snapshot, (state, repo, file, publication, command)


def tracked_changes(repo, baseline):
    changed = git(repo, "--no-optional-locks", "diff", "--name-only", "--no-renames", "-z",
                  "--no-ext-diff", "--no-textconv", baseline, "--")
    added = git(repo, "ls-files", "--others", "--exclude-standard", "-z")
    return sorted({path.decode("utf-8") for raw in (changed, added) for path in raw.split(b"\0") if path})


def capture_worktree(repo, destination=None):
    names = git(repo, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    manifest = {}
    size = 0
    for name in sorted(set(names.split(b"\0")) - {b""}):
        relative = name.decode("utf-8")
        if not snapshot_path(relative):
            continue
        file = repo / relative
        if not file.exists() and not file.is_symlink():
            continue
        if file.is_symlink() or file.resolve(strict=True) != file:
            raise EvidenceUnavailable("WORKTREE_PATH_NOT_CONFINED")
        if not file.is_file():
            continue
        with file.open("rb") as stream:
            content = stream.read(2_097_153)
        if file.is_symlink() or file.resolve(strict=True) != file:
            raise EvidenceUnavailable("WORKTREE_CHANGED_DURING_CAPTURE", "stale")
        if not indexable_blob(content):
            continue
        size += len(content)
        if size > MAX_SNAPSHOT_BYTES or len(manifest) >= MAX_SNAPSHOT_FILES:
            raise EvidenceUnavailable("WORKTREE_EXCEEDS_SNAPSHOT_BUDGET", "partial")
        manifest[relative] = hashlib.sha256(content).hexdigest()
        if destination is not None:
            copy = destination / relative
            copy.parent.mkdir(parents=True, exist_ok=True)
            copy.write_bytes(content)
    return manifest, size


def snapshot_state(root, project, roots=(), *, working_tree=True, source=None):
    snapshot, context = published_snapshot(root, project, roots, allow_worktree=working_tree)
    _, repo, _, publication, _ = context
    head, _, _ = working_status(repo, publication.current.commit)
    changes = tracked_changes(repo, publication.current.commit) if working_tree else []
    if not working_tree or head == publication.current.commit and not changes:
        return snapshot, context
    content, size = capture_worktree(repo, source)
    # Git status by itself cannot detect content changes to an already-dirty file.
    identity = digest([head, content, changes])
    return {**snapshot, "commit_sha": head, "working_tree_hash": identity, "snapshot_kind": "working_tree",
            "graph_revision": identity, "graph_identity": [identity, size, len(content)]}, context


def graph_timeout(limit):
    deadline = _deadline.get()
    remaining = limit if deadline is None else min(limit, deadline - monotonic())
    if remaining < 1:
        raise EvidenceUnavailable("GRAPH_VERIFICATION_BUDGET_EXCEEDED", "partial")
    return remaining


def build_index(root, context, stage, source, *, seed=None):
    _, repo, _, _, command = context
    stack = next((row.get("stack") for row in read_projects(root)["projetos"]
                  if Path(row["path_externo"]) == repo), None)
    config = graph_config(root, source, stack)
    (source / ".codegraphrc.json").write_text(json.dumps(config), encoding="utf-8")
    db = stage / "graph.db"
    if seed is not None:
        _backup_index(seed, db)
    args = ["build", source.name, "--db", db.name]
    if seed is None:
        args.append("--no-incremental")
    run_codegraph(command, stage, *args, timeout=graph_timeout(120))
    _validate_index(db)
    return db


def prepare_worktree(root, project, roots, snapshot, context, stack):
    if snapshot["snapshot_kind"] == "published":
        return context
    shared = _verification_indexes.get()
    key = (str(root), snapshot["repository_id"], snapshot["working_tree_hash"])
    if shared:
        stack, indexes = shared
        if key in indexes:
            return indexes[key]
    stage = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="dac-working-graph-"))).resolve()
    source = stage / "source"
    source.mkdir()
    copied, _ = snapshot_state(root, project, roots, source=source)
    if copied != snapshot:
        raise EvidenceUnavailable("WORKTREE_CHANGED_DURING_CAPTURE", "stale")
    state, repo, published, publication, command = context
    changes = tracked_changes(repo, publication.current.commit)
    # A full build makes removals, renames and configuration changes independent of stale file hashes.
    deletion_or_config = any(snapshot_path(path) and (
        not (source / path).is_file() or path == ".codegraphrc.json") for path in changes)
    db = build_index(root, context, stage, source, seed=None if deletion_or_config else published)
    result = state, repo, db, publication, command
    if shared:
        indexes[key] = result
    return result


def approved_plan(root, ref):
    if not isinstance(ref, str) or not PLAN.fullmatch(ref):
        raise EvidenceUnavailable("BASELINE_PLAN_INVALID")
    from yaml import YAMLError, load
    from .storage import UniqueKeysLoader

    file = local_path(root, Path(ref))
    if not file.is_file() or file.stat().st_size > 128 * 1024:
        raise EvidenceUnavailable("BASELINE_PLAN_INVALID")
    parts = file.read_text(encoding="utf-8").split("---", 2)
    try:
        metadata = load(parts[1], Loader=UniqueKeysLoader) if len(parts) == 3 and not parts[0].strip() else None
    except YAMLError as error:
        raise EvidenceUnavailable("BASELINE_PLAN_INVALID") from error
    if not isinstance(metadata, dict) or str(metadata.get("status")).lower() not in {"approved", "in_progress"} or (
        metadata.get("plan_ref") != ref or metadata.get("approved") is False
    ):
        raise EvidenceUnavailable("BASELINE_PLAN_NOT_APPROVED")
    return metadata


def pin_location(root, project, trace, plan_ref, batch_id=None):
    if not isinstance(trace, str) or not TRACE.fullmatch(trace):
        raise EvidenceUnavailable("BASELINE_TRACE_INVALID")
    if plan_ref != "release" and (not isinstance(plan_ref, str) or not PLAN.fullmatch(plan_ref)):
        raise EvidenceUnavailable("BASELINE_PLAN_INVALID")
    if batch_id is not None and (not isinstance(batch_id, str) or len(batch_id) > 48 or not ID.fullmatch(batch_id)):
        raise EvidenceUnavailable("BASELINE_BATCH_SCOPE_INVALID")
    key = [project, trace, plan_ref]
    if batch_id:
        key.append(batch_id)
    return local_path(root, PINS / digest(key))


def file_sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def plan_binding(root, plan_ref, project, trace, baseline, *, batch_id=None):
    if plan_ref == "release":
        if batch_id:
            raise EvidenceUnavailable("BASELINE_SCOPE_MISMATCH")
        return {"workflow": "WORKFLOW-RELEASE-READINESS", "allowed_files": [], "plan_scope_sha256": "release"}
    from tools.plan_lineage_query.schema import validate_plan_v2_frontmatter

    metadata = approved_plan(root, plan_ref)
    if validate_plan_v2_frontmatter(metadata, plan_ref, root) or metadata.get("approved") is not True or (
        metadata.get("plan_type") != "implementation" or metadata.get("workflow_trace_id") != trace
        or not metadata.get("workflow_id")
    ):
        raise EvidenceUnavailable("BASELINE_PLAN_SCOPE_INVALID")
    binding = {"project": metadata.get("project"), "baseline": metadata.get("baseline"),
               "allowed_files": metadata.get("allowed_files")}
    if project != binding["project"]:
        peers = metadata.get("affected_projects", {})
        member = peers.get(project) if isinstance(peers, dict) else None
        binding = {**member, "project": project} if isinstance(member, dict) else {}
    allowlist = binding.get("allowed_files")
    if binding.get("project") != project or binding.get("baseline") != baseline or not isinstance(allowlist, list) or (
        not allowlist or len(allowlist) > 64 or any(not isinstance(mask, str) or
            not permitted_path(mask.replace("*", "x").replace("?", "x")) for mask in allowlist)
    ):
        raise EvidenceUnavailable("BASELINE_PLAN_SCOPE_INVALID")
    if batch_id:
        if metadata["workflow_id"] != "WORKFLOW-FRAMEWORK-MIGRATION":
            raise EvidenceUnavailable("BASELINE_BATCH_SCOPE_INVALID")
        batches = metadata.get("migration_batches", [])
        matches = [batch for batch in batches if isinstance(batch, dict) and batch.get("id") == batch_id] if isinstance(batches, list) else []
        files = matches[0].get("target_files", []) if len(matches) == 1 else []
        if not files or any(not permitted_path(path) or not any(fnmatch.fnmatchcase(path, mask)
                                                               for mask in allowlist) for path in files):
            raise EvidenceUnavailable("BASELINE_BATCH_SCOPE_INVALID")
        allowlist = files
    authorized = sorted(set(allowlist))
    return {"workflow": metadata["workflow_id"], "allowed_files": authorized,
            "plan_scope_sha256": digest([plan_ref, metadata["workflow_id"], trace, project,
                                         baseline, batch_id, authorized])}


def worktree_changes_digest(repo, baseline):
    manifest = {}
    size = 0
    paths = tracked_changes(repo, baseline)
    if len(paths) > MAX_SNAPSHOT_FILES:
        raise EvidenceUnavailable("WORKTREE_EXCEEDS_SNAPSHOT_BUDGET", "partial")
    for relative in paths:
        if not permitted_path(relative):
            raise EvidenceUnavailable("WORKTREE_PATH_NOT_CONFINED")
        file = repo / relative
        if file.is_symlink() or file.resolve() != file:
            raise EvidenceUnavailable("WORKTREE_PATH_NOT_CONFINED")
        if file.is_file():
            size += file.stat().st_size
            if size > MAX_SNAPSHOT_BYTES:
                raise EvidenceUnavailable("WORKTREE_EXCEEDS_SNAPSHOT_BUDGET", "partial")
            manifest[relative] = file_sha256(file)
        else:
            manifest[relative] = None
    return manifest


def retain_baseline(root, project, baseline, trace, plan_ref, roots, *, consent=False, release=False, batch_id=None):
    if not consent:
        raise EvidenceUnavailable("BASELINE_CONSENT_REQUIRED")
    snapshot, context = published_snapshot(root, project, roots, allow_worktree=True)
    folder = pin_location(root, project, trace, plan_ref, batch_id)
    folder.parent.mkdir(parents=True, exist_ok=True)
    state, repo, published, publication, _ = context
    identity = {key: snapshot[key] for key in ("repository_id", "config_hash", "runtime_hash")}
    if release:
        with _publication_lock(folder.parent):
            if folder.is_dir() and not folder.is_symlink():
                meta = json.loads((folder / "pin.json").read_text(encoding="utf-8"))
                if meta["project"] != project or meta["repository_id"] != identity["repository_id"] or meta["baseline"] != baseline:
                    raise EvidenceUnavailable("BASELINE_SCOPE_MISMATCH")
                shutil.rmtree(folder)
        return {"released": True, "project": project}
    if not isinstance(baseline, str) or not SHA.fullmatch(baseline) or (
        git(repo, "merge-base", baseline, "HEAD").decode().strip() != baseline
    ):
        raise EvidenceUnavailable("BASELINE_OUTSIDE_PUBLICATION_HISTORY")
    authorization = plan_binding(root, plan_ref, project, trace, baseline, batch_id=batch_id)
    binding = {"project": project, "baseline": baseline, "workflow_trace_id": trace, "plan_ref": plan_ref,
               **authorization, **identity}
    if batch_id:
        binding["batch_id"] = batch_id
    with _publication_lock(folder.parent):
        if folder.exists():
            baseline_database(root, context, snapshot, {"project": project, "baseline": baseline,
                              "workflow_trace_id": trace, "plan_ref": plan_ref, "batch_id": batch_id,
                              "workflow": authorization["workflow"], "allowed_files": authorization["allowed_files"]})
            return {"pinned": True, **binding}
        pins = list(folder.parent.glob("*/graph.db"))
        if len(pins) >= MAX_PINS:
            raise EvidenceUnavailable("BASELINE_STORAGE_LIMIT")
        with tempfile.TemporaryDirectory(prefix=".pin-", dir=folder.parent) as directory:
            stage = Path(directory).resolve()
            payload = stage / "pin"
            payload.mkdir()
            candidates = [revision for revision in (publication.current, publication.previous)
                          if revision and revision.commit == baseline]
            if batch_id:
                current, _ = snapshot_state(root, project, roots)
                original = worktree_changes_digest(repo, baseline)
                with ExitStack() as stack:
                    working = prepare_worktree(root, project, roots, current, context, stack)
                    _backup_index(working[2], payload / "graph.db")
                if snapshot_state(root, project, roots)[0] != current or worktree_changes_digest(repo, baseline) != original:
                    raise EvidenceUnavailable("WORKTREE_CHANGED_DURING_CAPTURE", "stale")
                binding["batch_start"] = {"snapshot": current, "files": original}
                binding["batch_start_sha256"] = digest(binding["batch_start"])
            elif candidates:
                source_db = generation_path(published.parent.parent, candidates[0]) / "graph.db"
                safe_graph(root, source_db.relative_to(root))
                _backup_index(source_db, payload / "graph.db")
            else:
                source = snapshot_source(repo, baseline, stage, permit=snapshot_path, filter_blob=indexable_blob)
                index = build_index(root, context, stage, source)
                _backup_index(index, payload / "graph.db")
            _validate_index(payload / "graph.db")
            if sum(file.stat().st_size for file in pins) + (payload / "graph.db").stat().st_size > MAX_PIN_BYTES:
                raise EvidenceUnavailable("BASELINE_STORAGE_LIMIT")
            write_atomic(payload / "pin.json", json.dumps(
                {**binding, "graph_sha256": file_sha256(payload / "graph.db")}, sort_keys=True))
            os.rename(payload, folder)
    return {"pinned": True, **binding}


def baseline_database(root, context, snapshot, scope):
    state, _, _, publication, _ = context
    baseline = scope["baseline"]
    project = scope["project"]
    trace, plan_ref = scope.get("workflow_trace_id"), scope.get("plan_ref")
    if trace or plan_ref:
        plan_ref = plan_ref or ("release" if scope.get("comparison_scope") == "release" else None)
        folder = pin_location(root, project, trace, plan_ref, scope.get("batch_id"))
        if not folder.is_dir():
            raise EvidenceUnavailable("BASELINE_PIN_REQUIRED", "partial")
        meta = json.loads(local_path(root, folder.relative_to(root) / "pin.json").read_text(encoding="utf-8"))
        db_hash = meta.pop("graph_sha256", None)
        batch_id = scope.get("batch_id")
        if batch_id:
            captured = meta.pop("batch_start", None)
            if meta.pop("batch_id", None) != batch_id or not isinstance(captured, dict) or (
                meta.pop("batch_start_sha256", None) != digest(captured)
            ):
                raise EvidenceUnavailable("BASELINE_BATCH_SCOPE_INVALID")
        authorized = plan_binding(root, plan_ref, project, trace, baseline, batch_id=batch_id)
        if "allowed_files" in scope and sorted(set(scope["allowed_files"])) != authorized["allowed_files"] or (
            scope.get("workflow") and scope["workflow"] != authorized["workflow"]
        ):
            raise EvidenceUnavailable("BASELINE_PLAN_SCOPE_INVALID")
        if meta != {"project": project, "baseline": baseline, "workflow_trace_id": trace, "plan_ref": plan_ref,
                   **authorized, **{key: snapshot[key] for key in ("repository_id", "config_hash", "runtime_hash")}}:
            raise EvidenceUnavailable("BASELINE_SCOPE_MISMATCH")
        file = local_path(root, folder.relative_to(root) / "graph.db")
        if file.stat().st_size > MAX_PIN_BYTES or file_sha256(file) != db_hash:
            raise EvidenceUnavailable("BASELINE_INDEX_CHANGED", "stale")
        _validate_index(file)
        return file
    previous = publication.previous
    if not previous or previous.commit != baseline or previous.branch != publication.current.branch:
        raise EvidenceUnavailable("BASELINE_GENERATION_UNAVAILABLE", "partial")
    published = Path(state["projects"][project]["graph"])
    file = generation_path(root / published.parent.parent, previous) / "graph.db"
    return safe_graph(root, file.relative_to(root))


def graph_call(root, command, db, name, symbols):
    if db.stat().st_size > 96_000_000:
        raise EvidenceUnavailable("GRAPH_EXCEEDS_QUERY_BUDGET", "partial")
    db_argument = str(db)
    if os.name == "nt" and len(db_argument) >= 256 and not db_argument.startswith("\\\\?\\"):
        db_argument = ("\\\\?\\UNC\\" + db_argument[2:] if db_argument.startswith("\\\\")
                       else "\\\\?\\" + db_argument)
    args = [name, "--db", db_argument]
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
    value = json.loads(run_codegraph(command, root, *args, timeout=graph_timeout(20)))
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
    if type(value) is float or type(value) is int and abs(value) > 2**53 - 1:
        # Preserve precision across both the IDE receipt parser and the Python verifier.
        return str(value)
    return value if type(value) in (int, bool) else None


def committed_blob(repo, commit, path):
    if not SHA.fullmatch(commit) or not permitted_path(path):
        return None
    record = git(repo, "ls-tree", "-z", commit, "--", path)
    if not record.startswith((b"100644 blob ", b"100755 blob ")):
        return None
    object_id, _, entry = record.partition(b"\t")
    if entry != path.encode("utf-8") + b"\0":
        return None
    return object_id.split()[-1].decode("ascii")


def read_committed_source(repo, commit, path):
    blob = committed_blob(repo, commit, path)
    if blob is None or int(git(repo, "cat-file", "-s", blob)) > 512 * 1024:
        return None
    raw = git(repo, "cat-file", "blob", blob)
    if b"\0" in raw:
        return None
    return raw.decode("utf-8-sig")


def validate_business_rules_snapshot(root, scope, result, validate):
    from yaml import YAMLError, load
    from .storage import UniqueKeysLoader

    project, baseline = scope.get("project"), scope.get("baseline")
    targets = set(scope.get("target_files", ()))
    allowed = scope.get("allowed_files", ())
    if not project or not isinstance(baseline, str) or not SHA.fullmatch(baseline) or not targets:
        return False
    if not all(permitted_path(path) and (not allowed or any(fnmatch.fnmatchcase(path, mask) for mask in allowed))
               for path in targets):
        return False
    try:
        with tempfile.TemporaryDirectory(prefix="dac-business-rules-") as temporary:
            captured = Path(temporary).resolve()
            snapshot, (_, repo, _, _, _) = snapshot_state(root, project, source=captured)
            if snapshot["snapshot_kind"] == "published":
                sources = {path: read_committed_source(repo, snapshot["commit_sha"], path) for path in targets}
            else:
                sources = {}
                for path in targets:
                    source = captured / path
                    if source.resolve() != source or not source.is_file() or source.stat().st_size > 512 * 1024:
                        return False
                    sources[path] = source.read_text(encoding="utf-8-sig")
        if git(repo, "merge-base", baseline, snapshot["commit_sha"]).decode().strip() != baseline:
            return False
        paths = git(repo, "ls-tree", "-rz", "--name-only", baseline, "--", "docs/business-rules").decode("utf-8")
        expected = set()
        for path in paths.split("\0"):
            if not re.fullmatch(r"docs/business-rules/business-rules-[A-Za-z0-9_-]+\.md", path):
                continue
            text = read_committed_source(repo, baseline, path)
            frontmatter = text and re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
            metadata = load(frontmatter[1], Loader=UniqueKeysLoader) if frontmatter else None
            document_sources = metadata.get("source_files") if isinstance(metadata, dict) else None
            if not isinstance(document_sources, list) or not document_sources or any(
                not isinstance(path, str) for path in document_sources
            ):
                return False
            if targets.intersection(document_sources):
                expected.update(re.findall(r"(?m)^#{2,3}\s+(BR-[0-9]{3,})\b", text))
        if not all(text is not None and "\0" not in text for text in sources.values()):
            return False
        return validate(result, targets, sources.get, expected)
    except (EvidenceUnavailable, KnowledgeRefreshError, OSError, ValueError, YAMLError):
        return False


def lexical_python_names(text):
    tree = ast.parse(text)
    result = {}

    def visit(node, parents=()):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            parents = (*parents, node.name)
            qualified = ".".join(parents)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and any(
                isinstance(decorator, ast.Name) and decorator.id == "overload"
                or isinstance(decorator, ast.Attribute) and decorator.attr == "overload"
                for decorator in node.decorator_list
            ):
                args = node.args
                signature = [
                    [(arg.arg, ast.dump(arg.annotation) if arg.annotation else None) for arg in group]
                    for group in (args.posonlyargs, args.args, args.kwonlyargs,
                                  [args.vararg] if args.vararg else [], [args.kwarg] if args.kwarg else [])
                ]
                qualified += ":overload:" + digest(signature)[:24]
            result[node.lineno, node.name] = qualified
        for child in ast.iter_child_nodes(node):
            visit(child, parents)

    visit(tree)
    return result


def graph_node_identity(node):
    if not isinstance(node, dict):
        raise EvidenceUnavailable("GRAPH_EXPORT_UNRECOGNIZED", "partial")
    file, name, kind = node.get("file"), node.get("name"), node.get("kind")
    if not isinstance(file, str) or not permitted_path(file) or not isinstance(name, str) or not SYMBOL.fullmatch(name):
        raise EvidenceUnavailable("GRAPH_EXPORT_OUTSIDE_EVIDENCE_COVERAGE", "partial")
    if not isinstance(kind, str) or not SYMBOL.fullmatch(kind):
        raise EvidenceUnavailable("GRAPH_EXPORT_UNRECOGNIZED", "partial")
    return file, kind, name


def ambiguous_graph_keys(*exports):
    ambiguous = set()
    for data in exports:
        if not isinstance(data, dict) or not isinstance(data.get("nodes"), list) or not isinstance(data.get("edges"), list):
            raise EvidenceUnavailable("GRAPH_EXPORT_UNRECOGNIZED", "partial")
        counts = Counter(graph_node_identity(node) for node in data["nodes"])
        ambiguous.update(key for key, count in counts.items() if count > 1)
    return ambiguous


def graph_identity_resolver(ambiguous, read_source):
    @lru_cache(maxsize=128)
    def lexical(file):
        if read_source is None or not file.endswith(".py"):
            return {}
        try:
            text = read_source(file)
            return lexical_python_names(text) if text is not None else {}
        except (OSError, ValueError, SyntaxError, KnowledgeRefreshError):
            return {}

    def resolve(node):
        key = graph_node_identity(node)
        if key not in ambiguous:
            return key
        file, kind, name = key
        qualified = node.get("qualified_name") or node.get("qualifiedName")
        if not isinstance(qualified, str) or not SYMBOL.fullmatch(qualified) or qualified == name:
            qualified = lexical(file).get((node.get("line"), name.rsplit(".", 1)[-1]))
        if not qualified:
            raise EvidenceUnavailable("GRAPH_EXPORT_AMBIGUOUS_SYMBOL_IDENTITY", "partial")
        return file, kind, qualified

    return resolve


def graph_sets(data, resolve=None):
    if resolve is None:
        resolve = graph_identity_resolver(ambiguous_graph_keys(data), None)
    nodes = {}
    symbols = {}
    for node in data["nodes"]:
        identity = resolve(node)
        if node["id"] in nodes or identity in symbols:
            raise EvidenceUnavailable("GRAPH_EXPORT_AMBIGUOUS_SYMBOL_IDENTITY", "partial")
        nodes[node["id"]] = identity
        symbols[identity] = node.get("line")
    try:
        edges = {(nodes[edge["source"]], nodes[edge["target"]], edge["kind"]) for edge in data["edges"]}
    except KeyError as exc:
        raise EvidenceUnavailable("GRAPH_EXPORT_OUTSIDE_EVIDENCE_COVERAGE", "partial") from exc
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


def absent_symbols(root, command, db, candidates, resolve=None):
    if len(candidates) > 6:
        raise EvidenceUnavailable("DELTA_SYMBOL_LOOKUP_BUDGET_EXCEEDED", "partial")
    absent = []
    for file, kind, name in sorted(candidates):
        query_name = name.split(":overload:", 1)[0].rsplit(".", 1)[-1] if resolve else name
        output = graph_call(root, command, db, "query", [query_name])
        matches = output.get("results") if isinstance(output, dict) else None
        if not isinstance(matches, list):
            raise EvidenceUnavailable("DELTA_SYMBOL_LOOKUP_UNAVAILABLE", "partial")
        for row in matches:
            if not isinstance(row, dict) or row.get("file") != file or row.get("kind") != kind:
                continue
            candidate = resolve(row) if resolve else graph_node_identity(row)
            if candidate == (file, kind, name):
                break
        else:
            absent.append((file, kind, name))
    return absent


def changed_paths(repo, baseline, snapshot, old=None, scope=None):
    if scope and scope.get("batch_id"):
        initial = json.loads((old.parent / "pin.json").read_text(encoding="utf-8"))["batch_start"]["files"]
        current = worktree_changes_digest(repo, baseline)
        return sorted(path for path in set(initial) | set(current)
                      if path not in initial or path not in current or initial[path] != current[path])
    if snapshot["snapshot_kind"] == "working_tree":
        return tracked_changes(repo, baseline)
    changes = git_changes(repo, baseline, snapshot["commit_sha"])
    return sorted({path for item in changes for path in (item.path, item.old_path) if path})


def delta(root, context, snapshot, scope, old):
    _, repo, current, _, command = context
    baseline, allowed_files = scope["baseline"], scope["allowed_files"]
    before_export = graph_call(root, command, old, "export", ())
    after_export = graph_call(root, command, current, "export", ())
    ambiguous = ambiguous_graph_keys(before_export, after_export)

    def read_current(path):
        if snapshot["snapshot_kind"] == "published":
            return read_committed_source(repo, snapshot["commit_sha"], path)
        captured = current.parent / "source"
        source = captured / path
        if not source.resolve().is_relative_to(captured) or source.is_symlink() or not source.is_file():
            return None
        if source.stat().st_size > 512 * 1024:
            return None
        return source.read_text(encoding="utf-8-sig")

    previous_source = None if scope.get("batch_id") else lambda path: read_committed_source(repo, baseline, path)
    previous_identity = graph_identity_resolver(ambiguous, previous_source)
    current_identity = graph_identity_resolver(ambiguous, read_current)
    before, old_edges = graph_sets(before_export, previous_identity)
    after, new_edges = graph_sets(after_export, current_identity)
    old_cycles = cycles(root, context, old)
    new_cycles = cycles(root, context, current)
    changed = changed_paths(repo, baseline, snapshot, old, scope)
    filtered = {
        "added_symbols": absent_symbols(root, command, old, after.keys() - before.keys(),
                                        previous_identity if ambiguous else None),
        "removed_symbols": absent_symbols(root, command, current, before.keys() - after.keys(),
                                          current_identity if ambiguous else None),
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
    if ambiguous:
        filtered["symbol_identity_version"] = "lexical-v1"
        coverage.append("lexical_symbol_identity")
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
    revisions = {name: published_snapshot(root, name, roots, allow_worktree=True)[0]["commit_sha"]
                 for name in sorted(participants)}
    facts = []
    for edge in matches:
        if any(item["revision"] != revisions[item["project"]] for item in edge["evidence"]):
            raise EvidenceUnavailable("CROSS_REPO_REVISION_MISMATCH", "stale")
        facts.append({key: edge[key] for key in ("id", "protocol", "consumer", "provider", "status", "approval", "evidence")})
    return facts, revisions


def federated_grounding(root, origin, roots, links, revisions, stack):
    if len(revisions) > 8:
        raise EvidenceUnavailable("FEDERATION_EXCEEDS_PARTICIPANT_BUDGET", "partial")
    participants = {}
    for project in sorted(revisions):
        snapshot, context = snapshot_state(root, project, roots)
        context = prepare_worktree(root, project, roots, snapshot, context, stack)
        files = sorted({item["file"] for edge in links for item in edge["evidence"]
                        if item["project"] == project and item.get("file")})
        symbols = sorted({edge[side]["symbol"] for edge in links for side in ("consumer", "provider")
                          if edge[side]["project"] == project and SYMBOL.fullmatch(edge[side].get("symbol") or "")})
        if len(files) + len(symbols) > 12:
            raise EvidenceUnavailable("FEDERATION_EXCEEDS_TARGET_BUDGET", "partial")
        commands = []
        structural = architecture(root, context, snapshot, {"project": project, "target_files": files}, commands)
        impacts = {}
        for symbol in symbols:
            raw = graph_call(root, context[4], context[2], "query", [symbol])
            if isinstance(raw, dict) and raw.get("results"):
                impact = safe_fact(graph_call(root, context[4], context[2], "fn-impact", [symbol]))
                if impact:
                    impacts[symbol] = impact
        actual, _ = snapshot_state(root, project, roots)
        if actual != snapshot:
            raise EvidenceUnavailable("CROSS_REPO_PARTICIPANT_CHANGED", "stale")
        participants[project] = {
            "snapshot": snapshot, "catalog_revision": revisions[project], "files": structural, "blast_radius": impacts,
            "coverage": sorted(set(commands + (["fn-impact"] if impacts else []))),
            "unresolved_symbols": sorted(set(symbols) - set(impacts)),
        }
    return {"origin": origin, "integrations": links, "participants": participants}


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


def architecture(root, context, snapshot, scope, queries):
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
        if snapshot["snapshot_kind"] == "published":
            present = committed_blob(repo, snapshot["commit_sha"], target) is not None
        else:
            listed = git(repo, "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", target)
            present = (target.encode("utf-8") in listed.split(b"\0") and (repo / target).is_file()
                       and (db.parent / "source" / target).is_file())
        if not present:
            raise EvidenceUnavailable("FILE_TARGET_UNRESOLVED", "partial")
        queries.append("deps")
        dependencies = graph_call(root, command, db, "deps", [target])
        # CodeGraph can return an empty result for an unknown path.
        if not dependencies or target not in set(fact_paths(dependencies)):
            raise EvidenceUnavailable("FILE_TARGET_UNRESOLVED", "partial")
        facts[target] = safe_fact(dependencies)
    for hint in sorted(set(scope.get("target_hints", [])) | set(scope.get("symbols", []))):
        queries.append("query")
        match = graph_call(root, command, db, "query", [hint])
        matches = match.get("results") if isinstance(match, dict) else None
        if hint in scope.get("symbols", ()):
            exact = ([item for item in matches if has_exact_symbol(item, hint, query_result=True)]
                     if isinstance(matches, list) else [])
            if not exact:
                raise EvidenceUnavailable("SYMBOL_NOT_FOUND_IN_SCOPE", "partial", symbol=hint)
            match = {**match, "results": exact}
        elif not matches:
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
               *, selectors=None, comparison_scope=None, read_cache=True, working_tree=True,
               workflow_trace_id=None, plan_ref=None, batch_id=None):
    scope = {"project": project, "symbols": sorted(set(targets)), "baseline": baseline,
             "allowed_files": sorted(set(allowed_files)),
             **{key: sorted(set(selectors[key])) for key in SITE_TARGETS if selectors and selectors.get(key)}}
    if comparison_scope == "release":
        scope["comparison_scope"] = comparison_scope
    if workflow_trace_id:
        scope["workflow_trace_id"] = workflow_trace_id
    if plan_ref:
        scope["plan_ref"] = plan_ref
    if batch_id:
        scope["batch_id"] = batch_id
    result = {"schema_version": "1.0", "mode": mode, "scope": scope, "snapshot": None,
              "status": "unavailable", "facts": None, "coverage": {"supported": [], "limitations": []},
              "provenance": {"engine": "@optave/codegraph", "queries": [], "generated_at": timestamp(),
                             "producer_hash": producer_hash()},
              "cache_hit": False}
    stack = ExitStack()
    try:
        snapshot, context = snapshot_state(root, project, roots, working_tree=working_tree)
        state, _, db, publication, command = context
        result["snapshot"] = snapshot
        old = baseline_database(root, context, snapshot, scope) if mode in DELTA_MODES else None
        baseline_setting = graph_identity(old) if old else None
        peers = cross_repo(root, project, state, roots, scope.get("endpoints", [])) if mode == "cross_repo" else None
        cache_key = digest([producer_hash(), snapshot, mode, scope, baseline_setting, peers[1] if peers else None,
                            state.get("catalog_key") if peers else None,
                            [snapshot_state(root, peer, roots)[0]["working_tree_hash"] for peer in peers[1]]
                            if peers else None])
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
        if mode != "cross_repo":
            context = prepare_worktree(root, project, roots, snapshot, context, stack)
        db = context[2]
        if mode in DELTA_MODES:
            queries.extend(["export --functions", "cycles", "query (verify changes in connected symbols)"])
            facts, capabilities, prior = delta(root, context, snapshot, scope, old)
            result["provenance"]["baseline_graph_identity"] = prior
            result["coverage"]["limitations"] = [
                "standalone_symbols_signatures_boundaries_and_dead_code_not_covered_by_export",
            ]
        elif mode == "cross_repo":
            links, revisions = peers
            facts = federated_grounding(root, project, roots, links, revisions, stack)
            capabilities = ["bootstrap_catalog", "participant_graphs"]
            if any(value["blast_radius"] for value in facts["participants"].values()):
                capabilities.append("resolved_symbol_blast_radius")
            queries.extend(["bootstrap_catalog", "participant_graphs"])
            result["provenance"]["peer_revisions"] = revisions
            result["coverage"]["limitations"] = [
                "no_claim_about_unobserved_or_undeclared_links", "blast_radius_only_for_resolved_symbols",
            ]
        elif mode == "architecture_analysis":
            facts = architecture(root, context, snapshot, scope, queries)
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
                if MODES[mode] == "query":
                    matches = raw.get("results") if isinstance(raw, dict) else None
                    exact = ([item for item in matches if has_exact_symbol(item, symbol, query_result=True)]
                             if isinstance(matches, list) else [])
                    if not exact:
                        raise EvidenceUnavailable("SYMBOL_NOT_FOUND_IN_SCOPE", "partial", symbol=symbol)
                    raw = {**raw, "results": exact}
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
        after, _ = snapshot_state(root, project, roots, working_tree=working_tree)
        if after != snapshot:
            raise EvidenceUnavailable("SNAPSHOT_CHANGED_DURING_QUERY", "stale")
        result.update(status="complete", facts=facts)
        result["coverage"]["supported"] = capabilities
        if persist:
            persist_claim(root, ref, result)
    except EvidenceUnavailable as error:
        result["status"] = error.status
        limitations = result["coverage"]["limitations"]
        limitations.append(str(error))
        if error.symbol is not None:
            limitations.append(f"{error}:{error.symbol}")
    except (OSError, ValueError, KnowledgeRefreshError, OverlayError, KeyError, TypeError):
        result["status"] = "failed"
        result["coverage"]["limitations"].append("EVIDENCE_PROVIDER_FAILED")
    finally:
        stack.close()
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


def federation_checkpoint(root, project, roots, endpoints):
    _, context = published_snapshot(root, project, roots, allow_worktree=True)
    _, members = cross_repo(root, project, context[0], roots, endpoints)
    return {member: federation_identity(root, member, roots) for member in sorted(members)}


def federation_identity(root, project, roots=()):
    published, context = published_snapshot(root, project, roots, allow_worktree=True)
    repo = context[1]
    head = git(repo, "rev-parse", "HEAD").decode().strip()
    return {"head": head, "repository_id": published["repository_id"],
            "changes": digest(worktree_changes_digest(repo, head))}


def batch_pin_current(root, context, snapshot, scope, old):
    initial = json.loads((old.parent / "pin.json").read_text(encoding="utf-8"))["batch_start"]
    return initial["snapshot"] == snapshot and not changed_paths(context[1], scope["baseline"], snapshot, old, scope)


@contextmanager
def verification_budget():
    if _deadline.get() is not None:
        yield
        return
    with ExitStack() as stack:
        token = _deadline.set(monotonic() + REPLAY_BUDGET_SECONDS)
        index_token = _verification_indexes.set((stack, {}))
        try:
            yield
        finally:
            _verification_indexes.reset(index_token)
            _deadline.reset(token)


def has_exact_symbol(value, symbol, *, query_result=False):
    if query_result:
        return isinstance(value, dict) and any(
            value.get(key) == symbol for key in ("name", "symbol", "qualified_name", "qualifiedName")
        )
    if isinstance(value, dict):
        if "results" in value:
            matches = value["results"]
            return isinstance(matches, list) and any(has_exact_symbol(item, symbol, query_result=True) for item in matches)
        return has_exact_symbol(value, symbol, query_result=True) or any(
            has_exact_symbol(item, symbol) for item in value.values() if isinstance(item, (dict, list))
        )
    return isinstance(value, list) and any(has_exact_symbol(item, symbol) for item in value)


def verify(root, claim, expected, *, snapshots=None):
    with verification_budget():
        return _verify(root, claim, expected, snapshots=snapshots)


def _verify(root, claim, expected, *, snapshots=None):
    try:
        evidence = open_claim(root, claim) if isinstance(claim, str) else claim
        if not isinstance(evidence, dict) or evidence.get("schema_version") != "1.0" or evidence.get("evidence_id") != result_id(evidence):
            return "graph_evidence_invalid"
        if evidence.get("provenance", {}).get("producer_hash") != producer_hash():
            return "graph_evidence_stale"
        if evidence.get("mode") != expected["mode"] or evidence.get("scope", {}).get("project") != expected["project"]:
            return "graph_evidence_scope_mismatch"
        status = evidence.get("status")
        limitations = evidence.get("coverage", {}).get("limitations", [])
        attempt = expected.get("allow_inconclusive") and status == "partial" and set(limitations) & INCONCLUSIVE_RESULTS
        if not attempt and (status != "complete" or evidence.get("facts") is None
                            or not evidence.get("coverage", {}).get("supported")):
            return "graph_evidence_unavailable"
        scope = evidence["scope"]
        from_worktree = evidence.get("snapshot", {}).get("snapshot_kind") == "working_tree"
        project = expected["project"]
        if snapshots is not None and project in snapshots:
            current, context = snapshots[project]
        else:
            current, context = snapshot_state(root, project)
            if snapshots is not None:
                snapshots[project] = current, context
        for key in ("workflow_trace_id", "plan_ref", "batch_id"):
            if expected.get(key) and scope.get(key) != expected[key]:
                return "graph_evidence_scope_mismatch"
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
        if attempt:
            observed = result_for(root, expected["project"], expected["mode"], scope["symbols"],
                                  selectors=scope, read_cache=False, working_tree=from_worktree)
            if (observed["status"] == "partial" and observed["snapshot"] == current
                    and observed["coverage"]["limitations"] == limitations):
                return "graph_attempt_verified"
            return "graph_evidence_integrity_mismatch"
        if evidence["mode"] == "cross_repo":
            links, peers = cross_repo(root, expected["project"], context[0], (), scope.get("endpoints", []))
            facts = evidence["facts"]
            if evidence["provenance"].get("peer_revisions") != peers or not isinstance(facts, dict) or (
                digest(facts.get("integrations")) != digest(links) or set(facts.get("participants", {})) != set(peers)
            ):
                return "graph_evidence_stale"
            for peer, item in facts["participants"].items():
                live, _ = snapshot_state(root, peer)
                if live != item.get("snapshot"):
                    return "graph_evidence_stale"
            if expected.get("replay"):
                with ExitStack() as stack:
                    replayed = federated_grounding(root, expected["project"], (), links, peers, stack)
                if digest(replayed) != digest(facts):
                    return "graph_evidence_integrity_mismatch"
            if expected.get("modes") and not links:
                return "graph_attempt_verified" if expected.get("allow_inconclusive") else "graph_evidence_partial"
        elif expected.get("replay") and evidence["mode"] not in DELTA_MODES:
            observed = result_for(root, expected["project"], evidence["mode"], scope["symbols"],
                                  selectors=scope, read_cache=False, working_tree=from_worktree)
            if observed["status"] != "complete" or digest(observed["facts"]) != digest(evidence["facts"]):
                return "graph_evidence_integrity_mismatch"
        if evidence["mode"] != "cross_repo" and (
            expected.get("selector_status") == "pending_graph_confirmation"
            or expected.get("symbols") and evidence["mode"] in {"context_grounding", "call_chain", "architecture_analysis"}
        ):
            facts = evidence["facts"]
            if not isinstance(facts, dict) or any(
                not has_exact_symbol(facts.get(symbol), symbol) for symbol in expected.get("symbols", ())
            ):
                return "graph_observed_symbol_unconfirmed"
        if evidence["mode"] in DELTA_MODES:
            if expected.get("origin_project"):
                initial = expected.get("federation_start")
                if not isinstance(initial, dict) or expected["project"] not in initial:
                    return "graph_federated_baseline_required"
                _, current_members = cross_repo(root, expected["origin_project"], context[0], (),
                                               expected.get("federated_endpoints", []))
                if not set(current_members) <= set(initial):
                    return "graph_federated_membership_changed"
                covered = expected.get("affected_projects", {})
                for peer in sorted(set(initial) - set(covered)):
                    if federation_identity(root, peer) != initial[peer]:
                        return "graph_federated_participant_unbound"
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
            old = baseline_database(root, context, current, {**scope, "workflow": expected.get("workflow")})
            if evidence["provenance"].get("baseline_graph_identity") != graph_identity(old):
                return "graph_evidence_stale"
            paths = changed_paths(context[1], scope["baseline"], current, old, scope)
            if paths != facts.get("changed_files") or not release and any(
                not any(fnmatch.fnmatchcase(path, mask) for mask in allowlist) for path in paths
            ):
                return "plan_drift_detected"
            if expected.get("replay"):
                with ExitStack() as stack:
                    rebuilt = prepare_worktree(root, expected["project"], (), current, context, stack)
                    observed, _, _ = delta(root, rebuilt, current, scope, old)
                latest, _ = snapshot_state(root, expected["project"], working_tree=from_worktree)
                if latest != current or digest(observed) != digest(facts):
                    return "graph_evidence_integrity_mismatch"
        return "allowed"
    except EvidenceUnavailable as error:
        return "graph_evidence_stale" if error.status == "stale" else "graph_evidence_unavailable"
    except (OSError, ValueError, KnowledgeRefreshError, OverlayError, KeyError, TypeError):
        return "graph_evidence_unavailable"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["collect", "verify", "pin", "release"])
    parser.add_argument("--project")
    parser.add_argument("--mode", choices=MODES, action="append")
    parser.add_argument("--symbol", action="append", default=[])
    parser.add_argument("--baseline")
    parser.add_argument("--workflow-trace-id")
    parser.add_argument("--plan-ref")
    parser.add_argument("--batch-id")
    parser.add_argument("--published-only", action="store_true")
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
    if args.action in {"pin", "release"}:
        try:
            roots = tuple(path.resolve(strict=True) for path in args.allow_root)
            if not roots:
                raise EvidenceUnavailable("AUTHORIZED_ROOT_REQUIRED")
            plan = args.plan_ref or ("release" if args.comparison_scope == "release" else None)
            result = retain_baseline(ROOT, args.project, args.baseline, args.workflow_trace_id, plan,
                                     roots, consent=args.persist, release=args.action == "release", batch_id=args.batch_id)
        except (OSError, ValueError, KnowledgeRefreshError, OverlayError) as error:
            print(json.dumps({"reasonCode": str(error) if isinstance(error, EvidenceUnavailable)
                              else "BASELINE_OPERATION_FAILED"}))
            return 1
        print(json.dumps(result))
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
                          selectors=selectors, comparison_scope=args.comparison_scope,
                          working_tree=not args.published_only, workflow_trace_id=args.workflow_trace_id, plan_ref=args.plan_ref, batch_id=args.batch_id)
               for mode in dict.fromkeys(args.mode)]
    print(json.dumps(results[0] if len(results) == 1 else results, ensure_ascii=True))
    return int(any(result["status"] != "complete" for result in results))


if __name__ == "__main__":
    raise SystemExit(main())
