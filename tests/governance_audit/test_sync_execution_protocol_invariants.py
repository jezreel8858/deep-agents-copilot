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
CALLER = re.compile(r"(?:tools[./\\]agent_protocol_sync\b|sync_execution_protocol\.py\b)")


def _violations(root: Path) -> list[str]:
    violations = []
    for directory in (".github/agents", ".github/prompts", ".github/skills", ".github/instructions"):
        for file in (root / directory).rglob("*.md"):
            content = file.read_text(encoding="utf-8")
            if EMBEDDED.search(content) or CALLER.search(content):
                violations.append(file.relative_to(root).as_posix())
    for directory in (".github/workflows", ".githooks", "tools"):
        for file in (root / directory).rglob("*"):
            if file.is_file() and (file.suffix in {".py", ".js", ".yml", ".yaml", ".sh", ".ps1"} or directory == ".githooks"):
                if CALLER.search(file.read_text(encoding="utf-8-sig")):
                    violations.append(file.relative_to(root).as_posix())
    return sorted(violations)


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
    ],
)
def test_runtime_protocol_retirement_rejects_reinjection(tmp_path, path, content):
    file = tmp_path / path
    file.parent.mkdir(parents=True)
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
