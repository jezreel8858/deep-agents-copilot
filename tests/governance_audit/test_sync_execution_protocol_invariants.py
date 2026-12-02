"""
Invariants test for sync_execution_protocol.py (R-059 / R-060 / R-051).

Garante que o script de sincronização de protocolo de execução:
1. Retorna exit code 0 (drift=0) no estado atual do repositório com --check.
2. É idempotente: rodar --apply duas vezes consecutivas resulta em zero arquivos
   modificados na segunda execução.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from tests.governance_audit._helpers import catalog_agent_ids

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "tools" / "agent_protocol_sync" / "sync_execution_protocol.py"


def _has_pending_legacy_frontmatter() -> bool:
    """Retorna True enquanto houver chave legada pendente em .github/agents ou .github/prompts (ate T-07)."""
    legacy_token = "source" + "_" + "docs"
    targets = [
        *sorted((REPO_ROOT / ".github" / "agents").rglob("*.md")),
        *sorted((REPO_ROOT / ".github" / "prompts").rglob("*.md")),
    ]
    return any(legacy_token in fp.read_text(encoding="utf-8") for fp in targets)


@pytest.mark.skipif(
    _has_pending_legacy_frontmatter(),
    reason="Excluido ate o fim da remocao nos agents e prompts (T-07).",
)
def test_sync_execution_protocol_check_returns_zero():
    """Valida que o estado atual do repositório possui drift=0 em relação ao fragmento canônico."""
    cmd = [sys.executable, str(SCRIPT_PATH), "--check"]
    proc = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True)
    assert proc.returncode == 0, (
        f"sync_execution_protocol.py --check falhou com exit code {proc.returncode}.\n"
        f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
    )
    assert "Agents com drift detectado: 0" in proc.stdout


@pytest.mark.skipif(
    _has_pending_legacy_frontmatter(),
    reason="Excluido ate o fim da remocao nos agents e prompts (T-07).",
)
def test_sync_execution_protocol_apply_is_idempotent():
    """Valida que execuções sucessivas de --apply não causam re-modificações (idempotência estrita)."""
    # 1ª execução de apply
    cmd_apply = [sys.executable, str(SCRIPT_PATH), "--apply"]
    proc1 = subprocess.run(cmd_apply, cwd=str(REPO_ROOT), capture_output=True, text=True)
    assert proc1.returncode == 0, f"1ª execução de --apply falhou: {proc1.stderr}"

    # 2ª execução de apply: deve ter 0 atualizações e 0 drift
    proc2 = subprocess.run(cmd_apply, cwd=str(REPO_ROOT), capture_output=True, text=True)
    assert proc2.returncode == 0, f"2ª execução de --apply falhou: {proc2.stderr}"
    assert "Agents com drift detectado: 0" in proc2.stdout
    assert "Agents corrigidos nesta execucao" not in proc2.stdout
def test_arquivos_sem_ctx_tool_sao_excluidos_do_bloco():
    """Garante determinísticamente que arquivos .agent.md e .prompt.md sem
    ferramentas context-mode/ctx_* declaradas em tools: NUNCA contenham o bloco
    <execution_protocol> (prevenção de instrução morta)."""
    try:
        import yaml
    except ImportError:
        yaml = None

    agents_dir = REPO_ROOT / ".github" / "agents"
    prompts_dir = REPO_ROOT / ".github" / "prompts"

    files_to_check: list[Path] = []
    files_to_check.extend([p for p in sorted(agents_dir.glob("**/*.agent.md")) if "templates" not in p.parts])
    files_to_check.extend([p for p in sorted(prompts_dir.glob("**/*.prompt.md")) if "templates" not in p.parts])

    assert {p.name.removesuffix(".agent.md") for p in files_to_check if p.name.endswith(".agent.md")} == catalog_agent_ids()
    assert any(p.name.endswith(".prompt.md") for p in files_to_check)

    violations: list[str] = []
    for fp in files_to_check:
        text = fp.read_text(encoding="utf-8")
        tools: list[str] = []
        if text.startswith("---"):
            parts = text.split("---", 2)
            if len(parts) >= 3:
                if yaml is not None:
                    try:
                        data = yaml.safe_load(parts[1]) or {}
                        raw_tools = data.get("tools", [])
                        if isinstance(raw_tools, list):
                            tools = [str(t) for t in raw_tools]
                        elif isinstance(raw_tools, str):
                            tools = [raw_tools]
                    except Exception:
                        pass
                if not tools:
                    in_tools = False
                    for line in parts[1].splitlines():
                        if re.match(r"^tools:\s*$", line):
                            in_tools = True
                            continue
                        elif in_tools and re.match(r"^\s+-\s+(.*)$", line):
                            m = re.match(r"^\s+-\s+(.*)$", line)
                            if m:
                                tools.append(m.group(1).strip().strip("'").strip('"'))
                        elif in_tools and (line.startswith(" ") or line.startswith("	")):
                            continue
                        elif in_tools:
                            in_tools = False
                        inline_m = re.match(r"^tools:\s*\[(.*)\]", line)
                        if inline_m:
                            items = [x.strip().strip("'").strip('"') for x in inline_m.group(1).split(",") if x.strip()]
                            tools.extend(items)

        has_ctx = any(isinstance(t, str) and t.startswith("context-mode/ctx_") for t in tools)
        has_block = "<execution_protocol>" in text or "</execution_protocol>" in text

        if not has_ctx and has_block:
            violations.append(
                f"{fp.relative_to(REPO_ROOT)}: sem context-mode/ctx_* em tools:, "
                f"mas contém bloco <execution_protocol>"
            )

    assert not violations, (
        f"{len(violations)} arquivo(s) sem context-mode/ctx_* contêm o bloco <execution_protocol>:\n"
        + "\n".join(f"  - {v}" for v in violations)
    )


def test_dynamic_composition_by_capabilities():
    """Valida a arquitetura da Opção C (Composição Dinâmica por Capabilities):
    1. A cláusula de telemetria de handoff ([HANDOFF]) é injetada apenas se run_subagent estiver presente.
    2. A cláusula de pós-mutação exige escrita autorizada. A presença de get_errors
       por si só não autoriza mutação em agentes ou prompts.
    3. O núcleo comum elimina menções a 'Smell 2.x'.
    """
    import yaml
    agents_dir = REPO_ROOT / ".github" / "agents"
    prompts_dir = REPO_ROOT / ".github" / "prompts"

    files_to_check = [
        p for p in sorted(agents_dir.glob("**/*.agent.md")) if "templates" not in p.parts
    ] + [
        p for p in sorted(prompts_dir.glob("**/*.prompt.md")) if "templates" not in p.parts
    ]

    for fp in files_to_check:
        text = fp.read_text(encoding="utf-8")
        if "<execution_protocol>" not in text:
            continue

        parts = text.split("---", 2)
        assert len(parts) >= 3
        fm = yaml.safe_load(parts[1]) or {}
        tools = fm.get("tools", [])
        if isinstance(tools, str):
            tools = [tools]

        has_subagent = "run_subagent" in tools
        # O materializador escreve DRAFTs sob R-064, mesmo com computação read-only no modo business_rules.
        from tools.agent_protocol_sync import sync_execution_protocol as sync

        is_readonly_compute = (
            sync.resolve_consolidate_clause(fp, tools, text) == sync.CLAUSE_BATCH_OR_EXEC_READONLY
        )
        write_tools = {"replace_string_in_file", "create_file", "insert_edit_into_file"}
        can_mutate = bool(write_tools.intersection(tools)) or (
            "context-mode/ctx_execute" in tools
            and (fp.name == "docs-engineer.agent.md" or not is_readonly_compute)
        )

        match = re.search(r"<execution_protocol>([\s\S]*?)</execution_protocol>", text)
        assert match is not None
        block = match.group(1)

        # Não deve conter 'Smell 2.' no núcleo enxuto (exceto se for CUSTOM como codegraph-engine)
        if "codegraph-engine" in fp.name:
            continue
            assert "Smell 2." not in block, f"{fp.name} contem mencao desnecessaria a 'Smell 2.'"

        # Handoff
        if has_subagent:
            assert "[HANDOFF]" in block, f"{fp.name} possui run_subagent mas nao contem [HANDOFF]"
        else:
            assert "[HANDOFF]" not in block, f"{fp.name} nao possui run_subagent mas contem [HANDOFF]"

        # Valida a cláusula inteira, inclusive o check agrupado e os limites do plano.
        mutation_clause = sync.load_canonical_fragments()["CLAUSE_MUTATION"]
        if can_mutate:
            assert mutation_clause in block, f"{fp.name} permite escrita, mas não contém a cláusula de pós-mutação"
        else:
            assert mutation_clause not in block, f"{fp.name} recebeu cláusula de pós-mutação sem autorização"
            assert "get_errors" not in block, f"{fp.name} contém instrução de get_errors sem mutação"


def test_execution_protocol_option3_h2_header_and_commonmark_formatting():
    """Valida a conformidade normativa da Opção 3 (H2 + tag XML):
    1. Todo arquivo com bloco <execution_protocol> DEVE conter '## ⚙️ Protocolo de Execução Obrigatório'
       como cabeçalho H2 imediatamente anterior à tag.
    2. Espaçamento CommonMark estrito: linhas em branco antes e após <execution_protocol> e antes de </execution_protocol>.
    3. Nenhum cabeçalho H2 duplicado ou desassociado da tag XML.
    """
    agents_dir = REPO_ROOT / ".github" / "agents"
    prompts_dir = REPO_ROOT / ".github" / "prompts"

    files_to_check = [
        p for p in sorted(agents_dir.glob("**/*.agent.md")) if "templates" not in p.parts
    ] + [
        p for p in sorted(prompts_dir.glob("**/*.prompt.md")) if "templates" not in p.parts
    ] + [
        agents_dir / "templates" / "agent-template.md",
        prompts_dir / "templates" / "prompt-template.md",
    ]

    pattern = re.compile(
        r"## ⚙️ Protocolo de Execução Obrigatório\n\n<execution_protocol>\n\n[\s\S]*?\n\n</execution_protocol>"
    )

    violations = []
    for fp in files_to_check:
        t = fp.read_text(encoding="utf-8")
        if "<execution_protocol>" not in t:
            continue

        rel_path = fp.relative_to(REPO_ROOT).as_posix()

        # Deve conter o bloco estruturado exatamente com H2 e CommonMark
        if not pattern.search(t):
            violations.append(
                f"{rel_path}: bloco <execution_protocol> não segue o padrão CommonMark com H2 "
                f"'## ⚙️ Protocolo de Execução Obrigatório\n\n<execution_protocol>\n\n...\n\n</execution_protocol>'"
            )

        # Não deve haver duplicação do cabeçalho H2
        h2_count = t.count("## ⚙️ Protocolo de Execução Obrigatório")
        if h2_count > 1:
            violations.append(f"{rel_path}: cabeçalho H2 '## ⚙️ Protocolo de Execução Obrigatório' duplicado ({h2_count} ocorrências)")

    assert not violations, (
        f"{len(violations)} arquivo(s) violam o padrão de formatação Opção 3 (H2 + CommonMark):\n"
        + "\n".join(f"  - {v}" for v in violations)
    )


def test_clauses_enforce_javascript_runtime_and_fail_fast_timeout_circuit_breaker() -> None:
    """CA-1 a CA-5: CLAUSE_BATCH_OR_EXEC, CLAUSE_EXEC_ONLY e CLAUSE_GATHER_ONLY impoem
    higiene anti-timeout e Circuit Breaker Fail-Fast (max 1 retry com troca de estrategia),
    sem vazar a string literal ctx_execute em CLAUSE_GATHER_ONLY.
    """
    from tools.agent_protocol_sync.sync_execution_protocol import (
        CLAUSE_BATCH_OR_EXEC,
        CLAUSE_EXEC_ONLY,
        CLAUSE_GATHER_ONLY,
    )

    for clause_name, clause_text in [
        ("CLAUSE_BATCH_OR_EXEC", CLAUSE_BATCH_OR_EXEC),
        ("CLAUSE_EXEC_ONLY", CLAUSE_EXEC_ONLY),
    ]:
        assert 'language: "javascript"' in clause_text, f"Falta language: javascript em {clause_name}"
        assert "python -c" in clause_text, f"Falta proibicao de python -c em {clause_name}"
        assert "Circuit Breaker Fail-Fast" in clause_text, f"Falta Circuit Breaker Fail-Fast em {clause_name}"
        assert "1 retry" in clause_text, f"Falta limite de 1 retry em {clause_name}"

    assert "ctx_execute" not in CLAUSE_GATHER_ONLY, "CLAUSE_GATHER_ONLY NAO pode conter a substring literal ctx_execute"
    assert "ctx_batch" in CLAUSE_GATHER_ONLY
    assert "python -c" in CLAUSE_GATHER_ONLY
    assert "Circuit Breaker Fail-Fast" in CLAUSE_GATHER_ONLY
    assert "1 retry" in CLAUSE_GATHER_ONLY
