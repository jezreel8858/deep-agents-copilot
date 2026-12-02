"""Aceite B1 (plano §3.1): WorkflowSpec.gatilhos / fast_path no graph_loader."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import yaml

from governance_runner.routing.graph_loader import GraphValidationError, carregar_grafo
from governance_runner.routing.model import Grafo, NivelRouting, Workflow, WorkflowSpec
from governance_runner.routing.router import rotear

FIXTURES_DIR = Path(__file__).parent / "fixtures"
SCHEMA = Path(__file__).parents[2] / "src" / "governance_runner" / "routing" / "routing-graph.schema.json"
REAL = Path(__file__).parents[4] / ".github" / "agents" / "routing-graph.yaml"


def _carregar_com(tmp_path: Path, mutar: Any) -> Any:
    """Copia o grafo real, aplica 'mutar(workflows)' e carrega."""
    doc = yaml.safe_load(REAL.read_text(encoding="utf-8"))
    mutar(doc["workflows"])
    alvo = tmp_path / "g.yaml"
    alvo.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return carregar_grafo(alvo, SCHEMA)


def test_defaults_do_dataclass() -> None:
    w = WorkflowSpec(id="X", nome="n", etapas=())  # type: ignore[arg-type]
    assert w.gatilhos == () and w.fast_path is False


def test_grafo_real_expoe_gatilhos_e_fast_path() -> None:
    g = carregar_grafo(REAL, SCHEMA)
    assert len(g.workflows) == 9
    por_id = {str(getattr(w.id, "value", w.id)): w for w in g.workflows}
    assert por_id["WORKFLOW-BUG-FIX"].fast_path is True
    assert por_id["WORKFLOW-FEATURE-DEVELOPMENT"].fast_path is False
    assert "bug" in por_id["WORKFLOW-BUG-FIX"].gatilhos
    assert all(isinstance(x, tuple) for x in (w.gatilhos for w in g.workflows))
    assert all(w.gatilhos for w in g.workflows)


def test_fixture_reduzida_expoe_gatilhos_declarados() -> None:
    g = carregar_grafo(FIXTURES_DIR / "valid_graph.yaml", SCHEMA)
    w = g.workflows[0]
    assert w.gatilhos == ("bug", "erro") and w.fast_path is True


def test_gatilhos_sao_strip_e_tupla(tmp_path: Path) -> None:
    def mut(ws: list[dict[str, Any]]) -> None:
        ws[0]["gatilhos"] = ["  alfa  ", "beta"]

    g = _carregar_com(tmp_path, mut)
    assert g.workflows[0].gatilhos == ("alfa", "beta")


def test_gatilhos_lista_vazia_vira_tupla_vazia(tmp_path: Path) -> None:
    def mut(ws: list[dict[str, Any]]) -> None:
        ws[0]["gatilhos"] = []

    assert _carregar_com(tmp_path, mut).workflows[0].gatilhos == ()


def test_gatilhos_nulo_e_rejeitado_pelo_schema(tmp_path: Path) -> None:
    def mut(ws: list[dict[str, Any]]) -> None:
        ws[0]["gatilhos"] = None

    with pytest.raises(GraphValidationError, match="gatilhos"):
        _carregar_com(tmp_path, mut)


def test_gatilhos_ausente_vira_tupla_vazia(tmp_path: Path) -> None:
    def mut(ws: list[dict[str, Any]]) -> None:
        ws[0].pop("gatilhos", None)

    assert _carregar_com(tmp_path, mut).workflows[0].gatilhos == ()


@pytest.mark.parametrize("invalido", ["texto solto", 5, {"a": 1}, [1, 2], ["ok", ""], ["ok", "   "], ["ok", None]])
def test_gatilhos_invalidos_levantam_erro_explicito(tmp_path: Path, invalido: Any) -> None:
    def mut(ws: list[dict[str, Any]]) -> None:
        ws[0]["gatilhos"] = invalido

    with pytest.raises(GraphValidationError, match="gatilhos"):
        _carregar_com(tmp_path, mut)


@pytest.mark.parametrize("invalido", ["true", 1, 0, "sim", []])
def test_fast_path_nao_booleano_levanta_erro(tmp_path: Path, invalido: Any) -> None:
    def mut(ws: list[dict[str, Any]]) -> None:
        ws[0]["fast_path"] = invalido

    with pytest.raises(GraphValidationError, match="fast_path"):
        _carregar_com(tmp_path, mut)


def test_fast_path_ausente_default_false(tmp_path: Path) -> None:
    def mut(ws: list[dict[str, Any]]) -> None:
        ws[0].pop("fast_path", None)

    assert _carregar_com(tmp_path, mut).workflows[0].fast_path is False


@pytest.fixture(scope="module")
def grafo_workflows() -> Grafo:
    return carregar_grafo(REAL, SCHEMA)


def _isolar_sinal_do_agente(grafo: Grafo, agente: str) -> Grafo:
    aresta = next(edge for edge in grafo.arestas if edge.para == "security-reviewer")
    condicoes = replace(aresta.condicoes, keywords=("selecionar papel",))
    return replace(grafo, arestas=(replace(aresta, para=agente, condicoes=condicoes),))


@pytest.mark.parametrize(
    ("agente", "pedido", "workflow"),
    [
        ("prompt-structuring", "/CRAFT-PROMPT detalhes", Workflow.PROMPT_SYNTHESIS),
        (
            "security-reviewer",
            "atualizar dependência",
            Workflow.DEPENDENCY_VULN,
        ),
        ("arch-advisor", "MIGRAÇÃO   Angular", Workflow.FRAMEWORK_MIGRATION),
        ("arch-advisor", "preparar release", Workflow.RELEASE_READINESS),
    ],
)
def test_gatilho_unico_escolhe_workflow_independente_da_ordem(
    grafo_workflows: Grafo, agente: str, pedido: str, workflow: Workflow
) -> None:
    grafo = _isolar_sinal_do_agente(grafo_workflows, agente)
    for candidato in (grafo, replace(grafo, workflows=grafo.workflows[::-1])):
        decisao = rotear(f"{pedido}. Quero selecionar papel", candidato)
        assert decisao.escolhido == agente
        assert decisao.workflow is workflow
        assert decisao.nivel is NivelRouting.RULE_BASED
        assert decisao.score == 1.0
        assert decisao.motivo_workflow == "gatilho_declarado"


@pytest.mark.parametrize(
    ("pedido", "motivo"),
    [
        ("migração angular e preparar release", "gatilhos_conflitantes_ordem_declarada"),
        ("validar somente o contexto de stack Python", "sem_gatilho_ordem_declarada"),
        ("prefiro preparar releases", "sem_gatilho_ordem_declarada"),
    ],
)
def test_ausencia_ou_conflito_de_gatilhos_preserva_ordem_declarada(
    grafo_workflows: Grafo, pedido: str, motivo: str
) -> None:
    grafo = _isolar_sinal_do_agente(grafo_workflows, "arch-advisor")
    decisao = rotear(f"selecionar papel e {pedido}", grafo)
    # Primeiro workflow declarado que aceita o arch-advisor na etapa 1.
    assert decisao.workflow is Workflow.REFACTORING
    assert decisao.motivo_workflow == motivo


def test_comando_com_sufixo_e_gatilho_de_outro_agente_nao_selecionam_workflow(
    grafo_workflows: Grafo,
) -> None:
    grafo = _isolar_sinal_do_agente(grafo_workflows, "prompt-structuring")
    decisao = rotear("selecionar papel /craft-prompt-extra e preparar release", grafo)
    assert decisao.workflow is Workflow.FEATURE_DEVELOPMENT
    assert decisao.motivo_workflow == "sem_gatilho_ordem_declarada"


def test_gatilho_nao_promove_fallback_para_workflow_especifico(grafo_workflows: Grafo) -> None:
    grafo = _isolar_sinal_do_agente(grafo_workflows, "arch-advisor")
    decisao = rotear("migração angular", grafo)
    assert decisao.nivel is NivelRouting.OUT_OF_DOMAIN
    assert decisao.workflow is Workflow.TECHNICAL_ANALYSIS
    assert decisao.motivo_workflow == "fallback_fora_de_dominio"


def test_intencao_de_fallback_respeita_o_workflow_do_agente(grafo_real):
    decisao = rotear("Pode consertar esse defeito?", grafo_real)
    assert decisao.workflow is Workflow.BUG_FIX
    assert decisao.motivo_workflow == "unico_workflow_elegivel"
    assert decisao.motivo_rota == "sinal_explicito_de_intencao"


def test_intencao_de_fallback_nao_sobrepoe_rota_lexical_aceita(grafo_reduzido):
    pedido = "bug erro"
    antes = rotear(pedido, grafo_reduzido)
    assert antes.nivel is not NivelRouting.OUT_OF_DOMAIN
    arestas = tuple(
        replace(aresta, condicoes=replace(aresta.condicoes, sinais_intencao=(("bug",),)))
        if aresta.para != antes.escolhido else aresta
        for aresta in grafo_reduzido.arestas
    )
    assert rotear(pedido, replace(grafo_reduzido, arestas=arestas)) == antes
