"""Testes unitarios puros de `governance_pipeline` (T3/PR-3).

Sem FastAPI, sem SDK -- apenas composicao sobre `governance.py`, validada
via mocks de `governance.rotear`/`governance.transicionar`/
`governance.detectar_deriva` (CA-01: nenhuma logica de roteamento propria
e reimplementada neste modulo).
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from governance_runner.execution_profile import (
    ExecutionProfile,
    RiskEvidence,
    RiskLevel,
    assess_execution,
)
from governance_runner.routing.model import EtapaSpec, NivelRouting

from local_chat_gateway import governance_pipeline
from local_chat_gateway.governance import (
    DecisaoRota,
    Deriva,
    Evento,
    Fase,
    Sessao,
    TransicaoInvalidaError,
    Workflow,
)
from local_chat_gateway.governance_pipeline import (
    _AGENTE_FALLBACK_AMBIGUO,
    _WORKFLOW_FALLBACK_AMBIGUO,
)


def _sessao(
    *,
    fase: Fase = Fase.EM_WORKFLOW,
    workflow: Workflow | None = Workflow.FEATURE_DEVELOPMENT,
    etapa: int = 1,
    agente_ativo: str = "python-developer",
) -> Sessao:
    return Sessao(fase=fase, workflow=workflow, etapa=etapa, agente_ativo=agente_ativo)


# ---------------------------------------------------------------------------
# preparar_turno
# ---------------------------------------------------------------------------


def test_preparar_turno_chama_rotear_quando_sessao_sem_workflow() -> None:
    # Arrange
    sessao = _sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
    grafo = MagicMock(name="grafo")
    tabela = MagicMock(name="tabela", catalogo=MagicMock(name="catalogo"))
    decisao_rota = DecisaoRota(
        escolhido="python-developer",
        workflow=Workflow.FEATURE_DEVELOPMENT,
        nivel=NivelRouting.RULE_BASED,
        score=0.95,
    )

    with (
        patch(
            "local_chat_gateway.governance_pipeline.governance.rotear",
            return_value=decisao_rota,
        ) as mock_rotear,
        patch(
            "local_chat_gateway.governance_pipeline.governance.detectar_deriva"
        ) as mock_detectar_deriva,
    ):
        # Act
        resultado = governance_pipeline.preparar_turno(sessao, "implemente X", grafo, tabela)

    # Assert
    mock_rotear.assert_called_once_with("implemente X", grafo)
    mock_detectar_deriva.assert_not_called()
    assert resultado.roteou_novamente is True
    assert resultado.workflow is Workflow.FEATURE_DEVELOPMENT
    assert resultado.agente_escolhido == "python-developer"
    assert resultado.risk_assessment.risk_level is RiskLevel.UNKNOWN


def test_deve_projetar_avaliacao_verificada_sem_mudar_destino() -> None:
    avaliacao = assess_execution(RiskEvidence(
        mutates=False, scope_verified=True, impacts=frozenset(), high_confidence=True,
    ))
    rota = DecisaoRota(
        escolhido="arch-advisor",
        workflow=Workflow.TECHNICAL_ANALYSIS,
        nivel=NivelRouting.RULE_BASED,
        score=1.0,
        risk_assessment=avaliacao,
    )
    sessao = _sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
    with patch("local_chat_gateway.governance_pipeline.governance.rotear", return_value=rota):
        resultado = governance_pipeline.preparar_turno(
            sessao, "Explique a função", MagicMock(), MagicMock(),
        )
    assert resultado.risk_assessment is avaliacao
    assert resultado.risk_assessment.execution_profile is ExecutionProfile.FAST
    assert resultado.workflow is rota.workflow
    assert resultado.agente_escolhido == rota.escolhido


def test_preparar_turno_saudacao_permanece_no_router_sem_workflow() -> None:
    """Saudacao ou pergunta geral ao router ("oi", "oi, o que vc faz?") NAO deve
    iniciar workflow prematuramente -- permanece no agent-router em Fase.ROUTER
    aguardando a demanda real do usuario.
    """
    # Arrange
    sessao = _sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
    grafo = MagicMock(name="grafo")
    tabela = MagicMock(name="tabela", catalogo=MagicMock(name="catalogo"))

    with (
        patch("local_chat_gateway.governance_pipeline.governance.rotear") as mock_rotear,
        patch("local_chat_gateway.governance_pipeline.governance.detectar_deriva") as mock_deriva,
    ):
        # Act
        resultado = governance_pipeline.preparar_turno(sessao, "oi, o que vc faz?", grafo, tabela)

    # Assert
    mock_rotear.assert_not_called()
    mock_deriva.assert_not_called()
    assert resultado.workflow is None
    assert resultado.agente_escolhido == "agent-router"
    assert resultado.agente_exibido == "agent-router"
    assert resultado.roteou_novamente is False
    assert resultado.handoff_origem is None


def test_preparar_turno_out_of_domain_no_turno_inicial_permanece_no_router() -> None:
    """Bug real de producao (2026-10-02): mensagem ambigua/meta ao proprio
    router no turno INICIAL (ex.: "qual a sua funcao?") classificada
    `OUT_OF_DOMAIN` (nenhuma keyword tecnica casa) NAO deve mais ser forcada
    para um especialista fixo (`arch-advisor`) -- deve permanecer no
    `agent-router`, deixando o MODELO REAL (persona + tool `run_subagent` +
    custom_agents, RT-04) decidir se/para onde delegar, exatamente como no
    plugin Copilot da IDE (ver pesquisa Tavily citada em
    `_resolver_decisao_rota`).
    """
    # Arrange
    sessao = _sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
    grafo = MagicMock(name="grafo")
    tabela = MagicMock(
        name="tabela",
        catalogo=MagicMock(name="catalogo"),
        etapas={
            (_WORKFLOW_FALLBACK_AMBIGUO, 1): EtapaSpec(
                agent_permitidos=frozenset({"arch-advisor", _AGENTE_FALLBACK_AMBIGUO})
            )
        },
    )
    decisao_rota = DecisaoRota(
        escolhido="arch-advisor",
        workflow=Workflow.TECHNICAL_ANALYSIS,
        nivel=NivelRouting.OUT_OF_DOMAIN,
        score=0.0,
    )

    with (
        patch(
            "local_chat_gateway.governance_pipeline.governance.rotear",
            return_value=decisao_rota,
        ) as mock_rotear,
        patch(
            "local_chat_gateway.governance_pipeline.governance.detectar_deriva"
        ) as mock_detectar_deriva,
    ):
        # Act
        resultado = governance_pipeline.preparar_turno(sessao, "qual a sua funcao?", grafo, tabela)

    # Assert
    mock_rotear.assert_called_once_with("qual a sua funcao?", grafo)
    mock_detectar_deriva.assert_not_called()
    assert resultado.roteou_novamente is False
    assert resultado.workflow is None
    assert resultado.agente_escolhido == "agent-router"
    assert resultado.agente_exibido == "agent-router"
    assert resultado.nivel == "out_of_domain"
    assert resultado.handoff_origem is None
    assert resultado.handoff_motivo is None


def test_preparar_turno_out_of_domain_mid_workflow_preserva_fallback_prompt_structuring() -> None:
    """Fallback histórico (`arch-advisor`) preservado APENAS quando a
    origem NÃO é o `agent-router` (drift detectado a partir de um
    especialista já ativo, sem reclassificação confiável) -- retornar ao
    `agent-router` nesse ponto exigiria modelar uma transição de "abort"
    ainda não coberta pela máquina de estados R-050 (fora de escopo desta
    correção cirúrgica).
    """
    # Arrange
    sessao = _sessao(
        fase=Fase.EM_WORKFLOW,
        workflow=Workflow.FEATURE_DEVELOPMENT,
        etapa=2,
        agente_ativo="python-developer",
    )
    grafo = MagicMock(name="grafo")
    tabela = MagicMock(
        name="tabela",
        catalogo=MagicMock(name="catalogo"),
        etapas={
            (_WORKFLOW_FALLBACK_AMBIGUO, 1): EtapaSpec(
                agent_permitidos=frozenset({"arch-advisor", _AGENTE_FALLBACK_AMBIGUO})
            )
        },
    )
    decisao_rota = DecisaoRota(
        escolhido="arch-advisor",
        workflow=Workflow.TECHNICAL_ANALYSIS,
        nivel=NivelRouting.OUT_OF_DOMAIN,
        score=0.0,
    )

    with (
        patch(
            "local_chat_gateway.governance_pipeline.governance.rotear",
            return_value=decisao_rota,
        ),
        patch(
            "local_chat_gateway.governance_pipeline.governance.detectar_deriva",
            return_value=Deriva(houve=True, motivos=("mudanca_verbo_acao",)),
        ),
    ):
        # Act
        resultado = governance_pipeline.preparar_turno(sessao, "faca uma analise ampla", grafo, tabela)

    # Assert
    assert resultado.roteou_novamente is True
    assert resultado.workflow is _WORKFLOW_FALLBACK_AMBIGUO
    assert resultado.agente_escolhido == _AGENTE_FALLBACK_AMBIGUO
    assert resultado.nivel == "out_of_domain"
    assert resultado.handoff_origem == "python-developer"
    assert resultado.handoff_motivo is not None


def test_preparar_turno_out_of_domain_preserva_fallback_antigo_quando_grafo_nao_modela_prompt_synthesis() -> None:
    """Defensivo: se a `TabelaTransicao` compilada NAO declarar
    `WORKFLOW-PROMPT-SYNTHESIS`/`arch-advisor` (ex.: fixtures reduzidas
    de teste como `tests/fixtures/valid_graph.yaml`, que modelam apenas um
    subconjunto dos 9 workflows canônicos), o override de ambiguidade é
    pulado -- `decisao_rota.escolhido`/`.workflow` originais (resolvidos por
    `_escolher_fallback`) são preservados, evitando `TransicaoInvalidaError`
    contra um workflow inexistente naquele grafo. Cenário mid-workflow
    (origem != agent-router), unico caminho onde o override ainda se aplica.
    """
    # Arrange
    sessao = _sessao(
        fase=Fase.EM_WORKFLOW,
        workflow=Workflow.FEATURE_DEVELOPMENT,
        etapa=2,
        agente_ativo="python-developer",
    )
    grafo = MagicMock(name="grafo")
    tabela = MagicMock(name="tabela", catalogo=MagicMock(name="catalogo"), etapas={})
    decisao_rota = DecisaoRota(
        escolhido="deep-search",
        workflow=Workflow.TECHNICAL_ANALYSIS,
        nivel=NivelRouting.OUT_OF_DOMAIN,
        score=0.0,
    )

    with (
        patch(
            "local_chat_gateway.governance_pipeline.governance.rotear",
            return_value=decisao_rota,
        ),
        patch(
            "local_chat_gateway.governance_pipeline.governance.detectar_deriva",
            return_value=Deriva(houve=True, motivos=("mudanca_verbo_acao",)),
        ),
    ):
        # Act
        resultado = governance_pipeline.preparar_turno(sessao, "faca uma analise ampla", grafo, tabela)

    # Assert
    assert resultado.workflow is Workflow.TECHNICAL_ANALYSIS
    assert resultado.agente_escolhido == "deep-search"



def test_preparar_turno_nao_rerroteia_quando_sem_drift() -> None:
    # Arrange
    sessao = _sessao()
    grafo = MagicMock(name="grafo")
    catalogo = MagicMock(name="catalogo")
    tabela = MagicMock(name="tabela", catalogo=catalogo)

    with (
        patch("local_chat_gateway.governance_pipeline.governance.rotear") as mock_rotear,
        patch(
            "local_chat_gateway.governance_pipeline.governance.detectar_deriva",
            return_value=Deriva(houve=False),
        ) as mock_detectar_deriva,
    ):
        # Act
        resultado = governance_pipeline.preparar_turno(
            sessao, "continue", grafo, tabela
        )

    # Assert
    mock_rotear.assert_not_called()
    mock_detectar_deriva.assert_called_once()
    args, _ = mock_detectar_deriva.call_args
    assert args[0] == sessao
    assert args[1].texto == "continue"
    assert args[2] is catalogo
    assert resultado.roteou_novamente is False
    assert resultado.workflow == sessao.workflow
    assert resultado.agente_escolhido == sessao.agente_ativo


def test_preparar_turno_rerroteia_quando_drift_detectado() -> None:
    # Arrange
    sessao = _sessao()
    grafo = MagicMock(name="grafo")
    tabela = MagicMock(name="tabela", catalogo=MagicMock(name="catalogo"))
    decisao_rota = DecisaoRota(
        escolhido="security-reviewer",
        workflow=Workflow.TECHNICAL_ANALYSIS,
        nivel=NivelRouting.SEMANTIC,
        score=0.8,
    )

    with (
        patch(
            "local_chat_gateway.governance_pipeline.governance.rotear",
            return_value=decisao_rota,
        ) as mock_rotear,
        patch(
            "local_chat_gateway.governance_pipeline.governance.detectar_deriva",
            return_value=Deriva(houve=True, motivos=("mudanca_verbo_acao",)),
        ),
    ):
        # Act
        resultado = governance_pipeline.preparar_turno(
            sessao, "agora implemente a correcao", grafo, tabela
        )

    # Assert
    mock_rotear.assert_called_once_with("agora implemente a correcao", grafo)
    assert resultado.roteou_novamente is True
    assert resultado.workflow is Workflow.TECHNICAL_ANALYSIS
    assert resultado.agente_escolhido == "security-reviewer"


# ---------------------------------------------------------------------------
# avaliar_transicao
# ---------------------------------------------------------------------------


def test_avaliar_transicao_retorna_sucesso_com_sessao_atualizada() -> None:
    # Arrange
    sessao = _sessao()
    evento = MagicMock(name="evento", spec=Evento)
    tabela = MagicMock(name="tabela")
    nova_sessao = _sessao(etapa=2)

    with patch(
        "local_chat_gateway.governance_pipeline.governance.transicionar",
        return_value=nova_sessao,
    ) as mock_transicionar:
        # Act
        resultado = governance_pipeline.avaliar_transicao(sessao, evento, tabela)

    # Assert
    mock_transicionar.assert_called_once_with(sessao, evento, tabela, projection_only=True)
    assert resultado.sucesso is True
    assert resultado.sessao_atualizada == nova_sessao
    assert resultado.erro is None


def test_avaliar_transicao_captura_transicao_invalida_sem_propagar() -> None:
    # Arrange
    sessao = _sessao()
    evento = MagicMock(name="evento", spec=Evento)
    tabela = MagicMock(name="tabela")

    with patch(
        "local_chat_gateway.governance_pipeline.governance.transicionar",
        side_effect=TransicaoInvalidaError("R-050: transicao nao permitida"),
    ):
        # Act
        resultado = governance_pipeline.avaliar_transicao(sessao, evento, tabela)

    # Assert
    assert resultado.sucesso is False
    assert resultado.sessao_atualizada is None
    assert resultado.erro == "R-050: transicao nao permitida"


# ---------------------------------------------------------------------------
# montar_contexto
# ---------------------------------------------------------------------------


def _leitor_fake(conteudos: dict[str, str]) -> Callable[[Path], str]:
    def _leitor(caminho: Path) -> str:
        chave = caminho.name
        if chave not in conteudos:
            raise FileNotFoundError(str(caminho))
        return conteudos[chave]

    return _leitor


def test_montar_contexto_inclui_banner_e_persona() -> None:
    # Arrange
    leitor = _leitor_fake(
        {
            "python-developer.agent.md": "PERSONA-CONTEUDO",
            "copilot-instructions.md": "NUCLEO-CONTEUDO",
        }
    )

    # Act
    resultado = governance_pipeline.montar_contexto(
        "python-developer",
        Workflow.FEATURE_DEVELOPMENT,
        3,
        leitor_arquivo=leitor,
    )

    # Assert
    banner_esperado = (
        "Agente Ativo: python-developer\n"
        "[WORKFLOW: WORKFLOW-FEATURE-DEVELOPMENT / ETAPA: 3]\n\n"
    )
    assert resultado.startswith(banner_esperado)
    assert "PERSONA-CONTEUDO" in resultado
    assert "NUCLEO-CONTEUDO" in resultado


def test_contexto_preserva_unicode_e_falha_quando_nucleo_nao_cabe() -> None:
    leitor = _leitor_fake({
        "developer.agent.md": "ação 🌐" * 5000,
        "copilot-instructions.md": "NUCLEO-CONTEUDO",
    })
    with pytest.raises(governance_pipeline.ContextCompilationError, match="required_context_exceeds_budget"):
        governance_pipeline.montar_contexto(
            "developer", Workflow.FEATURE_DEVELOPMENT, 1, leitor_arquivo=leitor, budget_bytes=32 * 1024
        )
    resposta = governance_pipeline.compilar_contexto(
        "developer", Workflow.FEATURE_DEVELOPMENT, 1, leitor_arquivo=leitor
    )
    assert "NUCLEO-CONTEUDO" in resposta.text and "ação 🌐" * 5000 in resposta.text
    assert resposta.bytes_used == len(resposta.text.encode("utf-8"))


def test_montar_contexto_nunca_chama_leitor_para_caminho_com_hooks() -> None:
    # Arrange: agente malicioso tenta path traversal para dentro de hooks/.
    agente_malicioso = "../hooks/malicious"
    spy = MagicMock(side_effect=FileNotFoundError("nao deveria ser chamado"))
    # Permite leitura legitima do nucleo para nao poluir o teste de foco.
    leitor = _leitor_fake({"copilot-instructions.md": "NUCLEO-CONTEUDO"})

    def leitor_espiao(caminho: Path) -> str:
        spy(caminho)
        return leitor(caminho)

    # Act
    governance_pipeline.montar_contexto(
        agente_malicioso, Workflow.FEATURE_DEVELOPMENT, 1, leitor_arquivo=leitor_espiao
    )

    # Assert: nenhuma chamada ao leitor injetavel contem "hooks" no caminho.
    assert spy.call_args_list, "leitor deveria ter sido chamado ao menos para o nucleo"
    for chamada in spy.call_args_list:
        caminho_chamado = str(chamada.args[0])
        assert "hooks" not in caminho_chamado


# ---------------------------------------------------------------------------
# Bug real de producao (2026-10-01, Addendum 5): `_RAIZ_REPOSITORIO = Path(
# __file__).resolve().parents[4]` calculava a raiz do repositorio relativa ao
# LOCAL DE INSTALACAO do arquivo-fonte -- funciona em dev local (instalacao
# editavel, `__file__` aponta para o repositorio real), mas dentro do
# container Docker o pacote e instalado via `pip install` em site-packages
# (`/usr/local/lib/python3.12/site-packages/local_chat_gateway/
# governance_pipeline.py`), fazendo `parents[4]` resolver para `/usr/local`
# em vez do volume real `/governance:ro`. Resultado real observado nos logs
# de producao: "montar_contexto: artefato nao encontrado: /usr/local/
# .github/agents/<agente>.agent.md" -- o `system_message` injetado no SDK
# ficava permanentemente vazio de persona/nucleo (apenas o banner). Corrigido
# tornando o diretorio base explicitamente configuravel via parametro
# `github_dir` (propagado de `settings.governance_github_dir` em
# `routes.py`), com o calculo antigo preservado apenas como fallback de
# ultimo recurso quando nenhum override e fornecido.
# ---------------------------------------------------------------------------


def test_montar_contexto_usa_github_dir_explicito_quando_fornecido(
    tmp_path: Path,
) -> None:
    """Quando `github_dir` e passado explicitamente, `montar_contexto` monta
    os caminhos de persona/nucleo relativos a ELE -- nunca ao local de
    instalacao do pacote (`_RAIZ_REPOSITORIO` calculado de `__file__`)."""
    github_dir_real = tmp_path / ".github"
    (github_dir_real / "agents").mkdir(parents=True)
    (github_dir_real / "agents" / "debugger.agent.md").write_text(
        "PERSONA-REAL", encoding="utf-8"
    )
    (github_dir_real / "copilot-instructions.md").write_text(
        "NUCLEO-REAL", encoding="utf-8"
    )

    resultado = governance_pipeline.montar_contexto(
        "debugger",
        Workflow.BUG_FIX,
        1,
        github_dir=github_dir_real,
    )

    assert "PERSONA-REAL" in resultado
    assert "NUCLEO-REAL" in resultado


def test_montar_contexto_allowlist_respeita_github_dir_customizado(
    tmp_path: Path,
) -> None:
    """A guarda RK-03 (bloqueio de `hooks/`) continua valida mesmo com
    `github_dir` customizado -- a allowlist e sempre relativa ao
    `github_dir` efetivamente usado, nunca ao default hard-coded."""
    github_dir_real = tmp_path / ".github"
    github_dir_real.mkdir(parents=True)
    spy = MagicMock(return_value="NAO-DEVERIA-IMPORTAR")

    governance_pipeline.montar_contexto(
        "../hooks/malicious",
        Workflow.BUG_FIX,
        1,
        leitor_arquivo=spy,
        github_dir=github_dir_real,
    )

    for chamada in spy.call_args_list:
        assert "hooks" not in str(chamada.args[0])


# ---------------------------------------------------------------------------
# T7/PR-7 — telemetria: nivel/score/drift_detectado (DecisaoTurno) e
# erro_tipo (ResultadoTransicao), consumidos pelos novos spans customizados
# `governance.route`/`governance.workflow_transition` (telemetry.py).
# ---------------------------------------------------------------------------


def test_preparar_turno_expoe_nivel_score_e_motivo_quando_sessao_sem_workflow() -> None:
    sessao = _sessao(
        fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router"
    )
    grafo = MagicMock(name="grafo")
    tabela = MagicMock(name="tabela", catalogo=MagicMock(name="catalogo"))
    decisao_rota = DecisaoRota(
        escolhido="python-developer",
        workflow=Workflow.FEATURE_DEVELOPMENT,
        nivel=NivelRouting.RULE_BASED,
        score=0.95,
        motivo_workflow="gatilho_declarado",
    )

    with (
        patch(
            "local_chat_gateway.governance_pipeline.governance.rotear",
            return_value=decisao_rota,
        ),
        patch("local_chat_gateway.governance_pipeline.governance.detectar_deriva"),
    ):
        resultado = governance_pipeline.preparar_turno(
            sessao, "implemente X", grafo, tabela
        )

    assert resultado.nivel == "rule_based"
    assert resultado.score == 0.95
    assert resultado.motivo_workflow == "gatilho_declarado"
    assert resultado.drift_detectado is False


def test_preparar_turno_marca_drift_detectado_quando_deriva_houve() -> None:
    sessao = _sessao()
    grafo = MagicMock(name="grafo")
    tabela = MagicMock(name="tabela", catalogo=MagicMock(name="catalogo"))
    decisao_rota = DecisaoRota(
        escolhido="security-reviewer",
        workflow=Workflow.TECHNICAL_ANALYSIS,
        nivel=NivelRouting.SEMANTIC,
        score=0.8,
    )

    with (
        patch(
            "local_chat_gateway.governance_pipeline.governance.rotear",
            return_value=decisao_rota,
        ),
        patch(
            "local_chat_gateway.governance_pipeline.governance.detectar_deriva",
            return_value=Deriva(houve=True, motivos=("mudanca_verbo_acao",)),
        ),
    ):
        resultado = governance_pipeline.preparar_turno(
            sessao, "agora implemente a correcao", grafo, tabela
        )

    assert resultado.nivel == "semantic"
    assert resultado.score == 0.8
    assert resultado.drift_detectado is True


def test_preparar_turno_nivel_score_none_quando_reaproveita_workflow() -> None:
    sessao = _sessao()
    grafo = MagicMock(name="grafo")
    catalogo = MagicMock(name="catalogo")
    tabela = MagicMock(name="tabela", catalogo=catalogo)

    with (
        patch("local_chat_gateway.governance_pipeline.governance.rotear"),
        patch(
            "local_chat_gateway.governance_pipeline.governance.detectar_deriva",
            return_value=Deriva(houve=False),
        ),
    ):
        resultado = governance_pipeline.preparar_turno(
            sessao, "continue", grafo, tabela
        )

    assert resultado.nivel is None
    assert resultado.score is None
    assert resultado.motivo_workflow is None
    assert resultado.drift_detectado is False


def test_avaliar_transicao_sucesso_tem_erro_tipo_none() -> None:
    sessao = _sessao()
    evento = MagicMock(name="evento", spec=Evento)
    tabela = MagicMock(name="tabela")
    nova_sessao = _sessao(etapa=2)

    with patch(
        "local_chat_gateway.governance_pipeline.governance.transicionar",
        return_value=nova_sessao,
    ):
        resultado = governance_pipeline.avaliar_transicao(sessao, evento, tabela)

    assert resultado.erro_tipo is None


def test_avaliar_transicao_falha_expoe_erro_tipo_da_excecao() -> None:
    sessao = _sessao()
    evento = MagicMock(name="evento", spec=Evento)
    tabela = MagicMock(name="tabela")

    with patch(
        "local_chat_gateway.governance_pipeline.governance.transicionar",
        side_effect=TransicaoInvalidaError("R-050: transicao nao permitida"),
    ):
        resultado = governance_pipeline.avaliar_transicao(sessao, evento, tabela)

    assert resultado.erro_tipo == "TransicaoInvalidaError"


def test_contexto_deduplica_blocos_opcionais_e_registra_omissoes(tmp_path):
    from governance_runner.routing.stack_context import StackContext

    manifest = tmp_path / "instructions/stack-contexts/python.yaml"
    skill = tmp_path / "skills/context-mode/SKILL.md"
    duplicate = tmp_path / "instructions/python.instructions.md"
    optional = tmp_path / "instructions/large.instructions.md"
    context = StackContext("demo", tmp_path, "python", "developer", "test-first", manifest, (skill,), (duplicate, optional))
    reader = _leitor_fake({
        "developer.agent.md": "PERSONA",
        "copilot-instructions.md": "NUCLEO",
        "python.instructions.md": "NUCLEO",
        "large.instructions.md": "X" * 96000,
        "SKILL.md": "Conteúdo sob demanda",
    })
    result = governance_pipeline.compilar_contexto(
        "developer", Workflow.FEATURE_DEVELOPMENT, 1, github_dir=tmp_path,
        leitor_arquivo=reader, stack_context=context, budget_bytes=2048, require_core=True,
    )
    assert result.text.count("NUCLEO") == 1
    assert "Skills elegíveis: context-mode" in result.text
    assert "Conteúdo sob demanda" not in result.text
    assert ("instructions/python.instructions.md", "duplicate") in result.omissions
    assert ("instructions/large.instructions.md", "budget") in result.omissions
    assert ("skills/context-mode/SKILL.md", "progressive_disclosure") in result.omissions


def test_leitura_versionada_reflete_edicao_do_artefato(tmp_path):
    artifact = tmp_path / "instructions.md"
    artifact.write_text("versão antiga", encoding="utf-8")
    assert governance_pipeline._leitor_versionado(artifact) == "versão antiga"
    artifact.write_text("versão atualizada e maior", encoding="utf-8")
    assert governance_pipeline._leitor_versionado(artifact) == "versão atualizada e maior"


def test_configured_default_preserves_all_repository_core_blocks():
    from local_chat_gateway.config import DEFAULT_GOVERNANCE_CONTEXT_BUDGET_BYTES

    github = Path(__file__).resolve().parents[4] / ".github"
    agents = sorted((github / "agents").glob("*.agent.md"))
    assert agents
    for path in agents:
        role = path.name.removesuffix(".agent.md")
        result = governance_pipeline.compilar_contexto(
            role, None, 1, github_dir=github, require_core=True
        )
        assert result.bytes_used <= DEFAULT_GOVERNANCE_CONTEXT_BUDGET_BYTES
        assert path.read_text(encoding="utf-8") in result.text
        assert (github / "copilot-instructions.md").read_text(encoding="utf-8") in result.text


def test_preparar_turno_com_grafo_real_seleciona_release_por_gatilho() -> None:
    root = Path(__file__).parents[4]
    schema = (
        root / "tools/headless-governance-runner/src/governance_runner/"
        "routing/routing-graph.schema.json"
    )
    grafo = governance_pipeline.governance.carregar_grafo(
        root / ".github" / "agents" / "routing-graph.yaml", schema
    )
    tabela = governance_pipeline.governance.compilar_tabela_transicao(grafo)
    sessao = _sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
    pedido = (
        "Avalie o impacto, risco, dependências, quem é afetado e breaking change "
        "no blueprint técnico para preparar release."
    )

    decisao = governance_pipeline.preparar_turno(sessao, pedido, grafo, tabela)

    assert decisao.agente_escolhido == "arch-advisor"
    assert decisao.workflow is Workflow.RELEASE_READINESS
    assert decisao.motivo_workflow == "gatilho_declarado"


def test_compilador_prioriza_regras_e_omite_evidencia_sem_verificacao(tmp_path):
    from dataclasses import replace

    from local_chat_gateway.knowledge import KnowledgeContext, KnowledgeRecord

    record = KnowledgeRecord(
        "verified", "fixture", "repo", "main", "a" * 40, "docs/decision.md",
        None, "architecture_decision", "Evidência confirmada.", "git_document", 3, 4,
    )
    reader = _leitor_fake({"developer.agent.md": "Persona do desenvolvedor.",
                          "copilot-instructions.md": "Regra central."})
    kwargs = {"leitor_arquivo": reader, "github_dir": tmp_path, "require_core": True}
    minimal = governance_pipeline.compilar_contexto("developer", None, 0, **kwargs)
    context = KnowledgeContext((
        record,
        replace(record, id="unverified", path="docs/wrong.md", validation_status="inferred"),
    ))
    complete = governance_pipeline.compilar_contexto(
        "developer", None, 0, knowledge=context, **kwargs
    )
    assert complete.text.index("Regra central") < complete.text.index("Evidência confirmada.")
    assert "docs/wrong.md" not in complete.text
    assert any(reason == "unverified_or_stale" for _, reason in complete.omissions)
    limited = governance_pipeline.compilar_contexto(
        "developer", None, 0, knowledge=context, budget_bytes=minimal.bytes_used, **kwargs
    )
    assert "Evidência confirmada." not in limited.text
    assert any(reason == "budget" for _, reason in limited.omissions)


def test_preparar_turno_consumes_intencao_e_preserva_deriva_no_grafo_real():
    root = Path(__file__).parents[4]
    schema = (
        root / "tools/headless-governance-runner/src/governance_runner/"
        "routing/routing-graph.schema.json"
    )
    graph = governance_pipeline.governance.carregar_grafo(
        root / ".github" / "agents" / "routing-graph.yaml", schema
    )
    table = governance_pipeline.governance.compilar_tabela_transicao(graph)
    first = _sessao(fase=Fase.ROUTER, workflow=None, etapa=0, agente_ativo="agent-router")
    decision = governance_pipeline.preparar_turno(first, "Pode consertar esse defeito?", graph, table)
    assert (decision.agente_escolhido, decision.workflow) == ("debugger", Workflow.BUG_FIX)
    assert decision.score == 0.5

    analysis = _sessao(workflow=Workflow.TECHNICAL_ANALYSIS, agente_ativo="arch-advisor")
    generic = governance_pipeline.preparar_turno(
        analysis, "Preciso implementar a alteração agora", graph, table
    )
    assert generic.drift_detectado
    assert generic.agente_escolhido == "arch-advisor"

    continued = governance_pipeline.preparar_turno(analysis, "continue", graph, table)
    assert continued.agente_escolhido == "arch-advisor"
    assert not continued.roteou_novamente


def test_gateway_graph_receipt_attributes_completion_to_authorized_alternative():
    import json
    from pathlib import Path

    root = next(parent for parent in Path(__file__).resolve().parents if (parent / ".github/agents/workflows").is_dir())
    state, stage = governance_pipeline.gateway_graph_dispatch(
        root, "WORKFLOW-TECHNICAL-ANALYSIS", "FAST", {"kind": "conceptual"},
        "gateway-alternative-receipt", dispatch_id="test-dispatch",
    )
    alternative = "@code-review"
    assert alternative in stage["alternativas"]
    receipt = {
        "status": "done", "workflow_trace_id": state["trace"], "step_id": stage["step_id"],
        "n": stage["n"], "handoff_seq": stage["n"], "agent": alternative,
        "agent_mode": stage["agent_modes"][alternative], "agent_mode_contract": stage["agent_mode_contract"],
        "step_delta": {
            "mode": "readonly_analysis", "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []},
        },
    }

    def accept(fields):
        return governance_pipeline.gateway_graph_receipt(
            root, state, stage, "```yaml\nreceipt: " + json.dumps(fields) + "\n```",
        )

    assert accept(receipt | {"agent": "@developer"}) is None
    assert accept(receipt | {"status": "blocked", "block_reason_code": "alvo_divergente",
                             "block_reason_detail": "Alvo mudou"}) is None
    structured = {"block_reason_code": "alvo_divergente", "block_reason_detail": "Alvo mudou"}
    for invalid in (
        structured,
        {"block_reason_code": "alvo_divergente"},
        {"block_reason_detail": "Sem código"},
        {"block_reason_code": [], "block_reason_detail": "Inválido"},
        {"block_reason_code": "alvo_divergente", "block_reason_detail": ""},
    ):
        assert accept(receipt | invalid) is None
    assert accept(receipt | {"status": "failed"} | structured) is None
    assert not state["completed"]
    accepted = accept(receipt)
    assert accepted is not None
    completed = accepted["completed"][stage["step_id"]]
    assert completed["agent"] == alternative
    assert completed["agent_mode"] == receipt["agent_mode"]
    assert accepted["pipeline"]["etapas"][0]["agent"] == stage["agent"] == "@arch-advisor"


def test_gateway_graph_dispatch_uses_canonical_next_stage_and_checks_receipt():
    from pathlib import Path

    root = next(parent for parent in Path(__file__).resolve().parents if (parent / ".github/agents/workflows").is_dir())
    scope = {"kind": "runtime", "non_code_basis": "environment_only"}
    unverified, grounding = governance_pipeline.gateway_graph_dispatch(
        root, "WORKFLOW-BUG-FIX", "FAST", scope, "unverified", authorized_project="api",
    )
    assert grounding["step_id"] == "graph_grounding"
    assert grounding["graph_requirement"]["project"] == "api"
    assert unverified["structural_decision"]["scope_reason"] == "non_code_scope_unverified"
    state, stage = governance_pipeline.gateway_graph_dispatch(
        root, "WORKFLOW-BUG-FIX", "FAST", scope, "gateway-trace", dispatch_id="test-dispatch",
        authorized_project="api", verified_non_code_basis="environment_only",
    )
    assert stage["step_id"] == "triagem_rca"
    assert stage["agent"] == "@debugger"
    receipt = """```yaml
receipt:
  n: 1
  handoff_seq: 1
  agent: "@debugger"
  agent_mode: triage
  agent_mode_contract: 1
  step_id: triagem_rca
  workflow_trace_id: gateway-trace
  status: done
  step_delta:
    mode: readonly_analysis
    plan_conformance: {within_allowed_files: true, out_of_scope_files: []}
```"""
    assert governance_pipeline.gateway_graph_receipt(root, state, stage, receipt.replace("@debugger", "@developer")) is None
    accepted = governance_pipeline.gateway_graph_receipt(root, state, stage, receipt)
    assert accepted["completed"]["triagem_rca"]["agent"] == "@debugger"
    assert accepted["completed"]["triagem_rca"]["agent_mode"] == "triage"
    next_state, next_stage = governance_pipeline.gateway_graph_dispatch(
        root, state["workflow"], "FAST", state["scope"], "other-trace", accepted, "next-dispatch",
    )
    assert next_state["trace"] == "gateway-trace"
    assert next_stage["step_id"] == "plano_materializacao"

    discovered = receipt.replace(
        "    mode: readonly_analysis",
        "    mode: readonly_analysis\n    structural_observation: {symbols: [loadConfig]}",
    )
    accepted_observation = governance_pipeline.gateway_graph_receipt(root, state, stage, discovered)
    assert accepted_observation["pending_scope"]["symbols"] == ["loadConfig"]
    replanned, grounding = governance_pipeline.gateway_graph_dispatch(
        root, state["workflow"], "FAST", state["scope"], "other-trace", accepted_observation, "next-dispatch",
    )
    assert replanned["trace"] == "gateway-trace"
    assert grounding["step_id"] == "graph_grounding"
    assert grounding["agent_mode"] == "context_grounding"
    assert grounding["graph_requirement"]["selector_status"] == "pending_graph_confirmation"
    assert "triagem_rca.pre_grounding" in replanned["completed"]
    assert "triagem_rca" not in replanned["completed"]


def test_gateway_candidate_plan_comes_from_the_validated_materialization(tmp_path):
    from local_chat_gateway import governance_pipeline
    import json

    trace = "plan-output"
    ref = "docs/plans/implementation/20261203-130000-materialized.md"
    different = "docs/plans/implementation/20261203-130001-other.md"
    artifact = tmp_path / ref
    artifact.parent.mkdir(parents=True)
    artifact.write_text(
        "---\nstatus: DRAFT\napproved: false\nplan_type: implementation\nauthor: '@arch-advisor'\n"
        "workflow: WORKFLOW-REFACTORING\nallowed_files: [order.py]\n---\n", encoding="utf8"
    )
    agent = "@docs-engineer"
    stage = {"step_id": "plan_materialization", "nome": "plan_materialization", "n": 1,
             "agent": agent, "agent_mode_contract": 1, "agent_mode": "author", "agent_modes": {agent: "author"},
             "agent_skills": {agent: []}, "gate": "none", "output_contracts": {agent: "materialized_plan"},
             "output_scope": {"workflow": "WORKFLOW-REFACTORING", "plan_types": ["implementation"]}}
    state = {"workflow": "WORKFLOW-REFACTORING", "trace": trace, "pipeline": {"etapas": [stage]},
             "completed": {}, "locked": False, "scope": {}}
    receipt = {"agent": agent, "step_id": stage["step_id"], "agent_mode": "author", "agent_mode_contract": 1,
               "workflow_trace_id": trace, "n": 1, "handoff_seq": 1, "status": "done", "plan_ref": different,
               "step_delta": {"mode": "readonly_analysis", "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []},
                           "materialized_plan_ref": ref}}
    corpus_path = Path(__file__).resolve().parents[4] / "tests/operational_flow/governance_kernel_cases.json"
    dependency = next(
        case for case in json.loads(corpus_path.read_text(encoding="utf-8"))["receipt_dependencies"]
        if case["id"] == "output_contract_unsatisfied"
    )
    assert stage["output_contracts"][agent] == dependency["contract"]
    missing_output = {**receipt, "step_delta": dict(receipt["step_delta"])}
    del missing_output["step_delta"]["materialized_plan_ref"]
    from governance_runner.routing.graph_policy import validate_step

    verdict = validate_step(tmp_path, state["pipeline"], {}, 1, agent, missing_output["step_delta"], completed={})
    assert verdict["reasonCode"] == dependency["expected"]
    assert governance_pipeline.gateway_graph_receipt(
        tmp_path, state, stage, "```yaml\nreceipt: " + json.dumps(missing_output) + "\n```"
    ) is None
    assert state["completed"] == {}

    accepted = governance_pipeline.gateway_graph_receipt(
        tmp_path, state, stage, "```yaml\nreceipt: " + json.dumps(receipt) + "\n```"
    )
    assert accepted is not None
    assert accepted["candidate_plan_ref"] == ref


def _receipt_wire_case(receipt, case, note):
    import json

    receipt = {key: value for key, value in receipt.items() if key not in case.get("remove", ())}
    if depth := case.get("depth"):
        nested = "leaf"
        for _ in range(depth):
            nested = {"child": nested}
        receipt["fixture_depth"] = nested
    if case.get("block"):
        from string import Template

        body = "receipt:\n" + "".join(
            f"  {key}: {json.dumps(value, ensure_ascii=False)}\n" for key, value in receipt.items()
        )
        body += Template(case.get("tail", "")).substitute(note=json.dumps(note, ensure_ascii=False))
    else:
        document = json.dumps(receipt, ensure_ascii=False)
        if case.get("wire") == "duplicate-status":
            document = '{"status":"blocked",' + document[1:]
        body = "receipt: " + document + "\n"
    text = "```yaml\n" + body + "```"
    if size := case.get("bytes"):
        # UTF-8 multibyte padding tests bytes rather than character count.
        room = size - len(text.encode("utf-8")) - 2
        padding = "#" + "é" * (room // 2) + "x" * (room % 2) + "\n"
        text = padding + text
        assert len(text.encode("utf-8")) == size
    return text.replace("\n", "\r\n") if case.get("wire") == "crlf" else text


def test_gateway_critical_receipt_corpus():
    import json
    import re
    from hashlib import sha256

    from yaml import load

    from local_chat_gateway.project_overlay import OverlayError, UniqueKeysLoader

    root = next(parent for parent in Path(__file__).resolve().parents if (parent / ".github/agents/workflows").is_dir())
    cases = json.loads((root / "tests/fixtures/governance_receipt_critical_cases.json").read_text(encoding="utf-8"))["receipts"]
    state, stage = governance_pipeline.gateway_graph_dispatch(
        root, "WORKFLOW-TECHNICAL-ANALYSIS", "FAST", {"kind": "conceptual"}, "gateway-critical-corpus",
    )
    base = {
        "status": "done", "workflow_trace_id": state["trace"], "step_id": stage["step_id"],
        "n": stage["n"], "handoff_seq": stage["n"], "agent": stage["agent"],
        "agent_mode": stage["agent_mode"], "agent_mode_contract": stage["agent_mode_contract"],
        "verdict_from_agent": "Revisão concluída", "plan_ref": "N/A", "gate_resolucao": "none",
        "step_delta": {"mode": "readonly_analysis",
                       "plan_conformance": {"within_allowed_files": True, "out_of_scope_files": []}},
    }
    accepted_digests = set()
    for case in cases:
        text = _receipt_wire_case(base | case.get("receipt", {}), case, "Revisão concluída")
        if expected_error := case.get("gateway_error"):
            with pytest.raises(OverlayError, match=expected_error):
                governance_pipeline.gateway_graph_receipt(root, state, stage, text)
            assert not state["completed"], case["id"]
            continue
        parsed = load(re.search(r"```yaml\s*\n(.*?)\n```", text, re.DOTALL)[1],
                      Loader=UniqueKeysLoader)["receipt"]
        if "parsed_path" in case:
            value = parsed
            for field in case["parsed_path"]:
                value = value[field]
            assert value == case["gateway_value"], case["id"]
        accepted = governance_pipeline.gateway_graph_receipt(root, state, stage, text)
        assert (accepted is not None) is case.get("gateway_advance", case["advance"]), case["id"]
        assert not state["completed"], case["id"]
        if accepted is not None:
            completed = accepted["completed"][stage["step_id"]]
            semantic = json.dumps(parsed, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
            assert completed["receipt_digest"] == sha256(semantic.encode("ascii")).hexdigest(), case["id"]
            if case["id"] in {"valid-unicode", "crlf"}:
                accepted_digests.add(completed["receipt_digest"])
    assert len(accepted_digests) == 1

    literal = "```yaml\nreceipt: " + json.dumps(base, ensure_ascii=False) + "\n```"
    completed_state = governance_pipeline.gateway_graph_receipt(root, state, stage, literal)
    assert completed_state is not None
    for encoded in [
        "```yaml\nreceipt: " + json.dumps(base, ensure_ascii=False, sort_keys=True) + "\n```",
        "```yaml\nreceipt: " + json.dumps(base, ensure_ascii=True) + "\n```",
        literal.replace("\n", "\r\n"),
    ]:
        assert encoded != literal
        assert governance_pipeline.gateway_graph_receipt(root, completed_state, stage, encoded) is completed_state
