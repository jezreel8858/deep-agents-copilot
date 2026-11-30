"""Invariantes dos papéis de entrega e do contexto selecionado por stack."""

from pathlib import Path

import pytest
import yaml


REPO = Path(__file__).resolve().parents[2]
AGENTS = REPO / ".github" / "agents"
INSTRUCTIONS = REPO / ".github" / "instructions"
ROLES = {"arch-advisor", "developer", "test-engineer"}


def load_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_agent_catalog_and_routing_graph_share_concrete_ids():
    catalog = load_yaml(AGENTS / "catalog.yaml")
    files = {path.name.removesuffix(".agent.md") for path in AGENTS.rglob("*.agent.md")}
    graph = load_yaml(AGENTS / "routing-graph.yaml")
    nodes = {node["id"] for node in graph["nos"]}

    assert ROLES <= files
    assert files == nodes == set(catalog["agents"])
    assert not any(node["tipo"] == "domain_router" for node in graph["nos"])


@pytest.mark.parametrize("path", sorted((INSTRUCTIONS / "stack-contexts").glob("*.yaml")), ids=lambda path: path.stem)
def test_stack_context_resolves_existing_adapters_and_skills(path):
    context = load_yaml(path)

    assert context["stack"] == path.stem
    assert set(context["skills"]) == ROLES
    for adapter in context["adapters"]:
        assert (INSTRUCTIONS / adapter).is_file()
    for skills in context["skills"].values():
        for skill in skills:
            assert (REPO / ".github" / "skills" / skill / "SKILL.md").is_file()
