# Sincronizacao de execution_protocol
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

REPO_ROOT = Path(__file__).resolve().parents[2]
FRAGMENT_PATH = Path(__file__).resolve().parent / "_execution-protocol-fragment.md"
ROLES_PATH = Path(__file__).resolve().parent / "protocol_roles.json"
AGENTS_DIR = REPO_ROOT / ".github" / "agents"
PROMPTS_DIR = REPO_ROOT / ".github" / "prompts"

CLAUSE_BATCH_OR_EXEC = "Se a tarefa envolver 2 (dois) ou mais arquivos ou comandos, é TERMINANTEMENTE PROIBIDO disparar chamadas unitárias de `ctx_execute` por alvo no chat. Use compulsoriamente `ctx_batch(commands, queries)` OU script iterativo consolidado em `ctx_execute`. No `ctx_execute`, use obrigatoriamente `language: \"javascript\"` (`fs`/`path` nativos do Node.js) para I/O, inspeção e mutação de arquivos (proibido `language: \"python\"` ou `python -c` para I/O, evitando bloqueio do `python.exe` pelo Windows Defender/AMSI); em `ctx_batch`, use apenas comandos shell leves com escopo restrito (proibido `python -c` inline ou varreduras recursivas irrestritas). Em caso de timeout (`ETIMEDOUT`/`timed out`/`taskkill`), aplica-se **Circuit Breaker Fail-Fast**: tolerância zero para repetir a mesma chamada/runtime — máximo de **1 retry** exigindo troca obrigatória de estratégia (migrar para `language: \"javascript\"` puro com `fs` ou reduzir o lote); no 2º timeout, aborte novos spawns e reporte em formato Compact Error Reporting (R-020)."

CLAUSE_BATCH_OR_EXEC_READONLY = "Se a tarefa envolver 2 (dois) ou mais arquivos ou comandos, é TERMINANTEMENTE PROIBIDO disparar chamadas unitárias de `ctx_execute` por alvo no chat. Use compulsoriamente `ctx_batch(commands, queries)` OU script iterativo consolidado em `ctx_execute`. No `ctx_execute`, use obrigatoriamente `language: \"javascript\"` (`fs`/`path` nativos do Node.js) **exclusivamente em modo Read-Only** para leitura, parsing, contagem e agregação em memória (é TERMINANTEMENTE PROIBIDO invocar `fs.writeFileSync`, `fs.appendFileSync`, `fs.unlinkSync`, `fs.rmSync` ou mutar arquivos em disco, e proibido `language: \"python\"` ou `python -c` para I/O, evitando bloqueio do `python.exe` pelo Windows Defender/AMSI); em `ctx_batch`, use apenas comandos shell leves com escopo restrito (proibido `python -c` inline ou varreduras recursivas irrestritas). Em caso de timeout (`ETIMEDOUT`/`timed out`/`taskkill`), aplica-se **Circuit Breaker Fail-Fast**: tolerância zero para repetir a mesma chamada/runtime — máximo de **1 retry** exigindo troca obrigatória de estratégia (migrar para `language: \"javascript\"` puro com `fs` Read-Only ou reduzir o lote); no 2º timeout, aborte novos spawns e reporte em formato Compact Error Reporting (R-020)."

CLAUSE_EXEC_ONLY = "Se a tarefa envolver 2 (dois) ou mais arquivos ou comandos, é TERMINANTEMENTE PROIBIDO disparar chamadas unitárias de `ctx_execute` por alvo no chat. Use compulsoriamente script iterativo consolidado em `ctx_execute`. No `ctx_execute`, use obrigatoriamente `language: \"javascript\"` (`fs`/`path` nativos do Node.js) para I/O, inspeção e mutação de arquivos (proibido `language: \"python\"` ou `python -c` para I/O, evitando bloqueio do `python.exe` pelo Windows Defender/AMSI). Em caso de timeout (`ETIMEDOUT`/`timed out`/`taskkill`), aplica-se **Circuit Breaker Fail-Fast**: tolerância zero para repetir a mesma chamada/runtime — máximo de **1 retry** exigindo troca obrigatória de estratégia (migrar para `language: \"javascript\"` puro com `fs` ou reduzir o escopo); no 2º timeout, aborte novos spawns e reporte em formato Compact Error Reporting (R-020)."

CLAUSE_BATCH_ONLY = "Se a tarefa envolver 2 (dois) ou mais arquivos ou comandos, é TERMINANTEMENTE PROIBIDO disparar chamadas unitárias de busca ou inspeção por alvo no chat. Use compulsoriamente `ctx_batch(commands, queries)` e `ctx_search(queries)` em lote consolidado. Em `ctx_batch`, use apenas comandos shell leves com escopo restrito (proibido `python -c` inline ou varreduras recursivas irrestritas). Em caso de timeout (`ETIMEDOUT`/`timed out`/`taskkill`), aplica-se **Circuit Breaker Fail-Fast**: tolerância zero para repetir a mesma chamada/runtime — máximo de **1 retry** exigindo troca obrigatória de estratégia (reduzir o lote ou usar `ctx_search`); no 2º timeout, aborte novos spawns e reporte em formato Compact Error Reporting (R-020)."

CLAUSE_GATHER_ONLY = CLAUSE_BATCH_ONLY
CLAUSE_SEARCH_ONLY = CLAUSE_BATCH_OR_EXEC

COMPUTE_READONLY_AGENTS: set[str] = {
    "agent-auditor",
    "docs-engineer",
    "codegraph-engine",
    "validate",
    "strategic-review",
}

BLOCK_RE = re.compile(
    r"(?:^## ⚙️ Protocolo de Execução Obrigatório\s*\n+)?<execution_protocol>([\s\S]*?)</execution_protocol>",
    re.MULTILINE,
)


def extract_frontmatter_dict(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) >= 3:
        if yaml is not None:
            try:
                data = yaml.safe_load(parts[1])
                if isinstance(data, dict):
                    return data
            except Exception:
                pass
    return {}


def extract_tools(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return []
    parts = text.split("---", 2)
    if len(parts) >= 3:
        if yaml is not None:
            try:
                data = yaml.safe_load(parts[1]) or {}
                tools = data.get("tools", [])
                if isinstance(tools, list):
                    return [str(t) for t in tools]
                elif isinstance(tools, str):
                    return [tools]
            except Exception:
                pass
        tools: list[str] = []
        in_tools = False
        for line in parts[1].splitlines():
            if re.match(r"^tools:\s*$", line):
                in_tools = True
                continue
            elif in_tools and re.match(r"^\s+-\s+(.*)$", line):
                m = re.match(r"^\s+-\s+(.*)$", line)
                if m:
                    tools.append(m.group(1).strip().strip("'").strip('"'))
            elif in_tools and (line.startswith(" ") or line.startswith("\t")):
                continue
            elif in_tools:
                in_tools = False
            inline_m = re.match(r"^tools:\s*\[(.*)\]", line)
            if inline_m:
                items = [x.strip().strip("'").strip('"') for x in inline_m.group(1).split(",") if x.strip()]
                tools.extend(items)
        return tools
    return []


def is_ctx_eligible(tools: list[str]) -> bool:
    return any(isinstance(t, str) and t.startswith("context-mode/ctx_") for t in tools)


def remove_execution_protocol_block(text: str) -> str:
    pattern_end = re.compile(
        r"\n*(?:^## ⚙️ Protocolo de Execução Obrigatório\s*\n+)?<execution_protocol>[\s\S]*?</execution_protocol>\s*$",
        re.MULTILINE,
    )
    if pattern_end.search(text):
        return pattern_end.sub("\n", text)
    pattern_mid = re.compile(
        r"\n*(?:^## ⚙️ Protocolo de Execução Obrigatório\s*\n+)?<execution_protocol>[\s\S]*?</execution_protocol>\n*",
        re.MULTILINE,
    )
    return pattern_mid.sub("\n\n", text)


def insert_execution_protocol_block(text: str, full_block: str) -> str:
    router_match = re.search(r"\n*(##\s*(?:[^\w\s]\s*)?Retorno ao Router\b[^\n]*)", text)
    if router_match:
        idx = router_match.start()
        before = text[:idx].rstrip()
        after = text[idx:].lstrip("\n")
        return f"{before}\n\n{full_block}\n\n{after}\n"
    else:
        before = text.rstrip()
        return f"{before}\n\n{full_block}\n"


def load_canonical_fragments() -> dict[str, str]:
    text = FRAGMENT_PATH.read_text(encoding="utf-8")
    fragments: dict[str, str] = {}
    sections = ("CORE", "CLAUSE_RECEIPT", "CLAUSE_MUTATION", "CLAUSE_HANDOFF", "CLAUSE_LEAF")
    for sec in sections:
        pattern = re.compile(
            rf"<!-- BEGIN:{sec} -->\s*\n([\s\S]*?)\n<!-- END:{sec} -->"
        )
        m = pattern.search(text)
        if not m:
            raise ValueError(f"Fragmento canonico '{sec}' nao encontrado em {FRAGMENT_PATH}")
        fragments[sec] = m.group(1).strip()
    return fragments


def load_role_map() -> dict[str, str]:
    return json.loads(ROLES_PATH.read_text(encoding="utf-8"))


def find_agent_file(agent_id: str) -> Path | None:
    matches = list(AGENTS_DIR.glob(f"**/{agent_id}.agent.md"))
    return matches[0] if matches else None


def get_prompt_files() -> list[Path]:
    all_files = sorted(PROMPTS_DIR.glob("**/*.prompt.md"))
    return [p for p in all_files if "templates" not in p.parts]


def resolve_consolidate_clause(path: Path, tools: list[str], text: str | None = None) -> str:
    artifact_id = path.name.replace(".agent.md", "").replace(".prompt.md", "")
    content = text if text is not None else path.read_text(encoding="utf-8")
    if "context-mode/ctx_execute" in tools:
        is_readonly = (
                artifact_id in COMPUTE_READONLY_AGENTS
                or "Score 0 (Read-Only)" in content
                or "COMPUTE_READONLY" in content
        )
        if is_readonly:
            return CLAUSE_BATCH_OR_EXEC_READONLY
        return CLAUSE_BATCH_OR_EXEC
    if "context-mode/ctx_batch" in tools:
        return CLAUSE_BATCH_ONLY
    return CLAUSE_SEARCH_ONLY


# Artefatos que nunca sao etapa de pipeline: o router emite o pipeline, a raiz consome
# recibos e prompts utility rodam fora de pipeline (R-068).
RECEIPT_EXEMPT_ARTIFACTS: frozenset[str] = frozenset({"agent-router", "agent-root"})


def emits_step_receipt(path: Path) -> bool:
    artifact_id = path.name.replace(".agent.md", "").replace(".prompt.md", "")
    if artifact_id in RECEIPT_EXEMPT_ARTIFACTS:
        return False
    if path.name.endswith(".prompt.md"):
        return extract_frontmatter_dict(path).get("router_bypass") != "utility"
    return True


def build_execution_protocol_block(path: Path, fragments: dict[str, str], text: str | None = None) -> str:
    tools = extract_tools(path)
    content = text if text is not None else path.read_text(encoding="utf-8")

    clause = resolve_consolidate_clause(path, tools, content)
    is_readonly_compute = clause == CLAUSE_BATCH_OR_EXEC_READONLY
    # O docs-engineer tem autorização de escrita como materializador R-064,
    # embora a cláusula de computação também proteja seu modo business_rules.
    is_plan_materializer = path.name == "docs-engineer.agent.md"
    has_file_write = any(
        tool in tools for tool in ("replace_string_in_file", "create_file", "insert_edit_into_file")
    )
    can_write_in_sandbox = "context-mode/ctx_execute" in tools and (
        not is_readonly_compute or is_plan_materializer
    )
    has_mutation = has_file_write or can_write_in_sandbox
    has_subagent = "run_subagent" in tools

    core_text = fragments["CORE"].replace(CLAUSE_BATCH_OR_EXEC, clause)

    items = [core_text]

    if emits_step_receipt(path):
        items.append(fragments["CLAUSE_RECEIPT"])

    if has_mutation:
        items.append(fragments["CLAUSE_MUTATION"])

    if has_subagent:
        items.append(fragments["CLAUSE_HANDOFF"])
    elif path.name.endswith(".agent.md"):
        # Folha sem run_subagent (delegação plana R-068): só correlação e hidratação.
        items.append(fragments["CLAUSE_LEAF"])


    body = "\n\n".join(items).strip()
    return f"## ⚙️ Protocolo de Execução Obrigatório\n\n<execution_protocol>\n\n{body}\n\n</execution_protocol>"


def expected_protocol_block(file_path: Path, text: str | None = None) -> str:
    fragments = load_canonical_fragments()
    return build_execution_protocol_block(file_path, fragments, text=text)


def sync_prompts(fragments: dict[str, str], apply: bool) -> tuple[list[str], list[str]]:
    drifted: list[str] = []
    updated: list[str] = []

    for pf in get_prompt_files():
        text = pf.read_text(encoding="utf-8")
        tools = extract_tools(pf)
        eligible = is_ctx_eligible(tools)
        m = BLOCK_RE.search(text)

        if not eligible:
            if m is not None:
                drifted.append(f"{pf.name} (remover: nao-elegivel por tools)")
                if apply:
                    new_text = remove_execution_protocol_block(text)
                    pf.write_text(new_text, encoding="utf-8")
                    updated.append(pf.name)
            continue

        expected_block = build_execution_protocol_block(pf, fragments, text=text)

        if m is None:
            drifted.append(pf.name)
            if apply:
                new_text = insert_execution_protocol_block(text, expected_block)
                pf.write_text(new_text, encoding="utf-8")
                updated.append(pf.name)
            continue

        current_full_block = m.group(0).strip()
        if current_full_block == expected_block.strip():
            continue

        drifted.append(pf.name)
        if apply:
            new_text = BLOCK_RE.sub(
                lambda _: expected_block,
                text,
                count=1,
            )
            pf.write_text(new_text, encoding="utf-8")
            updated.append(pf.name)

    return drifted, updated


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Aplica as correcoes de drift nos arquivos.")
    parser.add_argument("--check", action="store_true", help="Modo CI: exit code 1 se houver drift, nao aplica nada.")
    args = parser.parse_args()

    fragments = load_canonical_fragments()
    role_map = load_role_map()

    drifted: list[str] = []
    missing: list[str] = []
    custom_missing_r060: list[str] = []
    updated: list[str] = []

    for agent_id, role in role_map.items():
        af = find_agent_file(agent_id)
        if af is None:
            missing.append(agent_id)
            continue

        text = af.read_text(encoding="utf-8")
        tools = extract_tools(af)
        eligible = is_ctx_eligible(tools)
        m = BLOCK_RE.search(text)

        if not eligible:
            if m is not None:
                drifted.append(f"{agent_id} (remover: nao-elegivel por tools)")
                if args.apply:
                    new_text = remove_execution_protocol_block(text)
                    af.write_text(new_text, encoding="utf-8")
                    updated.append(agent_id)
            continue

        if not m:
            missing.append(agent_id)
            continue

        current_inner_block = m.group(1).strip()
        current_full_block = m.group(0).strip()

        if role == "CUSTOM":
            if "R-060" not in current_inner_block:
                custom_missing_r060.append(agent_id)
            expected_custom = (
                f"## ⚙️ Protocolo de Execução Obrigatório\n\n"
                f"<execution_protocol>\n\n{current_inner_block}\n\n</execution_protocol>"
            )
            if current_full_block != expected_custom:
                drifted.append(f"{agent_id} (atualizar: cabecalho H2 / formatacao CommonMark)")
                if args.apply:
                    new_text = BLOCK_RE.sub(
                        lambda _: expected_custom,
                        text,
                        count=1,
                    )
                    af.write_text(new_text, encoding="utf-8")
                    updated.append(agent_id)
            continue

        expected_block = build_execution_protocol_block(af, fragments, text=text)
        if current_full_block == expected_block.strip():
            continue

        drifted.append(agent_id)
        if args.apply:
            new_text = BLOCK_RE.sub(
                lambda _: expected_block,
                text,
                count=1,
            )
            af.write_text(new_text, encoding="utf-8")
            updated.append(agent_id)

    for af in AGENTS_DIR.glob("**/*.agent.md"):
        if "templates" in af.parts:
            continue
        agent_id = af.name.replace(".agent.md", "")
        if agent_id in role_map:
            continue
        text = af.read_text(encoding="utf-8")
        if BLOCK_RE.search(text):
            drifted.append(f"{agent_id} (remover: fora do role_map)")
            if args.apply:
                new_text = remove_execution_protocol_block(text)
                af.write_text(new_text, encoding="utf-8")
                updated.append(agent_id)

    print(f"Agents mapeados: {len(role_map)}")
    print(f"Agents com drift detectado: {len(drifted)}")
    if drifted:
        for d in drifted:
            print(f"  - {d}")
    if updated:
        print(f"\nAgents corrigidos nesta execucao: {len(updated)}")
        for u in updated:
            print(f"  - {u}")
    if missing:
        print(f"\nAVISO: agents nao encontrados ou sem bloco <execution_protocol>: {len(missing)}")
        for msg in missing:
            print(f"  - {msg}")
    if custom_missing_r060:
        print(f"\nERRO: agents CUSTOM sem marca R-060: {len(custom_missing_r060)}")
        for c in custom_missing_r060:
            print(f"  - {c}")

    prompt_files = get_prompt_files()
    prompts_drifted, prompts_updated = sync_prompts(fragments, apply=args.apply)

    print(f"\nPrompts mapeados: {len(prompt_files)}")
    print(f"Prompts com drift detectado: {len(prompts_drifted)}")
    if prompts_drifted:
        for d in prompts_drifted:
            print(f"  - {d}")
    if prompts_updated:
        print(f"\nPrompts corrigidos nesta execucao: {len(prompts_updated)}")
        for u in prompts_updated:
            print(f"  - {u}")

    if args.check:
        return 1 if (drifted or custom_missing_r060 or prompts_drifted) else 0

    if (drifted or prompts_drifted) and not args.apply:
        print("\nExecute com --apply para corrigir o drift acima.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
