"""
test_template_sections.py — Validação determinística de seções contra templates canônicos (Smell 2.9, 2.10, 2.11).

Implementa a regra de conformidade polimórfica (Disjunção 1-de-N):
Para contextos com mais de um template canônico (ex.: .github/agents/templates/ com
agent-template.md, operational-agent.md e research-agent.md), o artefato é considerado
conforme se possuir as seções requeridas por AO MENOS UM dos templates canônicos do contexto.
"""
from __future__ import annotations

import json
import re

from tests.governance_audit._helpers import catalog_agent_ids
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS_DIR = REPO_ROOT / ".github" / "agents"
SKILLS_DIR = REPO_ROOT / ".github" / "skills"
PROMPTS_DIR = REPO_ROOT / ".github" / "prompts"


def extract_headings(file_path: Path) -> list[tuple[int, str]]:
    """Extrai cabeçalhos Markdown (# .. ######) ignorando frontmatter YAML e blocos de código."""
    text = file_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if text.startswith("---"):
        idx = text.find("\n---", 3)
        if idx != -1:
            text = text[idx + 4:]
    
    headings = []
    in_code = False
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r'^(#{1,6})\s+(.*)$', line)
        if m:
            headings.append((len(m.group(1)), m.group(2).strip()))
    return headings


def extract_h2_sections(file_path: Path) -> list[str]:
    """Retorna os títulos de nível 2 (##) do documento."""
    return [title for level, title in extract_headings(file_path) if level == 2]


def normalize_title(title: str) -> str:
    """Normaliza título removendo emojis, texto entre parênteses e caracteres não-alfanuméricos."""
    t = re.sub(r'\([^)]*\)', '', title)
    t = re.sub(r'[^\w\s]', '', t, flags=re.UNICODE).lower()
    t = re.sub(r'\s+', ' ', t).strip()
    return t


def extract_canonical_concept(title: str) -> str:
    """
    Mapeia variações de redação de títulos para o conceito canônico estrutural correspondente.
    Exemplos:
      - 'CRÍTICO: ESCOPO CIRÚRGICO' -> 'escopo'
      - 'Processo Passo a Passo' ou 'Decision Tree' -> 'workflow'
      - 'Contrato Operacional' ou 'Formato de Saída' -> 'contrato_saida'
      - 'Retorno ao Router' -> 'retorno_router'
    """
    clean = normalize_title(title)
    if "escopo" in clean or "único trabalho" in clean or "unico trabalho" in clean:
        return "escopo"
    if any(k in clean for k in ["processo", "workflow", "decision tree", "fluxo", "padrões obrigatórios", "modos de operação", "protocolo"]):
        return "workflow"
    if any(k in clean for k in ["contrato", "formato de saída", "formato de saida", "saída", "saida", "resposta esperada"]):
        return "contrato_saida"
    if "retorno ao router" in clean:
        return "retorno_router"
    if any(k in clean for k in ["segurança", "seguranca", "guardrail", "antipadrões", "antipadroes", "diretrizes", "regras de autonomia", "regras"]):
        return "seguranca"
    if "checklist" in clean:
        return "checklist"
    if "combina com" in clean:
        return "combina_com"
    if any(k in clean for k in ["invocação", "invocacao", "uso", "sintaxe"]):
        return "invocacao_uso"
    if any(k in clean for k in ["problema resolvido", "objetivo", "filosofia", "contexto", "propósito"]):
        return "problema_resolvido"
    if any(k in clean for k in ["quando usar", "casos de uso", "cenários"]):
        return "quando_usar"
    if any(k in clean for k in ["padrões canônicos", "exemplos contrastantes", "boas práticas"]):
        return "padroes_exemplos"
    if any(k in clean for k in ["referências", "referencias", "documentação conexa"]):
        return "referencias"
    return clean


def get_template_concepts(template_path: Path) -> set[str]:
    """Extrai o conjunto de conceitos canônicos representados nas seções H2 do template."""
    h2s = extract_h2_sections(template_path)
    return set(extract_canonical_concept(h) for h in h2s)


def validate_artifact_sections_against_templates(
    artifact_path: Path,
    templates_dir: Path
) -> tuple[bool, str, dict[str, list[str]]]:
    """
    Regra Canônica de Disjunção 1-de-N:
    O artefato é válido se suas seções satisfizerem as seções de AO MENOS UM template canônico.

    Retorna:
      - is_valid (bool): True se atendeu a pelo menos um template.
      - matched_template (str): Nome do template correspondido (ou vazio se nenhum).
      - failures_by_template (dict): Mapa com seções faltantes para cada template avaliado.
    """
    tpl_files = sorted(templates_dir.glob("*.md"))
    assert len(tpl_files) >= 1, f"Diretório de templates vazio: {templates_dir}"

    artifact_h2s = extract_h2_sections(artifact_path)
    artifact_concepts = set(extract_canonical_concept(h) for h in artifact_h2s)

    failures = {}
    for tpl in tpl_files:
        required_concepts = get_template_concepts(tpl)
        missing = [c for c in sorted(required_concepts) if c not in artifact_concepts]
        if not missing:
            return True, tpl.name, {}
        failures[tpl.name] = missing

    return False, "", failures


# ─────────────────────────────────────────────────────────────
# 1. Testes Unitários do Motor de Validação Polimórfica (1-de-N)
# ─────────────────────────────────────────────────────────────

def test_polymorphic_disjunction_rule_logic(tmp_path: Path):
    """
    Valida se a regra 'ao menos um template' (1-de-N) funciona corretamente:
    - Artefato que atende ao Template A mas não ao Template B -> APROVADO
    - Artefato que atende ao Template B mas não ao Template A -> APROVADO
    - Artefato que não atende a nenhum -> REPROVADO com diagnóstico
    """
    tpl_dir = tmp_path / "templates"
    tpl_dir.mkdir()

    # Template A: Perfil Operacional (Escopo, Workflow, Contrato)
    (tpl_dir / "operational-tpl.md").write_text(
        "---\nname: op-tpl\n---\n# Perfil Operacional\n## 🛑 CRÍTICO: ESCOPO\n## 📋 Processo Passo a Passo\n## 🤝 Contrato Operacional\n",
        encoding="utf-8"
    )

    # Template B: Perfil Analítico (Escopo, Checklist, Retorno ao Router)
    (tpl_dir / "research-tpl.md").write_text(
        "---\nname: res-tpl\n---\n# Perfil Operacional\n## 🛑 CRÍTICO: ESCOPO\n## ✅ Checklist de Análise\n## 🔄 Retorno ao Router\n",
        encoding="utf-8"
    )

    # Caso 1: Artefato operacional (tem Escopo, Workflow, Contrato)
    art_op = tmp_path / "my-operational.md"
    art_op.write_text("# Perfil Operacional\n## 🛑 CRÍTICO: ESCOPO CIRÚRGICO\n## 📋 Workflow Numerado\n## 🤝 Contrato Operacional\n", encoding="utf-8")
    valid_op, matched_tpl, _ = validate_artifact_sections_against_templates(art_op, tpl_dir)
    assert valid_op is True
    assert matched_tpl == "operational-tpl.md"

    # Caso 2: Artefato analítico (tem Escopo, Checklist, Retorno ao Router)
    art_res = tmp_path / "my-research.md"
    art_res.write_text("# Perfil Operacional\n## 🛑 CRÍTICO: ESCOPO READ-ONLY\n## ✅ Checklist Antes de Concluir\n## 🔄 Retorno ao Router\n", encoding="utf-8")
    valid_res, matched_tpl, _ = validate_artifact_sections_against_templates(art_res, tpl_dir)
    assert valid_res is True
    assert matched_tpl == "research-tpl.md"

    # Caso 3: Artefato incompleto (tem apenas Escopo)
    art_bad = tmp_path / "my-incomplete.md"
    art_bad.write_text("# Perfil Operacional\n## 🛑 CRÍTICO: ESCOPO\n", encoding="utf-8")
    valid_bad, matched_tpl, failures = validate_artifact_sections_against_templates(art_bad, tpl_dir)
    assert valid_bad is False
    assert matched_tpl == ""
    assert "operational-tpl.md" in failures
    assert "research-tpl.md" in failures


# ─────────────────────────────────────────────────────────────
# 2. Integridade Estrutural dos Templates Canônicos do Repositório
# ─────────────────────────────────────────────────────────────

def test_all_contexts_have_non_empty_templates():
    """Valida se as pastas de templates existem e contêm templates válidos."""
    for context_name, tpl_dir in [("agents", AGENTS_DIR / "templates"), ("skills", SKILLS_DIR / "templates"), ("prompts", PROMPTS_DIR / "templates")]:
        assert tpl_dir.exists(), f"Diretório de templates não existe: {tpl_dir}"
        templates = list(tpl_dir.glob("*.md"))
        assert len(templates) >= 1, f"Nenhum template encontrado em {tpl_dir}"
        for tpl in templates:
            h2s = extract_h2_sections(tpl)
            assert len(h2s) >= 4, f"Template {tpl.name} em {context_name} deve ter ao menos 4 seções H2 (encontradas {len(h2s)})"


def test_agent_templates_multiplicity():
    """Valida se o contexto de agents possui os 3 arquétipos previstos (§10 governance-factory-patterns)."""
    agent_tpl_dir = AGENTS_DIR / "templates"
    expected_templates = {"agent-template.md", "operational-agent.md", "research-agent.md"}
    actual_templates = {p.name for p in agent_tpl_dir.glob("*.md")}
    assert expected_templates.issubset(actual_templates), (
        f"Contexto de agents deve conter ao menos os templates {expected_templates}; encontrados: {actual_templates}"
    )


# ─────────────────────────────────────────────────────────────
# 3. SMELL 2.9 — Conformidade Canônica de Seções para Agents
# ─────────────────────────────────────────────────────────────

def test_smell_2_9_all_agents_have_mandatory_scope_and_contract_sections():
    """
    Smell 2.9 (Tier 1): Todo agent em .github/agents/ deve possuir as seções invariantes de
    Escopo (CRÍTICO: ESCOPO) e Formato de Saída / Contrato Operacional.
    """
    agent_files = [p for p in AGENTS_DIR.glob("**/*.agent.md") if "templates" not in p.parts]
    assert len(agent_files) >= 14  # piso da consolidação (meta: 14 agents)

    gaps = []
    for af in agent_files:
        concepts = set(extract_canonical_concept(h) for h in extract_h2_sections(af))
        rel_path = af.relative_to(REPO_ROOT)
        if "escopo" not in concepts:
            gaps.append(f"[{rel_path}] ausência da seção canônica de Escopo ('CRÍTICO: ESCOPO')")
        if "contrato_saida" not in concepts:
            gaps.append(f"[{rel_path}] ausência da seção de Contrato / Formato de Saída")

    assert not gaps, f"Smell 2.9: {len(gaps)} violações de seções invariantes em agents:\n" + "\n".join(gaps[:10])


def test_smell_2_9_root_agents_conform_to_canonical_agent_templates():
    """
    Smell 2.9 (Tier 1): Agents raiz (.github/agents/*.agent.md) devem possuir estrutura completa
    aderente a ao menos um dos 3 templates canônicos (Escopo, Workflow, Contrato/Saída, Retorno Router, Checklist).
    """
    agent_tpl_dir = AGENTS_DIR / "templates"
    root_agents = [p for p in AGENTS_DIR.glob("*.agent.md") if "templates" not in p.parts]
    assert len(root_agents) >= 14

    core_required = {"escopo", "workflow", "contrato_saida", "retorno_router", "checklist"}

    gaps = []
    for ra in root_agents:
        concepts = set(extract_canonical_concept(h) for h in extract_h2_sections(ra))
        # agent-router (ponto de entrada) e agent-root (raiz declarada, ADR-0015) invocam o router e não retornam a ele
        if ra.name in {"agent-router.agent.md", "agent-root.agent.md"}:
            concepts.add("retorno_router")
        missing = core_required - concepts
        if missing:
            rel_path = ra.relative_to(REPO_ROOT)
            gaps.append(f"[{rel_path}] faltam seções canônicas de template: {missing}")

    assert not gaps, f"Smell 2.9: {len(gaps)} root agents divergem da estrutura canônica:\n" + "\n".join(gaps)


# ─────────────────────────────────────────────────────────────
# 4. SMELL 2.10 — Conformidade Canônica de Seções para Prompts
# ─────────────────────────────────────────────────────────────

def test_smell_2_10_all_prompts_have_mandatory_scope_section():
    """
    Smell 2.10 (Tier 1): Todo prompt (.prompt.md) deve possuir o bloco delimitador
    '## 🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO' em conformidade com prompt-template.md.
    """
    prompt_files = [p for p in PROMPTS_DIR.glob("*.prompt.md") if "templates" not in p.parts]
    assert len(prompt_files) >= 15

    gaps = []
    for pf in prompt_files:
        concepts = set(extract_canonical_concept(h) for h in extract_h2_sections(pf))
        if "escopo" not in concepts:
            rel_path = pf.relative_to(REPO_ROOT)
            gaps.append(f"[{rel_path}] ausência da seção obrigatória 'CRÍTICO: ESCOPO E NÃO-ESCOPO'")

    assert not gaps, f"Smell 2.10: {len(gaps)} prompts sem seção de escopo:\n" + "\n".join(gaps)


# ─────────────────────────────────────────────────────────────
# 5. SMELL 2.11 — Conformidade Canônica de Seções para Skills
# ─────────────────────────────────────────────────────────────

def test_smell_2_11_all_skills_have_mandatory_operational_sections():
    """
    Smell 2.11 (Tier 1): Toda skill (SKILL.md) deve possuir ao menos as seções de orientação de uso
    ('Quando Usar') ou de validação/checklist em conformidade com skill-template.md.
    """
    skill_files = [p for p in SKILLS_DIR.glob("**/SKILL.md") if "templates" not in p.parts]
    assert len(skill_files) >= 30

    gaps = []
    for sf in skill_files:
        h2s = extract_h2_sections(sf)
        concepts = set(extract_canonical_concept(h) for h in h2s)
        rel_path = sf.relative_to(REPO_ROOT)

        # Toda skill deve ter orientação de uso/escopo ou diretrizes
        has_usage_or_rules = any(c in concepts for c in ["quando_usar", "problema_resolvido", "workflow", "seguranca", "escopo"])
        if not has_usage_or_rules:
            gaps.append(f"[{rel_path}] ausência de seções de orientação ('Quando Usar' / 'Diretrizes')")

    assert not gaps, f"Smell 2.11: {len(gaps)} skills sem seções operacionais mínimas:\n" + "\n".join(gaps)


# ─────────────────────────────────────────────────────────────
# 6. GATE DE HOMOLOGAÇÃO DE SEÇÕES (ANTI-AD-HOC SECTIONS / TEMPLATE WHITELIST)
# ─────────────────────────────────────────────────────────────

PROHIBITED_DOC_SECTIONS = {
    "docs sempre anexadas",
    "regras herdadas",
    "catálogo / conhecimento base",
    "catalogo / conhecimento base",
    "skills associadas",
    "source docs",
}


def test_homologation_gate_no_unhomologated_sections_in_agents():
    """
    Gate de Homologação: Garante que NENHUM agent (incluindo routers e templates)
    possua seções redundantes ou não homologadas em templates canônicos (ex.: Docs Sempre Anexadas,
    Regras Herdadas, Catálogo / Conhecimento Base, Skills Associadas).
    Inclusões de novas seções exigem homologação prévia em agent-template.md/operational/research/router-agent.md.
    """
    all_agent_files = [
        p for p in AGENTS_DIR.glob("**/*.agent.md")
    ] + [
        p for p in (AGENTS_DIR / "templates").glob("*.md")
    ]
    concrete = {p.name.removesuffix(".agent.md") for p in all_agent_files if p.name.endswith(".agent.md")}
    assert concrete == catalog_agent_ids()
    assert {p.name for p in all_agent_files} >= {"agent-template.md", "router-agent.md"}

    violations = []
    for agent_file in all_agent_files:
        rel_path = agent_file.relative_to(REPO_ROOT)
        h2s = extract_h2_sections(agent_file)
        for h in h2s:
            clean_h = h.lower()
            for prohibited in PROHIBITED_DOC_SECTIONS:
                if prohibited in clean_h:
                    violations.append(f"[{rel_path}] Seção não homologada/proibida: '## {h}'")

    assert not violations, (
        f"Gate de Homologação falhou: {len(violations)} seções não homologadas em agents:\n"
        + "\n".join(violations)
        + "\n-> Dependências documentais devem ser referenciadas por skills/corpo. "
        "Novas seções exigem atualização prévia do template canônico correspondente."
    )


def test_homologation_gate_no_unhomologated_sections_in_prompts():
    """
    Gate de Homologação: Garante que nenhum prompt (.prompt.md) possua seções
    não homologadas de pré-carregamento documental (ex.: Source Docs, Docs Sempre Anexadas,
    Regras Herdadas, Catálogo). Dependências são referenciadas por skills/corpo.
    """
    prompt_files = [p for p in PROMPTS_DIR.glob("*.prompt.md") if "templates" not in p.parts]
    assert len(prompt_files) >= 15

    prohibited_prompt_sections = {
        "source docs",
        "docs sempre anexadas",
        "regras herdadas",
        "catálogo / conhecimento base",
        "catalogo / conhecimento base",
        "skills associadas",
    }

    violations = []
    for prompt_file in prompt_files:
        rel_path = prompt_file.relative_to(REPO_ROOT)
        h2s = extract_h2_sections(prompt_file)
        for h in h2s:
            clean_h = h.lower()
            for prohibited in prohibited_prompt_sections:
                if prohibited in clean_h:
                    violations.append(f"[{rel_path}] Seção não homologada/proibida: '## {h}'")

    assert not violations, (
        f"Gate de Homologação falhou: {len(violations)} seções não homologadas em prompts:\n"
        + "\n".join(violations)
        + "\n-> Prompts devem aderir a prompt-template.md."
    )


def test_homologation_gate_no_unhomologated_sections_in_skills():
    """
    Gate de Homologação: Garante que nenhuma skill (SKILL.md) possua seções não homologadas
    de catálogo ou herança (ex.: Regras Herdadas, Docs Sempre Anexadas, Catálogo / Conhecimento Base).
    Skills devem aderir estritamente à arquitetura Progressive Disclosure de skill-template.md.
    """
    skill_files = [p for p in SKILLS_DIR.glob("**/SKILL.md") if "templates" not in p.parts]
    assert len(skill_files) >= 30

    prohibited_skill_sections = {
        "docs sempre anexadas",
        "catálogo / conhecimento base",
        "catalogo / conhecimento base",
        "skills associadas",
    }

    violations = []
    for skill_file in skill_files:
        rel_path = skill_file.relative_to(REPO_ROOT)
        h2s = extract_h2_sections(skill_file)
        for h in h2s:
            clean_h = h.lower()
            for prohibited in prohibited_skill_sections:
                if prohibited in clean_h:
                    violations.append(f"[{rel_path}] Seção não homologada/proibida: '## {h}'")

    assert not violations, (
        f"Gate de Homologação falhou: {len(violations)} seções não homologadas em skills:\n"
        + "\n".join(violations)
        + "\n-> Skills devem aderir estritamente à estrutura de skill-template.md."
    )


def test_homologation_gate_blocks_unhomologated_injections(tmp_path: Path):
    """
    Valida empiricamente que o gate de homologação bloqueia qualquer injeção ad-hoc de seções
    não homologadas em agents, prompts ou skills caso um template prévio não autorize.
    """
    dummy_agent = tmp_path / "dummy.agent.md"
    dummy_agent.write_text(
        "---\nname: dummy\n---\n# Perfil Operacional\n## 🛑 CRÍTICO: ESCOPO\n## 📌 Docs Sempre Anexadas (pre-fetch obrigatório)\n",
        encoding="utf-8"
    )

    h2s = extract_h2_sections(dummy_agent)
    has_unhomologated = any(
        any(p in h.lower() for p in PROHIBITED_DOC_SECTIONS)
        for h in h2s
    )
    assert has_unhomologated is True, "Gate deveria identificar a seção não homologada como violação"


# ─────────────────────────────────────────────────────────────
# 7. ONDA 5 (CA-06) — Contratos Estritos de Prompts (24), Skills (81) e Blindagem @governance-maintainer
# ─────────────────────────────────────────────────────────────

def test_ca06_all_prompts_have_6_canonical_sections_and_native_variables():
    """
    Valida que todos os 24 prompts (.github/prompts/*.prompt.md) possuem:
    - '🎯 Invocação e Variáveis Nativas' com '${file}', '${selection}', '${workspaceFolder}'
    - '🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO'
    - '📋 Fluxo de Execução Passo a Passo'
    - '✅ Checklist Antes de Apresentar'
    - '📊 Formato de Saída'
    - '⚙️ Protocolo de Execução Obrigatório' e bloco '<execution_protocol>'
    """
    prompt_files = sorted(p for p in PROMPTS_DIR.glob("*.prompt.md") if "templates" not in p.parts)
    assert len(prompt_files) == 24, f"Esperado 24 prompts em {PROMPTS_DIR}, encontrado {len(prompt_files)}"

    required_markers = [
        "🎯 Invocação e Variáveis Nativas",
        "${file}",
        "${selection}",
        "${workspaceFolder}",
        "🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO",
        "📋 Fluxo de Execução Passo a Passo",
        "✅ Checklist Antes de Apresentar",
        "📊 Formato de Saída",
        "⚙️ Protocolo de Execução Obrigatório",
        "<execution_protocol>",
        "</execution_protocol>",
    ]

    violations = []
    for pf in prompt_files:
        content = pf.read_text(encoding="utf-8")
        missing = [m for m in required_markers if m not in content]
        if missing:
            violations.append(f"[{pf.relative_to(REPO_ROOT)}] marcadores ausentes: {missing}")

    assert not violations, f"Violações de contrato nos 23 prompts:\n" + "\n".join(violations)


def test_ca06_all_skills_have_5_canonical_sections_and_frontmatter_triggers():
    """
    Valida que todas as skills (.github/skills/*/SKILL.md) possuem:
    - description no frontmatter com 'Use quando' e 'Não use'
    - Seções H2 obrigatórias: 'Quando Usar', 'Quando NÃO Usar', 'Diretrizes'/'Padrões', 'Checklist', 'Referências'
    """
    skill_files = sorted(p for p in SKILLS_DIR.glob("*/SKILL.md") if "templates" not in p.parts)
    index = json.loads((SKILLS_DIR / ".index.json").read_text(encoding="utf-8"))
    indexed = {entry["name"] for entry in index["skills"]}
    assert {path.parent.name for path in skill_files} == indexed

    violations = []
    for sf in skill_files:
        content = sf.read_text(encoding="utf-8")
        rel_path = sf.relative_to(REPO_ROOT)

        fm_match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---", content)
        fm_text = fm_match.group(1) if fm_match else ""
        if not re.search(r"Use quando", fm_text, re.IGNORECASE):
            violations.append(f"[{rel_path}] frontmatter description sem gatilho 'Use quando'")
        if not re.search(r"N[ãa]o use", fm_text, re.IGNORECASE):
            violations.append(f"[{rel_path}] frontmatter description sem gatilho 'Não use'")

        if sf.parent.name == "verification-before-completion":
            # The documented adaptation uses a numbered procedure and a limits section.
            for heading in ("Quando usar", "Procedimento", "Limites"):
                if f"## {heading}" not in content:
                    violations.append(f"[{rel_path}] seção obrigatória ausente: {heading}")
            procedure = content.split("## Procedimento", 1)[-1].split("## Limites", 1)[0]
            for evidence in ("código de saída", "Registre módulo, comando, resultado", "atualize a evidência"):
                if evidence not in procedure:
                    violations.append(f"[{rel_path}] procedimento não exige: {evidence}")
            for reference in ("superpowers-compatibility.md", "LICENSE.superpowers"):
                if f"references/{reference}" not in content or not (sf.parent / "references" / reference).is_file():
                    violations.append(f"[{rel_path}] referência sem destino válido: {reference}")
            continue
        section_checks = [
            ("Quando Usar", r"^##\s+.*Quando Usar"),
            ("Quando NÃO Usar", r"^##\s+.*Quando N[ÃA]O Usar"),
            ("Diretrizes/Padrões", r"^##\s+.*(Diretrizes|Padr[õo]es)"),
            ("Checklist", r"^##\s+.*Checklist"),
            ("Referências", r"^##\s+.*Refer[êe]ncias"),
        ]
        for label, pattern in section_checks:
            if not re.search(pattern, content, re.IGNORECASE | re.MULTILINE):
                violations.append(f"[{rel_path}] seção obrigatória ausente: {label}")

    assert not violations, f"Violações de contrato nas skills:\n" + "\n".join(violations)


def test_ca06_governance_factory_references_official_templates():
    """
    Blindagem @governance-maintainer.agent.md: garante que o agente fábrica referencia
    explicitamente os templates canônicos oficiais de agents, prompts e skills.
    """
    gf_path = AGENTS_DIR / "governance-maintainer.agent.md"
    assert gf_path.is_file(), f"Arquivo não encontrado: {gf_path}"
    content = gf_path.read_text(encoding="utf-8")

    expected_refs = [
        ".github/agents/templates/agent-template.md",
        ".github/prompts/templates/prompt-template.md",
        ".github/skills/templates/skill-template.md",
    ]
    missing = [ref for ref in expected_refs if ref not in content]
    assert not missing, f"governance-maintainer.agent.md não referencia os templates oficiais: {missing}"

def test_templates_and_factory_enforce_commonmark_safe_formato_de_saida() -> None:
    """Garante que todos os templates SSOT (agents e prompt) e a fábrica exigem Formato de Saída CommonMark-safe."""
    template_paths = [
        REPO_ROOT / ".github" / "agents" / "templates" / "agent-template.md",
        REPO_ROOT / ".github" / "agents" / "templates" / "operational-agent.md",
        REPO_ROOT / ".github" / "agents" / "templates" / "research-agent.md",
        REPO_ROOT / ".github" / "agents" / "templates" / "router-agent.md",
        REPO_ROOT / ".github" / "prompts" / "templates" / "prompt-template.md",
    ]
    for tpl in template_paths:
        content = tpl.read_text(encoding="utf-8")
        rel = tpl.relative_to(REPO_ROOT).as_posix()
        assert "CommonMark" in content and "Formato de Saída" in content, (
            f"[{rel}] deve conter nota/diretriz explícita CommonMark-safe na seção Formato de Saída"
        )
        assert "(`- `)" in content or "lista Markdown" in content, (
            f"[{rel}] deve orientar uso de lista Markdown ('- ') ou linha em branco para campos em Formato de Saída"
        )

    governance_docs = [
        REPO_ROOT / ".github" / "agents" / "governance-maintainer.agent.md",
        REPO_ROOT / ".github" / "skills" / "governance-factory-patterns" / "SKILL.md",
        REPO_ROOT
        / ".github"
        / "skills"
        / "governance-factory-patterns"
        / "references"
        / "artifact-specs-and-stack-topology.md",
        REPO_ROOT / ".github" / "skills" / "agent-contracts" / "SKILL.md",
        REPO_ROOT
        / ".github"
        / "skills"
        / "specialist-hybrid-advisory-implementation-patterns"
        / "SKILL.md",
    ]
    for doc in governance_docs:
        content = doc.read_text(encoding="utf-8")
        rel = doc.relative_to(REPO_ROOT).as_posix()
        assert "CommonMark-safe" in content or "CommonMark-Safe" in content, (
            f"[{rel}] deve exigir validação CommonMark-safe para Formato de Saída"
        )
