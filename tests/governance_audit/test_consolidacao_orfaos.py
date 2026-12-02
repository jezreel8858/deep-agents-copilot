"""Sensor de órfãos da consolidação de agents.

Nomes removidos = aliases declarados em .github/agents/catalog.yaml. Enquanto o agent
de origem existir no worktree, o caso é xfail (migração em curso). Depois da remoção,
o sensor é estrito: nenhuma referência ao nome antigo fora das exclusões históricas.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS_DIR = REPO_ROOT / ".github" / "agents"
CATALOG = AGENTS_DIR / "catalog.yaml"

# Histórico e registros que citam nomes antigos por definição.
PREFIXOS_EXCLUIDOS = (
    "docs/plans/",
    "tmp/",
    ".cache/",
    "CHANGELOG.md",
    "consolidar-agents-14",
    # Diagnósticos sintéticos gerados por execuções passadas (registro histórico).
    ".github/agents/evals/synthetic/",
    # Contratos da própria consolidação: citam os nomes antigos por definição.
    "tests/evals/agent_parity_cases.yaml",
    "tests/evals/test_agent_parity_cases.py",
    "tests/governance_audit/test_catalog_modes.py",
    "tests/governance_audit/test_consolidacao_orfaos.py",
)
SUFIXOS_TEXTO = (".md", ".yaml", ".yml", ".json", ".py", ".ts", ".tsx", ".js", ".toml", ".txt")


def _aliases() -> list[str]:
    data = yaml.safe_load(CATALOG.read_text(encoding="utf-8"))
    return sorted(
        alias for cfg in data["agents"].values() for alias in (cfg.get("aliases") or {})
    )


def _arquivos() -> list[str]:
    saida = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
        encoding="utf-8",
    ).stdout
    return [
        rel
        for rel in saida.splitlines()
        if rel.endswith(SUFIXOS_TEXTO) and not rel.startswith(PREFIXOS_EXCLUIDOS)
    ]


def _linha_de_alias(rel: str, linha: str, nome: str) -> bool:
    return rel == ".github/agents/catalog.yaml" and re.match(rf"^\s+{re.escape(nome)}:\s*\w+\s*$", linha) is not None


def _ocorrencias(nome: str) -> list[str]:
    padrao = re.compile(rf"(?<![\w-]){re.escape(nome)}(?![\w-])")
    achados: list[str] = []
    for rel in _arquivos():
        caminho = REPO_ROOT / rel
        if not caminho.is_file():
            continue
        try:
            texto = caminho.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for n, linha in enumerate(texto.splitlines(), 1):
            if padrao.search(linha) and not _linha_de_alias(rel, linha, nome):
                achados.append(f"{rel}:{n}")
    return achados


def _casos() -> list[object]:
    casos: list[object] = []
    for nome in _aliases():
        migrando = (AGENTS_DIR / f"{nome}.agent.md").exists()
        marcas = [pytest.mark.xfail(reason=f"{nome} ainda no worktree (migração em curso)", strict=False)] if migrando else []
        casos.append(pytest.param(nome, marks=marcas, id=nome))
    return casos


@pytest.mark.parametrize("nome", _casos())
def test_nao_deve_haver_referencia_quando_agent_foi_removido(nome: str) -> None:
    achados = _ocorrencias(nome)
    assert not achados, f"{nome}: {len(achados)} referências órfãs, ex.: {achados[:10]}"
