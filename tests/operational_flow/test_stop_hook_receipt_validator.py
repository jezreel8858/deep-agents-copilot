"""Testes determinísticos do Stop-Hook Mecânico de Validação de Receipt, Escopo e Audit Log JSONL (P1/P2/P4/P7 — R-064 / R-068)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
import pytest

from tools.audit_log_query import harvest_lesson_candidates, load_audit_entries, summarize_entries

REPO_ROOT = Path(__file__).resolve().parents[2]
HOOK_SCRIPT = REPO_ROOT / "tools" / "hooks" / "validate_step_receipt.js"
HOOKS_CONFIG = REPO_ROOT / ".github" / "hooks" / "context-mode.json"

NODE_EXECUTABLE = shutil.which("node")
NODE_AVAILABLE = NODE_EXECUTABLE is not None


def _init_temp_git_repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.name", "Test Runner"], cwd=tmp_path, check=True)

    plan_dir = tmp_path / "docs" / "plans" / "implementation"
    plan_dir.mkdir(parents=True, exist_ok=True)
    plan_file = plan_dir / "20261120-020000-feature-demo.md"
    plan_file.write_text(
        "---\n"
        'title: "Plano Demo"\n'
        'status: "APPROVED"\n'
        "approved: true\n"
        "allowed_files:\n"
        '  - "src/service/PedidoService.java"\n'
        '  - "src/dto/*"\n'
        "---\n\n# Plano Demo\n",
        encoding="utf-8",
    )

    src_dir = tmp_path / "src" / "service"
    src_dir.mkdir(parents=True, exist_ok=True)
    (src_dir / "PedidoService.java").write_text("class PedidoService {}\n", encoding="utf-8")
    (src_dir / "OutroService.java").write_text("class OutroService {}\n", encoding="utf-8")

    dto_dir = tmp_path / "src" / "dto"
    dto_dir.mkdir(parents=True, exist_ok=True)
    (dto_dir / "PedidoDto.java").write_text("class PedidoDto {}\n", encoding="utf-8")

    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "chore: baseline"], cwd=tmp_path, check=True)
    return tmp_path


def _run_hook(cwd: Path, payload: dict | str, *, env: dict[str, str] | None = None) -> tuple[int, dict]:
    assert NODE_EXECUTABLE is not None
    proc = subprocess.run(
        [NODE_EXECUTABLE, str(HOOK_SCRIPT)],
        input=json.dumps(payload) if isinstance(payload, dict) else payload,
        text=True,
        capture_output=True,
        cwd=cwd,
        timeout=10,
        env=env,
    )
    return proc.returncode, json.loads(proc.stdout.strip())


def test_hooks_json_registers_stop_and_subagent_stop() -> None:
    assert HOOK_SCRIPT.exists(), "tools/hooks/validate_step_receipt.js não encontrado"
    cfg = json.loads(HOOKS_CONFIG.read_text(encoding="utf-8"))
    hooks = cfg["hooks"]
    for event_name in ("subagentStop", "SubagentStop", "stop", "Stop"):
        assert event_name in hooks, f"Evento '{event_name}' ausente em .github/hooks/context-mode.json"
        assert any("validate_step_receipt.js" in entry.get("bash", "") for entry in hooks[event_name])


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_readonly_turn_without_mutations_approves(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    code, out = _run_hook(
        repo,
        {
            "cwd": str(repo),
            "last_assistant_message": "Agente Ativo: agent-router\nTriagem concluída.",
        },
    )
    assert code == 0
    assert out["decision"] == "approve"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mutation_without_receipt_is_blocked(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    (repo / "src" / "service" / "PedidoService.java").write_text("class PedidoService { int x = 1; }\n", encoding="utf-8")

    code, out = _run_hook(
        repo,
        {
            "cwd": str(repo),
            "workflow_trace_id": "wf-trace-audit-01",
            "last_assistant_message": "Agente Ativo: developer\nImplementação concluída com sucesso!",
        },
    )
    assert code == 2
    assert out["decision"] == "block"
    assert "RECEIPT_VALIDATION_FAILED" in out["reason"]

    entries = load_audit_entries(repo / ".context" / "audit", workflow_trace_id="wf-trace-audit-01")
    assert len(entries) == 1
    assert entries[0]["decision"] == "block"
    assert entries[0]["agent"] == "@developer"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_valid_receipt_within_allowed_files_approves_and_appends_jsonl(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    (repo / "src" / "service" / "PedidoService.java").write_text("class PedidoService { int x = 2; }\n", encoding="utf-8")

    msg = """Agente Ativo: developer

```yaml
receipt:
  receipt_id: "rcpt-001"
  n: 1
  agent: "@developer"
  banner_ref: "developer"
  handoff_seq: 1
  artefato: "src/service/PedidoService.java"
  plan_ref: "docs/plans/implementation/20261120-020000-feature-demo.md"
  gate_resolucao: "none"
  verdict_from_agent: "IMPLEMENTED"
  status: "done"
  step_delta:
    mode: "mutation"
    task_id: "T-01"
    target_files:
      - "src/service/PedidoService.java"
    verification_command_output: "mvn test -Dtest=PedidoServiceTest -> EXIT 0 (1/1 passed)"
    files_modified:
      - path: "src/service/PedidoService.java"
        summary: "Adicionado campo x"
    files_created: []
    exports_and_signatures:
      - "int x"
    plan_conformance:
      within_allowed_files: true
      out_of_scope_files: []
    overflow_ref: "N/A"
    notes_for_next_step: "Cobrir campo x nos testes unitários"
```
"""
    code, out = _run_hook(
        repo,
        {
            "cwd": str(repo),
            "session_id": "sess-999",
            "workflow_trace_id": "wf-trace-audit-02",
            "last_assistant_message": msg,
        },
    )
    assert code == 0
    assert out["decision"] == "approve"

    entries = load_audit_entries(repo / ".context" / "audit", workflow_trace_id="wf-trace-audit-02")
    assert len(entries) == 1
    assert entries[0]["session_id"] == "sess-999"
    assert entries[0]["task_id"] == "T-01"
    assert entries[0]["within_allowed_files"] is True
    assert entries[0]["files_touched_count"] == 1


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_out_of_scope_git_mutation_triggers_plan_drift_block(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    (repo / "src" / "service" / "OutroService.java").write_text("class OutroService { int hack = 1; }\n", encoding="utf-8")

    msg = """Agente Ativo: developer

```yaml
receipt:
  receipt_id: "rcpt-002"
  n: 1
  agent: "@developer"
  banner_ref: "developer"
  handoff_seq: 1
  artefato: "src/service/PedidoService.java"
  plan_ref: "docs/plans/implementation/20261120-020000-feature-demo.md"
  gate_resolucao: "none"
  verdict_from_agent: "IMPLEMENTED"
  status: "done"
  step_delta:
    mode: "mutation"
    files_modified:
      - path: "src/service/PedidoService.java"
        summary: "Alteração declarada"
    files_created: []
    exports_and_signatures: []
    plan_conformance:
      within_allowed_files: true
      out_of_scope_files: []
    overflow_ref: "N/A"
    notes_for_next_step: "Seguir para testes"
```
"""
    code, out = _run_hook(
        repo,
        {
            "cwd": str(repo),
            "workflow_trace_id": "wf-trace-audit-03",
            "last_assistant_message": msg,
        },
    )
    assert code == 2
    assert out["decision"] == "block"
    assert out["drift_detected"] is True
    assert "PLAN_DRIFT_DETECTED" in out["reason"]
    assert "src/service/OutroService.java" in out["reason"]

    stats = summarize_entries(load_audit_entries(repo / ".context" / "audit"))
    assert stats["drift_count"] == 1
    assert stats["failures_count"] == 1


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_micro_task_target_files_violation_is_blocked(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    (repo / "src" / "dto" / "PedidoDto.java").write_text("class PedidoDto { int z = 1; }\n", encoding="utf-8")

    msg = """```yaml
receipt:
  receipt_id: "rcpt-004"
  n: 1
  agent: "@developer"
  banner_ref: "developer"
  handoff_seq: 1
  artefato: "src/service/PedidoService.java"
  plan_ref: "docs/plans/implementation/20261120-020000-feature-demo.md"
  gate_resolucao: "none"
  verdict_from_agent: "IMPLEMENTED"
  status: "done"
  step_delta:
    mode: "mutation"
    task_id: "T-01"
    target_files:
      - "src/service/PedidoService.java"
    verification_command_output: "mvn test -Dtest=PedidoServiceTest -> EXIT 0"
    files_modified:
      - path: "src/dto/PedidoDto.java"
        summary: "Alterou DTO fora do escopo da micro-tarefa T-01"
    files_created: []
    exports_and_signatures: []
    plan_conformance:
      within_allowed_files: true
      out_of_scope_files: []
    overflow_ref: "N/A"
    notes_for_next_step: "N/A"
```"""
    code, out = _run_hook(repo, {"cwd": str(repo), "last_assistant_message": msg})
    assert code == 2
    assert out["decision"] == "block"
    assert "micro_task_scope_violation" in out["reason"]
    assert "T-01" in out["reason"]


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_micro_task_valid_target_files_subset_approves(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    (repo / "src" / "dto" / "PedidoDto.java").write_text("class PedidoDto { int ok = 1; }\n", encoding="utf-8")

    msg = """```yaml
receipt:
  receipt_id: "rcpt-005"
  n: 2
  agent: "@developer"
  banner_ref: "developer"
  handoff_seq: 2
  artefato: "src/dto/PedidoDto.java"
  plan_ref: "docs/plans/implementation/20261120-020000-feature-demo.md"
  gate_resolucao: "none"
  verdict_from_agent: "IMPLEMENTED"
  status: "done"
  step_delta:
    mode: "mutation"
    task_id: "T-02"
    target_files:
      - "src/dto/*"
    verification_command_output: "mvn test -Dtest=PedidoDtoTest -> EXIT 0 (2/2 passed)"
    files_modified:
      - path: "src/dto/PedidoDto.java"
        summary: "Adicionado campo ok dentro de target_files da T-02"
    files_created: []
    exports_and_signatures:
      - "int ok"
    plan_conformance:
      within_allowed_files: true
      out_of_scope_files: []
    overflow_ref: "N/A"
    notes_for_next_step: "Micro-tarefa T-02 concluída"
```"""
    code, out = _run_hook(repo, {"cwd": str(repo), "last_assistant_message": msg})
    assert code == 0
    assert out["decision"] == "approve"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_draft_plan_execution_is_blocked(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    plan_file = repo / "docs" / "plans" / "implementation" / "20261120-020000-feature-demo.md"
    plan_file.write_text(
        plan_file.read_text(encoding="utf-8").replace('status: "APPROVED"', 'status: "DRAFT"'),
        encoding="utf-8",
    )
    (repo / "src" / "service" / "PedidoService.java").write_text("class PedidoService { int y = 1; }\n", encoding="utf-8")

    msg = """```yaml
receipt:
  receipt_id: "rcpt-003"
  n: 1
  agent: "@developer"
  banner_ref: "developer"
  handoff_seq: 1
  artefato: "src/service/PedidoService.java"
  plan_ref: "docs/plans/implementation/20261120-020000-feature-demo.md"
  gate_resolucao: "none"
  verdict_from_agent: "IMPLEMENTED"
  status: "done"
  step_delta:
    mode: "mutation"
    files_modified:
      - path: "src/service/PedidoService.java"
        summary: "Alterado antes da aprovação"
    files_created: []
    exports_and_signatures: []
    plan_conformance:
      within_allowed_files: true
      out_of_scope_files: []
    overflow_ref: "N/A"
    notes_for_next_step: "N/A"
```"""
    code, out = _run_hook(repo, {"cwd": str(repo), "last_assistant_message": msg})
    assert code == 2
    assert out["decision"] == "block"
    assert "DRAFT" in out["reason"]


def test_audit_log_harvest_lessons_groups_recurring_failures(tmp_path: Path) -> None:
    audit_dir = tmp_path / ".context" / "audit"
    audit_dir.mkdir(parents=True, exist_ok=True)
    jsonl_file = audit_dir / "wf-trace-harvest.jsonl"
    events = [
        {
            "timestamp": "2026-11-20T12:00:00Z",
            "event": "subagentstop",
            "session_id": "s1",
            "workflow_trace_id": "wf-trace-harvest",
            "agent": "@developer",
            "status": "blocked",
            "plan_ref": "docs/plans/implementation/20261120-020000-feature-demo.md",
            "decision": "block",
            "drift_detected": True,
            "errors": ["R-064 (plan_drift_detected): Mutação detectada fora de allowed_files"],
        },
        {
            "timestamp": "2026-11-20T12:01:00Z",
            "event": "subagentstop",
            "session_id": "s2",
            "workflow_trace_id": "wf-trace-harvest",
            "agent": "@developer",
            "status": "blocked",
            "plan_ref": "docs/plans/implementation/20261120-020000-feature-demo.md",
            "decision": "block",
            "drift_detected": True,
            "errors": ["R-064 (plan_drift_detected): Mutação detectada fora de allowed_files"],
        },
    ]
    jsonl_file.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")

    harvested = harvest_lesson_candidates(load_audit_entries(audit_dir))
    assert harvested["total_failures_analyzed"] == 2
    assert harvested["candidates_count"] == 1
    candidate = harvested["candidates"][0]
    assert candidate["agent"] == "@developer"
    assert candidate["rule_code"] == "R-064:plan_drift"
    assert candidate["occurrences"] == 2
    assert "planner-preflight-checklist.md" in candidate["suggested_hardening_target"]


KERNEL_FIXTURES = REPO_ROOT / "tests" / "operational_flow" / "governance_kernel_cases.json"
PLAN_REF = "docs/plans/implementation/20261120-020000-feature-demo.md"
SCOPED_FILE = "src/service/PedidoService.java"
OTHER_FILE = "src/service/OutroService.java"


def _receipt(*, plan_ref: str = PLAN_REF, declared_file: str = SCOPED_FILE) -> str:
    return f"""Agent output

```yaml
receipt:
  receipt_id: "rcpt-kernel"
  n: 1
  agent: "@developer"
  banner_ref: "developer"
  handoff_seq: 1
  artefato: "workspace"
  plan_ref: {json.dumps(plan_ref)}
  gate_resolucao: "none"
  verdict_from_agent: "IMPLEMENTED"
  status: "done"
  step_delta:
    mode: "mutation"
    files_modified:
      - path: {json.dumps(declared_file)}
    files_created: []
    plan_conformance:
      within_allowed_files: true
      out_of_scope_files: []
    notes_for_next_step: "Validate scope"
```
"""


def _stop_fixture_cases() -> list[dict]:
    fixtures = json.loads(KERNEL_FIXTURES.read_text(encoding="utf-8"))
    return [case for case in fixtures["cases"] if "stop" in case["hosts"]]


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
@pytest.mark.parametrize("case", _stop_fixture_cases(), ids=lambda case: case["id"])
def test_stop_conforms_to_applicable_shared_cases(case: dict, tmp_path: Path) -> None:
    case_id = case["id"]
    repo = tmp_path if case_id == "adapter_failure" else _init_temp_git_repo(tmp_path)
    hook_env = None
    plan_ref = PLAN_REF
    declared_file = SCOPED_FILE
    if case_id == "mutation_without_approved_plan":
        plan_ref = "N/A"
    elif case_id == "path_traversal":
        declared_file = "../outside.py"
    elif case_id == "outside_allowed_files":
        declared_file = OTHER_FILE
    elif case_id == "capability_unavailable":
        no_tools = tmp_path / "tool-path"
        no_tools.mkdir()
        hook_env = {**os.environ, "PATH": str(no_tools)}
    elif case_id not in {"adapter_failure", "approved_scoped_mutation"}:
        pytest.fail(f"No Stop scenario for shared case {case_id}")

    if case_id not in {"adapter_failure", "capability_unavailable", "path_traversal"}:
        (repo / declared_file).write_text("class Updated {}\n", encoding="utf-8")

    code, out = _run_hook(
        repo,
        {
            "cwd": str(repo),
            "hook_event_name": "Stop",
            "last_assistant_message": _receipt(plan_ref=plan_ref, declared_file=declared_file),
        },
        env=hook_env,
    )
    expected = case["expected"]
    assert (code, out["decision"]) == ((0, "approve") if expected["allowed"] else (2, "block"))
    assert out["reason_code"] == expected["reason_code"]
    if case_id in {"adapter_failure", "capability_unavailable"}:
        assert out["git_observation"] == "unavailable"
    elif case_id == "path_traversal":
        assert out["git_observation"] == "empty"
    else:
        assert out["git_observation"] == "changed"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_stop_accounts_for_both_sides_of_rename(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    destination = "src/dto/Renamed.java"
    subprocess.run(["git", "mv", "--", OTHER_FILE, destination], cwd=repo, check=True)

    code, out = _run_hook(
        repo, {"cwd": str(repo), "last_assistant_message": _receipt(declared_file=destination)}
    )
    assert (code, out["reason_code"], out["git_observation"]) == (2, "outside_allowed_files", "changed")
    assert OTHER_FILE in out["reason"]


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_stop_distinguishes_missing_baseline_from_corrupt_baseline(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    payload = {"cwd": str(repo), "hook_event_name": "Stop"}
    code, out = _run_hook(repo, payload)
    assert (code, out["decision"], out["git_observation"]) == (0, "approve", "empty")

    baseline = repo / ".context" / ".subagent-baseline.json"
    baseline.parent.mkdir(exist_ok=True)
    baseline.write_text("{invalid JSON", encoding="utf-8")
    code, out = _run_hook(repo, payload)
    assert (code, out["reason_code"], out["git_observation"]) == (2, "adapter_unavailable", "unavailable")


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_stop_preserves_snapshot_isolation_for_existing_changes(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    (repo / OTHER_FILE).write_text("class PreexistingChange {}\n", encoding="utf-8")
    start, _ = _run_hook(repo, {"cwd": str(repo), "hook_event_name": "SubagentStart"})
    assert start == 0
    (repo / SCOPED_FILE).write_text("class ScopedChange {}\n", encoding="utf-8")

    code, out = _run_hook(repo, {"cwd": str(repo), "last_assistant_message": _receipt()})
    assert (code, out["decision"], out["git_observation"]) == (0, "approve", "changed")


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
@pytest.mark.parametrize("invalid_part", ["plan", "missing_target"])
def test_stop_checks_physical_containment(tmp_path: Path, invalid_part: str) -> None:
    repo_path = tmp_path / "repo"
    repo_path.mkdir()
    repo = _init_temp_git_repo(repo_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    plan_path = repo / PLAN_REF
    external_plan = outside / "external.md"
    external_plan.write_text(plan_path.read_text(encoding="utf-8"), encoding="utf-8")
    declared_file = SCOPED_FILE
    try:
        if invalid_part == "plan":
            plan_path.unlink()
            plan_path.symlink_to(external_plan)
        else:
            (repo / "src" / "external").symlink_to(outside, target_is_directory=True)
            declared_file = "src/external/not-yet-created.java"
    except OSError as exc:
        pytest.skip(f"Links simbólicos indisponíveis: {exc}")

    code, out = _run_hook(
        repo, {"cwd": str(repo), "last_assistant_message": _receipt(declared_file=declared_file)}
    )
    assert (code, out["reason_code"]) == (2, "path_outside_scope")


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
@pytest.mark.parametrize("invalid_field", ["approved", "allowed_files", "malformed_allowed_files"])
def test_stop_requires_conclusive_physical_plan(tmp_path: Path, invalid_field: str) -> None:
    repo = _init_temp_git_repo(tmp_path)
    plan = repo / PLAN_REF
    original = plan.read_text(encoding="utf-8")
    if invalid_field == "approved":
        changed = original.replace("approved: true", "approved: false")
    elif invalid_field == "allowed_files":
        changed = original.replace("allowed_files:", "scope_example:")
    else:
        changed = original.replace('  - "src/dto/*"', '  - "../*"')
    plan.write_text(changed, encoding="utf-8")
    subprocess.run(["git", "add", "--", PLAN_REF], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-qm", "test: setup physical plan"], cwd=repo, check=True)
    (repo / SCOPED_FILE).write_text("class ScopedChange {}\n", encoding="utf-8")

    code, out = _run_hook(repo, {"cwd": str(repo), "last_assistant_message": _receipt()})
    expected = "plan_required" if invalid_field == "approved" else "outside_allowed_files"
    assert (code, out["reason_code"]) == (2, expected)


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
@pytest.mark.parametrize("has_receipt", [True, False])
def test_stop_preserves_docs_only_and_checks_summary_evidence(tmp_path: Path, has_receipt: bool) -> None:
    repo = _init_temp_git_repo(tmp_path)
    docs_file = "docs/notes.md"
    (repo / docs_file).write_text("# Documentation\n", encoding="utf-8")
    message = (
        _receipt(plan_ref="N/A", declared_file=docs_file)
        if has_receipt
        else "workflow_tracking:\n  status: done"
    )
    payload = {"cwd": str(repo), "hook_event_name": "Stop", "last_assistant_message": message}
    code, out = _run_hook(repo, payload)
    assert (code, out["decision"], out["git_observation"]) == (0, "approve", "changed")

    (repo / SCOPED_FILE).write_text("class CodeChange {}\n", encoding="utf-8")
    code, out = _run_hook(repo, payload)
    expected = "plan_required" if has_receipt else "receipt_required"
    assert (code, out["reason_code"], out["git_observation"]) == (2, expected, "changed")


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
@pytest.mark.parametrize(
    ("kind", "scoped_file"),
    [("test-strategy", "tests/test_demo.py"), ("governance", ".github/skills/demo.md")],
)
def test_stop_preserves_scoped_typed_plan_exceptions(tmp_path: Path, kind: str, scoped_file: str) -> None:
    repo = _init_temp_git_repo(tmp_path)
    plan_ref = f"docs/plans/{kind}/20261120-020000-demo.md"
    plan_path = repo / plan_ref
    plan_path.parent.mkdir()
    plan_path.write_text(
        f'---\nstatus: APPROVED\napproved: true\nallowed_files:\n  - "{scoped_file}"\n---\n',
        encoding="utf-8",
    )
    start, _ = _run_hook(repo, {"cwd": str(repo), "hook_event_name": "SubagentStart"})
    assert start == 0
    scoped_path = repo / scoped_file
    scoped_path.parent.mkdir(parents=True)
    scoped_path.write_text("synthetic change\n", encoding="utf-8")
    payload = {
        "cwd": str(repo),
        "hook_event_name": "SubagentStop",
        "last_assistant_message": _receipt(plan_ref=plan_ref, declared_file=scoped_file),
    }
    code, out = _run_hook(repo, payload)
    assert (code, out["reason_code"]) == (0, "allowed")

    (repo / SCOPED_FILE).write_text("class ApplicationChange {}\n", encoding="utf-8")
    code, out = _run_hook(repo, payload)
    assert (code, out["reason_code"]) == (2, "plan_required")


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
@pytest.mark.parametrize("bad_payload", ["{broken JSON", "null"])
def test_stop_refuses_unverifiable_event_transport(tmp_path: Path, bad_payload: str) -> None:
    repo = _init_temp_git_repo(tmp_path)
    code, out = _run_hook(repo, bad_payload)
    assert (code, out["reason_code"], out["git_observation"]) == (2, "adapter_unavailable", "unavailable")


@pytest.mark.skipif(os.name != "nt" or not NODE_AVAILABLE, reason="Requer caminho 8.3 do Windows e Node.js")
def test_stop_observes_windows_short_checkout_path(tmp_path: Path) -> None:
    import ctypes

    repo = tmp_path / "receipt-validator-long-repository"
    repo.mkdir()
    _init_temp_git_repo(repo)
    buffer = ctypes.create_unicode_buffer(32768)
    length = ctypes.windll.kernel32.GetShortPathNameW(str(repo), buffer, len(buffer))
    if not 0 < length < len(buffer) or buffer.value.casefold() == str(repo).casefold():
        pytest.skip("Não há alias 8.3 no volume de testes")
    alias = Path(buffer.value)
    payload = {"cwd": str(alias), "last_assistant_message": "Agente Ativo: developer\nTurno."}

    code, out = _run_hook(repo, payload)
    assert (code, out["decision"], out["git_observation"]) == (0, "approve", "empty")

    (repo / SCOPED_FILE).write_text("class UnreceiptedChange {}\n", encoding="utf-8")
    code, out = _run_hook(repo, payload)
    assert (code, out["decision"], out["git_observation"]) == (2, "block", "changed")
