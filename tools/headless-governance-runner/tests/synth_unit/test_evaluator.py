from __future__ import annotations

import hashlib
from pathlib import Path
from types import SimpleNamespace

import pytest

from governance_runner.synth.evaluator import avaliar_prompt_item, extrair_rota_observada
from governance_runner.synth.storage import SynthRepository
from governance_runner.synth.use_cases import SynthOrcamentoInvalidoError, executar_synth_eval


class ClienteAvaliacao:
    """Dublê offline da interface de avaliação usada pelo caso de uso."""

    def __init__(self, *respostas: object, erro: Exception | None = None) -> None:
        self.prompts: list[str] = []
        self._respostas = list(respostas)
        self._erro = erro

    def avaliar(self, prompt: str, *, modelo: str | None = None) -> object:
        self.prompts.append(prompt)
        if self._erro is not None:
            raise self._erro
        if len(self._respostas) > 1:
            return self._respostas.pop(0)
        if self._respostas:
            return self._respostas[0]
        raise AssertionError("O avaliador não deveria solicitar uma resposta")


def resposta(texto: str = "", *, rota: str | None = None) -> SimpleNamespace:
    calls = () if rota is None else ({"tool": "run_subagent", "arguments": {"agentName": rota}},)
    return SimpleNamespace(texto=texto, tool_calls=calls, premium_requests_consumidas=1)


def _executar(repo, cliente, router_md, **kwargs):  # type: ignore[no-untyped-def]
    return executar_synth_eval(
        repo=repo, cliente_factory=lambda: cliente, router_agent_path=router_md,
        repo_root=router_md.parent, **kwargs,
    )


@pytest.mark.parametrize("campo", ["agentName", "agent_name", "agent"])
def test_captura_tool_hook(campo: str) -> None:
    response = {"tool_calls": [{"tool": "run_subagent", "arguments": {campo: "@Bug-Triage"}}]}
    assert extrair_rota_observada(response) == ("bug-triage", "tool_hook")


@pytest.mark.parametrize("chave", ["Delegado", "Rota", "Agente Ativo"])
def test_captura_text_banner(chave: str) -> None:
    assert extrair_rota_observada(f"{chave}: @docs-engineer") == ("docs-engineer", "text_banner")


def test_hook_tem_precedencia_sobre_banner() -> None:
    assert extrair_rota_observada(resposta("Delegado: @a-b", rota="@c-d")) == ("c-d", "tool_hook")


@pytest.mark.parametrize("texto", ["", "sem rota alguma", "Delegado:"])
def test_unparseable_nunca_inventa_rota(texto: str) -> None:
    assert extrair_rota_observada(texto) == (None, None)


def test_evento_de_outra_tool_ignorado() -> None:
    assert extrair_rota_observada({"tool_calls": [{"tool": "read_file", "arguments": {"agentName": "x"}}]}) == (None, None)


@pytest.mark.parametrize(
    ("route", "expected", "verdict", "passed"),
    [
        ("a", "@a", "matched", True),
        ("a", "b", "mismatched", False),
        (None, "a", "unparseable", False),
    ],
)
def test_pontuacao_observada(route, expected, verdict, passed) -> None:
    result = avaliar_prompt_item(
        {"prompt_id": "p1", "text": "pedido", "expected_route": expected},
        cliente_sdk=ClienteAvaliacao(resposta(rota=route)),
    )
    assert (result.verdict, result.passed) == (verdict, passed)


def _preparar(repo: SynthRepository, semear, n: int = 3) -> None:  # type: ignore[no-untyped-def]
    rid = repo.criar_run(kind="generate", generator="template")
    for i in range(n):
        semear(repo, rid, f"pedido numero {i}")


def test_avaliacao_cega_e_sha_do_router(repo, semear, router_md) -> None:  # type: ignore[no-untyped-def]
    _preparar(repo, semear)
    cliente = ClienteAvaliacao(resposta(rota="developer"))
    rel = _executar(repo, cliente, router_md, max_premium_requests=10)
    assert rel.contadores["avaliados"] == len(cliente.prompts) == 3
    assert repo.obter_run(rel.run_id)["router_agent_sha256"] == hashlib.sha256(router_md.read_bytes()).hexdigest()
    for i in range(3):
        assert any(f"<user_request>\npedido numero {i}\n</user_request>" in prompt for prompt in cliente.prompts)
    for prompt in cliente.prompts:
        assert "zz-secret-route" not in prompt and "expected_route" not in prompt
        assert "Voce e o router." in prompt


def test_veredictos_e_route_source_persistidos(repo, semear, router_md) -> None:  # type: ignore[no-untyped-def]
    rid = repo.criar_run(kind="generate", generator="template")
    for text in ("a", "b", "c"):
        semear(repo, rid, text, rota="alvo")
    cliente = ClienteAvaliacao(resposta(rota="alvo"), resposta("Rota: @outro"), resposta("nada"))
    rel = _executar(repo, cliente, router_md, max_premium_requests=10, run_id="ev1")
    assert (rel.contadores["matched"], rel.contadores["unparseable"]) == (1, 1)
    assert {(r["route_source"], r["verdict"]) for r in repo.listar_avaliacoes(rel.run_id)} == {
        ("tool_hook", "matched"), ("text_banner", "mismatched"), (None, "unparseable"),
    }


def test_orcamento_estourado_encerra_sem_nova_invocacao(repo, semear, router_md) -> None:
    _preparar(repo, semear)
    cliente = ClienteAvaliacao(resposta(rota="x"))
    rel = _executar(repo, cliente, router_md, max_premium_requests=1)
    assert rel.motivo
    assert rel.contadores["avaliados"] == len(cliente.prompts) == 1
    assert rel.contadores["premium_requests_used"] == 1


def test_orcamento_zero_rejeita_antes_de_criar_cliente(repo, semear, router_md) -> None:
    _preparar(repo, semear)

    def fabrica():
        pytest.fail("a validação deve ocorrer antes de criar o cliente")

    with pytest.raises(SynthOrcamentoInvalidoError):
        executar_synth_eval(
            repo=repo, cliente_factory=fabrica, max_premium_requests=0, router_agent_path=router_md,
        )


def test_erro_do_cliente_nao_aborta_lote(repo, semear, router_md) -> None:
    _preparar(repo, semear, 2)
    cliente = ClienteAvaliacao(erro=RuntimeError("falha"))
    rel = _executar(repo, cliente, router_md, max_premium_requests=5, run_id="ev-err")
    assert rel.contadores["errors"] == rel.contadores["avaliados"] == 2
    assert {e["verdict"] for e in repo.listar_avaliacoes("ev-err")} == {"error"}


def test_avaliacao_retomavel_nao_reavalia(repo, semear, router_md) -> None:
    _preparar(repo, semear, 2)
    cliente = ClienteAvaliacao(resposta(rota="x"))
    for _ in range(2):
        _executar(repo, cliente, router_md, max_premium_requests=9, run_id="r")
    assert len(cliente.prompts) == 2
    assert len(repo.listar_avaliacoes("r")) == 2


def test_limit_respeitado(repo, semear, router_md) -> None:
    _preparar(repo, semear, 3)
    cliente = ClienteAvaliacao(resposta(rota="x"))
    rel = _executar(repo, cliente, router_md, max_premium_requests=9, limit=1)
    assert rel.contadores["avaliados"] == len(cliente.prompts) == 1
