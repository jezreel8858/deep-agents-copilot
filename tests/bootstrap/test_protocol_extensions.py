"""Regression tests for cross-repository evidence and contract classification."""

from __future__ import annotations

import json
import shutil
from types import SimpleNamespace

import jsonschema
import pytest
from test_ecosystem import ROOT, fixture_root, git, invoke, repo

from tools.bootstrap import compatibility
from tools.bootstrap.__main__ import catalog_key
from tools.bootstrap.storage import publish_state
from tools.bootstrap.integrations import catalog, make_edge
from tools.bootstrap.protocols import async_rows
from tools.bootstrap.telemetry import runtime_edges


def async3(role, *, required=()):
    return {
        "asyncapi": "3.0.0",
        "servers": {"k": {"host": "broker.example.invalid:9092", "protocol": "kafka"}},
        "channels": {"orders": {"address": "orders.created", "messages": {
            "order": {"name": "OrderPlaced", "payload": {"type": "object", "required": list(required),
                      "properties": {"id": {"type": "string"}}}},
        }}},
        "operations": {"handle": {"action": role, "channel": {"$ref": "#/channels/orders"}}},
    }


def attributes(**fields):
    return [{"key": key.replace("_", "."), "value": {"stringValue": value}} for key, value in fields.items()]


def resource(service, revision, spans, environment="staging"):
    return {"resource": {"attributes": attributes(service_name=service, service_version=revision,
                                                   deployment_environment_name=environment)},
            "scopeSpans": [{"spans": spans}]}


def span(trace, id_, kind, attrs, **details):
    return {"traceId": trace, "spanId": id_, "kind": kind, "attributes": attrs, **details}


def test_cross_repo_static_and_runtime_evidence(tmp_path, capsys):
    root = fixture_root(tmp_path)
    proto = "syntax = \"proto3\"; package orders.v1; message Request {} service Orders { rpc Get(Request) returns (Request); }"

    def project(name, role, rpc_role):
        binding = {"bindings": [{"role": rpc_role, "method": "orders.v1.Orders/Get",
                                 "proto": "orders.proto", "target": "orders.example.invalid:443"}]}
        path = repo(tmp_path / name, {"asyncapi.json": json.dumps(async3(role)), "orders.proto": proto,
                                      "grpc-contracts.json": json.dumps(binding)})
        import subprocess
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=path, text=True).strip()
        return {"path": str(path), "branch": "main", "commit": commit, "origins": [], "http_rewrites": [], "trace_services": [name]}

    records = {"api": project("api", "send", "server"), "web": project("web", "receive", "client")}
    data, cache, scans = catalog(root, records, {}, {})
    schema = json.loads((ROOT / ".github/schemas/integration-catalog.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(data, schema)
    assert scans == 2
    assert {edge["protocol"]: edge["status"] for edge in data["integrations"]} == {
        "grpc": "confirmed", "messaging": "confirmed",
    }
    warm, _, scans = catalog(root, records, data, cache)
    assert warm == data and scans == 0

    trace = "a" * 32
    client_id = "a" * 16
    producer_id = "c" * 16
    client = span(trace, client_id, 3, attributes(http_request_method="GET", url_full="https://example.invalid/private"))
    server = span(trace, "b" * 16, 2, attributes(http_request_method="GET", http_route="/orders/{id}"),
                  parentSpanId=client_id, startTimeUnixNano="100", endTimeUnixNano="300")
    message = attributes(messaging_system="kafka", messaging_destination_name="orders.created")
    producer = span(trace, producer_id, 4, message)
    subscriber = span("b" * 32, "d" * 16, 5, message, links=[{"traceId": trace, "spanId": producer_id}])
    rpc = attributes(rpc_system="grpc", rpc_method="orders.v1.Orders/Get")
    rpc_client = span(trace, "e" * 16, 3, rpc)
    rpc_server = span(trace, "f" * 16, 2, rpc, parentSpanId="e" * 16)
    telemetry = {"resourceSpans": [
        resource("web", records["web"]["commit"], [client, subscriber, rpc_client]),
        resource("api", records["api"]["commit"], [server, producer, rpc_server]),
        resource("api", "0" * 40, [server]),
        resource("api", records["api"]["commit"], [server], "production"),
    ]}
    workspace_file = root / ".context/traces.json"
    workspace_file.parent.mkdir()
    workspace_file.write_text(json.dumps(telemetry), encoding="utf-8")
    runtime = runtime_edges(root, workspace_file, records, "staging", make_edge)
    assert {(edge["protocol"], edge["consumer"]["project"], edge["provider"]["project"])
            for edge in runtime} == {("http", "web", "api"), ("grpc", "web", "api"), ("messaging", "web", "api")}
    assert all(edge["observations"] == 1 for edge in runtime)
    received = next(edge for edge in runtime if edge["protocol"] == "http")
    assert (received["first_seen_unix_nano"], received["last_seen_unix_nano"]) == ("100", "300")
    assert "private" not in json.dumps(runtime)
    jsonschema.validate({**data, "integrations": runtime}, schema)
    assert runtime_edges(root, workspace_file, records, "production", make_edge) == []
    import yaml
    (root / ".github/projects.local.yaml").write_text(
        yaml.safe_dump({"projetos": [{"id": name, "path_externo": record["path"]} for name, record in records.items()]}),
        encoding="utf-8",
    )
    publish_state(root, {"schema_version": 1, "catalog_key": catalog_key(root, records),
                         "catalog": data, "projects": records})
    result = invoke(root, capsys, "query", "--allow-root", str(tmp_path), "--project", "web",
                    "--trace-file", ".context/traces.json", "--environment", "staging")
    assert result["status"] == "READY"
    assert len([row for row in result["integrations"]["integrations"] if row.get("routing") == "runtime"]) == 3


def test_asyncapi_v2_publish_is_application_receive():
    document = {
        "asyncapi": "2.6.0", "servers": {"x": {"url": "broker:5672", "protocol": "amqp"}},
        "channels": {"orders": {"publish": {"message": {"name": "OrderPlaced"}}}},
    }
    row, = async_rows(document, "asyncapi.json")
    assert row["role"] == "receive"
    assert row["transport"] == "amqp"


def test_contract_cli_flags_directional_schema_breaking(tmp_path, capsys):
    root = fixture_root(tmp_path)
    service = repo(tmp_path / "service", {"asyncapi.json": json.dumps(async3("receive"))})
    producer = repo(tmp_path / "producer", {"asyncapi.json": json.dumps(async3("send"))})
    git(service, "branch", "baseline")
    git(producer, "branch", "baseline")
    (service / "asyncapi.json").write_text(json.dumps(async3("receive", required=["id"])), encoding="utf-8")
    git(service, "add", ".")
    git(service, "commit", "--no-gpg-sign", "-m", "restrict message")
    import yaml
    overlay = root / ".github/projects.local.yaml"
    overlay.write_text(yaml.safe_dump({"projetos": [
        {"id": "svc", "path_externo": str(service)}, {"id": "producer", "path_externo": str(producer)},
    ]}), encoding="utf-8")
    result = invoke(root, capsys, "contracts", "--project", "svc", "--baseline-ref", "baseline", "--allow-root", str(tmp_path))
    assert result["status"] == "BLOCKED"
    finding, = result["integrations"]["compatibility"][0]["findings"]
    assert finding["severity"] == "BREAKING"
    assert finding["route"] == "orders.created"
    assert finding["affected_projects"] == ["producer"]
    assert not (root / ".context").exists()


def test_oasdiff_and_buf_results_are_normalized(tmp_path, monkeypatch):
    base, head = tmp_path / "base", tmp_path / "head"
    base.mkdir()
    head.mkdir()
    b, h = base / "openapi.json", head / "openapi.json"
    b.write_text('{"paths":{}}')
    h.write_text('{"paths":{"/orders":{}}}')
    monkeypatch.setattr(compatibility, "execute", lambda *_: SimpleNamespace(
        stdout='[{"id":"api-removed","level":3,"operation":"get","path":"/orders/{id}"}]', returncode=0,
    ))
    row, = compatibility.compare_http({"openapi.json": b}, {"openapi.json": h}, "oasdiff", tmp_path)
    assert row["severity"] == "BREAKING" and row["route"] == "/orders/{id}" and row["operation"] == "GET"
    monkeypatch.setattr(compatibility, "execute", lambda *_: SimpleNamespace(
        stdout='[{"id":"api-warning","level":2,"operation":"get","path":"/orders"}]', returncode=0,
    ))
    warning, = compatibility.compare_http({"openapi.json": b}, {"openapi.json": h}, "oasdiff", tmp_path)
    assert warning["severity"] == "POTENTIAL_BREAKING"
    row, = compatibility.compare_http({"openapi.json": b}, {"openapi.json": h}, None, tmp_path)
    assert row["severity"] == "UNVERIFIED"
    h.write_text('{"paths":{},"components":{"schemas":{"X":{"$ref":"https://example.invalid"}}}}')
    row, = compatibility.compare_http({"openapi.json": b}, {"openapi.json": h}, "oasdiff", tmp_path)
    assert row["rule"] == "OPENAPI_EXTERNAL_REFERENCE"
    b, h = base / "order.proto", head / "order.proto"
    b.write_text("old")
    h.write_text("changed")
    monkeypatch.setattr(compatibility, "execute", lambda *_: SimpleNamespace(
        stdout=json.dumps({"type": "FIELD_SAME_TYPE", "path": "new" + chr(92) + "order.proto", "start_line": 1}), returncode=100,
    ))
    row, = compatibility.compare_grpc({"order.proto": b}, {"order.proto": h}, "buf", tmp_path)
    assert row["rule"] == "FIELD_SAME_TYPE" and row["severity"] == "BREAKING"


def test_asyncapi_avro_directional_reader_resolution(tmp_path):
    def contract(path, fields, role):
        doc = async3(role)
        message = doc["channels"]["orders"]["messages"]["order"]
        message["payload"] = {"schemaFormat": "application/vnd.apache.avro+json;version=1.12.0",
                              "schema": {"type": "record", "name": "Order", "fields": fields}}
        path.write_text(json.dumps(doc), encoding="utf-8")

    b, h = tmp_path / "before.json", tmp_path / "after.json"
    old = [{"name": "id", "type": "int"}]
    new = [{"name": "id", "type": "long"}, {"name": "note", "type": "string", "default": ""}]
    contract(b, old, "receive")
    contract(h, new, "receive")
    field, = compatibility.compare_messaging({"asyncapi.json": b}, {"asyncapi.json": h})
    assert field["severity"] == "COMPATIBLE"
    contract(b, old, "send")
    contract(h, new, "send")
    field, = compatibility.compare_messaging({"asyncapi.json": b}, {"asyncapi.json": h})
    assert field["severity"] == "BREAKING"



@pytest.mark.skipif(not shutil.which("oasdiff"), reason="real oasdiff not installed")
def test_real_oasdiff_reports_removed_operation(tmp_path):
    before = {"openapi": "3.0.3", "info": {"title": "API", "version": "1"},
              "paths": {"/orders": {"get": {"responses": {"200": {"description": "OK"}}}}}}
    after = {**before, "paths": {}}
    a, b = tmp_path / "before.json", tmp_path / "after.json"
    a.write_text(json.dumps(before), encoding="utf-8")
    b.write_text(json.dumps(after), encoding="utf-8")
    assert any(finding["severity"] == "BREAKING" for finding in compatibility.compare_http(
        {"openapi.json": a}, {"openapi.json": b}, shutil.which("oasdiff"), tmp_path,
    ))


@pytest.mark.skipif(not shutil.which("buf"), reason="real Buf not installed")
def test_real_buf_reports_changed_rpc_response(tmp_path):
    before = 'syntax = "proto3"; package v1; message A {} message B {} service Orders { rpc Get(A) returns (A); }'
    a, b = tmp_path / "before.proto", tmp_path / "after.proto"
    a.write_text(before, encoding="utf-8")
    b.write_text(before.replace("returns (A)", "returns (B)"), encoding="utf-8")
    assert any(finding["severity"] == "BREAKING" for finding in compatibility.compare_grpc(
        {"orders.proto": a}, {"orders.proto": b}, shutil.which("buf"), tmp_path,
    ))


def test_nullable_and_length_contract_direction():
    assert compatibility.schema_subset({"type": "string"}, {"type": ["string", "null"]}) is True
    assert compatibility.schema_subset({"type": ["string", "null"]}, {"type": "string"}) is False
    assert compatibility.schema_subset({"type": "string", "minLength": 3}, {"type": "string", "minLength": 2}) is True
    assert compatibility.schema_subset({"type": "string"}, {"type": "string", "maxLength": 12}) is False


def test_spring_amqp_extract_and_correlate(tmp_path):
    from tools.bootstrap.protocols import extract, correlate

    prod = tmp_path / "prod"
    (prod / "src" / "main" / "java").mkdir(parents=True)
    (prod / "src" / "main" / "java" / "RabbitConfig.java").write_text(
        'public class RabbitConfig { public static final String EXCHANGE = "soma.ex"; public static final String QUEUE_X = "soma.x.queue"; }',
        encoding="utf-8",
    )
    (prod / "src" / "main" / "java" / "Sender.java").write_text(
        'public class Sender { void send(Object dto) { rabbitTemplate.convertAndSend(RabbitConfig.EXCHANGE, RabbitConfig.QUEUE_X, dto); } }',
        encoding="utf-8",
    )

    cons = tmp_path / "cons"
    (cons / "src" / "main" / "java").mkdir(parents=True)
    (cons / "src" / "main" / "java" / "RabbitConfig.java").write_text(
        'public class RabbitConfig { public static final String QUEUE_X = "soma.x.queue"; }',
        encoding="utf-8",
    )
    (cons / "src" / "main" / "java" / "Listener.java").write_text(
        'public class Listener { @RabbitListener(queues = RabbitConfig.QUEUE_X) public void onMsg(Object dto) {} }',
        encoding="utf-8",
    )

    prod_rows, _ = extract(prod)
    cons_rows, _ = extract(cons)
    observations = {
        "prod": {"data": {"protocols": prod_rows}},
        "cons": {"data": {"protocols": cons_rows}},
    }
    records = {"prod": {"commit": "a" * 40}, "cons": {"commit": "b" * 40}}
    edges = list(correlate(observations, records, make_edge))
    assert len(edges) == 1
    assert edges[0]["protocol"] == "messaging"
    assert edges[0]["transport"] == "amqp"
    assert edges[0]["route"] == "soma.x.queue"
    assert edges[0]["consumer"]["project"] == "cons"
    assert edges[0]["provider"]["project"] == "prod"


def test_soap_jaxws_extract_and_correlate(tmp_path):
    from tools.bootstrap.protocols import extract, correlate

    client_proj = tmp_path / "transmissao"
    (client_proj / "src" / "main" / "java").mkdir(parents=True)
    (client_proj / "src" / "main" / "java" / "ObterVistoriaWebService.java").write_text(
        '@WebServiceClient(name = "ObterVistoriaWebService", targetNamespace = "http://ws.example.invalid/")\n'
        'public class ObterVistoriaWebService {}',
        encoding="utf-8",
    )

    server_proj = tmp_path / "soma"
    (server_proj / "ws" / "src" / "main" / "java").mkdir(parents=True)
    (server_proj / "ws" / "src" / "main" / "java" / "ObterVistoriaWeb.java").write_text(
        '@WebService(targetNamespace = "http://ws.example.invalid/")\n'
        'public class ObterVistoriaWeb {}',
        encoding="utf-8",
    )

    c_rows, _ = extract(client_proj)
    s_rows, _ = extract(server_proj)
    observations = {
        "transmissao": {"data": {"protocols": c_rows}},
        "soma": {"data": {"protocols": s_rows}},
    }
    records = {"transmissao": {"commit": "a" * 40}, "soma": {"commit": "b" * 40}}
    edges = list(correlate(observations, records, make_edge))
    assert len(edges) == 1
    assert edges[0]["protocol"] == "soap"
    assert edges[0]["route"] == "ObterVistoriaWeb"
    assert edges[0]["consumer"]["project"] == "transmissao"
    assert edges[0]["provider"]["project"] == "soma"
