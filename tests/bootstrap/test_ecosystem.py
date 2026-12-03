"""Exercise the real CLI and Git lifecycle with synthetic projects."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest

from tools.bootstrap.__main__ import ROOT, main
from tools.bootstrap.projects import graph_command, indexable_blob, snapshot_path
from tools.bootstrap.storage import read_state, recover_state
from local_chat_gateway.project_overlay import OverlayError, load_overlay


def git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
         "-c", "core.hooksPath=.git/disabled-hooks", *args],
        cwd=root, capture_output=True, check=True, timeout=20,
    )


def repo(root: Path, files: dict[str, str]) -> Path:
    root.mkdir()
    git(root, "init", "-b", "main")
    for name, content in files.items():
        (root / name).write_text(content, encoding="utf-8")
    git(root, "add", ".")
    git(root, "commit", "--no-gpg-sign", "-m", "fixture")
    return root


def fixture_root(tmp_path: Path) -> Path:
    root = tmp_path / "workspace"
    for relative in (
        "CLAUDE.md", ".github/copilot-instructions.md", ".github/projects.local.yaml.example",
        ".github/instructions/README.md", ".config/idea_mcp.json",
        "tools/hooks/receipt_mcp.js", "tools/hooks/validate_step_receipt.js", "tools/codegraph-visualizer/generator/contract_parser.py",
    ):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    shutil.copytree(ROOT / "docs/agent-context/templates/codegraph", root / "docs/agent-context/templates/codegraph")
    return root


def invoke(root, capsys, *args):
    code = main(args, root=root)
    output = json.loads(capsys.readouterr().out)
    schema = json.loads((ROOT / ".github/schemas/bootstrap-result.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(output, schema)
    assert code == int(output["status"] == "BLOCKED")
    return output


def test_snapshot_filters_sensitive_files_and_blobs():
    assert snapshot_path("src/controller.ts")
    assert not snapshot_path(".env.local")
    assert not snapshot_path("src/credentials.py")
    assert not snapshot_path("docs/AGENTS.md")
    assert not indexable_blob(b'password = "example-synthetic-secret"')
    assert indexable_blob(b'password = os.environ["PASSWORD"]')


def test_read_only_and_duplicate_overlay(tmp_path, capsys):
    root = fixture_root(tmp_path)
    for mode in ("status", "dry-run", "query"):
        result = invoke(root, capsys, mode)
        assert result["execution"]["files_modified"] == 0
        assert not (root / ".context").exists()
    path = root / ".github/projects.local.yaml"
    path.write_text("projetos:\n- id: same\n  path: /tmp/a\n- id: same\n  path_externo: /tmp/b\n")
    with pytest.raises(OverlayError, match="duplicate project ID"):
        load_overlay(path)
    assert invoke(root, capsys, "reconcile")["status"] == "BLOCKED"
    assert not (root / ".context/bootstrap/state.json").exists()


def test_corrupt_derived_state_can_be_preserved_for_repair(tmp_path):
    source = tmp_path / ".context/bootstrap/state.json"
    source.parent.mkdir(parents=True)
    content = b"{interrupted publication"
    source.write_bytes(content)
    state, saved = recover_state(tmp_path)
    assert not state and saved
    assert source.read_bytes() == content
    backup, = (source.parent / "recovery").iterdir()
    assert backup.read_bytes() == content


def test_mcp_provision_requires_approval_and_preserves_custom_servers(tmp_path, capsys, monkeypatch):
    from types import SimpleNamespace
    from tools.bootstrap import __main__ as cli
    from tools.bootstrap import provision

    root = fixture_root(tmp_path)
    calls = []

    def install(command, *, cwd, env, **options):
        calls.append(command)
        assert "--ignore-scripts" in command and "--save-exact" in command
        assert env["npm_config_strict_ssl"] == "true"
        name, version = command[-1].rsplit("@", 1)
        package = cwd / "node_modules" / name
        package.mkdir(parents=True)
        (package / "entry.js").write_text("", encoding="utf-8")
        manifest = {"name": name, "version": version, "bin": "entry.js"}
        (package / "package.json").write_text(json.dumps(manifest), encoding="utf-8")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(cli, "npm_command", lambda: ["fake-npm"])
    monkeypatch.setattr(provision.subprocess, "run", install)
    args = ("setup-mcp", "--server", "codegraph", "--server", "context-mode")
    proposal = invoke(root, capsys, *args)
    assert not (root / ".context").exists()
    assert proposal["status"] == "PENDING_APPROVAL"
    token = proposal["pending_actions"][0]["approval_token"]
    profile = root / ".context/bootstrap/mcp/idea.json"
    profile.parent.mkdir(parents=True)
    profile.write_text('{"servers":{"custom":{"command":"keep-me"}}}', encoding="utf-8")
    applied = invoke(root, capsys, *args, "--confirmed", "--approval-token", token)
    assert applied["status"] == "CONFIGURED"
    assert applied["execution"]["packages_installed"] == 2
    saved = json.loads(profile.read_text(encoding="utf-8"))["servers"]
    assert saved["custom"] == {"command": "keep-me"}
    assert "CODEGRAPH_REGISTRY_PATH" in saved["codegraph"]["env"]
    current = invoke(root, capsys, *args)["pending_actions"][0]["approval_token"]
    warmed = invoke(root, capsys, *args, "--confirmed", "--approval-token", current)
    assert warmed["execution"]["packages_installed"] == warmed["execution"]["files_modified"] == 0
    assert len(calls) == 2


@pytest.mark.skipif(not graph_command(), reason="local CodeGraph CLI unavailable")
def test_real_ecosystem(tmp_path, capsys):
    root = fixture_root(tmp_path)
    repos = tmp_path / "repos"
    repos.mkdir()
    angular = repo(repos / "angular", {
        "angular.json": "{}",
        "Client.ts": "export class Client { find() { return http.get('https://backend.example.invalid/items'); } "
                     "write() { return http.put('https://backend.example.invalid/items'); } }\n",
    })
    backend = repo(repos / "backend", {
        "pom.xml": "<project>spring-boot</project>",
        "Backend.java": 'import org.springframework.web.bind.annotation.*;\n'
                        '@RestController class Backend { @GetMapping("/items") Object items() { '
                        'return restTemplate.getForObject("https://service.example.invalid/value", Object.class); } }\n',
    })
    service = repo(repos / "service", {
        "Service.java": 'import org.springframework.web.bind.annotation.*;\n'
                        '@RestController class Service { @GetMapping("/value") Object value() { return null; } }\n',
    })
    scope = ("--allow-root", str(repos))
    cold = invoke(root, capsys, "reconcile")
    assert cold["startup"] == "COLD"
    assert cold["mcps"]["governance-receipt"]["status"] == "FUNCTIONAL"
    for project, origin in (
        (angular, "https://frontend.example.invalid"),
        (backend, "https://backend.example.invalid"),
        (service, "https://service.example.invalid"),
    ):
        change = ("add", *scope, "--id", project.name, "--path", str(project), "--origin", origin)
        proposal = invoke(root, capsys, *change)
        assert proposal["status"] == "PENDING_APPROVAL"
        token = proposal["pending_actions"][0]["approval_token"]
        result = invoke(root, capsys, *change, "--confirmed", "--approval-token", token)
        assert result["status"] == "DEGRADED", json.dumps(result)
        assert result["execution"]["graphs_rebuilt"] == 1
        assert not (project / ".codegraph").exists()
        assert not (project / ".codegraphrc.json").exists()

    warm = invoke(root, capsys, "reconcile", *scope)
    assert warm["startup"] == "WARM"
    assert warm["projects"]["graphs_ready"] == 3
    assert warm["execution"]["graphs_rebuilt"] == warm["execution"]["files_modified"] == 0
    assert invoke(root, capsys, "query", "--allow-root", str(angular))["status"] == "NOT_VERIFIED"
    out = invoke(root, capsys, "query", *scope)
    schema = json.loads((ROOT / ".github/schemas/integration-catalog.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(out["integrations"], schema)
    links = out["integrations"]["integrations"]
    assert {(edge["consumer"]["project"], edge["provider"]["project"], edge["method"], edge["status"])
            for edge in links} == {("angular", "backend", "GET", "confirmed"), ("backend", "service", "GET", "confirmed")}
    assert all(edge["approval"] == "pending" for edge in links)
    from tools.bootstrap.graph_evidence import result_for, verify

    scoped = result_for(root, "angular", "cross_repo", (), roots=(repos,),
                        selectors={"endpoints": ["GET /items"]})
    assert scoped["status"] == "complete", scoped
    peers = scoped["facts"]["participants"]
    assert set(peers) == {"angular", "backend"}
    assert all(detail["files"] and detail["coverage"] for detail in peers.values())
    assert verify(root, scoped, {"mode": "cross_repo", "project": "angular",
                                 "endpoints": ["GET /items"], "replay": True}) == "allowed"
    edge = next(edge for edge in links if edge["consumer"]["project"] == "angular")
    plan = ("connect", *scope, "--approve-integration", edge["id"])
    before = (root / ".context/bootstrap/state.json").read_bytes()
    assert invoke(root, capsys, *plan)["status"] == "PENDING_APPROVAL"
    assert (root / ".context/bootstrap/state.json").read_bytes() == before
    assert invoke(root, capsys, *plan, "--confirmed")["status"] == "DEGRADED"
    assert any(item["approval"] == "approved" for item in read_state(root)["catalog"]["integrations"])
    html = tmp_path / "ecosystem.html"
    generator = ROOT / "tools/codegraph-visualizer/generator/generate-graph.py"
    rendered = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(generator), "--workspace", str(root), "--output", str(html)],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=30,
    )
    assert rendered.returncode == 0, rendered.stderr
    assert "GET: /items" in html.read_text(encoding="utf-8")

    (service / "Service.java").write_text(
        '@RestController class Service { @GetMapping("/renamed") Object changed() { return null; } }',
        encoding="utf-8",
    )
    assert invoke(root, capsys, "query", *scope)["status"] == "READY"  # Uncommitted content is excluded.
    git(service, "add", ".")
    git(service, "commit", "--no-gpg-sign", "-m", "change contract")
    assert invoke(root, capsys, "query", *scope)["status"] == "NOT_VERIFIED"
    reconciled = invoke(root, capsys, "reconcile", *scope)
    assert reconciled["execution"]["graphs_rebuilt"] == 1
    assert reconciled["integrations"]["projects_rescanned"] == 1
    assert len(read_state(root)["catalog"]["integrations"]) == 1
    assert invoke(root, capsys, "query", *scope, "--project", "backend", "--symbol", "Backend")["status"] == "READY"

    removal = ("remove", *scope, "--id", "backend")
    token = invoke(root, capsys, *removal)["pending_actions"][0]["approval_token"]
    assert invoke(root, capsys, *removal, "--confirmed", "--approval-token", token)["status"] == "DEGRADED"
    assert not read_state(root)["catalog"]["integrations"]
    assert "backend" not in read_state(root)["projects"]
    with capsys.disabled():
        print(json.dumps({"cold_ms": cold["execution"]["elapsed_ms"], "warm_ms": warm["execution"]["elapsed_ms"]}))
