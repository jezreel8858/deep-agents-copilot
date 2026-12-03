"""Empacotador em Bundles por Stack & Exportador Multi-Runtime (P8).

Exporta sub-ecossistemas de stack (spring-boot, angular, python, react, ejb,
struts, database ou core) resolvendo transitivamente agents, sub-catálogos,
skills e referências para múltiplos runtimes:
  - copilot (.github/agents, .github/skills, .github/copilot-instructions.md)
  - claude-code (.claude/agents, .claude/skills, CLAUDE.md)
  - codex (.codex/agents, .agents/skills, AGENTS.md)
  - cursor (.cursor/rules/*.mdc)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
import shutil
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import yaml

TARGETS = ("copilot", "claude-code", "codex", "cursor")

REPO_ROOT = Path(__file__).resolve().parents[1]
AGENTS_ROOT = REPO_ROOT / ".github" / "agents"
SKILLS_ROOT = REPO_ROOT / ".github" / "skills"

SKILL_REF_RE = re.compile(r"\.github/skills/([a-z0-9_-]+)/([A-Za-z0-9_./-]+)")
RELATIVE_LINK_RE = re.compile(r"(\]\()([^\s()<>#]+)(#[^\s()]*)?(\))")
CORE_AGENTS = ("agent-root", "agent-router", "arch-advisor", "developer", "test-engineer")


@dataclass
class ExportedArtifact:
    source_relpath: str
    target_relpath: str
    kind: str
    sha256: str
    size_bytes: int


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def discover_available_stacks(agents_root: Path = AGENTS_ROOT) -> dict[str, Path]:
    """Descobre os manifestos de contexto de entrega por stack."""
    directory = agents_root.parent / "instructions" / "stack-contexts"
    return {path.stem: path for path in sorted(directory.glob("*.yaml"))}


def _find_agent_md(agent_id: str, agents_root: Path = AGENTS_ROOT) -> Path | None:
    direct = agents_root / f"{agent_id}.agent.md"
    if direct.exists():
        return direct
    matches = sorted(agents_root.rglob(f"{agent_id}.agent.md"))
    return matches[0] if matches else None


def resolve_stack_dependencies(
    stack: str,
    repo_root: Path = REPO_ROOT,
    *, include_policy: bool = False,
) -> dict[str, Any]:
    """Resolve todos os arquivos de agents, catálogos e skills necessários para uma stack."""
    agents_root = repo_root / ".github" / "agents"
    skills_root = repo_root / ".github" / "skills"
    available_stacks = discover_available_stacks(agents_root)

    if stack != "core" and stack not in available_stacks:
        valid = ", ".join(["core", *sorted(available_stacks.keys())])
        raise ValueError(f"Stack desconhecida '{stack}'. Stacks disponíveis: {valid}")

    agent_ids: list[str] = list(CORE_AGENTS)
    skill_names: set[str] = {"agent-contracts", "handoff-governance", "context-mode"}
    extra_files: list[Path] = []

    central_catalog_path = agents_root / "catalog.yaml"
    central_catalog = (
        yaml.safe_load(central_catalog_path.read_text(encoding="utf-8")) or {}
        if central_catalog_path.exists()
        else {}
    )
    central_agents = central_catalog.get("agents") or {}

    if stack != "core":
        context_path = available_stacks[stack]
        extra_files.append(context_path)
        context = yaml.safe_load(context_path.read_text(encoding="utf-8"))
        instructions = context_path.parent.parent
        extra_files.extend(instructions / name for name in context["adapters"])
        for names in context["skills"].values():
            skill_names.update(names)
    if stack == "core" or include_policy:
        for ag_id in sorted(central_agents.keys()):
            if not ag_id.endswith("-router") or ag_id == "agent-router":
                if ag_id not in agent_ids:
                    agent_ids.append(ag_id)

    if include_policy:
        normative = [repo_root / "AGENTS.md", repo_root / "CLAUDE.md", repo_root / ".github/copilot-instructions.md"]
        normative.extend(sorted((agents_root / "workflows").glob("*.md")))
        normative.extend(sorted((agents_root / "templates").glob("*.md")))
        for file in normative:
            if file.is_file():
                skill_names.update(match.group(1) for match in SKILL_REF_RE.finditer(file.read_text(encoding="utf-8")))
    agent_files: list[Path] = []
    for ag_id in agent_ids:
        entry = central_agents.get(ag_id) or {}
        for sk in entry.get("related_skills") or []:
            skill_names.add(str(sk))
        for names in (entry.get("required_skills") or [], *(entry.get("skill_phases") or {}).values()):
            for skill in names:
                if not re.fullmatch(r"[a-z0-9_-]+", skill) or not (skills_root / skill / "SKILL.md").is_file():
                    raise ValueError(f"Skill obrigatória indisponível de {ag_id}: {skill}")
                skill_names.add(skill)
        for mode in (entry.get("modes") or {}).values():
            skill_names.update(mode.get("skills") or [])

        md_path = _find_agent_md(ag_id, agents_root)
        if md_path and md_path.exists():
            agent_files.append(md_path)
            md_text = md_path.read_text(encoding="utf-8", errors="replace")
            for match in SKILL_REF_RE.finditer(md_text):
                skill_names.add(match.group(1))

    # Expand only references that resolve to an actual skill. Relative links
    # are resolved from the source document, including nested references.
    skill_files: list[Path] = []
    pending = set(skill_names)
    while pending:
        sk_name = min(pending)
        pending.remove(sk_name)
        if not re.fullmatch(r"[a-z0-9_-]+", sk_name):
            raise ValueError(f"Nome inválido de skill: {sk_name}")
        sk_dir = skills_root / sk_name
        if not sk_dir.is_dir():
            continue
        if sk_dir.is_symlink() or not sk_dir.resolve().is_relative_to(skills_root.resolve()):
            raise ValueError(f"Diretório de skill fora do catálogo: {sk_dir}")
        for file_path in sorted(sk_dir.rglob("*")):
            if not file_path.is_file() or any(
                part.startswith(".") or part == "__pycache__"
                for part in file_path.relative_to(sk_dir).parts
            ):
                continue
            if file_path.is_symlink() or not file_path.resolve().is_relative_to(sk_dir.resolve()):
                raise ValueError(f"Recurso de skill fora do diretório: {file_path}")
            skill_files.append(file_path)
            if file_path.suffix != ".md":
                continue
            src_rel = file_path.relative_to(repo_root).as_posix()
            md_text = file_path.read_text(encoding="utf-8", errors="replace")
            refs = {match.group(1) for match in SKILL_REF_RE.finditer(md_text)}
            for link in RELATIVE_LINK_RE.finditer(md_text):
                linked = _source_link(link.group(2), src_rel)
                match = SKILL_REF_RE.fullmatch(linked)
                if match:
                    refs.add(match.group(1))
            new_skills = {name for name in refs - skill_names if (skills_root / name / "SKILL.md").is_file()}
            pending.update(new_skills)
            skill_names.update(new_skills)

    return {
        "stack": stack,
        "agent_ids": agent_ids,
        "skills": sorted(skill_names),
        "agent_files": agent_files,
        "skill_files": skill_files,
        "extra_files": extra_files,
    }


def _source_link(link: str, source: str) -> str:
    if link.startswith(".github/skills/"):
        return link
    return posixpath.normpath(posixpath.join(posixpath.dirname(source), link))


def _rewrite_skill_links(text: str, source: str, target: str, destinations: dict[str, str]) -> str:
    def relative_link(match: re.Match[str]) -> str:
        linked = _source_link(match.group(2), source)
        bundled = destinations.get(linked)
        if bundled is None:
            return match.group(0)
        relative = posixpath.relpath(bundled, posixpath.dirname(target))
        return f"]({relative}{match.group(3) or ''})"

    def rooted_link(match: re.Match[str]) -> str:
        return destinations.get(match.group(0), match.group(0))

    return SKILL_REF_RE.sub(rooted_link, RELATIVE_LINK_RE.sub(relative_link, text))


def _strip_frontmatter(md_text: str) -> tuple[dict[str, Any], str]:
    if md_text.startswith("---"):
        parts = md_text.split("---", 2)
        if len(parts) == 3:
            meta = yaml.safe_load(parts[1]) or {}
            return meta, parts[2].lstrip("\r\n")
    return {}, md_text


def export_bundle(
    stack: str,
    target: str,
    output_dir: Path,
    repo_root: Path = REPO_ROOT,
    create_zip: bool = False,
) -> dict[str, Any]:
    """Materializa o bundle da stack no diretório de saída para o runtime escolhido."""
    if target not in TARGETS:
        raise ValueError(f"Target inválido '{target}'. Use: {', '.join(TARGETS)}.")

    repo_root = repo_root.resolve()
    resolved = resolve_stack_dependencies(stack=stack, repo_root=repo_root, include_policy=target in {"claude-code", "codex"})
    output_root = output_dir.resolve()
    if repo_root.is_relative_to(output_root) or any(
        output_root.is_relative_to(repo_root / name) for name in (".git", ".github", ".codex", ".agents", ".claude")
    ):
        raise ValueError(f"Destino do bundle sobrepõe fontes da governança: {output_dir}")
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    exported: list[ExportedArtifact] = []
    skill_destinations: dict[str, str] = {}
    for path in resolved["skill_files"]:
        src = path.relative_to(repo_root).as_posix()
        rel = path.relative_to(repo_root / ".github" / "skills").as_posix()
        if target == "copilot":
            skill_destinations[src] = src
        elif target == "claude-code":
            skill_destinations[src] = f".claude/skills/{rel}"
        elif target == "codex":
            skill_destinations[src] = f".agents/skills/{rel}"
        elif path.name == "SKILL.md":
            skill_destinations[src] = f".cursor/rules/skill-{path.parent.name}.mdc"
        else:
            skill_destinations[src] = f".cursor/skills/{rel}"

    native = target in {"claude-code", "codex"}
    mapped_destinations = dict(skill_destinations)
    if native:
        agent_directory = ".claude/agents" if target == "claude-code" else ".codex/agents"
        extension = "md" if target == "claude-code" else "toml"
        mapped_destinations.update({
            path.relative_to(repo_root).as_posix(): f"{agent_directory}/{path.name.removesuffix('.agent.md')}.{extension}"
            for path in resolved["agent_files"]
        })

    def rewrite(data: bytes, source: str, destination: str) -> bytes:
        return _rewrite_skill_links(
            data.decode("utf-8"), source, destination, mapped_destinations
        ).encode("utf-8")


    def _write_artifact(src_rel: str, dst_rel: str, kind: str, content_bytes: bytes) -> None:
        dst_path = output_dir / dst_rel
        if not dst_path.resolve().is_relative_to(output_dir.resolve()):
            raise ValueError(f"Destino fora do bundle: {dst_rel}")
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        dst_path.write_bytes(content_bytes)
        exported.append(
            ExportedArtifact(
                source_relpath=src_rel,
                target_relpath=dst_rel,
                kind=kind,
                sha256=_sha256_bytes(content_bytes),
                size_bytes=len(content_bytes),
            )
        )

    # 1. Instruções raiz por runtime
    copilot_instr = repo_root / ".github" / "copilot-instructions.md"
    claude_md = repo_root / "CLAUDE.md"
    if target == "copilot" and copilot_instr.exists():
        _write_artifact(
            ".github/copilot-instructions.md",
            ".github/copilot-instructions.md",
            "instructions",
            copilot_instr.read_bytes(),
        )
    elif target == "claude-code" and claude_md.exists():
        _write_artifact(
            "CLAUDE.md",
            "CLAUDE.md",
            "instructions",
            rewrite(claude_md.read_bytes(), "CLAUDE.md", "CLAUDE.md"),
        )

    elif target == "codex":
        source = repo_root / "AGENTS.md"
        if not source.is_file():
            raise ValueError("AGENTS.md obrigatório para exportar Codex")
        _write_artifact("AGENTS.md", "AGENTS.md", "instructions", rewrite(source.read_bytes(), "AGENTS.md", "AGENTS.md"))

    # Copilot, Codex and Claude share the canonical workflow paths referenced in the profiles.
    if target != "cursor":
        for relative in (
            "CLAUDE.md",
            ".github/copilot-instructions.md",
            ".github/agents/catalog.yaml",
            ".github/agents/routing-graph.yaml",
            ".github/agents/workflows.md",
            ".github/instructions/README.md",
            ".github/projects.local.yaml.example",
        ):
            source = repo_root / relative
            if source.is_file() and not any(item.target_relpath == relative for item in exported):
                data = source.read_bytes()
                if native and source.suffix == ".md":
                    data = rewrite(data, relative, relative)
                _write_artifact(relative, relative, "policy", data)

    if native:
        for folder in (".github/agents/workflows", ".github/agents/templates"):
            for source in sorted((repo_root / folder).glob("*")):
                if source.is_file() and source.suffix in {".md", ".json", ".yaml"}:
                    relative = source.relative_to(repo_root).as_posix()
                    data = source.read_bytes()
                    if source.suffix == ".md":
                        data = rewrite(data, relative, relative)
                    _write_artifact(relative, relative, "policy", data)
        if target == "codex":
            config = (
                'sandbox_mode = "read-only"\n'
                '[mcp_servers.governance-receipt]\n'
                'command = "node"\n'
                'args = ["tools/hooks/receipt_mcp.js"]\n'
            )
            _write_artifact("tools/hooks/receipt_mcp.js", ".codex/config.toml", "mcp_config", config.encode("utf-8"))

    # 2. Agents
    for ag_path in resolved["agent_files"]:
        src_rel = ag_path.relative_to(repo_root).as_posix()
        raw_bytes = ag_path.read_bytes()
        if target == "copilot":
            _write_artifact(src_rel, src_rel, "agent", raw_bytes)
        elif target == "claude-code":
            dst_rel = f".claude/agents/{ag_path.name.replace('.agent.md', '.md')}"
            meta, body = _strip_frontmatter(raw_bytes.decode("utf-8"))
            slug = ag_path.name.removesuffix(".agent.md")
            frontmatter = {"name": slug, "description": meta.get("description", slug)}
            read_tools = {"read_file": "Read", "list_dir": "Glob", "file_search": "Glob", "grep_search": "Grep"}
            declared = meta.get("tools", [])
            tools = [native_tool for name, native_tool in read_tools.items() if name in declared]
            tools = list(dict.fromkeys(tools))
            if "ask_questions" in declared:
                tools.append("AskUserQuestion")
            if slug in {"agent-root", "agent-router"} and "run_subagent" in declared:
                tools.append("Agent")
            frontmatter["tools"] = tools
            frontmatter["disallowedTools"] = ["Bash", "Edit", "Write", "NotebookEdit"]
            frontmatter["permissionMode"] = "plan"
            rendered = "---\n" + yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True) + "---\n\n" + body
            _write_artifact(src_rel, dst_rel, "agent", rewrite(rendered.encode("utf-8"), src_rel, dst_rel))
        elif target == "codex":
            meta, body = _strip_frontmatter(raw_bytes.decode("utf-8"))
            slug = ag_path.name.removesuffix(".agent.md")
            dst_rel = f".codex/agents/{slug}.toml"
            instructions = rewrite(body.encode("utf-8"), src_rel, dst_rel).decode("utf-8")
            fields = {"name": slug, "description": str(meta.get("description") or slug), "developer_instructions": instructions}
            toml = "".join(f"{key} = {json.dumps(value, ensure_ascii=False)}\n" for key, value in fields.items())
            toml += "\n[features]\nshell_tool = false\napps = false\nplugins = false\nrequest_permissions_tool = false\n"
            _write_artifact(src_rel, dst_rel, "agent", toml.encode("utf-8"))
        elif target == "cursor":
            text = raw_bytes.decode("utf-8", errors="replace")
            meta, body = _strip_frontmatter(text)
            slug = ag_path.name.replace(".agent.md", "")
            desc = str(meta.get("description") or f"Agent {slug}").replace('"', "'")
            mdc = f'---\ndescription: "{desc}"\nalwaysApply: false\n---\n\n{body}'
            dst_rel = f".cursor/rules/agent-{slug}.mdc"
            _write_artifact(src_rel, dst_rel, "agent_rule", rewrite(mdc.encode("utf-8"), src_rel, dst_rel))

    # 3. Skills & Referências
    for sk_path in resolved["skill_files"]:
        src_rel = sk_path.relative_to(repo_root).as_posix()
        dst_rel = skill_destinations[src_rel]
        raw_bytes = sk_path.read_bytes()
        if target == "cursor" and sk_path.name == "SKILL.md":
            meta, body = _strip_frontmatter(raw_bytes.decode("utf-8"))
            desc = str(meta.get("description") or f"Skill {sk_path.parent.name}").replace('"', "'")
            raw_bytes = f'---\ndescription: "{desc}"\nalwaysApply: false\n---\n\n{body}'.encode("utf-8")
            kind = "skill_rule"
        elif target == "cursor":
            kind = "skill_license" if sk_path.name.startswith("LICENSE") else "skill_resource"
        else:
            kind = "skill"
        if target != "copilot" and sk_path.suffix == ".md":
            raw_bytes = rewrite(raw_bytes, src_rel, dst_rel)
        _write_artifact(src_rel, dst_rel, kind, raw_bytes)

    def _read_required(relative_path: str) -> bytes:
        path = repo_root / relative_path
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(repo_root.resolve()):
            raise ValueError(f"Artefato obrigatório ausente ou fora da raiz: {relative_path}")
        return path.read_bytes()

    # Os procedimentos mantêm seus comandos na mesma posição em todos os hosts.
    for skill, tool in (
        ("governance-factory-patterns", "tools/project_adapter_materialization.py"),
        ("runtime-readiness", "tools/runtime_readiness.py"),
    ):
        if skill not in resolved["skills"]:
            continue
        _write_artifact(tool, tool, "skill_tool", _read_required(tool))

    if target in {"copilot", "claude-code", "codex"}:
        resolver = "tools/headless-governance-runner/src/governance_runner/routing/stack_context.py"
        _write_artifact(resolver, resolver, "skill_tool", _read_required(resolver))
        if target == "claude-code":
            policy = "tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py"
            _write_artifact(policy, policy, "skill_tool", _read_required(policy))
    if target in {"copilot", "codex"}:
        from runpy import run_path

        graph_policy = "tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py"
        pipeline_templates = ".github/agents/workflows/pipeline-templates.json"
        contract_catalog = ".github/agents/catalog.yaml"
        policy = run_path(str(repo_root / graph_policy))
        templates = json.loads(_read_required(pipeline_templates))
        if target == "copilot" and templates.get("agent_mode_contract"):
            catalog = policy["read_capability_catalog"](repo_root)
            referenced = set()
            for workflow in templates["workflows"].values():
                for stage in workflow["stages"]:
                    for agent, mode in policy["stage_modes"](stage, catalog).items():
                        referenced.update(policy["mode_skills"](repo_root, catalog, agent, mode))
            for skill in sorted(referenced):
                required = f".github/skills/{skill}/SKILL.md"
                if required not in skill_destinations:
                    _write_artifact(required, required, "skill", _read_required(required))

        for tool in (
            contract_catalog,
            "tools/headless-governance-runner/src/governance_runner/execution_profile.py",
            "tools/hooks/receipt_mcp.js",
            graph_policy,
            pipeline_templates,
            "tools/hooks/validate_step_receipt.js",
            "deploy/local-chat-gateway/src/local_chat_gateway/__init__.py",
            "deploy/local-chat-gateway/src/local_chat_gateway/project_overlay.py",
            "deploy/local-chat-gateway/src/local_chat_gateway/projects_catalog.py",
            "deploy/local-chat-gateway/src/local_chat_gateway/knowledge_refresh.py",
            "tools/runtime_readiness.py",
            "tools/plan_lineage_query/schema.py",
            "tools/codegraph-visualizer/generator/contract_parser.py",
            ".github/schemas/graph-evidence.schema.json",
            *(file.relative_to(repo_root).as_posix() for file in sorted((repo_root / "tools/bootstrap").glob("*.py"))),
            *(file.relative_to(repo_root).as_posix() for file in sorted(
                (repo_root / "docs/agent-context/templates/codegraph").glob("*.json")
            )),
        ):
            if not any(item.target_relpath == tool for item in exported):
                _write_artifact(tool, tool, "skill_tool", _read_required(tool))
    if target == "copilot":
        for host in ("idea", "vscode"):
            source = f".config/{host}_mcp.json"
            receipt_server = json.loads(_read_required(source))["servers"]["governance-receipt"]
            config = {"servers": {"governance-receipt": receipt_server}}
            _write_artifact(
                source,
                f".config/{host}_governance_receipt.json",
                "mcp_config",
                (json.dumps(config, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
            )

    # 4. Manifestos de contexto da stack
    for extra_path in resolved["extra_files"]:
        src_rel = extra_path.relative_to(repo_root).as_posix()
        raw_bytes = extra_path.read_bytes()
        relative_to_instructions = extra_path.relative_to(repo_root / ".github" / "instructions").as_posix()
        kind = "adapter" if extra_path.name.endswith(".instructions.md") else "stack_context"
        if target == "copilot":
            _write_artifact(src_rel, src_rel, kind, raw_bytes)
        elif target in {"claude-code", "codex"}:
            _write_artifact(src_rel, src_rel, kind, rewrite(raw_bytes, src_rel, src_rel))
            if target == "claude-code":
                dst_rel = f".claude/instructions/{relative_to_instructions}"
                _write_artifact(src_rel, dst_rel, kind, rewrite(raw_bytes, src_rel, dst_rel))
        elif target == "cursor":
            dst_rel = f".cursor/instructions/{relative_to_instructions}"
            _write_artifact(src_rel, dst_rel, kind, rewrite(raw_bytes, src_rel, dst_rel))

    if native:
        # Close shipped normative Markdown links using the original source path.
        examined = set()
        for artifact in exported:
            source = artifact.source_relpath
            if source in examined or not source.endswith(".md"):
                continue
            examined.add(source)
            for match in RELATIVE_LINK_RE.finditer((repo_root / source).read_text(encoding="utf-8")):
                relative = _source_link(match[2], source)
                if not relative.startswith((".github/", "docs/", "tools/")) or relative.startswith(
                    (".github/skills/", ".github/instructions/local/", "docs/plans/")
                ):
                    continue
                candidate = repo_root / relative
                if not candidate.is_file() or candidate.is_symlink() or not candidate.resolve().is_relative_to(repo_root):
                    continue
                if any(item.target_relpath == mapped_destinations.get(relative, relative) for item in exported):
                    continue
                if relative.startswith(".github/agents/") and relative.endswith(".agent.md"):
                    continue
                if candidate.suffix not in {".md", ".json", ".yaml", ".py", ".js"}:
                    continue
                content = _read_required(relative)
                if candidate.suffix == ".md":
                    content = rewrite(content, relative, relative)
                _write_artifact(relative, relative, "policy_reference", content)

    manifest = {
        "bundle_version": "1.0.0",
        "stack": stack,
        "target": target,
        "agents_included": resolved["agent_ids"],
        "skills_included": resolved["skills"],
        "files_count": len(exported),
        "files": [asdict(item) for item in exported],
        **({"path_aliases": {k: v for k, v in mapped_destinations.items() if k != v},
            "runtime_capabilities": {"read_and_route": "unverified", "scoped_mutation": "degraded",
                                    "external_tools": "unavailable_by_default"}} if native else {}),
    }
    manifest_bytes = json.dumps(manifest, indent=2, ensure_ascii=False).encode("utf-8")
    (output_dir / "bundle-manifest.json").write_bytes(manifest_bytes)

    zip_path_str: str | None = None
    if create_zip:
        zip_path = output_dir.with_suffix(".zip")
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for file_on_disk in sorted(output_dir.rglob("*")):
                if file_on_disk.is_file():
                    entry = zipfile.ZipInfo(file_on_disk.relative_to(output_dir).as_posix())
                    entry.compress_type = zipfile.ZIP_DEFLATED
                    entry.external_attr = 0o100644 << 16
                    zf.writestr(entry, file_on_disk.read_bytes())
        zip_path_str = str(zip_path)

    return {
        "verdict": "PASS",
        "stack": stack,
        "target": target,
        "output_dir": str(output_dir),
        "zip_archive": zip_path_str,
        "agents_count": len(resolved["agent_ids"]),
        "skills_count": len(resolved["skills"]),
        "files_count": len(exported) + 1,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Empacotador em Bundles por Stack & Exportador Multi-Runtime (P8)."
    )
    parser.add_argument(
        "--stack",
        default="spring-boot",
        help="Nome da stack (ex.: spring-boot, angular, python, react, ejb, struts, database ou core).",
    )
    parser.add_argument(
        "--target",
        choices=TARGETS,
        default="copilot",
        help="Runtime de destino do bundle.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Diretório de destino (padrão: dist/bundles/<stack>-<target>).",
    )
    parser.add_argument(
        "--zip",
        action="store_true",
        help="Empacota também em arquivo .zip portátil.",
    )
    parser.add_argument(
        "--list-stacks",
        action="store_true",
        help="Lista as stacks disponíveis e encerra.",
    )
    args = parser.parse_args(argv)

    if args.list_stacks:
        stacks = sorted(["core", *discover_available_stacks().keys()])
        print(json.dumps({"available_stacks": stacks}, indent=2))
        return 0

    out_dir = args.output or (REPO_ROOT / "dist" / "bundles" / f"{args.stack}-{args.target}")
    summary = export_bundle(
        stack=args.stack,
        target=args.target,
        output_dir=out_dir.resolve(),
        create_zip=args.zip,
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    os.environ.setdefault("PYTHONUTF8", "1")
    raise SystemExit(main())