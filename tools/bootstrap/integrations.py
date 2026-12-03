"""Publish reviewable cross-project relationships for one set of Git revisions."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from local_chat_gateway.knowledge_refresh import snapshot_source

from .projects import indexable_blob, snapshot_path
from . import protocols


PARSER = Path("tools/codegraph-visualizer/generator/contract_parser.py")
SPEC_FILES = {f"{kind}{suffix}" for kind in ("openapi", "swagger") for suffix in (".json", ".yaml", ".yml")}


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
    with TemporaryDirectory(prefix="dac-source-") as directory:
        source = snapshot_source(
            Path(record["path"]), record["commit"], Path(directory), permit=snapshot_path, filter_blob=indexable_blob,
        )
        calls = parser.extract_http_calls_from_source(source)
        endpoints = parser.extract_server_endpoints_from_source(source)
        for path in sorted(source.rglob("*")):
            name = path.name.casefold()
            if name not in SPEC_FILES or not path.is_file():
                continue
            for operation in openapi.parse_spec_file(path):
                endpoints.append({
                    "verb": operation["method"], "raw_route": operation["raw_path"],
                    "normalized_route": operation["normalized_path"], "file": str(path),
                    "symbol": operation.get("operation_id") or "OpenAPIEndpoint",
                })
        for item in (*calls, *endpoints):
            item["file"] = Path(item["file"]).relative_to(source).as_posix()
        rows, issues = protocols.extract(source)
        return {"calls": calls, "endpoints": endpoints, "protocols": rows, "issues": issues}


def catalog(root: Path, records: dict, old: dict, cache: dict) -> tuple[dict, dict, int]:
    sys.path.insert(0, str((root / PARSER).parent))
    from contract_parser import ContractCorrelator, OpenApiParser

    integrations, issues, projects = [], [], []
    observations = {}
    rescanned = 0
    stamp = parser_stamp(root)
    for name, record in sorted(records.items()):
        key = hashlib.sha256(json.dumps([record["path"], record["commit"], stamp, 2]).encode()).hexdigest()
        saved = cache.get(name, {})
        if saved.get("key") == key:
            observed = saved["data"]
        else:
            observed = observe(ContractCorrelator, OpenApiParser, record)
            rescanned += 1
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
