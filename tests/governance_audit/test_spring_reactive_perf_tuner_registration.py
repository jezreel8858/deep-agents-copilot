from pathlib import Path

from tests.governance_audit._helpers import read_stack_context, safe_load_yaml_unique


AGENTS = Path(__file__).resolve().parents[2] / ".github" / "agents"


def test_spring_reactive_preserva_performance_no_papel_developer():
    skills = read_stack_context("spring-reactive")["skills"]
    assert {"spring-reactive-performance-patterns", "performance-engineering-patterns"} <= set(skills["developer"])
    catalog = safe_load_yaml_unique((AGENTS / "catalog.yaml").read_text(encoding="utf-8"))
    assert "developer" in catalog["agents"]
    assert "spring-reactive-perf-tuner" not in catalog["agents"]


def test_roteamento_preserva_transicao_para_papeis_de_entrega():
    graph = safe_load_yaml_unique((AGENTS / "routing-graph.yaml").read_text(encoding="utf-8"))
    targets = {edge["para"] for edge in graph["arestas"] if edge["de"] == "agent-router"}
    assert {"arch-advisor", "developer", "test-engineer"} <= targets
    assert "spring-reactive-perf-tuner" not in targets
