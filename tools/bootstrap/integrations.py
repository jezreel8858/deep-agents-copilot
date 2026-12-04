"""Publish reviewable cross-project relationships for one set of Git revisions."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile

from local_chat_gateway.knowledge_refresh import KnowledgeRefreshError, _GIT_ENV

from .projects import indexable_blob, snapshot_path
from . import protocols


PARSER = Path("tools/codegraph-visualizer/generator/contract_parser.py")
SPEC_FILES = {f"{kind}{suffix}" for kind in ("openapi", "swagger") for suffix in (".json", ".yaml", ".yml")}
PROTOCOL_SPEC_FILES = protocols.ASYNC_FILES | {protocols.GRPC_BINDINGS}
CODE_EXTS = (".ts", ".js", ".java", ".py")
EXCLUDED_PARTS = {"node_modules", ".git", "target", "dist", "build", "__pycache__", ".venv", "venv"}


def parser_stamp(root: Path) -> str:
    contents = [(root / PARSER).read_bytes()]
    contents.extend(Path(__file__).with_name(name).read_bytes()
                    for name in ("integrations.py", "protocols.py", "projects.py"))
    return hashlib.sha256(b"\0".join(contents)).hexdigest()


def make_edge(protocol, consumer, provider, src_symbol, tgt_symbol, address, evidence, status, **details):
    identity = [protocol, consumer, provider, src_symbol, tgt_symbol, address, evidence,
                {key: value for key, value in details.items() if key != "observations"}]
    edge_id = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    return {"id": edge_id, "protocol": protocol, "route": address, "status": status, "approval": "pending",
            "consumer": {"project": consumer, "symbol": src_symbol},
            "provider": {"project": provider, "symbol": tgt_symbol}, "evidence": evidence, **details}


def observe(parser, openapi, record: dict) -> dict:
    proc = subprocess.run(
        ["git", "-C", str(record["path"]), "archive", "--format=tar", record["commit"]],
        capture_output=True, timeout=90, env=_GIT_ENV,
    )
    if proc.returncode != 0:
        raise KnowledgeRefreshError("git_archive_failed")

    calls, endpoints = [], []
    java_entries, protocol_specs, proto_texts = [], [], {}

    with tarfile.open(fileobj=io.BytesIO(proc.stdout)) as archive:
        for entry in archive:
            if not entry.isfile():
                continue
            rel = entry.name
            if not snapshot_path(rel):
                continue
            parts = PurePosixPath(rel).parts
            if any(p in EXCLUDED_PARTS or p.startswith(".") for p in parts[:-1]):
                continue
            name_lower = parts[-1].casefold()
            is_code = name_lower.endswith(CODE_EXTS) or name_lower.endswith(".kt")
            is_openapi = name_lower in SPEC_FILES
            is_proto_spec = name_lower in PROTOCOL_SPEC_FILES
            is_proto = name_lower.endswith(".proto")
            if not (is_code or is_openapi or is_proto_spec or is_proto):
                continue

            blob = archive.extractfile(entry)
            if blob is None:
                continue
            with blob:
                raw = blob.read(2_097_153)
            if not indexable_blob(raw):
                continue
            text = raw.decode("utf-8", errors="ignore")
            rel_path = Path(rel)

            if name_lower.endswith(CODE_EXTS):
                calls.extend(parser.extract_http_calls_from_text(text, rel_path))
                endpoints.extend(parser.extract_server_endpoints_from_text(text, rel_path))
            if name_lower.endswith((".java", ".kt")):
                java_entries.append((rel, text))
            if is_openapi:
                for operation in openapi.parse_spec_content(text, rel_path.suffix, rel):
                    endpoints.append({
                        "verb": operation["method"], "raw_route": operation["raw_path"],
                        "normalized_route": operation["normalized_path"], "file": rel,
                        "line": None,
                        "symbol": operation.get("operation_id") or "OpenAPIEndpoint",
                    })
            if is_proto_spec:
                protocol_specs.append((rel, text))
            if is_proto:
                proto_texts[rel] = text

    for item in (*calls, *endpoints):
        item["file"] = Path(item["file"]).as_posix()
    rows, issues = protocols.extract_from_texts(java_entries, protocol_specs, proto_texts)
    return {"calls": calls, "endpoints": endpoints, "protocols": rows, "issues": issues}


def catalog(root: Path, records: dict, old: dict, cache: dict) -> tuple[dict, dict, int]:
    sys.path.insert(0, str((root / PARSER).parent))
    from contract_parser import ContractCorrelator, OpenApiParser

    integrations, issues, projects = [], [], []
    observations = {}
    rescanned = 0
    stamp = parser_stamp(root)

    to_scan = []
    cached_obs = {}
    for name, record in sorted(records.items()):
        key = hashlib.sha256(json.dumps([record["path"], record["commit"], stamp, 2]).encode()).hexdigest()
        saved = cache.get(name, {})
        if saved.get("key") == key:
            cached_obs[name] = (key, saved["data"])
        else:
            to_scan.append((name, record, key))

    if to_scan:
        workers = min(len(to_scan), max(2, os.cpu_count() or 4), 8)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {name: (key, pool.submit(observe, ContractCorrelator, OpenApiParser, record))
                       for name, record, key in to_scan}
            for name, (key, fut) in futures.items():
                cached_obs[name] = (key, fut.result())
                rescanned += 1

    for name, record in sorted(records.items()):
        key, observed = cached_obs[name]
        observations[name] = {"key": key, "data": observed}
        projects.append({"name": name, "origins": record["origins"], "http_rewrites": record["http_rewrites"],
                         "observations": observed})
        issues.extend({"project": name, **item} for item in observed["issues"])

    approvals = {item["id"]: item.get("approval") for item in old.get("integrations", [])}
    edges = {}
    for bridge in ContractCorrelator.correlate_projects(projects, include_candidates=True):
        consumer, provider = bridge["src_proj"], bridge["tgt_proj"]
        evidence = [
            {"project": project_id, "revision": records[project_id]["commit"],
             "file": item["file"], "line": item["line"], "kind": item["kind"]}
            for item, project_id in zip(bridge["evidence"], (consumer, provider), strict=True)
        ]
        identity = [consumer, provider, bridge["method"], bridge["route"], bridge.get("origin"), bridge["routing"], evidence]
        edge_id = hashlib.sha256(json.dumps(identity).encode()).hexdigest()
        edges[edge_id] = {
            "id": edge_id, "protocol": "http", "method": bridge["method"], "route": bridge["route"],
            "consumer": {"project": consumer, "symbol": bridge["src_symbol"]},
            "provider": {"project": provider, "symbol": bridge["tgt_symbol"]},
            "status": bridge["observation"], "approval": approvals.get(edge_id) or "pending",
            "evidence": evidence,
            "routing": bridge["routing"],
        }
    for edge in protocols.correlate(observations, records, make_edge):
        edge["approval"] = approvals.get(edge["id"]) or "pending"
        edges[edge["id"]] = edge
    integrations.extend(edges[key] for key in sorted(edges))
    return {"schema_version": 1, "integrations": integrations, "issues": issues}, observations, rescanned
