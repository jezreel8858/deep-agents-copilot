"""Workflow declarado do nó de fallback (`workflow_fallback`) no grafo de roteamento."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import yaml

from governance_runner.routing.graph_loader import GraphValidationError, carregar_grafo
from governance_runner.routing.model import Grafo, NivelRouting, Workflow
from governance_runner.routing.router import rotear

SCHEMA = Path(__file__).parents[2] / "src" / "governance_runner" / "routing" / "routing-graph.schema.json"
REAL = Path(__file__).parents[4] / ".github" / "agents" / "routing-graph.yaml"


@pytest.fixture(scope="module")
def grafo() -> Grafo:
    return carregar_grafo(REAL, SCHEMA)


def _so_aresta_para(grafo: Grafo, agente: str) -> Grafo:
    aresta = next(a for a in grafo.arestas if a.para == "security-reviewer")
    condicoes = replace(aresta.condicoes, keywords=("selecionar papel",))
    return replace(grafo, arestas=(replace(aresta, para=agente, condicoes=condicoes),))


def _carregar_com_no(tmp_path: Path, agente: str, mudar: dict[str, Any]) -> Grafo:
    doc = yaml.safe_load(REAL.read_text(encoding="utf-8"))
    no = next(n for n in doc["nos"] if n["id"] == agente)
    no.update(mudar)
    alvo = tmp_path / "g.yaml"
    alvo.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return carregar_grafo(alvo, SCHEMA)


def test_deve_declarar_analise_tecnica_quando_arch_advisor_e_fallback(grafo: Grafo) -> None:
    no = next(n for n in grafo.nos_por_id if n.id == "arch-advisor")
    assert no.workflow_fallback is Workflow.TECHNICAL_ANALYSIS


def test_deve_usar_workflow_fallback_quando_pedido_fora_de_dominio(grafo: Grafo) -> None:
    decisao = rotear("migração angular", _so_aresta_para(grafo, "arch-advisor"))
    assert decisao.nivel is NivelRouting.OUT_OF_DOMAIN
    assert decisao.escolhido == "arch-advisor"
    assert decisao.workflow is Workflow.TECHNICAL_ANALYSIS
    assert decisao.motivo_workflow == "fallback_fora_de_dominio"


def test_deve_usar_ordem_declarada_quando_no_nao_declara_workflow_fallback(grafo: Grafo) -> None:
    nos = tuple(
        replace(n, workflow_fallback=None) if n.id == "arch-advisor" else n for n in grafo.nos_por_id
    )
    decisao = rotear("migração angular", replace(_so_aresta_para(grafo, "arch-advisor"), nos_por_id=nos))
    assert decisao.workflow is Workflow.REFACTORING
    assert decisao.motivo_workflow == "fallback_fora_de_dominio"


@pytest.mark.parametrize(
    ("agente", "mudar", "mensagem"),
    [
        ("security-reviewer", {"workflow_fallback": "WORKFLOW-BUG-FIX"}, "sem ser do tipo 'fallback'"),
        ("arch-advisor", {"workflow_fallback": "WORKFLOW-INEXISTENTE"}, "desconhecido"),
        ("arch-advisor", {"workflow_fallback": "WORKFLOW-GOVERNANCE-MAINTENANCE"}, "não aceita o nó na etapa 1"),
    ],
)
def test_deve_rejeitar_grafo_quando_workflow_fallback_invalido(
    tmp_path: Path, agente: str, mudar: dict[str, Any], mensagem: str
) -> None:
    with pytest.raises(GraphValidationError, match=mensagem):
        _carregar_com_no(tmp_path, agente, mudar)
