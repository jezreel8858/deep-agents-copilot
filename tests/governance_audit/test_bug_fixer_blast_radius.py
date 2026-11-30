from pathlib import Path
import re


def test_developer_verifica_blast_radius_antes_do_diff():
    agent = Path(__file__).resolve().parents[2] / ".github/agents/developer.agent.md"
    text = agent.read_text(encoding="utf-8")
    assert re.search(r"correções[^\n]+blast radius antes de aplicar o diff", text, re.I)
