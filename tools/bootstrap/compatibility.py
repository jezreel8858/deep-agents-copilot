"""Compare committed API contracts without building or starting project code."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from local_chat_gateway.knowledge_refresh import git, permitted_path, snapshot_source
from local_chat_gateway.project_overlay import OverlayError

from .avro import reader_can_read
from .integrations import catalog
from .projects import indexable_blob, snapshot_path
from .protocols import ASYNC_FILES, async_operations, async_rows, label, load_document, mapping, reference


HTTP_FILES = {stem + suffix for stem in ("openapi", "swagger") for suffix in (".json", ".yaml", ".yml")}
COMMIT = re.compile(r"[a-f0-9]{40}(?:[a-f0-9]{24})?")
SAFE_REF = re.compile(r"[A-Za-z0-9_./-]{1,255}")
HTTP_ROUTE = re.compile(r"/[A-Za-z0-9_./{}:@+%=-]{0,511}")
PORTABLE_KEYWORDS = {"type", "properties", "required", "additionalProperties", "items", "enum",
                     "minLength", "maxLength", "minItems", "maxItems", "uniqueItems", "minProperties", "maxProperties"}
NON_VALIDATION = {"title", "description", "examples", "example", "$comment"}


def inventory(source):
    result = {"http": {}, "grpc": {}, "messaging": {}}
    for path in sorted(source.rglob("*")):
        if not path.is_file():
            continue
        name = path.name.casefold()
        protocol = "http" if name in HTTP_FILES else "messaging" if name in ASYNC_FILES else (
            "grpc" if path.suffix == ".proto" else None
        )
        if protocol:
            result[protocol][path.relative_to(source).as_posix()] = path
    return result


def finding(protocol, file, severity, rule, **details):
    return {"protocol": protocol, "file": file, "severity": severity, "rule": rule, **details}


def iter_refs(document):
    queue, visited = [document], set()
    while queue:
        node = queue.pop()
        if isinstance(node, (dict, list)):
            if id(node) in visited:
                continue
            visited.add(id(node))
        if isinstance(node, dict):
            if "$ref" in node:
                yield node["$ref"]
            queue.extend(node.values())
        elif isinstance(node, list):
            queue.extend(node)


def execute(command, workdir):
    try:
        return subprocess.run(
            command, cwd=workdir, stdin=subprocess.DEVNULL, capture_output=True,
            text=True, encoding="utf-8", timeout=60, check=False,
        )
    except (OSError, subprocess.TimeoutExpired, UnicodeError):
        return None


def without_identical_moves(base, head):
    removed, added = set(base) - set(head), set(head) - set(base)
    ignored_old, ignored_new = set(), set()
    for path in sorted(removed):
        document = load_document(base[path])
        if not document or any(not isinstance(ref, str) or not ref.startswith("#/") for ref in iter_refs(document)):
            continue
        previous = base[path].read_bytes()
        matches = [name for name in added - ignored_new if head[name].read_bytes() == previous]
        if len(matches) == 1:
            ignored_old.add(path)
            ignored_new.add(matches[0])
    return ({key: file for key, file in base.items() if key not in ignored_old},
            {key: file for key, file in head.items() if key not in ignored_new})


def compare_http(base, head, executable, workdir):
    base, head = without_identical_moves(base, head)
    for path in sorted(base.keys() | head.keys()):
        if path not in head:
            yield finding("http", path, "BREAKING", "OPENAPI_DOCUMENT_REMOVED")
            continue
        if path not in base:
            yield finding("http", path, "COMPATIBLE", "OPENAPI_DOCUMENT_ADDED")
            continue
        if base[path].read_bytes() == head[path].read_bytes():
            continue
        documents = [load_document(base[path]), load_document(head[path])]
        if not all(document and isinstance(document.get("paths"), dict) for document in documents):
            yield finding("http", path, "UNVERIFIED", "OPENAPI_INVALID")
            continue
        if any(not isinstance(ref, str) or not ref.startswith("#/")
               for document in documents for ref in iter_refs(document)):
            yield finding("http", path, "UNVERIFIED", "OPENAPI_EXTERNAL_REFERENCE")
            continue
        if not executable:
            yield finding("http", path, "UNVERIFIED", "OASDIFF_UNAVAILABLE")
            continue
        run = execute([executable, "breaking", str(base[path]), str(head[path]), "--format", "json",
                       "--allow-external-refs=false", "--fail-on", "ERR"], workdir)
        try:
            violations = json.loads(run.stdout) if run and run.stdout.strip() else []
        except ValueError:
            violations = None
        if not run or run.returncode not in (0, 1) or not isinstance(violations, list) or (run.returncode and not violations):
            yield finding("http", path, "UNVERIFIED", "OASDIFF_FAILED")
        elif not violations:
            yield finding("http", path, "COMPATIBLE", "OASDIFF_NO_BREAKING_CHANGES")
        else:
            for raw in violations:
                item = mapping(raw)
                rule = label(item.get("id")) or "OASDIFF_BREAKING_CHANGE"
                operation = label(item.get("operation"))
                route = item.get("path")
                severity = {3: "BREAKING", 2: "POTENTIAL_BREAKING", 1: "COMPATIBLE"}.get(item.get("level"), "UNVERIFIED")
                yield finding("http", path, severity, rule, operation=operation.upper() if operation else None,
                              route=route if isinstance(route, str) and HTTP_ROUTE.fullmatch(route) else None)


def compare_grpc(base, head, executable, workdir):
    if not base or (base.keys() == head.keys() and all(base[path].read_bytes() == head[path].read_bytes() for path in base)):
        return
    if not head:
        yield finding("grpc", None, "BREAKING", "PROTOBUF_CONTRACT_REMOVED")
        return
    if not executable:
        yield finding("grpc", None, "UNVERIFIED", "BUF_UNAVAILABLE")
        return
    # Copy only .proto inputs. Project config, dependencies and plugins are not loaded.
    for side, files in (("old", base), ("new", head)):
        destination = workdir / side
        destination.mkdir()
        (destination / "buf.yaml").write_text("version: v2\nbreaking:\n  use: [FILE]\n", encoding="utf-8")
        for path, source in files.items():
            output = destination / path
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, output)
    run = execute([executable, "breaking", "new", "--against", "old", "--error-format", "json",
                   "--disable-symlinks"], workdir)
    if run and run.returncode == 0:
        yield finding("grpc", None, "COMPATIBLE", "BUF_NO_BREAKING_CHANGES")
        return
    try:
        violations = [json.loads(line) for line in run.stdout.splitlines()] if run and run.returncode == 100 else []
    except ValueError:
        violations = []
    findings = []
    for raw in violations:
        row = mapping(raw)
        rule = label(row.get("type"))
        path = row.get("path")
        if not rule or not isinstance(path, str):
            continue
        # Buf includes the compared source directory and uses native separators.
        source = path.replace(chr(92), "/")
        if source.startswith(("new/", "old/")):
            source = source.split("/", 1)[1]
        if source not in base.keys() | head.keys() or not permitted_path(source):
            continue
        findings.append(finding("grpc", source, "BREAKING", rule,
                                line=row.get("start_line") if type(row.get("start_line")) is int else None))
    if not findings:
        yield finding("grpc", None, "UNVERIFIED", "BUF_COULD_NOT_COMPARE")
    else:
        yield from findings


def size_bounds(left, right, suffix):
    minimum = "min" + suffix
    maximum = "max" + suffix
    for schema in (left, right):
        if any(key in schema and (type(schema[key]) is not int or schema[key] < 0)
               for key in (minimum, maximum)):
            return None
        if schema.get(minimum, 0) > schema.get(maximum, float("inf")):
            return None
    if (left.get(minimum, 0), left.get(maximum, float("inf"))) == (
        right.get(minimum, 0), right.get(maximum, float("inf")),
    ):
        return True
    if left.get(minimum, 0) < right.get(minimum, 0) or left.get(maximum, float("inf")) > right.get(maximum, float("inf")):
        # Other constraints can make a wider declared range unreachable.
        return False if suffix == "Length" else None
    return True


def union_subset(left, right, left_types, right_types, depth):
    if not left_types or not right_types or not all(isinstance(item, str) for item in left_types + right_types):
        return None
    outcomes = []
    for source_type in left_types:
        options = [schema_subset({**left, "type": source_type}, {**right, "type": target_type}, depth + 1)
                   for target_type in right_types]
        outcomes.append(True if True in options else None if None in options else False)
    return False if False in outcomes else None if None in outcomes else True


def schema_subset(left, right, depth=0):
    """Compare a closed subset of JSON Schema. Return None when it cannot be proven."""
    if depth > 32 or not isinstance(left, dict) or not isinstance(right, dict):
        return None
    if (set(left) | set(right)) - PORTABLE_KEYWORDS - NON_VALIDATION:
        return None
    if not left.get("type") or not right.get("type"):
        return None
    allowed = {"null", "boolean", "object", "array", "number", "integer", "string"}
    a, b = left["type"], right["type"]
    if isinstance(a, list) or isinstance(b, list):
        if "enum" in left or "enum" in right:
            return None
        return union_subset(left, right, a if isinstance(a, list) else [a], b if isinstance(b, list) else [b], depth)
    if not isinstance(a, str) or not isinstance(b, str) or a not in allowed or b not in allowed:
        return None
    if "enum" in left or "enum" in right:
        # Mixed value constraints need a schema evaluator.
        if a != b or a in {"object", "array"} or (set(left) | set(right)) & {"minLength", "maxLength"}:
            return None
        if "enum" in right:
            if not isinstance(right["enum"], list) or "enum" in left and not isinstance(left["enum"], list):
                return None
            return "enum" in left and all(value in right["enum"] for value in left["enum"])
        return True
    if a != b:
        return a == "integer" and b == "number"
    if a == "string":
        return size_bounds(left, right, "Length")
    if a == "array":
        bounds = size_bounds(left, right, "Items")
        if bounds is None:
            return None
        if "uniqueItems" in right and type(right["uniqueItems"]) is not bool:
            return None
        if "uniqueItems" in left and type(left["uniqueItems"]) is not bool:
            return None
        unique = True if not right.get("uniqueItems") or left.get("uniqueItems") else None
        if "items" not in right:
            return bounds if unique else None
        if "items" not in left:
            return False if left.get("maxItems", 1) > 0 else True
        items = schema_subset(left["items"], right["items"], depth + 1)
        if items is False:
            return False if left.get("maxItems", 1) > 0 else True
        return True if items and bounds and unique else None
    if a != "object":
        return True
    p, q = left.get("properties", {}), right.get("properties", {})
    required_p, required_q = left.get("required", []), right.get("required", [])
    extra_p, extra_q = left.get("additionalProperties", True), right.get("additionalProperties", True)
    if (not isinstance(p, dict) or not isinstance(q, dict) or not isinstance(required_p, list)
            or not isinstance(required_q, list) or not all(isinstance(name, str) for name in required_p + required_q)
            or not isinstance(extra_p, bool) or not isinstance(extra_q, bool)):
        return None
    if not set(required_q) <= set(required_p) or extra_p and not extra_q:
        return False
    if not extra_q and any(name not in q for name in p):
        return False
    if extra_p and any(name not in p for name in q):
        return False
    comparisons = [schema_subset(p[name], q[name], depth + 1) for name in p.keys() & q.keys()]
    bounds = size_bounds(left, right, "Properties")
    return False if False in comparisons else None if None in comparisons or bounds is not True else True


def messaging_contracts(document, file):
    routes = list(async_rows(document, file))
    result = {}
    for role, address, _, messages, _ in async_operations(document):
        for raw in messages:
            message = reference(document, raw)
            ref = mapping(raw).get("$ref")
            fallback = ref.rsplit("/", 1)[-1] if isinstance(ref, str) and ref.startswith("#/") else None
            name = label(message.get("name") or message.get("messageId") or fallback)
            raw_payload = message.get("payload")
            payload = reference(document, raw_payload) if isinstance(raw_payload, dict) else raw_payload
            schema_format = message.get("schemaFormat")
            if isinstance(payload, dict) and "schemaFormat" in payload and "schema" in payload:
                schema_format, embedded = payload["schemaFormat"], payload["schema"]
                payload = reference(document, embedded) if isinstance(embedded, dict) else embedded
            for row in routes:
                if (role, address, name) != (row["role"], row["address"], row["message"]):
                    continue
                key = (role, row["transport"], row["target"], address, name)
                entry = {"payload": payload, "headers": reference(document, message.get("headers")),
                         "format": schema_format, "content_type": message.get("contentType", document.get("defaultContentType"))}
                if key in result and result[key] != entry:
                    result[key] = None
                else:
                    result[key] = entry
    return result


def compare_messaging(base, head):
    base, head = without_identical_moves(base, head)
    for file in sorted(base.keys() | head.keys()):
        if file not in head:
            yield finding("messaging", file, "BREAKING", "ASYNCAPI_DOCUMENT_REMOVED")
            continue
        if file not in base:
            yield finding("messaging", file, "COMPATIBLE", "ASYNCAPI_DOCUMENT_ADDED")
            continue
        if head[file].read_bytes() == base[file].read_bytes():
            continue
        a, b = load_document(base[file]), load_document(head[file])
        if any(not isinstance(ref, str) or not ref.startswith("#/") for doc in (a, b) for ref in iter_refs(doc)):
            yield finding("messaging", file, "UNVERIFIED", "ASYNCAPI_EXTERNAL_REFERENCE")
            continue
        old, new = messaging_contracts(a, file), messaging_contracts(b, file)
        if not old or not new:
            yield finding("messaging", file, "UNVERIFIED", "ASYNCAPI_CONTRACT_UNRESOLVED")
            continue
        if old == new and a != b:
            yield finding("messaging", file, "UNVERIFIED", "ASYNCAPI_CHANGE_OUTSIDE_COVERAGE")
        for key in sorted(old):
            role, _, _, destination, name = key
            details = {"direction": role, "route": destination, "message": name}
            previous, current = old[key], new.get(key)
            if key not in new:
                yield finding("messaging", file, "BREAKING", "ASYNCAPI_OPERATION_REMOVED", **details)
            elif previous is None or current is None:
                yield finding("messaging", file, "UNVERIFIED", "ASYNCAPI_AMBIGUOUS_SCHEMA", **details)
            elif previous != current:
                if any(not item["payload"] for item in (previous, current)):
                    yield finding("messaging", file, "UNVERIFIED", "ASYNCAPI_PAYLOAD_UNRESOLVED", **details)
                    continue
                if previous["format"] != current["format"] or previous["content_type"] != current["content_type"]:
                    yield finding("messaging", file, "BREAKING", "ASYNCAPI_ENCODING_CHANGED", **details)
                    continue
                lhs, rhs = (current, previous) if role == "send" else (previous, current)
                fmt = current["format"]
                media = fmt.lower() if isinstance(fmt, str) else ""
                outcomes = []
                if lhs["payload"] != rhs["payload"]:
                    if "avro" in media:
                        outcomes.append(reader_can_read(lhs["payload"], rhs["payload"]))
                    elif not media or "jsonschema" in media or "asyncapi" in media:
                        outcomes.append(schema_subset(lhs["payload"], rhs["payload"]))
                    else:
                        outcomes.append(None)
                if lhs["headers"] != rhs["headers"]:
                    outcomes.append(schema_subset(lhs["headers"], rhs["headers"]))
                severity = "BREAKING" if False in outcomes else "UNVERIFIED" if None in outcomes else "COMPATIBLE"
                yield finding("messaging", file, severity, "ASYNCAPI_SCHEMA_CHANGED", **details)


def resolve_baselines(projects, baseline_ref):
    if not SAFE_REF.fullmatch(baseline_ref) or baseline_ref.startswith("-") or ".." in baseline_ref:
        raise OverlayError("invalid baseline reference")
    baselines = {}
    for project, record in projects.items():
        try:
            raw = git(Path(record["path"]), "rev-parse", "--verify", "--end-of-options",
                      baseline_ref + "^{commit}").decode().strip()
        except (OSError, RuntimeError, ValueError):
            continue
        if COMMIT.fullmatch(raw):
            baselines[project] = {**record, "commit": raw}
    return baselines


def unavailable_contracts(repo, commit, files):
    entries = git(repo, "ls-tree", "-r", "--name-only", "-z", commit).split(b"\0")
    loaded = set().union(*(group.keys() for group in files.values()))
    for raw in entries:
        if not raw:
            continue
        path = raw.decode("utf-8", errors="replace")
        name = Path(path).name.casefold()
        if (name in HTTP_FILES | ASYNC_FILES or name.endswith(".proto")) and path not in loaded:
            yield finding("all", None, "UNVERIFIED", "COMMITTED_CONTRACT_EXCLUDED")


def affected_integrations(project, findings, edges):
    from contract_parser import normalize_route_path

    for item in findings:
        is_receiver = item.get("direction") == "receive"
        subject = "consumer" if is_receiver else "provider"
        other = "provider" if is_receiver else "consumer"
        route = item.get("route")
        if item["protocol"] == "http" and route:
            route = normalize_route_path(route)
        item["affected_projects"] = sorted({
            edge[other]["project"] for edge in edges
            if edge[subject]["project"] == project and edge["protocol"] == item["protocol"]
            and (not route or edge["route"] == route)
            and (not item.get("operation") or edge.get("method") == item["operation"])
            and (not item.get("message") or edge.get("message") in {None, item["message"]})
        })


def compare_projects(root, projects, baseline_ref, selected, state):
    baselines = resolve_baselines(projects, baseline_ref)
    known = state.get("catalog", {})
    cache = state.get("observations", {})
    previous, _, _ = catalog(root, baselines, known, cache)
    current, _, _ = catalog(root, projects, known, cache)
    edges = [*previous["integrations"], *current["integrations"]]
    reports = []
    for project, record in sorted(selected.items()):
        repo = Path(record["path"])
        baseline = baselines.get(project, {}).get("commit")
        if baseline is None:
            reports.append({"project": project, "baseline": None, "revision": record["commit"], "findings": [
                finding("all", None, "UNVERIFIED", "BASELINE_UNAVAILABLE")]})
            continue
        with TemporaryDirectory(prefix="dac-contract-") as folder:
            work = Path(folder)
            sides, excluded = [], []
            for name, commit in (("base", baseline), ("head", record["commit"])):
                stage = work / name
                stage.mkdir()
                files = inventory(snapshot_source(repo, commit, stage, permit=snapshot_path, filter_blob=indexable_blob))
                sides.append(files)
                excluded.extend(unavailable_contracts(repo, commit, files))
            old, new = sides
            findings = [
                *excluded,
                *compare_http(old["http"], new["http"], shutil.which("oasdiff"), work),
                *compare_grpc(old["grpc"], new["grpc"], shutil.which("buf"), work),
                *compare_messaging(old["messaging"], new["messaging"]),
            ]
            if not any(old.values()) and not any(new.values()) and not excluded:
                findings.append(finding("all", None, "UNVERIFIED", "NO_MACHINE_READABLE_CONTRACT"))
        affected_integrations(project, findings, edges)
        reports.append({"project": project, "baseline": baseline, "revision": record["commit"], "findings": findings})
    return reports
