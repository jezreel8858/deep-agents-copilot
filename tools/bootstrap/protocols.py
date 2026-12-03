"""Extract and correlate explicitly addressable messaging and gRPC contracts."""

from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from local_chat_gateway.knowledge_refresh import permitted_path
from local_chat_gateway.project_overlay import UniqueKeysLoader


ASYNC_FILES = {"asyncapi.json", "asyncapi.yaml", "asyncapi.yml"}
GRPC_BINDINGS = "grpc-contracts.json"
BROKERS = {"kafka": "kafka", "kafka-secure": "kafka", "amqp": "amqp", "amqps": "amqp",
           "mqtt": "mqtt", "mqtts": "mqtt", "nats": "nats", "pulsar": "pulsar", "redis": "redis"}
IDENTIFIER = re.compile(r"[A-Za-z0-9_./:@+%=-]{1,512}")
RPC_METHOD = re.compile(r"(?:[A-Za-z_]\w*\.)*[A-Za-z_]\w*/[A-Za-z_]\w*")


def label(value):
    return value if isinstance(value, str) and IDENTIFIER.fullmatch(value) else None


def mapping(value):
    return value if isinstance(value, dict) else {}


def sequence(value):
    return value if isinstance(value, list) else []


def load_document(path):
    try:
        text = path.read_text(encoding="utf-8-sig")
        data = json.loads(text) if path.suffix.lower() == ".json" else yaml.load(text, Loader=UniqueKeysLoader)
        # The OTLP and contract outputs accept JSON data only. Reject YAML cycles and non-JSON values.
        if not json_tree(data):
            return {}
        return mapping(data)
    except (OSError, ValueError, yaml.YAMLError, RecursionError):
        return {}


def json_tree(value, seen=None, depth=0):
    if depth > 64:
        return False
    if not isinstance(value, (list, dict)):
        return value is None or isinstance(value, (str, bool, int, float))
    seen = set() if seen is None else seen
    identity = id(value)
    if identity in seen:
        return False
    seen.add(identity)
    if isinstance(value, dict):
        valid = all(isinstance(key, str) and json_tree(item, seen, depth + 1)
                    for key, item in value.items())
    else:
        valid = all(json_tree(item, seen, depth + 1) for item in value)
    # Containers shared by YAML aliases are intentionally rejected to bound expansion.
    return valid


def reference(document, node):
    """Resolve local JSON pointers, with a bound on reference chains."""
    visited = set()
    while isinstance(node, dict) and "$ref" in node:
        ref = node["$ref"]
        if not isinstance(ref, str) or not ref.startswith("#/") or ref in visited or len(visited) >= 32:
            return {}
        visited.add(ref)
        node = document
        for token in ref[2:].split("/"):
            node = mapping(node).get(token.replace("~1", "/").replace("~0", "~"))
    return mapping(node)


def target(value):
    if not isinstance(value, str) or any(c in value for c in "{} $"):
        return None
    try:
        uri = urlsplit(value if "://" in value else "//" + value)
        if not uri.hostname or uri.username or uri.password or uri.query or uri.fragment:
            return None
        return label(uri.netloc.lower() + uri.path.rstrip("/"))
    except ValueError:
        return None


def message_key(document, node, fallback=None):
    message = reference(document, node)
    return label(message.get("name") or message.get("messageId") or fallback)


def async_operations(document):
    version = document.get("asyncapi", "")
    if not isinstance(version, str) or not version.startswith(("2.", "3.")):
        return
    channels = mapping(document.get("channels"))
    if version.startswith("2."):
        for channel_name, raw in channels.items():
            channel = reference(document, raw)
            for key, role in (("publish", "receive"), ("subscribe", "send")):
                operation = reference(document, channel.get(key))
                if operation:
                    message = reference(document, operation.get("message"))
                    alternatives = sequence(message.get("oneOf")) or [operation.get("message")]
                    yield role, channel_name, channel, alternatives, operation.get("operationId")
        return
    for operation_name, raw in mapping(document.get("operations")).items():
        operation = reference(document, raw)
        role = operation.get("action")
        channel = reference(document, operation.get("channel"))
        if role in ("send", "receive") and channel:
            messages = sequence(operation.get("messages"))
            if not messages:
                messages = [{"$ref": f"#/channels/{key}/messages/{message_key_name}"}
                            for key, raw_channel in channels.items() if reference(document, raw_channel) is channel
                            for message_key_name in mapping(channel.get("messages"))]
            yield role, channel.get("address"), channel, messages, operation_name


def async_rows(document, file):
    servers = mapping(document.get("servers"))
    for role, address, channel, messages, symbol in async_operations(document):
        destination = label(address)
        if not destination:
            continue
        configured = sequence(channel.get("servers")) or list(servers)
        for raw in configured:
            server = reference(document, servers.get(raw) if isinstance(raw, str) else raw)
            protocol = server.get("protocol")
            implementation = label(protocol)
            endpoint = target(server.get("host") or server.get("url"))
            namespace = label(server.get("pathname", "/"))
            if implementation not in BROKERS or not endpoint or not namespace:
                continue
            for message in messages or [None]:
                ref = mapping(message).get("$ref")
                fallback = ref.rsplit("/", 1)[-1] if isinstance(ref, str) and ref.startswith("#/") else None
                name = message_key(document, message, fallback)
                yield {"protocol": "messaging", "transport": BROKERS[implementation],
                       "role": role, "target": (endpoint + namespace).rstrip("/"), "address": destination,
                       "message": name, "symbol": label(symbol) or destination, "file": file}


def grpc_rows(source, document, file):
    for entry in sequence(document.get("bindings")):
        entry = mapping(entry)
        method = entry.get("method")
        role = entry.get("role")
        proto = entry.get("proto")
        endpoint = target(entry.get("target"))
        if (role not in ("client", "server") or not isinstance(method, str) or not RPC_METHOD.fullmatch(method)
                or not isinstance(proto, str) or not permitted_path(proto) or not proto.endswith(".proto")
                or not endpoint or not (source / proto).is_file()):
            continue
        service, operation = method.rsplit("/", 1)
        content = (source / proto).read_text(encoding="utf-8", errors="replace")
        content = re.sub(r"/\*[\s\S]*?\*/|//[^\n]*", "", content)
        package = re.search(r"\bpackage\s+([\w.]+)\s*;", content)
        prefix, _, short = service.rpartition(".")
        if prefix != (package[1] if package else ""):
            continue
        block = re.search(r"\bservice\s+" + re.escape(short) + r"\s*\{((?:[^{}]|\{[^{}]*\})*)\}", content)
        if not block or not re.search(r"\brpc\s+" + re.escape(operation) + r"\s*\(", block[1]):
            continue
        yield {"protocol": "grpc", "transport": "grpc", "role": role, "target": endpoint,
               "address": method, "message": None, "symbol": method, "file": proto, "binding": file}


def extract(source):
    rows, issues = [], []
    for path in sorted(source.rglob("*")):
        name = path.name.casefold()
        if name not in ASYNC_FILES | {GRPC_BINDINGS} or not path.is_file():
            continue
        file = path.relative_to(source).as_posix()
        document = load_document(path)
        found = list(async_rows(document, file) if name in ASYNC_FILES else grpc_rows(source, document, file))
        if not found:
            issues.append({"protocol": "messaging" if name in ASYNC_FILES else "grpc",
                           "file": file, "status": "unverified"})
        rows.extend(found)
    return rows, issues


def correlate(observations, records, edge):
    groups = {}
    for project, observation in sorted(observations.items()):
        for item in observation["data"]["protocols"]:
            key = (item["protocol"], item["transport"], item["target"], item["address"])
            groups.setdefault(key, []).append((project, item))
    for (protocol, transport, endpoint, address), members in groups.items():
        rpc_providers = {project for project, item in members if item["role"] == "server"}
        for consumer, call in members:
            if call["role"] not in {"client", "receive"}:
                continue
            for provider, declaration in members:
                if consumer == provider or declaration["role"] not in {"server", "send"}:
                    continue
                message = call["message"] or declaration["message"]
                if call["message"] and declaration["message"] and call["message"] != declaration["message"]:
                    continue
                if protocol == "grpc":
                    status = "confirmed" if len(rpc_providers) == 1 else "ambiguous"
                else:
                    status = "confirmed" if message and call["message"] == declaration["message"] else "candidate"
                evidence = [{"project": project, "revision": records[project]["commit"],
                             "file": item["file"], "line": None, "kind": kind,
                             **({"binding": item["binding"]} if "binding" in item else {})}
                            for project, item, kind in ((consumer, call, "call"), (provider, declaration, "endpoint"))]
                yield edge(protocol, consumer, provider, call["symbol"], declaration["symbol"], address,
                           evidence, status, transport=transport, target=endpoint, message=message)
