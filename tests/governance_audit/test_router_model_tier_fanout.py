"""Valida o tier do router central e a paridade do fanout para os papéis concretos."""

from pathlib import Path
import re

import pytest

from tests.governance_audit._helpers import safe_load_yaml_unique
from tools.model_profiles.resolver import resolve_profile, resolve_target_model


AGENTS = Path(__file__).resolve().parents[2] / ".github" / "agents"


def test_router_tem_modelo_de_orquestracao():
    profiles = safe_load_yaml_unique((AGENTS.parents[1] / "model-profiles.yaml").read_text(encoding="utf-8"))
    assert "agent-router" in profiles["tier_map"]["orchestration"]
    default = resolve_profile("default", profiles["profiles"])
    model = resolve_target_model("agent-router", "orchestration", default)
    router = safe_load_yaml_unique((AGENTS / "agent-router.agent.md").read_text(encoding="utf-8").split("---", 2)[1])
    assert router["model"] == model
    assert not {"flash", "haiku", "mini", "small", "nano"}.intersection(re.findall(r"[a-z0-9]+", model.lower()))


@pytest.mark.parametrize("role", ["agent-router", "arch-advisor", "developer", "test-engineer"])
def test_modelo_do_fanout_preserva_paridade_com_o_catalogo(role):
    catalog = safe_load_yaml_unique((AGENTS / "catalog.yaml").read_text(encoding="utf-8"))["agents"]
    graph = safe_load_yaml_unique((AGENTS / "routing-graph.yaml").read_text(encoding="utf-8"))
    assert role in {node["id"] for node in graph["nos"]}
    frontmatter = safe_load_yaml_unique((AGENTS / f"{role}.agent.md").read_text(encoding="utf-8").split("---", 2)[1])
    assert frontmatter["model"] == catalog[role]["model"]
