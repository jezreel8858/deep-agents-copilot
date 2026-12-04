"""Verifica a projeção declarativa sem depender de serviços externos."""

from __future__ import annotations

import json
import subprocess
from copy import deepcopy
from pathlib import Path

import pytest
import yaml
from governance_runner.routing.graph_loader import (
    carregar_grafo,
    compilar_tabela_transicao,
)
from jsonschema import Draft7Validator, ValidationError

from tools.governance_sync.core import SyncOptions, SyncReport
from tools.governance_sync.sync_docs_counts_and_mermaid import (
    CANONICAL_AGENT_COVERAGE_DOCS,
    MONITORED_MARKDOWN_FILES,
    run_sync,
)
from tools.governance_sync.workflow_rendering import (
    WorkflowProjectionError,
    load_workflow_documentation,
    plan_workflow_updates,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
GRAPH_PATH = Path(".github/agents/routing-graph.yaml")
INDEX_PATH = Path(".github/agents/workflows.md")
SCHEMA_PATH = Path(
    "tools/headless-governance-runner/src/governance_runner/routing/"
    "routing-graph.schema.json"
)
BLOCO_LINHAS = {
    "id": "exemplo",
    "arquivo": INDEX_PATH.as_posix(),
    "tipo": "linhas",
    "linhas": ["texto canônico"],
}
TEXTO_ORIGINAL = (
    b"# Workflows\n"
    b"\n"
    b"<!-- workflow-sync:begin exemplo -->\n"
    b"texto anterior\n"
    b"<!-- workflow-sync:end exemplo -->\n"
)


@pytest.fixture
def grafo_legado() -> dict:
    return {
        "version": "1.0.0",
        "nos": [{"id": "agent-router", "tipo": "entry_point"}],
        "arestas": [],
        "workflows": [
            {
                "id": "WORKFLOW-BUG-FIX",
                "estados": [{"etapa": 1, "nome": "triage", "agent": "agent-router"}],
            }
        ],
    }


@pytest.fixture
def grafo_declarativo(grafo_legado: dict) -> dict:
    grafo = deepcopy(grafo_legado)
    grafo["documentacao_workflows"] = {"blocos": [deepcopy(BLOCO_LINHAS)]}
    return grafo


def escrever_grafo(raiz: Path, grafo: dict) -> None:
    (raiz / GRAPH_PATH).write_text(
        yaml.safe_dump(grafo, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )


@pytest.fixture
def repositorio_isolado(tmp_path: Path, grafo_declarativo: dict) -> Path:
    (tmp_path / GRAPH_PATH).parent.mkdir(parents=True)
    (tmp_path / SCHEMA_PATH).parent.mkdir(parents=True)
    (tmp_path / SCHEMA_PATH).write_bytes((REPO_ROOT / SCHEMA_PATH).read_bytes())
    (tmp_path / INDEX_PATH).write_bytes(TEXTO_ORIGINAL)
    escrever_grafo(tmp_path, grafo_declarativo)
    return tmp_path


def test_fixture_harness(
    repositorio_isolado: Path, grafo_legado: dict, grafo_declarativo: dict
) -> None:
    assert "documentacao_workflows" not in grafo_legado
    assert yaml.safe_load(
        (repositorio_isolado / GRAPH_PATH).read_text(encoding="utf-8")
    ) == grafo_declarativo
    assert (repositorio_isolado / INDEX_PATH).read_bytes() == TEXTO_ORIGINAL


def ler_schema(raiz: Path) -> dict:
    return json.loads((raiz / SCHEMA_PATH).read_text(encoding="utf-8"))


def test_schema_compatibility(
    repositorio_isolado: Path, grafo_legado: dict, grafo_declarativo: dict
) -> None:
    validador = Draft7Validator(ler_schema(repositorio_isolado))
    validador.check_schema(validador.schema)
    validador.validate(grafo_legado)
    grafo_declarativo["workflows_auxiliares"] = [
        {
            "id": "WORKFLOW-UI-LAYOUT",
            "estados": [{"etapa": 1, "nome": "layout"}],
        }
    ]
    validador.validate(grafo_declarativo)


def test_schema_projection(repositorio_isolado: Path, grafo_declarativo: dict) -> None:
    referencia = {
        "estado": {"workflow": "WORKFLOW-BUG-FIX", "etapa": 1},
        "campo": "agent",
    }
    grafo_declarativo["documentacao_workflows"]["blocos"][0]["linhas"] = [referencia]
    validador = Draft7Validator(ler_schema(repositorio_isolado))
    validador.validate(grafo_declarativo)
    referencia["estado"]["etapa"] = "primeira"
    with pytest.raises(ValidationError):
        validador.validate(grafo_declarativo)


def bloco_diagrama() -> dict:
    return {
        "id": "exemplo",
        "arquivo": INDEX_PATH.as_posix(),
        "tipo": "mermaid",
        "direcao": "TD",
        "nos": {
            "triagem": {"rotulo": "Triagem"},
            "fim": {"rotulo": "Conclusão", "terminal": True},
        },
        "transicoes": [{"de": "triagem", "para": "fim", "limite": 1}],
    }


def test_schema_transitions(repositorio_isolado: Path, grafo_declarativo: dict) -> None:
    diagrama = bloco_diagrama()
    grafo_declarativo["documentacao_workflows"]["blocos"] = [diagrama]
    validador = Draft7Validator(ler_schema(repositorio_isolado))
    validador.validate(grafo_declarativo)
    diagrama["transicoes"][0]["limite"] = 0
    with pytest.raises(ValidationError):
        validador.validate(grafo_declarativo)


def planejar(raiz: Path) -> dict[str, bytes]:
    documentacao = load_workflow_documentation(raiz)
    assert documentacao is not None
    return plan_workflow_updates(raiz, documentacao)


def test_validation_identity(
    repositorio_isolado: Path, grafo_declarativo: dict
) -> None:
    blocos = grafo_declarativo["documentacao_workflows"]["blocos"]
    blocos.append(deepcopy(BLOCO_LINHAS))
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    with pytest.raises(WorkflowProjectionError):
        planejar(repositorio_isolado)

    blocos.pop()
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    arquivo_grafo = repositorio_isolado / GRAPH_PATH
    arquivo_grafo.write_bytes(arquivo_grafo.read_bytes() + b"version: 1.0.0\n")
    with pytest.raises(WorkflowProjectionError):
        planejar(repositorio_isolado)


@pytest.mark.parametrize("defeito", ["destino", "ciclo", "terminal"])
def test_validation_references(
    repositorio_isolado: Path, grafo_declarativo: dict, defeito: str
) -> None:
    diagrama = bloco_diagrama()
    transicao = diagrama["transicoes"][0]
    del transicao["limite"]
    if defeito == "destino":
        transicao["para"] = "ausente"
    else:
        diagrama["nos"]["fim"]["terminal"] = defeito == "terminal"
        diagrama["transicoes"].append({"de": "fim", "para": "triagem"})
    grafo_declarativo["documentacao_workflows"]["blocos"] = [diagrama]
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    with pytest.raises(WorkflowProjectionError):
        planejar(repositorio_isolado)


def referencia_estado(**opcoes: str) -> dict:
    return {"estado": {"workflow": "WORKFLOW-BUG-FIX", "etapa": 1}, **opcoes}


def test_projection_catalog(repositorio_isolado: Path, grafo_declarativo: dict) -> None:
    grafo_declarativo["workflows"][0]["fast_path"] = True
    grafo_declarativo["documentacao_workflows"]["blocos"] = [
        {
            "id": "exemplo",
            "arquivo": INDEX_PATH.as_posix(),
            "tipo": "matriz",
            "linhas": [
                {
                    "workflow": "WORKFLOW-BUG-FIX",
                    "passos": [referencia_estado(campo="agent")],
                }
            ],
        }
    ]
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    renderizado = planejar(repositorio_isolado)[INDEX_PATH.as_posix()].decode("utf-8")
    assert "| Workflow | Fast-Path | Pipeline Canônico & Quality Gate |" in renderizado
    assert "WORKFLOW-BUG-FIX" in renderizado and "agent-router" in renderizado
    assert "Sim" in renderizado


def test_projection_mermaid(repositorio_isolado: Path, grafo_declarativo: dict) -> None:
    diagrama = bloco_diagrama()
    diagrama["transicoes"][0]["condicao"] = 'Usuário aprova "Gate"'
    grafo_declarativo["documentacao_workflows"]["blocos"] = [diagrama]
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    resultado = planejar(repositorio_isolado)
    assert resultado == planejar(repositorio_isolado)
    renderizado = resultado[INDEX_PATH.as_posix()].decode("utf-8")
    assert "mermaid\nflowchart TD" in renderizado
    assert "Triagem" in renderizado and "Conclusão" in renderizado
    assert "Usuário aprova #quot;Gate#quot;" in renderizado
    assert renderizado.index("Triagem") < renderizado.index("Conclusão")


def test_projection_pipeline(
    repositorio_isolado: Path, grafo_declarativo: dict
) -> None:
    grafo_declarativo["documentacao_workflows"]["blocos"] = [
        {
            "id": "exemplo",
            "arquivo": INDEX_PATH.as_posix(),
            "tipo": "pipelines",
            "fluxos": [
                {
                    "workflow": "WORKFLOW-BUG-FIX",
                    "numero": 1,
                    "passos": [
                        {
                            **referencia_estado(),
                            "responsaveis": referencia_estado(campo="agent"),
                            "status": "▶",
                        }
                    ],
                }
            ],
        }
    ]
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    renderizado = planejar(repositorio_isolado)[INDEX_PATH.as_posix()].decode("utf-8")
    assert "WORKFLOW-BUG-FIX" in renderizado and "triage" in renderizado.lower()
    assert "agent-router" in renderizado and "▶" in renderizado


def test_projection_inline(repositorio_isolado: Path, grafo_declarativo: dict) -> None:
    grafo_declarativo["documentacao_workflows"]["blocos"][0]["linhas"] = [
        referencia_estado(campo="agent", prefixo="- ")
    ]
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    antes = planejar(repositorio_isolado)[INDEX_PATH.as_posix()]
    assert b"agent-router" in antes

    grafo_declarativo["workflows"][0]["estados"][0]["agent"] = "maintainer"
    grafo_declarativo["nos"].append({"id": "maintainer", "tipo": "downstream"})
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    depois = planejar(repositorio_isolado)[INDEX_PATH.as_posix()]
    assert b"maintainer" in depois and b"agent-router" not in depois


def test_preservation_blocks(repositorio_isolado: Path) -> None:
    arquivo = repositorio_isolado / INDEX_PATH
    original = (
        b"\xef\xbb\xbf"
        + TEXTO_ORIGINAL.replace(b"\n", b"\r\n")
        + b"\r\n<!-- ancora manual -->\r\n"
    )
    arquivo.write_bytes(original)
    renderizado = planejar(repositorio_isolado)[INDEX_PATH.as_posix()]
    assert renderizado == original.replace(
        b"texto anterior", "texto canônico".encode("utf-8")
    )
    assert arquivo.read_bytes() == original


@pytest.fixture
def repositorio_sync(repositorio_isolado: Path) -> Path:
    (repositorio_isolado / ".github/agents/catalog.yaml").write_text(
        "agents: []\n", encoding="utf-8"
    )
    indice = repositorio_isolado / ".github/skills/.index.json"
    indice.parent.mkdir()
    indice.write_text('{"skills": []}\n', encoding="utf-8")
    for relativo in [*CANONICAL_AGENT_COVERAGE_DOCS, *MONITORED_MARKDOWN_FILES]:
        alvo = repositorio_isolado / relativo
        if not alvo.exists():
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text("# Fixture\n", encoding="utf-8")
    repo_map = repositorio_isolado / "docs/repo-map.md"
    repo_map.write_text(
        "# Fixture\n\n<!-- governance-sync:begin repo-inventory -->\n"
        "<!-- governance-sync:end repo-inventory -->\n",
        encoding="utf-8",
    )
    subprocess.run(["git", "init", "--quiet"], cwd=repositorio_isolado, check=True)
    subprocess.run(["git", "add", "--", "docs/repo-map.md"], cwd=repositorio_isolado, check=True)
    return repositorio_isolado


def sincronizar(raiz: Path, modo: str) -> SyncReport:
    return run_sync(SyncOptions(mode=modo), repo_root=raiz)


def test_check_mode(repositorio_sync: Path) -> None:
    resultado = sincronizar(repositorio_sync, "check")
    assert resultado.compute_exit_code("check") == 1
    assert not resultado.errors
    assert any(INDEX_PATH.as_posix() in problema for problema in resultado.drifted)
    assert (repositorio_sync / INDEX_PATH).read_bytes() == TEXTO_ORIGINAL


def test_dry_run_mode(repositorio_sync: Path) -> None:
    resultado = sincronizar(repositorio_sync, "dry-run")
    assert resultado.compute_exit_code("dry-run") == 0
    assert not resultado.errors and not resultado.updated
    assert any("+texto canônico" in diff for diff in resultado.diffs)
    assert (repositorio_sync / INDEX_PATH).read_bytes() == TEXTO_ORIGINAL


def test_apply_mode_idempotente(repositorio_sync: Path) -> None:
    arquivo = repositorio_sync / INDEX_PATH
    primeira = sincronizar(repositorio_sync, "apply")
    assert primeira.compute_exit_code("apply") == 0
    assert INDEX_PATH.as_posix() in primeira.updated
    assert "texto canônico" in arquivo.read_text(encoding="utf-8")
    mtime = arquivo.stat().st_mtime_ns

    segunda = sincronizar(repositorio_sync, "apply")
    assert segunda.compute_exit_code("apply") == 0
    assert not segunda.updated
    assert arquivo.stat().st_mtime_ns == mtime
    assert sincronizar(repositorio_sync, "check").compute_exit_code("check") == 0


def test_apply_mode_valida_todo_o_lote(
    repositorio_sync: Path, grafo_declarativo: dict
) -> None:
    destino_invalido = ".github/agents/workflows/workflow-sem-delimitador.md"
    arquivo = repositorio_sync / destino_invalido
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text("# Preservar\n", encoding="utf-8")
    grafo_declarativo["documentacao_workflows"]["blocos"].append(
        {**deepcopy(BLOCO_LINHAS), "id": "segundo", "arquivo": destino_invalido}
    )
    escrever_grafo(repositorio_sync, grafo_declarativo)

    resultado = sincronizar(repositorio_sync, "apply")
    assert resultado.compute_exit_code("apply") == 1
    assert resultado.errors and not resultado.updated
    assert (repositorio_sync / INDEX_PATH).read_bytes() == TEXTO_ORIGINAL
    assert arquivo.read_text(encoding="utf-8") == "# Preservar\n"


def test_mermaid_policy(repositorio_isolado: Path, grafo_declarativo: dict) -> None:
    diagrama = bloco_diagrama()
    diagrama["gate_r064"] = True
    grafo_declarativo["documentacao_workflows"]["blocos"] = [diagrama]
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    documentacao = load_workflow_documentation(repositorio_isolado)
    assert documentacao is not None
    assert documentacao.mermaid_policy[INDEX_PATH.as_posix()] is True


@pytest.mark.parametrize(
    "controle",
    [{}, {"limite": 3}, {"excecao_ciclo": "Nova aprovação externa obrigatória"}],
)
def test_ciclo_condicional_exige_controle_explicito(
    repositorio_isolado: Path, grafo_declarativo: dict, controle: dict
) -> None:
    diagrama = bloco_diagrama()
    diagrama["nos"]["fim"]["terminal"] = False
    diagrama["transicoes"] = [
        {"de": "triagem", "para": "fim"},
        {"de": "fim", "para": "triagem", "condicao": "Reavaliar", **controle},
    ]
    grafo_declarativo["documentacao_workflows"]["blocos"] = [diagrama]
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    if controle:
        assert b"Reavaliar" in planejar(repositorio_isolado)[INDEX_PATH.as_posix()]
    else:
        with pytest.raises(WorkflowProjectionError, match="ciclo"):
            planejar(repositorio_isolado)


@pytest.mark.parametrize("atalho", [False, True])
def test_fluxo_r064_exige_precedencia_do_critico(
    repositorio_isolado: Path, grafo_declarativo: dict, atalho: bool
) -> None:
    diagrama = bloco_diagrama()
    diagrama["gate_r064"] = True
    diagrama["nos"].update(
        {
            "dominio": {"rotulo": "Aprovação do blueprint"},
            "critico": {
                "rotulo": "@plan-critic",
                "papel_r064": "critico",
                "gate": "semantico",
            },
            "aprovacao": {
                "rotulo": "Aprovação do plano (ask_questions)",
                "papel_r064": "hitl",
                "gate": "human_explicit",
                "checkpoint": "ask_questions",
            },
        }
    )
    diagrama["transicoes"] = [
        {"de": "triagem", "para": "dominio"},
        {"de": "dominio", "para": "critico"},
        {"de": "critico", "para": "aprovacao"},
        {"de": "aprovacao", "para": "fim"},
    ]
    if atalho:
        diagrama["transicoes"].append(
            {"de": "dominio", "para": "aprovacao", "condicao": "Pulou revisão"}
        )
    grafo_declarativo["documentacao_workflows"]["blocos"] = [diagrama]
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    if atalho:
        with pytest.raises(WorkflowProjectionError):
            planejar(repositorio_isolado)
    else:
        assert b"@plan-critic" in planejar(repositorio_isolado)[INDEX_PATH.as_posix()]


def test_projection_inline_reutiliza_valor_e_numero_de_etapa(
    repositorio_isolado: Path, grafo_declarativo: dict
) -> None:
    extensao = grafo_declarativo["documentacao_workflows"]
    extensao["valores"] = {"revisor": "@plan-critic"}
    etapa = referencia_estado(campo="etapa")
    extensao["blocos"][0]["linhas"] = [
        {"partes": ["Etapa ", etapa, ": ", {"valor": "revisor"}]}
    ]
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    antes = planejar(repositorio_isolado)[INDEX_PATH.as_posix()]
    assert b"Etapa 1: @plan-critic" in antes
    extensao["valores"]["revisor"] = "@revisor-alternativo"
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    depois = planejar(repositorio_isolado)[INDEX_PATH.as_posix()]
    assert b"Etapa 1: @revisor-alternativo" in depois


def test_diagrama_individual_r064_sem_papeis_e_rejeitado(
    repositorio_isolado: Path, grafo_declarativo: dict
) -> None:
    caminho = ".github/agents/workflows/workflow-bug-fix.md"
    alvo = repositorio_isolado / caminho
    alvo.parent.mkdir()
    alvo.write_bytes(TEXTO_ORIGINAL)
    (repositorio_isolado / INDEX_PATH).write_bytes(b"# Workflows\n")
    diagrama = bloco_diagrama()
    diagrama.update({"arquivo": caminho, "gate_r064": True})
    diagrama["nos"]["triagem"]["rotulo"] = "@plan-critic"
    grafo_declarativo["documentacao_workflows"]["blocos"] = [diagrama]
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    with pytest.raises(WorkflowProjectionError):
        planejar(repositorio_isolado)


def test_edicao_unica_atualiza_indice_e_router(
    repositorio_isolado: Path, grafo_declarativo: dict
) -> None:
    router = ".github/agents/agent-router.agent.md"
    (repositorio_isolado / router).write_bytes(
        TEXTO_ORIGINAL.replace(b"exemplo", b"roteiro")
    )
    blocos = grafo_declarativo["documentacao_workflows"]["blocos"]
    total = {"total_estados": "WORKFLOW-BUG-FIX", "sufixo": " estados"}
    blocos[0]["linhas"] = [total]
    blocos.append(
        {"id": "roteiro", "arquivo": router, "tipo": "linhas", "linhas": [total]}
    )
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    antes = planejar(repositorio_isolado)
    caminhos = (INDEX_PATH.as_posix(), router)
    assert all(b"1 estados" in antes[caminho] for caminho in caminhos)

    grafo_declarativo["workflows"][0]["estados"].append(
        {"etapa": 2, "nome": "verificação", "agent": "agent-router"}
    )
    escrever_grafo(repositorio_isolado, grafo_declarativo)
    depois = planejar(repositorio_isolado)
    assert all(b"2 estados" in depois[caminho] for caminho in caminhos)


def test_repositorio_regenerado_sem_drift() -> None:
    documentacao = load_workflow_documentation(REPO_ROOT)
    assert documentacao is not None
    esperados = plan_workflow_updates(REPO_ROOT, documentacao)
    assert INDEX_PATH.as_posix() in esperados
    assert ".github/agents/agent-router.agent.md" in esperados
    for caminho, conteudo in esperados.items():
        assert (REPO_ROOT / caminho).read_bytes() == conteudo, caminho


def test_repositorio_preserva_contratos_executaveis_e_editoriais() -> None:
    arquivo_grafo = REPO_ROOT / GRAPH_PATH
    dados = yaml.safe_load(arquivo_grafo.read_text(encoding="utf-8"))
    grafo = carregar_grafo(arquivo_grafo, REPO_ROOT / SCHEMA_PATH)
    transicoes = compilar_tabela_transicao(grafo).etapas
    workflows_headless = [w.id.value for w in grafo.workflows]
    assert workflows_headless == [w["id"] for w in dados["workflows"]]
    assert len(transicoes) == sum(len(w["estados"]) for w in dados["workflows"])
    assert "WORKFLOW-UI-LAYOUT" in {w["id"] for w in dados["workflows_auxiliares"]}
    assert "WORKFLOW-UI-LAYOUT" not in workflows_headless
    assert {
        (workflow.value, etapa)
        for (workflow, etapa), contrato in transicoes.items()
        if contrato.requer_aprovacao
    } >= {("WORKFLOW-FEATURE-DEVELOPMENT", 3), ("WORKFLOW-FRAMEWORK-MIGRATION", 2)}

    estados = {w["id"]: w["estados"] for w in dados["workflows"]}
    assert all("gate" in estado for grupo in estados.values() for estado in grupo)
    assert any(
        "Angular" in estado.get("excecao_dominio_frontend", "")
        for estado in estados["WORKFLOW-FEATURE-DEVELOPMENT"]
    )
    release = {e["etapa"]: e for e in estados["WORKFLOW-RELEASE-READINESS"]}
    assert {"segredos", "cves", "licencas", "higiene_do_repositorio"} <= set(
        release[3]["verificacoes"]
    )
    assert "convenções documentadas" in release[5]["criterios_revisao"]
    assert release[5]["checkpoint_final"] and release[5]["gate"] == "human_explicit"
    assert any(
        aresta["para"] == "code-review"
        and aresta.get("modo_revisao") == "somente_estilo"
        and aresta["condicoes"]["sinal_r006"]
        and aresta["condicoes"]["nao_confundir_com"]
        for aresta in dados["arestas"]
    )
    casos_rota = yaml.safe_load(
        (REPO_ROOT / ".github/agents/evals/casos-roteamento.yaml").read_text(
            encoding="utf-8"
        )
    )
    caso_estilo = next(
        caso for caso in casos_rota["canonicos"] if caso["id"] == "canon-027"
    )
    assert caso_estilo["expected"]["agent_route"] == "code-review"
    assert "modo_revisao: somente_estilo" in caso_estilo["expected"]["output_contains"]


def test_workflow_destinations_do_not_repeat_exact_agents():
    graph = yaml.safe_load((REPO_ROOT / GRAPH_PATH).read_text(encoding="utf-8"))
    for workflow in graph["workflows"] + graph["workflows_auxiliares"]:
        for step in workflow["estados"]:
            for field in ("agents_permitidos", "co_agentes", "sub_rotinas_permitidas"):
                destinations = step.get(field)
                if isinstance(destinations, list):
                    assert len(destinations) == len(set(destinations)), (
                        workflow["id"], step["etapa"], field
                    )
