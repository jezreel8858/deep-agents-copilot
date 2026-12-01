"""Testes determinísticos do Empacotador por Stack & Exportador Multi-Runtime (tools/export_bundle.py — P8)."""

from __future__ import annotations

import json
from pathlib import Path

from tools.export_bundle import discover_available_stacks, export_bundle


def test_discover_available_stacks_finds_canonical_ecosystems() -> None:
    stacks = discover_available_stacks()
    for expected in ("spring-boot", "angular", "python", "react", "ejb", "struts", "database"):
        assert expected in stacks, f"Stack '{expected}' não descoberta nos manifestos de contexto"


def test_export_spring_boot_bundle_for_all_runtimes(tmp_path: Path) -> None:
    # 1. Copilot
    copilot_out = tmp_path / "spring-copilot"
    res_copilot = export_bundle(stack="spring-boot", target="copilot", output_dir=copilot_out, create_zip=True)
    assert res_copilot["verdict"] == "PASS"
    assert (copilot_out / "bundle-manifest.json").exists()
    assert (copilot_out / ".github" / "agents" / "arch-advisor.agent.md").exists()
    assert (copilot_out / ".github/skills/spring-boot-backend-patterns/references/implementacao.md").exists()
    assert Path(res_copilot["zip_archive"]).exists()

    # 2. Claude Code
    claude_out = tmp_path / "spring-claude"
    res_claude = export_bundle(stack="spring-boot", target="claude-code", output_dir=claude_out)
    assert res_claude["verdict"] == "PASS"
    assert (claude_out / "CLAUDE.md").exists()
    assert (claude_out / ".claude" / "agents" / "developer.md").exists()
    assert (claude_out / ".claude" / "skills" / "agent-contracts" / "SKILL.md").exists()

    # 3. Cursor (.mdc)
    cursor_out = tmp_path / "spring-cursor"
    res_cursor = export_bundle(stack="spring-boot", target="cursor", output_dir=cursor_out)
    assert res_cursor["verdict"] == "PASS"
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
