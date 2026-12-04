"""Sincronizador e auditor determinístico de contagens SSOT em Markdown e blocos Mermaid (R-015 / R-033 / R-055 / R-064)."""

from __future__ import annotations

import hashlib
import json
import os
import posixpath
import re
import stat
import subprocess
import sys
import tempfile
import tomllib
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Sequence
from urllib.parse import unquote, urlsplit

import yaml
from jsonschema.exceptions import SchemaError
from jsonschema.validators import validator_for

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
    if norm in ACTIVE_DOCUMENT_INDEXES:
        return False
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


REPO_MAP = "docs/repo-map.md"
INVENTORY_BEGIN = "<!-- governance-sync:begin repo-inventory -->"
INVENTORY_END = "<!-- governance-sync:end repo-inventory -->"


def _repo_entrypoints(repo_root: Path, files: Sequence[str]) -> list[tuple[str, str, str]]:
    """Inventory runnable modules and launches explicitly declared in tracked manifests."""
    entries = []
    for file in sorted(files):
        path = Path(file)
        if path.name not in {"__main__.py", "pyproject.toml", "package.json", "Dockerfile"}:
            continue
        source = repo_root / path
        if not source.is_file():
            continue
        if path.name == "__main__.py" and path.parent != Path("."):
            module = ".".join(path.parent.parts)
            entries.append((file, "Módulo Python", f"python -m {module}"))
        elif path.name == "pyproject.toml":
            project = tomllib.loads(source.read_text(encoding="utf-8")).get("project", {})
            for key in ("scripts", "gui-scripts"):
                for name, target in project.get(key, {}).items():
                    entries.append((file, key, f"{name} → {target}"))
        elif path.name == "package.json":
            package = json.loads(source.read_text(encoding="utf-8"))
            binaries = package.get("bin") or {}
            if isinstance(binaries, str):
                binaries = {package["name"]: binaries}
            for name, target in binaries.items():
                entries.append((file, "bin Node.js", f"{name} → {target}"))
            start = package.get("scripts", {}).get("start")
            if start:
                entries.append((file, "script de início Node.js", start))
        elif path.name == "Dockerfile":
            continued = ""
            for raw_line in source.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                if line.endswith("\\"):
                    continued += line[:-1].rstrip() + " "
                    continue
                instruction, _, command = (continued + line).partition(" ")
                continued = ""
                if instruction.upper() in {"ENTRYPOINT", "CMD"}:
                    entries.append((file, instruction.upper(), command))
    return sorted(entries)


def _repo_inventory(repo_root: Path, counts: SSOTCounts) -> list[str]:
    files = _git_report_paths(repo_root, "--cached")
    inventory = [
        ("Agentes", counts.total_agent_files),
        ("Skills", counts.total_skills),
        ("Workflows canônicos", counts.total_canonical_workflows),
        ("Instructions genéricas", counts.generic_instructions),
        ("Prompts", sum(p.endswith(".prompt.md") for p in files)),
        ("Schemas JSON", sum(p.endswith(".schema.json") for p in files)),
        ("Manifestos de componentes", sum(Path(p).name in {"pyproject.toml", "package.json"}
                                         for p in files)),
    ]
    paths = {Path(p).parts[0] for p in files if len(Path(p).parts) > 1}
    return [
        "| Inventário | Total |",
        "|---|---:|",
        *(f"| {category} | {count} |" for category, count in inventory),
        "",
        "Diretórios de primeiro nível no índice Git: " + ", ".join(f"`{p}/`" for p in sorted(paths)) + ".",
        "",
        "A lista cobre caminhos versionados. Configurações locais, saídas de runtime e caminhos",
        "opcionais devem ser identificados por sua documentação ou regras de ignore.",

        "",
        "| Fonte versionada | Tipo de entrypoint | Comando ou destino |",
        "|---|---|---|",
        *(f"| `{source}` | {kind} | `{target.replace('|', '&#124;')}` |"
          for source, kind, target in _repo_entrypoints(repo_root, files)),
    ]


def _project_repo_inventory(
    repo_root: Path, content: bytes, counts: SSOTCounts
) -> bytes:
    text = content.decode("utf-8")
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == INVENTORY_BEGIN]
    stops = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == INVENTORY_END]
    if len(starts) != 1 or len(stops) != 1 or starts[0] >= stops[0]:
        raise ValueError(f"{REPO_MAP}: marcadores de inventário inválidos ou duplicados")
    start, stop = starts[0], stops[0]
    eol = "\r\n" if lines[start].endswith("\r\n") else "\n"
    inventory = eol.join(["", *_repo_inventory(repo_root, counts), ""]) + eol
    return ("".join(lines[:start + 1]) + inventory + "".join(lines[stop:])).encode("utf-8")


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
        repo_map = repo_root / REPO_MAP
        if repo_map.is_file():
            previous, planned = changes.get(REPO_MAP, (None, None))
            if previous is None:
                previous = planned = repo_map.read_bytes()
            projection = _project_repo_inventory(repo_root, planned, counts)
            if projection != planned:
                changes[REPO_MAP] = (previous, projection)
                corrigible.append(f"{REPO_MAP}: inventário gerado defasado.")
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
    except (OSError, ValueError, subprocess.CalledProcessError, WorkflowProjectionError, yaml.YAMLError) as exc:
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


ACTIVE_DOCUMENT_INDEXES = frozenset({
    "docs/plans/README.md", "docs/plans/implementation/README.md", "docs/adr/README.md",
})
DOCUMENT_LIFECYCLES = frozenset({"draft", "active", "deprecated", "superseded", "historical"})


def document_lifecycle(path: str, content: str = "") -> tuple[str, tuple[str, ...]]:
    """Resolve a vigência e registra problemas sem promover metadados inválidos."""
    path = path.replace("\\", "/").removeprefix("./")
    parts = Path(path).parts
    canonical = path in ACTIVE_DOCUMENT_INDEXES or path in MONITORED_MARKDOWN_FILES
    if is_excluded_historical_path(path) or path.startswith("docs/archive/"):
        default = "historical"
    elif any(part.lower() in {"templates", "fixtures", "examples"} for part in parts[:-1]):
        default = "example"
    else:
        default = "active"

    metadata, error = _document_metadata(content)
    if error:
        return default, (error,)
    lifecycle = metadata.get("document_lifecycle", metadata.get("lifecycle"))
    if lifecycle is None:
        return default, ()
    if not isinstance(lifecycle, str) or lifecycle not in DOCUMENT_LIFECYCLES:
        return default, ("vigência inválida",)
    if canonical and lifecycle != "active":
        return default, ("fonte vigente declarada com vigência incompatível",)
    if default in {"historical", "example"}:
        return default, ()
    if lifecycle == "superseded" and not metadata.get("superseded_by"):
        return lifecycle, ("documento substituído sem sucessor",)
    return lifecycle, ()


REPORT_LIMITS = [
    "sintaxe Markdown complexa e classificação semântica de links e âncoras",
    "classificação normativa, sucessão e cobertura de consumidores",
    "regeneração e consumidores dos artefatos candidatos",
]

INLINE_DOCUMENT_LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\((?P<target><[^>\n]+>|[^\s()]+)")
REFERENCE_DOCUMENT_LINK = re.compile(r"^ {0,3}\[[^\]\n]+\]:\s*(?P<target><[^>\n]+>|\S+)")
WINDOWS_PATH = re.compile(r"^[A-Za-z]:[/\\]|^\\\\")
LINE_ANCHOR = re.compile(r"L(\d+)(?:-L(\d+))?$")
CODE_FENCE = re.compile(r"^ {0,3}(?P<fence>`{3,}|~{3,})")


def _markdown_prose(text: str):
    fence = ""
    for line_number, line in enumerate(text.splitlines(), 1):
        marker = CODE_FENCE.match(line)
        if marker:
            run = marker["fence"]
            if not fence:
                fence = run
            elif run.startswith(fence) and not line[marker.end():].strip():
                fence = ""
            continue
        if not fence and not line.startswith(("    ", "\t")):
            yield line_number, line


def _invalid_json_schema(data: bytes) -> bool:
    try:
        schema = json.loads(data.decode("utf-8-sig"))
        if not isinstance(schema, (dict, bool)):
            return True
        validator_for(schema).check_schema(schema)
    except (UnicodeError, json.JSONDecodeError, SchemaError):
        return True
    return False


def _reference_problem(
    repo_root: Path, source: str, target: str, tracked: set[str],
    read_source: Callable[[str], bytes],
) -> tuple[str, str, bool] | None:
    decoded = unquote(target.strip("<>"))
    if decoded.lower().startswith("file:") or WINDOWS_PATH.match(decoded):
        return "environment_absolute_link", decoded, True
    if decoded.startswith("//"):
        return None
    if decoded.startswith("/"):
        return "environment_absolute_link", decoded, True
    if re.match(r"^\.\.\./.*<[A-Za-z][\w-]*>", decoded):
        return None
    try:
        parsed = urlsplit(target.strip("<>"))
    except ValueError:
        return "invalid_link_syntax", decoded, False
    if parsed.scheme or not (parsed.path or parsed.fragment):
        return None
    relative = unquote(parsed.path)
    if "\\" in relative:
        return "nonportable_path_separator", decoded, False
    detail = posixpath.normpath(posixpath.join(posixpath.dirname(source), relative)) if relative else source
    if detail == ".." or detail.startswith("../") or relative.startswith("/"):
        return "link_outside_checkout", decoded, True
    lexical = repo_root / detail
    try:
        destination = lexical.resolve()
        if not destination.is_relative_to(repo_root):
            return "unsafe_link_destination", detail, True
        if not destination.exists():
            return "unresolved_relative_link", detail, False
        if detail not in tracked and not any(p.startswith(detail + "/") for p in tracked):
            return "local_only_destination", detail, False
        if destination.is_file() and destination.name.endswith(".schema.json"):
            if _invalid_json_schema(read_source(detail)):
                return "invalid_json_schema", detail, True
        if not parsed.fragment:
            return None
        if not destination.is_file():
            return None
        fragment = unquote(parsed.fragment)
        match = LINE_ANCHOR.fullmatch(fragment)
        if match:
            start = int(match[1])
            end = int(match[2] or match[1])
            if not 1 <= start <= end <= len(read_source(detail).splitlines()):
                return "invalid_line_anchor", f"{detail}#{fragment}", True
        elif destination.suffix.lower() == ".md":
            headings = set()
            repeats: dict[str, int] = {}
            content = read_source(detail).decode("utf-8-sig")
            for _, line in _markdown_prose(content):
                title = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
                if title:
                    slug = re.sub(r"[^\w -]", "", title[1].lower()).replace(" ", "-")
                    count = repeats.get(slug, 0)
                    repeats[slug] = count + 1
                    headings.add(f"{slug}-{count}" if count else slug)
            explicit = set(re.findall(r"(?:id|name)=[\"']([^\"']+)[\"']", content))
            if fragment not in headings | explicit:
                return "unresolved_markdown_anchor", f"{detail}#{fragment}", False
    except (OSError, UnicodeError, ValueError, RuntimeError):
        return "unreadable_link_destination", detail, False
    return None


def _document_link_candidates(repo_root: Path, path: str, text: str, tracked: set[str],
                              read_source: Callable[[str], bytes]):
    for line_number, line in _markdown_prose(text):
        matches = [*INLINE_DOCUMENT_LINK.finditer(line), *REFERENCE_DOCUMENT_LINK.finditer(line)]
        for match in matches:
            target = match["target"]
            problem = _reference_problem(repo_root, path, target, tracked, read_source)
            if problem:
                yield line_number, target, *problem


def _git_report_paths(repo_root: Path, *args: str) -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z", *args],
        cwd=repo_root,
        check=True,
        capture_output=True,
    )
    return sorted(set(result.stdout.decode("utf-8").split("\0")) - {""})


ENTITY_REFERENCES = {
    "agent": re.compile(r"`@([a-z][a-z0-9]*-[a-z0-9-]+)`"),
    "mode": re.compile(r"(?<![\w@])@([a-z][a-z0-9-]+)(?::([a-z][a-z0-9_:-]+)|`?\s+\(modo\s+`?([a-z][a-z0-9_:-]+)`?\))"),
    "workflow": re.compile(r"`(WORKFLOW-[A-Z0-9-]+)`"),
    "skill": re.compile(r"`(?:\.github/)?skills/([a-z][a-z0-9-]+)(?:/SKILL\.md)?`"),
}


def _reference_entities(
    tracked: set[str], read_source: Callable[[str], bytes], errors: list[dict]
) -> dict[str, set[str]]:
    definitions: dict[str, set[str]] = {}

    def unavailable(source: str, coverage: list[str], reason: str, detail: str = "") -> None:
        errors.append({"source": source, "coverage": coverage, "reason": reason,
                       "detail": detail, "status": "UNKNOWN"})

    def required(source: str, coverage: list[str], loader):
        if source not in tracked:
            unavailable(source, coverage, "source_not_versioned")
            return None
        try:
            payload = read_source(source)
        except FileNotFoundError:
            unavailable(source, coverage, "source_missing")
            return None
        except (OSError, RuntimeError, ValueError):
            unavailable(source, coverage, "source_read_error")
            return None
        try:
            data = loader(payload.decode("utf-8-sig"))
        except (UnicodeError, ValueError, yaml.YAMLError):
            unavailable(source, coverage, "source_parse_error")
            return None
        if not isinstance(data, dict):
            unavailable(source, coverage, "invalid_source_structure")
            return None
        return data

    def physical(source: str, coverage: list[str], path: str) -> bool:
        if path not in tracked:
            unavailable(source, coverage, "definition_not_versioned", path)
            return False
        try:
            data = read_source(path)
            if not data.decode("utf-8-sig").strip():
                raise ValueError("definition empty")
        except (OSError, UnicodeError, ValueError):
            unavailable(source, coverage, "definition_unreadable_or_empty", path)
            return False
        return True

    catalog = ".github/agents/catalog.yaml"
    coverage = ["agent", "mode"]
    data = required(catalog, coverage, yaml.safe_load)
    if data is not None:
        entries = data.get("agents")
        if not isinstance(entries, dict) or not entries:
            unavailable(catalog, coverage, "invalid_agents_mapping")
        else:
            definitions["agent"], definitions["mode"] = set(), set()
            for name, entry in sorted(entries.items(), key=lambda item: str(item[0])):
                if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9-]*", name) or not isinstance(entry, dict):
                    unavailable(catalog, coverage, "invalid_agent_entry", str(name))
                    continue
                mode_map = entry.get("modes")
                if mode_map is not None and (not isinstance(mode_map, dict) or
                                             any(not isinstance(mode, str) for mode in mode_map)):
                    unavailable(catalog, ["mode"], "invalid_mode_mapping", name)
                    mode_map = {}
                if physical(catalog, coverage, f".github/agents/{name}.agent.md"):
                    definitions["agent"].add(name)
                    definitions["mode"].update(f"{name}:{mode}" for mode in mode_map or {})

    graph = ".github/agents/routing-graph.yaml"
    coverage = ["workflow"]
    data = required(graph, coverage, yaml.safe_load)
    if data is not None:
        workflows = data.get("workflows")
        auxiliary = data.get("workflows_auxiliares", [])
        if not isinstance(workflows, list) or not workflows or not isinstance(auxiliary, list):
            unavailable(graph, coverage, "invalid_workflow_lists")
        else:
            definitions["workflow"] = set()
            for item in workflows + auxiliary:
                name = item.get("id") if isinstance(item, dict) else None
                if not isinstance(name, str) or not re.fullmatch(r"WORKFLOW-[A-Z0-9-]+", name):
                    unavailable(graph, coverage, "invalid_workflow_entry")
                    continue
                if physical(graph, coverage, f".github/agents/workflows/{name.lower()}.md"):
                    definitions["workflow"].add(name)

    index = ".github/skills/.index.json"
    coverage = ["skill"]
    data = required(index, coverage, json.loads)
    if data is not None:
        skills = data.get("skills")
        if not isinstance(skills, list) or not skills:
            unavailable(index, coverage, "invalid_skill_list")
        else:
            definitions["skill"] = set()
            for item in skills:
                name = item.get("name") if isinstance(item, dict) else None
                path = item.get("path") if isinstance(item, dict) else None
                if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", name) or path != f".github/skills/{name}/SKILL.md":
                    unavailable(index, coverage, "invalid_skill_entry", str(name or ""))
                    continue
                if physical(index, coverage, path):
                    definitions["skill"].add(name)
    return definitions


def _document_metadata(text: str) -> tuple[dict, str | None]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return {}, None
    try:
        closing = lines.index("---", 1)
        data = yaml.safe_load("\n".join(lines[1:closing]))
    except (ValueError, yaml.YAMLError):
        return {}, "frontmatter inválido"
    if data is None:
        return {}, None
    if not isinstance(data, dict):
        return {}, "frontmatter deve ser um mapping"
    return data, None


def _declared_normative_sources(text: str, metadata: dict):
    """Yield valid entries and malformed declarations of normative paths."""
    lines = text.splitlines()
    end = lines.index("---", 1) if metadata else 0
    for field in ("source_of_truth", "superseded_by"):
        if field not in metadata:
            continue
        first = next((i for i, line in enumerate(lines[:end], 1)
                      if re.match(rf"^\s*{field}\s*:", line)), 1)
        values = metadata[field]
        if field == "superseded_by" and values is None:
            continue
        if field == "superseded_by":
            values = [values]
        elif not isinstance(values, list):
            yield first, field, lines[first - 1].strip(), "invalid_source_of_truth_type"
            continue
        for value in values:
            if not isinstance(value, str) or not value.strip() or value != value.strip():
                yield first, field, lines[first - 1].strip(), f"invalid_{field}_entry"
                continue
            line = next((i for i, current in enumerate(lines[:end], 1)
                         if i >= first and value in current), first)
            excerpt = value if value in lines[line - 1] else lines[line - 1].strip()
            yield line, value, excerpt, None


def _declared_source_problem(repo_root: Path, value: str, tracked: set[str],
                             read_source: Callable[[str], bytes]) -> str | None:
    path = Path(value)
    if path.is_absolute() or path.drive or WINDOWS_PATH.match(value) or "\\" in value:
        return "invalid_normative_source"
    normalized = posixpath.normpath(value)
    try:
        target = (repo_root / normalized).resolve()
        if not target.is_relative_to(repo_root) or not target.is_file() or normalized not in tracked:
            return "invalid_normative_source"
        data = read_source(normalized)
        if target.suffix.lower() == ".md":
            lifecycle, _ = document_lifecycle(normalized, data.decode("utf-8-sig"))
            if lifecycle != "active":
                return "noncurrent_normative_source"
    except (OSError, UnicodeError, ValueError, RuntimeError):
        return "unreadable_normative_source"
    return None


DOCUMENT_NORMATIVE_RULE = "R-033"
GLOBAL_REFERENCE_CHECKS = frozenset({
    "environment_absolute_link", "link_outside_checkout", "unsafe_link_destination",
    "invalid_line_anchor", "invalid_json_schema",
})


DOCUMENT_FINDING_SEVERITY = {
    "environment_absolute_link": "HIGH",
    "link_outside_checkout": "HIGH",
    "unsafe_link_destination": "HIGH",
    "noncurrent_normative_source": "HIGH",
    "invalid_normative_source": "HIGH",
}


def _document_normative_errors(repo_root: Path, tracked: set[str],
                               read_source: Callable[[str], bytes]) -> list[str]:
    source = repo_root / "CLAUDE.md"
    try:
        if "CLAUDE.md" not in tracked or not source.resolve().is_relative_to(repo_root):
            return ["CLAUDE.md: fonte normativa não versionada ou fora do checkout"]
        text = read_source("CLAUDE.md").decode("utf-8-sig")
    except (OSError, UnicodeError, RuntimeError, ValueError) as exc:
        return [f"CLAUDE.md: fonte normativa indisponível ({type(exc).__name__})"]
    rule = re.escape(DOCUMENT_NORMATIVE_RULE)
    declarations = re.findall(rf"(?m)^- \*\*{rule}\*\*:\s*(\S.*)$", text)
    if len(declarations) != 1:
        return [f"CLAUDE.md: esperada uma única declaração normativa de {DOCUMENT_NORMATIVE_RULE}"]
    return []


def _tracked_ignore_rule(repo_root: Path, path: str, tracked: set[str]) -> tuple[str, str, str] | None:
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", "-v", "-z", "--stdin"],
        cwd=repo_root,
        input=path.encode("utf-8") + b"\0",
        capture_output=True,
    )
    if result.returncode == 1:
        return None
    result.check_returncode()
    source, line, pattern, *_ = result.stdout.decode("utf-8").split("\0")
    if source in tracked and line.isdigit() and not pattern.startswith("!"):
        return source, line, pattern
    return None


def _finding_priority(finding: dict) -> tuple[int, int, int, str]:
    evidence_keys = ("evidence_location", "evidence_excerpt", "evidence_sha256")
    evidence = sum(bool(finding.get(key)) for key in evidence_keys)
    confirmed = finding["status"] == "CONFIRMED" and evidence == len(evidence_keys)
    return (
        int(confirmed),
        DOCUMENT_SEVERITY.get(finding.get("severity"), -1),
        evidence,
        json.dumps(finding, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
    )


def _merge_report_finding(findings: dict[str, dict], candidate: dict) -> None:
    identity = candidate["finding_id"]
    previous = findings.get(identity)
    if previous is None or _finding_priority(candidate) > _finding_priority(previous):
        findings[identity] = candidate


def _local_overlay_template(
    source: str, destination: str, lines: list[str], index: int, tracked: set[str]
) -> str | None:
    """Find explicit R-043 context and a linked versioned template in the same block."""
    if not re.search(r"(?<![\w-])R-043(?![\w-])", lines[index]):
        return None
    end = index + 1
    while end < len(lines) and lines[end].strip():
        end += 1
    for line in lines[index:end]:
        for link in INLINE_DOCUMENT_LINK.finditer(line):
            relative = unquote(link["target"].strip("<>"))
            candidate = posixpath.normpath(posixpath.join(posixpath.dirname(source), relative))
            if candidate in tracked and candidate in {destination + ".example", destination + ".template"}:
                return candidate
    return None


def document_audit_report(repo_root: Path = REPO_ROOT) -> dict:
    """Coleta candidatos documentais do checkout sem alterar arquivos ou o índice."""
    repo_root = repo_root.resolve()
    tracked = _git_report_paths(repo_root, "--cached")
    tracked_set = set(tracked)
    consumed: dict[str, bytes] = {}

    def read_source(relative: str) -> bytes:
        if relative not in consumed:
            target = (repo_root / relative).resolve()
            if not target.is_relative_to(repo_root):
                raise ValueError("documentary input outside checkout")
            consumed[relative] = target.read_bytes()
        return consumed[relative]

    normative_errors = _document_normative_errors(repo_root, tracked_set, read_source)
    overlay_rule_declared = not normative_errors and bool(re.search(
        r"(?m)^- \*\*R-043\*\*:\s*\S", read_source("CLAUDE.md").decode("utf-8-sig")
    ))
    paths = _git_report_paths(repo_root, "--cached", "--others", "--exclude-standard")
    discovery_errors: list[dict] = []
    definitions = _reference_entities(tracked_set, read_source, discovery_errors)
    findings: dict[str, dict] = {}
    documents = []
    lifecycles: dict[str, int] = {}
    unreadable = []

    def record(kind: str, path: str, detail: str, confirmed: bool = False, **evidence) -> None:
        identity = "\0".join((kind, path, detail))
        fid = hashlib.sha256(identity.encode("utf-8")).hexdigest()
        if confirmed:
            evidence.update(severity=DOCUMENT_FINDING_SEVERITY.get(kind, "MEDIUM"),
                            normative_reference=DOCUMENT_NORMATIVE_RULE,
                            finding_type=f"{kind}:{detail}")
        _merge_report_finding(findings, {
            "finding_id": fid,
            "finding_type": kind,
            "status": "CONFIRMED" if confirmed else "UNKNOWN",
            "affected_artifact": path,
            "candidate": detail,
            **evidence,
        })

    for path in paths:
        if not path.lower().endswith(".md"):
            continue
        document = repo_root / path
        try:
            if not document.resolve().is_relative_to(repo_root):
                unreadable.append(path)
                continue
            data = read_source(path)
            content = data.decode("utf-8-sig")
            digest = hashlib.sha256(data).hexdigest()
            lifecycle, problems = document_lifecycle(path, content)
            inferred = document_lifecycle(path)[0]
            metadata, _ = _document_metadata(content)
            lifecycles[lifecycle] = lifecycles.get(lifecycle, 0) + 1
            applicable = path in tracked_set and inferred == "active"
            canonical = applicable and (path in MONITORED_MARKDOWN_FILES or path in ACTIVE_DOCUMENT_INDEXES)
            if applicable or lifecycle == "active":
                documents.append(path)
            for problem in problems:
                excerpt = content.splitlines()[0].strip() if content else ""
                record("document_lifecycle", path, problem, confirmed=applicable and bool(excerpt),
                       evidence_location=f"{path}:1", evidence_excerpt=excerpt,
                       evidence_sha256=digest)
            if inferred == "active":
                for line, prose in _markdown_prose(content):
                    for kind, known in definitions.items():
                        for reference in ENTITY_REFERENCES[kind].finditer(prose):
                            entity = ":".join(group for group in reference.groups() if group)
                            if entity not in known:
                                record(f"unresolved_{kind}_reference", path, entity,
                                       confirmed=canonical,
                                       evidence_location=f"{path}:{line}",
                                       evidence_excerpt=reference[0], evidence_sha256=digest)
            for line, explicit, excerpt, invalid in _declared_normative_sources(content, metadata):
                problem = invalid or _declared_source_problem(repo_root, explicit, tracked_set, read_source)
                if problem:
                    record(problem, path, explicit, confirmed=applicable,
                           evidence_location=f"{path}:{line}",
                           evidence_excerpt=excerpt, evidence_sha256=digest)
            lines = content.splitlines()
            for line, excerpt, kind, destination, proven in _document_link_candidates(
                repo_root, path, content, tracked_set, read_source
            ):
                globally_applicable = kind in GLOBAL_REFERENCE_CHECKS and path in tracked_set
                if inferred != "active" and not globally_applicable:
                    continue
                missing = kind in {"unresolved_relative_link", "local_only_destination"}
                context = {}
                if missing and canonical:
                    template = _local_overlay_template(
                        path, destination, lines, line - 1, tracked_set
                    ) if overlay_rule_declared else None
                    ignore_rule = _tracked_ignore_rule(repo_root, destination, tracked_set) if template else None
                    if template and ignore_rule and (repo_root / template).is_file() and read_source(template).strip():
                        read_source(ignore_rule[0])
                        context = {"optional_overlay": {"template": template, "ignore": ignore_rule[0]}}
                    proven = not context
                if kind == "unresolved_markdown_anchor" and canonical:
                    fragment = destination.rpartition("#")[2]
                    proven = bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", fragment)) and fragment != "readme"
                record(kind, path, destination,
                       confirmed=proven and (applicable or globally_applicable),
                       evidence_location=f"{path}:{line}",
                       evidence_excerpt=excerpt, evidence_sha256=digest, **context)
        except (OSError, UnicodeError, ValueError):
            unreadable.append(path)

    for path in tracked:
        if path.startswith(("docs/schemas/", ".github/schemas/")) and path.endswith(".schema.json"):
            schema = repo_root / path
            try:
                if not schema.resolve().is_relative_to(repo_root):
                    unreadable.append(path)
                    continue
                data = read_source(path)
                if _invalid_json_schema(data):
                    lines = data.decode("utf-8-sig", errors="replace").splitlines()
                    evidence = next(((i, line.strip()) for i, line in enumerate(lines, 1) if line.strip()), None)
                    if evidence:
                        i, excerpt = evidence
                        record("invalid_json_schema", path, path, confirmed=True,
                               evidence_location=f"{path}:{i}", evidence_excerpt=excerpt,
                               evidence_sha256=hashlib.sha256(data).hexdigest())
                    else:
                        unreadable.append(path)
            except (OSError, RuntimeError):
                unreadable.append(path)
        parts = Path(path).parts
        if parts[-1] == ".coverage" or any(part.endswith(".egg-info") for part in parts[:-1]):
            rule = _tracked_ignore_rule(repo_root, path, tracked_set)
            if rule and (repo_root / path).is_file():
                source, line, pattern = rule
                record("tracked_generated_artifact", path, path, confirmed=True,
                       evidence_location=f"{source}:{line}", evidence_excerpt=pattern,
                       evidence_sha256=hashlib.sha256(read_source(source)).hexdigest())
            else:
                record("tracked_generated_artifact", path, path)

    evidence = [
        {"path": path, "sha256": hashlib.sha256(data).hexdigest()}
        for path, data in sorted(consumed.items())
    ]
    ordered_findings = [finding for _, finding in sorted(findings.items())]
    discovery_errors.sort(key=lambda issue: (issue["source"], issue["reason"], issue["detail"], issue["coverage"]))
    fingerprint = json.dumps({
        "evidence": evidence, "findings": ordered_findings,
        "unreadable": sorted(set(unreadable)),
        "normative_errors": normative_errors, "discovery_errors": discovery_errors,
    }, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    snapshot = hashlib.sha256(fingerprint.encode("utf-8")).hexdigest()
    confirmed_count = sum(item["status"] == "CONFIRMED" for item in findings.values())
    report = {
        "audit_status": "PARTIAL",
        "snapshot_ref": snapshot,
        "normative_errors": normative_errors,
        "discovery_errors": discovery_errors,
        "evidence_sources": evidence,
        "scope": {
            "verified": ["links Markdown simples e por referência", "candidatos rastreados .coverage e .egg-info"],
            "not_verified": REPORT_LIMITS + [f"leitura: {path}" for path in sorted(set(unreadable))]
            + [f"descoberta: {', '.join(issue['coverage'])} em {issue['source']}"
               for issue in discovery_errors],
        },
        "documents_scanned": len(documents),
        "document_lifecycle": dict(sorted(lifecycles.items())),
        "findings": [
            {**finding, "snapshot_ref": snapshot}
            for finding in ordered_findings
        ],
        "summary": {"CONFIRMED": confirmed_count, "UNKNOWN": len(findings) - confirmed_count},
    }
    return report


def document_gate_violations(report: dict) -> list[str]:
    """Report only mechanically verified defects and discovery errors as blockers."""
    blockers = [
        f"{item['evidence_location']}: {item['finding_type']}"
        for item in report["findings"] if item["status"] == "CONFIRMED"
    ]
    blockers.extend(report.get("normative_errors", []))
    blockers.extend(
        f"{issue['source']}: {issue['reason']} "
        f"({', '.join(issue['coverage'])}) {issue['detail']}".rstrip()
        for issue in report.get("discovery_errors", [])
    )
    blockers.extend(item for item in report["scope"]["not_verified"] if item.startswith("leitura: "))
    return blockers


DOCUMENT_SEVERITY = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}


def compare_document_findings(previous: dict, current: dict,
                              renames: dict[str, str] | None = None) -> dict:
    """Compare confirmed evidence without authorizing the baseline as an exception."""
    renames = renames or {}

    def index(report: dict, moved: dict[str, str]) -> dict:
        entries = {}
        for finding in report["findings"]:
            if finding["status"] != "CONFIRMED":
                continue
            path = finding["affected_artifact"]
            key = (moved.get(path, path), finding["finding_type"])
            if key in entries:
                raise ValueError("identidade lógica duplicada no relatório")
            entries[key] = finding
        return entries

    before, after = index(previous, renames), index(current, {})
    return {
        "baseline_snapshot": previous["snapshot_ref"],
        "current_snapshot": current["snapshot_ref"],
        "new": [after[key]["finding_id"] for key in sorted(after.keys() - before.keys())],
        "resolved": [before[key]["finding_id"] for key in sorted(before.keys() - after.keys())],
        "worsened": [
            after[key]["finding_id"] for key in sorted(after.keys() & before.keys())
            if DOCUMENT_SEVERITY[after[key]["severity"]] > DOCUMENT_SEVERITY[before[key]["severity"]]
        ],
    }


def _documentation_git_renames(repo_root: Path, revision: str) -> dict[str, str]:
    if not re.fullmatch(r"[0-9a-fA-F]{40}", revision):
        raise ValueError("--rename-from exige SHA completo")
    result = subprocess.run(
        ["git", "diff", "--name-status", "-z", "--find-renames", revision, "--"],
        cwd=repo_root,
        capture_output=True,
        check=True,
    )
    fields = iter(result.stdout.decode("utf-8").split("\0"))
    aliases: dict[str, str] = {}
    for status in fields:
        if not status:
            break
        path = next(fields)
        if status.startswith(("R", "C")):
            destination = next(fields)
            if status.startswith("R"):
                aliases[path] = destination
    return aliases


def main(argv: Sequence[str] | None = None) -> int:
    """Ponto de entrada CLI para python -m tools.governance_sync."""
    parser = create_sync_parser(
        "Sincroniza e valida contagens SSOT em Markdown e diagramas Mermaid de workflows."
    )
    parser.add_argument(
        "--report", action="store_true",
        help="Emite relatório JSON somente leitura com candidatos documentais.",
    )
    parser.add_argument(
        "--gate", action="store_true",
        help="Valida o relatório em leitura e falha diante de violações comprovadas.",
    )
    parser.add_argument("--compare-baseline", type=Path, metavar="JSON",
                        help="Compara o relatório em leitura com uma coleta anterior.")
    parser.add_argument("--rename-from", metavar="SHA",
                        help="Considera renomeações Git desde este SHA na comparação.")
    arguments = list(sys.argv[1:] if argv is None else argv)
    audit_flags = {"--report", "--gate", "--compare-baseline", "--rename-from"}
    if any(arg.partition("=")[0] in audit_flags for arg in arguments):
        parsed = parser.parse_args(arguments)
        if parsed.apply or parsed.dry_run or parsed.check or (parsed.report and parsed.gate):
            parser.error("--report e --gate são modos exclusivos")
        try:
            if (parsed.compare_baseline or parsed.rename_from) and not parsed.report:
                parser.error("comparação de baseline requer --report")
            if parsed.rename_from and not parsed.compare_baseline:
                parser.error("--rename-from requer --compare-baseline")
            report = document_audit_report(REPO_ROOT)
            if parsed.compare_baseline:
                baseline = json.loads(parsed.compare_baseline.read_text(encoding="utf-8-sig"))
                renamed = _documentation_git_renames(REPO_ROOT, parsed.rename_from) if parsed.rename_from else {}
                report["comparison"] = compare_document_findings(baseline, report, renamed)
        except (OSError, subprocess.CalledProcessError, ValueError, TypeError, KeyError, yaml.YAMLError) as exc:
            print(f"Falha na descoberta documental: {exc}", file=sys.stderr)
            return 2
        if parsed.report:
            print(json.dumps(report, ensure_ascii=True, sort_keys=True, indent=2))
            return 0
        blockers = document_gate_violations(report)
        print(f"Governança documental: {len(blockers)} violações bloqueantes; "
              f"cobertura {report['audit_status']}.")
        for blocker in blockers:
            print(blocker)
        return int(bool(blockers))
    options = parse_sync_options(parser, arguments)
    report = run_sync(options=options, repo_root=REPO_ROOT)
    report.print_summary("Governance Docs Counts & Mermaid Sync", options.mode)
    return report.compute_exit_code(options.mode)


if __name__ == "__main__":
    sys.exit(main())
