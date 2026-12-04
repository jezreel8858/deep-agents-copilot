"""A publicação não pode reintroduzir a antiga composição de instruções."""

from pathlib import Path
import re

import pytest

ROOT = Path(__file__).resolve().parents[2]
EMBEDDED = re.compile(
    r"<\s*/?\s*execution_protocol\b|^\s*#+\s*(?:⚙️\s*)?"
    r"(?:Protocolo de Execução Obrigatório|Runtime Governance Protocol|"
    r"Mandatory Execution Rules|Operational Execution Protocol)\b",
    re.IGNORECASE | re.MULTILINE,
)
CALLER = re.compile(
    r"\bagent_protocol_sync\b|\bsync_execution_protocol\b|"
    r"_execution-protocol-fragment\.md|\bprotocol_roles\.json\b",
    re.IGNORECASE,
)
_TEXT = {".md", ".py", ".js", ".mjs", ".ts", ".json", ".toml", ".yml", ".yaml", ".sh", ".ps1"}
_HISTORY_ROW = re.compile(r"^\| \*\*\d{4}-\d{2}-\d{2}\*\* \|")
_EARLY_PROCEDURES = (
    re.compile(r"Plan-Then-Batch|(?:limiar|threshold).{0,16}(?:2|dois)", re.I),
    re.compile(r"(?:5|cinco) (?:tool turns|turnos)", re.I),
    re.compile(r"(?:recibo|receipt).{0,24}(?:etapa|step)|step_delta", re.I),
    re.compile(r"telemetry_entry|\[HANDOFF\]", re.I),
)


def _embedded(text: str) -> bool:
    if EMBEDDED.search(text):
        return True
    # Um título arbitrário não torna válido um único bloco de regras transversais.
    sections = re.split(r"(?m)^#{1,6}\s+", text)
    return any(
        all(marker.search(section) for marker in _EARLY_PROCEDURES)
        for section in sections
    )


def _violations(root: Path) -> list[str]:
    active_instructions = (
        ".github/agents", ".github/prompts", ".github/skills", ".github/instructions",
    )
    dirs = (*active_instructions, ".github/hooks", ".github/workflows", ".githooks",
            "docs", "tools", "deploy")
    files = {root / name for name in ("CLAUDE.md", "README.md", ".github/copilot-instructions.md")}
    for directory in dirs:
        files.update(file for file in (root / directory).rglob("*")
                     if file.is_file() and (file.suffix in _TEXT or directory == ".githooks"))
    violations = []
    for file in sorted(files):
        rel = file.relative_to(root).as_posix()
        if not file.is_file() or rel.startswith(("docs/adr/", "docs/plans/")):
            continue
        if ".state" in file.parts or "/tests/" in rel:
            continue
        text = file.read_text(encoding="utf-8-sig")
        if rel == "docs/repo-map.md":
            text = "\n".join(line for line in text.splitlines() if not _HISTORY_ROW.match(line))
        short_reference = EMBEDDED.search(text)
        combined_block = any(rel.startswith(f"{prefix}/") for prefix in active_instructions) and _embedded(text)
        fixture_path = "tests/governance_audit/test_sync_execution_protocol_invariants.py"
        callers = CALLER.search(text.replace(fixture_path, ""))
        if short_reference or combined_block or callers:
            violations.append(rel)
    return violations


def test_runtime_protocol_retired():
    assert not (ROOT / "tools" / "agent_protocol_sync").exists()
    assert not _violations(ROOT)


@pytest.mark.parametrize(
    ("path", "content"),
    [
        (".github/prompts/templates/prompt-template.md", "<execution_protocol>"),
        (".github/agents/review.agent.md", "## Mandatory Execution Rules"),
        (".github/skills/agent-contracts/SKILL.md", "## Runtime Governance Protocol"),
        (".github/workflows/quality.yml", "run: python -m tools.agent_protocol_sync --apply"),
        ("tools/generator.py", "from tools.agent_protocol_sync import sync_execution_protocol"),
        (".github/copilot-instructions.md", "<execution_protocol>"),
        (".github/hooks/session.json", '"tools/agent_protocol_sync"'),
        (".githooks/pre-commit", "python -m tools.agent_protocol_sync"),
        ("CLAUDE.md", "Execute sync_execution_protocol.py"),
        ("README.md", "Use _execution-protocol-fragment.md"),
        ("docs/guides/governance-kernel.md", "Consulte protocol_roles.json"),
        ("deploy/gateway/adapter.py", "import agent_protocol_sync"),
        (".github/prompts/templates/new.md",
         "## Fluxo da entrega\nPlan-Then-Batch.\n5 tool turns.\nRecibo de etapa.\nRegistre [HANDOFF]."),
    ],
)
def test_runtime_protocol_retirement_rejects_reinjection(tmp_path, path, content):
    file = tmp_path / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(content, encoding="utf-8")
    assert _violations(tmp_path) == [path]


@pytest.mark.parametrize("tool_name", ["ctx_execute", "ctx_execute_file"])
def test_sequence_guard_blocks_duplicate_calls_and_allows_batch(tmp_path, tool_name):
    import json
    import os
    import shutil
    import subprocess

    hooks = ROOT / ".github" / "hooks"
    if os.name == "nt":
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if shell is None:
            pytest.skip("PowerShell indisponível")
        script = tmp_path / "ctx-sequence-guard.ps1"
        argv = [shell, "-NoLogo", "-NoProfile", "-NonInteractive", "-File", str(script)]
    else:
        shell = shutil.which("bash")
        if shell is None or shutil.which("jq") is None:
            pytest.skip("Bash ou jq indisponível")
        script = tmp_path / "ctx-sequence-guard.sh"
        argv = [shell, str(script)]
    shutil.copyfile(hooks / script.name, script)

    def decision(tool):
        result = subprocess.run(
            argv, cwd=tmp_path, input=json.dumps({"toolName": tool}), text=True,
            capture_output=True, check=True, timeout=15,
        )
        return json.loads(result.stdout)["permissionDecision"]

    assert decision(tool_name) == "allow"
    assert decision(tool_name) == "deny"
    assert decision("ctx_batch") == "allow"
    assert decision(tool_name) == "allow"


def test_runtime_protocol_retirement_preserves_historical_records(tmp_path):
    for name in ("docs/adr/0012-decision.md", "docs/plans/governance/20260101-plan.md"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("Registro histórico de agent_protocol_sync", encoding="utf-8")
    history = tmp_path / "docs/repo-map.md"
    history.write_text("| **2026-11-20** | v2 | tools/agent_protocol_sync/ |\n", encoding="utf-8")
    assert not _violations(tmp_path)


def test_exported_codex_bundle_preserves_roles_and_does_not_reinject(tmp_path):
    import tomllib
    from tools.export_bundle import export_bundle

    destination = tmp_path / "bundle"
    result = export_bundle("react", "codex", destination)
    assert result["verdict"] == "PASS"
    for name in ("arch-advisor", "developer", "test-engineer"):
        path = destination / f".codex/agents/{name}.toml"
        profile = tomllib.loads(path.read_text(encoding="utf-8"))
        assert profile["name"] == name
        assert profile["features"]["shell_tool"] is False
        assert not _embedded(profile["developer_instructions"])
    for path in destination.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        assert not EMBEDDED.search(text), path
        assert not CALLER.search(text), path
