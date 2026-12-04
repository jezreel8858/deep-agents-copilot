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


@pytest.fixture
def sequence_hook(tmp_path):
    import json
    import os
    import shutil
    import subprocess

    hooks = ROOT / ".github" / "hooks"
    if os.name == "nt":
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if shell is None:
            pytest.skip("PowerShell indisponível")
        options = [shell, "-NoLogo", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File"]
        extension = "ps1"
    else:
        shell = shutil.which("bash")
        if shell is None or shutil.which("jq") is None:
            pytest.skip("Bash ou jq indisponível")
        options = [shell]
        extension = "sh"

    scripts = {}
    for action in ("guard", "reset"):
        name = f"ctx-sequence-{action}.{extension}"
        scripts[action] = tmp_path / name
        shutil.copyfile(hooks / name, scripts[action])

    def invoke(payload, action="guard", env=None):
        if isinstance(payload, dict):
            payload = json.dumps(payload)
        result = subprocess.run(
            [*options, str(scripts[action])], cwd=tmp_path, input=payload,
            text=True, capture_output=True, check=True, timeout=15, env=env,
        )
        return json.loads(result.stdout), result.stderr

    return invoke


@pytest.mark.parametrize("tool_name", ["ctx_execute", "ctx_execute_file"])
def test_sequence_guard_blocks_duplicate_calls_and_allows_batch(sequence_hook, tool_name):
    assert sequence_hook({"sessionId": "A", "toolName": tool_name})[0] == {}
    assert sequence_hook({"session_id": "A", "tool_name": tool_name})[0]["permissionDecision"] == "deny"
    assert sequence_hook({"sessionId": "A", "toolName": "ctx_batch"})[0] == {}
    assert sequence_hook({"sessionId": "A", "toolName": tool_name})[0] == {}
    assert sequence_hook({"sessionId": "A", "toolName": "intermediate"})[0] == {}
    assert sequence_hook({"sessionId": "A", "toolName": tool_name})[0] == {}


def test_sequence_guard_reset_only_affects_its_session(sequence_hook):
    first = {"sessionId": "A", "toolName": "ctx_execute"}
    second = {"sessionId": "B", "toolName": "ctx_execute"}
    assert sequence_hook(first)[0] == {}
    assert sequence_hook(second)[0] == {}
    assert sequence_hook({"sessionId": "B"}, "reset")[0] == {}
    assert sequence_hook(first)[0]["permissionDecision"] == "deny"
    assert sequence_hook(second)[0] == {}


def test_sequence_guard_uses_one_atomic_marker_per_session(sequence_hook):
    from concurrent.futures import ThreadPoolExecutor

    event = {"sessionId": "concurrent", "toolName": "ctx_execute"}
    with ThreadPoolExecutor(max_workers=4) as pool:
        decisions = [decision.get("permissionDecision") for decision, _ in pool.map(sequence_hook, [event] * 4)]
    assert decisions.count(None) == 1
    assert decisions.count("deny") == 3


@pytest.mark.parametrize(
    ("event", "reason"),
    [
        ({"toolName": "ctx_execute", "toolArgs": "secret-fixture-marker"}, "session_id_unavailable"),
        ('{"secret-fixture-marker":', "invalid_event"),
        ({"sessionId": "../secret-fixture-marker", "toolName": "ctx_execute"}, "invalid_event"),
        ({"sessionId": "A", "session_id": "B", "toolName": "ctx_execute"}, "invalid_event"),
    ],
)
def test_sequence_guard_degradation_does_not_grant_permission_or_log_payload(sequence_hook, tmp_path, event, reason):
    decision, stderr = sequence_hook(event)
    assert decision == {}
    assert f"ctx-sequence: {reason}" in stderr
    assert "secret-fixture-marker" not in stderr
    assert not (tmp_path / ".state").exists()


def test_sequence_guard_persists_only_an_empty_marker(sequence_hook, tmp_path):
    event = {"sessionId": "fixture-session", "toolName": "ctx_execute", "toolArgs": "secret-fixture-marker"}
    decision, stderr = sequence_hook(event)
    assert decision == {}
    assert "secret-fixture-marker" not in stderr
    files = [file for file in (tmp_path / ".state").rglob("*") if file.is_file()]
    assert len(files) == 1
    assert files[0].read_bytes() == b""
    assert "fixture-session" not in files[0].name


def test_sequence_guard_state_failure_is_observable(sequence_hook, tmp_path):
    (tmp_path / ".state").write_text("not a directory", encoding="utf-8")
    decision, stderr = sequence_hook({"sessionId": "A", "toolName": "ctx_execute"})
    assert decision == {}
    assert "ctx-sequence: state_unavailable" in stderr


def test_sequence_hook_bootstrap_reports_missing_scripts(tmp_path):
    import json
    import os
    import shutil
    import subprocess

    config = json.loads((ROOT / ".github/hooks/context-mode.json").read_text(encoding="utf-8"))
    shell_key = "powershell" if os.name == "nt" else "bash"
    shell = shutil.which(shell_key)
    if shell is None:
        pytest.skip(f"{shell_key} indisponível")
    payload = json.dumps({"cwd": str(tmp_path), "sessionId": "A", "toolName": "ctx_execute"})

    for name, reason in (("PreToolUse", "guard_unavailable"), ("SessionStart", "reset_unavailable")):
        command = config["hooks"][name][0][shell_key]
        argv = [shell, *command.split()[1:]] if os.name == "nt" else [shell, "-c", command]
        result = subprocess.run(
            argv, cwd=tmp_path, input=payload, text=True, capture_output=True, check=True, timeout=15,
        )
        assert f"ctx-sequence: {reason}" in result.stderr
        assert result.stdout.strip() == ("{}" if name == "PreToolUse" else "")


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
