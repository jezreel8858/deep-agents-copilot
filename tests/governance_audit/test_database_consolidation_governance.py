from pathlib import Path

from tests.governance_audit._helpers import read_stack_context, safe_load_yaml_unique


ROOT = Path(__file__).resolve().parents[2]
AGENTS = ROOT / ".github" / "agents"


def test_contexto_database_preserva_especializacao_e_advisory():
    context = read_stack_context("database")
    assert context["adapters"] == ["database.instructions.md"]
    assert "performance-engineering-patterns" in context["skills"]["arch-advisor"]
    advisor = (AGENTS / "arch-advisor.agent.md").read_text(encoding="utf-8")
    frontmatter = safe_load_yaml_unique(advisor.split("---", 2)[1])
    tools = set(frontmatter["tools"])
    assert "context-mode/ctx_batch" in tools
    assert tools.isdisjoint({"context-mode/ctx_execute", "run_in_terminal", "create_file"})
    assert "read-only" in advisor.lower()


def test_database_specialist_preserva_rota_e_execucao_em_lote():
    graph = safe_load_yaml_unique((AGENTS / "routing-graph.yaml").read_text(encoding="utf-8"))
    edges = [edge for edge in graph["arestas"] if edge["para"] == "database-specialist"]
    assert any(edge["de"] == "agent-router" for edge in edges)
    specialist = (AGENTS / "database-specialist.agent.md").read_text(encoding="utf-8")
    assert "R-046" in specialist
    assert "efficient-batch-code-modification" in specialist
