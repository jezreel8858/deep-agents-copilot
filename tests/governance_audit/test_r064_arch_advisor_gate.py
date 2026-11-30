"""Valida a guarda R-064 do agente roteador, dos papéis de entrega e do grafo."""
from __future__ import annotations

from pathlib import Path
import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
ROUTING_GRAPH_PATH = REPO_ROOT / ".github" / "agents" / "routing-graph.yaml"
AGENTS_ROOT = ROUTING_GRAPH_PATH.parent

CODE_WORKFLOWS = [
    "WORKFLOW-BUG-FIX",
    "WORKFLOW-REFACTORING",
    "WORKFLOW-FEATURE-DEVELOPMENT",
    "WORKFLOW-GOVERNANCE-MAINTENANCE",
    "WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION",
    "WORKFLOW-FRAMEWORK-MIGRATION",
]


@pytest.fixture(scope="session")
def routing_graph_data():
    """Carrega o conteúdo parseado de routing-graph.yaml."""
    assert ROUTING_GRAPH_PATH.exists(), f"routing-graph.yaml não encontrado em {ROUTING_GRAPH_PATH}"
    content = ROUTING_GRAPH_PATH.read_text(encoding="utf-8")
    return yaml.safe_load(content) or {}


def test_workflow_framework_migration_arch_advisor_precedes_codemod(routing_graph_data):
    migration = next(
        item for item in routing_graph_data["workflows"]
        if item["id"] == "WORKFLOW-FRAMEWORK-MIGRATION"
    )
    stages = migration["estados"]
    plan = next(stage for stage in stages if stage["nome"] == "implementation_plan_authoring")
    codemod = next(stage for stage in stages if "codemod" in stage["nome"])
    assert plan["agent"] == "arch-advisor"
    assert codemod["agent"] == "developer"
    assert plan["etapa"] < codemod["etapa"]
    assert codemod["requires_plan"] is True


def test_router_decision_tree_enforces_r064_arch_advisor_gate():
    content = (AGENTS_ROOT / "agent-router.agent.md").read_text(encoding="utf-8")
    gate = next(line for line in content.splitlines() if "GATE 2 UNIVERSAL" in line)
    assert all(token in gate for token in ("R-064", "plan_ref", "approved: true"))
    assert gate.index("@arch-advisor") < gate.index("@developer")
    assert gate.index("@docs-engineer", gate.index("@arch-advisor")) < gate.index("@plan-critic")


@pytest.mark.parametrize("wf_id", CODE_WORKFLOWS)
def test_all_workflows_with_code_mutation_have_implementation_plan_guard(routing_graph_data, wf_id: str):
    """
    Nova invariante universal R-064: todo workflow canônico que envolva mutação de código
    possui etapa de autoria de plano (implementation_plan_authoring) antecedendo
    estritamente as etapas de código, as quais declaram a guarda requires_plan: true.
    """
    workflows = routing_graph_data.get("workflows", [])
    wf = next((w for w in workflows if w.get("id") == wf_id), None)
    assert wf is not None, f"Workflow {wf_id} não encontrado em routing-graph.yaml"

    estados = wf.get("estados", [])
    assert len(estados) > 0, f"Workflow {wf_id} deve conter estados"

    plan_stage_idx = -1
    first_code_stage_idx = -1

    for idx, estado in enumerate(estados):
        nome = str(estado.get("nome", "")).lower()
        if "implementation_plan" in nome:
            plan_stage_idx = idx
        if estado.get("requires_plan") is True:
            if first_code_stage_idx == -1:
                first_code_stage_idx = idx

    assert plan_stage_idx != -1, f"Etapa 'implementation_plan_authoring' ausente no workflow {wf_id}"
    assert first_code_stage_idx != -1, f"Nenhuma etapa com 'requires_plan: true' encontrada no workflow {wf_id}"
    assert plan_stage_idx < first_code_stage_idx, (
        f"No workflow {wf_id}, a etapa de plano (índice {plan_stage_idx}) DEVE anteceder "
        f"a etapa de código (índice {first_code_stage_idx})"
    )


@pytest.mark.parametrize("dev_name", ["developer"])
def test_developer_enforces_r064_precondition(dev_name: str):
    """Valida pré-condição R-064 em todos os agentes desenvolvedores."""
    matches = list(REPO_ROOT.glob(f"**/{dev_name}.agent.md"))
    assert len(matches) == 1, f"Agente {dev_name} não encontrado unicamente"
    content = matches[0].read_text(encoding="utf-8")

    assert "R-064" in content, f"[{dev_name}] Deve citar a regra R-064"
    assert "plan_ref" in content, f"[{dev_name}] Deve exigir plan_ref"
    assert "pre_condicao_plano" in content, f"[{dev_name}] Deve retornar motivo pre_condicao_plano"


@pytest.mark.parametrize("te_name", ["test-engineer"])
def test_test_engineer_enforces_r064_precondition(te_name: str):
    """Valida pré-condição R-064 e exceção testes-only em todos os test-engineers."""
    matches = list(REPO_ROOT.glob(f"**/{te_name}.agent.md"))
    assert len(matches) == 1, f"Agente {te_name} não encontrado unicamente"
    content = matches[0].read_text(encoding="utf-8")

    assert "R-064" in content, f"[{te_name}] Deve citar a regra R-064"
    assert "plan_ref" in content, f"[{te_name}] Deve exigir plan_ref para código de produção"
    assert "pre_condicao_plano" in content, f"[{te_name}] Deve retornar motivo pre_condicao_plano"
    assert ("testes-only" in content or "testes unitários" in content), f"[{te_name}] Deve citar exceção testes-only"


@pytest.mark.parametrize("db_spec_name", ["database-specialist"])
def test_db_specialist_enforces_r064_precondition(db_spec_name: str):
    """Valida pré-condição R-064 em todos os especialistas de banco de dados."""
    matches = list(REPO_ROOT.glob(f"**/{db_spec_name}.agent.md"))
    assert len(matches) == 1, f"Agente {db_spec_name} não encontrado unicamente"
    content = matches[0].read_text(encoding="utf-8")

    assert "R-064" in content, f"[{db_spec_name}] Deve citar a regra R-064"
    assert "plan_ref" in content, f"[{db_spec_name}] Deve exigir plan_ref para DDL/migrações"
    assert "pre_condicao_plano" in content, f"[{db_spec_name}] Deve retornar motivo pre_condicao_plano"
