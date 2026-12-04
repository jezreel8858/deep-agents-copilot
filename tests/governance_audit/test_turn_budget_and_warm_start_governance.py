from __future__ import annotations
import glob
import json
import re
import subprocess
import sys
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
CLAUDE_MD = REPO_ROOT / "CLAUDE.md"
COPILOT_INSTRUCTIONS = REPO_ROOT / ".github" / "copilot-instructions.md"
AGENT_TEMPLATE = REPO_ROOT / ".github" / "agents" / "templates" / "agent-template.md"
CKG_AGENT = REPO_ROOT / ".github" / "agents" / "codegraph-engine.agent.md"
CODEGRAPH_SKILL = REPO_ROOT / ".github" / "skills" / "codegraph-optave-usage" / "SKILL.md"
EFFICIENT_BATCH_SKILL = REPO_ROOT / ".github" / "skills" / "efficient-batch-code-modification" / "SKILL.md"
CHANGELOG_MD = REPO_ROOT / "CHANGELOG.md"

CONTEXT_MODE_SKILL = REPO_ROOT / ".github" / "skills" / "context-mode" / "SKILL.md"

AGENTS_DIR = REPO_ROOT / ".github" / "agents"

CONTROL_CHARS = {chr(7): "BELL", chr(8): "BACKSPACE", chr(12): "FORMFEED"}


def get_all_agent_files() -> list[Path]:
    return [p for p in AGENTS_DIR.glob("**/*.agent.md") if "templates" not in p.parts]


def get_non_router_agent_files() -> list[Path]:
    all_agents = get_all_agent_files()
    return [
        p for p in all_agents
        if not p.name.endswith("-router.agent.md")
        and p.name != "agent-router.agent.md"
    ]


def test_r060_declared_in_claude_md():
    text = CLAUDE_MD.read_text(encoding="utf-8")
    assert "R-060" in text
    assert "Teto R" in text
    assert "Warm Start" in text
    assert "Consolida" in text


def test_r060_declared_in_copilot_instructions():
    text = COPILOT_INSTRUCTIONS.read_text(encoding="utf-8")
    assert "R-060" in text
    assert "Teto R" in text
    assert "Warm Start" in text
    assert "Edge Truncation" in text or "Destila" in text


def test_codegraph_skill_declares_warm_start_and_batch_querying():
    text = CODEGRAPH_SKILL.read_text(encoding="utf-8")
    assert "Warm Start" in text
    assert "Build-if-Missing" in text
    assert "batch_query" in text


def test_batch_skill_delegates_budget_without_dropping_grouped_validation():
    batch = EFFICIENT_BATCH_SKILL.read_text(encoding="utf-8")
    assert "context-mode/SKILL.md" in batch
    assert "Edge Truncation" in batch and "validação agrupada" in batch
    assert "uma única vez" in batch and "get_errors" in batch
    assert "máximo 1 retry" not in batch


def test_agent_template_uses_canonical_turn_budget():
    template = AGENT_TEMPLATE.read_text(encoding="utf-8")
    skill = CONTEXT_MODE_SKILL.read_text(encoding="utf-8")
    assert ".github/skills/context-mode/SKILL.md" in template
    assert "5 tool turns" in skill and "4º turno" in skill


def test_codegraph_engine_preserves_warm_start_and_context_budget():
    text = CKG_AGENT.read_text(encoding="utf-8")
    assert ".github/skills/context-mode/SKILL.md" in text
    assert "Build-if-Missing" in text and "batch_query" in text
    assert "execução somente leitura" in text


def test_changelog_documents_r060():
    text = CHANGELOG_MD.read_text(encoding="utf-8")
    assert "R-060" in text
    assert "2.33.0" in text


def test_all_non_router_agents_declare_r060_turn_budget():
    """
    Garante propagacao sistemica de R-060 (Teto de Tool Turns, Warm Start,
    Batch Querying) para 100 por cento dos agentes executores nao-roteadores.
    Previne a regressao do gap onde R-060 existia apenas no template e no
    codegraph-engine, mas nao nos demais agentes executores.
    """
    non_routers = get_non_router_agent_files()
    missing = []
    for af in non_routers:
        text = af.read_text(encoding="utf-8")
        if "R-060" not in text:
            missing.append(str(af.relative_to(REPO_ROOT)))
    assert not missing, (
        f"Agentes nao-roteadores sem referência a R-060 ({len(missing)}):\n"
        + "\n".join(missing)
    )








def test_no_control_character_corruption_in_governance_files():
    """
    Guardrail anti-regressao: escapes Python (\\a, \\b, \\f) executados via
    shell sandbox podem corromper texto em BELL/BACKSPACE/FORMFEED quando
    strings contem sequencias tipo ask_questions, build-if-missing,
    batch_query, find_cycles. Este teste garante zero caracteres de
    controle em todos os arquivos de governanca versionados.
    """
    files_to_scan = get_all_agent_files() + [
        CLAUDE_MD,
        COPILOT_INSTRUCTIONS,
        AGENT_TEMPLATE,
        CODEGRAPH_SKILL,
        EFFICIENT_BATCH_SKILL,
        CHANGELOG_MD,
        CONTEXT_MODE_SKILL,
    ]
    violations = []
    for fp in files_to_scan:
        text = fp.read_text(encoding="utf-8")
        for ch, desc in CONTROL_CHARS.items():
            if ch in text:
                violations.append(f"[{fp.relative_to(REPO_ROOT)}] caractere de controle {desc} detectado")
    assert not violations, (
        f"Corrupcao de caracteres de controle detectada ({len(violations)}):\n"
        + "\n".join(violations)
    )


def _missing_rules(text, rules):
    return [name for name, expression in rules if not re.search(expression, text, re.I)]


@pytest.mark.parametrize(
    ("name", "expression", "original", "weakened"),
    [
        ("batching", r"Regra do Limiar >= 2", "Regra do Limiar >= 2", "Regra do Limiar >= 3"),
        ("runtime", r'runtime obrigatório.{0,240}language: "javascript"', "Runtime Obrigatório", "Runtime sugerido"),
        ("retry", r"máximo 1 retry", "máximo 1 retry", "máximo 2 retries"),
        ("estratégia", r"troca obrigatória de estratégia", "troca obrigatória de estratégia", "troca opcional de estratégia"),
        ("interrupção", r"2º timeout.{0,150}abortar novas tentativas de spawn", "abortar novas tentativas de spawn", "tentar novos spawns"),
        ("turnos", r"5 tool turns", "5 tool turns", "6 tool turns"),
        ("breaker", r"4º turno.{0,90}acionar o Circuit Breaker", "4º turno", "5º turno"),
        ("checkpoint", r"preservar a evidência no .ctx_index.", "preservar a evidência no", "perder qualquer evidência no"),
    ],
)
def test_context_mode_normative_limits_detect_regression(name, expression, original, weakened):
    text = CONTEXT_MODE_SKILL.read_text(encoding="utf-8")
    rules = [(name, expression)]
    assert not _missing_rules(text, rules)
    assert _missing_rules(text.replace(original, weakened), rules) == [name]


def test_warm_start_is_scoped_reusable_and_preserves_state():
    policy = CONTEXT_MODE_SKILL.read_text(encoding="utf-8")
    line = next(item for item in policy.splitlines() if "**Warm Start**:" in item)
    terms = ("inicialize silenciosamente", "lote de coleta inicial", "reutilize os existentes",
             "build-if-missing somente se aplicável e autorizado", "projeto, sessão, workflow e plano",
             "preserve as evidências", "estado isolado", "não autoriza mutação fora do despacho")
    assert all(fragment in line for fragment in terms)
    codegraph = CKG_AGENT.read_text(encoding="utf-8")
    assert "reutilizar a base existente" in codegraph and "no mesmo lote inicial" in codegraph
    assert "somente quando a capability e o escopo autorizarem" in codegraph and "sem escrever" in codegraph


def test_post_write_diagnostics_are_grouped_and_authorized():
    prompt = (REPO_ROOT / ".github/prompts/implement.prompt.md").read_text(encoding="utf-8")
    rule = next(item for item in prompt.splitlines() if "Validação agrupada (R-051" in item)
    assert "get_errors" in rule and "uma única vez" in rule and "filePaths" in rule
    assert "todos os arquivos do lote autorizado" in rule
    assert "por arquivo editado" not in prompt
    assert "diagnóstico permitido pelo plano" in rule and "registre a limitação" in rule
    batch = EFFICIENT_BATCH_SKILL.read_text(encoding="utf-8")
    assert "Node.js/Python" not in batch and "I/O em sandbox segue JavaScript" in batch
    assert "CLI do ecossistema só podem ser invocadas quando autorizadas" in batch
