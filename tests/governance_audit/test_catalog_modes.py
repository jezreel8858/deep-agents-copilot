"""Contrato de `modes` e `aliases` em .github/agents/catalog.yaml (consolidação de agents).

Cada modo declara os 8 campos do contrato e só referencia skills existentes; cada alias
(nome de agent absorvido) aponta para um modo do próprio agent destino e é único no catálogo.
O corpo do .agent.md cita cada modo, para que o contrato não exista só no catálogo.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS_DIR = REPO_ROOT / ".github" / "agents"
SKILLS_DIR = REPO_ROOT / ".github" / "skills"
CATALOG = AGENTS_DIR / "catalog.yaml"

CAMPOS_MODO = (
    "objetivo",
    "ativacao",
    "escopo",
    "nao_escopo",
    "skills",
    "entrada",
    "saida",
    "conclusao",
)

# Mapeamento vinculante da Onda 1 (plano 20261202-060100): nome antigo -> (agent destino, modo).
ALIASES_ONDA_1 = {
    "performance-agent": ("code-review", "performance"),
    "compliance-guardrails": ("code-review", "compliance"),
    "devops-engineer": ("code-review", "devops"),
    "adr-sentinel": ("code-review", "adr"),
    "repo-hygiene-auditor": ("agent-auditor", "repo_hygiene"),
    "governance-factory": ("governance-maintainer", "create"),
}


def _agents() -> dict[str, dict[str, Any]]:
    data = yaml.safe_load(CATALOG.read_text(encoding="utf-8"))
    return data["agents"]


def _agents_com_modos() -> list[str]:
    return sorted(nome for nome, cfg in _agents().items() if cfg.get("modes"))


def _todos_aliases() -> list[tuple[str, str, str]]:
    return [
        (alias, nome, modo)
        for nome, cfg in _agents().items()
        for alias, modo in (cfg.get("aliases") or {}).items()
    ]


def test_deve_existir_ao_menos_um_agent_com_modos_quando_catalogo_consolidado() -> None:
    assert _agents_com_modos(), "catalog.yaml sem nenhum agent com 'modes'"


@pytest.mark.parametrize("agent", _agents_com_modos())
def test_deve_declarar_os_8_campos_quando_agent_tem_modo(agent: str) -> None:
    modos = _agents()[agent]["modes"]
    assert isinstance(modos, dict) and modos, f"{agent}: 'modes' deve ser mapa não vazio"
    for modo, contrato in modos.items():
        assert isinstance(contrato, dict), f"{agent}:{modo} deve ser mapa"
        faltando = [c for c in CAMPOS_MODO if c not in contrato]
        assert not faltando, f"{agent}:{modo} sem campos {faltando}"
        extras = sorted(set(contrato) - set(CAMPOS_MODO) - {"output_contract"})
        assert not extras, f"{agent}:{modo} com campos fora do contrato {extras}"
        if "output_contract" in contrato:
            assert contrato["output_contract"] == "business_rules_validation"
        for campo in CAMPOS_MODO:
            valor = contrato[campo]
            if campo == "skills":
                assert isinstance(valor, list) and valor, f"{agent}:{modo}.skills vazio"
            else:
                assert isinstance(valor, str) and valor.strip(), f"{agent}:{modo}.{campo} vazio"


@pytest.mark.parametrize("agent", _agents_com_modos())
def test_deve_referenciar_skill_existente_quando_modo_declara_skills(agent: str) -> None:
    for modo, contrato in _agents()[agent]["modes"].items():
        for skill in contrato["skills"]:
            assert (SKILLS_DIR / skill / "SKILL.md").is_file(), f"{agent}:{modo} cita skill inexistente {skill}"


@pytest.mark.parametrize("agent", _agents_com_modos())
def test_deve_citar_cada_modo_no_corpo_quando_agent_tem_modos(agent: str) -> None:
    corpo = (AGENTS_DIR / f"{agent}.agent.md").read_text(encoding="utf-8")
    ausentes = [m for m in _agents()[agent]["modes"] if f"`{m}`" not in corpo]
    assert not ausentes, f"{agent}.agent.md não cita os modos {ausentes}"


def test_deve_apontar_para_modo_existente_quando_alias_declarado() -> None:
    agents = _agents()
    for alias, destino, modo in _todos_aliases():
        assert alias != destino, f"alias {alias} não pode apontar para o próprio agent"
        assert modo in (agents[destino].get("modes") or {}), f"alias {alias} -> {destino}:{modo} inexistente"


def test_deve_ser_unico_quando_alias_declarado() -> None:
    nomes = [alias for alias, _, _ in _todos_aliases()]
    repetidos = sorted({n for n in nomes if nomes.count(n) > 1})
    assert not repetidos, f"aliases repetidos no catálogo: {repetidos}"


def test_deve_mapear_os_absorvidos_da_onda_1_quando_catalogo_consolidado() -> None:
    declarados = {alias: (destino, modo) for alias, destino, modo in _todos_aliases()}
    divergentes = {a: declarados.get(a) for a, alvo in ALIASES_ONDA_1.items() if declarados.get(a) != alvo}
    assert not divergentes, f"aliases da Onda 1 divergentes do plano: {divergentes}"
