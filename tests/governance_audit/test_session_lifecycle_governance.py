"""Sensor determinístico Q3 de Governança do Ciclo de Vida de Sessões e Otimização de Créditos (R-069).

Valida:
(a) Presença concisa de R-069 em CLAUDE.md e .github/copilot-instructions.md (fora da seção
    Kernel '## Raiz = Executor de Workflow (R-068)' e respeitando o acréscimo <= 400 B UTF-8
    exclusivo de .github/copilot-instructions.md), com ponteiro para R-059/R-060, sem reusar
    o identificador reservado e sem duplicar <execution_protocol>.
(b) Contrato de ciclo de vida de sessão, rotação em ~20 turnos, chave v2 retrocompatível com v1
    e redação obrigatória em .github/skills/context-mode/SKILL.md, e inexistência de
    .github/skills/context-mode-patterns.
(c) Emissão no formato v2 checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>,
    retrocompatibilidade documental com v1 checkpoint::<task-slug>::<YYYY-MM-DD-HHmm> e
    cláusula de redação pré-ctx_index (segredos, PII, caminhos locais) em
    ctx-checkpoint.prompt.md e implement.prompt.md.
(d) argument-hint atualizado, resolução por slug/short-id (v1 e v2) e desambiguação
    ask_questions (R-027) em ctx-resume.prompt.md.
(e) Listagem de checkpoints ativos em ctx-status.prompt.md e exclusões arquiteturais
    (inexistência de ctx-list.prompt.md, tools/context_mode_session_manager e preservação
    de agent-router.agent.md sob R-054).
"""
from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CLAUDE_PATH = REPO_ROOT / "CLAUDE.md"
COPILOT_PATH = REPO_ROOT / ".github" / "copilot-instructions.md"
CONTEXT_MODE_SKILL_PATH = REPO_ROOT / ".github" / "skills" / "context-mode" / "SKILL.md"
FORBIDDEN_SKILL_DIR = REPO_ROOT / ".github" / "skills" / "context-mode-patterns"
CTX_CHECKPOINT_PATH = REPO_ROOT / ".github" / "prompts" / "ctx-checkpoint.prompt.md"
CTX_RESUME_PATH = REPO_ROOT / ".github" / "prompts" / "ctx-resume.prompt.md"
CTX_STATUS_PATH = REPO_ROOT / ".github" / "prompts" / "ctx-status.prompt.md"
IMPLEMENT_PROMPT_PATH = REPO_ROOT / ".github" / "prompts" / "implement.prompt.md"
FORBIDDEN_CTX_LIST_PATH = REPO_ROOT / ".github" / "prompts" / "ctx-list.prompt.md"
FORBIDDEN_TOOLS_PKG_DIR = REPO_ROOT / "tools" / "context_mode_session_manager"
AGENT_ROUTER_PATH = REPO_ROOT / ".github" / "agents" / "agent-router.agent.md"

KERNEL_HEADER = "## Raiz = Executor de Workflow (R-068)"
COPILOT_PRE_R069_BYTES = 19071
R069_COPILOT_MAX_ADDITION_BYTES = 400


def _extract_frontmatter(text: str) -> str:
    match = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    return match.group(1) if match else ""


def test_r069_declared_in_claude_and_copilot_outside_kernel_within_budget() -> None:
    """(a) Valida R-069 em CLAUDE.md e copilot-instructions.md fora do kernel R-068 e <= 400 B."""
    claude_text = CLAUDE_PATH.read_text(encoding="utf-8")
    copilot_bytes = COPILOT_PATH.read_bytes()
    copilot_text = copilot_bytes.decode("utf-8")

    # CLAUDE.md: R-001..R-069, presença de R-069, ponteiro R-059/R-060, sem o identificador reservado nem <execution_protocol>
    assert "R-001..R-069" in claude_text, "CLAUDE.md deve atualizar cabeçalho para R-001..R-069"
    assert "**R-069**:" in claude_text, "CLAUDE.md deve declarar **R-069**:"
    r069_claude_lines = [line for line in claude_text.splitlines() if "**R-069**:" in line]
    assert len(r069_claude_lines) == 1, "R-069 em CLAUDE.md deve ser 1 bullet conciso"
    assert "R-059" in r069_claude_lines[0] and "R-060" in r069_claude_lines[0], (
        "R-069 em CLAUDE.md deve apontar para R-059/R-060"
    )
    assert "context-mode" in r069_claude_lines[0], "R-069 em CLAUDE.md deve apontar para context-mode/SKILL.md"
    assert f"**R-{66:03d}" not in claude_text, "Identificador reservado não pode ser reutilizado em CLAUDE.md"
    assert not re.search(r"^<execution_protocol>\s*$", claude_text, re.MULTILINE), (
        "CLAUDE.md não deve duplicar bloco <execution_protocol>"
    )

    # copilot-instructions.md: R-069 presente, fora do Kernel R-068, acréscimo <= 400 B UTF-8
    assert "R-069" in copilot_text, "copilot-instructions.md deve propagar R-069"
    assert f"R-{66:03d}" not in copilot_text, "copilot-instructions.md não pode reutilizar o identificador reservado"
    assert not re.search(r"^<execution_protocol>\s*$", copilot_text, re.MULTILINE), (
        "copilot-instructions.md não deve duplicar bloco <execution_protocol>"
    )

    start = copilot_text.find(KERNEL_HEADER)
    assert start != -1, f"Seção '{KERNEL_HEADER}' deve existir em copilot-instructions.md"
    next_h2 = copilot_text.find("\n## ", start + len(KERNEL_HEADER))
    kernel_section = copilot_text[start:] if next_h2 == -1 else copilot_text[start:next_h2]
    assert "R-069" not in kernel_section, (
        "R-069 NÃO pode ser inserida dentro da seção '## Raiz = Executor de Workflow (R-068)'"
    )

    r069_copilot_lines = [line for line in copilot_text.splitlines() if "R-069" in line]
    assert len(r069_copilot_lines) == 1, "R-069 em copilot-instructions.md deve ser 1 bullet enxuto"
    r069_line = r069_copilot_lines[0]
    assert "R-059" in r069_line and "R-060" in r069_line, (
        "R-069 em copilot-instructions.md deve apontar para R-059/R-060"
    )
    r069_line_bytes = len((r069_line + "\r\n").encode("utf-8"))
    assert r069_line_bytes <= R069_COPILOT_MAX_ADDITION_BYTES, (
        f"Bullet R-069 em copilot-instructions.md excedeu {R069_COPILOT_MAX_ADDITION_BYTES} B: {r069_line_bytes} B"
    )
    assert len(copilot_bytes) <= COPILOT_PRE_R069_BYTES + R069_COPILOT_MAX_ADDITION_BYTES, (
        f"Acréscimo líquido em copilot-instructions.md excedeu {R069_COPILOT_MAX_ADDITION_BYTES} B: "
        f"{len(copilot_bytes) - COPILOT_PRE_R069_BYTES} B"
    )


def test_context_mode_skill_session_lifecycle_contract_and_no_duplicate_skill() -> None:
    """(b) Valida ciclo de vida de sessão, chave v2/v1 e redação em context-mode/SKILL.md."""
    assert CONTEXT_MODE_SKILL_PATH.exists(), "Skill canônica .github/skills/context-mode/SKILL.md deve existir"
    assert not FORBIDDEN_SKILL_DIR.exists(), (
        "Diretório duplicado .github/skills/context-mode-patterns NÃO deve existir (F-09)"
    )

    skill_text = CONTEXT_MODE_SKILL_PATH.read_text(encoding="utf-8")
    assert "R-069" in skill_text, "context-mode/SKILL.md deve referenciar R-069"
    assert "20" in skill_text and "/ctx-checkpoint" in skill_text and "/ctx-resume" in skill_text, (
        "context-mode/SKILL.md deve documentar rotação proativa em ~20 turnos via /ctx-checkpoint + /ctx-resume"
    )
    assert "checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>" in skill_text, (
        "context-mode/SKILL.md deve documentar o formato v2 com <short-id>"
    )
    assert "checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>" in skill_text, (
        "context-mode/SKILL.md deve documentar retrocompatibilidade com formato legado v1"
    )
    for token in ("[REDACTED_SECRET]", "[REDACTED_PII]", "<REPO_ROOT>", "[PROJETO-ALVO]"):
        assert token in skill_text, f"context-mode/SKILL.md deve especificar marcador de redação {token}"


def test_ctx_checkpoint_and_implement_v2_key_v1_compat_and_redaction() -> None:
    """(c) Valida emissão v2, compatibilidade v1 e redação em ctx-checkpoint e implement."""
    for prompt_path in (CTX_CHECKPOINT_PATH, IMPLEMENT_PROMPT_PATH):
        assert prompt_path.exists(), f"Prompt obrigatório ausente: {prompt_path.name}"
        text = prompt_path.read_text(encoding="utf-8")
        assert "checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>" in text, (
            f"{prompt_path.name} deve emitir source v2 com ::<short-id>"
        )
        assert "v1" in text.lower(), (
            f"{prompt_path.name} deve preservar menção documental de retrocompatibilidade v1"
        )
        for token in ("[REDACTED_SECRET]", "[REDACTED_PII]", "<REPO_ROOT>"):
            assert token in text, (
                f"{prompt_path.name} deve exigir redação pré-ctx_index com marcador {token}"
            )


def test_ctx_resume_argument_hint_and_r027_disambiguation() -> None:
    """(d) Valida argument-hint, resolução v1/v2 por slug/short-id e R-027 em ctx-resume."""
    assert CTX_RESUME_PATH.exists(), "ctx-resume.prompt.md deve existir"
    text = CTX_RESUME_PATH.read_text(encoding="utf-8")
    fm = _extract_frontmatter(text)

    hint_match = re.search(r"^argument-hint:\s*['\"]?(.*?)['\"]?\s*$", fm, re.MULTILINE)
    assert hint_match is not None, "ctx-resume.prompt.md deve declarar argument-hint"
    hint_val = hint_match.group(1)
    assert "task-slug" in hint_val and "short-id" in hint_val, (
        f"argument-hint de ctx-resume.prompt.md deve indicar '<task-slug | short-id> (opcional)', obteve: {hint_val!r}"
    )

    assert "::<short-id>" in text or "short-id" in text, (
        "ctx-resume.prompt.md deve suportar resolução por short-id (v2) além de task-slug (v1/v2)"
    )
    assert "v1" in text.lower() and "v2" in text.lower(), (
        "ctx-resume.prompt.md deve documentar compatibilidade transparente entre checkpoints v1 e v2"
    )
    assert "allowFreeformInput: false" not in text, (
        "ctx-resume.prompt.md não pode violar R-027 com allowFreeformInput: false"
    )
    assert "allowFreeformInput: true" in text, "ctx-resume.prompt.md deve usar allowFreeformInput: true (R-027)"
    assert "(Recomendado)" in text and "description:" in text, (
        "ctx-resume.prompt.md deve incluir 1ª opção '(Recomendado)' e 'description:' em ask_questions (R-027)"
    )


def test_ctx_status_active_listing_and_architectural_exclusions() -> None:
    """(e) Valida listagem de checkpoints ativos em ctx-status e exclusões arquiteturais."""
    assert CTX_STATUS_PATH.exists(), "ctx-status.prompt.md deve existir"
    status_text = CTX_STATUS_PATH.read_text(encoding="utf-8")
    status_fm = _extract_frontmatter(status_text)

    assert "context-mode/ctx_search" in status_fm, (
        "ctx-status.prompt.md deve declarar context-mode/ctx_search em tools para listar checkpoints ativos"
    )
    assert "checkpoint::" in status_text, (
        "ctx-status.prompt.md deve consultar checkpoints ativos com prefixo 'checkpoint::'"
    )
    assert "v1-legacy" in status_text and "short-id" in status_text, (
        "ctx-status.prompt.md deve exibir slug, timestamp e short-id (ou v1-legacy)"
    )

    # Exclusões explícitas de escopo (F-07, F-09, F-10, F-11)
    assert not FORBIDDEN_CTX_LIST_PATH.exists(), "Prompt /ctx-list NÃO deve ser criado (F-11)"
    assert not FORBIDDEN_TOOLS_PKG_DIR.exists(), (
        "Pacote Python tools/context_mode_session_manager NÃO deve existir (F-10)"
    )
    assert not FORBIDDEN_SKILL_DIR.exists(), (
        "Skill duplicada .github/skills/context-mode-patterns NÃO deve existir (F-09)"
    )
    router_text = AGENT_ROUTER_PATH.read_text(encoding="utf-8")
    assert "R-069" not in router_text, "agent-router.agent.md permanece intocado sob R-054 (F-07)"
