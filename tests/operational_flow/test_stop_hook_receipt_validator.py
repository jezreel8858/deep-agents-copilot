"""Testes determinísticos do Stop-Hook Mecânico de Validação de Receipt, Escopo e Audit Log JSONL (P1/P2/P4/P7 — R-064 / R-068)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path
import pytest

from tools.audit_log_query import harvest_lesson_candidates, load_audit_entries, summarize_entries

REPO_ROOT = Path(__file__).resolve().parents[2]
HOOK_SCRIPT = REPO_ROOT / "tools" / "hooks" / "validate_step_receipt.js"
HOOKS_CONFIG = REPO_ROOT / ".github" / "hooks" / "context-mode.json"

NODE_EXECUTABLE = shutil.which("node")
NODE_AVAILABLE = NODE_EXECUTABLE is not None
POWERSHELL_EXECUTABLE = shutil.which("powershell.exe") if os.name == "nt" else None


def _powershell_hook(config: Path, event: str) -> list[str]:
    assert POWERSHELL_EXECUTABLE is not None
    hooks = json.loads(config.read_text(encoding="utf-8"))["hooks"]
    command = hooks[event][0]["powershell"]
    assert "$" not in command, "O JetBrains interpola variáveis antes do PowerShell"
    return [POWERSHELL_EXECUTABLE, "-NoProfile", "-NonInteractive", "-Command", command]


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
def test_decisao_de_avanco_exige_recibo_valido_e_correlacionado(tmp_path: Path) -> None:
    receipt = """receipt:
  receipt_id: rcpt-001
  n: 1
  agent: "@arch-advisor"
  banner_ref: arch-advisor
  handoff_seq: 1
  artefato: N/A
  plan_ref: N/A
  gate_resolucao: none
  verdict_from_agent: PASS
  status: done
  step_delta:
    mode: readonly_analysis
    plan_conformance: {within_allowed_files: true, out_of_scope_files: []}
    notes_for_next_step: "Avaliação indisponível: teste local"
"""
    trace = "wf-a"
    changes = [
        ("n: 1", "n: 2", "receipt_dispatch_mismatch"),
        ("n: 1", 'n: "1"', "receipt_invalid"),
        ("n: 1", 'n: 2\n  "n": 1', "receipt_invalid"),
        ("n: 1", "step: 1", "receipt_invalid"),
        ("@arch-advisor", "@developer", "receipt_dispatch_mismatch"),
        ("handoff_seq: 1", "handoff_seq: 2", "receipt_dispatch_mismatch"),
        ("status: done", "status: blocked", "receipt_not_done"),
        ("status: done", "status: failed", "receipt_not_done"),
        ("{within_allowed_files: true, out_of_scope_files: []}", "{}", "receipt_invalid"),
        ("within_allowed_files: true", 'within_allowed_files: false, "within_allowed_files": true', "receipt_invalid"),
        ('"Avaliação indisponível: teste local"', "{note: teste}", "receipt_invalid"),
    ]
    cases = [(receipt, trace, [], "allowed")]
    cases.extend((receipt.replace(old, new), trace, [], reason) for old, new, reason in changes)
    cases.extend([
        ("", trace, [], "receipt_required"),
        (receipt, "wf-b", [], "receipt_dispatch_mismatch"),
        (receipt, trace, None, "adapter_unavailable"),
        (receipt, trace, ["README.md"], "read_only"),
    ])
    payloads = [
        {"text": f"```yaml\n{body}```", "eventTrace": event_trace, "gitChangedFiles": files}
        for body, event_trace, files, _ in cases
    ]
    script = """
const { validateDispatchReceipt } = require(process.argv[1]);
const inputs = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const expected = { trace: 'wf-a', n: 1, agent: '@arch-advisor', handoff_seq: 1 };
console.log(JSON.stringify(inputs.map(input => validateDispatchReceipt({
  ...input, expected, cwd: process.cwd(),
}))));
"""
    proc = subprocess.run(
        [NODE_EXECUTABLE, "-e", script, str(HOOK_SCRIPT)],
        cwd=tmp_path,
        input=json.dumps(payloads),
        text=True,
        capture_output=True,
        timeout=10,
        check=True,
    )
    assert json.loads(proc.stdout) == [
        {"canAdvance": reason == "allowed", "reasonCode": reason} for *_, reason in cases
    ]


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_stop_bloqueia_recibo_duplicado_sem_mudanca_git(tmp_path: Path) -> None:
    repo = _init_temp_git_repo(tmp_path)
    code, out = _run_hook(repo, {
        "cwd": str(repo),
        "hook_event_name": "SubagentStop",
        "last_assistant_message": "```yaml\nreceipt:\n  n: 1\n  n: 2\n```",
    })
    assert (code, out["decision"], out["reason_code"]) == (2, "block", "receipt_invalid")


def _mcp(cwd: Path, calls: list[tuple[str, dict]], *, python: str | None = None, node_setup: str | None = None) -> tuple[list[dict], str]:
    """Executa o servidor MCP real via stdio e devolve as respostas das chamadas de tool."""
    import sys

    messages = [
        {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
        {"method": "notifications/initialized"},
        {"id": 2, "method": "tools/list"},
    ]
    messages.extend(
        {"id": i, "method": "tools/call", "params": {"name": name, "arguments": args}}
        for i, (name, args) in enumerate(calls, start=3)
    )
    # A trilha de auditoria fica fora do cwd para manter a verificação de efeitos isolada.
    env = os.environ | {
        "DAC_PYTHON": python or sys.executable,
        "DAC_AUDIT_DIR": str(cwd.parent / f"{cwd.name}-audit"),
    }
    server = str(HOOK_SCRIPT.with_name("receipt_mcp.js"))
    command = [NODE_EXECUTABLE, "-e", node_setup, server] if node_setup else [NODE_EXECUTABLE, server]
    proc = subprocess.run(
        command,
        cwd=cwd,
        input="".join(json.dumps({"jsonrpc": "2.0", **message}) + "\n" for message in messages),
        encoding="utf-8",
        capture_output=True,
        timeout=60,
        check=True,
        env=env,
    )
    replies = [json.loads(line) for line in proc.stdout.splitlines()]
    assert [reply["id"] for reply in replies] == list(range(1, len(calls) + 3))
    assert replies[0]["result"]["protocolVersion"] == "2025-03-26"
    assert [tool["name"] for tool in replies[1]["result"]["tools"]] == [
        "assess_execution_profile", "validate_advisory_receipt",
        "validate_step_receipt", "resolve_target_project",
    ]
    return replies[2:], proc.stderr


@contextmanager
def _mcp_stdio(tmp_path, server=None, *, node_setup=None):
    import sys

    env = os.environ | {"DAC_PYTHON": sys.executable, "DAC_AUDIT_DIR": str(tmp_path.parent / f"{tmp_path.name}-audit")}
    server = str(server or HOOK_SCRIPT.with_name("receipt_mcp.js"))
    command = [NODE_EXECUTABLE, "-e", node_setup, server] if node_setup else [NODE_EXECUTABLE, server]
    with subprocess.Popen(command, cwd=tmp_path, env=env, encoding="utf-8",
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        request_id = 0

        def call(tool, args):
            nonlocal request_id
            request_id += 1
            message = {"jsonrpc": "2.0", "id": request_id, "method": "tools/call",
                       "params": {"name": tool, "arguments": args}}
            process.stdin.write(json.dumps(message) + "\n")
            process.stdin.flush()
            reply = json.loads(process.stdout.readline())
            assert reply["id"] == request_id
            return _tool_result(reply)

        try:
            yield call
        finally:
            process.stdin.close()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                raise


@pytest.fixture
def mcp_session(tmp_path):
    with _mcp_stdio(tmp_path) as call:
        yield call


def _tool_result(reply: dict) -> dict | None:
    if "error" in reply:
        assert reply["error"]["code"] == -32602
        return None
    return json.loads(reply["result"]["content"][0]["text"])


LEITURA_VERIFICADA = {"mutates": False, "scope_verified": True, "high_confidence": True, "impacts": []}
NOTA_FAST = "Perfil: FAST | Risco: LOW | Status: CONFIRMED"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_avalia_perfil_pela_politica_e_respeita_lock(tmp_path: Path) -> None:
    mutacao = {"mutates": True, "scope_verified": True, "high_confidence": True, "impacts": []}
    calls = [
        ("assess_execution_profile", {"trace": "qa", "evidence": LEITURA_VERIFICADA}),
        ("assess_execution_profile", {"trace": "auth", "evidence": mutacao | {"impacts": ["SECURITY"]}}),
        ("assess_execution_profile", {"trace": "feat", "evidence": mutacao}),
        ("assess_execution_profile", {"trace": "vago", "evidence": {"mutates": True}}),
        # Antes do lock, a verificação da etapa pode confirmar elegibilidade light (FAST).
        ("assess_execution_profile", {"trace": "bug", "evidence": mutacao}),
        ("assess_execution_profile", {"trace": "bug", "evidence": mutacao | {"light_eligible": True}}),
        # Após o lock, o perfil confirmado não desce e impacto novo eleva.
        ("assess_execution_profile", {"trace": "feat", "evidence": mutacao, "locked": True}),
        ("assess_execution_profile", {"trace": "feat", "evidence": mutacao | {"light_eligible": True}}),
        ("assess_execution_profile", {"trace": "feat", "evidence": mutacao | {"impacts": ["SCHEMA_MIGRATION"]}}),
        ("assess_execution_profile", {"trace": "x", "evidence": {"mutates": "false"}}),
        ("assess_execution_profile", {"trace": "x", "evidence": {"impacts": ["INEXISTENTE"]}}),
        ("assess_execution_profile", {"trace": "x", "evidence": {}, "extra": 1}),
    ]
    replies, stderr = _mcp(tmp_path, calls)
    assert not stderr and not list(tmp_path.iterdir())
    resumo = [
        None if (r := _tool_result(reply)) is None
        else (r["execution_profile"], r["risk_level"], r["assessment_status"], r["locked"], r["change"])
        for reply in replies
    ]
    assert resumo == [
        ("FAST", "LOW", "CONFIRMED", False, "initial"),
        ("STRICT", "HIGH", "CONFIRMED", False, "initial"),
        ("STANDARD", "MODERATE", "CONFIRMED", False, "initial"),
        ("STRICT", "UNKNOWN", "PROVISIONAL", False, "initial"),
        ("STANDARD", "MODERATE", "CONFIRMED", False, "initial"),
        ("FAST", "LOW", "CONFIRMED", False, "lowered"),
        ("STANDARD", "MODERATE", "CONFIRMED", True, "unchanged"),
        ("STANDARD", "MODERATE", "CONFIRMED", True, "unchanged"),
        ("STRICT", "HIGH", "CONFIRMED", True, "raised"),
        None, None, None,
    ]
    assert _tool_result(replies[0])["profile_note"] == NOTA_FAST


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_diagnostica_evidencia_faltante_e_audita_sem_texto_do_chat(tmp_path: Path) -> None:
    sem_impactos = {"mutates": False, "scope_verified": True, "high_confidence": True}
    replies, stderr = _mcp(tmp_path, [
        ("assess_execution_profile", {"trace": "qa-omitido", "evidence": sem_impactos}),
        ("assess_execution_profile", {"trace": "qa", "evidence": LEITURA_VERIFICADA}),
        ("assess_execution_profile", {"trace": "vago", "evidence": {"mutates": True, "scope_verified": False}}),
    ])
    omitido, completo, vago = map(_tool_result, replies)
    assert not stderr
    assert (omitido["execution_profile"], omitido["reason_codes"], omitido["missing_evidence"]) == (
        "STRICT", ["INSUFFICIENT_EVIDENCE"], ["impacts"],
    )
    assert omitido["evidence_received"] == sem_impactos
    assert (completo["execution_profile"], completo["missing_evidence"]) == ("FAST", [])
    assert vago["missing_evidence"] == ["high_confidence", "impacts"]
    assert vago["unverified_evidence"] == ["scope_verified"]
    assert completo["unverified_evidence"] == []

    linhas = (tmp_path.parent / f"{tmp_path.name}-audit" / "profile-assessments.jsonl").read_text(
        encoding="utf-8"
    ).splitlines()
    registros = [json.loads(linha) for linha in linhas]
    assert [r["trace"] for r in registros] == ["qa-omitido", "qa", "vago"]
    assert registros[0]["evidence_received"] == sem_impactos
    assert {"ts", "execution_profile", "missing_evidence", "change"} <= registros[0].keys()
    assert {r["tool"] for r in registros} == {"assess_execution_profile"}


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_esquema_descreve_campos_centrais_obrigatorios(tmp_path: Path) -> None:
    import sys

    entrada = "".join(json.dumps({"jsonrpc": "2.0", **m}) + "\n" for m in [
        {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
        {"id": 2, "method": "tools/list"},
    ])
    proc = subprocess.run(
        [NODE_EXECUTABLE, str(HOOK_SCRIPT.with_name("receipt_mcp.js"))], cwd=tmp_path, input=entrada,
        text=True, encoding="utf-8", capture_output=True, timeout=30, check=True,
        env=os.environ | {"DAC_PYTHON": sys.executable},
    )
    ferramentas = json.loads(proc.stdout.splitlines()[1])["result"]["tools"]
    campos = ferramentas[0]["inputSchema"]["properties"]["evidence"]["properties"]
    for campo in ("mutates", "scope_verified", "high_confidence", "impacts"):
        assert campos[campo]["description"].startswith("Obrigatório.")
    assert "Não exige ler o arquivo" in campos["scope_verified"]["description"]


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_sem_python_nunca_reduz_perfil(tmp_path: Path) -> None:
    replies, _ = _mcp(
        tmp_path,
        [("assess_execution_profile", {"trace": "qa", "evidence": LEITURA_VERIFICADA})],
        python=str(tmp_path / "python-inexistente.exe"),
    )
    resultado = _tool_result(replies[0])
    assert (resultado["execution_profile"], resultado["risk_level"], resultado["reason_codes"]) == (
        "STRICT", "UNKNOWN", ["CLASSIFIER_UNAVAILABLE"],
    )


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_local_valida_recibo_consultivo_contra_perfil_registrado(tmp_path: Path) -> None:
    text = f"""```yaml
receipt:
  workflow_trace_id: wf-a
  receipt_id: rcpt-001
  n: 1
  agent: "@arch-advisor"
  banner_ref: arch-advisor
  handoff_seq: 1
  artefato: N/A
  plan_ref: N/A
  gate_resolucao: none
  verdict_from_agent: PASS
  status: done
  step_delta:
    mode: readonly_analysis
    files_modified: []
    files_created: []
    notes_for_next_step: "{NOTA_FAST} linha 30 lida"
    plan_conformance: {{within_allowed_files: true, out_of_scope_files: []}}
```"""
    nota = f"{NOTA_FAST} linha 30 lida"
    args = {"trace": "wf-a", "n": 1, "agent": "@arch-advisor", "handoff_seq": 1}
    observado = """```yaml
receipt:
  mode: readonly_analysis
  workflow_trace_id: wf-qa-policy-decide-operation-001
  source: tools/headless-governance-runner/src/governance_runner/policy.py:30
  confidence: alta
step_delta:
  files_changed: []
  findings:
    - "Primeira recusa em decide_operation: linha 30 (adapter_available falso)."
```"""
    despacho = {
        "trace": "wf-qa-policy-decide-operation-001",
        "n": 1,
        "agent": "@deep-search",
        "handoff_seq": 1,
    }
    skill = (
        REPO_ROOT / ".github" / "skills" / "handoff-governance" / "references" / "perfis-execucao-ide.md"
    ).read_text(encoding="utf-8")
    molde = skill.split("## Molde de recibo para Q&A localizado\n", 1)[1]
    bloco = molde.split("```yaml\n", 1)[1].split("```", 1)[0]
    for campo, valor in {
        "trace": despacho["trace"],
        "n": despacho["n"],
        "agent_com_arroba": despacho["agent"],
        "handoff_seq": despacho["handoff_seq"],
        "profile_note": NOTA_FAST,
    }.items():
        bloco = bloco.replace(f"<{campo}>", str(valor))
    task = f"```yaml\n{bloco}```"
    for campo, valor in {
        "id_emitido_pelo_delegado": "rcpt-deep-search-teste",
        "valor_exato_do_banner_do_delegado": "deep-search",
        "veredito_real_do_delegado": "Análise concluída",
        "done | failed | blocked": "done",
        "observações do delegado": "linha 30 lida",
    }.items():
        bloco = bloco.replace(f"<{campo}>", valor)
    assert "<" not in bloco
    preenchido = (
        "Agente Ativo: deep-search\n"
        "A primeira recusa é `not adapter_available` (linha 30).\n\n"
        f"```yaml\n{bloco}```"
    )
    sem_cerca = text.removeprefix("```yaml\n").removesuffix("```")
    intellij = """Na **linha 30** de `policy.py`, a primeira recusa ocorre.

receipt:
  agent: "@arch-advisor"
  workflow_trace_id: wf-a
  handoff_seq: 1
  status: completed
  mode: readonly_analysis
step_delta:
  files_modified: []
  plan_conformance: { within_allowed_files: true, out_of_scope_files: [] }
"""
    escape = "Avaliação do perfil indisponível: consulta pontual de leitura — fluxo conservador mantido"
    validar = "validate_advisory_receipt"
    calls = [
        (validar, args | {"text": text}),  # antes da avaliação do trace
        ("assess_execution_profile", {"trace": "wf-a", "evidence": LEITURA_VERIFICADA}),
        ("assess_execution_profile", {"trace": despacho["trace"], "evidence": LEITURA_VERIFICADA}),
    ]
    cases = [
        ({"text": text}, "allowed"),
        ({"text": "Resposta.\n\n" + sem_cerca + "\nFim."}, "allowed"),
        ({"text": text.replace(nota, NOTA_FAST)}, "allowed"),
        ({"text": text.replace(nota, escape)}, "receipt_profile_mismatch"),
        ({"text": text.replace(nota, NOTA_FAST.replace("FAST", "STANDARD"))}, "receipt_profile_mismatch"),
        ({"text": text.replace(nota, NOTA_FAST + "X")}, "receipt_profile_mismatch"),
        ({"text": text.replace(nota, "Linha 30 lida")}, "receipt_profile_mismatch"),
        ({"text": intellij}, "receipt_not_advisory"),
        ({"text": text + "\n" + sem_cerca}, "receipt_invalid"),
        (despacho | {"text": observado}, "receipt_not_advisory"),
        (despacho | {"text": task}, "receipt_invalid"),
        (despacho | {"text": preenchido}, "allowed"),
        ({"text": text.replace("n: 1", "step: 1")}, "receipt_invalid"),
        ({"text": text, "n": 2}, "receipt_dispatch_mismatch"),
        ({"text": text, "trace": "wf-b"}, "receipt_dispatch_mismatch"),
        ({"text": "sem recibo"}, "receipt_required"),
        ({"text": text.replace("plan_ref: N/A", "plan_ref: caminho.md")}, "receipt_not_advisory"),
        ({"text": text.replace("files_modified: []", "files_modified: [a.md]")}, "receipt_not_advisory"),
        ({"text": text, "cwd": str(tmp_path)}, None),
        ({"text": "a" * 32769}, None),
    ]
    calls.extend((validar, args | extra) for extra, _ in cases)
    replies, stderr = _mcp(tmp_path, calls)
    assert not stderr and not list(tmp_path.iterdir())
    assert _tool_result(replies[0]) == {"canAdvance": False, "reasonCode": "profile_not_assessed"}
    trilha = (tmp_path.parent / f"{tmp_path.name}-audit" / "profile-assessments.jsonl").read_text(encoding="utf-8")
    vereditos = [json.loads(linha) for linha in trilha.splitlines() if '"validate_advisory_receipt"' in linha]
    assert vereditos and all("text" not in v and {"canAdvance", "reasonCode", "trace", "n"} <= v.keys() for v in vereditos)
    for reply, (_, reason) in zip(replies[3:], cases, strict=True):
        verdict = _tool_result(reply)
        expected = None if reason is None else {"canAdvance": reason == "allowed", "reasonCode": reason}
        assert verdict == expected


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
@pytest.mark.parametrize("text_field", ["response", "last_assistant_message"])
@pytest.mark.parametrize("canonical", [True, False])
@pytest.mark.parametrize("via_powershell", [False, True])
def test_subagent_stop_valida_recibo_advisory_do_intellij(
    tmp_path: Path, text_field: str, canonical: bool, via_powershell: bool
) -> None:
    if via_powershell and not POWERSHELL_EXECUTABLE:
        pytest.skip("Windows PowerShell não disponível")
    repo = _init_temp_git_repo(tmp_path)
    if canonical:
        receipt = """receipt:
  receipt_id: rcpt-001
  n: 1
  agent: "@arch-advisor"
  banner_ref: arch-advisor
  handoff_seq: 1
  artefato: N/A
  plan_ref: N/A
  gate_resolucao: none
  verdict_from_agent: PASS
  status: done
  step_delta:
    mode: readonly_analysis
    files_modified: []
    files_created: []
    plan_conformance: {within_allowed_files: true, out_of_scope_files: []}
    notes_for_next_step: "FAST / LOW / CONFIRMED"
"""
    else:
        receipt = """receipt:
  workflow_trace_id: wf-capacity-test-execution-profile-001
  workflow_id: WORKFLOW-TECHNICAL-ANALYSIS
  agent: arch-advisor
  mode: readonly_analysis
  status: done
  tool_calls: 1
  exit_code: 0
step_delta:
  files_changed: []
  plan_conformance: {within_allowed_files: true, out_of_scope_files: []}
"""
    event = "subagentStop" if text_field == "response" else "SubagentStop"
    payload = {
        "cwd": str(repo),
        "hook_event_name": event,
        text_field: f"Agente Ativo: arch-advisor\n```yaml\n{receipt}```",
    }
    if via_powershell:
        script = repo / "tools/hooks/validate_step_receipt.js"
        script.parent.mkdir(parents=True)
        shutil.copyfile(HOOK_SCRIPT, script)
        subprocess.run(["git", "add", "."], cwd=repo, check=True)
        subprocess.run(["git", "commit", "-qm", "test: instalar hook"], cwd=repo, check=True)
        proc = subprocess.run(
            _powershell_hook(HOOKS_CONFIG, event),
            cwd=repo.parent,
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            timeout=10,
        )
        assert not proc.stderr
        code, out = proc.returncode, json.loads(proc.stdout)
    else:
        code, out = _run_hook(repo, payload)
    assert (code, out["decision"], out["reason_code"]) == (
        (0, "approve", "allowed") if canonical else (2, "block", "receipt_invalid")
    )
    if not canonical:
        assert "'receipt.n'" in out["reason"]
        assert "'receipt.step_delta'" in out["reason"]


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
@pytest.mark.parametrize(
    ("result_payload", "expected"),
    [
        ({"toolResult": {"textResultForLlm": "resposta-nao-persistir"}}, "text_present"),
        ({"tool_result": {"text_result_for_llm": "resposta-nao-persistir"}}, "text_present"),
        ({"toolResult": {"resultType": "success"}}, "text_missing"),
        ({}, "result_missing"),
    ],
)
def test_post_tool_use_registra_disponibilidade_sem_salvar_resposta(
    tmp_path: Path, result_payload: dict, expected: str
) -> None:
    assert NODE_EXECUTABLE is not None
    hook = tmp_path / "hooks" / "record-subagent.js"
    hook.parent.mkdir()
    shutil.copyfile(REPO_ROOT / "tools/context-insight-visualizer/hooks/record-subagent.js", hook)
    proc = subprocess.run(
        [NODE_EXECUTABLE, str(hook)],
        input=json.dumps({"toolName": "run_subagent", **result_payload}),
        text=True,
        capture_output=True,
        timeout=10,
        check=True,
    )
    assert proc.stdout == ""
    log = (tmp_path / "logs" / "subagent-telemetry.jsonl").read_text(encoding="utf-8")
    assert json.loads(log)["resultTransport"] == expected
    assert "resposta-nao-persistir" not in log


@pytest.mark.skipif(
    not (NODE_AVAILABLE and POWERSHELL_EXECUTABLE), reason="Requer Node e Windows PowerShell"
)
@pytest.mark.parametrize("event", ["postToolUse", "PostToolUse"])
def test_post_tool_use_windows_resolve_raiz_do_payload(tmp_path: Path, event: str) -> None:
    relative = Path("tools/context-insight-visualizer/hooks/record-subagent.js")
    hook = tmp_path / relative
    hook.parent.mkdir(parents=True)
    shutil.copyfile(REPO_ROOT / relative, hook)
    proc = subprocess.run(
        _powershell_hook(HOOKS_CONFIG.with_name("subagent-telemetry.json"), event),
        cwd=tmp_path.parent,
        input=json.dumps({
            "cwd": str(tmp_path),
            "toolName": "run_subagent",
            "toolResult": {"textResultForLlm": "resposta-nao-persistir"},
        }),
        text=True,
        capture_output=True,
        timeout=10,
        check=True,
    )
    assert not proc.stdout and not proc.stderr
    log = (hook.parent.parent / "logs/subagent-telemetry.jsonl").read_text(encoding="utf-8")
    assert json.loads(log)["resultTransport"] == "text_present"
    assert "resposta-nao-persistir" not in log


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


def _receipt_conformance_cases() -> list[dict]:
    return json.loads(KERNEL_FIXTURES.read_text(encoding="utf-8"))["receipt_plan_conformance"]


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
@pytest.mark.parametrize("case", _receipt_conformance_cases(), ids=lambda case: case["id"])
def test_stop_receipt_conformance_matches_canonical_cases(case, tmp_path):
    repo = _init_temp_git_repo(tmp_path)
    (repo / SCOPED_FILE).write_text("class Updated {}\n", encoding="utf-8")
    note = _receipt().replace(
        "plan_conformance:\n      within_allowed_files: true\n      out_of_scope_files: []",
        "plan_conformance: " + json.dumps(case["input"]) if not case.get("omit") else "",
    )
    _, result = _run_hook(repo, {"cwd": str(repo), "hook_event_name": "Stop", "last_assistant_message": note})
    assert result["reason_code"] == case["expected"]
    assert result["decision"] == ("approve" if case["expected"] == "allowed" else "block")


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
@pytest.mark.parametrize(
    ("source", "destination", "outside_scope"),
    [
        (OTHER_FILE, "src/dto/Renamed.java", OTHER_FILE),
        (SCOPED_FILE, "src/service/Renamed.java", "src/service/Renamed.java"),
        (SCOPED_FILE, "src/dto/Renamed.java", None),
    ],
    ids=["outside-source", "outside-destination", "both-in-scope"],
)
def test_observable_rename_rejects_unauthorized_target(
    tmp_path: Path, source: str, destination: str, outside_scope: str | None,
) -> None:
    repo = _init_temp_git_repo(tmp_path)
    subprocess.run(["git", "mv", "--", source, destination], cwd=repo, check=True)
    # Declare the permitted side. The decision must include both observed paths.
    declared = source if outside_scope == destination else destination
    code, out = _run_hook(
        repo, {"cwd": str(repo), "last_assistant_message": _receipt(declared_file=declared)}
    )
    assert out["git_observation"] == "changed"
    if outside_scope:
        assert (code, out["decision"], out["reason_code"]) == (2, "block", "outside_allowed_files")
        assert outside_scope in out["reason"]
    else:
        assert (code, out["decision"]) == (0, "approve")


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


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_caso_d_impacto_sem_escopo_e_strict_provisorio(tmp_path: Path) -> None:
    caso_d = {"mutates": True, "scope_verified": False, "high_confidence": False,
              "impacts": ["SECURITY", "SENSITIVE_DATA"]}
    (reply,), stderr = _mcp(tmp_path, [("assess_execution_profile", {"trace": "wf-d", "evidence": caso_d})])
    r = _tool_result(reply)
    assert not stderr
    assert (r["execution_profile"], r["risk_level"], r["assessment_status"]) == ("STRICT", "HIGH", "PROVISIONAL")
    assert "UNVERIFIED_EVIDENCE" in r["reason_codes"]
    assert (r["missing_evidence"], r["unverified_evidence"]) == ([], ["scope_verified", "high_confidence"])


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_gera_trace_unico_quando_omitido_e_reavalia_pelo_devolvido(tmp_path: Path) -> None:
    import re

    evidencia = {"mutates": True, "scope_verified": True, "high_confidence": True, "impacts": ["SECURITY"]}
    replies, stderr = _mcp(tmp_path, [
        ("assess_execution_profile", {"evidence": evidencia}),
        ("assess_execution_profile", {"evidence": evidencia}),
    ])
    a, b = map(_tool_result, replies)
    assert not stderr
    assert re.fullmatch(r"wf-\d{8}-\d{6}-[0-9a-f]{6}", a["trace"]), a["trace"]
    assert a["trace"] != b["trace"] and a["change"] == b["change"] == "initial"
    (c,), _ = _mcp(tmp_path, [("assess_execution_profile", {"trace": "wf-x", "evidence": evidencia})])
    assert _tool_result(c)["trace"] == "wf-x"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_devolve_pipeline_do_molde_filtrado_pelo_perfil(tmp_path: Path) -> None:
    base = {"mutates": True, "scope_verified": True, "high_confidence": True}
    wf = "WORKFLOW-REFACTORING"
    replies, stderr = _mcp(tmp_path, [
        ("assess_execution_profile", {"evidence": base | {"impacts": ["SECURITY"]}, "workflow": wf}),
        ("assess_execution_profile", {"evidence": base | {"impacts": []}, "workflow": wf}),
        ("assess_execution_profile", {"evidence": base | {"impacts": []}, "workflow": "WORKFLOW-INEXISTENTE"}),
        ("assess_execution_profile", {"evidence": base | {"impacts": []}}),
    ])
    strict, standard, sem_molde, sem_workflow = map(_tool_result, replies)
    assert not stderr
    agentes = [e["agent"] for e in strict["pipeline"]["etapas"]]
    assert agentes == [
        "@codegraph-engine", "@docs-engineer", "@arch-advisor", "@security-reviewer",
        "@docs-engineer", "@plan-critic", "@test-engineer", "@developer",
        "@code-review", "@codegraph-engine", "@code-review", "@security-reviewer",
    ]
    gates = [e["n"] for e in strict["pipeline"]["etapas"] if e["gate"] == "human_explicit"]
    assert gates == [7] and strict["pipeline"]["ordem_execucao"] == list(range(1, 13))
    assert "@security-reviewer" not in [e["agent"] for e in standard["pipeline"]["etapas"]]
    assert sem_molde["pipeline"] is None and sem_molde["pipeline_error"] == "workflow_sem_molde"
    assert "WORKFLOW-TECHNICAL-ANALYSIS" in sem_molde["workflows_com_molde"] and "pipeline" not in sem_workflow


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_devolve_molde_consultivo_com_alternativas(tmp_path: Path) -> None:
    base = {"mutates": False, "scope_verified": True, "high_confidence": True, "impacts": []}
    (fast,), stderr = _mcp(tmp_path, [
        ("assess_execution_profile", {"evidence": base, "workflow": "WORKFLOW-TECHNICAL-ANALYSIS",
                                     "structural": {"kind": "conceptual"}}),
    ])
    resultado = _tool_result(fast)
    assert not stderr and resultado["execution_profile"] == "FAST", resultado
    etapas = resultado["pipeline"]["etapas"]
    assert [e["agent"] for e in etapas] == ["@arch-advisor"], etapas
    assert etapas[0]["gate"] == "none" and "@code-review" in etapas[0]["alternativas"]


PROJETOS_LOCAIS = r"""projetos:
  - id: "app-a"
    name: "App A"
    tipo: "frontend"
    path_externo: "E:\\repos\\app-a"
    extends:
      - "base"
    descricao: "Front A"
    adapter_local: ".github/instructions/local/app-a.instructions.md"
  - id: "gov"
    name: "Gov"
    path_externo: "E:\\repos\\gov"
environment:
  os: "windows"
"""


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_resolve_projeto_alvo_do_registro_local(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    registro = tmp_path.parent / f"{tmp_path.name}-projects.yaml"
    registro.write_text(PROJETOS_LOCAIS, encoding="utf-8")
    monkeypatch.setenv("DAC_PROJECTS_FILE", str(registro))
    replies, _ = _mcp(tmp_path, [
        ("resolve_target_project", {}),
        ("resolve_target_project", {"id": "app-a"}),
        ("resolve_target_project", {"id": "gov"}),
        ("resolve_target_project", {"id": "nao-registrado"}),
        ("resolve_target_project", {"id": "ID INVALIDO"}),
    ])
    lista, app, gov, fora, invalido = map(_tool_result, replies)
    assert [p["id"] for p in lista["projects"]] == ["app-a", "gov"]
    assert "environment" not in json.dumps(lista) and "windows" not in json.dumps(lista)
    assert app["projeto_alvo"] == {
        "id": "app-a", "root_path": "E:\\repos\\app-a",
        "adapter_ref": str(Path(__file__).resolve().parents[2] / ".github/instructions/local/app-a.instructions.md"),
    }
    assert gov["projeto_alvo"]["adapter_ref"] is None
    assert fora["registered"] is False and fora["projeto_alvo"] is None
    assert invalido is None
    monkeypatch.setenv("DAC_PROJECTS_FILE", str(tmp_path / "ausente.yaml"))
    (ausente,), _ = _mcp(tmp_path, [("resolve_target_project", {})])
    assert _tool_result(ausente)["reasonCode"] == "projects_file_unavailable"


def _recibo_etapa(status: str, notas: str, n: int = 1) -> str:
    return f"""Agente Ativo: docs-engineer

```yaml
receipt:
  receipt_id: rcpt-s-1
  n: {n}
  agent: "@docs-engineer"
  banner_ref: docs-engineer
  handoff_seq: 1
  artefato: N/A
  plan_ref: N/A
  gate_resolucao: none
  verdict_from_agent: extração
  status: {status}
  step_delta:
    mode: readonly_analysis
    files_modified: []
    files_created: []
    notes_for_next_step: "{notas}"
    plan_conformance: {{within_allowed_files: true, out_of_scope_files: []}}
```"""


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_workflow_trace_authority_requires_a_registered_step(tmp_path):
    trace = "wf-advisory-only"
    args = {"trace": trace, "n": 1, "agent": "@docs-engineer", "handoff_seq": 1}
    assessment = {"trace": trace, "evidence": LEITURA_VERIFICADA}
    receipt = args | {"text": _recibo_etapa("done", NOTA_FAST)}
    replies, _ = _mcp(tmp_path, [
        ("assess_execution_profile", assessment),
        ("validate_step_receipt", receipt),
        ("validate_step_receipt", receipt | {"step_attempt_id": "missing-attempt", "expected_state_revision": 1}),
        ("assess_execution_profile", assessment | {"workflow": "WORKFLOW-INEXISTENTE"}),
        ("validate_step_receipt", receipt),
    ])
    _, advisory, v1, _, uncompiled = map(_tool_result, replies)
    assert advisory["reasonCode"] == "workflow_pipeline_required"
    assert v1["reasonCode"] == "lifecycle_trace_required"
    assert uncompiled["reasonCode"] == "workflow_sem_molde"
    assert all(result["canAdvance"] is False for result in (advisory, v1, uncompiled))


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_valida_recibo_de_etapa_e_devolve_status_do_tracking(tmp_path: Path) -> None:
    despacho = {"trace": "wf-s", "n": 1, "agent": "@arch-advisor", "handoff_seq": 1}
    def receipt(status, note, n=1):
        return _with_capability(
            _recibo_etapa(status, note, n).replace("@docs-engineer", "@arch-advisor"),
            "wf-s", "elicitacao", "requirements", n,
        )

    ad_hoc = "agent: docs-engineer\nstep: 1\nstatus: blocked\nalvo_divergente: true\n"
    calls = [
        ("validate_step_receipt", despacho | {"text": receipt("done", NOTA_FAST)}),
        ("assess_execution_profile", {"trace": "wf-s", "evidence": LEITURA_VERIFICADA,
                                      "workflow": "WORKFLOW-PROMPT-SYNTHESIS",
                                      "structural": {"kind": "conceptual"}}),
        ("validate_step_receipt", despacho | {"text": receipt("blocked", f"{NOTA_FAST} alvo_divergente: auth fora do alvo")}),
        ("validate_step_receipt", despacho | {"text": ad_hoc}),
        ("validate_step_receipt", despacho | {"text": receipt("done", "PROVISIONAL. regras extraídas")}),
        ("validate_step_receipt", despacho | {"text": receipt("done", NOTA_FAST, n=2)}),
        ("validate_step_receipt", despacho | {"text": receipt("blocked", NOTA_FAST)}),
        ("validate_step_receipt", despacho | {"text": receipt("parcial", NOTA_FAST)}),
        ("validate_step_receipt", despacho | {"text": receipt("blocked", f"{NOTA_FAST} Bloqueado: sem botão salvar")}),
        ("validate_step_receipt", despacho | {"text": receipt("done", f"{NOTA_FAST} 8 regras")}),
    ]
    replies, _ = _mcp(tmp_path, calls)
    sem_perfil, _, bloqueado, improvisado, nota_errada, outra_etapa, sem_motivo, parcial, motivo_livre, ok = map(_tool_result, replies)
    assert sem_perfil["reasonCode"] == "profile_not_assessed" and sem_perfil["tracking_status"] == "failed"
    assert bloqueado == {"canAdvance": False, "tracking_status": "blocked", "reasonCode": "receipt_not_done",
                         "motivo": "alvo_divergente: auth fora do alvo"}
    assert improvisado["reasonCode"] == "receipt_required" and improvisado["tracking_status"] == "failed"
    assert nota_errada["reasonCode"] == "receipt_profile_mismatch"
    assert ok["canAdvance"] is True and ok["reasonCode"] == "allowed"
    assert outra_etapa["reasonCode"] == "receipt_dispatch_mismatch"
    assert sem_motivo["invalid_fields"] == ["motivo"]
    assert motivo_livre["invalid_fields"] == ["motivo"] and motivo_livre["tracking_status"] == "failed"
    assert "alvo_divergente" in motivo_livre["motivos_blocked"]
    assert parcial["invalid_fields"] == ["status"]


def _with_capability(text, trace, step_id, mode, n=1):
    return text.replace(
        "  handoff_seq: 1",
        f"  handoff_seq: {n}\n  workflow_trace_id: {trace}\n  step_id: {step_id}"
        f"\n  agent_mode_contract: 1\n  agent_mode: {mode}",
        1,
    )


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node unavailable")
def test_mcp_graph_policy_enforces_receipt_and_prerequisite(tmp_path: Path) -> None:
    trace = "wf-graph-evidence"
    assessment = {"trace": trace, "evidence": LEITURA_VERIFICADA, "workflow": "WORKFLOW-BUG-FIX",
                  "structural": {"kind": "structural", "project": "api", "symbols": ["getOrder"]}}
    first = {"trace": trace, "n": 1, "agent": "@codegraph-engine", "handoff_seq": 1}
    second = {"trace": trace, "n": 2, "agent": "@debugger", "handoff_seq": 2}
    first_receipt = _with_capability(
        _recibo_etapa("done", NOTA_FAST).replace("docs-engineer", "codegraph-engine"),
        trace, "graph_grounding", "context_grounding",
    )
    second_receipt = _with_capability(
        _recibo_etapa("done", NOTA_FAST, n=2).replace("docs-engineer", "debugger"),
        trace, "triagem_rca", "triage", 2,
    )
    negative = first_receipt.replace("  status: done", (
        "  status: blocked\n  block_reason_code: graph_evidence_inconclusive\n"
        "  block_reason_detail: Evidência estrutural inconclusiva"
    ))
    replies, _ = _mcp(tmp_path, [
        ("assess_execution_profile", assessment),
        ("validate_step_receipt", {"trace": trace, "dispatch_query": True}),
        ("validate_step_receipt", first | {"text": negative}),
        ("validate_step_receipt", first | {"text": first_receipt}),
        ("validate_step_receipt", second | {"text": second_receipt}),
    ])
    profile, candidate, declared, missing, prerequisite = map(_tool_result, replies)
    assert_receipt_template_equivalence(candidate)
    assert "graph_evidence_ref" not in candidate["receipt_template"]["step_delta"]
    assert "graph_evidence" not in candidate["receipt_template"]["step_delta"]
    assert "use graph_evidence_ref ou graph_evidence" in candidate["receipt_yaml"]
    assert declared["reasonCode"] == "receipt_not_done" and not declared["canAdvance"]
    assert declared["block_reason_source"] == "delegate_declared"
    assert declared["block_reason_code"] == "graph_evidence_inconclusive"
    assert profile["pipeline"]["etapas"][0]["graph_requirement"]["project"] == "api"
    assert missing["reasonCode"] == "graph_evidence_required"
    assert prerequisite["reasonCode"] == "graph_prerequisite_missing"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node unavailable")
def test_mcp_refuses_declared_baseline_without_physical_pin(tmp_path: Path) -> None:
    scope = {"kind": "structural", "project": "unregistered-graph-preflight", "symbols": ["getOrder"]}
    assessment = {"trace": "wf-graph-plan", "evidence": LEITURA_VERIFICADA, "workflow": "WORKFLOW-BUG-FIX"}
    declared = {**scope, "baseline": "a" * 40, "allowed_files": ["src/**"],
                "plan_ref": "docs/plans/implementation/approved.md"}
    replies, _ = _mcp(tmp_path, [
        ("assess_execution_profile", assessment | {"structural": declared}),
        ("assess_execution_profile", assessment | {"structural": declared, "locked": True}),
    ])
    initial, denied = map(_tool_result, replies)
    gate = next(stage for stage in initial["pipeline"]["etapas"] if stage["nome"] == "structural_impact_gate")
    assert gate["graph_requirement"]["baseline"] == "a" * 40
    assert denied["pipeline"] is None
    assert denied["locked"] is False
    assert denied["pipeline_error"] == "project_or_graph_unavailable"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node unavailable")
def test_mcp_replans_with_verified_debugger_observation_and_preserves_receipt(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    registry = tmp_path / "projects.yaml"
    registry.write_text(PROJETOS_LOCAIS.replace('"app-a"', '"api"'), encoding="utf-8")
    monkeypatch.setenv("DAC_PROJECTS_FILE", str(registry))
    trace = "structural-rediscovery"
    assessment = {"trace": trace, "evidence": LEITURA_VERIFICADA, "workflow": "WORKFLOW-BUG-FIX"}
    debugger = {"trace": trace, "n": 1, "agent": "@debugger", "handoff_seq": 1}
    receipt = _with_capability(_recibo_etapa("done", NOTA_FAST).replace("docs-engineer", "debugger"),
                               trace, "triagem_rca", "triage")
    receipt = receipt.replace("    plan_conformance:", "    structural_observation:\n"
                              "      project: api\n      target_files: [src/orders.ts]\n    plan_conformance:")
    graph = {"trace": trace, "n": 2, "agent": "@codegraph-engine", "handoff_seq": 2}
    missing = _with_capability(_recibo_etapa("done", NOTA_FAST, n=2).replace("docs-engineer", "codegraph-engine"),
                               trace, "graph_grounding", "architecture_analysis", 2)
    replies, _ = _mcp(tmp_path, [
        ("assess_execution_profile", assessment | {"structural": {"kind": "unknown"}}),
        ("validate_step_receipt", debugger | {"text": receipt}),
        ("validate_step_receipt", debugger | {"text": receipt}),
        ("validate_step_receipt", {"trace": trace, "dispatch_query": True}),
        ("assess_execution_profile", assessment),
        ("validate_step_receipt", graph | {"text": missing}),
    ])
    initial, observed, blocked, projection, replanned, rejected = map(_tool_result, replies)
    assert observed["graph_context_error"] == blocked["graph_context_error"] == "structural_replan_required"
    assert projection["status"] == "blocked" and projection["reasonCode"] == "structural_replan_required"
    assert "next_dispatch" not in projection
    assert initial["structural_decision"]["need"] == "deferred" and initial["pipeline_version"] == 3
    assert observed["replan_required"] and blocked["replayed"] and blocked["replan_required"]
    assert replanned["change"] == "unchanged" and replanned["replan_required"] and replanned["pipeline_changed"]
    assert replanned["runtime_fingerprint"] == initial["runtime_fingerprint"]
    assert replanned["completed_step_ids"] == ["triagem_rca.pre_grounding"]
    assert [stage["agent"] for stage in replanned["pipeline"]["etapas"][:2]] == ["@debugger", "@codegraph-engine"]
    assert [stage["step_id"] for stage in replanned["pipeline"]["etapas"][:3]] == [
        "triagem_rca.pre_grounding", "graph_grounding", "triagem_rca",
    ]
    assert replanned["pipeline"]["etapas"][2]["graph_inputs"] == ["graph_grounding"]
    assert replanned["structural_decision"]["source"] == "step_observed"
    assert replanned["structural_decision"]["selector_status"] == "pending_graph_confirmation"
    assert replanned["pipeline"]["etapas"][1]["graph_requirement"]["selector_status"] == "pending_graph_confirmation"
    assert rejected["reasonCode"] == "graph_evidence_required"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node unavailable")
def test_mcp_fails_closed_on_compiler_unavailable(tmp_path: Path) -> None:
    trace = "missing-compiler"
    assessment = {"trace": trace, "evidence": LEITURA_VERIFICADA, "workflow": "WORKFLOW-TECHNICAL-ANALYSIS"}
    proof = _recibo_etapa("done", "Perfil: STRICT | Risco: UNKNOWN | Status: PROVISIONAL")
    proof = proof.replace("docs-engineer", "codegraph-engine")
    replies, _ = _mcp(tmp_path, [
        ("assess_execution_profile", assessment),
        ("validate_step_receipt", {"trace": trace, "n": 1, "agent": "@codegraph-engine", "handoff_seq": 1,
                                   "text": proof}),
    ], python=str(tmp_path / "missing-python"))
    assessment, blocked = map(_tool_result, replies)
    assert assessment["pipeline"] is None and assessment["pipeline_error"] == "graph_policy_unavailable"
    assert not blocked["canAdvance"] and blocked["reasonCode"] == "graph_policy_unavailable"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_reads_registered_dispatch_without_authorizing_or_reserving(tmp_path):
    trace = "dispatch-query"
    query = {"trace": trace, "dispatch_query": True}
    assess = {
        "trace": trace, "workflow": "WORKFLOW-PROMPT-SYNTHESIS",
        "evidence": LEITURA_VERIFICADA, "structural": {"kind": "conceptual"},
    }
    step = "validate_step_receipt"
    replies, _ = _mcp(tmp_path, [
        (step, query),
        ("assess_execution_profile", assess),
        (step, query),
        (step, query),
        (step, {**query, "expected_pipeline_revision": "0" * 64}),
        (step, {**query, "n": 42, "agent": "@developer", "handoff_seq": 42, "text": "forged"}),
        (step, query),
    ])
    unknown, assessment, first, repeated, stale, forged, after_rejections = map(_tool_result, replies)
    assert unknown == {"trace": trace, "can_invoke": False, "status": "blocked",
                       "reasonCode": "trace_authority_unavailable"}
    assert first == repeated == after_rejections
    assert first["pipeline_revision"] == assessment["pipeline_revision"]
    assert first["status"] == "candidate"
    assert first["can_invoke"] is False
    assert first["next_dispatch"]["agent"] == assessment["next_dispatch"]["agent"] == "@arch-advisor"
    assert first["next_dispatch"]["agent_mode"] == "requirements"
    assert "dispatch_id" not in first["next_dispatch"]
    assert "structural_context" not in first["next_dispatch"]
    assert stale == {
        "trace": trace, "can_invoke": False, "status": "blocked",
        "pipeline_revision": first["pipeline_revision"], "reasonCode": "pipeline_revision_mismatch",
    }
    assert forged is None


_DISPATCH_BOUNDARY_FIXTURE = r"""
const fs = require("node:fs");
const child = require("node:child_process");
const spawn = child.spawnSync;
const read = fs.readFileSync;
let outdated = false;
fs.readFileSync = function (file, ...args) {
  const result = read.call(this, file, ...args);
  if (outdated && String(file).endsWith("graph_policy.py") && Buffer.isBuffer(result)) {
    return Buffer.concat([result, Buffer.from("\n# fixture runtime update")]);
  }
  return result;
};
child.spawnSync = function (binary, argv, options) {
  let request;
  try { request = JSON.parse(options?.input || "{}"); } catch {}
  if (!argv.some((arg) => arg.endsWith("graph_policy.py")) || request?.action !== "dispatch_context") {
    return spawn.call(this, binary, argv, options);
  }
  if (request.trace === "kernel-unavailable") return { status: 1, stdout: "" };
  if (request.trace === "kernel-malformed") {
    return { status: 0, stdout: JSON.stringify({next_dispatch: {step_id: request.stage.step_id}}) };
  }
  if (request.trace === "kernel-root-block") {
    return { status: 0, stdout: JSON.stringify({reasonCode: "graph_revalidation_required"}) };
  }
  const changedField = {
    "kernel-agent-mismatch": ["agent", "@developer"],
    "kernel-mode-mismatch": ["agent_mode", "other_mode"],
    "kernel-gate-mismatch": ["gate", "human_explicit"],
  }[request.trace];
  if (changedField) {
    const result = spawn.call(this, binary, argv, options);
    const output = JSON.parse(result.stdout);
    output.next_dispatch[changedField[0]] = changedField[1];
    return {...result, stdout: JSON.stringify(output)};
  }
  if (request.trace === "runtime-update") {
    const result = spawn.call(this, binary, argv, options);
    outdated = true;
    return result;
  }
  if (request.trace === "kernel-policy-invalid") {
    delete request.pipeline.etapas;
  } else if (request.trace.startsWith("kernel-")) {
    // Feed the actual Python CLI a pending consumer and controlled Graph-First facts.
    const producer = {
      n: 0, step_id: "producer", graph_requirement: {project: "fixture", level: "required"},
    };
    request.pipeline.etapas = [producer, request.stage];
    request.stage.graph_inputs = ["producer"];
    if (request.trace !== "kernel-prerequisite") {
      request.completed.producer = {claim: {
        evidence_id: "fixture-evidence", mode: "architecture_analysis",
        scope: {project: "fixture", workflow_trace_id: request.trace, symbols: ["fixture"]},
        facts: request.trace === "kernel-budget" ? {fixture: "a".repeat(32000)} : {},
      }};
      if (request.trace === "kernel-inconclusive") request.completed.producer.inconclusive = true;
    }
  }
  return spawn.call(this, binary, argv, {...options, input: JSON.stringify(request)});
};
require(process.argv[1]);
"""


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_mcp_normalizes_dispatch_errors_at_the_python_boundary(tmp_path):
    # Real MCP/stdio and Python CLI. The shim supplies dependency facts, a failed
    # process and malformed replies without requiring a native IDE or a repository mutation.
    scenarios = {
        "kernel-prerequisite": "graph_prerequisite_missing",
        "kernel-inconclusive": "graph_evidence_inconclusive",
        "kernel-facts": "graph_context_facts_missing",
        "kernel-budget": "graph_context_budget_exceeded",
        "kernel-policy-invalid": "graph_policy_invalid",
        "kernel-unavailable": "graph_context_unavailable",
        "kernel-malformed": "graph_context_invalid",
        "kernel-root-block": "graph_revalidation_required",
        "kernel-agent-mismatch": "graph_context_invalid",
        "kernel-mode-mismatch": "graph_context_invalid",
        "kernel-gate-mismatch": "graph_context_invalid",
        "runtime-update": "graph_runtime_restart_required",
    }
    calls = []
    for trace in scenarios:
        calls.extend([
            ("assess_execution_profile", {
                "trace": trace, "workflow": "WORKFLOW-PROMPT-SYNTHESIS",
                "evidence": LEITURA_VERIFICADA, "structural": {"kind": "conceptual"},
            }),
            ("validate_step_receipt", {"trace": trace, "dispatch_query": True}),
        ])
    replies, _ = _mcp(tmp_path, calls, node_setup=_DISPATCH_BOUNDARY_FIXTURE)
    values = list(map(_tool_result, replies))
    for i, (trace, reason) in enumerate(scenarios.items()):
        assessment, projection = values[2 * i:2 * i + 2]
        if trace != "runtime-update":
            assert assessment["graph_context_error"] == reason, trace
            assert "next_dispatch" not in assessment, trace
        assert projection["trace"] == trace
        assert projection["status"] == "blocked", trace
        assert projection["reasonCode"] == reason, trace
        assert projection["can_invoke"] is False
        assert "next_dispatch" not in projection, trace


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_mcp_dispatch_query_tracks_progress_without_revising_pipeline(tmp_path):
    trace = "query-progression"
    query = {"trace": trace, "dispatch_query": True}

    def finish(number, step_id, mode):
        text = _with_capability(
            _recibo_etapa("done", NOTA_FAST, n=number).replace("@docs-engineer", "@arch-advisor"),
            trace, step_id, mode, number,
        )
        return {"trace": trace, "agent": "@arch-advisor", "handoff_seq": number, "n": number, "text": text}

    first = finish(1, "elicitacao", "requirements")
    second = finish(2, "sintese_prompt", "prompt_synthesis")
    replies, _ = _mcp(tmp_path, [
        ("assess_execution_profile", {
            "trace": trace, "workflow": "WORKFLOW-PROMPT-SYNTHESIS",
            "evidence": LEITURA_VERIFICADA, "structural": {"kind": "conceptual"},
        }),
        ("validate_step_receipt", query),
        ("validate_step_receipt", first),
        ("validate_step_receipt", query),
        ("validate_step_receipt", first),
        ("validate_step_receipt", query),
        ("validate_step_receipt", second),
        ("validate_step_receipt", query),
    ])
    assessment, before, accepted, after, replayed, unchanged, finished, terminal = map(_tool_result, replies)
    assert before["next_dispatch"]["step_id"] == "elicitacao"
    assert accepted["canAdvance"] is True
    assert after["next_dispatch"]["step_id"] == "sintese_prompt"
    assert replayed["replayed"] is True and unchanged == after
    assert finished["canAdvance"] is True
    assert terminal["status"] == "no_pending_stage" and "next_dispatch" not in terminal
    assert {r["pipeline_revision"] for r in (before, after, terminal)} == {assessment["pipeline_revision"]}
    assert all(r["can_invoke"] is False for r in (before, after, terminal))


def test_capability_receipt_rejects_downgrade_and_conflicting_replay(tmp_path):
    trace = "capability-test"
    valid = {
        "receipt_id": "mode-test", "n": 1, "agent": "@arch-advisor", "banner_ref": "arch-advisor",
        "handoff_seq": 1, "artefato": "N/A", "plan_ref": "N/A", "gate_resolucao": "none",
        "verdict_from_agent": "intake", "status": "done", "workflow_trace_id": trace,
        "step_id": "elicitacao", "agent_mode_contract": 1, "agent_mode": "requirements",
        "step_delta": {"mode": "readonly_analysis",
                       "notes_for_next_step": "Perfil: FAST | Risco: LOW | Status: CONFIRMED",
                       "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []}},
    }

    def send(receipt):
        return ("validate_step_receipt", {
            "trace": trace, "agent": "@arch-advisor", "n": 1, "handoff_seq": 1,
            "text": "```yaml\nreceipt: " + json.dumps(receipt) + "\n```",
        })

    legacy = {k: v for k, v in valid.items() if k not in {"agent_mode_contract", "agent_mode"}}
    conformance_cases = [case for case in _receipt_conformance_cases() if case["expected"] != "allowed"]
    invalid_conformance = []
    for case in conformance_cases:
        delta = dict(valid["step_delta"])
        if case.get("omit"):
            delta.pop("plan_conformance")
        else:
            delta["plan_conformance"] = case["input"]
        invalid_conformance.append(send({**valid, "step_delta": delta}))
    mode_cases = json.loads(KERNEL_FIXTURES.read_text(encoding="utf-8"))["receipt_dispatch_mode"]
    invalid_modes = [
        send({**valid, "step_delta": {**valid["step_delta"], "mode": case["mode"]}}) for case in mode_cases
    ]
    replies, _ = _mcp(tmp_path, [
        ("assess_execution_profile", {"trace": trace, "workflow": "WORKFLOW-PROMPT-SYNTHESIS",
                                     "evidence": LEITURA_VERIFICADA,
                                     "structural": {"kind": "conceptual"}}),
        send(legacy), send({**valid, "agent_mode_contract": 0}), send({**valid, "agent_mode_contract": 99}),
        send({**valid, "agent_mode": "solution"}), send({**valid, "workflow_trace_id": "other"}),
        *invalid_conformance, *invalid_modes, send(valid), send(valid), send({**valid, "verdict_from_agent": "different"}),
    ])
    assessment, omitted, downgraded, unknown, wrong, foreign, *tail = map(_tool_result, replies)
    *invalid, accepted, replayed, conflict = tail
    assert [verdict["reasonCode"] for verdict in invalid] == [case["expected"] for case in conformance_cases + mode_cases]
    assert all(verdict["canAdvance"] is False for verdict in invalid)
    assert assessment["next_dispatch"]["agent_mode"] == "requirements"
    assert "requirements-engineering-patterns" in assessment["next_dispatch"]["agent_skills"]["@arch-advisor"]
    assert {out["reasonCode"] for out in (omitted, downgraded, unknown, wrong, foreign)} == {"receipt_mode_mismatch"}
    assert accepted["canAdvance"] is True
    assert replayed["canAdvance"] is True and replayed["replayed"] is True
    assert conflict["reasonCode"] == "receipt_replay_conflict"



def test_capability_trace_has_one_local_projection_and_is_not_reopened(tmp_path: Path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    args = {"trace": "capability-restart", "workflow": "WORKFLOW-TECHNICAL-ANALYSIS",
            "evidence": LEITURA_VERIFICADA, "structural": {"kind": "conceptual"},
            "requested_capability": {"agent": "@code-review", "mode": "performance"}}
    query = {"trace": args["trace"], "dispatch_query": True}
    shared = tmp_path / "shared"
    shared.mkdir()
    ready = Barrier(2, timeout=15)

    def assess_then_query():
        ready.wait()
        replies, _ = _mcp(shared, [
            ("assess_execution_profile", args),
            ("validate_step_receipt", query),
        ])
        return tuple(map(_tool_result, replies))

    with ThreadPoolExecutor(max_workers=2) as workers:
        contenders = [workers.submit(assess_then_query) for _ in range(2)]
        outcomes = [contender.result() for contender in contenders]

    winners = [(assessment, projection) for assessment, projection in outcomes if assessment.get("next_dispatch")]
    losers = [(assessment, projection) for assessment, projection in outcomes if not assessment.get("next_dispatch")]
    assert len(winners) == len(losers) == 1
    dispatch = winners[0][0]["next_dispatch"]
    assert (dispatch["agent"], dispatch["agent_mode"], dispatch["alternativas"]) == (
        "@code-review", "performance", []
    )
    assert winners[0][1]["status"] == "candidate"
    assert winners[0][1]["can_invoke"] is False
    blocked = {"trace": args["trace"], "can_invoke": False, "status": "blocked",
               "reasonCode": "trace_authority_unavailable"}
    assert losers[0][0]["pipeline_error"] == "trace_authority_unavailable"
    assert losers[0][1] == blocked

    restarted, _ = _mcp(shared, [
        ("assess_execution_profile", args),
        ("assess_execution_profile", {"trace": args["trace"], "evidence": args["evidence"]}),
        ("validate_step_receipt", query),
    ])
    assert {_tool_result(reply)["pipeline_error"] for reply in restarted[:2]} == {"trace_authority_unavailable"}
    assert _tool_result(restarted[2]) == blocked

    copied = tmp_path / "copied"
    copied.mkdir()
    shutil.copytree(tmp_path / "shared-audit" / "trace-starts", tmp_path / "copied-audit" / "trace-starts")
    restored, _ = _mcp(copied, [
        ("assess_execution_profile", args),
        ("validate_step_receipt", query),
    ])
    assert _tool_result(restored[0])["pipeline_error"] == "trace_authority_unavailable"
    assert _tool_result(restored[1]) == blocked


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node unavailable")
@pytest.mark.parametrize("lifecycle", [False, True])
def test_mcp_requires_prepared_technical_context_for_the_bound_dispatch(tmp_path, lifecycle):
    import sys

    for folder in ("api", "ui"):
        module = tmp_path / folder
        module.mkdir()
        (module / "pyproject.toml").write_text("[tool.pytest.ini_options]\n", encoding="utf-8")
    registry = tmp_path / "local.yaml"
    registry.write_text(
        "projetos:\n  - id: fixture\n    path_externo: " + json.dumps(str(tmp_path)) + "\n", encoding="utf-8",
    )
    env = os.environ | {
        "DAC_PYTHON": sys.executable, "DAC_PROJECTS_FILE": str(registry),
        "DAC_AUDIT_DIR": str(tmp_path / "audit"),
    }
    with subprocess.Popen(
        [NODE_EXECUTABLE, str(HOOK_SCRIPT.with_name("receipt_mcp.js"))],
        cwd=tmp_path, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8",
    ) as process:
        def call(name, args):
            message = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": name, "arguments": args}}
            process.stdin.write(json.dumps(message) + "\n")
            process.stdin.flush()
            return _tool_result(json.loads(process.stdout.readline()))

        try:
            bound = (call("resolve_target_project", {"id": "fixture"})["project_binding"]
                     if lifecycle else {"trace": "technical-runtime-stage"})
            trace = bound["trace"]
            assessment = call("assess_execution_profile", {
                **bound, **({"lifecycle_version": 1} if lifecycle else {}), "evidence": LEITURA_VERIFICADA,
                "workflow": "WORKFLOW-TECHNICAL-ANALYSIS",
                "structural": {"project": "fixture", "kind": "runtime",
                               "source": "binding", "target_files": ["api/service.py"]},
            })
            if lifecycle and assessment.get("pipeline_error") == "lifecycle_store_unavailable":
                pytest.skip("node:sqlite indisponível")
            attempt = call("validate_step_receipt", {
                "trace": trace, "prepare_step": True, "expected_state_revision": assessment["state_revision"],
            }) if lifecycle else {}
            assert not lifecycle or attempt["status"] == "prepared", attempt
            if lifecycle:
                query = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                    "name": "validate_step_receipt", "arguments": {"trace": trace, "dispatch_query": True},
                }}
                restarted = subprocess.run([NODE_EXECUTABLE, str(HOOK_SCRIPT.with_name("receipt_mcp.js"))],
                    cwd=tmp_path, env=env, input=json.dumps(query) + "\n", capture_output=True,
                    encoding="utf-8", timeout=20, check=True)
                resumed = _tool_result(json.loads(restarted.stdout))
                assert resumed["status"] == "reconciliation_required"
                assert resumed["attempt_state"]["step_attempt_id"] == attempt["step_attempt_id"]
            stage = assessment["next_dispatch"]
            role = stage["agent"]
            mode = stage["agent_mode"]
            rule = stage["technical_context"][role]
            expected = {"trace": trace, "n": stage["n"], "agent": role, "handoff_seq": stage["n"]}
            if lifecycle:
                expected.update(step_attempt_id=attempt["step_attempt_id"], expected_state_revision=attempt["state_revision"])

            def receipt(digest=None, *, sender=call, **changes):
                text = _with_capability(
                    _recibo_etapa("done", NOTA_FAST, n=stage["n"]).replace("@docs-engineer", role),
                    trace, stage["step_id"], mode, stage["n"],
                )
                if digest is not None:
                    text = text.replace("    notes_for_next_step:", f"    technical_context_digest: {digest}\n    notes_for_next_step:")
                return sender("validate_step_receipt", expected | {"text": text} | changes)

            def prepare(phase, **changes):
                args = {"id": "fixture", "role": role.removeprefix("@"), "mode": mode,
                        "phase": phase, "trace": trace, "step_id": stage["step_id"],
                        "module": "api", "load_required": True}
                if lifecycle:
                    args["step_attempt_id"] = attempt["step_attempt_id"]
                return call("resolve_target_project", args | changes)["technical_context"]

            dependencies = {
                case["id"]: case["expected"] for case in
                json.loads(KERNEL_FIXTURES.read_text(encoding="utf-8"))["receipt_dependencies"]
            }
            if not lifecycle:
                candidate = call("validate_step_receipt", {"trace": trace, "dispatch_query": True})
                assert_receipt_template_equivalence(candidate)
                assert candidate["receipt_template"]["step_delta"]["technical_context_digest"] == "<preencher_resultado_da_etapa>"
                missing_context = _with_capability(
                    _recibo_etapa("blocked", NOTA_FAST, n=stage["n"]).replace("@docs-engineer", role),
                    trace, stage["step_id"], mode, stage["n"],
                ).replace("  status: blocked", (
                    "  status: blocked\n  block_reason_code: technical_context_unavailable\n"
                    "  block_reason_detail: Contexto técnico indisponível"
                ))
                negative = call("validate_step_receipt", expected | {"text": missing_context})
                assert negative["reasonCode"] == "receipt_not_done"
                assert negative["block_reason_source"] == "delegate_declared" and not negative["canAdvance"]
            assert receipt()["reasonCode"] == dependencies["technical_context_unobserved"]
            assert prepare(rule["phase"])["reason"] == "technical_phase_prerequisite_missing"
            assert prepare("seguranca", step_id="another-step")["reason"] == "technical_dispatch_mismatch"
            assert prepare("seguranca", role="developer")["reason"] == "technical_dispatch_mismatch"
            assert prepare("seguranca", mode="default")["reason"] == "technical_dispatch_mismatch"
            assert prepare("seguranca", module="ui")["reason"] == "technical_module_mismatch"
            assert prepare("seguranca", module=".")["reason"] == "technical_module_mismatch"
            assert prepare("entrada")["context_status"] == "resolved"
            assert prepare("contexto")["reason"] == "technical_phase_prerequisite_missing"
            assert prepare("seguranca")["context_status"] == "resolved"
            hydration = prepare("contexto")
            assert hydration["context_status"] == "resolved"
            assert any("context-mode" in row["path"] for row in hydration["required_skill_artifacts"])
            primary = prepare(rule["phase"])
            assert primary["context_status"] == "resolved"
            digest = primary["technical_context_digest"]
            assert receipt()["reasonCode"] == dependencies["technical_context_digest_missing"]
            assert receipt("1" * 64)["reasonCode"] == dependencies["technical_context_digest_divergent"]
            assert receipt(digest)["reasonCode"] == "technical_phase_required"
            result_delivery = prepare("resultado")
            assert result_delivery["context_status"] == "resolved"
            if lifecycle:
                assert result_delivery["delivery_status"] == "prepared"
                assert result_delivery["step_attempt_id"] == attempt["step_attempt_id"]
                assert result_delivery["state_revision"] > attempt["state_revision"]
                assert prepare("resultado")["state_revision"] == result_delivery["state_revision"]
                (tmp_path / "api" / "uv.lock").write_text("version = 1\n", encoding="utf-8")
                assert receipt(digest)["reasonCode"] == "technical_dependencies_changed"
                assert prepare("resultado")["reason"] == "technical_phase_prerequisite_missing"
                assert prepare("entrada")["context_status"] == "resolved"
                assert prepare("seguranca")["context_status"] == "resolved"
                assert prepare("contexto")["context_status"] == "resolved"
                refreshed = prepare(rule["phase"])
                assert refreshed["state_revision"] > result_delivery["state_revision"]
                assert refreshed["technical_context_digest"] != digest
                assert prepare("resultado")["context_status"] == "resolved"
                assert receipt(digest)["reasonCode"] == "technical_delivery_mismatch"
                digest = refreshed["technical_context_digest"]
                lockfile = tmp_path / "api" / "uv.lock"
                assert lockfile.is_file()
                assert receipt(digest, expected_state_revision=1)["reasonCode"] == "state_revision_mismatch"
                assert receipt(digest, step_attempt_id="another-attempt")["reasonCode"] == "state_revision_mismatch"

                def after_restart(name, args):
                    payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                               "params": {"name": name, "arguments": args}}
                    outcome = subprocess.run(
                        [NODE_EXECUTABLE, str(HOOK_SCRIPT.with_name("receipt_mcp.js"))], cwd=tmp_path, env=env,
                        input=json.dumps(payload) + "\n", capture_output=True, encoding="utf-8",
                        timeout=25, check=True,
                    )
                    return _tool_result(json.loads(outcome.stdout))

                assert receipt(digest, sender=after_restart)["canAdvance"] is True
                assert lockfile.read_text(encoding="utf-8") == "version = 1\n"
            else:
                assert receipt(digest)["canAdvance"] is True
            assert receipt(digest)["replayed"] is True

            generic_trace = "generic-documentary-stage"
            generic = call("assess_execution_profile", {
                "trace": generic_trace, "evidence": LEITURA_VERIFICADA,
                "workflow": "WORKFLOW-TECHNICAL-ANALYSIS",
                "structural": {"project": "fixture", "kind": "documentary", "target_files": ["README.md"]},
            })["next_dispatch"]
            assert "technical_context" not in generic
            generic_note = _with_capability(
                _recibo_etapa("done", NOTA_FAST, n=generic["n"]).replace("@docs-engineer", generic["agent"]),
                generic_trace, generic["step_id"], generic["agent_mode"], generic["n"],
            )
            assert call("validate_step_receipt", {
                "trace": generic_trace, "n": generic["n"], "agent": generic["agent"],
                "handoff_seq": generic["n"], "text": generic_note,
            })["canAdvance"] is True
        finally:
            process.stdin.close()
            process.wait(timeout=12)


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node unavailable")
def test_mcp_project_binding_survives_omitted_structural_scope_and_isolates_sessions(tmp_path: Path) -> None:
    import sys

    registry = tmp_path / "projects.yaml"
    registry.write_text(PROJETOS_LOCAIS, encoding="utf-8")
    env = os.environ | {"DAC_PYTHON": sys.executable, "DAC_PROJECTS_FILE": str(registry),
                        "DAC_AUDIT_DIR": str(tmp_path / "audit")}
    command = [NODE_EXECUTABLE, str(HOOK_SCRIPT.with_name("receipt_mcp.js"))]
    request = {"workflow": "WORKFLOW-BUG-FIX", "evidence": {
        "mutates": True, "scope_verified": True, "high_confidence": True, "impacts": [],
    }}

    def call(process, tool, args):
        message = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": tool, "arguments": args}}
        process.stdin.write(json.dumps(message) + "\n")
        process.stdin.flush()
        return _tool_result(json.loads(process.stdout.readline()))

    with subprocess.Popen(command, cwd=tmp_path, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True, encoding="utf-8") as first, subprocess.Popen(
        command, cwd=tmp_path, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8",
    ) as second:
        try:
            app = call(first, "resolve_target_project", {"id": "app-a"})["project_binding"]
            gov = call(first, "resolve_target_project", {"id": "gov"})["project_binding"]
            assess = "assess_execution_profile"
            assert call(first, assess, request)["pipeline_error"] == "structural_scope_required"
            unidentified = call(first, assess, {
                "workflow": "WORKFLOW-BUG-FIX", "evidence": LEITURA_VERIFICADA,
                "structural": {"kind": "unknown"},
            })
            assert unidentified["structural_decision"]["project_authority"] == "unavailable"
            assert unidentified["next_dispatch"]["step_id"] == "triagem_rca"
            unknown_trace = unidentified["trace"]
            raw = _recibo_etapa("done", NOTA_FAST).replace("docs-engineer", "debugger")
            receipt = _with_capability(raw, unknown_trace, "triagem_rca", "triage")
            assert call(first, "validate_step_receipt", {
                "trace": unknown_trace, "n": 1, "agent": "@debugger", "handoff_seq": 1, "text": receipt,
            })["canAdvance"]
            assert call(first, "validate_step_receipt", {
                "trace": unknown_trace, "dispatch_query": True,
            })["reasonCode"] == "structural_reassessment_required"
            assert call(first, assess, request | {
                "trace": app["trace"], "structural": {"kind": "unknown"},
            })["pipeline_error"] == "project_binding_invalid"
            assert call(second, assess, request | app)["pipeline_error"] == "project_binding_invalid"
            assert call(first, assess, request | app | {
                "project_binding": gov["project_binding"],
            })["pipeline_error"] == "project_binding_invalid"
            assert call(first, assess, request | app | {
                "structural": {"project": "gov"},
            })["pipeline_error"] == "structural_project_changed"

            app_route = call(first, assess, request | app)
            gov_route = call(first, assess, request | gov | {
                "structural": {"kind": "runtime", "symbols": ["loadConfig"]},
            })
            for route, project, mode in (
                (app_route, "app-a", "architecture_analysis"), (gov_route, "gov", "context_grounding"),
            ):
                assert (route["execution_profile"], route["risk_level"], route["assessment_status"]) == (
                    "STANDARD", "MODERATE", "CONFIRMED",
                )
                assert "BOUNDED_MUTATION" in route["reason_codes"]
                assert route["target_project"] == project
                stage = route["pipeline"]["etapas"][0]
                assert route["next_dispatch"]["step_id"] == "graph_grounding"
                assert stage["agent_mode"] == stage["graph_requirement"]["mode"] == mode
                assert stage["graph_requirement"]["project"] == project
            assert call(first, assess, request | app)["pipeline_error"] == "project_binding_invalid"
            runtime = call(first, assess, request | {"trace": app["trace"], "structural": {
                "kind": "runtime", "non_code_basis": "environment_only",
            }})
            assert runtime["next_dispatch"]["step_id"] == "graph_grounding"
            assert runtime["structural_decision"]["scope_reason"] == "non_code_scope_unverified"
            assert runtime["structural_decision"]["project_authority"] == "host_binding"
            route = call(first, assess, request | {"trace": app["trace"]})
            assert route["target_project"] == "app-a"
            registry.write_text(PROJETOS_LOCAIS.replace("Front A", "Changed"), encoding="utf-8")
            assert call(first, assess, request | {"trace": app["trace"]})["pipeline_error"] == "project_binding_changed"
            assert call(first, assess, request | {"trace": gov["trace"]})["target_project"] == "gov"
        finally:
            first.stdin.close()
            second.stdin.close()
            first.wait(timeout=12)
            second.wait(timeout=12)


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível no ambiente")
def test_mcp_roundtrip_receipt_yaml_e_dicas_de_formato(mcp_session) -> None:
    trace = "wf-roundtrip-yaml"
    assess = {
        "trace": trace,
        "workflow": "WORKFLOW-PROMPT-SYNTHESIS",
        "evidence": LEITURA_VERIFICADA,
        "structural": {"kind": "conceptual"},
    }
    query = {"trace": trace, "dispatch_query": True}
    assessment = mcp_session("assess_execution_profile", assess)
    candidate = mcp_session("validate_step_receipt", query)
    assert candidate["status"] == "candidate", candidate
    assert_receipt_template_equivalence(candidate)
    tpl = candidate["receipt_template"]
    assert tpl["step_delta"]["mode"] == "readonly_analysis"
    assert tpl["step_delta"]["plan_conformance"] == {"within_allowed_files": True, "out_of_scope_files": []}
    assert tpl["step_delta"]["notes_for_next_step"].startswith(assessment["profile_note"])
    yaml_block = candidate["receipt_yaml"]
    assert yaml_block.startswith("```yaml\nreceipt:\n")
    assert "  step_delta:\n" in yaml_block
    assert "    notes_for_next_step:" in yaml_block

    filled = (
        yaml_block
        .replace("<id_emitido_pelo_delegado>", "rcpt-rt-1")
        .replace("<valor_exato_do_banner_do_delegado>", "Agente Ativo: arch-advisor")
        .replace("<veredito_real_do_delegado>", "Requisitos mapeados")
        .replace("<done | failed | blocked>", "done")
        .replace("<observações do delegado>", "concluído")
    )
    json_payload = '{"workflow_trace_id":"wf-roundtrip-yaml","status":"completed","secret_marker":"nao-ecoar"}'
    flat_notes = filled.replace("    notes_for_next_step:", "  notes_for_next_step:")
    nbsp_notes = filled.replace(f"{assessment['profile_note']} concluído", f"{assessment['profile_note']}\u00a0concluído")
    dup_yaml = filled.replace("  status: \"done\"", "  status: \"done\"\n  status: \"done\"")

    step_req = {
        "trace": trace,
        "n": candidate["next_dispatch"]["n"],
        "agent": candidate["next_dispatch"]["agent"],
        "handoff_seq": candidate["next_dispatch"]["handoff_seq"],
    }
    def send(text):
        return mcp_session("validate_step_receipt", step_req | {"text": text})

    r_json, r_dup, r_flat, r_nbsp = map(send, (json_payload, dup_yaml, flat_notes, nbsp_notes))
    assert mcp_session("validate_step_receipt", query) == candidate
    r_ok = send(filled)
    replay = send(filled)
    conflict = send(filled.replace("Requisitos mapeados", "Resultado divergente"))
    r_next = mcp_session("validate_step_receipt", query)
    assert replay["replayed"] is True
    assert conflict["reasonCode"] == "receipt_replay_conflict"
    assert r_json["canAdvance"] is False and r_json["reasonCode"] == "receipt_required"
    assert "hint" in r_json and "YAML" in r_json["hint"]
    assert "secret_marker" not in r_json["hint"]

    assert r_dup["canAdvance"] is False and r_dup["reasonCode"] == "receipt_invalid"
    assert "hint" in r_dup and "receipt:" in r_dup["hint"]

    assert r_flat["canAdvance"] is False and r_flat["reasonCode"] == "receipt_profile_mismatch"
    assert "receipt.step_delta.notes_for_next_step" in r_flat["hint"]

    assert r_nbsp["canAdvance"] is False and r_nbsp["reasonCode"] == "receipt_profile_mismatch"

    assert r_ok["canAdvance"] is True and r_ok["tracking_status"] == "done" and r_ok["reasonCode"] == "allowed"
    assert not r_ok.get("replayed")
    assert r_next["status"] == "no_pending_stage" or r_next["next_dispatch"]["n"] > candidate["next_dispatch"]["n"]



@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_dispatch_selects_authorized_recipient_and_preserves_reserved_identity(tmp_path, mcp_session):
    import yaml

    assessment = mcp_session("assess_execution_profile", {
        "workflow": "WORKFLOW-TECHNICAL-ANALYSIS", "evidence": LEITURA_VERIFICADA,
        "structural": {"kind": "conceptual"}, "lifecycle_version": 1, "prepare_first": True,
    })
    if assessment.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    assert assessment["advance_status"] == "candidate"
    assert "step_attempt_id" not in assessment
    trace = assessment["trace"]
    query = {"trace": trace, "dispatch_query": True, "expected_pipeline_revision": assessment["pipeline_revision"]}
    primary = mcp_session("validate_step_receipt", query)
    alternate = mcp_session("validate_step_receipt", query | {"requested_agent": "@code-review"})
    rejected = mcp_session("validate_step_receipt", query | {"requested_agent": "@developer"})
    assert mcp_session("validate_step_receipt", query) == primary
    assert rejected["reasonCode"] == "dispatch_agent_not_authorized"
    assert alternate["state_revision"] == primary["state_revision"]
    assert alternate["next_dispatch"]["agent_mode"] == primary["next_dispatch"]["agent_modes"]["@code-review"]
    assert alternate["next_dispatch"]["agent_skills"]["@code-review"]
    assert alternate["receipt_template"]["agent"] == "@code-review"
    parsed = yaml.safe_load(alternate["receipt_yaml"].split("\n", 1)[1].rsplit("\n", 1)[0])
    assert parsed["receipt"] == alternate["receipt_template"]

    prepared = mcp_session("validate_step_receipt", {
        "trace": trace, "prepare_step": True, "requested_agent": "@code-review",
        "expected_state_revision": alternate["state_revision"],
    })
    step = prepared["next_dispatch"]
    assert step["agent"] == "@code-review"
    diagnostic = mcp_session("validate_step_receipt", query | {"requested_agent": "@arch-advisor"})
    assert diagnostic["status"] == "reconciliation_required"
    assert diagnostic["attempt_state"]["step_attempt_id"] == prepared["step_attempt_id"]
    assert not {"receipt_yaml", "dispatch_id", "next_dispatch"} & diagnostic.keys()

    def completion(agent):
        receipt = prepared["receipt_template"] | {
            "agent": agent, "receipt_id": "alt-1", "banner_ref": agent,
            "agent_mode": step["agent_modes"][agent], "status": "done", "verdict_from_agent": "reviewed",
        }
        receipt["step_delta"] = dict(receipt["step_delta"], notes_for_next_step=assessment["profile_note"])
        return {
            "trace": trace, "agent": agent, "n": step["n"], "handoff_seq": step["handoff_seq"],
            "step_attempt_id": prepared["step_attempt_id"], "expected_state_revision": prepared["state_revision"],
            "text": "```yaml\nreceipt: " + json.dumps(receipt) + "\n```",
        }

    (wrong,), _ = _mcp(tmp_path, [("validate_step_receipt", completion("@arch-advisor"))])
    assert _tool_result(wrong)["reasonCode"] == "receipt_dispatch_mismatch"
    (right,), _ = _mcp(tmp_path, [("validate_step_receipt", completion("@code-review"))])
    assert _tool_result(right)["canAdvance"] is True


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_distinct_alternative_selections_compete_for_one_lifecycle_reservation(tmp_path, mcp_session):
    from concurrent.futures import ThreadPoolExecutor

    first = mcp_session("assess_execution_profile", {
        "workflow": "WORKFLOW-TECHNICAL-ANALYSIS", "evidence": LEITURA_VERIFICADA,
        "structural": {"kind": "conceptual"}, "lifecycle_version": 1, "prepare_first": True,
    })
    if first.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    args = {"trace": first["trace"], "prepare_step": True, "expected_state_revision": first["state_revision"]}

    def reserve(agent):
        replies, _ = _mcp(tmp_path, [("validate_step_receipt", args | {"requested_agent": agent})])
        return _tool_result(replies[0])

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(reserve, ("@arch-advisor", "@code-review")))
    accepted, = [value for value in outcomes if value["status"] == "prepared"]
    rejected, = [value for value in outcomes if value["status"] == "blocked"]
    assert rejected["reasonCode"] == "state_revision_mismatch"
    assert_receipt_template_equivalence(accepted)
    diagnostic = mcp_session("validate_step_receipt", {"trace": first["trace"], "dispatch_query": True})
    assert diagnostic["state_revision"] == first["state_revision"] + 1
    assert diagnostic["attempt_state"]["step_attempt_id"] == accepted["step_attempt_id"]
    assert "receipt_template" not in diagnostic


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_stop_preserves_legacy_and_structured_receipts(tmp_path):
    checks = r"""
const { validateReceiptPayload } = require(process.argv[1]);
const input = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const result = input.map((receipt) => validateReceiptPayload({ receipt, cwd: process.cwd(), gitChangedFiles: [] }));
process.stdout.write(JSON.stringify(result.map((item) => item.valid)));
"""
    base = {"receipt_id": "r-1", "n": 1, "handoff_seq": 1, "agent": "@docs-engineer",
            "banner_ref": "docs-engineer", "artefato": "N/A", "plan_ref": "N/A",
            "gate_resolucao": "none", "verdict_from_agent": "interrompido", "status": "failed"}
    entries = [
        base,
        base | {"block_reason_code": "artefato_nao_gravado", "block_reason_detail": "arquivo ausente"},
        base | {"block_reason_code": "artefato_nao_gravado", "block_reason_detail": ""},
        base | {"block_reason_code": []},
        base | {"block_reason_detail": "sem código"},
        base | {"status": "done", "block_reason_code": "alvo_divergente", "block_reason_detail": "inválido",
                "step_delta": {"mode": "readonly_analysis", "notes_for_next_step": "concluído",
                               "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []}}},
    ]
    result = subprocess.run([NODE_EXECUTABLE, "-e", checks, str(HOOK_SCRIPT)], cwd=tmp_path,
                            input=json.dumps(entries), encoding="utf-8", capture_output=True,
                            timeout=15, check=True)
    assert json.loads(result.stdout) == [True, True, False, False, False, False]


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_receipt_block_reason_policy_preserves_suspension_and_provenance(mcp_session):
    assessment = mcp_session("assess_execution_profile", {
        "workflow": "WORKFLOW-PROMPT-SYNTHESIS", "evidence": LEITURA_VERIFICADA,
        "structural": {"kind": "conceptual"}, "lifecycle_version": 1, "prepare_first": True,
    })
    if assessment.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    step = assessment["next_dispatch"]
    query = {"trace": assessment["trace"], "dispatch_query": True}
    request = {"trace": assessment["trace"], "agent": step["agent"], "n": step["n"],
               "handoff_seq": step["handoff_seq"], "expected_state_revision": assessment["state_revision"],
               "step_attempt_id": assessment["step_attempt_id"]}
    raw = assessment["receipt_template"] | {
        "receipt_id": "negative-1", "banner_ref": step["agent"], "status": "blocked",
        "verdict_from_agent": "stopped", "block_reason_detail": "Entrada não corresponde ao alvo",
    }
    raw["step_delta"] = dict(raw["step_delta"], notes_for_next_step=assessment["profile_note"])

    def send(code):
        receipt = raw | {"block_reason_code": code}
        return mcp_session("validate_step_receipt", request | {
            "text": "```yaml\nreceipt: " + json.dumps(receipt, ensure_ascii=False) + "\n```",
        })

    original = mcp_session("validate_step_receipt", query)
    for code in ("nao_reconhecido", "plan_drift_detected"):
        assert send(code)["reasonCode"] == "receipt_invalid"
        assert mcp_session("validate_step_receipt", query) == original
    result = send("alvo_divergente")
    assert result["reasonCode"] == "receipt_not_done"
    assert result["tracking_status"] == "blocked" and result["canAdvance"] is False
    assert result["block_reason_source"] == "delegate_declared"
    assert result["block_reason_code"] == "alvo_divergente"
    assert mcp_session("validate_step_receipt", query)["attempt_state"]["status"] == "suspended"
    history = send("alvo_divergente")
    assert history["replayed"] is True and history["canAdvance"] is False
    assert not {"receipt_yaml", "step_attempt_id", "next_dispatch"} & history.keys()


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_receipt_done_rejects_applicable_placeholders_and_invalid_values(mcp_session):
    assessment = mcp_session("assess_execution_profile", {
        "trace": "placeholder-contract", "workflow": "WORKFLOW-PROMPT-SYNTHESIS",
        "evidence": LEITURA_VERIFICADA, "structural": {"kind": "conceptual"},
    })
    query = {"trace": assessment["trace"], "dispatch_query": True}
    before = mcp_session("validate_step_receipt", query)
    step = before["next_dispatch"]
    valid = before["receipt_template"] | {"receipt_id": "real-id", "banner_ref": step["agent"],
                                          "status": "done", "verdict_from_agent": "confirmed"}
    valid["step_delta"] = dict(valid["step_delta"], notes_for_next_step=assessment["profile_note"])

    def submit(receipt):
        return mcp_session("validate_step_receipt", {
            "trace": assessment["trace"], "agent": step["agent"], "n": step["n"], "handoff_seq": step["handoff_seq"],
            "text": "```yaml\nreceipt: " + json.dumps(receipt) + "\n```",
        })

    deltas = [
        {key: value for key, value in valid["step_delta"].items() if key != "plan_conformance"},
        dict(valid["step_delta"], plan_conformance=None),
        dict(valid["step_delta"], files_created=["<preencher_resultado_da_etapa>"]),
        dict(valid["step_delta"], files_modified=["none"]),
    ]
    for receipt in [before["receipt_template"] | {"status": "done"},
                    *[valid | {"receipt_id": value} for value in (None, "", 17, "N/A", "none")],
                    valid | {"plan_ref": "none"}, valid | {"gate_resolucao": "N/A"},
                    valid | {"step_delta": None},
                    {field: value for field, value in valid.items() if field != "step_delta"},
                    *[valid | {"step_delta": delta} for delta in deltas]]:
        verdict = submit(receipt)
        assert verdict["reasonCode"] == "receipt_invalid", verdict
        assert mcp_session("validate_step_receipt", query) == before
    assert submit(valid)["canAdvance"] is True


def assert_receipt_template_equivalence(envelope):
    import yaml

    assert yaml.safe_load(envelope["receipt_yaml"].split("\n", 1)[1].rsplit("\n", 1)[0])["receipt"] == envelope["receipt_template"]


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js indisponível")
def test_exported_core_preserves_structured_and_legacy_receipt_contract(tmp_path):
    import yaml
    from tools.export_bundle import export_bundle

    bundle = tmp_path / "copilot-core"
    export_bundle(stack="core", target="copilot", output_dir=bundle)
    assert list(bundle.rglob("dispatch-envelope-schema.yaml"))
    receipt_schema, = bundle.rglob("receipt-step-delta-schema.yaml")
    schema_fields = yaml.safe_load(receipt_schema.read_text(encoding="utf-8"))["schema"]["receipt"]
    assert schema_fields["block_reason_code"]["required"] is False
    assert schema_fields["block_reason_detail"]["required"] is False
    with _mcp_stdio(bundle, bundle / "tools/hooks/receipt_mcp.js") as call:
        initial = call("assess_execution_profile", {
            "workflow": "WORKFLOW-TECHNICAL-ANALYSIS", "evidence": LEITURA_VERIFICADA,
            "structural": {"kind": "conceptual"},
        })
        args = {"trace": initial["trace"], "dispatch_query": True, "requested_agent": "@code-review"}
        env = call("validate_step_receipt", args)
        assert_receipt_template_equivalence(env)
        raw = env["receipt_template"] | {"receipt_id": "bundle-r1", "banner_ref": "code-review",
                                         "status": "done", "verdict_from_agent": "resultado válido"}
        raw["step_delta"] = raw["step_delta"] | {"notes_for_next_step": initial["profile_note"]}

        def send(receipt):
            return call("validate_step_receipt", {
                "trace": initial["trace"], "n": raw["n"], "agent": raw["agent"], "handoff_seq": raw["handoff_seq"],
                "text": "```yaml\nreceipt: " + json.dumps(receipt, ensure_ascii=False) + "\n```",
            })

        extra = {"block_reason_code": "alvo_divergente", "block_reason_detail": "Escopo divergente"}
        assert send(raw | extra)["reasonCode"] == "receipt_invalid"
        assert send(raw | {"status": "blocked", "block_reason_code": []})["reasonCode"] == "receipt_invalid"
        assert send(raw | {"status": "blocked", "block_reason_code": "alvo_divergente"})["reasonCode"] == "receipt_invalid"
        blocked = send(raw | {"status": "blocked"} | extra)
        assert blocked["reasonCode"] == "receipt_not_done" and blocked["block_reason_code"] == "alvo_divergente"
        assert not blocked["canAdvance"]
        assert call("validate_step_receipt", args) == env
        assert send(raw)["canAdvance"]


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js indisponível")
@pytest.mark.parametrize("workflow,lifecycle", [
    ("WORKFLOW-GOVERNANCE-MAINTENANCE", False),
    ("WORKFLOW-GOVERNANCE-MAINTENANCE", True),
    ("WORKFLOW-BUG-FIX", False),
])
def test_receipt_template_plan_and_canonical_mutation_progression(tmp_path, workflow, lifecycle):
    import yaml

    workspace = tmp_path / "workspace"
    subprocess.run(["git", "clone", "--quiet", "--shared", str(REPO_ROOT), str(workspace)],
                   capture_output=True, timeout=90, check=True)
    for name in ("receipt_mcp.js", "validate_step_receipt.js"):
        shutil.copyfile(REPO_ROOT / "tools/hooks" / name, workspace / "tools/hooks" / name)
    # In Bug Fix, the host must confirm that the documentation-only scope is legitimate.
    # Inject that host signal into the real Python compiler; all receipt checks run unchanged.
    host_verified_scope = r"""
const child = require('node:child_process');
const spawn = child.spawnSync;
child.spawnSync = (exe, args, options) => {
  if (args.at(-1).endsWith('graph_policy.py')) {
    const input = JSON.parse(options.input);
    if (!input.action && input.workflow === 'WORKFLOW-BUG-FIX') {
      return spawn(exe, ['-B', '-c', `
import json, sys
from pathlib import Path
root = Path.cwd()
sys.path.insert(0, str(root / 'tools/headless-governance-runner/src'))
from governance_runner.routing.graph_policy import compile_for_root
request = json.load(sys.stdin)
result = compile_for_root(root, request['workflow'], request['profile'], request['impacts'], request['scope'],
    workflow_trace_id=request['workflow_trace_id'], verified_non_code_basis='documentation_only')
print(json.dumps(result))
`], options);
    }
  }
  return spawn(exe, args, options);
};
require(process.argv[1]);
"""
    with _mcp_stdio(workspace, workspace / "tools/hooks/receipt_mcp.js",
                    node_setup=host_verified_scope if workflow == "WORKFLOW-BUG-FIX" else None) as call:
        def step(**args):
            return call("validate_step_receipt", {"trace": assessment["trace"], **args})

        assessment = call("assess_execution_profile", {
            "workflow": workflow, "evidence": LEITURA_VERIFICADA | {"mutates": True},
            "structural": {"kind": "documentary", **(
                {"non_code_basis": "documentation_only"} if workflow == "WORKFLOW-BUG-FIX" else {})},
            **({"lifecycle_version": 1, "prepare_first": True} if lifecycle else {}),
        })
        if lifecycle and assessment.get("pipeline_error") == "lifecycle_store_unavailable":
            pytest.skip("node:sqlite indisponível")
        assert assessment.get("pipeline_error") is None, assessment
        trace = assessment["trace"]
        note = assessment["profile_note"]

        def current():
            return step(dispatch_query=True, expected_pipeline_revision=assessment["pipeline_revision"])

        def submit(envelope, receipt):
            return step(n=receipt["n"], agent=receipt["agent"], handoff_seq=receipt["handoff_seq"],
                        text="```yaml\nreceipt: " + json.dumps(receipt) + "\n```",
                        **({"step_attempt_id": envelope["step_attempt_id"],
                            "expected_state_revision": envelope["state_revision"]} if lifecycle else {}))

        def done(envelope):
            result = envelope["receipt_template"] | {
                "receipt_id": "stage-" + envelope["next_dispatch"]["step_id"], "banner_ref": "especialista",
                "status": "done", "verdict_from_agent": "resultado verificado",
            }
            result["step_delta"] = result["step_delta"] | {"notes_for_next_step": note}
            return result

        def blocked(envelope, code, *, notes=None):
            receipt = done(envelope) | {"status": "blocked", "block_reason_code": code,
                                        "block_reason_detail": "Motivo verificado pelo especialista"}
            if notes:
                receipt["step_delta"]["notes_for_next_step"] = note + " " + notes
            return submit(envelope, receipt)

        first = assessment if lifecycle else current()
        assert_receipt_template_equivalence(first)
        assert first["receipt_template"]["plan_ref"] == "N/A"
        assert blocked(first, "conformidade_reprovada_retorno_execucao")["reasonCode"] == "receipt_invalid"
        assert blocked(first, "technical_context_unavailable")["reasonCode"] == "receipt_invalid"
        assert blocked(first, "artefato_nao_gravado")["reasonCode"] == "receipt_invalid"
        diagnostic = current()
        assert diagnostic["status"] == ("reconciliation_required" if lifecycle else "candidate")
        last = submit(first, done(first))
        assert last["canAdvance"] is True, last

        if lifecycle:
            candidate = current()
            if candidate["status"] == "reconciliation_required":
                # The successful completion may prepare a read-only successor immediately.
                materialize = last
            else:
                materialize = step(prepare_step=True, expected_state_revision=candidate["state_revision"])
        else:
            materialize = current()
        assert_receipt_template_equivalence(materialize)
        assert materialize["next_dispatch"]["agent"] == "@docs-engineer"
        assert materialize["receipt_template"]["plan_ref"] == "<preencher_resultado_da_etapa>"
        stage = materialize["next_dispatch"]
        plan_type = next(item for item in assessment["pipeline"]["etapas"]
                         if item["step_id"] == stage["step_id"])["output_scope"]["plan_types"][0]
        plan_ref = f"docs/plans/{plan_type}/20261205-020202-governance-receipt-fixture.md"
        author = "@arch-advisor"
        metadata = {
            "status": "DRAFT", "approved": False, "author": author, "plan_type": plan_type,
            "workflow_id": workflow, "workflow_trace_id": trace, "session_id": "receipt-fixture",
            "parent_plan_ref": "N/A — plano raiz", "critic_rubric_gaps": [],
            "allowed_files": ["tools/result.py", "tests/test_result.py"],
            "critic_findings_summary": {"rounds": 0, "blockers": 0, "majors": 0, "minors": 0,
                                        "nits": 0, "last_verdict": None, "author_ref": author},
        }
        (workspace / plan_ref).write_text("---\n" + yaml.safe_dump(metadata, allow_unicode=True) + "---\n", encoding="utf-8")
        good_plan = done(materialize) | {"artefato": plan_ref, "plan_ref": plan_ref}
        good_plan["step_delta"] |= {
            "files_created": [{"path": plan_ref, "purpose": "Materializar plano DRAFT"}],
            "materialized_plan_ref": plan_ref,
            "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []},
        }
        if not lifecycle:
            negative = blocked(materialize, "artefato_nao_gravado")
            assert negative["reasonCode"] == "receipt_not_done" and not negative["canAdvance"]
        for field in ("artefato", "plan_ref"):
            assert submit(materialize, good_plan | {field: "N/A"})["reasonCode"] == "receipt_invalid"
        last = submit(materialize, good_plan)
        assert last["canAdvance"] is True, last

        review = last if lifecycle and last.get("step_attempt_id") else current()
        if lifecycle and not review.get("step_attempt_id"):
            review = step(prepare_step=True, expected_state_revision=review["state_revision"])
        assert_receipt_template_equivalence(review)
        assert review["next_dispatch"]["agent"] == "@plan-critic"
        assert review["receipt_template"]["plan_ref"] == plan_ref
        before = current()
        assert submit(review, done(review) | {"plan_ref": "none"})["reasonCode"] == "receipt_invalid"
        different_plan = plan_ref.replace("governance-receipt-fixture", "outro-plano")
        assert submit(review, done(review) | {"plan_ref": different_plan})["reasonCode"] == "receipt_invalid"
        assert current() == before
        if not lifecycle:
            for code in ("PREFLIGHT_REQUIRED", "pre_condicao_plano", "aguarda_confirmacao"):
                negative = blocked(review, code)
                assert negative["reasonCode"] == "receipt_not_done"
                assert negative["block_reason_code"] == code
                assert negative["block_reason_source"] == "delegate_declared"
            assert blocked(review, "PREFLIGHT_REQUIRED", notes="alvo_divergente: outro alvo")["reasonCode"] == "receipt_invalid"
            assert current() == before
        last = submit(review, done(review))
        assert last["canAdvance"] is True, last
        if lifecycle:
            assert last["advance_status"] == "candidate" and "step_attempt_id" not in last
            assert_receipt_template_equivalence(last)
            assessment = call("assess_execution_profile", {
                "trace": trace, "workflow": workflow, "evidence": LEITURA_VERIFICADA | {"mutates": True},
                "structural": {"kind": "documentary", "plan_ref": plan_ref}, "locked": True,
                "expected_state_revision": last["state_revision"],
            })
            assert assessment.get("pipeline_error") is None and assessment["locked"], assessment
            mutation = step(prepare_step=True, expected_state_revision=assessment["state_revision"])
        else:
            mutation = current()
        assert_receipt_template_equivalence(mutation)
        assert mutation["next_dispatch"]["mutates"] is True
        assert mutation["receipt_template"]["plan_ref"] == plan_ref
        receipt = done(mutation) | {"artefato": "tools/result.py", "gate_resolucao": "approved"}
        receipt["step_delta"] |= {
            "files_modified": [{"path": "tools/result.py", "summary": "Corrigir execução"}],
            "files_created": [{"path": "tests/test_result.py", "purpose": "Provar regressão"}],
            "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []},
        }
        for field in ("artefato", "plan_ref", "gate_resolucao"):
            assert submit(mutation, receipt | {field: "none"})["reasonCode"] == "receipt_invalid"
        for field, value in [
            ("files_modified", [{"summary": "Sem caminho"}]), ("files_created", [{"path": "../escape", "purpose": "Inválido"}]),
            ("files_modified", [{"path": "ok.py", "summary": ""}]), ("files_created", [{"path": "ok.py", "purpose": "none"}]),
            ("files_modified", [{"path": "ok.py", "summary": "<preencher_resultado_da_etapa>"}]),
            ("files_modified", None), ("files_created", {"path": "ok.py"}), ("files_created", [27]),
        ]:
            assert submit(mutation, receipt | {"step_delta": receipt["step_delta"] | {field: value}})["reasonCode"] == "receipt_invalid"
        last = submit(mutation, receipt)
        assert last["canAdvance"] is True, last

        if workflow == "WORKFLOW-BUG-FIX":
            mutation = current()
            assert mutation["next_dispatch"]["agent"] == "@developer"
            for code in ("pre_condicao_plano", "plan_drift_detected"):
                diagnostic = blocked(mutation, code)
                assert diagnostic["reasonCode"] == "receipt_not_done"
                assert diagnostic["block_reason_source"] == "delegate_declared"
            repair = done(mutation) | {"artefato": "tools/result.py"}
            repair["step_delta"] |= {"files_modified": ["tools/result.py"], "files_created": [],
                                       "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []}}
            assert submit(mutation, repair)["canAdvance"] is True
            assert submit(current(), done(current()))["canAdvance"] is True

        if not lifecycle:
            final = current()
            assert final["next_dispatch"]["agent"] in ("@code-review", "@agent-auditor")
            assert final["receipt_template"]["plan_ref"] == plan_ref
            diagnostic = blocked(final, "conformidade_reprovada_retorno_execucao")
            assert diagnostic["reasonCode"] == "receipt_not_done"
            assert diagnostic["block_reason_code"] == "conformidade_reprovada_retorno_execucao"
            assert submit(final, done(final))["canAdvance"] is True
        else:
            candidate = current()
            final = last if candidate["status"] == "reconciliation_required" else step(
                prepare_step=True, expected_state_revision=candidate["state_revision"],
            )
            assert final["next_dispatch"]["agent"] == "@agent-auditor"
            assert final["receipt_template"]["plan_ref"] == plan_ref
            assert submit(final, done(final))["canAdvance"] is True

        terminal = current()
        assert terminal["status"] == "no_pending_stage", terminal
        assert terminal["can_invoke"] is False


def _canonical_stages_only(*ids, preceding_scope_verified=False):
    # Isolate the original stage(s) in the canonical mold. Compilation, gates and receipt validation are real.
    node_setup = r"""
const child = require('node:child_process');
const spawn = child.spawnSync;
const ids = __STAGES__;
const precedingScopeVerified = __PRECEDING_SCOPE_VERIFIED__;
child.spawnSync = (exe, args, options) => {
  if (args.at(-1).endsWith('graph_policy.py')) {
    const req = JSON.parse(options.input);
    const workflow = req.templates?.workflows?.[req.workflow];
    if (workflow) {
      workflow.stages = workflow.stages.filter((stage) => ids.includes(stage.nome));
      if (workflow.stages.length !== ids.length) throw new Error('missing canonical stage');
      const result = spawn(exe, args, { ...options, input: JSON.stringify(req) });
      if (!precedingScopeVerified || result.status !== 0) return result;
      // The earlier graph/scope stages are not part of this receipt fixture.
      // Model their confirmation at the compiler boundary, not in receipt validation.
      const compiled = JSON.parse(result.stdout);
      for (const stage of (compiled.compiled || compiled).pipeline?.etapas || []) {
        delete stage.requires_scope_reassessment;
      }
      return { ...result, stdout: JSON.stringify(compiled) };
    }
  }
  return spawn(exe, args, options);
};
require(process.argv[1]);
"""
    return node_setup.replace("__STAGES__", json.dumps(ids)).replace(
        "__PRECEDING_SCOPE_VERIFIED__", json.dumps(preceding_scope_verified),
    )


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js indisponível")
@pytest.mark.parametrize("lifecycle", [False, True])
@pytest.mark.parametrize("workflow,stage_id,reason", [
    ("WORKFLOW-FEATURE-DEVELOPMENT", "testes_red", "test_last"),
    ("WORKFLOW-FEATURE-DEVELOPMENT", "testes_pos_implementacao", "tdd_ja_coberto"),
    ("WORKFLOW-REFACTORING", "characterization_tests", "cobertura_existente_suficiente"),
    ("WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION", "adaptacao_breaking_changes", "compilacao_sem_quebra"),
    ("WORKFLOW-FRAMEWORK-MIGRATION", "testes_caracterizacao", "cobertura_existente_suficiente"),
    ("WORKFLOW-RELEASE-READINESS", "documentacao_release", "documentacao_atualizada"),
    ("WORKFLOW-FEATURE-DEVELOPMENT", "implementacao", None),
])
def test_conditional_stage_without_new_artifact_uses_canonical_condition(tmp_path, monkeypatch, lifecycle, workflow, stage_id, reason):
    stages = ["testes_red", stage_id] if stage_id == "testes_pos_implementacao" else [stage_id]
    plan_ref = "docs/plans/implementation/20261205-020200-no-op-test.md"
    scope = {"kind": "documentary", "plan_ref": plan_ref}
    if stage_id == "testes_red":
        (tmp_path / "package.json").write_text('{"dependencies":{"react":"^18.0.0"}}', encoding="utf-8")
        registry = tmp_path / "project-registry.yaml"
        registry.write_text(
            "projetos:\n  - id: fixture\n    stack: react\n    path_externo: " + json.dumps(str(tmp_path)) + "\n",
            encoding="utf-8",
        )
        monkeypatch.setenv("DAC_PROJECTS_FILE", str(registry))
        scope.update(project="fixture", source="binding")

    setup = _canonical_stages_only(*stages, preceding_scope_verified=True)
    if stage_id == "testes_red":
        # Exercise the real resolver/manifest with its larger context-phase
        # budget in this fixture. The production default budget is unchanged.
        setup = setup.replace("  if (args.at(-1).endsWith('graph_policy.py')) {", r"""
  if (args[2]?.endsWith('stack_context.py')) {
    const runner = `
import runpy, sys
script, *rest = sys.argv[1:]
sys.argv = [script, *rest]
main = runpy.run_path(script)["main"]
main.__globals__["MAX_REQUIRED_BYTES"] = main.__globals__["MAX_MODE_BYTES"]
raise SystemExit(main())
`;
    return spawn(exe, ['-I', '-B', '-c', runner, ...args.slice(2)], options);
  }
  if (args.at(-1).endsWith('graph_policy.py')) {""")
    with _mcp_stdio(tmp_path, node_setup=setup) as call:
        evidence = LEITURA_VERIFICADA | {"mutates": True}
        assess = {"workflow": workflow, "evidence": evidence, "structural": scope}
        negotiated = {"lifecycle_version": 1} if lifecycle else {}
        if lifecycle and stage_id == "testes_red":
            binding = call("resolve_target_project", {"id": "fixture"})["project_binding"]
            negotiated.update(trace=binding["trace"], project_binding=binding["project_binding"])
        first = call("assess_execution_profile", assess | negotiated)
        if first.get("pipeline_error") == "lifecycle_store_unavailable":
            pytest.skip("node:sqlite indisponível")
        assert first.get("pipeline_error") is None, first
        trace = first["trace"]

        def step(**args):
            return call("validate_step_receipt", {"trace": trace, **args})

        if lifecycle:
            refused = step(prepare_step=True, expected_state_revision=first["state_revision"])
            assert refused["reasonCode"] == "workflow_gate_required"
        locked = call("assess_execution_profile", assess | {"trace": trace, "locked": True}
                      | ({"expected_state_revision": first["state_revision"]} if lifecycle else {}))
        assert locked["locked"], locked

        def dispatch():
            candidate = step(dispatch_query=True)
            if lifecycle:
                return step(prepare_step=True, expected_state_revision=candidate["state_revision"])
            return candidate

        def done(env):
            key = env["next_dispatch"]["step_id"]
            entry = env["receipt_template"] | {
                "receipt_id": "condition-" + key, "banner_ref": "especialista", "status": "done",
                "verdict_from_agent": "Condicao avaliada",
                "gate_resolucao": "approved" if env["next_dispatch"]["gate"] == "human_explicit" else "none",
            }
            entry["step_delta"] = {
                "mode": "mutation", "files_modified": [], "files_created": [],
                "notes_for_next_step": locked["profile_note"],
                "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []},
            }
            return entry

        def submit(env, receipt):
            return step(n=receipt["n"], agent=receipt["agent"], handoff_seq=receipt["handoff_seq"],
                        text="```yaml\nreceipt: " + json.dumps(receipt) + "\n```",
                        **({"step_attempt_id": env["step_attempt_id"],
                            "expected_state_revision": env["state_revision"]} if lifecycle else {}))

        if len(stages) == 2:
            red = dispatch()
            receipt = done(red) | {"artefato": "tests/test_payment.py"}
            receipt["step_delta"]["files_created"] = [{"path": "tests/test_payment.py", "purpose": "Teste RED"}]
            accepted = submit(red, receipt)
            assert accepted["canAdvance"] is True, accepted

        candidate = dispatch()
        assert candidate.get("next_dispatch", {}).get("step_id") == stage_id, candidate
        assert_receipt_template_equivalence(candidate)
        assert candidate["receipt_template"]["artefato"] == "<preencher_resultado_da_etapa>"
        raw = done(candidate) | {"artefato": "N/A"}
        no_op = raw["step_delta"] | {"condition_not_applicable": reason or "test_last",
                                    "verification_command_output": "Verificação do módulo: condição não satisfeita"}
        assert submit(candidate, raw)["reasonCode"] == "receipt_invalid"
        assert submit(candidate, raw | {"step_delta": no_op | {"condition_not_applicable": True}})["reasonCode"] == "receipt_invalid"
        assert submit(candidate, raw | {"step_delta": no_op | {"verification_command_output": ""}})["reasonCode"] == "receipt_invalid"
        assert submit(candidate, raw | {"step_delta": no_op | {"files_modified": ["src/payment.py"]}})["reasonCode"] == "receipt_invalid"
        assert submit(candidate, raw | {"step_delta": no_op, "plan_ref": "N/A"})["reasonCode"] == "receipt_invalid"
        if candidate["next_dispatch"]["gate"] == "human_explicit":
            assert submit(candidate, raw | {"gate_resolucao": "none", "step_delta": no_op})["reasonCode"] == "receipt_invalid"
        if stage_id == "testes_red":
            # A delegate's result alone cannot establish the module's test order.
            unknown_order = submit(candidate, raw | {"step_delta": no_op})
            assert unknown_order["reasonCode"] == "receipt_invalid"
            delivery = call("resolve_target_project", {
                "id": "fixture", "module": ".", "role": "test-engineer",
                "mode": candidate["next_dispatch"]["agent_mode"], "phase": "autoria",
                "trace": trace, "step_id": stage_id, "load_required": True,
                **({"step_attempt_id": candidate["step_attempt_id"]} if lifecycle else {}),
            })
            technical = delivery["technical_context"]
            assert technical["context_status"] == "resolved" and technical["test_order"] == "test-last", technical
        result = submit(candidate, raw | {"step_delta": no_op})
        if reason is None:
            assert result["reasonCode"] == "receipt_invalid" and not result["canAdvance"]
        else:
            assert ("condition_not_applicable: " + reason) in candidate["receipt_yaml"]
            assert result["canAdvance"] is True, result
            assert result["condition_evidence_source"] == "delegate_declared"
            assert step(dispatch_query=True)["status"] == "no_pending_stage"



@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js indisponível")
def test_graph_first_optional_template_accepts_authorized_skip(tmp_path):
    with _mcp_stdio(tmp_path, node_setup=_canonical_stages_only("structural_impact_gate")) as call:
        assessment = call("assess_execution_profile", {
            "workflow": "WORKFLOW-RELEASE-READINESS", "evidence": LEITURA_VERIFICADA,
            "structural": {"kind": "local", "baseline": "a" * 40},
        })
        trace = assessment["trace"]
        lookup = {"trace": trace, "dispatch_query": True}
        candidate = call("validate_step_receipt", lookup)
        assert candidate["status"] == "candidate", candidate
        assert assessment["pipeline"]["etapas"][0]["graph_requirement"]["level"] == "optional"
        assert_receipt_template_equivalence(candidate)
        assert "graph_skip_reason" in candidate["receipt_yaml"]
        receipt = candidate["receipt_template"] | {
            "receipt_id": "optional-proof", "banner_ref": "codegraph-engine",
            "status": "done", "verdict_from_agent": "Comparação opcional indisponível",
        }
        delta = receipt["step_delta"] | {"notes_for_next_step": assessment["profile_note"]}
        assert not {"graph_evidence_ref", "graph_evidence", "graph_skip_reason"} & delta.keys()

        def send(evidence_fields):
            text = "```yaml\nreceipt: " + json.dumps(receipt | {"step_delta": delta | evidence_fields}) + "\n```"
            return call("validate_step_receipt", {
                "trace": trace, "n": receipt["n"], "agent": receipt["agent"],
                "handoff_seq": receipt["handoff_seq"], "text": text,
            })

        assert send({"graph_skip_reason": "improvisado"})["reasonCode"] == "graph_evidence_required"
        assert send({"graph_skip_reason": "graph_unavailable", "graph_evidence": {"mode": "structural_delta"}})[
            "reasonCode"] == "graph_evidence_invalid"
        assert call("validate_step_receipt", lookup) == candidate
        accepted = send({"graph_skip_reason": "graph_unavailable"})
        assert accepted["canAdvance"] is True, accepted
        assert call("validate_step_receipt", lookup)["status"] == "no_pending_stage"


def test_graph_first_kernel_accepts_ordered_multiple_evidence(monkeypatch):
    monkeypatch.syspath_prepend(str(REPO_ROOT / "tools/headless-governance-runner/src"))
    from governance_runner.routing.graph_policy import validate_step

    modes = ["architecture_analysis", "cross_repo"]
    requirement = {"level": "required", "project": "core", "mode": modes[0], "modes": modes}
    stage = {"step_id": "mapping", "nome": "mapping", "n": 1, "agent": "@codegraph-engine",
             "gate": "none", "graph_requirement": requirement}
    pipeline = {"etapas": [stage], "workflow_trace_id": "wf-multi"}
    claims = [{"mode": mode, "project": "core"} for mode in modes]
    observed = []

    def verify(root, claim, expected):
        observed.append(expected["mode"])
        return "allowed" if claim["mode"] == expected["mode"] and claim["project"] == expected["project"] else "graph_evidence_scope_mismatch"

    def submit(entries):
        delta = {"mode": "readonly_analysis", "graph_evidence": entries,
                 "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []}}
        return validate_step(REPO_ROOT, pipeline, {}, 1, "@codegraph-engine", delta, verify=verify, completed={})

    verdict = submit(claims)
    assert verdict["reasonCode"] == "allowed" and verdict["claim"] == claims
    assert observed == modes
    assert submit(claims[::-1])["reasonCode"] == "graph_evidence_scope_mismatch"
    assert submit(claims[:1])["reasonCode"] == "graph_evidence_required"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_lifecycle_negotiation():
    expected = {"evidence": LEITURA_VERIFICADA, "workflow": "WORKFLOW-PROMPT-SYNTHESIS",
                "structural": {"kind": "conceptual"}}
    with tempfile.TemporaryDirectory() as directory:
        cwd = Path(directory)
        replies, _ = _mcp(cwd, [
            ("assess_execution_profile", expected | {"lifecycle_version": 999}),
            ("assess_execution_profile", expected),
        ])
    rejected, legacy = map(_tool_result, replies)
    assert rejected["pipeline_error"] == "lifecycle_version_mismatch"
    assert "lifecycle_version" not in legacy and legacy["next_dispatch"]


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_lifecycle_restart_preserves_completion_without_stale_next_dispatch(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    supported = subprocess.run(
        [NODE_EXECUTABLE, "-e", "require('node:sqlite')"], capture_output=True,
        timeout=10,
    ).returncode == 0
    args = {"evidence": LEITURA_VERIFICADA, "workflow": "WORKFLOW-PROMPT-SYNTHESIS",
            "structural": {"kind": "conceptual"}, "lifecycle_version": 1}
    replies, _ = _mcp(tmp_path, [("assess_execution_profile", args)])
    assessment = _tool_result(replies[0])
    if not supported:
        assert assessment["pipeline_error"] == "lifecycle_store_unavailable"
        return
    assert assessment["lifecycle_version"] == 1
    assert assessment["state_revision"] == 1
    trace = assessment["trace"]

    def one(name, arguments):
        replies, _ = _mcp(tmp_path, [(name, arguments)])
        return _tool_result(replies[0])

    query = {"trace": trace, "dispatch_query": True,
             "expected_pipeline_revision": assessment["pipeline_revision"]}
    assert one("validate_step_receipt", query)["receipt_yaml"] == assessment["receipt_yaml"]
    prepare = {"trace": trace, "prepare_step": True, "expected_state_revision": 1}
    with ThreadPoolExecutor(max_workers=2) as pool:
        reservations = list(pool.map(lambda _: one("validate_step_receipt", prepare), range(2)))
    first = next(v for v in reservations if v.get("status") == "prepared")
    assert [v.get("reasonCode") for v in reservations].count("state_revision_mismatch") == 1
    assert first["state_revision"] == 2

    def receipt_from(dispatch):
        step = dispatch["next_dispatch"]
        n = step["n"]
        text = _with_capability(
            _recibo_etapa("done", NOTA_FAST, n=n).replace("@docs-engineer", "@arch-advisor"),
            trace, step["step_id"], step["agent_mode"], n,
        )
        return {"trace": trace, "agent": "@arch-advisor", "handoff_seq": n, "n": n, "text": text}

    raw = receipt_from(first)
    assert one("validate_step_receipt", raw)["reasonCode"] == "step_attempt_required"
    first_completion = raw | {
        "step_attempt_id": first["step_attempt_id"], "expected_state_revision": first["state_revision"],
    }
    accepted = one("validate_step_receipt", first_completion)
    assert accepted["canAdvance"] is True and accepted["tracking_status"] == "done"
    next_revision = accepted["state_revision"]
    replay = one("validate_step_receipt", first_completion)
    assert replay["replayed"] and replay["completion_state_revision"] == next_revision

    second = accepted if accepted.get("step_attempt_id") else one("validate_step_receipt", {
        "trace": trace, "prepare_step": True, "expected_state_revision": next_revision,
    })
    second_completion = receipt_from(second) | {
        "step_attempt_id": second["step_attempt_id"], "expected_state_revision": second["state_revision"],
    }
    assert one("validate_step_receipt", second_completion)["canAdvance"]
    replay = one("validate_step_receipt", first_completion)
    assert replay["replayed"] and replay["tracking_status"] == "done"
    assert replay["completion_state_revision"] == next_revision
    assert replay["canAdvance"] is False and "next_dispatch" not in replay
    assert one("validate_step_receipt", query)["status"] == "no_pending_stage"
    assert one("assess_execution_profile", args | {"trace": trace, "lifecycle_version": 2})[
        "pipeline_error"] == "lifecycle_version_mismatch"

@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_lifecycle_state_corruption_blocks_dispatch(tmp_path):
    import sqlite3

    args = {"workflow": "WORKFLOW-PROMPT-SYNTHESIS", "evidence": LEITURA_VERIFICADA,
            "structural": {"kind": "conceptual"}, "lifecycle_version": 1}
    replies, _ = _mcp(tmp_path, [("assess_execution_profile", args)])
    assessment = _tool_result(replies[0])
    if assessment.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    trace = assessment["trace"]
    state = tmp_path.parent / f"{tmp_path.name}-audit" / "governance-receipt" / "state.sqlite3"
    with sqlite3.connect(state) as connection:
        connection.execute("UPDATE workflow_step_state SET digest = 'invalid' WHERE trace = ?", (trace,))
    replies, _ = _mcp(tmp_path, [("validate_step_receipt", {
        "trace": trace, "prepare_step": True, "expected_state_revision": 1,
    })])
    assert replies[0]["error"]["code"] == -32603

@pytest.fixture
def receipt_lifecycle(tmp_path):
    if not NODE_AVAILABLE:
        pytest.skip("Node.js indisponível")
    if subprocess.run([NODE_EXECUTABLE, "-e", "require('node:sqlite')"],
                      capture_output=True, timeout=15).returncode:
        pytest.skip("node:sqlite indisponível")

    assessment_args = {
        "workflow": "WORKFLOW-PROMPT-SYNTHESIS", "evidence": LEITURA_VERIFICADA,
        "structural": {"kind": "conceptual"}, "lifecycle_version": 1,
    }

    def call(tool, args):
        replies, _ = _mcp(tmp_path, [(tool, args)])
        return _tool_result(replies[0])

    assessment = call("assess_execution_profile", assessment_args)
    assert assessment["lifecycle_version"] == 1
    trace = assessment["trace"]

    def step(**args):
        return call("validate_step_receipt", {"trace": trace, **args})

    def prepare(revision):
        return step(prepare_step=True, expected_state_revision=revision)

    def complete(envelope, *, status="done", notes=None, drift=False, revision=None):
        next_dispatch = envelope["next_dispatch"]
        n = next_dispatch["n"]
        text = _recibo_etapa(status, notes or NOTA_FAST, n=n).replace("@docs-engineer", "@arch-advisor")
        if drift:
            assert "within_allowed_files: true" in text
            text = text.replace("within_allowed_files: true", "within_allowed_files: false")
        text = _with_capability(text, trace, next_dispatch["step_id"], next_dispatch["agent_mode"], n)
        return step(n=n, agent="@arch-advisor", handoff_seq=n, text=text,
                    step_attempt_id=envelope["step_attempt_id"],
                    expected_state_revision=revision if revision is not None else envelope["state_revision"])

    def replan(revision):
        return call("assess_execution_profile", assessment_args | {
            "trace": trace, "expected_state_revision": revision,
        })

    return step, prepare, complete, replan


def test_lifecycle_drift_replan_preserves_completed_steps_and_uses_cas(receipt_lifecycle):
    from concurrent.futures import ThreadPoolExecutor

    step, prepare, complete, replan = receipt_lifecycle
    first = prepare(1)
    done = complete(first)
    second = done if done.get("step_attempt_id") else prepare(done["state_revision"])
    drift = complete(second, drift=True)
    assert drift["reasonCode"] == "plan_drift_detected"
    assert drift["replan_required"]
    assert prepare(drift["state_revision"])["reasonCode"] == "structural_replan_required"
    with ThreadPoolExecutor(max_workers=2) as pool:
        decisions = list(pool.map(replan, [drift["state_revision"]] * 2))
    accepted = next(r for r in decisions if r.get("pipeline"))
    assert sum(bool(r.get("pipeline")) for r in decisions) == 1
    assert accepted["next_dispatch"]["n"] == second["next_dispatch"]["n"]
    assert step(dispatch_query=True)["pipeline_revision"] == accepted["pipeline_revision"]
    assert complete(first)["replayed"]


def test_lifecycle_restart_holds_blocked_attempt_until_reconciled(receipt_lifecycle):
    step, prepare, complete, replan = receipt_lifecycle
    first = prepare(1)
    blocked = complete(first, status="blocked", notes=NOTA_FAST + " aguarda_confirmacao")
    assert blocked["advance_status"] == "reconciliation_required"
    query = step(dispatch_query=True)
    assert query["status"] == "reconciliation_required" and "next_dispatch" not in query
    assert replan(blocked["state_revision"])["pipeline_error"] == "step_attempt_active"
    assert prepare(blocked["state_revision"])["reasonCode"] == "step_attempt_active"
    held = step(reconcile_step="suspend", expected_state_revision=blocked["state_revision"],
                step_attempt_id=first["step_attempt_id"])
    assert held["state_revision"] == blocked["state_revision"]
    closed = step(reconcile_step="confirmed_not_run", confirmation_ref="human-confirmation-1",
                  expected_state_revision=held["state_revision"], step_attempt_id=first["step_attempt_id"])
    assert closed["status"] == "reconciled" and closed["attempt_state"] is None
    assert prepare(closed["state_revision"])["step_attempt_id"] != first["step_attempt_id"]


def test_lifecycle_failed_readonly_attempt_can_retry_but_historical_replay_never_dispatches(receipt_lifecycle):
    step, prepare, complete, _ = receipt_lifecycle
    first = prepare(1)
    failure = complete(first, status="failed", notes=NOTA_FAST + " artefato_nao_gravado")
    assert failure["tracking_status"] == "failed" and "next_dispatch" not in failure
    retry = prepare(failure["state_revision"])
    assert retry["step_attempt_id"] != first["step_attempt_id"]
    done = complete(retry)
    replay = complete(retry)
    assert replay["replayed"] and not replay["canAdvance"]
    assert not {"next_dispatch", "receipt_template", "receipt_yaml", "dispatch_id", "step_attempt_id"} & replay.keys()
    if done.get("step_attempt_id"):
        assert replay["attempt_state"]["step_attempt_id"] == done["step_attempt_id"]
        assert step(dispatch_query=True)["status"] == "reconciliation_required"

@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_lifecycle_uses_same_public_tools_without_sqlite(tmp_path):
    setup = """
      const Module = require('node:module'); const previous = Module._load;
      Module._load = function (name, ...rest) {
        if (name === 'node:sqlite') throw new Error('no sqlite');
        return previous.call(this, name, ...rest);
      };
      require(process.argv[1]);
    """
    args = {"workflow": "WORKFLOW-PROMPT-SYNTHESIS", "evidence": LEITURA_VERIFICADA,
            "structural": {"kind": "conceptual"}}
    replies, _ = _mcp(tmp_path, [
        ("assess_execution_profile", args | {"lifecycle_version": 1}),
        ("assess_execution_profile", args),
    ], node_setup=setup)
    disabled, legacy = map(_tool_result, replies)
    assert disabled["pipeline_error"] == "lifecycle_store_unavailable"
    assert legacy["pipeline"] and "lifecycle_version" not in legacy


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_lifecycle_capacity_preserves_active_state_and_expired_trace_stays_closed(tmp_path):
    import sqlite3

    args = {"workflow": "WORKFLOW-PROMPT-SYNTHESIS", "evidence": LEITURA_VERIFICADA,
            "structural": {"kind": "conceptual"}, "lifecycle_version": 1}
    replies, _ = _mcp(tmp_path, [("assess_execution_profile", args)])
    first = _tool_result(replies[0])
    if first.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    database = tmp_path.parent / f"{tmp_path.name}-audit" / "governance-receipt" / "state.sqlite3"
    with sqlite3.connect(database) as connection:
        connection.executemany("INSERT INTO workflow_step_state VALUES (?,1,'{}','',NULL)",
                               [(f"bench-{i}",) for i in range(1023)])
    replies, _ = _mcp(tmp_path, [("assess_execution_profile", args)])
    assert _tool_result(replies[0])["pipeline_error"] == "trace_state_limit"
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT count(*) FROM workflow_step_state").fetchone()[0] == 1024
        connection.execute("UPDATE workflow_step_state SET finished_at=1 WHERE trace=?", (first["trace"],))
    replies, _ = _mcp(tmp_path, [
        ("assess_execution_profile", args),
        ("assess_execution_profile", args | {"trace": first["trace"]}),
    ])
    fresh, expired = map(_tool_result, replies)
    assert fresh["pipeline"]
    assert not expired.get("pipeline") and expired["pipeline_error"] == "lifecycle_version_mismatch"

@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_initial_handoff_and_complete_omit_intermediate_preparation(tmp_path):
    args = {"workflow": "WORKFLOW-PROMPT-SYNTHESIS", "evidence": LEITURA_VERIFICADA,
            "structural": {"kind": "conceptual"}, "lifecycle_version": 1, "prepare_first": True}

    def call(name, args):
        replies, _ = _mcp(tmp_path, [(name, args)])
        return _tool_result(replies[0])

    first = call("assess_execution_profile", args)
    if first.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    assert first["advance_status"] == "prepared" and first["receipt_yaml"]
    assert_receipt_template_equivalence(first)
    trace = first["trace"]

    def submit(envelope):
        step = envelope["next_dispatch"]
        n = step["n"]
        text = _with_capability(
            _recibo_etapa("done", NOTA_FAST, n=n).replace("@docs-engineer", step["agent"]),
            trace, step["step_id"], step["agent_mode"], n,
        )
        return call("validate_step_receipt", {"trace": trace, "n": n, "handoff_seq": n,
                    "agent": step["agent"], "text": text, "step_attempt_id": envelope["step_attempt_id"],
                    "expected_state_revision": envelope["state_revision"]})

    next_envelope = submit(first)
    assert next_envelope["canAdvance"] and next_envelope["receipt_yaml"]
    assert_receipt_template_equivalence(next_envelope)
    assert next_envelope["next_dispatch"]["n"] == 2
    assert next_envelope["step_attempt_id"] != first["step_attempt_id"]
    assert submit(next_envelope)["canAdvance"]

@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_lifecycle_rejects_write_above_per_trace_budget(tmp_path):
    import hashlib
    import sqlite3

    args = {"workflow": "WORKFLOW-PROMPT-SYNTHESIS", "evidence": LEITURA_VERIFICADA,
            "structural": {"kind": "conceptual"}, "lifecycle_version": 1}
    replies, _ = _mcp(tmp_path, [("assess_execution_profile", args)])
    assessment = _tool_result(replies[0])
    if assessment.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    trace = assessment["trace"]
    database = tmp_path.parent / f"{tmp_path.name}-audit" / "governance-receipt" / "state.sqlite3"
    with sqlite3.connect(database) as connection:
        snapshot, = connection.execute("SELECT snapshot FROM workflow_step_state WHERE trace=?", (trace,)).fetchone()
        value = json.loads(snapshot)
        value["history"]["fixture"] = {"result": {"padding": "x" * (256 * 1024)}}
        encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        connection.execute("UPDATE workflow_step_state SET snapshot=?, digest=? WHERE trace=?",
                           (encoded, hashlib.sha256(encoded.encode("utf8")).hexdigest(), trace))
    replies, _ = _mcp(tmp_path, [("validate_step_receipt", {
        "trace": trace, "prepare_step": True, "expected_state_revision": 1,
    })])
    assert _tool_result(replies[0])["reasonCode"] == "trace_state_limit"
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT revision FROM workflow_step_state WHERE trace=?", (trace,)).fetchone() == (1,)

@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_fast_mutative_profile_is_rechecked_before_initial_reservation(tmp_path):
    evidence = {**LEITURA_VERIFICADA, "mutates": True, "light_eligible": True}
    args = {"workflow": "WORKFLOW-BUG-FIX", "lifecycle_version": 1,
            "structural": {"kind": "unknown"}, "prepare_first": True, "evidence": evidence}

    def call(tool, payload):
        replies, _ = _mcp(tmp_path, [(tool, payload)])
        return _tool_result(replies[0])

    first = call("assess_execution_profile", args)
    if first.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    assert first["execution_profile"] == "FAST"
    assert first["next_dispatch"]["mutates"] is False
    assert first["profile_recheck_required"] and "step_attempt_id" not in first
    trace = first["trace"]
    prepare = {"trace": trace, "prepare_step": True, "expected_state_revision": first["state_revision"]}
    assert call("validate_step_receipt", prepare)["reasonCode"] == "fast_profile_recheck_required"
    recheck = {**args, "trace": trace, "prepare_first": False,
               "expected_state_revision": first["state_revision"]}
    promoted = call("assess_execution_profile", {
        **recheck, "evidence": {**evidence, "impacts": ["SECURITY"]},
    })
    assert promoted["execution_profile"] == "STRICT"
    assert "profile_recheck_required" not in promoted
    attempt = call("validate_step_receipt", {**prepare, "expected_state_revision": promoted["state_revision"]})
    assert attempt["status"] == "prepared"
    recheck["expected_state_revision"] = attempt["state_revision"]
    assert call("assess_execution_profile", recheck)["pipeline_error"] == "step_attempt_active"

    second = call("assess_execution_profile", args)
    same = call("assess_execution_profile", {
        **recheck, "trace": second["trace"], "expected_state_revision": second["state_revision"],
    })
    assert same["execution_profile"] == "FAST" and "profile_recheck_required" not in same
    assert call("validate_step_receipt", {**prepare, "trace": second["trace"],
                "expected_state_revision": same["state_revision"]})["status"] == "prepared"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
@pytest.mark.parametrize(("evidence", "profile"), [
    (LEITURA_VERIFICADA, "FAST"),
    ({**LEITURA_VERIFICADA, "mutates": True}, "STANDARD"),
    ({**LEITURA_VERIFICADA, "mutates": True, "impacts": ["SECURITY"]}, "STRICT"),
])
def test_profile_without_pending_recheck_can_prepare_readonly_step(tmp_path, evidence, profile):
    replies, _ = _mcp(tmp_path, [("assess_execution_profile", {
        "workflow": "WORKFLOW-BUG-FIX" if evidence["mutates"] else "WORKFLOW-PROMPT-SYNTHESIS",
        "lifecycle_version": 1, "prepare_first": True, "evidence": evidence,
        "structural": {"kind": "unknown" if evidence["mutates"] else "conceptual"},
    })])
    result = _tool_result(replies[0])
    if result.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    assert result["execution_profile"] == profile
    assert result["next_dispatch"]["mutates"] is False
    assert result["advance_status"] == "prepared" and result["step_attempt_id"]
    assert "profile_recheck_required" not in result


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_legacy_marker_never_opens_v1_database_after_restart_or_eviction(tmp_path):
    import hashlib

    args = {"workflow": "WORKFLOW-PROMPT-SYNTHESIS", "evidence": LEITURA_VERIFICADA,
            "structural": {"kind": "conceptual"}}
    replies, _ = _mcp(tmp_path, [("assess_execution_profile", args)])
    trace = _tool_result(replies[0])["trace"]
    audit = tmp_path.parent / f"{tmp_path.name}-audit"
    marker = audit / "trace-starts" / hashlib.sha256(trace.encode()).hexdigest()
    assert marker.is_file() and not marker.with_suffix(".v1").exists()
    database = audit / "governance-receipt" / "state.sqlite3"
    database.parent.mkdir()
    database.write_text("not a SQLite database")
    setup = """
      const Module = require('node:module'); const load = Module._load;
      Module._load = function(name, ...args) {
        if (name === 'node:sqlite') throw new Error('legacy path opened SQLite');
        return load.call(this, name, ...args);
      };
      require(process.argv[1]);
    """
    calls = [("validate_step_receipt", {"trace": trace, "dispatch_query": True})]
    # More traces than the per-process cache with no graph dispatch subprocesses.
    calls.extend(("assess_execution_profile", {"trace": f"advisory-{index}", "evidence": LEITURA_VERIFICADA})
                 for index in range(256))
    # Use real SQLite absence on restart and the same lookup path as an evicted trace;
    # the eviction itself is covered below using an in-process classifier stub.
    replies, _ = _mcp(tmp_path, calls[:1] + [("assess_execution_profile", {**args, "trace": trace})],
                      node_setup=setup)
    query, reopen = map(_tool_result, replies)
    assert query["reasonCode"] == "trace_authority_unavailable"
    assert reopen["pipeline_error"] == "trace_authority_unavailable"
    stub = setup.replace("require(process.argv[1]);", """
      const cp = require('node:child_process'); const spawn = cp.spawnSync;
      cp.spawnSync = (command, args, options) => {
        const input = JSON.parse(options.input || '{}');
        if (input.evidence && args.some(v => v.endsWith('execution_profile.py'))) {
          return {status: 0, stdout: JSON.stringify({execution_profile: 'FAST', risk_level: 'LOW',
            assessment_status: 'CONFIRMED', reason_codes: [], requested_profile: null,
            policy_version: 'test', confirmed_floor: null})};
        }
        return spawn(command, args, options);
      };
      require(process.argv[1]);
    """)
    replies, _ = _mcp(tmp_path, [("assess_execution_profile", {**args, "trace": "eviction-legacy"}),
                                 *calls[1:], ("validate_step_receipt", {
                                     "trace": "eviction-legacy", "dispatch_query": True,
                                 })], node_setup=stub)
    assert _tool_result(replies[0])["pipeline"]
    assert _tool_result(replies[-1])["reasonCode"] == "trace_authority_unavailable"

@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
@pytest.mark.parametrize("unexpected_file", [False, True])
def test_approved_dependency_manifest_and_lockfile_changes_remain_on_disk(tmp_path, unexpected_file):
    repo = _init_temp_git_repo(tmp_path)
    plan = "docs/plans/implementation/20261120-020000-feature-demo.md"
    with (repo / plan).open(encoding="utf-8") as stream:
        body = stream.read()
    (repo / plan).write_text(body.replace('  - "src/dto/*"', '  - "package.json"\n  - "package-lock.json"'),
                             encoding="utf-8")
    manifest = repo / "package.json"
    lockfile = repo / "package-lock.json"
    manifest.write_text('{"name":"fixture","dependencies":{"sample":"1.0.0"}}', encoding="utf-8")
    lockfile.write_text('{"name":"fixture","lockfileVersion":3,"packages":{"":{"dependencies":{"sample":"1.0.0"}}}}',
                        encoding="utf-8")
    subprocess.run(["git", "add", "--", plan, manifest.name, lockfile.name], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "pin approved dependency scope"], cwd=repo, check=True)

    for path in (manifest, lockfile):
        path.write_text(path.read_text(encoding="utf-8").replace("1.0.0", "1.1.0"), encoding="utf-8")
    if unexpected_file:
        (repo / "src/service/OutroService.java").write_text("class OutroService { int outside; }", encoding="utf-8")
    verification = subprocess.run([NODE_EXECUTABLE, "-e",
        'const fs = require("node:fs"); const dep = p => JSON.parse(fs.readFileSync(p));'
        'if (dep("package.json").dependencies.sample !== dep("package-lock.json").packages[""].dependencies.sample)'
        'process.exit(1);'], cwd=repo, check=True)

    message = f"""Agente Ativo: developer
```yaml
receipt:
  receipt_id: dependency-change-1
  n: 1
  agent: "@developer"
  banner_ref: developer
  handoff_seq: 1
  artefato: package-lock.json
  plan_ref: {plan}
  gate_resolucao: none
  verdict_from_agent: IMPLEMENTED
  status: done
  step_delta:
    mode: mutation
    task_id: T-01
    target_files: [package.json, package-lock.json]
    verification_command_output: "dependency and lock match -> EXIT {verification.returncode}"
    files_modified:
      - path: package.json
        summary: Atualiza a dependência aprovada
      - path: package-lock.json
        summary: Atualiza a versão travada
    files_created: []
    exports_and_signatures: []
    plan_conformance:
      within_allowed_files: true
      out_of_scope_files: []
    overflow_ref: N/A
    notes_for_next_step: Validar a atualização
```
"""
    code, result = _run_hook(repo, {"cwd": str(repo), "workflow_trace_id": "fixture-dependencies",
                                    "last_assistant_message": message})
    if unexpected_file:
        assert code == 2 and result["decision"] == "block"
        assert "PLAN_DRIFT" in result["reason"]
    else:
        assert code == 0 and result["decision"] == "approve"
    assert json.loads(manifest.read_text(encoding="utf-8"))["dependencies"]["sample"] == "1.1.0"
    assert json.loads(lockfile.read_text(encoding="utf-8"))["packages"][""]["dependencies"]["sample"] == "1.1.0"


def test_lifecycle_rollback_compatible_snapshot_retains_cas_and_completed_history(receipt_lifecycle, tmp_path):
    from contextlib import closing
    import sqlite3

    step, prepare, complete, _ = receipt_lifecycle
    first = prepare(1)
    completed = complete(first)
    next_attempt = completed["step_attempt_id"]
    database = tmp_path.parent / f"{tmp_path.name}-audit" / "governance-receipt" / "state.sqlite3"
    backup = tmp_path / "snapshot.sqlite3"
    with closing(sqlite3.connect(database)) as source, closing(sqlite3.connect(backup)) as target:
        source.backup(target)
    with closing(sqlite3.connect(backup)) as source, closing(sqlite3.connect(database)) as target:
        source.backup(target)

    restored = step(dispatch_query=True)
    assert restored["state_revision"] == completed["state_revision"]
    assert restored["attempt_state"]["step_attempt_id"] == next_attempt
    assert restored["status"] == "reconciliation_required" and "next_dispatch" not in restored
    assert prepare(first["state_revision"])["reasonCode"] == "state_revision_mismatch"
    replay = complete(first)
    assert replay["replayed"] and not replay["canAdvance"]
    assert replay["completion_state_revision"] == completed["completion_state_revision"]
    assert complete(completed)["tracking_status"] == "done"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
@pytest.mark.parametrize("representation", ["reference", "inline"])
def test_lifecycle_preserves_native_graph_evidence_after_rejected_scope_and_restart(tmp_path, capsys, monkeypatch, representation):
    import sys

    from tools.bootstrap.graph_evidence import result_for, verify
    from tools.bootstrap.projects import graph_command

    if not graph_command() or subprocess.run(
        [NODE_EXECUTABLE, "-e", "require('node:sqlite')"], capture_output=True, timeout=15,
    ).returncode:
        pytest.skip("CodeGraph nativo e node:sqlite são necessários")

    monkeypatch.syspath_prepend(str(REPO_ROOT / "tests" / "bootstrap"))
    from test_ecosystem import fixture_root, invoke, repo
    from test_graph_first import install_fixture_mcp

    root = fixture_root(tmp_path)
    # A chain of real imports and calls across files gives the native producer multiple facts to verify.
    count = 24 if representation == "reference" else 3
    files = {f"part{i}.ts": f"export function part{i}(x: number) {{ return x + {i}; }}\n"
             for i in range(count)}
    files["main.ts"] = "".join(f'import {{ part{i} }} from "./part{i}";\n' for i in range(count))
    files["main.ts"] += "export function run() { return " + " + ".join(f"part{i}(1)" for i in range(count)) + "; }\n"
    project = repo(tmp_path / "project", files)
    command = ("add", "--allow-root", str(tmp_path), "--id", "api", "--path", str(project))
    proposal = invoke(root, capsys, *command)
    approval = proposal["pending_actions"][0]["approval_token"]
    published = invoke(root, capsys, *command, "--confirmed", "--approval-token", approval)
    assert published["projects"]["graphs_ready"] == 1
    node = install_fixture_mcp(root)
    assert node

    def call(tool, arguments):
        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": tool, "arguments": arguments}}
        process = subprocess.run([node, str(root / "tools/hooks/receipt_mcp.js")], cwd=root,
                                 input=json.dumps(request) + "\n", text=True, encoding="utf-8",
                                 env=os.environ | {"DAC_PYTHON": sys.executable,
                                                   "DAC_AUDIT_DIR": str(root / ".context" / "audit-fixture"),
                                                   "DAC_PROJECTS_FILE": str(root / ".github" / "projects.local.yaml")},
                                 capture_output=True, timeout=45, check=True)
        return _tool_result(json.loads(process.stdout))

    assessment = call("assess_execution_profile", {
        "workflow": "WORKFLOW-TECHNICAL-ANALYSIS", "lifecycle_version": 1,
        "evidence": LEITURA_VERIFICADA,
        "structural": {"kind": "local", "project": "api", "facts_only": True, "target_files": ["main.ts"]},
    })
    trace = assessment["trace"]
    attempt = call("validate_step_receipt", {"trace": trace, "prepare_step": True,
                                            "expected_state_revision": assessment["state_revision"]})
    step = attempt["next_dispatch"]
    assert step["agent"] == "@codegraph-engine" and step["agent_mode"] == "architecture_analysis"
    assert_receipt_template_equivalence(attempt)
    assert "graph_evidence_ref" not in attempt["receipt_template"]["step_delta"]

    def proof(target):
        return result_for(root, "api", "architecture_analysis", (), roots=(tmp_path,),
                          workflow_trace_id=trace, selectors={"target_files": [target]}, persist=True)

    evidence = proof("main.ts")
    assert evidence["status"] == "complete"
    assert verify(root, evidence, {"project": "api", "mode": "architecture_analysis",
                                  "target_files": ["main.ts"], "selector_status": "pending_graph_confirmation",
                                  "replay": True}) == "allowed"

    def submit(claim, *, graph_fields=None):
        receipt = {
            "receipt_id": "native-lifecycle", "n": step["n"], "agent": step["agent"],
            "banner_ref": "codegraph-engine", "workflow_trace_id": trace,
            "step_id": step["step_id"], "agent_mode_contract": step["agent_mode_contract"],
            "agent_mode": step["agent_mode"], "handoff_seq": step["handoff_seq"],
            "artefato": "N/A", "plan_ref": "N/A", "gate_resolucao": "none",
            "verdict_from_agent": "graph complete", "status": "done",
            "step_delta": {"mode": "readonly_analysis",
                           **(graph_fields if graph_fields is not None else {"graph_evidence_ref": claim["evidence_ref"]}),
                           "notes_for_next_step": NOTA_FAST,
                           "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []}},
        }
        return call("validate_step_receipt", {
            "trace": trace, "n": step["n"], "agent": step["agent"], "handoff_seq": step["handoff_seq"],
            "step_attempt_id": attempt["step_attempt_id"], "expected_state_revision": attempt["state_revision"],
            "text": "```yaml\nreceipt: " + json.dumps(receipt) + "\n```",
        })

    unrelated = proof("part0.ts")
    assert unrelated["status"] == "complete"
    rejected = submit(unrelated)
    assert rejected["canAdvance"] is False
    assert rejected["reasonCode"] == "graph_evidence_scope_mismatch"
    mixed = submit(evidence, graph_fields={"graph_evidence_ref": evidence["evidence_ref"],
                                          "graph_evidence": {"mode": "architecture_analysis"}})
    assert mixed["reasonCode"] == "graph_evidence_invalid"
    wrong_list = submit(unrelated, graph_fields={"graph_evidence_ref": [unrelated["evidence_ref"]]})
    assert wrong_list["canAdvance"] is False and wrong_list["reasonCode"] == "graph_evidence_scope_mismatch"
    current = call("validate_step_receipt", {"trace": trace, "dispatch_query": True})
    assert current["state_revision"] == attempt["state_revision"]
    fields = {"graph_evidence": evidence} if representation == "inline" else None
    accepted = submit(evidence, graph_fields=fields)
    assert accepted["canAdvance"], accepted
    replay = submit(evidence, graph_fields=fields)
    assert replay["replayed"] and replay["completion_state_revision"] == accepted["completion_state_revision"]
    assert not replay["canAdvance"] and "next_dispatch" not in replay


# P0: these expectations characterize the current wire contract. Future RED
# cases belong to the increment implementing their final normative oracle.
def _governance_baseline_cases():
    return json.loads((REPO_ROOT / "tests/fixtures/governance_receipt_critical_cases.json").read_text(
        encoding="utf-8",
    ))


def _filled_readonly_receipt(dispatch, profile_note):
    template = dispatch["receipt_template"]
    return {
        **template,
        "receipt_id": "receipt-corpus",
        "banner_ref": template["agent"],
        "verdict_from_agent": "Revisão concluída",
        "status": "done",
        "step_delta": dict(template["step_delta"], notes_for_next_step=profile_note),
    }


def _receipt_wire_case(receipt, case, note):
    receipt = {key: value for key, value in receipt.items() if key not in case.get("remove", ())}
    if depth := case.get("depth"):
        nested = "leaf"
        for _ in range(depth):
            nested = {"child": nested}
        receipt["fixture_depth"] = nested
    if case.get("block"):
        from string import Template

        body = "receipt:\n" + "".join(
            f"  {key}: {json.dumps(value, ensure_ascii=False)}\n" for key, value in receipt.items()
        )
        body += Template(case.get("tail", "")).substitute(note=json.dumps(note, ensure_ascii=False))
    else:
        document = json.dumps(receipt, ensure_ascii=False)
        if case.get("wire") == "duplicate-status":
            document = '{"status":"blocked",' + document[1:]
        body = "receipt: " + document + "\n"
    text = "```yaml\n" + body + "```"
    if size := case.get("bytes"):
        # UTF-8 multibyte padding tests bytes rather than character count.
        room = size - len(text.encode("utf-8")) - 2
        padding = "#" + "é" * (room // 2) + "x" * (room % 2) + "\n"
        text = padding + text
        assert len(text.encode("utf-8")) == size
    return text.replace("\n", "\r\n") if case.get("wire") == "crlf" else text


def _receipt_db_row(tmp_path, trace):
    import sqlite3

    state = tmp_path.parent / f"{tmp_path.name}-audit" / "governance-receipt" / "state.sqlite3"
    with sqlite3.connect(state) as db:
        row = db.execute(
            "SELECT revision, snapshot, digest FROM workflow_step_state WHERE trace = ?", (trace,),
        ).fetchone()
    assert row is not None
    return row


def _parsed_receipt_observation(text):
    script = """
const fs = require('node:fs');
const { extractReceiptFromText } = require(process.argv[1]);
try {
  process.stdout.write(JSON.stringify({receipt: extractReceiptFromText(fs.readFileSync(0, 'utf8'))}));
} catch (error) {
  process.stdout.write(JSON.stringify({error: error.name}));
}
"""
    result = subprocess.run([NODE_EXECUTABLE, "-e", script, str(HOOK_SCRIPT)], input=text.encode("utf-8"),
                            capture_output=True, check=True, timeout=15)
    return json.loads(result.stdout)


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
@pytest.mark.parametrize("lifecycle", [False, True], ids=["legacy", "v1"])
@pytest.mark.parametrize("case", _governance_baseline_cases()["receipts"], ids=lambda case: case["id"])
def test_receipt_critical_corpus(case, lifecycle, mcp_session, tmp_path):
    negotiation = {"lifecycle_version": 1, "prepare_first": True} if lifecycle else {}
    assessment = mcp_session("assess_execution_profile", {
        "workflow": "WORKFLOW-PROMPT-SYNTHESIS",
        "structural": {"kind": "conceptual"},
        "evidence": LEITURA_VERIFICADA,
        **negotiation,
    })
    if assessment.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    trace = assessment["trace"]
    query = {"trace": trace, "dispatch_query": True}
    dispatch = assessment if lifecycle else mcp_session("validate_step_receipt", query)
    step = dispatch["next_dispatch"]
    receipt = _filled_readonly_receipt(dispatch, assessment["profile_note"]) | case.get("receipt", {})
    if case.get("negative"):
        receipt["step_delta"]["notes_for_next_step"] += " Diagnóstico da fixture."
    text = _receipt_wire_case(receipt, case, assessment["profile_note"])
    if not lifecycle and ("parsed_path" in case or "depth" in case):
        parsed = _parsed_receipt_observation(text)["receipt"]
        if "parsed_path" in case:
            value = parsed
            for key in case["parsed_path"]:
                value = value[key]
            assert value == case["node_value"]
        if "depth" in case:
            value = parsed["fixture_depth"]
            for _ in range(case["depth"]):
                value = value["child"]
            assert value == "leaf"
    args = {
        "trace": trace, "n": step["n"], "agent": step["agent"],
        "handoff_seq": step["handoff_seq"], "text": text,
    }
    if lifecycle:
        args.update(step_attempt_id=dispatch["step_attempt_id"], expected_state_revision=dispatch["state_revision"])
    before = mcp_session("validate_step_receipt", query)
    stored_before = _receipt_db_row(tmp_path, trace) if lifecycle else None
    reply = mcp_session("validate_step_receipt", args)
    if case.get("reason") == "invalid_arguments":
        assert reply is None
    else:
        assert reply["canAdvance"] is case["advance"], reply
    after = mcp_session("validate_step_receipt", query)
    if case["advance"]:
        replay = mcp_session("validate_step_receipt", args)
        assert replay["replayed"] is True, replay
        assert after != before
    elif not lifecycle or not case.get("negative"):
        assert after == before
        if lifecycle:
            assert _receipt_db_row(tmp_path, trace) == stored_before
            assert before["attempt_state"]["status"] == "prepared"
    else:
        assert reply["reasonCode"] == "receipt_not_done"
        assert reply["tracking_status"] == case["negative"]
        revision, snapshot, _ = _receipt_db_row(tmp_path, trace)
        previous = json.loads(stored_before[1])
        current = json.loads(snapshot)
        assert revision == stored_before[0] + 1 == after["state_revision"]
        assert current["completed"] == previous["completed"]
        assert after["pipeline_revision"] == before["pipeline_revision"]
        attempt = before["attempt_state"]["step_attempt_id"]
        if case["negative"] == "blocked":
            assert after["attempt_state"]["step_attempt_id"] == attempt
            assert after["attempt_state"]["status"] == "suspended"
            assert current["history"] == previous["history"]
            assert current["attempt"]["suspension"]["receiptDigest"]
        else:
            assert after["status"] == "candidate" and after["can_invoke"] is False
            assert after["next_dispatch"]["step_id"] == step["step_id"]
            assert "step_attempt_id" not in after
            assert current.get("attempt") is None
            assert current["history"].keys() == previous["history"].keys() | {attempt}


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
@pytest.mark.parametrize("case", _governance_baseline_cases()["workflows"],
                         ids=lambda case: case["workflow"].removeprefix("WORKFLOW-").lower())
def test_canonical_full_chain(case, mcp_session):
    # This is the complete compiled chain. Effectful completion and native graph
    # evidence are verified separately, with a real physical evidence source.
    request = {"workflow": case["workflow"], "evidence": LEITURA_VERIFICADA | {
        "mutates": True, "impacts": ["SECURITY"],
    }}
    if case["workflow"] == "WORKFLOW-BUG-FIX":
        request["structural"] = {"kind": "structural", "project": "api", "symbols": ["getOrder"]}
    assessment = mcp_session("assess_execution_profile", request)
    assert assessment["execution_profile"] == case["profile"]
    pipeline = assessment["pipeline"]
    steps = pipeline["etapas"]
    assert pipeline["ordem_execucao"] == list(range(1, len(steps) + 1))
    assert [[s["step_id"], s["agent"], s["agent_mode"], s["gate"], s.get("mutates", False)]
            for s in steps] == case["stages"]
    assert len({s["step_id"] for s in steps}) == len(steps)
    trace = assessment["trace"]
    query = {"trace": trace, "dispatch_query": True}
    candidate = mcp_session("validate_step_receipt", query)
    assert candidate["status"] == "candidate" and candidate["can_invoke"] is False, candidate
    first = candidate["next_dispatch"]
    assert (first["step_id"], first["agent"], first["agent_mode"]) == tuple(case["stages"][0][:3])
    assert_receipt_template_equivalence(candidate)
    assert mcp_session("validate_step_receipt", query) == candidate

    if case["workflow"] not in {"WORKFLOW-PROMPT-SYNTHESIS", "WORKFLOW-TECHNICAL-ANALYSIS"}:
        return
    # A fresh, explicitly conceptual FAST path stays read-only end-to-end.
    # The STRICT projection above is intentionally not executed.
    assessment = mcp_session("assess_execution_profile", {
        "workflow": case["workflow"], "evidence": LEITURA_VERIFICADA,
        "structural": {"kind": "conceptual"},
    })
    trace = assessment["trace"]
    query = {"trace": trace, "dispatch_query": True}
    candidate = mcp_session("validate_step_receipt", query)
    expected_readonly = {
        "WORKFLOW-PROMPT-SYNTHESIS": ["elicitacao", "sintese_prompt"],
        "WORKFLOW-TECHNICAL-ANALYSIS": ["parecer_tecnico"],
    }
    assert [step["step_id"] for step in assessment["pipeline"]["etapas"]] == expected_readonly[case["workflow"]]
    for expected in assessment["pipeline"]["etapas"]:
        step = candidate["next_dispatch"]
        assert step["step_id"] == expected["step_id"]
        receipt = _filled_readonly_receipt(candidate, assessment["profile_note"])
        args = {"trace": trace, "n": step["n"], "agent": step["agent"], "handoff_seq": step["handoff_seq"],
                "text": "```yaml\nreceipt: " + json.dumps(receipt) + "\n```"}
        outcome = mcp_session("validate_step_receipt", args)
        assert outcome["canAdvance"] is True, outcome
        assert mcp_session("validate_step_receipt", args)["replayed"] is True
        candidate = mcp_session("validate_step_receipt", query)
    assert candidate["status"] == "no_pending_stage"
    assert candidate["can_invoke"] is False


def test_graph_evidence_provenance(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(REPO_ROOT / "tools/headless-governance-runner/src"))
    from governance_runner.routing.graph_policy import validate_step

    requirement = {"level": "required", "project": "fixture-project", "mode": "context_grounding"}
    pipeline = {"etapas": [{
        "n": 1, "step_id": "grounding", "nome": "grounding", "agent": "@codegraph-engine",
        "gate": "none", "graph_requirement": requirement,
    }]}
    claim = {"project": "fixture-project", "mode": "context_grounding"}
    delta = {"mode": "readonly_analysis", "graph_evidence": claim,
             "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []}}
    observations = []

    def controlled_verifier(root, received, expected):
        observations.append((root, received, expected["project"], expected["mode"]))
        return "allowed"

    controlled = validate_step(tmp_path, pipeline, {}, 1, "@codegraph-engine", delta,
                               verify=controlled_verifier, completed={})
    assert controlled["reasonCode"] == "allowed"
    assert observations == [(tmp_path, claim, "fixture-project", "context_grounding")]
    # Production verification must not inherit the test verifier's decision.
    unverified = validate_step(tmp_path, pipeline, {}, 1, "@codegraph-engine", delta, completed={})
    assert unverified["reasonCode"] != "allowed"
    assert not unverified.get("claim")


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
@pytest.mark.parametrize("workflow", [
    "WORKFLOW-FEATURE-DEVELOPMENT", "WORKFLOW-RELEASE-READINESS", "WORKFLOW-UI-LAYOUT",
    "WORKFLOW-REFACTORING", "WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION",
    "WORKFLOW-FRAMEWORK-MIGRATION",
])
def test_canonical_documentary_chain_to_terminal(tmp_path, workflow):
    import yaml

    workspace = tmp_path / "workspace"
    subprocess.run(["git", "clone", "--quiet", "--shared", str(REPO_ROOT), str(workspace)],
                   capture_output=True, timeout=90, check=True)
    changes = "docs/receipt-fixture.md"
    plan_ref = "docs/plans/implementation/20261205-020202-receipt-chain-fixture.md"
    scope = {"kind": "documentary"}
    graph_fixture = workflow in {
        "WORKFLOW-REFACTORING", "WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION", "WORKFLOW-FRAMEWORK-MIGRATION",
    }
    if graph_fixture:
        baseline = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=workspace, text=True).strip()
        scope.update(project="chain-fixture", baseline=baseline, target_files=[changes], allowed_files=[changes])

    if workflow == "WORKFLOW-RELEASE-READINESS":
        scope["plan_ref"] = plan_ref

    # Only external Graph-First and snapshot verification are controlled for
    # these synthetic exercises. Dispatch and receipt policy still run in full.
    controlled = r"""
const child = require('node:child_process');
const spawn = child.spawnSync;
child.spawnSync = (exe, args, options) => {
  if (!args.at(-1).endsWith('graph_policy.py')) return spawn(exe, args, options);
  return spawn(exe, ['-I', '-B', '-c', `
import sys
from pathlib import Path
root = Path.cwd()
sys.path[:0] = [str(root), str(root / "tools/headless-governance-runner/src")]
from governance_runner.routing import graph_policy
from tools.bootstrap import graph_evidence

def verify(root, claim, requirement, **kwargs):
    scope = claim["scope"]
    if claim["mode"] != requirement["mode"] or scope["project"] != requirement["project"]:
        return "graph_evidence_scope_mismatch"
    return "allowed"

def validate_snapshot(root, scope, result, validate):
    permitted = set(scope.get("target_files", []))
    return validate(result, permitted, lambda path: (root / path).read_text(encoding="utf-8"), set())

def fixture_snapshot(root, project, roots, *, allow_worktree):
    if project != "chain-fixture" or not (root / ".git").is_dir():
        raise PermissionError("graph_baseline_unavailable")
    return {}, root

def fixture_pin(root, context, snapshot, expected):
    if root != context or not (root / expected["plan_ref"]).is_file():
        raise PermissionError("graph_baseline_unavailable")

graph_evidence.verify = verify
graph_evidence.validate_business_rules_snapshot = validate_snapshot
graph_evidence.published_snapshot = fixture_snapshot
graph_evidence.baseline_database = fixture_pin
raise SystemExit(graph_policy.main())
`], options);
};
require(process.argv[1]);
"""
    with _mcp_stdio(workspace, workspace / "tools/hooks/receipt_mcp.js",
                    node_setup=controlled if graph_fixture else None) as call:
        assessment = call("assess_execution_profile", {
            "workflow": workflow, "evidence": LEITURA_VERIFICADA | {"mutates": True}, "structural": scope,
        })
        trace = assessment["trace"]
        query = {"trace": trace, "dispatch_query": True}
        stages = assessment["pipeline"]["etapas"]
        assert any(stage.get("mutates") for stage in stages)
        for stage in stages:
            if graph_fixture and stage["gate"] == "human_explicit":
                assessment = call("assess_execution_profile", {
                    "trace": trace, "workflow": workflow, "locked": True,
                    "evidence": LEITURA_VERIFICADA | {"mutates": True},
                    "structural": scope | {"plan_ref": plan_ref},
                })
                assert assessment.get("pipeline_error") is None and assessment["locked"], assessment
            candidate = call("validate_step_receipt", query | {"requested_agent": stage["agent"]})
            assert candidate["status"] == "candidate", (stage["step_id"], candidate.get("reasonCode"))
            assert candidate["next_dispatch"]["step_id"] == stage["step_id"]
            assert candidate["next_dispatch"]["agent_mode"] == stage["agent_mode"]
            receipt = _filled_readonly_receipt(candidate, assessment["profile_note"])
            delta = receipt["step_delta"]
            contract = stage.get("output_contracts", {}).get(receipt["agent"])
            if contract == "business_rules_validation":
                delta["business_rules_validation"] = {
                    "assessment": "no_rules", "rule_results": [], "verdict": "APROVADO",
                    "rationale": "Fixture documental sem regras", "evidence_refs": [changes + ":1"],
                }
            requirement = stage.get("graph_requirement")
            if requirement:
                mode = requirement["mode"]
                delta["graph_evidence"] = {
                    "evidence_id": f"fixture-{stage['step_id']}", "mode": mode, "status": "ok",
                    "scope": {"project": requirement["project"], "workflow_trace_id": trace,
                              "target_files": requirement.get("target_files", [])},
                    "facts": {**{key: [] for key in (
                        "changed_files", "out_of_scope_files", "added_symbols", "removed_symbols",
                        "added_dependencies", "removed_dependencies",
                    )}, **{key: {"files": [changes]} for key in ["map", *requirement.get("target_files", [])]}},
                }
            if "consumed_graph_evidence_ids" in delta:
                delta["consumed_graph_evidence_ids"] = candidate["next_dispatch"]["structural_context"][
                    "required_evidence_ids"
                ]
            if contract == "materialized_plan":
                plan_type = stage["output_scope"]["plan_types"][0]
                plan_ref = f"docs/plans/{plan_type}/20261205-020202-receipt-chain-fixture.md"
                plan = {
                    "status": "DRAFT", "approved": False, "author": "@arch-advisor",
                    "plan_type": plan_type, "workflow_id": workflow, "workflow_trace_id": trace,
                    "session_id": "receipt-chain-fixture", "parent_plan_ref": "N/A — plano raiz",
                    "critic_rubric_gaps": [], "allowed_files": [changes],
                    "critic_findings_summary": {"rounds": 0, "blockers": 0, "majors": 0, "minors": 0,
                                               "nits": 0, "last_verdict": None, "author_ref": "@arch-advisor"},
                }
                for key in ("project", "baseline"):
                    if key in stage["output_scope"]:
                        plan[key] = stage["output_scope"][key]
                path = workspace / plan_ref
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(f"---\n{yaml.safe_dump(plan, allow_unicode=True)}---\n", encoding="utf-8")
                receipt.update(artefato=plan_ref, plan_ref=plan_ref)
                delta.update(materialized_plan_ref=plan_ref, files_created=[{"path": plan_ref, "purpose": "Plano"}])
            if stage.get("mutates"):
                (workspace / changes).write_text(stage["step_id"] + "\n", encoding="utf-8")
                receipt.update(artefato=changes, plan_ref=plan_ref)
                delta.update(files_modified=[{"path": changes, "summary": "Alteração na fixture"}],
                             files_created=[])
            if stage["gate"] == "human_explicit":
                # Legacy protocol characterization. This fixture is not an
                # attestation that the host authenticated an actual operator.
                receipt["gate_resolucao"] = "approved"
            delta["plan_conformance"] = {"within_allowed_files": True, "out_of_scope_files": []}
            args = {
                "trace": trace, "n": receipt["n"], "agent": receipt["agent"],
                "handoff_seq": receipt["handoff_seq"], "text": "```yaml\nreceipt: " + json.dumps(receipt) + "\n```",
            }
            result = call("validate_step_receipt", args)
            assert result["canAdvance"] is True, (stage["step_id"], result)
        assert call("validate_step_receipt", query)["status"] == "no_pending_stage"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
@pytest.mark.parametrize("lifecycle", [False, True], ids=["legacy", "v1"])
@pytest.mark.parametrize("change", ["keys", "unicode", "stored-unicode-escape", "literal-escape", "crlf"])
def test_receipt_replay_encoding(change, lifecycle, mcp_session, tmp_path):
    from hashlib import sha256

    args = {
        "workflow": "WORKFLOW-PROMPT-SYNTHESIS",
        "structural": {"kind": "conceptual"},
        "evidence": LEITURA_VERIFICADA,
    }
    if lifecycle:
        args.update(lifecycle_version=1, prepare_first=True)
    assessment = mcp_session("assess_execution_profile", args)
    if assessment.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    trace = assessment["trace"]
    query = {"trace": trace, "dispatch_query": True}
    dispatch = assessment if lifecycle else mcp_session("validate_step_receipt", query)
    receipt = _filled_readonly_receipt(dispatch, assessment["profile_note"])

    def render(row, *, sort_keys=False, ensure_ascii=False):
        document = json.dumps(row, sort_keys=sort_keys, ensure_ascii=ensure_ascii)
        return "```yaml\nreceipt: " + document + "\n```"

    if change == "literal-escape":
        receipt["verdict_from_agent"] = r"Revis\u00e3o conclu\u00edda"
    original = render(receipt, ensure_ascii=change == "stored-unicode-escape")
    encoded = original.replace("\n", "\r\n") if change == "crlf" else render(
        receipt, sort_keys=change in {"keys", "literal-escape"}, ensure_ascii=change == "unicode",
    )
    assert encoded != original
    left = _parsed_receipt_observation(original)["receipt"]
    step = dispatch["next_dispatch"]
    completion = {
        "trace": trace, "n": step["n"], "agent": step["agent"], "handoff_seq": step["handoff_seq"],
    }
    if lifecycle:
        completion.update(step_attempt_id=dispatch["step_attempt_id"],
                          expected_state_revision=dispatch["state_revision"])
    assert mcp_session("validate_step_receipt", completion | {"text": original})["canAdvance"]
    stored = _receipt_db_row(tmp_path, trace) if lifecycle else None
    projected = mcp_session("validate_step_receipt", query)
    outcome = mcp_session("validate_step_receipt", completion | {"text": encoded})
    assert outcome["replayed"] is True
    different = "Revisão concluída" if change == "literal-escape" else "Resultado diferente"
    conflict_text = render(receipt | {"verdict_from_agent": different}, ensure_ascii=True)
    assert mcp_session("validate_step_receipt", completion | {"text": conflict_text})[
        "reasonCode"
    ] == "receipt_replay_conflict"
    assert mcp_session("validate_step_receipt", query) == projected
    if lifecycle:
        assert _receipt_db_row(tmp_path, trace) == stored
        history = json.loads(stored[1])["history"][dispatch["step_attempt_id"]]
        digest = sha256(json.dumps(left, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
        assert history["receiptDigest"] == digest


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
@pytest.mark.parametrize("case", [
    c for c in _governance_baseline_cases()["receipts"]
    if c["id"] in {"yaml-block", "yaml-multiline", "yaml-anchor-alias", "duplicate-plan-ref",
                   "duplicate-gate", "duplicate-verdict", "yaml-block-crlf", "bytes-above-cap",
                   "depth-24", "depth-64", "incompatible-handoff-type"}
], ids=lambda case: case["id"])
def test_stop_hook_critical_wire_corpus(case, tmp_path):
    repo = _init_temp_git_repo(tmp_path)
    (repo / SCOPED_FILE).write_text("class Updated {}\n", encoding="utf-8")
    receipt = _parsed_receipt_observation(_receipt())["receipt"] | case.get("receipt", {})
    receipt["gate_resolucao"] = "none"
    text = _receipt_wire_case(receipt, case, receipt["step_delta"]["notes_for_next_step"])
    parsed = _parsed_receipt_observation(text)
    _, outcome = _run_hook(repo, {"cwd": str(repo), "hook_event_name": "Stop", "last_assistant_message": text})
    if case["id"].startswith("duplicate-"):
        assert parsed == {"error": "SyntaxError"}
        assert outcome["decision"] == "block"
        assert outcome["reason_code"] == "receipt_invalid"
    elif case["id"] == "incompatible-handoff-type":
        assert parsed["receipt"]["handoff_seq"] == [1]
        assert outcome["decision"] == "block"
    else:
        assert outcome["decision"] == "approve", outcome
        assert outcome["reason_code"] == "allowed"
        assert parsed["receipt"]["plan_ref"] == PLAN_REF


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_dispatch_effect_projection_preserves_gate(mcp_session):
    assessment = mcp_session("assess_execution_profile", {
        "workflow": "WORKFLOW-GOVERNANCE-MAINTENANCE", "structural": {"kind": "documentary"},
        "evidence": LEITURA_VERIFICADA | {"mutates": True},
        "lifecycle_version": 1, "prepare_first": True,
    })
    if assessment.get("pipeline_error") == "lifecycle_store_unavailable":
        pytest.skip("node:sqlite indisponível")
    trace = assessment["trace"]

    def submit(envelope, receipt):
        return mcp_session("validate_step_receipt", {
            "trace": trace, "n": receipt["n"], "agent": receipt["agent"], "handoff_seq": receipt["handoff_seq"],
            "expected_state_revision": envelope["state_revision"], "step_attempt_id": envelope["step_attempt_id"],
            "text": "```yaml\nreceipt: " + json.dumps(receipt) + "\n```",
        })

    assert assessment["step_attempt_id"]
    assert assessment["next_dispatch"]["effect_class"] == "read_only"
    complete = submit(assessment, _filled_readonly_receipt(assessment, assessment["profile_note"]))
    assert complete["canAdvance"] is True
    assert complete["advance_status"] == "candidate" and "step_attempt_id" not in complete
    materialize = complete["next_dispatch"]
    assert materialize["effect_class"] == "plan_materialization"
    assert materialize["mutates"] is False and materialize["gate"] == "none"
    prepared = mcp_session("validate_step_receipt", {
        "trace": trace, "prepare_step": True, "expected_state_revision": complete["state_revision"],
    })
    assert prepared["status"] == "prepared"
    receipt = _filled_readonly_receipt(prepared, assessment["profile_note"]) | {"status": "failed"}
    receipt["step_delta"]["notes_for_next_step"] += " Escrita do plano sem resultado confirmado."
    failed = submit(prepared, receipt)
    assert failed["canAdvance"] is False and failed["advance_status"] == "reconciliation_required", failed
    assert failed["attempt_state"]["step_attempt_id"] == prepared["step_attempt_id"]
    assert failed["attempt_state"]["status"] == "suspended"


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_compiled_effect_blocks_fast_reservation(tmp_path):
    with _mcp_stdio(tmp_path, node_setup=_canonical_stages_only("plano_materializacao")) as call:
        initial = call("assess_execution_profile", {
            "workflow": "WORKFLOW-GOVERNANCE-MAINTENANCE",
            "structural": {"kind": "documentary"},
            "evidence": LEITURA_VERIFICADA,
            "lifecycle_version": 1, "prepare_first": True,
        })
        if initial.get("pipeline_error") == "lifecycle_store_unavailable":
            pytest.skip("node:sqlite indisponível")
        assert initial["execution_profile"] == "FAST"
        assert initial["profile_recheck_required"]
        assert initial["next_dispatch"]["effect_class"] == "plan_materialization"
        assert not initial["next_dispatch"]["mutates"] and "step_attempt_id" not in initial
        args = {"trace": initial["trace"], "prepare_step": True,
                "expected_state_revision": initial["state_revision"]}
        blocked = call("validate_step_receipt", args)
        assert blocked["reasonCode"] == "fast_profile_recheck_required"
        assert "step_attempt_id" not in blocked
        assert call("validate_step_receipt", args)["reasonCode"] == "fast_profile_recheck_required"

@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_new_compiled_effect_cannot_inherit_readonly_dispatch_authority(tmp_path):
    setup = _canonical_stages_only("preparacao_pr").replace(
        "if (workflow.stages.length",
        "workflow.stages[0].effect_class = 'external_operation'; if (workflow.stages.length",
    )
    with _mcp_stdio(tmp_path, node_setup=setup) as call:
        result = call("assess_execution_profile", {
            "workflow": "WORKFLOW-FEATURE-DEVELOPMENT", "structural": {"kind": "documentary"},
            "evidence": LEITURA_VERIFICADA | {"mutates": True, "impacts": ["SECURITY"]},
            "lifecycle_version": 1, "prepare_first": True,
        })
        if result.get("pipeline_error") == "lifecycle_store_unavailable":
            pytest.skip("node:sqlite indisponível")
        assert result["next_dispatch"]["effect_class"] == "external_operation"
        assert result["next_dispatch"]["mutates"] is False
        assert "step_attempt_id" not in result
        refused = call("validate_step_receipt", {
            "trace": result["trace"], "prepare_step": True,
            "expected_state_revision": result["state_revision"],
        })
        assert refused["reasonCode"] == "host_effect_authority_required"
        assert "step_attempt_id" not in refused


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
def test_mcp_locked_risk_survives_classifier_outage(tmp_path):
    classifier_outage = r"""
const child = require('node:child_process');
const spawn = child.spawnSync;
let assessments = 0;
child.spawnSync = (exe, args, options) => {
  if (args.at(-1).endsWith('execution_profile.py') && ++assessments === 2) {
    return { status: 2, stdout: '' };
  }
  return spawn(exe, args, options);
};
require(process.argv[1]);
"""
    with _mcp_stdio(tmp_path, node_setup=classifier_outage) as call:
        high = call("assess_execution_profile", {"evidence": LEITURA_VERIFICADA | {"impacts": ["SECURITY"]}})
        args = {"trace": high["trace"], "evidence": LEITURA_VERIFICADA}
        outage = call("assess_execution_profile", args | {"locked": True})
        recovered = call("assess_execution_profile", args)
        assert (high["risk_level"], high["execution_profile"]) == ("HIGH", "STRICT")
        assert outage["locked"] and outage["risk_level"] == "UNKNOWN"
        assert outage["reason_codes"] == ["CLASSIFIER_UNAVAILABLE"]
        assert (recovered["risk_level"], recovered["execution_profile"]) == ("HIGH", "STRICT")


@pytest.mark.skipif(not NODE_AVAILABLE, reason="Node.js não disponível")
@pytest.mark.parametrize(("workflow", "stage", "mode"), [
    ("WORKFLOW-REFACTORING", "ground_truth_rules_extraction", "business_rules:extract"),
    ("WORKFLOW-REFACTORING", "ground_truth_validation", "business_rules:validate"),
    ("WORKFLOW-FRAMEWORK-MIGRATION", "extracao_regras", "business_rules:extract"),
])
@pytest.mark.parametrize("lifecycle", [False, True], ids=["legacy", "v1"])
def test_compiled_business_rules_mode_is_dispatchable(tmp_path, workflow, stage, mode, lifecycle):
    with _mcp_stdio(tmp_path, node_setup=_canonical_stages_only(stage, preceding_scope_verified=True)) as call:
        options = {"lifecycle_version": 1} if lifecycle else {}
        assessment = call("assess_execution_profile", {
            "workflow": workflow, "structural": {"kind": "documentary"},
            "evidence": LEITURA_VERIFICADA | {"mutates": True, "impacts": ["SECURITY"]}, **options,
        })
        if assessment.get("pipeline_error") == "lifecycle_store_unavailable":
            pytest.skip("node:sqlite indisponível")
        assert assessment["pipeline"]["etapas"][0]["agent_mode"] == mode
        trace = assessment["trace"]
        query = {"trace": trace, "dispatch_query": True}
        reply = call("validate_step_receipt", query)
        assert reply["status"] == "candidate", reply
        assert reply["next_dispatch"]["agent_mode"] == mode
        refused = call("validate_step_receipt", query | {"requested_agent": "@developer"})
        assert refused["reasonCode"] == "dispatch_agent_not_authorized"
