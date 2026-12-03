"""Testes determinísticos do Empacotador por Stack & Exportador Multi-Runtime (tools/export_bundle.py — P8)."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from tools.export_bundle import discover_available_stacks, export_bundle


def test_discover_available_stacks_finds_canonical_ecosystems() -> None:
    stacks = discover_available_stacks()
    for expected in ("spring-boot", "angular", "python", "react", "ejb", "struts", "database"):
        assert expected in stacks, f"Stack '{expected}' não descoberta nos manifestos de contexto"


def test_bundle_copilot_distribui_mcp_consultivo_para_ambos_os_hosts(tmp_path: Path) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js indisponível para verificar o MCP empacotado")
    bundle = tmp_path / "bundle copilot"
    export_bundle(stack="core", target="copilot", output_dir=bundle)
    nome = "validate_advisory_receipt"
    chamadas = [
        {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
        {"method": "notifications/initialized"},
        {"id": 2, "method": "tools/list"},
        {"id": 3, "method": "tools/call", "params": {"name": nome, "arguments": {
            "trace": "wf-bundle", "n": 1, "agent": "@deep-search",
            "handoff_seq": 1, "text": "Sem recibo.",
        }}},
        {"id": 4, "method": "tools/call", "params": {"name": "assess_execution_profile", "arguments": {
            "trace": "wf-bundle",
            "evidence": {"mutates": False, "scope_verified": True, "high_confidence": True, "impacts": []},
        }}},
    ]
    chamadas.append(
        {"id": 5, "method": "tools/call", "params": {"name": "assess_execution_profile", "arguments": {
            "workflow": "WORKFLOW-TECHNICAL-ANALYSIS",
            "evidence": {"mutates": False, "scope_verified": True, "high_confidence": True, "impacts": []},
        }}}
    )
    for relative in ("tools/bootstrap/graph_evidence.py", "tools/bootstrap/integrations.py",
                     "tools/codegraph-visualizer/generator/contract_parser.py",
                     ".github/schemas/graph-evidence.schema.json"):
        assert (bundle / relative).is_file()
    collector = subprocess.run(
        [sys.executable, "-B", "-m", "tools.bootstrap.graph_evidence", "--help"],
        cwd=bundle, capture_output=True, text=True, timeout=15, check=False,
    )
    assert collector.returncode == 0, collector.stderr
    assert "--target-file" in collector.stdout
    entrada = "".join(json.dumps({"jsonrpc": "2.0", **c}) + "\n" for c in chamadas)
    for host, raiz in (("idea", "{WORKSPACE_ROOT}"), ("vscode", "${workspaceFolder}")):
        modelo = bundle / ".config" / f"{host}_governance_receipt.json"
        servidores = json.loads(modelo.read_text(encoding="utf-8"))["servers"]
        assert servidores == {"governance-receipt": {
            "type": "stdio", "command": "node", "args": [f"{raiz}/tools/hooks/receipt_mcp.js"],
        }}
        args = [arg.replace(raiz, bundle.as_posix()) for arg in servidores["governance-receipt"]["args"]]
        resultado = subprocess.run(
            [node, *args], cwd=tmp_path, input=entrada, capture_output=True,
            text=True, timeout=30, check=True, env=os.environ | {"DAC_PYTHON": sys.executable},
        )
        inicializacao, lista, chamada, avaliacao, graph = map(json.loads, resultado.stdout.splitlines())
        server = inicializacao["result"]["serverInfo"]
        assert server["version"] == "2.6.0" and len(server["runtimeFingerprint"]) == 64
        compiled = json.loads(graph["result"]["content"][0]["text"])
        assert compiled["runtime_fingerprint"] == server["runtimeFingerprint"]
        assert compiled["pipeline_version"] == 3
        assert compiled["pipeline"]["etapas"][0]["agent"] == "@codegraph-engine"
        assert compiled["next_dispatch"]["agent"] == "@codegraph-engine"
        assert not resultado.stderr
        assert inicializacao["result"]["protocolVersion"] == "2025-03-26"
        assert [tool["name"] for tool in lista["result"]["tools"]] == [
            "assess_execution_profile", nome, "validate_step_receipt", "resolve_target_project",
        ]
        receipt_tool = next(tool for tool in lista["result"]["tools"] if tool["name"] == "validate_step_receipt")
        assert "evidence_page" in receipt_tool["inputSchema"]["properties"]
        assert json.loads(chamada["result"]["content"][0]["text"]) == {
            "canAdvance": False, "reasonCode": "receipt_required",
        }
        # A política empacotada é executada a partir do próprio bundle.
        assert json.loads(avaliacao["result"]["content"][0]["text"])["profile_note"] == (
            "Perfil: FAST | Risco: LOW | Status: CONFIRMED"
        )


def test_export_spring_boot_bundle_for_all_runtimes(tmp_path: Path) -> None:
    # 1. Copilot
    copilot_out = tmp_path / "spring-copilot"
    res_copilot = export_bundle(stack="spring-boot", target="copilot", output_dir=copilot_out, create_zip=True)
    assert res_copilot["verdict"] == "PASS"
    assert (copilot_out / "bundle-manifest.json").exists()
    assert (copilot_out / ".github" / "agents" / "arch-advisor.agent.md").exists()
    assert (copilot_out / ".github/skills/spring-boot-backend-patterns/references/implementacao.md").exists()
    assert Path(res_copilot["zip_archive"]).exists()
    script = copilot_out / "tools/headless-governance-runner/src/governance_runner/execution_profile.py"
    leitura = {"mutates": False, "scope_verified": True, "high_confidence": True, "impacts": []}
    for entrada, perfil, codigo in (
        ({}, "STRICT", 0),
        (leitura, "FAST", 0),
        ({**leitura, "mutates": True}, "STANDARD", 0),
        ({**leitura, "mutates": True, "impacts": ["SECURITY"]}, "STRICT", 0),
        ({**leitura, "execution_profile": "FAST"}, "STRICT", 1),
        ({**leitura, "scope_verified": 1}, "STRICT", 1),
        ('{"impacts":["SECURITY"],"impacts":[]}', "STRICT", 1),
    ):
        resultado = subprocess.run(
            [sys.executable, "-I", "-B", str(script)], cwd=copilot_out,
            input=entrada if isinstance(entrada, str) else json.dumps(entrada),
            capture_output=True, text=True, timeout=15, check=False,
        )
        assert resultado.returncode == codigo, resultado.stderr
        avaliacao = json.loads(resultado.stdout)
        assert avaliacao["execution_profile"] == perfil
        assert "allowed" not in avaliacao

    # 2. Claude Code
    claude_out = tmp_path / "spring-claude"
    res_claude = export_bundle(stack="spring-boot", target="claude-code", output_dir=claude_out)
    assert res_claude["verdict"] == "PASS"
    assert not (claude_out / "tools/hooks/receipt_mcp.js").exists()
    assert (claude_out / "CLAUDE.md").exists()
    assert (claude_out / ".claude" / "agents" / "developer.md").exists()
    assert (claude_out / ".claude" / "skills" / "agent-contracts" / "SKILL.md").exists()

    # 3. Cursor (.mdc)
    cursor_out = tmp_path / "spring-cursor"
    res_cursor = export_bundle(stack="spring-boot", target="cursor", output_dir=cursor_out)
    assert res_cursor["verdict"] == "PASS"
    assert not (cursor_out / "tools/hooks/receipt_mcp.js").exists()
    mdc_file = cursor_out / ".cursor" / "rules" / "agent-developer.mdc"
    assert mdc_file.exists()
    assert "alwaysApply: false" in mdc_file.read_text(encoding="utf-8")
    assert (cursor_out / ".cursor/skills/verification-before-completion/references/LICENSE.superpowers").is_file()

    cursor_skill = cursor_out / ".cursor/rules/skill-spring-boot-backend-patterns.mdc"
    cursor_reference = cursor_skill.parent / "../skills/spring-boot-backend-patterns/references/implementacao.md"
    assert cursor_reference.is_file()
    assert "(../skills/spring-boot-backend-patterns/references/implementacao.md)" in cursor_skill.read_text(encoding="utf-8")
    assert (claude_out / ".claude/skills/spring-boot-backend-patterns/references/implementacao.md").is_file()
    assert not (cursor_out / ".cursor/rules/skill-spring-boot-implementation-patterns.mdc").exists()

    manifest = json.loads((copilot_out / "bundle-manifest.json").read_text(encoding="utf-8"))
    assert manifest["stack"] == "spring-boot"
    assert "developer" in manifest["agents_included"]
    assert {"arch-advisor", "developer", "test-engineer"} <= set(manifest["agents_included"])


def test_cursor_exports_transitive_relative_reference_with_fragment(tmp_path: Path) -> None:
    def create(path: str, text: str) -> None:
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    create(".github/agents/agent-root.agent.md",
           "---\nname: agent-root\n---\n`.github/skills/start/SKILL.md`")
    create(".github/skills/start/SKILL.md",
           "---\nname: start\n---\n[Procedimento](references/action.md)")
    create(".github/skills/start/references/action.md",
           "[Resultado](../../extra/references/out.md#evidence)")
    create(".github/skills/extra/SKILL.md", "---\nname: extra\n---\n# Extra")
    create(".github/skills/extra/references/out.md", "# Evidence")

    output = tmp_path / "bundle"
    result = export_bundle(stack="core", target="cursor", output_dir=output, repo_root=tmp_path)
    assert result["verdict"] == "PASS"
    action = output / ".cursor/skills/start/references/action.md"
    assert "(../../extra/references/out.md#evidence)" in action.read_text(encoding="utf-8")
    assert (action.parent / "../../extra/references/out.md").is_file()


def test_core_bundle_includes_local_binding_and_readiness_commands(tmp_path: Path) -> None:
    output = tmp_path / "bundle"
    result = export_bundle(stack="core", target="cursor", output_dir=output)
    assert result["verdict"] == "PASS"
    assert (output / "tools/project_adapter_materialization.py").is_file()
    assert (output / "tools/runtime_readiness.py").is_file()

def test_codex_bundle_uses_native_profiles_and_reproducible_archives(tmp_path: Path) -> None:
    left = tmp_path / "left"
    right = tmp_path / "right"
    for destination in (left, right):
        export_bundle("react", "codex", destination, create_zip=True)
        assert (destination / "AGENTS.md").is_file()
        assert (destination / ".agents/skills/technical-context-resolution/SKILL.md").is_file()
        assert (destination / ".github/instructions/stack-contexts/react.yaml").is_file()
        for role in ("arch-advisor", "developer", "test-engineer"):
            agent = tomllib.loads((destination / f".codex/agents/{role}.toml").read_text(encoding="utf-8"))
            assert agent["name"] == role
            assert "skill_phases" in agent["developer_instructions"]
            assert "model" not in agent
            if role == "arch-advisor":
                assert agent["features"]["shell_tool"] is False
    assert left.with_suffix(".zip").read_bytes() == right.with_suffix(".zip").read_bytes()


def test_interactive_context_on_bundled_mcp_without_running_headless(tmp_path: Path) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js indisponível")
    bundle = tmp_path / "bundle"
    export_bundle("react", "codex", bundle)
    project = tmp_path / "application"
    project.mkdir()
    (project / "package.json").write_text(
        json.dumps({"dependencies": {"react": "^19"}, "scripts": {"test": "vitest run"}}),
        encoding="utf-8",
    )
    binding = tmp_path / "projects.yaml"
    binding.write_text(f"projetos:\n  - id: fixture\n    path_externo: {json.dumps(str(project))}\n", encoding="utf-8")

    def call(module: str, *, load: bool = False, **arguments) -> dict:
        request = {
            "jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                "name": "resolve_target_project", "arguments": {
                    "id": "fixture", "module": module, "role": "developer", "phase": "autoria", "load_required": load,
                    **arguments,
                },
            },
        }
        run = subprocess.run(
            [node, str(bundle / "tools/hooks/receipt_mcp.js")],
            input=json.dumps(request) + "\n", text=True, encoding="utf-8", capture_output=True,
            env={**os.environ, "DAC_PROJECTS_FILE": str(binding), "DAC_PYTHON": sys.executable},
            check=True, timeout=20,
        )
        return json.loads(run.stdout)

    result = json.loads(call(".")["result"]["content"][0]["text"])["technical_context"]
    assert result["role"] == "developer"
    assert result["context_status"] == "resolved"
    assert result["test_runner"] == "vitest"
    assert result["required_skills"] == [".agents/skills/software-engineering-patterns/SKILL.md"]
    assert result["adapters"] == [".github/instructions/react-frontend.instructions.md"]
    assert "required_skill_artifacts" not in result
    loaded = json.loads(call(".", load=True)["result"]["content"][0]["text"])["technical_context"]
    artifact, = loaded["required_skill_artifacts"]
    assert artifact["path"] == result["required_skills"][0]
    assert artifact["sha256"] == hashlib.sha256(artifact["content"].encode()).hexdigest()
    assert "Diretrizes — Procedimento de implementação" in artifact["content"]
    assert any("react-frontend-patterns" in row["path"] for row in loaded["contextual_skill_artifacts"])
    assert any("react-frontend.instructions.md" in row["path"] for row in loaded["adapter_artifacts"])
    assert "error" in call("../")
    forged = call(".", load=True, trace="unobserved", step_id="fake-developer", mode="default")
    blocked = json.loads(forged["result"]["content"][0]["text"])["technical_context"]
    assert blocked == {"context_status": "blocked", "reason": "technical_dispatch_mismatch"}
    assert {path.name for path in project.iterdir()} == {"package.json"}

def test_native_bundle_preserves_read_only_and_router_delegation(tmp_path: Path) -> None:
    import yaml

    claude = tmp_path / "claude"
    codex = tmp_path / "codex"
    export_bundle("react", "claude-code", claude)
    export_bundle("react", "codex", codex)
    for role in ("arch-advisor", "developer", "test-engineer"):
        raw = (claude / f".claude/agents/{role}.md").read_text(encoding="utf-8")
        profile = yaml.safe_load(raw.split("---", 2)[1])
        assert not {"Edit", "Bash", "Agent"} & set(profile["tools"])
        assert {"Edit", "Write", "Bash"} <= set(profile["disallowedTools"])
    router = (claude / ".claude/agents/agent-router.md").read_text(encoding="utf-8")
    assert "Agent" in yaml.safe_load(router.split("---", 2)[1])["tools"]
    config = tomllib.loads((codex / ".codex/config.toml").read_text(encoding="utf-8"))
    assert config["sandbox_mode"] == "read-only"
    assert all((codex / path).is_file() for path in config["mcp_servers"]["governance-receipt"]["args"])
    assert (codex / ".github/agents/templates/agent-template.md").is_file()
    assert (claude / "tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py").is_file()
    for output in (codex, claude):
        manifest = json.loads((output / "bundle-manifest.json").read_text(encoding="utf-8"))
        assert manifest["runtime_capabilities"]["scoped_mutation"] == "degraded"
        assert all((output / path).is_file() for path in manifest["path_aliases"].values())
        assert (output / ".github/instructions/angular-v21-frontend.instructions.md").is_file()
