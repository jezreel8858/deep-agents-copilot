"""Import allowlisted relationships from local OTLP/JSON trace exports."""

from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

from local_chat_gateway.project_overlay import OverlayError

from .protocols import label, mapping, sequence
from .storage import local_path


METHODS = {"GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS", "TRACE", "CONNECT"}
SPAN_ID = re.compile(r"[0-9a-fA-F]{16}")
TRACE_ID = re.compile(r"[0-9a-fA-F]{32}")


def attributes(items):
    result = {}
    for row in sequence(items):
        row = mapping(row)
        key = row.get("key")
        value = mapping(row.get("value")).get("stringValue")
        if isinstance(key, str) and isinstance(value, str):
            result[key] = value
    return result


def identifier(value, pattern):
    return value.lower() if isinstance(value, str) and pattern.fullmatch(value) and int(value, 16) else None


def match_operation(caller, receiver, async_call):
    if async_call:
        system = label(receiver.get("messaging.system"))
        address = label(receiver.get("messaging.destination.name"))
        if system and address and (system, address) == (
            caller.get("messaging.system"), caller.get("messaging.destination.name"),
        ):
            return "messaging", address, {"transport": system}
        return None
    if receiver.get("rpc.system") == "grpc" and caller.get("rpc.system") == "grpc":
        method = label(receiver.get("rpc.method"))
        service = label(receiver.get("rpc.service"))
        if method and service and (service, method) == (caller.get("rpc.service"), caller.get("rpc.method")):
            return "grpc", service + "/" + method, {"transport": "grpc"}
        # Current RPC telemetry can carry the fully qualified method in rpc.method.
        if method and "/" in method and method == caller.get("rpc.method"):
            return "grpc", method.lstrip("/"), {"transport": "grpc"}
        return None
    method = receiver.get("http.request.method", receiver.get("http.method"))
    route = receiver.get("http.route")
    if (isinstance(method, str) and method in METHODS and method == caller.get("http.request.method", caller.get("http.method"))
            and isinstance(route, str) and re.fullmatch(r"/[A-Za-z0-9_./{}:@+%=-]{0,511}", route)):
        return "http", route, {"method": method}
    return None


def read_traces(root: Path, path: Path, records, environment: str):
    if path.is_absolute():
        path = path.relative_to(root)
    if not path.is_relative_to(".context") or ".." in path.parts:
        raise OverlayError("trace export must be under the workspace .context directory")
    file = local_path(root, path)
    if not file.is_file() or file.stat().st_size > 16_777_216:
        raise OverlayError("trace export unavailable or too large")
    raw = file.read_bytes()
    data = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(mapping(data).get("resourceSpans"), list):
        raise OverlayError("expected OTLP JSON resourceSpans")

    aliases = defaultdict(list)
    for project, record in records.items():
        for service in set(record.get("trace_services", [project])):
            aliases[service].append(project)
    spans, duplicates = {}, set()
    for resource in data["resourceSpans"]:
        resource = mapping(resource)
        context = attributes(mapping(resource.get("resource")).get("attributes"))
        if context.get("deployment.environment.name", context.get("deployment.environment")) != environment:
            continue
        owners = aliases.get(context.get("service.name"), [])
        if len(owners) != 1:
            continue
        project = owners[0]
        revision = context.get("vcs.ref.head.revision") or context.get("service.version")
        if revision != records[project]["commit"]:
            continue
        for scope in sequence(resource.get("scopeSpans")):
            for span in sequence(mapping(scope).get("spans")):
                span = mapping(span)
                trace_id = identifier(span.get("traceId"), TRACE_ID)
                span_id = identifier(span.get("spanId"), SPAN_ID)
                if trace_id and span_id:
                    key = (trace_id, span_id)
                    normalized = (project, span)
                    if key in spans and spans[key] != normalized:
                        duplicates.add(key)
                    spans[key] = normalized
    for key in duplicates:
        del spans[key]
    return path.as_posix(), hashlib.sha256(raw).hexdigest(), spans


def capture_period(span):
    start = span.get("startTimeUnixNano", "")
    end = span.get("endTimeUnixNano", "")
    if not all(isinstance(value, str) and re.fullmatch(r"[0-9]{1,20}", value) for value in (start, end)):
        return {}
    first, last = int(start), int(end)
    if first <= 0 or last < first:
        return {}
    return {"first_seen_unix_nano": str(first), "last_seen_unix_nano": str(last)}


def runtime_edges(root, path, records, environment, edge):
    file, digest, spans = read_traces(root, path, records, environment)
    results = {}
    for (trace_id, _), (receiver, span) in spans.items():
        kind = span.get("kind")
        if kind not in (2, 5):
            continue
        candidates = [(trace_id, identifier(span.get("parentSpanId"), SPAN_ID))]
        if kind == 5:
            candidates.extend(
                (identifier(link.get("traceId"), TRACE_ID), identifier(link.get("spanId"), SPAN_ID))
                for link in map(mapping, sequence(span.get("links")))
            )
        for parent in set(candidates) & spans.keys():
            sender, origin = spans[parent]
            if sender == receiver or origin.get("kind") != (4 if kind == 5 else 3):
                continue
            operation = match_operation(attributes(origin.get("attributes")), attributes(span.get("attributes")), kind == 5)
            if operation is None:
                continue
            protocol, address, properties = operation
            consumer, provider = (receiver, sender) if protocol == "messaging" else (sender, receiver)
            pair = (protocol, consumer, provider, address, tuple(properties.items()))
            period = capture_period(span)
            if pair in results:
                prior = results[pair]
                prior["observations"] += 1
                for key, value in period.items():
                    combine = min if key.startswith("first_") else max
                    prior[key] = combine(prior.get(key, value), value, key=int)
                continue
            facts = [{"project": project, "revision": records[project]["commit"],
                      "file": file, "line": None, "kind": kind, "sha256": digest}
                     for project, kind in ((consumer, "call"), (provider, "endpoint"))]
            results[pair] = edge(protocol, consumer, provider, address, address, address, facts, "confirmed",
                                 routing="runtime", environment=environment, observations=1, **properties)
            results[pair].update(period)
    return [results[key] for key in sorted(results)]
