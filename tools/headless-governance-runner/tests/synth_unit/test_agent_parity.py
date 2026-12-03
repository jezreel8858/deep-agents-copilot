"""
test_agent_parity — Paridade comportamental de agents (D4) via synth-agent-parity.
"""

from __future__ import annotations

import json
import subprocess
import threading
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import yaml

from governance_runner.cli import construir_parser, main
from governance_runner.synth.agent_parity import (
    CasoParidade,
    CasosParidadeInvalidosError,
    avaliar_lote_paridade,
    carregar_agent,
    carregar_casos_paridade,
    executar_synth_agent_parity,
    validar_casos_paridade,
)

ORIGEM_MD = "---\nname: origem\nmodel: Modelo Origem\n---\n# Origem\nRevise performance.\n"
DESTINO_MD = "---\nname: destino\nmodel: 'Modelo Destino'\n---\n# Destino\nRevisor com modos.\n"


class ClienteFalso:
    """Dublê do cliente SDK: responde por papel (baseline/treatment) e registra chamadas."""

    def __init__(self, base: str = "", treat: str = "", erro: Exception | None = None) -> None:
        self.base, self.treat, self.erro = base, treat, erro
        self.chamadas: list[dict[str, Any]] = []

    def avaliar_com_instrucoes(
        self, prompt: str, *, instrucoes: str | None = None, modelo: str | None = None,
        isolado: bool = False, max_chamadas_modelo: int | None = None,
    ) -> Any:
        self.chamadas.append({
            "prompt": prompt, "instrucoes": instrucoes or "", "modelo": modelo,
            "isolado": isolado, "max_chamadas_modelo": max_chamadas_modelo,
        })
        if self.erro is not None:
            raise self.erro
        texto = self.treat if prompt.startswith("[handoff]") else self.base
        return SimpleNamespace(texto=texto, premium_requests_consumidos=1)


def _workspace(tmp_path: Path, casos: list[dict[str, Any]], model_map: dict[str, str] | None = None) -> Path:
    agents = tmp_path / ".github" / "agents"
    agents.mkdir(parents=True)
    (agents / "origem.agent.md").write_text(ORIGEM_MD, encoding="utf-8")
    (agents / "destino.agent.md").write_text(DESTINO_MD, encoding="utf-8")
    sk = tmp_path / ".github" / "skills" / "perf"
    sk.mkdir(parents=True)
    (sk / "SKILL.md").write_text("---\nname: perf\n---\nRegra de performance.\n", encoding="utf-8")
    cases = tmp_path / "tests" / "evals" / "agent_parity_cases.yaml"
    cases.parent.mkdir(parents=True)
    cases.write_text(yaml.safe_dump({"model_map": model_map or {}, "cases": casos}, allow_unicode=True), encoding="utf-8")
    return tmp_path


def _caso(i: int, **extra: Any) -> dict[str, Any]:
    base = {
        "case_id": f"C{i}", "wave": 1, "source_agent": "origem", "target_agent": "destino",
        "target_mode": "performance", "prompt": f"Revise o diff {i}", "required_clauses": ["N+1"],
        "source_skills": ["perf"], "target_skills": ["perf"],
    }
    base.update(extra)
    return base


def _rodar(root: Path, cliente: ClienteFalso | None, **kw: Any) -> Any:
    return executar_synth_agent_parity(
        repo_root=root, cliente_factory=(lambda: cliente) if cliente else None, run_id="t", **kw
    )


# ------------------------------------------------------------ validação de casos


def test_deve_rejeitar_casos_invalidos_quando_ids_duplicados_e_referencias_inexistentes(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [])
    casos = (
        CasoParidade("X", 1, "origem", "fantasma", "p", ("a",)),
        CasoParidade("X", 1, "origem", "destino", "p", ("a",), target_skills=("nao-existe",)),
        CasoParidade("Y", 1, "origem", "origem", "p", ("a",)),
    )
    erros = validar_casos_paridade(casos, agents_dir=root / ".github" / "agents", skills_dir=root / ".github" / "skills")
    texto = " | ".join(erros)
    assert "case_id duplicado" in texto
    assert "target_agent inexistente 'fantasma'" in texto
    assert "skill inexistente 'nao-existe'" in texto
    assert "source_agent igual a target_agent" in texto


def test_deve_exigir_tres_casos_por_agent_quando_d4(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(1), _caso(2)])
    with pytest.raises(CasosParidadeInvalidosError, match="D4 exige ao menos 3"):
        _rodar(root, None)


def test_deve_aceitar_casos_validos_quando_tres_por_agent(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    casos, _ = carregar_casos_paridade(root / "tests" / "evals" / "agent_parity_cases.yaml")
    assert validar_casos_paridade(casos, agents_dir=root / ".github" / "agents", skills_dir=root / ".github" / "skills") == []


def test_deve_rejeitar_yaml_quando_campo_obrigatorio_ausente(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [{"case_id": "C1", "wave": 1}])
    with pytest.raises(CasosParidadeInvalidosError, match="campos obrigatórios"):
        carregar_casos_paridade(root / "tests" / "evals" / "agent_parity_cases.yaml")


# ------------------------------------------------------------ vereditos


@pytest.mark.parametrize(
    ("base", "treat", "esperado"),
    [
        ("Há N+1 no loop", "Há N+1 no loop", "PASS"),
        ("Há N+1 no loop", "Tudo certo", "FAIL"),
        ("Tudo certo", "Há N+1 no loop", "BASELINE_WEAK"),
    ],
)
def test_deve_classificar_veredito_quando_comparar_baseline_e_treatment(
    tmp_path: Path, base: str, treat: str, esperado: str
) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    rel, _, code = _rodar(root, ClienteFalso(base, treat), max_premium_requests=10)
    assert {r.verdict for r in rel.resultados} == {esperado}
    assert code == (0 if esperado == "PASS" else 1)
    assert rel.agentes_aptos == (("origem",) if esperado == "PASS" else ())


def test_deve_reprovar_quando_treatment_dispara_antipadrao(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i, forbidden_antipatterns=["sem problemas"]) for i in range(3)])
    rel, _, _ = _rodar(root, ClienteFalso("N+1", "N+1, mas sem problemas"), max_premium_requests=10)
    assert {r.verdict for r in rel.resultados} == {"FAIL"}


def test_deve_registrar_error_sem_inventar_resultado_quando_cliente_falha(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    rel, _, code = _rodar(root, ClienteFalso(erro=RuntimeError("rede")), max_premium_requests=10)
    assert {r.verdict for r in rel.resultados} == {"ERROR"}
    assert all(r.baseline_score is None and "rede" in (r.error or "") for r in rel.resultados)
    assert code == 1 and rel.agentes_aptos == ()


def test_deve_marcar_not_run_quando_sem_cliente_e_sem_fixtures(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    rel, _, code = _rodar(root, None)
    assert rel.mode == "dry-run" and rel.verdicts["NOT_RUN"] == 3 and code == 1


def test_deve_usar_fixtures_offline_quando_sem_cliente(tmp_path: Path) -> None:
    fx = {"baseline_response": "N+1", "treatment_response": "N+1"}
    root = _workspace(tmp_path, [_caso(i, fixtures=fx) for i in range(3)])
    rel, _, code = _rodar(root, None)
    assert rel.mode == "offline" and code == 0


# ------------------------------------------------------------ composição e modelos


def test_deve_injetar_corpo_skill_e_modo_quando_montar_sessoes(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    cliente = ClienteFalso("N+1", "N+1")
    _rodar(root, cliente, max_premium_requests=10)
    base, treat = cliente.chamadas[0], cliente.chamadas[1]
    assert not base["prompt"].startswith("[handoff]")
    assert treat["prompt"].startswith("[handoff]\nmodo: performance")
    assert "# Origem" in base["instrucoes"] and "model:" not in base["instrucoes"]
    assert "# Destino" in treat["instrucoes"] and '<active_skill name="perf">' in treat["instrucoes"]
    assert all(c["isolado"] is True and c["max_chamadas_modelo"] == 3 for c in cliente.chamadas)


def test_deve_resolver_modelo_por_model_map_e_override(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)], model_map={"Modelo Destino": "id-destino"})
    cliente = ClienteFalso("N+1", "N+1")
    rel, _, _ = _rodar(root, cliente, max_premium_requests=10)
    assert cliente.chamadas[0]["modelo"] is None and cliente.chamadas[1]["modelo"] == "id-destino"
    assert rel.resultados[0].baseline_model is None and rel.resultados[0].treatment_model == "id-destino"
    cliente2 = ClienteFalso("N+1", "N+1")
    _rodar(root, cliente2, max_premium_requests=10, modelo_override="forcado")
    assert {c["modelo"] for c in cliente2.chamadas} == {"forcado"}


def test_deve_limitar_casos_pelo_orcamento_quando_sdk(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    cliente = ClienteFalso("N+1", "N+1")
    rel, _, code = _rodar(root, cliente, max_premium_requests=4)
    assert len(cliente.chamadas) == 4
    assert [r.verdict for r in rel.resultados] == ["PASS", "PASS", "NOT_RUN"]
    assert rel.premium_requests_used == 4 and code == 1


# ------------------------------------------------------------ baseline por ref git


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def test_deve_carregar_agent_removido_quando_baseline_ref(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    _git(root, "init", "-q")
    _git(root, "-c", "user.email=t@t", "-c", "user.name=t", "add", "-A")
    _git(root, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "base")
    (root / ".github" / "agents" / "origem.agent.md").unlink()
    with pytest.raises(CasosParidadeInvalidosError, match="use baseline_ref"):
        _rodar(root, None)
    rel, _, _ = _rodar(root, ClienteFalso("N+1", "N+1"), baseline_ref="HEAD", max_premium_requests=10)
    assert rel.resultados[0].source_origin == "git:HEAD" and rel.agentes_aptos == ("origem",)


@pytest.mark.parametrize("ref", ["--output=/tmp/x", "HEAD;rm", "a b"])
def test_deve_rejeitar_ref_git_quando_formato_inseguro(tmp_path: Path, ref: str) -> None:
    root = _workspace(tmp_path, [])
    with pytest.raises(CasosParidadeInvalidosError, match="ref git inválido"):
        carregar_agent("origem", repo_root=root, ref=ref)


# ------------------------------------------------------------ exportação e CLI


def test_deve_exportar_json_e_md_quando_concluir(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    _, arquivos, _ = _rodar(root, ClienteFalso("N+1", "N+1"), max_premium_requests=10)
    nomes = sorted(p.name for p in arquivos)
    assert nomes == ["t.json", "t.md"]
    dados = json.loads((root / ".cache" / "agent_parity" / "t.json").read_text(encoding="utf-8"))
    assert dados["agentes_aptos"] == ["origem"] and dados["limitacoes"]
    assert "| C0 | origem -> destino (performance)" in (root / ".cache" / "agent_parity" / "t.md").read_text(encoding="utf-8")


def test_deve_bloquear_exportacao_quando_path_traversal(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    with pytest.raises(Exception, match="traversal"):
        _rodar(root, None, out_dir="../fora")


def test_deve_aceitar_flags_de_paridade_no_parser() -> None:
    args = construir_parser().parse_args([
        "--use-case", "synth-agent-parity", "--wave", "1", "--agents", "a,b", "--baseline-ref", "HEAD",
        "--case-ids", "C1,C2",
    ])
    assert args.wave == 1 and args.agents == "a,b" and args.baseline_ref == "HEAD" and args.case_ids == "C1,C2"


def test_deve_reexecutar_apenas_case_ids_quando_filtro_pontual(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    rel, _, _ = _rodar(root, None, case_ids=["C1"])
    assert [r.case_id for r in rel.resultados] == ["C1"]


def test_deve_rejeitar_case_id_inexistente_quando_filtro_pontual(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    with pytest.raises(CasosParidadeInvalidosError, match="case-ids inexistentes"):
        _rodar(root, None, case_ids=["C9"])


def test_deve_exigir_orcamento_quando_sdk_no_cli(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("COPILOT_SDK_TOKEN", "x")
    assert main(["--use-case", "synth-agent-parity", "--generator-mode", "sdk"]) == 2
    assert "max-premium-requests" in capsys.readouterr().err


def test_lote_vazio_nao_gera_aptos() -> None:
    rel = avaliar_lote_paridade((), carregar=lambda n, s: None, skills_dir=Path("."))  # type: ignore[arg-type,return-value]
    assert rel.total_cases == 0 and rel.agentes_aptos == ()


# ------------------------------------------------------------ isolamento da sessão SDK


def test_deve_isolar_sessao_de_ferramentas_mcp_e_instrucoes_quando_isolada() -> None:
    from governance_runner.runner.sdk_adapter import SDKRequest, _compor_prompt, _opcoes_sessao_isolada

    req = SDKRequest(
        prompt="p", ferramentas_permitidas=(), permission_handler=lambda *_: None,  # type: ignore[arg-type,return-value]
        system_prompt="corpo do agent", sessao_isolada=True,
    )
    opcoes = _opcoes_sessao_isolada(req, "/tmp/x")
    assert opcoes["available_tools"] == [] and opcoes["mcp_servers"] == {}
    assert opcoes["enable_config_discovery"] is False and opcoes["skip_custom_instructions"] is True
    assert opcoes["enable_skills"] is False and opcoes["working_directory"] == "/tmp/x"
    assert opcoes["system_message"] == {"mode": "replace", "content": "corpo do agent"}
    assert _compor_prompt(req) == "p"


def test_deve_falhar_fechado_quando_sdk_nao_suporta_opcao_obrigatoria() -> None:
    from governance_runner.runner.sdk_adapter import _filtrar_opcoes

    def create_session(*, model: str | None = None) -> None: ...

    assert _filtrar_opcoes(create_session, {"model": "m", "enable_skills": False}) == {"model": "m"}
    with pytest.raises(RuntimeError, match="available_tools"):
        _filtrar_opcoes(create_session, {"available_tools": []}, obrigatorias=("available_tools",))


def test_deve_reportar_progresso_por_caso_quando_callback(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    vistos: list[tuple[int, int, str]] = []
    _rodar(root, ClienteFalso("N+1", "N+1"), max_premium_requests=10,
           progresso=lambda i, n, r: vistos.append((i, n, r.verdict)))
    assert vistos == [(1, 3, "PASS"), (2, 3, "PASS"), (3, 3, "PASS")]


# ------------------------------------------------------------ paralelismo


class ClienteLento(ClienteFalso):
    """Dublê que mede quantas sessões rodam ao mesmo tempo."""

    def __init__(self, *a: Any, **kw: Any) -> None:
        super().__init__(*a, **kw)
        self._trava = threading.Lock()
        self.em_voo = 0
        self.pico = 0

    def avaliar_com_instrucoes(self, prompt: str, **kw: Any) -> Any:
        with self._trava:
            self.em_voo += 1
            self.pico = max(self.pico, self.em_voo)
        try:
            time.sleep(0.05)
            with self._trava:
                return super().avaliar_com_instrucoes(prompt, **kw)
        finally:
            with self._trava:
                self.em_voo -= 1


def test_deve_rodar_casos_e_sessoes_em_paralelo_preservando_ordem(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(4)])
    cliente = ClienteLento("N+1", "N+1")
    rel, _, code = _rodar(root, cliente, paralelismo=4)
    assert [r.case_id for r in rel.resultados] == ["C0", "C1", "C2", "C3"]
    assert all(r.verdict == "PASS" for r in rel.resultados) and code == 0
    assert len(cliente.chamadas) == 8 and cliente.pico > 2


def test_deve_respeitar_orcamento_quando_paralelo(tmp_path: Path) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(4)])
    cliente = ClienteLento("N+1", "N+1")
    rel, _, _ = _rodar(root, cliente, paralelismo=3, max_premium_requests=4)
    assert len(cliente.chamadas) == 4 and rel.premium_requests_used == 4
    assert sorted(r.verdict for r in rel.resultados) == ["NOT_RUN", "NOT_RUN", "PASS", "PASS"]


def test_deve_contabilizar_sessao_concluida_quando_a_outra_falha_em_paralelo(tmp_path: Path) -> None:
    class ClienteMeio(ClienteFalso):
        def avaliar_com_instrucoes(self, prompt: str, **kw: Any) -> Any:
            if prompt.startswith("[handoff]"):
                raise RuntimeError("falha treatment")
            return super().avaliar_com_instrucoes(prompt, **kw)

    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    rel, _, _ = _rodar(root, ClienteMeio("N+1", "N+1"), paralelismo=2)
    assert all(r.verdict == "ERROR" and r.premium_requests == 1 for r in rel.resultados)


@pytest.mark.parametrize("valor", [0, 9])
def test_deve_rejeitar_paralelismo_fora_do_intervalo(tmp_path: Path, valor: int) -> None:
    root = _workspace(tmp_path, [_caso(i) for i in range(3)])
    with pytest.raises(CasosParidadeInvalidosError, match="paralelismo"):
        _rodar(root, None, paralelismo=valor)
