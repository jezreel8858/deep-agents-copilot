"""Moldes de pipeline (§ 4.3 item 6): agents do catálogo, gate na 1ª mutação e ordem canônica."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS_DIR = REPO_ROOT / ".github" / "agents" / "workflows"
TEMPLATES = json.loads((WORKFLOWS_DIR / "pipeline-templates.json").read_text(encoding="utf-8"))
CATALOG = yaml.safe_load((REPO_ROOT / ".github" / "agents" / "catalog.yaml").read_text(encoding="utf-8"))
GRAPH = yaml.safe_load((REPO_ROOT / ".github" / "agents" / "routing-graph.yaml").read_text(encoding="utf-8"))
PERFIS = {"FAST", "STANDARD", "STRICT"}
CAMPOS = {
    "agent_mode", "alternative_agent_modes", "nome", "agent", "mutates", "min_profile", "impacts", "condicao", "alternativas"}
CAMPOS = CAMPOS | {"graph_mode", "graph_when", "graph_optional", "graph_inputs"}


def _nomes(workflow: str) -> list[str]:
    return [e["nome"] for e in TEMPLATES["workflows"][workflow]["stages"]]


def test_todo_workflow_do_grafo_tem_molde() -> None:
    """Sem molde o router teria de compor etapas à mão; todo workflow canônico e o auxiliar têm molde."""
    canonicos = {w["id"] for w in GRAPH["workflows"]}
    assert canonicos | {"WORKFLOW-UI-LAYOUT"} == set(TEMPLATES["workflows"])


@pytest.mark.parametrize("workflow", sorted(TEMPLATES["workflows"]))
def test_molde_usa_um_agent_do_catalogo_por_etapa(workflow: str) -> None:
    molde = TEMPLATES["workflows"][workflow]
    assert set(molde) <= {"stages", "consultivo"}, workflow
    etapas = molde["stages"]
    assert (WORKFLOWS_DIR / f"{workflow.lower()}.md").exists(), workflow
    produtores_anteriores = set()
    for etapa in etapas:
        assert set(etapa) <= CAMPOS and {"nome", "agent"} <= set(etapa), etapa
        for slug in [etapa["agent"], *etapa.get("alternativas", [])]:
            assert slug.startswith("@") and slug[1:] in CATALOG["agents"], etapa
        assert etapa["agent"] not in etapa.get("alternativas", []), etapa
        assert etapa.get("min_profile", "FAST") in PERFIS, etapa
        if "graph_inputs" in etapa:
            dependencias = etapa["graph_inputs"]
            assert isinstance(dependencias, list) and dependencias
            assert len(dependencias) == len(set(dependencias))
            assert set(dependencias) <= produtores_anteriores, etapa
        if "graph_mode" in etapa or "graph_inputs" in etapa:
            produtores_anteriores.add(etapa["nome"])
        if any(key in etapa for key in ("graph_mode", "graph_when", "graph_optional")):
            assert etapa["agent"] == "@codegraph-engine" and not etapa.get("mutates"), etapa
            assert etapa["graph_when"] in {"target", "code", "structural", "always"}, etapa
            assert etapa["graph_mode"] in {
                "context_grounding", "impact_analysis", "architecture_analysis", "structural_delta",
                "migration_validation",
            }, etapa
            assert type(etapa.get("graph_optional", False)) is bool, etapa
            if etapa.get("graph_optional"):
                assert workflow == "WORKFLOW-RELEASE-READINESS" and etapa["graph_mode"] == "structural_delta"
    nomes = [e["nome"] for e in etapas]
    assert len(nomes) == len(set(nomes)), workflow
    mutativas = [i for i, e in enumerate(etapas) if e.get("mutates")]
    if molde.get("consultivo"):
        assert not mutativas, f"{workflow}: consultivo com etapa mutativa"
        return
    assert mutativas, f"{workflow}: sem etapa mutativa"
    antes = [e["agent"] for e in etapas[: mutativas[0]]]
    if "@docs-engineer" in antes:
        assert antes.index("@docs-engineer") < antes.index("@plan-critic"), workflow


def test_refatoracao_caracteriza_antes_de_mutar_e_revisa_no_fim() -> None:
    nomes = _nomes("WORKFLOW-REFACTORING")
    assert nomes.index("plan_review") < nomes.index("characterization_tests") < nomes.index("refactor_execution")
    assert nomes[-4:] == ["ground_truth_validation", "structural_impact_gate", "code_review", "security_review"]


def test_feature_cobre_tdd_e_test_last_sem_reordenar() -> None:
    nomes = _nomes("WORKFLOW-FEATURE-DEVELOPMENT")
    assert nomes.index("revisao_plano") < nomes.index("testes_red") < nomes.index("implementacao")
    assert nomes.index("implementacao") < nomes.index("testes_pos_implementacao") < nomes.index("revisao_codigo")


def test_analise_tecnica_troca_especialista_so_por_lista_fechada() -> None:
    etapa = next(e for e in TEMPLATES["workflows"]["WORKFLOW-TECHNICAL-ANALYSIS"]["stages"] if e["nome"] == "parecer_tecnico")
    assert etapa["agent"] == "@arch-advisor"
    assert "@code-review" in etapa["alternativas"]


def test_modos_das_etapas_correspondem_ao_catalogo():
    assert TEMPLATES["agent_mode_contract"] == 1
    for workflow in TEMPLATES["workflows"].values():
        for stage in workflow["stages"]:
            alternatives = stage.get("alternative_agent_modes", {})
            assert set(alternatives) == set(stage.get("alternativas", []))
            for agent, mode in {stage["agent"]: stage["agent_mode"], **alternatives}.items():
                item = CATALOG["agents"][agent.removeprefix("@")]
                assert mode in {item["default_mode"], *item.get("modes", {})}
