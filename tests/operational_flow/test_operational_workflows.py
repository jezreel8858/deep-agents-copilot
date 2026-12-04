"""
test_operational_workflows.py — Suíte determinística para validar o fluxo operacional e
a integridade de transição entre agents (Operational Dynamic Compliance).

Cobre:
1. Validação estática e semântica dos diagramas Mermaid no README.md (fluxo operacional e arquitetura).
2. Consistência e alcançabilidade dos alvos declarados na seção 'Quando Delegar' de cada agent.
3. Conformidade dos 'Golden Paths' operacionais (R-041, R-045, R-047 e pesquisa prévia de governança).
4. Isolamento operacional de agents Read-Only / Advisory (prevenção de mutação direta).
"""
from __future__ import annotations

import json
import re
from pathlib import Path
import pytest
import yaml

from tests.governance_audit._helpers import catalog_agent_ids, read_workflows_full_content
from tools.governance_sync.sync_docs_counts_and_mermaid import validate_mermaid_block_syntax

REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS_DIR = REPO_ROOT / ".github" / "agents"
ROUTING_GRAPH_PATH = AGENTS_DIR / "routing-graph.yaml"
README_PATH = REPO_ROOT / "README.md"

LEGACY_DEPRECATED_AGENTS = {
    "docs-writer",
    "docs-curator",
    "agent-factory",
    "skill-factory",
    "prompt-factory",
    "impact-architect",
    "test-implementation",
    "test-fix",
    "code-summarizer",
    "context-builder",
    "angular-engineer",
    "spring-boot-engineer",
    "spring-reactive-engineer",
}

READONLY_ADVISORY_AGENTS = {
    "agent-auditor",
    "security-reviewer",
    "code-review",
    # Ampliação carry-forward (auditoria Workflow 3 — 2026-09): especialistas read-only
    # despachados por WORKFLOW-TECHNICAL-ANALYSIS sem cobertura de teste equivalente.
    "codegraph-engine",
    "arch-advisor",
    "arch-advisor",
    "arch-advisor",
    "arch-advisor",
    "arch-advisor",
    "arch-advisor",
}


@pytest.fixture(scope="module")
def all_existing_agents() -> dict[str, Path]:
    agents = {}
    for p in AGENTS_DIR.glob("**/*.agent.md"):
        if "templates" in p.parts:
            continue
        agent_id = p.stem.replace(".agent", "")
        agents[agent_id] = p
    return agents


@pytest.fixture(scope="module")
def routing_graph():
    assert ROUTING_GRAPH_PATH.exists()
    with open(ROUTING_GRAPH_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def test_explicit_style_request_routes_to_code_review(routing_graph):
    routes = [
        edge
        for edge in routing_graph["arestas"]
        if edge["de"] == "agent-router"
        and "estilo de código" in edge.get("condicoes", {}).get("keywords", [])
    ]
    assert [(edge["para"], edge.get("modo_revisao")) for edge in routes] == [("code-review", "somente_estilo")]


def _readme_section(content: str, heading: str, level: int) -> str:
    section = re.search(
        rf"(?ms)^#{{{level}}} {re.escape(heading)}[ \t]*\n(.*?)(?=^#{{1,{level}}} |\Z)",
        content,
    )
    assert section, f"Seção ausente no README: {heading}"
    return section[1]


def test_readme_mermaid_syntax_and_integrity(all_existing_agents):
    """Valida os diagramas conceituais em suas respectivas seções."""
    content = re.sub(r"<!--.*?-->", "", README_PATH.read_text(encoding="utf-8"), flags=re.S)
    fence = r"```mermaid[ \t]*\n(.*?)\n```[ \t]*(?=\n|$)"
    blocks = re.findall(fence, content, re.S)
    assert len(blocks) >= 2, "README deve conter os diagramas de fluxo e arquitetura"
    for heading, title in (
        ("Como funciona", "Fluxo operacional"),
        ("Arquitetura", "Componentes e controles de governança"),
    ):
        section = _readme_section(content, heading, level=2)
        diagram = re.search(fence, section, re.S)
        assert diagram, f"Diagrama Mermaid ausente em {heading}"
        assert re.search(rf"(?m)^ *accTitle: {re.escape(title)}[ \t]*$", diagram[1]), (
            f"Título acessível incorreto em {heading}"
        )

    known_agents = catalog_agent_ids() & all_existing_agents.keys()
    agent_suffixes = (
        "router", "engineer", "specialist", "mapper", "sentinel", "auditor",
        "planner", "reviewer", "verifier", "triage", "extractor", "summarizer",
        "gatekeeper", "structuring",
    )
    for idx, block in enumerate(blocks):
        errors = validate_mermaid_block_syntax(block)
        assert not errors, f"Diagrama #{idx}: {errors}"
        header = next(
            line.strip() for line in block.splitlines()
            if line.strip() and not line.lstrip().startswith("%%")
        )
        assert re.fullmatch(r"(?:flowchart|graph) (?:TB|TD|BT|RL|LR)", header), header
        assert block.count("[") == block.count("]"), f"Diagrama #{idx}: colchetes desbalanceados"
        assert block.count("{") == block.count("}"), f"Diagrama #{idx}: chaves desbalanceadas"

        for legacy in LEGACY_DEPRECATED_AGENTS:
            assert legacy not in block, f"Diagrama #{idx} cita agent obsoleto '{legacy}'"

        explicit_agents = set(re.findall(r"@([a-z][a-z0-9]*(?:-[a-z0-9]+)*)", block))
        words = set(re.findall(r"\b[a-z][a-z0-9]+-[a-z0-9-]+\b", block))
        inferred_agents = {word for word in words if any(suffix in word for suffix in agent_suffixes)}
        unknown = (explicit_agents | inferred_agents) - known_agents
        assert not unknown, f"Diagrama #{idx} cita agents desconhecidos: {sorted(unknown)}"


def _assert_readme_agent_table(content: str, expected: set[str]) -> None:
    content = re.sub(r"<!--.*?-->", "", content, flags=re.S)
    content = re.sub(r"(?ms)^`{3,}[^\n]*\n.*?^`{3,}[ \t]*$", "", content)
    section = _readme_section(content, "Agentes e capacidades", level=3)
    table = re.search(
        r"(?m)^\| Papel \| Agentes \| Responsabilidade \|[ \t]*\n"
        r"^\|(?:[ \t]*:?-+:?[ \t]*\|){3}[ \t]*\n"
        r"((?:^\|[^\n]+\|[ \t]*(?:\n|$))+)",
        section,
    )
    assert table, "Tabela de agentes e capacidades ausente ou inválida"

    listed = set()
    agent_ref = r"`[a-z][a-z0-9]*(?:-[a-z0-9]+)*`"
    for row in table[1].splitlines():
        cells = row.strip().strip("|").split("|")
        assert len(cells) == 3, f"Linha inválida da tabela de agentes: {row}"
        agents = cells[1].strip()
        assert re.fullmatch(rf"{agent_ref}(?:,\s*{agent_ref})*", agents), (
            f"Referências inválidas na coluna Agentes: {agents}"
        )
        listed.update(re.findall(r"`([^`]+)`", agents))

    obsolete = listed & LEGACY_DEPRECATED_AGENTS
    unknown = listed - expected - obsolete
    missing = expected - listed
    assert not (obsolete or unknown or missing), (
        f"Agents ausentes: {sorted(missing)}; desconhecidos: {sorted(unknown)}; "
        f"obsoletos: {sorted(obsolete)}"
    )


def test_readme_agent_table_covers_all_canonical_agents(routing_graph, all_existing_agents):
    expected = catalog_agent_ids()
    routed = {node["id"] for node in routing_graph["nos"] if node.get("tipo") in {"downstream", "fallback"}}
    assert routed <= expected, f"Agents do grafo fora do catálogo: {sorted(routed - expected)}"
    assert expected <= all_existing_agents.keys(), (
        f"Agents do catálogo sem definição física: {sorted(expected - all_existing_agents.keys())}"
    )
    _assert_readme_agent_table(README_PATH.read_text(encoding="utf-8"), expected)


@pytest.mark.parametrize(
    ("agents", "diagnostic"),
    [
        ("`agent-root`", r"ausentes: \['agent-router'\]"),
        ("`agent-root`, `agent-router`, `unknown-agent`", r"desconhecidos: \['unknown-agent'\]"),
        ("`agent-root`, `agent-router`, `docs-writer`", r"obsoletos: \['docs-writer'\]"),
    ],
)
def test_readme_agent_table_rejects_missing_unknown_and_obsolete_agents(agents, diagnostic):
    content = f"""### Agentes e capacidades

| Papel | Agentes | Responsabilidade |
|---|---|---|
| Coordenação | {agents} | Coordenar o fluxo. |

<!-- `agent-router` -->
Outro texto cita `agent-router`.

```md
| Histórico | `agent-router` | Exemplo antigo. |
```

### Histórico

| Papel | Agentes | Responsabilidade |
|---|---|---|
| Coordenação | `agent-router` | Coordenar o fluxo. |
"""
    with pytest.raises(AssertionError, match=diagnostic):
        _assert_readme_agent_table(content, {"agent-root", "agent-router"})


def test_when_delegating_targets_are_real_agents(all_existing_agents):
    """Valida se todo agent citado na seção 'Quando Delegar' de cada .agent.md existe no catálogo"""
    for agent_id, file_path in all_existing_agents.items():
        content = file_path.read_text(encoding="utf-8")
        if "## Quando Delegar" not in content:
            continue

        quando_delegar_section = content.split("## Quando Delegar", 1)[1]
        if "\n## " in quando_delegar_section:
            quando_delegar_section = quando_delegar_section.split("\n## ", 1)[0]

        targets = set()
        # Captura @agent-name mas ignora escopos de pacotes npm como @optave/codegraph
        raw_mentions = re.findall(r'@([a-z0-9-]+(?:/[a-z0-9-]+)?)', quando_delegar_section)
        for m in raw_mentions:
            if "/" not in m:
                targets.add(m)
        targets.update(re.findall(r'\[@?([a-z0-9-]+)\]\(', quando_delegar_section))

        for target in targets:
            if target in {"agent", "plan", "commit", "review", "implement", "validate", "audit"}:
                continue
            assert target in all_existing_agents, f"[{file_path.name}] Seção 'Quando Delegar' referencia agent inexistente: '@{target}'"
            assert target not in LEGACY_DEPRECATED_AGENTS, f"[{file_path.name}] Seção 'Quando Delegar' referencia agent obsoleto: '@{target}'"


def test_operational_golden_path_router_to_prompt_structuring(routing_graph):
    """Golden Path 1 (R-041): agent-router deve obrigatoriamente rotear primeiro para arch-advisor (modo prompt_synthesis)"""
    arestas = routing_graph["arestas"]
    has_r041_edge = any(
        a.get("de") == "agent-router" and a.get("para") == "arch-advisor" and a.get("modo") == "prompt_synthesis"
        for a in arestas
    )
    assert has_r041_edge


def test_operational_golden_path_refactor_requires_codegraph(all_existing_agents):
    """Golden Path 2 (R-045): arch-advisor (modo refactoring_planning) deve delegar compulsoriamente para codegraph-engine"""
    planner_file = REPO_ROOT / ".github" / "skills" / "refactoring-planning-patterns" / "references" / "modo-refactoring-planning.md"
    assert planner_file.is_file()
    content = planner_file.read_text(encoding="utf-8")
    assert "codegraph-engine" in content


def test_operational_golden_path_governance_maintainer_create_requires_deep_search(all_existing_agents):
    """Golden Path 3: governance-maintainer (modo create) deve exigir pesquisa prévia do deep-search"""
    factory_file = all_existing_agents.get("governance-maintainer")
    assert factory_file is not None
    content = factory_file.read_text(encoding="utf-8")
    assert "deep-search" in content


def test_operational_golden_path_ddd_mapper_requires_codegraph(all_existing_agents):
    """Golden Path 4: arch-advisor (modo ddd) deve consumir o mapa estrutural de codegraph-engine"""
    ddd_file = REPO_ROOT / ".github" / "skills" / "refactoring-planning-patterns" / "references" / "modo-ddd.md"
    assert ddd_file.is_file()
    content = ddd_file.read_text(encoding="utf-8")
    assert "codegraph-engine" in content


def test_readonly_advisory_agents_do_not_contain_mutation_tools(all_existing_agents):
    """Valida se nenhum agent Read-Only possui ferramentas de mutação direta no frontmatter"""
    mutation_tools = {"create_file", "insert_edit_into_file", "replace_string_in_file"}

    for agent_id in READONLY_ADVISORY_AGENTS:
        file_path = all_existing_agents.get(agent_id)
        assert file_path is not None
        content = file_path.read_text(encoding="utf-8")

        tools_match = re.search(r'tools:\s*(\[[^\]]*\])', content)
        if tools_match:
            tools = tools_match.group(1)
            for m_tool in mutation_tools:
                assert m_tool not in tools, f"Agent Read-Only '{agent_id}' possui tool mutativa: '{m_tool}'"


WORKFLOWS_MD_PATH = AGENTS_DIR / "workflows.md"
CLAUDE_MD_PATH = REPO_ROOT / "CLAUDE.md"
HANDOFF_SKILL_PATH = REPO_ROOT / ".github" / "skills" / "handoff-governance" / "SKILL.md"
CANONICAL_WORKFLOW_IDS = {
    "WORKFLOW-BUG-FIX",
    "WORKFLOW-REFACTORING",
    "WORKFLOW-TECHNICAL-ANALYSIS",
    "WORKFLOW-FEATURE-DEVELOPMENT",
    "WORKFLOW-GOVERNANCE-MAINTENANCE",
}
def test_workflows_specification_file_exists_and_covers_all_five():
    """Valida que workflows.md (+ arquivos fatiados em .github/agents/workflows/,
    fatiamento modular) existe, possui sintaxe válida e cobre os 5 workflows canônicos (R-050)."""
    assert WORKFLOWS_MD_PATH.exists(), f"Arquivo de especificação não encontrado: {WORKFLOWS_MD_PATH}"
    content = read_workflows_full_content(REPO_ROOT)
    for wf_id in CANONICAL_WORKFLOW_IDS:
        assert wf_id in content, f"workflows.md deve especificar o workflow: {wf_id}"
    assert "workflow_tracking" in content, "workflows.md deve documentar o bloco workflow_tracking de handoff"
def test_routing_graph_declares_all_five_workflows(routing_graph):
    """Valida que routing-graph.yaml declara o bloco 'workflows' com os 5 pipelines e estados finitos."""
    assert "workflows" in routing_graph, "routing-graph.yaml deve conter bloco 'workflows' (R-050)"
    declared_wf_ids = {wf["id"] for wf in routing_graph["workflows"]}
    assert CANONICAL_WORKFLOW_IDS.issubset(declared_wf_ids), (
        f"routing-graph.yaml deve conter todos os 5 workflows canônicos. Declarados: {declared_wf_ids}"
    )
    for wf in routing_graph["workflows"]:
        assert "estados" in wf, f"Workflow {wf['id']} deve declarar lista de estados"
        assert len(wf["estados"]) >= 3, f"Workflow {wf['id']} deve ter ao menos 3 etapas de execução"
        assert "gatilhos" in wf, f"Workflow {wf['id']} deve listar gatilhos de ativação"
def test_fast_path_bypass_in_prompt_structuring_edge(routing_graph):
    """Valida que a aresta de arch-advisor (modo prompt_synthesis) possui gatilho de fast_path_bypass configurado."""
    structuring_edge = next(
        (a for a in routing_graph["arestas"] if a.get("para") == "arch-advisor" and a.get("modo") == "prompt_synthesis"),
        None,
    )
    assert structuring_edge is not None, "Aresta para arch-advisor (modo prompt_synthesis) não encontrada"
    condicoes = structuring_edge.get("condicoes", {})
    assert "fast_path_bypass" in condicoes, "Aresta arch-advisor (modo prompt_synthesis) deve declarar 'fast_path_bypass'"
def test_r050_and_r041_normative_rules_in_claude_md():
    """Valida que CLAUDE.md possui R-050 formalizada e R-041 com Fast-Path determinístico."""
    content = CLAUDE_MD_PATH.read_text(encoding="utf-8")
    assert "R-050" in content, "CLAUDE.md deve formalizar a regra R-050"
    assert "WORKFLOW-BUG-FIX" in content, "CLAUDE.md R-050 deve declarar WORKFLOW-BUG-FIX"
    assert "Fast-Path" in content, "CLAUDE.md deve documentar a política de Fast-Path"
def test_handoff_governance_supports_workflow_tracking():
    """Valida que handoff-governance/SKILL.md inclui o schema de workflow_tracking."""
    content = HANDOFF_SKILL_PATH.read_text(encoding="utf-8")
    assert "workflow_tracking:" in content
    assert "workflow_id:" in content
    assert "etapa_atual:" in content
    assert "proximos_agentes_permitidos:" in content


def test_workflows_support_fast_chaining_circuit_breaker_and_multi_project():
    """Valida que workflows.md documenta Fast-Chaining (R-050.1), Circuit Breaker/Rollback (R-050.2)
    e Multi-Project Target Tracking (R-050.3)."""
    content = read_workflows_full_content(REPO_ROOT)
    assert "Fast-Chaining" in content, "workflows.md deve especificar o protocolo de Fast-Chaining"
    assert "Circuit Breaker" in content, "workflows.md deve especificar o Circuit Breaker"
    assert "projeto_alvo" in content, "workflows.md deve especificar o rastreamento de projeto_alvo"
    assert "carry_over_state" in content, "workflows.md deve especificar a transferência de estado no chaining"



def test_workflows_support_quality_review_loop_r050_4():
    """Valida que workflows.md documenta o Loop de Revisão de Qualidade (§ 1.5, R-050.4)
    e que os 6 workflows aplicáveis possuem a referência cruzada com teto de 3 iterações."""
    content = read_workflows_full_content(REPO_ROOT)
    assert "### 1.5 Loop de Revisão de Qualidade (Quality Review Loop)" in content
    assert "Evaluator-Optimizer" in content
    assert "quality_review_loop:" in content
    assert "max_iteracoes: 3" in content
    
    # Valida presença da referência cruzada nos 6 workflows aplicáveis
    assert content.count("Loop de Revisão de Qualidade (§ 1.5)") >= 6
    
    # Valida presença da regra normativa em CLAUDE.md
    claude_content = (REPO_ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    assert "R-050.4" in claude_content
    assert "Loop de Revisão de Qualidade" in claude_content

def test_handoff_governance_v13_schema():
    """Valida que handoff-governance/SKILL.md formaliza a v1.3 com projeto_alvo e chaining."""
    content = HANDOFF_SKILL_PATH.read_text(encoding="utf-8")
    assert 'versao: "1.3"' in content, "SKILL.md deve declarar versao 1.3 do schema"
    assert "projeto_alvo:" in content, "SKILL.md deve conter projeto_alvo no workflow_tracking"
    assert "chaining:" in content, "SKILL.md deve conter chaining no workflow_tracking"
    assert "root_path:" in content, "SKILL.md deve declarar root_path do projeto alvo"


def test_agent_router_fast_chaining_and_target_project():
    """Valida que agent-router.agent.md formaliza o Fast-Chaining e a resolução de projeto-alvo."""
    router_path = AGENTS_DIR / "agent-router.agent.md"
    content = router_path.read_text(encoding="utf-8")
    assert "Fast-Chaining" in content, "agent-router deve conter regra de Fast-Chaining"
    assert "workflow_tracking.projeto_alvo" in content, "agent-router deve resolver projeto_alvo"


def test_workflow_bug_fix_edge_scenarios_and_state_bag(routing_graph):
    """Valida que WORKFLOW-BUG-FIX cobre cenários de layout, DDL, repro gate, baseline e typed state bag."""
    content_wf = read_workflows_full_content(REPO_ROOT)
    assert "Repro Gate" in content_wf, "workflows.md deve especificar o Repro Gate para bugs intermitentes"
    assert "Layout Spec" in content_wf, "workflows.md deve especificar a ramificação de Layout/CSS"
    assert "Migração DDL" in content_wf, "workflows.md deve cobrir dependência de DDL via developer"
    assert "workflow_state:" in content_wf, "workflows.md deve definir o Typed State Bag do Workflow 1"
    assert "RCA estruturado" in content_wf or "5 Whys" in content_wf or "Fishbone" in content_wf, "workflows.md deve especificar RCA estruturado"
    assert "evidence before hypothesis" in content_wf, "workflows.md deve exigir evidence before hypothesis com 2 fontes independentes"
    assert "flaky" in content_wf and "regressao_real" in content_wf, "workflows.md deve classificar flaky vs regressao_real"
    assert "blast_radius_estimado:" in content_wf, "workflows.md deve declarar blast_radius_estimado no State Bag"
    assert "rollback_plan:" in content_wf, "workflows.md deve declarar rollback_plan no State Bag"
    assert "mini_mutation_check:" in content_wf, "workflows.md deve declarar mini_mutation_check no State Bag"
    assert "observacao_pos_fix:" in content_wf, "workflows.md deve declarar observacao_pos_fix no State Bag"

    # Validação estrutural no routing-graph.yaml
    wf1 = next((wf for wf in routing_graph.get("workflows", []) if wf["id"] == "WORKFLOW-BUG-FIX"), None)
    assert wf1 is not None, "WORKFLOW-BUG-FIX deve existir no routing-graph.yaml"
    assert "rca_estruturado" in wf1, "Workflow 1 deve ter bloco rca_estruturado no routing-graph.yaml"
    assert wf1["rca_estruturado"]["regra_evidencia"] == "evidence_before_hypothesis_2_fontes_independentes"
    assert "blast_radius_e_rollback" in wf1, "Workflow 1 deve declarar blast_radius_e_rollback"
    assert "validacao_anti_falso_verde" in wf1, "Workflow 1 deve declarar validacao_anti_falso_verde"
    assert "observacao_pos_fix" in wf1, "Workflow 1 deve declarar observacao_pos_fix"

    estados = wf1.get("estados", [])
    assert any("developer" in e.get("agent", "") for e in estados), "Workflow 1 deve incluir developer para layout"
    assert any("developer" in str(e.get("sub_rotinas_permitidas", [])) for e in estados), "Workflow 1 deve suportar developer"
    
    etapa1 = next((e for e in estados if e["etapa"] == 1), {})
    assert "rca_gate" in etapa1, "Etapa 1 deve definir rca_gate"
    assert "classificacao_defeito" in etapa1, "Etapa 1 deve definir classificacao_defeito"

    etapa_plan = next((e for e in estados if e.get("nome") == "implementation_plan_authoring"), {})
    assert "arch-advisor" in etapa_plan.get("agent", "")
    assert etapa_plan.get("regra") == "R-064"

    etapa_fix = next((e for e in estados if e.get("nome") == "surgical_bug_fix"), {})
    assert "pre_requisito_diff" in etapa_fix, "Etapa de fix deve exigir pre_requisito_diff com blast radius e rollback"
    assert etapa_fix.get("requires_plan") is True

    etapa_green = next((e for e in estados if e.get("nome") == "green_test_and_linter_validation"), {})
    assert "mini_mutation_check" in etapa_green, "Etapa de green test deve exigir mini_mutation_check"

    etapa_gate = next((e for e in estados if e.get("nome") == "quality_gate_and_pr"), {})
    assert "observacao_pos_fix" in etapa_gate, "Etapa de quality gate deve exigir observacao_pos_fix"

def test_workflow_refactoring_edge_scenarios_and_state_bag(routing_graph):
    """Valida que WORKFLOW-REFACTORING cobre cenários de Golden Master, Breaking Changes,
    Expand and Contract (BD), Árvore Mikado e Typed State Bag."""
    content_wf = read_workflows_full_content(REPO_ROOT)
    assert "Golden Master" in content_wf, "workflows.md deve especificar Golden Master Safety Net para código legado"
    assert "Contract & Deprecation Plan" in content_wf or "Contract Testing" in content_wf, "workflows.md deve cobrir gate de breaking change/contratos"
    assert "Pact-style" in content_wf or "consumer-driven" in content_wf, "workflows.md deve especificar Contract Testing (Pact-style / consumer-driven)"
    assert "Expand and Contract" in content_wf, "workflows.md deve cobrir refatoração de schema de banco"
    assert "Mikado Method" in content_wf, "workflows.md deve documentar decomposição Mikado"
    assert "alvo_refatoracao:" in content_wf, "workflows.md deve definir o Typed State Bag do Workflow 2"
    assert "contract_testing:" in content_wf, "workflows.md deve definir contract_testing no State Bag do Workflow 2"
    assert "redundancia_proporcional:" in content_wf, "workflows.md deve definir redundancia_proporcional no State Bag"
    assert "blast_radius_revertido:" in content_wf, "workflows.md deve definir blast_radius_revertido no State Bag"

    # Validação estrutural no routing-graph.yaml
    wf2 = next((wf for wf in routing_graph.get("workflows", []) if wf["id"] == "WORKFLOW-REFACTORING"), None)
    assert wf2 is not None, "WORKFLOW-REFACTORING deve existir no routing-graph.yaml"
    assert "contract_testing" in wf2, "Workflow 2 deve declarar contract_testing"
    assert "redundancia_proporcional_blast_radius" in wf2, "Workflow 2 deve declarar redundancia_proporcional_blast_radius"
    assert "rollback_governado" in wf2, "Workflow 2 deve declarar rollback_governado"

    estados = wf2.get("estados", [])
    assert any("golden master" in str(e.get("safety_net_gate", "")) for e in estados), "Workflow 2 deve ter safety_net_gate"
    assert any("arch-advisor" in str(e.get("sub_rotinas_permitidas", [])) for e in estados), "Workflow 2 deve ter sub-rotina de contratos"
    assert any("developer" in str(e.get("sub_rotinas_permitidas", [])) for e in estados), "Workflow 2 deve suportar developer"
    assert any("mikado_method" in str(e.get("estrategia_decomposicao", "")) for e in estados), "Workflow 2 deve declarar mikado_method"

    etapa2 = next((e for e in estados if e["etapa"] == 2), {})
    assert "contract_gate" in etapa2, "Etapa 2 deve ter contract_gate"

    etapa_review = next((e for e in estados if e.get("nome") == "ground_truth_validation_and_review"), {})
    assert "redundancia_proporcional" in etapa_review, "Etapa de review deve ter redundancia_proporcional"
    assert "blast_radius_revertido" in etapa_review.get("circuit_breaker", ""), "Etapa de review deve registrar blast_radius_revertido no circuit breaker"

def test_workflow_bug_fix_and_refactoring_rigor_and_governance_parity(routing_graph):
    """Valida garantias contratuais e invariantes de governança R-050/R-055 para WORKFLOW-BUG-FIX e WORKFLOW-REFACTORING:
    - Invariante 14: RCA estruturado (5 Whys / Fishbone) com dupla fonte observável, classificação flaky vs real,
      declaração prévia de blast radius/rollback, mini mutation-check e observação pós-fix canary.
    - Invariante 15: Contract Testing (Pact-style consumer-driven), redundância proporcional ao blast radius
      (auditoria reversa de símbolos, mini mutation gate, differential replay leve) e rollback com blast radius revertido.
    """
    content_wf = read_workflows_full_content(REPO_ROOT)
    assert "14. **Invariante de RCA Estruturado, Dupla Evidência e Mini Mutation em Bugfix (WORKFLOW-BUG-FIX)**:" in content_wf
    assert "15. **Invariante de Contract Testing, Redundância Proporcional e Rollback com Blast Radius Revertido em Refatoração (WORKFLOW-REFACTORING)**:" in content_wf
    assert "reverse_symbol_audit" in content_wf or "Auditoria Reversa de Símbolos" in content_wf
    assert "mini_mutation_gate" in content_wf or "Mini Mutation Gate" in content_wf
    assert "differential_replay_leve" in content_wf or "Differential Replay Leve" in content_wf

def test_workflow_technical_analysis_edge_scenarios_and_proposals(routing_graph):
    """Valida que WORKFLOW-TECHNICAL-ANALYSIS cobre arquitetura de stack (Angular, Spring, EJB),
    análise composta, tabela de propostas acionáveis para Fast-Chaining e Typed State Bag."""
    content_wf = read_workflows_full_content(REPO_ROOT)
    assert "arch-advisor" in content_wf, "workflows.md deve incluir arch-advisor"
    assert "arch-advisor" in content_wf, "workflows.md deve incluir arch-advisor"
    assert "Sub-rotina Analítica Composta" in content_wf, "workflows.md deve especificar análise composta"
    assert "Tabela Mandatória de Propostas Acionáveis" in content_wf, "workflows.md deve exigir tabela de propostas"
    assert "propostas_acionaveis:" in content_wf, "workflows.md deve definir propostas_acionaveis no State Bag"

    # Validação estrutural no routing-graph.yaml
    wf3 = next((wf for wf in routing_graph.get("workflows", []) if wf["id"] == "WORKFLOW-TECHNICAL-ANALYSIS"), None)
    assert wf3 is not None, "WORKFLOW-TECHNICAL-ANALYSIS deve existir no routing-graph.yaml"
    estados = wf3.get("estados", [])
    etapa1 = next((e for e in estados if e["etapa"] == 1), {})
    permitidos = etapa1.get("agents_permitidos", [])
    assert "arch-advisor" in permitidos, "Workflow 3 deve permitir arch-advisor"
    assert "arch-advisor" in permitidos, "Workflow 3 deve permitir arch-advisor"
    assert "arch-advisor" in permitidos, "Workflow 3 deve permitir query tuners"

def test_workflow_feature_development_edge_scenarios_and_state_bag(routing_graph):
    """Valida que WORKFLOW-FEATURE-DEVELOPMENT cobre particionamento de escopo (Fullstack/Back/Front),
    Checkpoint de Blueprint, Contract-First TDD, Security Gate (OWASP) e Typed State Bag."""
    content_wf = read_workflows_full_content(REPO_ROOT)
    assert "Checkpoint de Blueprint" in content_wf, "workflows.md deve exigir Checkpoint de Blueprint"
    assert "Contract-First" in content_wf, "workflows.md deve exigir Contract-First TDD"
    assert "Security Review (OWASP)" in content_wf, "workflows.md deve incluir security-reviewer no gate"
    assert "feature_id:" in content_wf, "workflows.md deve definir Typed State Bag do Workflow 4"

    # Validação estrutural no routing-graph.yaml
    wf4 = next((wf for wf in routing_graph.get("workflows", []) if wf["id"] == "WORKFLOW-FEATURE-DEVELOPMENT"), None)
    assert wf4 is not None, "WORKFLOW-FEATURE-DEVELOPMENT deve existir no routing-graph.yaml"
    estados = wf4.get("estados", [])
    etapa3 = next((e for e in estados if e["etapa"] == 3), {})
    assert "aprovacao_blueprint" in str(etapa3.get("checkpoint_humano", "")), "Workflow 4 deve ter checkpoint_humano na etapa 3"
    assert "fullstack" in str(etapa3.get("particionamento_escopo", [])), "Workflow 4 deve suportar particionamento de escopo"

    etapa_gate = next((e for e in estados if e.get("nome") == "quality_gate_and_pr_preparation"), {})
    assert "security-reviewer" in str(etapa_gate.get("sub_rotinas_permitidas", [])), "Workflow 4 deve ter security-reviewer no gate"

def test_workflow_governance_maintenance_edge_scenarios_and_state_bag(routing_graph):
    """Valida que WORKFLOW-GOVERNANCE-MAINTENANCE cobre pesquisa prévia de mercado via deep-search,
    Checkpoint de Aprovação Humana, Sincronização Quádrupla SSOT (R-015), Quality Gate Tier 1 e State Bag."""
    content_wf = read_workflows_full_content(REPO_ROOT)
    assert "Pesquisa Prévia de Mercado" in content_wf, "workflows.md deve especificar pesquisa prévia"
    assert "Checkpoint de Aprovação" in content_wf, "workflows.md deve exigir aprovação humana"
    assert "Sincronização Quádrupla SSOT" in content_wf, "workflows.md deve exigir sincronização quádrupla R-015"
    assert "Quality Gate de Governança (Tier 1)" in content_wf, "workflows.md deve incluir gate de testes de governança"
    assert "tipo_demanda:" in content_wf, "workflows.md deve definir Typed State Bag do Workflow 5"

    # Validação estrutural no routing-graph.yaml
    wf5 = next((wf for wf in routing_graph.get("workflows", []) if wf["id"] == "WORKFLOW-GOVERNANCE-MAINTENANCE"), None)
    assert wf5 is not None, "WORKFLOW-GOVERNANCE-MAINTENANCE deve existir no routing-graph.yaml"
    estados = wf5.get("estados", [])
    etapa1 = next((e for e in estados if e["etapa"] == 1), {})
    assert "deep-search" in str(etapa1.get("sub_rotinas_permitidas", [])), "Workflow 5 deve permitir deep-search na etapa 1"

    etapa_batch = next((e for e in estados if e.get("nome") == "governed_batch_execution"), {})
    assert etapa_batch.get("sincronizacao_quadrupla_r015") is True, "Workflow 5 deve declarar sincronizacao_quadrupla_r015"
    assert etapa_batch.get("requires_plan") is True

    etapa_gate = next((e for e in estados if e.get("nome") == "tier1_governance_quality_gate"), {})
    assert "pytest" in str(etapa_gate.get("validacao_automatizada", "")), "Workflow 5 deve ter validacao_automatizada na etapa de gate"



def test_workflow_dependency_remediation_edge_scenarios_and_state_bag(routing_graph):
    """Valida que WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION cobre triagem SCA, blast radius,
    bump de manifesto, adaptação de breaking changes e Typed State Bag."""
    content_wf = read_workflows_full_content(REPO_ROOT)
    assert "WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION" in content_wf
    assert "Triagem de Vulnerabilidade & Advisory" in content_wf
    assert "Mapeamento de Blast Radius da Dependência" in content_wf
    assert "tipo_remediacao:" in content_wf, "workflows.md deve definir Typed State Bag do Workflow 6"

    wf6 = next((wf for wf in routing_graph.get("workflows", []) if wf["id"] == "WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION"), None)
    assert wf6 is not None, "WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION deve existir no routing-graph.yaml"
    estados = wf6.get("estados", [])
    etapa1 = next((e for e in estados if e["etapa"] == 1), {})
    assert "security-reviewer" in etapa1.get("agent", "")
    etapa2 = next((e for e in estados if e["etapa"] == 2), {})
    assert "codegraph-engine" in etapa2.get("agent", "")


def test_workflow_framework_migration_edge_scenarios_and_state_bag(routing_graph):
    """Valida que WORKFLOW-FRAMEWORK-MIGRATION cobre avaliação de compatibilidade pre-flight,
    decomposição em fases, codemods automatizados, testes de paridade e State Bag."""
    content_wf = read_workflows_full_content(REPO_ROOT)
    assert "WORKFLOW-FRAMEWORK-MIGRATION" in content_wf
    assert "Pre-Flight Compatibility Assessment" in content_wf
    assert "Migration Phasing & Blueprint" in content_wf
    assert "stack_migracao:" in content_wf, "workflows.md deve definir Typed State Bag do Workflow 7"

    wf7 = next((wf for wf in routing_graph.get("workflows", []) if wf["id"] == "WORKFLOW-FRAMEWORK-MIGRATION"), None)
    assert wf7 is not None, "WORKFLOW-FRAMEWORK-MIGRATION deve existir no routing-graph.yaml"
    estados = wf7.get("estados", [])
    etapa1 = next((e for e in estados if e["etapa"] == 1), {})
    assert "arch-advisor" in etapa1.get("agent", "")
    etapa2 = next((e for e in estados if e["etapa"] == 2), {})
    assert "aprovacao_fases_migracao" in str(etapa2.get("checkpoint_humano", ""))


def test_workflow_framework_migration_depara_matrix_and_brownfield_reconciliation(routing_graph):
    """Valida garantias contratuais de eliminação de gaps em WORKFLOW-FRAMEWORK-MIGRATION:
    - Decomposição exaustiva nas 5 Dimensões Críticas
    - Sub-estado 1b de Reconciliação Delta em cenários Brownfield In-Flight
    - Obrigatoriedade da Matriz De-Para com taxonomia estrita de status
    - Dual-Verification Gate com resolução integral (zero pendentes/divergentes)
    """
    content_wf = read_workflows_full_content(REPO_ROOT)
    assert "A Estratégia de Prevenção de Gaps em 5 Dimensões Críticas:" in content_wf
    assert "Dimensão 1: Borda, Contratos de Entrada & Validações Fail-Fast" in content_wf
    assert "Dimensão 3: Pegada de Persistência Relacional & Transações" in content_wf
    assert "Dimensão 4: Efeitos Colaterais & Integrações Downstream" in content_wf
    assert "A Matriz De-Para de Migração & Rastreabilidade de Gaps" in content_wf
    assert "Reconciliação Delta & Auditoria de Gaps Pré-Existentes" in content_wf
    assert "matriz_de_para_ref:" in content_wf
    assert "cenario_migracao:" in content_wf

    wf7 = next((wf for wf in routing_graph.get("workflows", []) if wf["id"] == "WORKFLOW-FRAMEWORK-MIGRATION"), None)
    assert wf7 is not None
    assert "matriz_de_para_obrigatoria" in wf7
    assert wf7["matriz_de_para_obrigatoria"]["taxonomia_status"] == ["MIGRADO", "PENDENTE", "DIVERGENTE", "DESACOPLADO", "OBSOLETO"]
    
    estados = wf7.get("estados", [])
    etapa_gate = next((e for e in estados if e.get("nome") == "refinement_and_parity_testing"), {})
    assert "matriz_de_para_100_resolvida" in etapa_gate.get("gate", "")


def test_workflow_release_readiness_edge_scenarios_and_state_bag(routing_graph):
    """Valida que WORKFLOW-RELEASE-READINESS cobre auditoria de contratos OpenAPI, rollout DDL
    com rollback testado, varredura de segredos, packaging semântico e State Bag."""
    content_wf = read_workflows_full_content(REPO_ROOT)
    assert "WORKFLOW-RELEASE-READINESS" in content_wf
    assert "Contract & API Compatibility Audit" in content_wf
    assert "Database Rollout Pre-Flight" in content_wf
    assert "release_versao:" in content_wf, "workflows.md deve definir Typed State Bag do Workflow 8"

    wf8 = next((wf for wf in routing_graph.get("workflows", []) if wf["id"] == "WORKFLOW-RELEASE-READINESS"), None)
    assert wf8 is not None, "WORKFLOW-RELEASE-READINESS deve existir no routing-graph.yaml"
    estados = wf8.get("estados", [])
    etapa1 = next((e for e in estados if e["etapa"] == 1), {})
    assert "arch-advisor" in etapa1.get("agent", "")
    etapa2 = next((e for e in estados if e["etapa"] == 2), {})
    assert etapa2["agent"] == "code-review"
    assert {"idempotencia_ddl", "script_rollback_testado", "sem_drop_destrutivo"} <= set(etapa2["verificacoes"])
    templates = json.loads((REPO_ROOT / ".github/agents/workflows/pipeline-templates.json").read_text(encoding="utf-8"))
    db_stage = next(stage for stage in templates["workflows"][wf8["id"]]["stages"] if stage["nome"] == "preflight_banco")
    assert db_stage["agent"] == "@code-review"
    assert not db_stage.get("mutates", False)
    etapa4 = next((e for e in estados if e["etapa"] == 4), {})
    assert "pr-gatekeeper" in etapa4.get("agent", "")


def test_workflow_prompt_synthesis_edge_scenarios_and_state_bag(routing_graph):
    """Valida que WORKFLOW-PROMPT-SYNTHESIS cobre elicitação no problem space, grounding AST,
    restrições e não-escopo, otimização para prompt caching, emissão em bloco markdown e State Bag."""
    content_wf = read_workflows_full_content(REPO_ROOT)
    assert "WORKFLOW-PROMPT-SYNTHESIS" in content_wf
    assert "Elicitação & Problem Space" in content_wf or "Elicitação & Intake" in content_wf
    assert "Context Grounding & AST Mining" in content_wf
    assert "prompt_alvo:" in content_wf, "workflows.md deve definir Typed State Bag do Workflow 9"

    wf9 = next((wf for wf in routing_graph.get("workflows", []) if wf["id"] == "WORKFLOW-PROMPT-SYNTHESIS"), None)
    assert wf9 is not None, "WORKFLOW-PROMPT-SYNTHESIS deve existir no routing-graph.yaml"
    estados = wf9.get("estados", [])
    etapa1 = next((e for e in estados if e["etapa"] == 1), {})
    assert "arch-advisor" in etapa1.get("agent", "") or "arch-advisor" in str(etapa1.get("co_agentes", []))
    etapa2 = next((e for e in estados if e["etapa"] == 2), {})
    assert "codegraph-engine" in etapa2.get("agent", "")
    etapa4 = next((e for e in estados if e["etapa"] == 4), {})
    assert "arch-advisor" in etapa4.get("agent", "")
    etapa5 = next((e for e in estados if e["etapa"] == 5), {})
    assert etapa5.get("formato_entrega") == "markdown_code_block"
    assert "Invariante de Visibilidade Progressiva" in content_wf, "workflows.md deve exigir visibilidade progressiva no Workflow 9"
    assert "Painel de Evidências" in content_wf, "workflows.md deve exigir Painel de Evidências no Workflow 9"
    assert "Invariante de Invocação Compulsória do Motor de Grafo" in content_wf, "workflows.md deve exigir invocação compulsória de @codegraph-engine na Etapa 2"
    assert "Invariante de Interrupção Compulsória por Ambiguidade" in content_wf, "workflows.md deve exigir Invariante 19 de interrupção compulsória"
