from pathlib import Path

import pytest
import yaml
from governance_runner.routing.graph_loader import carregar_grafo
from governance_runner.routing.router import rotear

from tools.project_adapter_materialization import materialize

ROOT = Path(__file__).resolve().parents[2]
VALID = '---\napplyTo: "**/*.py"\n---\n# Convenções locais\n'


def test_adapter_is_local_and_keeps_existing_unless_explicitly_authorized(tmp_path):
    target = tmp_path / ".github/instructions/local/projeto.instructions.md"
    target.parent.parent.mkdir(parents=True)
    (target.parent.parent / "README.md").touch()
    (tmp_path / ".github/projects.local.yaml.example").touch()
    original = materialize(tmp_path, "projeto", VALID, confirmed=True)
    assert original == {"path": target.relative_to(tmp_path).as_posix(), "status": "CREATED"}
    new = VALID + "Nova orientação.\n"
    assert materialize(tmp_path, "projeto", new, confirmed=True)["status"] == "SKIPPED"
    assert target.read_text(encoding="utf-8") == VALID
    assert materialize(tmp_path, "projeto", new, confirmed=True, overwrite=True)["status"] == "WRITTEN"
    assert target.read_text(encoding="utf-8") == new


@pytest.mark.parametrize(("name", "content", "confirmed"), [
    ("projeto", VALID, False),
    ("projeto", VALID, True),
    ("../projeto", VALID, True),
    ("projeto", "# sem frontmatter", True),
    ("projeto", VALID + "nova linha\n" * 150, True),
])
def test_refuses_bad_or_unconfirmed_write_before_creating_any_path(tmp_path, name, content, confirmed):
    with pytest.raises(ValueError):
        materialize(tmp_path, name, content, confirmed=confirmed)
    assert not list(tmp_path.iterdir())


def test_add_project_keeps_scan_before_approval_and_write_after_it():
    prompt = (ROOT / ".github/prompts/add-project-context.prompt.md").read_text(encoding="utf-8")
    proposal = prompt.index("tools/bootstrap/cli.js add")
    gate = prompt.index("pending_actions", proposal)
    write = prompt.index("--confirmed --approval-token", gate)
    assert proposal < gate < write
    graph = yaml.safe_load((ROOT / ".github/agents/routing-graph.yaml").read_text(encoding="utf-8"))
    assert "adapter-generator" not in {node["id"] for node in graph["nos"]}
    binding = [edge for edge in graph["arestas"] if edge["para"] == "governance-maintainer"]
    assert any(edge["condicoes"].get("tipo") == "health_check" for edge in binding)
    assert any("gerar adapter local" in edge["condicoes"].get("keywords", []) for edge in binding)


@pytest.mark.parametrize("solicitacao", ["gerar adapter local", "gerar adapters faltantes", "@adapter-generator"])
def test_explicit_and_legacy_onboarding_route_to_binding(solicitacao):
    routing = ROOT / ".github/agents/routing-graph.yaml"
    schema = ROOT / "tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json"
    assert rotear(solicitacao, carregar_grafo(routing, schema)).escolhido == "governance-maintainer"
