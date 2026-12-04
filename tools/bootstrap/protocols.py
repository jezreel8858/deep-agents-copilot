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


AMQP_CONST_RE = re.compile(r"""\bstatic\s+final\s+String\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*"([^"]+)"\s*;""")
RABBIT_LISTENER_RE = re.compile(r"""@RabbitListener\s*\([^)]*\bqueues\s*=\s*(?:\{([^}]+)\}|([^,)\s]+))""")
CONVERT_SEND_RE = re.compile(r"""\.(?:convertAndSend|convertSendAndReceive)\s*\(\s*([^,)]+)\s*,\s*([^,)]+)(?:\s*,\s*([^,)]+))?""")
BASIC_PUBLISH_RE = re.compile(r"""\.basicPublish\s*\(\s*([^,)]+)\s*,\s*([^,)]+)""")
BASIC_CONSUME_RE = re.compile(r"""\.basicConsume\s*\(\s*([^,)]+)""")


def _resolve_amqp_token(token, local_consts, global_consts):
    token = token.strip()
    if len(token) >= 2 and token[0] == '"' and token[-1] == '"':
        return label(token[1:-1])
    if "." in token:
        cls, _, const = token.rpartition(".")
        val = global_consts.get((cls.strip(), const.strip()))
        if val:
            return label(val)
        token = const.strip()
    val = local_consts.get(token)
    if val:
        return label(val)
    for (cls, const), cval in global_consts.items():
        if const == token:
            return label(cval)
    return None


def spring_amqp_rows(source):
    java_files = [
        p for p in sorted(source.rglob("*"))
        if p.is_file() and p.suffix in {".java", ".kt"}
        and "/test/" not in p.relative_to(source).as_posix()
    ]
    if not java_files:
        return
    global_consts = {}
    file_texts = []
    for path in java_files:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if not any(k in text for k in ("RabbitListener", "convertAndSend", "convertSendAndReceive", "basicPublish", "basicConsume", "QUEUE", "EXCHANGE")):
            continue
        local_consts = {}
        for cname, cval in AMQP_CONST_RE.findall(text):
            local_consts[cname] = cval
            global_consts[(path.stem, cname)] = cval
        file_texts.append((path, text, local_consts))

    seen = set()
    for path, text, local_consts in file_texts:
        file_rel = path.relative_to(source).as_posix()
        symbol = path.stem

        def _emit(role, addr):
            if not addr or (role, addr, file_rel) in seen:
                return None
            seen.add((role, addr, file_rel))
            return {
                "protocol": "messaging", "transport": "amqp", "role": role,
                "target": "rabbitmq", "address": addr, "message": None,
                "symbol": symbol, "file": file_rel,
            }

        for m in RABBIT_LISTENER_RE.finditer(text):
            raw = m.group(1) or m.group(2)
            for item in raw.split(","):
                row = _emit("receive", _resolve_amqp_token(item, local_consts, global_consts))
                if row:
                    yield row

        for m in CONVERT_SEND_RE.finditer(text):
            arg1, arg2, arg3 = m.group(1), m.group(2), m.group(3)
            addr = _resolve_amqp_token(arg2, local_consts, global_consts) if arg3 is not None else None
            if not addr:
                addr = _resolve_amqp_token(arg1, local_consts, global_consts)
            row = _emit("send", addr)
            if row:
                yield row

        for m in BASIC_PUBLISH_RE.finditer(text):
            addr = _resolve_amqp_token(m.group(2), local_consts, global_consts) or _resolve_amqp_token(m.group(1), local_consts, global_consts)
            row = _emit("send", addr)
            if row:
                yield row

        for m in BASIC_CONSUME_RE.finditer(text):
            row = _emit("receive", _resolve_amqp_token(m.group(1), local_consts, global_consts))
            if row:
                yield row


WEB_SERVICE_CLIENT_RE = re.compile(r"""@WebServiceClient\s*\(([^)]*)\)""")
WEB_SERVICE_SERVER_RE = re.compile(r"""@WebService\s*(?:\(([^)]*)\))?[\s\S]{0,400}?\bclass\s+([A-Za-z_][A-Za-z0-9_]*)""")


def _normalize_soap_name(name):
    if not name:
        return None
    return name[:-7] if name.endswith("Service") and len(name) > 7 else name


def soap_rows(source):
    java_files = [
        p for p in sorted(source.rglob("*"))
        if p.is_file() and p.suffix == ".java"
        and "/test/" not in p.relative_to(source).as_posix()
    ]
    seen = set()
    for path in java_files:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if "@WebService" not in text:
            continue
        file_rel = path.relative_to(source).as_posix()
        symbol = path.stem

        for m in WEB_SERVICE_CLIENT_RE.finditer(text):
            attrs = m.group(1)
            ns_m = re.search(r'\btargetNamespace\s*=\s*"([^"]+)"', attrs)
            name_m = re.search(r'\bname\s*=\s*"([^"]+)"', attrs)
            ns = ns_m.group(1).strip().rstrip("/") if ns_m else None
            svc = _normalize_soap_name(name_m.group(1).strip() if name_m else symbol)
            if ns and svc and ("client", ns, svc, file_rel) not in seen:
                seen.add(("client", ns, svc, file_rel))
                yield {
                    "protocol": "soap", "transport": "soap", "role": "client",
                    "target": ns, "address": svc, "message": None,
                    "symbol": symbol, "file": file_rel,
                }

        for m in WEB_SERVICE_SERVER_RE.finditer(text):
            attrs = m.group(1) or ""
            cls_name = m.group(2)
            ns_m = re.search(r'\btargetNamespace\s*=\s*"([^"]+)"', attrs)
            name_m = re.search(r'\b(?:serviceName|name)\s*=\s*"([^"]+)"', attrs)
            ns = ns_m.group(1).strip().rstrip("/") if ns_m else None
            svc = _normalize_soap_name(name_m.group(1).strip() if name_m else cls_name)
            if ns and svc and ("server", ns, svc, file_rel) not in seen:
                seen.add(("server", ns, svc, file_rel))
                yield {
                    "protocol": "soap", "transport": "soap", "role": "server",
                    "target": ns, "address": svc, "message": None,
                    "symbol": symbol, "file": file_rel,
                }


def load_document_text(text, suffix):
    try:
        data = json.loads(text) if suffix.lower() == ".json" else yaml.load(text, Loader=UniqueKeysLoader)
        if not json_tree(data):
            return {}
        return mapping(data)
    except (ValueError, yaml.YAMLError, RecursionError):
        return {}


def extract_java_protocols_from_texts(java_entries):
    global_consts = {}
    amqp_candidates = []
    soap_rows_out = []
    soap_seen = set()

    for file_rel, text in java_entries:
        if "/test/" in file_rel:
            continue
        stem = Path(file_rel).stem
        if any(k in text for k in ("RabbitListener", "convertAndSend", "convertSendAndReceive", "basicPublish", "basicConsume", "QUEUE", "EXCHANGE")):
            local_consts = {}
            for cname, cval in AMQP_CONST_RE.findall(text):
                local_consts[cname] = cval
                global_consts[(stem, cname)] = cval
            amqp_candidates.append((file_rel, stem, text, local_consts))

        if "@WebService" in text and file_rel.endswith(".java"):
            for m in WEB_SERVICE_CLIENT_RE.finditer(text):
                attrs = m.group(1)
                ns_m = re.search(r'\btargetNamespace\s*=\s*"([^"]+)"', attrs)
                name_m = re.search(r'\bname\s*=\s*"([^"]+)"', attrs)
                ns = ns_m.group(1).strip().rstrip("/") if ns_m else None
                svc = _normalize_soap_name(name_m.group(1).strip() if name_m else stem)
                if ns and svc and ("client", ns, svc, file_rel) not in soap_seen:
                    soap_seen.add(("client", ns, svc, file_rel))
                    soap_rows_out.append({
                        "protocol": "soap", "transport": "soap", "role": "client",
                        "target": ns, "address": svc, "message": None,
                        "symbol": stem, "file": file_rel,
                    })
            for m in WEB_SERVICE_SERVER_RE.finditer(text):
                attrs = m.group(1) or ""
                cls_name = m.group(2)
                ns_m = re.search(r'\btargetNamespace\s*=\s*"([^"]+)"', attrs)
                name_m = re.search(r'\b(?:serviceName|name)\s*=\s*"([^"]+)"', attrs)
                ns = ns_m.group(1).strip().rstrip("/") if ns_m else None
                svc = _normalize_soap_name(name_m.group(1).strip() if name_m else cls_name)
                if ns and svc and ("server", ns, svc, file_rel) not in soap_seen:
                    soap_seen.add(("server", ns, svc, file_rel))
                    soap_rows_out.append({
                        "protocol": "soap", "transport": "soap", "role": "server",
                        "target": ns, "address": svc, "message": None,
                        "symbol": stem, "file": file_rel,
                    })

    amqp_seen = set()
    amqp_rows_out = []
    for file_rel, symbol, text, local_consts in amqp_candidates:
        def _emit(role, addr):
            if not addr or (role, addr, file_rel) in amqp_seen:
                return
            amqp_seen.add((role, addr, file_rel))
            amqp_rows_out.append({
                "protocol": "messaging", "transport": "amqp", "role": role,
                "target": "rabbitmq", "address": addr, "message": None,
                "symbol": symbol, "file": file_rel,
            })

        for m in RABBIT_LISTENER_RE.finditer(text):
            raw = m.group(1) or m.group(2)
            for item in raw.split(","):
                _emit("receive", _resolve_amqp_token(item, local_consts, global_consts))
        for m in CONVERT_SEND_RE.finditer(text):
            arg1, arg2, arg3 = m.group(1), m.group(2), m.group(3)
            addr = _resolve_amqp_token(arg2, local_consts, global_consts) if arg3 is not None else None
            if not addr:
                addr = _resolve_amqp_token(arg1, local_consts, global_consts)
            _emit("send", addr)
        for m in BASIC_PUBLISH_RE.finditer(text):
            _emit("send", _resolve_amqp_token(m.group(2), local_consts, global_consts) or _resolve_amqp_token(m.group(1), local_consts, global_consts))
        for m in BASIC_CONSUME_RE.finditer(text):
            _emit("receive", _resolve_amqp_token(m.group(1), local_consts, global_consts))

    return amqp_rows_out + soap_rows_out


def extract_from_texts(java_entries, spec_entries, proto_texts=None):
    rows, issues = [], []
    proto_texts = proto_texts or {}
    for file_rel, text in spec_entries:
        name = Path(file_rel).name.casefold()
        suffix = Path(file_rel).suffix
        document = load_document_text(text, suffix)
        if name in ASYNC_FILES:
            found = list(async_rows(document, file_rel))
        else:
            found = []
            for entry in sequence(document.get("bindings")):
                entry = mapping(entry)
                method = entry.get("method")
                role = entry.get("role")
                proto = entry.get("proto")
                endpoint = target(entry.get("target"))
                if (role not in ("client", "server") or not isinstance(method, str) or not RPC_METHOD.fullmatch(method)
                        or not isinstance(proto, str) or not permitted_path(proto) or not proto.endswith(".proto")
                        or not endpoint or proto not in proto_texts):
                    continue
                service, operation = method.rsplit("/", 1)
                p_content = re.sub(r"/\*[\s\S]*?\*/|//[^\n]*", "", proto_texts[proto])
                package = re.search(r"\bpackage\s+([\w.]+)\s*;", p_content)
                prefix, _, short = service.rpartition(".")
                if prefix != (package[1] if package else ""):
                    continue
                block = re.search(r"\bservice\s+" + re.escape(short) + r"\s*\{((?:[^{}]|\{[^{}]*\})*)\}", p_content)
                if not block or not re.search(r"\brpc\s+" + re.escape(operation) + r"\s*\(", block[1]):
                    continue
                found.append({"protocol": "grpc", "transport": "grpc", "role": role, "target": endpoint,
                              "address": method, "message": None, "symbol": method, "file": proto, "binding": file_rel})
        if not found:
            issues.append({"protocol": "messaging" if name in ASYNC_FILES else "grpc",
                           "file": file_rel, "status": "unverified"})
        rows.extend(found)
    rows.extend(extract_java_protocols_from_texts(java_entries))
    return rows, issues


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
    rows.extend(spring_amqp_rows(source))
    rows.extend(soap_rows(source))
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
