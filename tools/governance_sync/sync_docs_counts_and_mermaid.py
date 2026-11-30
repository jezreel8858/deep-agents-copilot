"""Sincronizador e auditor determinístico de contagens SSOT em Markdown e blocos Mermaid (R-015 / R-033 / R-055 / R-064)."""

from __future__ import annotations

import json
import os
import re
import stat
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence

import yaml

from tools.governance_sync.core import (
    SyncOptions,
    SyncReport,
    compute_unified_diff,
    create_sync_parser,
    parse_sync_options,
)

from tools.governance_sync.workflow_rendering import (
    WorkflowProjectionError,
    load_workflow_documentation,
    plan_workflow_changes,
)

REPO_ROOT = Path(__file__).resolve().parents[2]

MONITORED_MARKDOWN_FILES: tuple[str, ...] = (
    "README.md",
    "docs/repo-map.md",
    "docs/README.md",
    ".github/agents/README.md",
    ".github/skills/README.md",
    ".github/instructions/README.md",
    "docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md",
    "tests/README.md",
)

EXCLUDED_HISTORICAL_PATHS: tuple[str, ...] = (
    "docs/plans/",
    "CHANGELOG.md",
    "docs/adr/",
)

CANONICAL_AGENT_COVERAGE_DOCS: tuple[str, ...] = (
    "README.md",
    ".github/agents/README.md",
)

REMOVED_GHOST_AGENTS: tuple[str, ...] = (
    "refactor-executor",
)

R064_PRE_HITL_WORKFLOW_MERMAID_FILES: tuple[str, ...] = (
    ".github/agents/workflows.md",
    ".github/agents/workflows/workflow-feature-development.md",
    ".github/agents/workflows/workflow-bug-fix.md",
    ".github/agents/workflows/workflow-refactoring.md",
    ".github/agents/workflows/workflow-ui-layout.md",
    ".github/agents/workflows/workflow-framework-migration.md",
    ".github/agents/workflows/workflow-dependency-vulnerability-remediation.md",
    ".github/agents/workflows/workflow-release-readiness.md",
    ".github/agents/workflows/workflow-technical-analysis.md",
    ".github/agents/workflows/workflow-governance-maintenance.md",
)

WORKFLOW_MERMAID_EXEMPTIONS: dict[str, str] = {
    ".github/agents/workflows/workflow-prompt-synthesis.md": (
        "Workflow read-only de síntese de prompt sem Gate R-064 de plano mutativo."
    ),
}

MERMAID_FENCE_RE = re.compile(r"```mermaid\s*\r?\n(.*?)\r?\n```", re.DOTALL)


@dataclass(frozen=True)
class SSOTCounts:
    """Contagens canônicas derivadas dinamicamente das fontes da verdade (SSOT)."""

    total_agent_files: int
    root_agent_files: int
    stack_agent_files: int
    catalog_root_entries: int
    routing_graph_nodes: int
    total_skills: int
    tier1_skills: int
    tier2_skills: int
    tier3_skills: int
    total_canonical_workflows: int
    generic_instructions: int

    def to_dict(self) -> dict[str, int]:
        return asdict(self)


def is_excluded_historical_path(rel_path: str) -> bool:
    """Verifica se o caminho relativo pertence a registros históricos imutáveis."""
    norm = rel_path.replace("\\", "/").lstrip("./")
    for prefix in EXCLUDED_HISTORICAL_PATHS:
        clean_prefix = prefix.replace("\\", "/").lstrip("./")
        if norm == clean_prefix or norm.startswith(clean_prefix):
            return True
    return False


def collect_ssot_counts(
    repo_root: Path = REPO_ROOT, *, workflow_count: int | None = None
) -> SSOTCounts:
    """Deriva dinamicamente todas as contagens SSOT a partir do filesystem e catálogos."""
    agents_dir = repo_root / ".github" / "agents"
    all_agent_files = sorted(agents_dir.rglob("*.agent.md"))
    root_agent_files = sorted(agents_dir.glob("*.agent.md"))
    stack_agent_files = [p for p in all_agent_files if p.parent != agents_dir]

    catalog_path = agents_dir / "catalog.yaml"
    catalog_data = yaml.safe_load(catalog_path.read_text(encoding="utf-8")) or {}
    catalog_agents = catalog_data.get("agents", {})
    catalog_root_entries = len(catalog_agents)

    routing_graph_path = agents_dir / "routing-graph.yaml"
    routing_data = yaml.safe_load(routing_graph_path.read_text(encoding="utf-8")) or {}
    routing_nodes = routing_data.get("nos", {})
    routing_graph_nodes = len(routing_nodes)

    skills_dir = repo_root / ".github" / "skills"
    index_path = skills_dir / ".index.json"
    index_data = json.loads(index_path.read_text(encoding="utf-8"))
    skills_list = index_data.get("skills", [])
    skill_md_files = sorted(skills_dir.glob("*/SKILL.md"))
    total_skills = len(skills_list) if skills_list else len(skill_md_files)

    tier_counts = {1: 0, 2: 0, 3: 0}
    for item in skills_list:
        t = int(item.get("tier", 0))
        if t in tier_counts:
            tier_counts[t] += 1

    if workflow_count is None:
        if "documentacao_workflows" in routing_data:
            workflow_count = len(routing_data["workflows"]) + len(routing_data.get("workflows_auxiliares", []))
        else:
            workflow_count = len(list((agents_dir / "workflows").glob("workflow-*.md")))

    instructions_dir = repo_root / ".github" / "instructions"
    generic_instructions = sorted(instructions_dir.glob("*.instructions.md"))

    return SSOTCounts(
        total_agent_files=len(all_agent_files),
        root_agent_files=len(root_agent_files),
        stack_agent_files=len(stack_agent_files),
        catalog_root_entries=catalog_root_entries,
        routing_graph_nodes=routing_graph_nodes,
        total_skills=total_skills,
        tier1_skills=tier_counts[1],
        tier2_skills=tier_counts[2],
        tier3_skills=tier_counts[3],
        total_canonical_workflows=workflow_count,
        generic_instructions=len(generic_instructions),
    )


def load_catalog_agent_names(repo_root: Path = REPO_ROOT) -> list[str]:
    """Retorna os identificadores de todos os agents listados em .github/agents/catalog.yaml."""
    catalog_path = repo_root / ".github" / "agents" / "catalog.yaml"
    data = yaml.safe_load(catalog_path.read_text(encoding="utf-8")) or {}
    agents = data.get("agents", {})
    if isinstance(agents, dict):
        return sorted(str(k) for k in agents.keys())
    if isinstance(agents, list):
        return sorted(str(item.get("name") or item.get("id")) for item in agents if isinstance(item, dict))
    return []


def _build_count_rules(counts: SSOTCounts) -> list[tuple[str, re.Pattern[str], str]]:
    """Constrói regras contextualizadas (label, regex, replacement) para auditoria e sincronização."""
    return [
        (
            "total_agent_files (.agent.md)",
            re.compile(r"\b(?P<num>\d+)(?P<tail>\s+arquivos\s+`?\.agent\.md`?)"),
            f"{counts.total_agent_files}\\g<tail>",
        ),
        (
            "root_plus_stack_agents (raiz + stacks)",
            re.compile(
                r"\b(?P<root>\d+)(?P<mid>\s+na\s+raiz\s*\+\s*)(?P<stack>\d+)(?P<tail>\s+em\s+`?stacks/[^)\n]*)"
            ),
            f"{counts.root_agent_files}\\g<mid>{counts.stack_agent_files}\\g<tail>",
        ),
        (
            "catalog_root_entries (entradas em catalog.yaml)",
            re.compile(
                r"(?P<head>catalog\.yaml`?\s*\()(?P<num>\d+)(?P<tail>\s+entradas\))"
            ),
            f"\\g<head>{counts.catalog_root_entries}\\g<tail>",
        ),
        (
            "routing_graph_nodes (nós no routing-graph.yaml)",
            re.compile(
                r"\b(?P<num>\d+)(?P<tail>\s+nós\s+no\s+`?routing-graph\.yaml`?)"
            ),
            f"{counts.routing_graph_nodes}\\g<tail>",
        ),
        (
            "routing_graph_nodes_alt (routing-graph.yaml com N nós)",
            re.compile(
                r"(?P<head>routing-graph\.yaml`?\s*(?:\(|com\s+|—\s*|:\s*))(?P<num>\d+)(?P<tail>\s+nós\b)"
            ),
            f"\\g<head>{counts.routing_graph_nodes}\\g<tail>",
        ),
        (
            "total_skills (skills ativas/catalogadas)",
            re.compile(
                r"\b(?P<num>\d+)(?P<tail>\s+skills\s+(?:ativas|catalogadas|em\s+`?\.github/skills/))"
            ),
            f"{counts.total_skills}\\g<tail>",
        ),
        (
            "total_canonical_workflows (workflows canônicos)",
            re.compile(
                r"\b(?P<num>\d+)(?P<tail>\s+workflows\s+canônicos(?!\s+de\s+ponta\s+a\s+ponta)(?:\s+em\s+`?\.github/agents/workflows|\s*\(`?workflow-\*\.md`?\)|\.|,|\s+e\b))"
            ),
            f"{counts.total_canonical_workflows}\\g<tail>",
        ),
    ]


def _plan_markdown_counts(
    repo_root: Path,
    counts: SSOTCounts,
    monitored_files: Sequence[str],
) -> tuple[list[str], dict[str, tuple[bytes, bytes]], list[str], list[str]]:
    rules = _build_count_rules(counts)
    checked: list[str] = []
    updates: dict[str, tuple[bytes, bytes]] = {}
    drift: list[str] = []
    issues: list[str] = []

    for rel_path in monitored_files:
        if is_excluded_historical_path(rel_path):
            continue
        file_path = repo_root / rel_path
        if not file_path.is_file():
            issues.append(f"{rel_path}: arquivo monitorado ausente.")
            continue

        checked.append(rel_path)
        original = file_path.read_bytes()
        current = original.decode("utf-8")
        for label, pattern, replacement in rules:
            for match in pattern.finditer(current):
                matched_text = match.group(0)
                replaced_text = pattern.sub(replacement, matched_text, count=1)
                if matched_text != replaced_text:
                    drift.append(
                        f"{rel_path}: contagem defasada em '{label}' -> "
                        f"encontrado '{matched_text}', esperado '{replaced_text}'."
                    )
            current = pattern.sub(replacement, current)

        for ghost in REMOVED_GHOST_AGENTS:
            if re.search(rf"\b{re.escape(ghost)}\b", current):
                issues.append(f"{rel_path}: referência proibida a agent fantasma removido '{ghost}'.")

        updated = current.encode("utf-8")
        if updated != original:
            updates[rel_path] = (original, updated)

    return checked, updates, drift, issues


def _apply_updates(
    repo_root: Path, changes: dict[str, tuple[bytes, bytes]]
) -> tuple[list[str], list[str]]:
    """Prepara todo o lote antes de substituir destinos, um arquivo por vez."""
    staged: dict[str, Path] = {}
    updated: list[str] = []
    errors: list[str] = []
    rel_path = ""
    try:
        for rel_path, (original, content) in changes.items():
            target = repo_root / rel_path
            if target.is_symlink() or not target.resolve().is_relative_to(repo_root.resolve()):
                raise OSError("destino fora do repositório ou link simbólico")
            if target.read_bytes() != original:
                raise OSError("conteúdo alterado desde o planejamento")
            fd, name = tempfile.mkstemp(prefix=".governance-sync-", dir=target.parent)
            path = staged[rel_path] = Path(name)
            with os.fdopen(fd, "wb") as stream:
                stream.write(content)
            path.chmod(stat.S_IMODE(target.stat().st_mode))
        for rel_path, path in staged.items():
            target = repo_root / rel_path
            if target.read_bytes() != changes[rel_path][0]:
                raise OSError("conteúdo alterado desde o planejamento")
            path.replace(target)
            updated.append(rel_path)
    except OSError as exc:
        errors.append(f"{rel_path}: não foi possível aplicar a sincronização: {exc}")
    finally:
        for path in staged.values():
            try:
                path.unlink(missing_ok=True)
            except OSError as exc:
                errors.append(f"{path}: não foi possível limpar arquivo temporário: {exc}")
    return updated, errors


def check_or_sync_markdown_counts(
    repo_root: Path = REPO_ROOT,
    counts: SSOTCounts | None = None,
    apply: bool = False,
    monitored_files: Sequence[str] = MONITORED_MARKDOWN_FILES,
) -> tuple[list[str], list[str], list[str]]:
    """Verifica (e opcionalmente aplica correções em) arquivos Markdown monitorados."""
    checked, updates, drift, issues = _plan_markdown_counts(
        repo_root, counts if counts is not None else collect_ssot_counts(repo_root), monitored_files
    )
    if not apply:
        return checked, [], drift + issues
    updated, errors = _apply_updates(repo_root, updates)
    return checked, updated, drift + issues + errors


def check_catalog_agent_coverage(
    repo_root: Path = REPO_ROOT,
    coverage_docs: Sequence[str] = CANONICAL_AGENT_COVERAGE_DOCS,
) -> list[str]:
    """Garante que 100% dos agents de catalog.yaml constam nos mapas/tabelas canônicos."""
    catalog_agents = load_catalog_agent_names(repo_root)
    issues: list[str] = []

    for rel_path in coverage_docs:
        doc_path = repo_root / rel_path
        if not doc_path.is_file():
            issues.append(f"{rel_path}: documento de cobertura de agents ausente.")
            continue
        text = doc_path.read_text(encoding="utf-8")
        missing = [
            agent
            for agent in catalog_agents
            if not re.search(rf"(?<![\w-]){re.escape(agent)}(?![\w-])", text)
        ]
        if missing:
            issues.append(
                f"{rel_path}: agents de catalog.yaml ausentes na cobertura documental: {', '.join(missing)}"
            )
        for ghost in REMOVED_GHOST_AGENTS:
            if re.search(rf"(?<![\w-]){re.escape(ghost)}(?![\w-])", text):
                issues.append(
                    f"{rel_path}: agent fantasma removido '{ghost}' ainda listado."
                )

    return issues


def extract_mermaid_blocks(markdown_text: str) -> list[str]:
    """Extrai o conteúdo de todos os blocos ```mermaid ... ``` de um texto Markdown."""
    return [m.group(1) for m in MERMAID_FENCE_RE.finditer(markdown_text)]


def validate_mermaid_block_syntax(block: str) -> list[str]:
    """Executa validação sintática determinística básica sobre um bloco Mermaid."""
    errors: list[str] = []
    stripped = block.strip()
    if not stripped:
        errors.append("bloco Mermaid vazio.")
        return errors

    lines = [ln.strip() for ln in stripped.splitlines() if ln.strip() and not ln.strip().startswith("%%")]
    if not lines:
        errors.append("bloco Mermaid sem declarações válidas.")
        return errors

    header = lines[0]
    valid_headers = (
        "flowchart",
        "graph",
        "sequenceDiagram",
        "stateDiagram",
        "classDiagram",
        "erDiagram",
        "gantt",
        "journey",
        "mindmap",
    )
    if not header.startswith(valid_headers):
        errors.append(f"cabeçalho Mermaid inválido ou desconhecido: '{header}'.")

    if header.startswith(("flowchart", "graph")):
        subgraph_count = len(re.findall(r"^\s*subgraph\b", stripped, flags=re.MULTILINE))
        end_count = len(re.findall(r"^\s*end\b", stripped, flags=re.MULTILINE))
        if subgraph_count != end_count:
            errors.append(f"desbalanceamento subgraph/end: {subgraph_count} subgraph vs {end_count} end.")

    return errors


def _audit_mermaid(
    repo_root: Path, policy: dict[str, bool], planned: dict[str, bytes] | None = None
) -> list[str]:
    issues: list[str] = []
    planned = planned or {}

    for rel_path, requires_critic in policy.items():
        if rel_path in planned:
            text = planned[rel_path].decode("utf-8")
        else:
            file_path = repo_root / rel_path
            if not file_path.is_file():
                issues.append(f"{rel_path}: arquivo de workflow monitorado ausente.")
                continue
            text = file_path.read_text(encoding="utf-8")
        open_mermaid = len(re.findall(r"^\x60\x60\x60mermaid\b", text, flags=re.MULTILINE))
        blocks = extract_mermaid_blocks(text)
        if open_mermaid != len(blocks):
            issues.append(
                f"{rel_path}: fences \x60\x60\x60mermaid desbalanceados "
                f"({open_mermaid} aberturas vs {len(blocks)} blocos fechados)."
            )
        if not blocks:
            issues.append(f"{rel_path}: nenhum bloco \x60\x60\x60mermaid encontrado.")
            continue
        if requires_critic and not any("plan-critic" in block for block in blocks):
            issues.append(
                f"{rel_path}: '@plan-critic' / 'plan-critic' ausente nos blocos Mermaid "
                "(Gate R-064 Pré-HITL)."
            )
        for index, block in enumerate(blocks, start=1):
            for error in validate_mermaid_block_syntax(block):
                issues.append(f"{rel_path} (bloco mermaid #{index}): {error}")

    return issues


def check_workflow_mermaid_blocks(
    repo_root: Path = REPO_ROOT,
    workflow_files: Sequence[str] | None = None,
) -> list[str]:
    """Verifica integridade dos Mermaid e o revisor pré-HITL onde aplicável."""
    if workflow_files is None:
        documentation = load_workflow_documentation(repo_root)
        if documentation is not None:
            return _audit_mermaid(repo_root, documentation.mermaid_policy)
        workflow_files = R064_PRE_HITL_WORKFLOW_MERMAID_FILES
    paths = (path.replace("\\", "/") for path in workflow_files)
    return _audit_mermaid(
        repo_root, {path: True for path in paths if path not in WORKFLOW_MERMAID_EXEMPTIONS}
    )


def run_sync(
    options: SyncOptions | None = None,
    repo_root: Path = REPO_ROOT,
) -> SyncReport:
    """Planeja a sincronização completa antes de alterar arquivos."""
    options = options or SyncOptions(mode="check")
    counts = None
    checked: list[str] = []
    changes: dict[str, tuple[bytes, bytes]] = {}
    drift: list[str] = []
    corrigible: list[str] = []
    updated: list[str] = []
    errors: list[str] = []

    try:
        documentation = load_workflow_documentation(repo_root)
        projections = plan_workflow_changes(repo_root, documentation) if documentation else {}
        counts = collect_ssot_counts(
            repo_root, workflow_count=documentation.workflow_count if documentation else None
        )
        checked, changes, corrigible, count_issues = _plan_markdown_counts(
            repo_root, counts, MONITORED_MARKDOWN_FILES
        )
        drift.extend(count_issues)
        drift.extend(check_catalog_agent_coverage(repo_root))
        if documentation is not None:
            checked.extend(projections)
            for path, (original, content) in projections.items():
                if original != content:
                    changes[path] = (original, content)
                    corrigible.append(f"{path}: regiões de workflows defasadas.")
            planned = {path: content for path, (_, content) in projections.items()}
            errors.extend(_audit_mermaid(repo_root, documentation.mermaid_policy, planned))
        else:
            checked.extend(R064_PRE_HITL_WORKFLOW_MERMAID_FILES)
            drift.extend(check_workflow_mermaid_blocks(repo_root, R064_PRE_HITL_WORKFLOW_MERMAID_FILES))
    except (OSError, UnicodeError, WorkflowProjectionError, yaml.YAMLError, json.JSONDecodeError) as exc:
        errors.append(str(exc))

    if options.is_apply and not errors:
        updated, errors = _apply_updates(repo_root, changes)
        if updated:
            applied = set(updated)
            corrigible = [issue for issue in corrigible if issue.split(":", 1)[0] not in applied]
    drift = corrigible + drift

    all_checked = list(dict.fromkeys(checked))
    report = SyncReport(
        total_scanned=len(all_checked),
        drifted=drift,
        updated=updated,
        errors=errors,
        diffs=[
            compute_unified_diff(original.decode("utf-8"), expected.decode("utf-8"), path)
            for path, (original, expected) in changes.items()
        ] if options.is_dry_run and not errors else [],
    )
    setattr(report, "issues", drift + errors)
    setattr(report, "checked_files", all_checked)
    setattr(report, "updated_files", updated)
    setattr(report, "ssot_counts", counts)
    setattr(report, "exit_code", report.compute_exit_code(options.mode))
    return report


sync_docs_counts_and_mermaid = run_sync


def main(argv: Sequence[str] | None = None) -> int:
    """Ponto de entrada CLI para python -m tools.governance_sync."""
    parser = create_sync_parser(
        "Sincroniza e valida contagens SSOT em Markdown e diagramas Mermaid de workflows."
    )
    options = parse_sync_options(parser, argv)
    report = run_sync(options=options, repo_root=REPO_ROOT)
    report.print_summary("Governance Docs Counts & Mermaid Sync", options.mode)
    return report.compute_exit_code(options.mode)


if __name__ == "__main__":
    sys.exit(main())
