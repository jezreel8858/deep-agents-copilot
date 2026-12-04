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
    # Consulta autores reais dos planos históricos em docs/plans (excluídos acima).
    "tests/governance_audit/test_plan_lineage_query_cli.py",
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
    return rel == ".github/agents/catalog.yaml" and re.match(rf"^\s+{re.escape(nome)}:\s*[a-z][a-z0-9_-]*(?::[a-z][a-z0-9_-]*)*\s*$", linha) is not None


# Nomes de agent que também são tipo de plano (R-064): pasta, `plan_type` e taxonomia
# continuam válidos depois da remoção do agent. Só a citação ao agent é órfã.
TIPOS_DE_PLANO = (
    "feature", "refactor", "architecture", "implementation",
    "test-strategy", "bug-triage", "requirements", "governance",
)


def _cita_tipo_de_plano(texto: str, nome: str) -> bool:
    if re.search(r"plans[\\/]|plan_type|plano|plan-template|kind", texto, re.IGNORECASE):
        return True
    return any(
        re.search(rf"(?<![\w-]){re.escape(t)}(?![\w-])", texto) for t in TIPOS_DE_PLANO if t != nome
    )


def _uso_como_tipo_de_plano(nome: str, linha: str, inicio: int, vizinhas: str) -> bool:
    if nome not in TIPOS_DE_PLANO or linha[max(0, inicio - 1):inicio] == "@":
        return False
    if _cita_tipo_de_plano(linha, nome):
        return True
    if re.match(rf"^\s*\|\s*`{re.escape(nome)}`\s*\|", linha):
        return True
    # Item isolado de lista/tupla (ex.: subpastas canônicas): decide pelo entorno.
    item_isolado = re.match(rf"^[\s\-]*['\"`]*{re.escape(nome)}['\"`]*,?\s*$", linha)
    return bool(item_isolado) and _cita_tipo_de_plano(vizinhas, nome)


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
        linhas = texto.splitlines()
        for n, linha in enumerate(linhas, 1):
            if _linha_de_alias(rel, linha, nome):
                continue
            vizinhas = "\n".join(linhas[max(0, n - 3):n - 1] + linhas[n:n + 2])
            if any(not _uso_como_tipo_de_plano(nome, linha, m.start(), vizinhas) for m in padrao.finditer(linha)):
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
