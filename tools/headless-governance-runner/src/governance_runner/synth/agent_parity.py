"""
agent_parity — Paridade comportamental entre um agent original e seu destino consolidado.

Suporta o épico de consolidação do catálogo de agents (D4: 3–5 casos críticos por
agent removido, executados contra o original e contra destino+modo).

Reúso:
- ``SDKResponse``/``avaliar_com_instrucoes`` do ``runner.sdk_adapter`` (sessão sem
  ferramentas: o permission handler nega qualquer operação);
- ``pontuar_rubrica_skill`` do ``synth.evaluator`` (rubrica determinística);
- ``ensure_allowed_write_path`` do ``synth.diagnostic_exporter`` (guarda de escrita).

Cada sessão roda isolada (``isolado=True``): sem ferramentas, sem MCP do usuário, sem
instruções/skills/agents do repositório, em diretório temporário, com o corpo do agent
como system message nativa e teto de chamadas ao modelo por sessão (proteção de custo).

Limitações conhecidas (declaradas no relatório):
- a sessão não tem ferramentas: os casos precisam ser autocontidos;
- skills não são carregadas automaticamente — só as listadas no caso são injetadas;
- a rubrica mede presença de cláusulas, não a correção semântica completa.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Mapping, Protocol, Sequence

import yaml

from governance_runner.synth.diagnostic_exporter import ensure_allowed_write_path
from governance_runner.synth.evaluator import pontuar_rubrica_skill

__all__ = [
    "MIN_CASOS_POR_AGENT",
    "MAX_PARALELISMO",
    "VEREDITOS",
    "CasosParidadeInvalidosError",
    "ClienteAvaliacao",
    "CasoParidade",
    "AgentCarregado",
    "ResultadoCasoParidade",
    "RelatorioParidade",
    "carregar_casos_paridade",
    "validar_casos_paridade",
    "carregar_agent",
    "avaliar_caso_paridade",
    "avaliar_lote_paridade",
    "renderizar_relatorio_md",
    "exportar_relatorio_paridade",
    "executar_synth_agent_parity",
]

MIN_CASOS_POR_AGENT = 3
MAX_PARALELISMO = 8  # cada sessão sobe um processo copilot-runtime; acima disso o ganho cai e o risco de rate limit sobe
VEREDITOS: tuple[str, ...] = ("PASS", "FAIL", "BASELINE_WEAK", "ERROR", "NOT_RUN")
DEFAULT_CASES_REL_PATH = Path("tests") / "evals" / "agent_parity_cases.yaml"
DEFAULT_AGENTS_REL_DIR = Path(".github") / "agents"
DEFAULT_SKILLS_REL_DIR = Path(".github") / "skills"
DEFAULT_OUT_REL_DIR = Path(".cache") / "agent_parity"
_MAX_EXCERTO = 8000  # resposta quase completa: permite reanalisar a rubrica sem nova chamada
_REGEX_NOME = re.compile(r"^[a-z0-9][a-z0-9-]{0,99}$")
_REGEX_REF = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/\-]{0,199}$")
_CAMPOS_OBRIGATORIOS = ("case_id", "wave", "source_agent", "target_agent", "prompt", "required_clauses")


class CasosParidadeInvalidosError(ValueError):
    """Arquivo de casos inválido ou referência inexistente (exit code 2)."""

    exit_code = 2


MAX_CHAMADAS_MODELO_POR_SESSAO = 3


class ClienteAvaliacao(Protocol):
    def avaliar_com_instrucoes(
        self,
        prompt: str,
        *,
        instrucoes: str | None = None,
        modelo: str | None = None,
        isolado: bool = False,
        max_chamadas_modelo: int | None = None,
    ) -> Any: ...


@dataclass(frozen=True)
class CasoParidade:
    case_id: str
    wave: int
    source_agent: str
    target_agent: str
    prompt: str
    required_clauses: tuple[str, ...]
    forbidden_antipatterns: tuple[str, ...] = ()
    target_mode: str | None = None
    source_skills: tuple[str, ...] = ()
    target_skills: tuple[str, ...] = ()
    tolerance: float = 0.0
    min_score: float = 0.5
    fixtures: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class AgentCarregado:
    nome: str
    corpo: str
    modelo: str | None
    sha256: str
    origem: str


@dataclass(frozen=True)
class ResultadoCasoParidade:
    case_id: str
    wave: int
    source_agent: str
    target_agent: str
    target_mode: str | None
    verdict: str
    baseline_score: float | None = None
    treatment_score: float | None = None
    delta: float | None = None
    missing_baseline: tuple[str, ...] = ()
    missing_treatment: tuple[str, ...] = ()
    triggered_baseline: tuple[str, ...] = ()
    triggered_treatment: tuple[str, ...] = ()
    source_sha256: str | None = None
    target_sha256: str | None = None
    source_origin: str | None = None
    baseline_model: str | None = None
    treatment_model: str | None = None
    premium_requests: int = 0
    latency_ms: int = 0
    error: str | None = None
    baseline_excerpt: str = ""
    treatment_excerpt: str = ""


@dataclass(frozen=True)
class RelatorioParidade:
    mode: str
    baseline_ref: str | None
    total_cases: int
    verdicts: dict[str, int]
    agents: dict[str, dict[str, Any]]
    agentes_aptos: tuple[str, ...]
    premium_requests_used: int
    limitacoes: tuple[str, ...]
    resultados: tuple[ResultadoCasoParidade, ...]


# ---------------------------------------------------------------- casos


def _tupla_str(valor: Any) -> tuple[str, ...]:
    if valor is None:
        return ()
    if isinstance(valor, str):
        return (valor.strip(),) if valor.strip() else ()
    return tuple(str(v).strip() for v in valor if str(v).strip())


def _caso_de_dict(bruto: Mapping[str, Any], indice: int) -> CasoParidade:
    faltando = [c for c in _CAMPOS_OBRIGATORIOS if bruto.get(c) in (None, "", [])]
    if faltando:
        raise CasosParidadeInvalidosError(f"caso #{indice}: campos obrigatórios ausentes: {faltando}")
    fixtures = bruto.get("fixtures") or {}
    if not isinstance(fixtures, Mapping):
        raise CasosParidadeInvalidosError(f"caso #{indice}: 'fixtures' deve ser um mapa")
    try:
        wave = int(bruto["wave"])
        tolerance = float(bruto.get("tolerance", 0.0))
        min_score = float(bruto.get("min_score", 0.5))
    except (TypeError, ValueError) as exc:
        raise CasosParidadeInvalidosError(f"caso #{indice}: wave/tolerance/min_score inválidos") from exc
    modo = bruto.get("target_mode")
    return CasoParidade(
        case_id=str(bruto["case_id"]).strip(),
        wave=wave,
        source_agent=str(bruto["source_agent"]).strip(),
        target_agent=str(bruto["target_agent"]).strip(),
        prompt=str(bruto["prompt"]).strip(),
        required_clauses=_tupla_str(bruto.get("required_clauses")),
        forbidden_antipatterns=_tupla_str(bruto.get("forbidden_antipatterns")),
        target_mode=str(modo).strip() if modo else None,
        source_skills=_tupla_str(bruto.get("source_skills")),
        target_skills=_tupla_str(bruto.get("target_skills")),
        tolerance=tolerance,
        min_score=min_score,
        fixtures={str(k): str(v) for k, v in fixtures.items()},
    )


def carregar_casos_paridade(
    caminho: Path,
    *,
    wave: int | None = None,
    agents: Sequence[str] | None = None,
    case_ids: Sequence[str] | None = None,
) -> tuple[tuple[CasoParidade, ...], dict[str, str]]:
    """Lê o YAML de casos e devolve (casos filtrados, model_map)."""
    if not caminho.exists():
        raise CasosParidadeInvalidosError(f"arquivo de casos inexistente: {caminho}")
    raw = yaml.safe_load(caminho.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, Mapping) or not isinstance(raw.get("cases"), list):
        raise CasosParidadeInvalidosError("YAML de casos deve conter a lista 'cases'")
    model_map_raw = raw.get("model_map") or {}
    if not isinstance(model_map_raw, Mapping):
        raise CasosParidadeInvalidosError("'model_map' deve ser um mapa nome->id")
    model_map = {str(k): str(v) for k, v in model_map_raw.items() if v}
    casos = tuple(_caso_de_dict(c, i) for i, c in enumerate(raw["cases"]) if isinstance(c, Mapping))
    if wave is not None:
        casos = tuple(c for c in casos if c.wave == wave)
    if agents:
        alvo = {a.strip() for a in agents if a.strip()}
        casos = tuple(c for c in casos if c.source_agent in alvo)
    if case_ids:
        ids = {i.strip() for i in case_ids if i.strip()}
        casos = tuple(c for c in casos if c.case_id in ids)
    return casos, model_map


def validar_casos_paridade(
    casos: Sequence[CasoParidade],
    *,
    agents_dir: Path,
    skills_dir: Path,
    exigir_source_no_worktree: bool = True,
) -> list[str]:
    """Valida invariantes mecânicas dos casos. Lista vazia = válido."""
    erros: list[str] = []
    vistos: set[str] = set()
    por_agent: dict[str, int] = {}
    for c in casos:
        if c.case_id in vistos:
            erros.append(f"{c.case_id}: case_id duplicado")
        vistos.add(c.case_id)
        for papel, nome in (("source_agent", c.source_agent), ("target_agent", c.target_agent)):
            if not _REGEX_NOME.match(nome):
                erros.append(f"{c.case_id}: {papel} inválido '{nome}'")
        if c.source_agent == c.target_agent:
            erros.append(f"{c.case_id}: source_agent igual a target_agent")
        if not (agents_dir / f"{c.target_agent}.agent.md").exists():
            erros.append(f"{c.case_id}: target_agent inexistente '{c.target_agent}'")
        if exigir_source_no_worktree and not (agents_dir / f"{c.source_agent}.agent.md").exists():
            erros.append(f"{c.case_id}: source_agent inexistente '{c.source_agent}' (use baseline_ref)")
        for sk in (*c.source_skills, *c.target_skills):
            if not (skills_dir / sk / "SKILL.md").exists():
                erros.append(f"{c.case_id}: skill inexistente '{sk}'")
        if not c.required_clauses:
            erros.append(f"{c.case_id}: required_clauses vazio")
        if not 0.0 <= c.min_score <= 1.0 or c.tolerance < 0.0:
            erros.append(f"{c.case_id}: min_score/tolerance fora do intervalo")
        por_agent[c.source_agent] = por_agent.get(c.source_agent, 0) + 1
    for agent, qtd in sorted(por_agent.items()):
        if qtd < MIN_CASOS_POR_AGENT:
            erros.append(f"{agent}: {qtd} caso(s); D4 exige ao menos {MIN_CASOS_POR_AGENT}")
    return erros


# ---------------------------------------------------------------- agents


def _separar_frontmatter(texto: str) -> tuple[str, str]:
    if texto.startswith("---"):
        partes = re.split(r"^---\s*$", texto, maxsplit=2, flags=re.MULTILINE)
        if len(partes) == 3:
            return partes[1], partes[2].lstrip("\r\n")
    return "", texto


def carregar_agent(
    nome: str,
    *,
    repo_root: Path,
    ref: str | None = None,
    agents_rel_dir: Path = DEFAULT_AGENTS_REL_DIR,
) -> AgentCarregado:
    """Carrega o agent do worktree ou de um ref git (agents já removidos)."""
    if not _REGEX_NOME.match(nome):
        raise CasosParidadeInvalidosError(f"nome de agent inválido: {nome!r}")
    rel = (agents_rel_dir / f"{nome}.agent.md").as_posix()
    if ref:
        if not _REGEX_REF.match(ref):
            raise CasosParidadeInvalidosError(f"ref git inválido: {ref!r}")
        proc = subprocess.run(
            ["git", "--no-pager", "show", f"{ref}:{rel}"],
            cwd=repo_root, capture_output=True, check=False,
        )
        if proc.returncode != 0:
            raise CasosParidadeInvalidosError(f"agent '{nome}' ausente em {ref}")
        texto = proc.stdout.decode("utf-8", errors="replace")
        origem = f"git:{ref}"
    else:
        caminho = repo_root / rel
        if not caminho.exists():
            raise CasosParidadeInvalidosError(f"agent '{nome}' ausente no worktree")
        texto = caminho.read_text(encoding="utf-8", errors="replace")
        origem = "worktree"
    frontmatter, corpo = _separar_frontmatter(texto)
    m = re.search(r"^model:\s*(.+?)\s*$", frontmatter, flags=re.MULTILINE)
    modelo = m.group(1).strip().strip("'\"") if m else None
    return AgentCarregado(
        nome=nome,
        corpo=corpo.strip(),
        modelo=modelo or None,
        sha256=hashlib.sha256(texto.encode("utf-8")).hexdigest(),
        origem=origem,
    )


def _montar_instrucoes(agent: AgentCarregado, skills: Sequence[str], skills_dir: Path) -> str:
    blocos = [agent.corpo]
    for sk in skills:
        caminho = skills_dir / sk / "SKILL.md"
        if caminho.exists():
            conteudo = caminho.read_text(encoding="utf-8", errors="replace").strip()
            blocos.append(f'<active_skill name="{sk}">\n{conteudo}\n</active_skill>')
    return "\n\n".join(blocos)


def _prompt_treatment(caso: CasoParidade) -> str:
    if not caso.target_mode:
        return caso.prompt
    return f"[handoff]\nmodo: {caso.target_mode}\n\n{caso.prompt}"


def _resolver_modelo(
    agent: AgentCarregado, model_map: Mapping[str, str], override: str | None
) -> str | None:
    if override:
        return override
    if agent.modelo and agent.modelo in model_map:
        return model_map[agent.modelo]
    return None


# ---------------------------------------------------------------- avaliação


def _texto(resp: Any) -> str:
    return str(getattr(resp, "texto", None) or "")


def _custo(resp: Any) -> int:
    return int(getattr(resp, "premium_requests_consumidos", None) or 1)


def avaliar_caso_paridade(
    caso: CasoParidade,
    *,
    carregar: Callable[[str, bool], AgentCarregado],
    skills_dir: Path,
    cliente: ClienteAvaliacao | None,
    model_map: Mapping[str, str] | None = None,
    modelo_override: str | None = None,
    budget_callback: Callable[[int], None] | None = None,
    concorrente: bool = False,
) -> ResultadoCasoParidade:
    """Executa baseline (agent original) e treatment (destino+modo) e compara pela rubrica.

    ``carregar(nome, is_source)`` resolve o agent (source pode vir de um ref git).
    Sem cliente: usa ``fixtures`` do caso (offline) ou devolve NOT_RUN.
    ``concorrente=True`` roda baseline e treatment em paralelo (sessões independentes).
    """
    caso_id: dict[str, Any] = {
        "case_id": caso.case_id, "wave": caso.wave, "source_agent": caso.source_agent,
        "target_agent": caso.target_agent, "target_mode": caso.target_mode,
    }
    try:
        src = carregar(caso.source_agent, True)
        dst = carregar(caso.target_agent, False)
    except CasosParidadeInvalidosError as exc:
        return ResultadoCasoParidade(**caso_id, verdict="ERROR", error=str(exc))
    mm = model_map or {}
    m_base = _resolver_modelo(src, mm, modelo_override)
    m_treat = _resolver_modelo(dst, mm, modelo_override)
    ident: dict[str, Any] = {
        "source_sha256": src.sha256, "target_sha256": dst.sha256, "source_origin": src.origem,
        "baseline_model": m_base, "treatment_model": m_treat,
    }
    t0 = time.perf_counter()
    premium = 0
    try:
        if cliente is not None:
            cli = cliente

            def chamar_base() -> Any:
                return cli.avaliar_com_instrucoes(
                    caso.prompt, instrucoes=_montar_instrucoes(src, caso.source_skills, skills_dir), modelo=m_base,
                    isolado=True, max_chamadas_modelo=MAX_CHAMADAS_MODELO_POR_SESSAO,
                )

            def chamar_treat() -> Any:
                return cli.avaliar_com_instrucoes(
                    _prompt_treatment(caso),
                    instrucoes=_montar_instrucoes(dst, caso.target_skills, skills_dir), modelo=m_treat,
                    isolado=True, max_chamadas_modelo=MAX_CHAMADAS_MODELO_POR_SESSAO,
                )

            if concorrente:
                with ThreadPoolExecutor(max_workers=2, thread_name_prefix="paridade-sessao") as pool:
                    f_base, f_treat = pool.submit(chamar_base), pool.submit(chamar_treat)
                    respostas: list[Any] = []
                    falha: BaseException | None = None
                    for fut in (f_base, f_treat):
                        try:
                            respostas.append(fut.result())
                        except Exception as exc:  # noqa: BLE001 - contabiliza a outra sessão antes de propagar
                            respostas.append(None)
                            falha = falha or exc
                for r in respostas:
                    if r is not None:
                        premium += _custo(r)
                        if budget_callback is not None:
                            budget_callback(_custo(r))
                if falha is not None:
                    raise falha
                r_base, r_treat = respostas
            else:
                r_base = chamar_base()
                premium += _custo(r_base)
                if budget_callback is not None:
                    budget_callback(_custo(r_base))
                r_treat = chamar_treat()
                premium += _custo(r_treat)
                if budget_callback is not None:
                    budget_callback(_custo(r_treat))
            t_base, t_treat = _texto(r_base), _texto(r_treat)
        elif "baseline_response" in caso.fixtures and "treatment_response" in caso.fixtures:
            t_base, t_treat = caso.fixtures["baseline_response"], caso.fixtures["treatment_response"]
        else:
            return ResultadoCasoParidade(**caso_id, **ident, verdict="NOT_RUN")
    except Exception as exc:  # noqa: BLE001 - falha de ferramenta não é evidência sobre o agent
        return ResultadoCasoParidade(
            **caso_id, **ident, verdict="ERROR", premium_requests=premium,
            error=f"{exc.__class__.__name__}: {exc}"[:500],
        )
    lat = int((time.perf_counter() - t0) * 1000)
    s_base, miss_b, trig_b = pontuar_rubrica_skill(
        t_base, required_clauses=caso.required_clauses, forbidden_antipatterns=caso.forbidden_antipatterns,
    )
    s_treat, miss_t, trig_t = pontuar_rubrica_skill(
        t_treat, required_clauses=caso.required_clauses, forbidden_antipatterns=caso.forbidden_antipatterns,
    )
    if s_base < caso.min_score:
        verdict = "BASELINE_WEAK"
    elif trig_t or s_treat < caso.min_score or s_treat < s_base - caso.tolerance:
        verdict = "FAIL"
    else:
        verdict = "PASS"
    return ResultadoCasoParidade(
        **caso_id, **ident, verdict=verdict,
        baseline_score=s_base, treatment_score=s_treat, delta=round(s_treat - s_base, 4),
        missing_baseline=miss_b, missing_treatment=miss_t,
        triggered_baseline=trig_b, triggered_treatment=trig_t,
        premium_requests=premium, latency_ms=lat,
        baseline_excerpt=t_base[:_MAX_EXCERTO], treatment_excerpt=t_treat[:_MAX_EXCERTO],
    )


_LIMITACOES: tuple[str, ...] = (
    "sessão isolada sem ferramentas, MCP e instruções locais: casos precisam ser autocontidos",
    "premium requests contados por evento de uso do SDK; sessão abortada acima de 3 chamadas",
    "skills injetadas apenas quando listadas no caso",
    "rubrica determinística mede cláusulas, não correção semântica completa",
)


def avaliar_lote_paridade(
    casos: Sequence[CasoParidade],
    *,
    carregar: Callable[[str, bool], AgentCarregado],
    skills_dir: Path,
    cliente: ClienteAvaliacao | None = None,
    model_map: Mapping[str, str] | None = None,
    modelo_override: str | None = None,
    budget_callback: Callable[[int], None] | None = None,
    baseline_ref: str | None = None,
    max_casos_sdk: int | None = None,
    progresso: Callable[[int, int, ResultadoCasoParidade], None] | None = None,
    paralelismo: int = 1,
) -> RelatorioParidade:
    """Avalia o lote e agrega por agent removido. Apto = ao menos MIN casos e todos PASS.

    `max_casos_sdk` limita quantos casos usam o cliente (2 requests por caso);
    os excedentes ficam NOT_RUN em vez de estourar o orçamento.
    `paralelismo > 1` avalia vários casos ao mesmo tempo e, em cada caso, baseline e
    treatment em paralelo. O orçamento é serializado por lock; ao estourar, os casos
    ainda não iniciados ficam NOT_RUN (os já em voo terminam: excesso máximo limitado
    a `paralelismo * 2 * MAX_CHAMADAS_MODELO_POR_SESSAO`).
    """
    if not 1 <= paralelismo <= MAX_PARALELISMO:
        raise CasosParidadeInvalidosError(f"paralelismo deve estar entre 1 e {MAX_PARALELISMO}")
    trava = threading.Lock()
    parar = threading.Event()

    def consumir(qtd: int) -> None:
        if budget_callback is None:
            return
        with trava:
            try:
                budget_callback(qtd)
            except Exception:
                parar.set()
                raise

    concluidos = [0]

    def avaliar(i: int, c: CasoParidade) -> ResultadoCasoParidade:
        usa_sdk = (max_casos_sdk is None or i < max_casos_sdk) and not parar.is_set()
        r = avaliar_caso_paridade(
            c, carregar=carregar, skills_dir=skills_dir,
            cliente=cliente if usa_sdk else None,
            model_map=model_map, modelo_override=modelo_override,
            budget_callback=consumir if budget_callback is not None else None,
            concorrente=paralelismo > 1,
        )
        if progresso is not None:
            with trava:
                concluidos[0] += 1
                progresso(concluidos[0], len(casos), r)
        return r

    if paralelismo == 1:
        resultados = tuple(avaliar(i, c) for i, c in enumerate(casos))
    else:
        with ThreadPoolExecutor(max_workers=paralelismo, thread_name_prefix="paridade-caso") as pool:
            resultados = tuple(pool.map(lambda par: avaliar(*par), enumerate(casos)))
    verdicts = {v: 0 for v in VEREDITOS}
    agents: dict[str, dict[str, Any]] = {}
    for r in resultados:
        verdicts[r.verdict] = verdicts.get(r.verdict, 0) + 1
        a = agents.setdefault(r.source_agent, {"target": r.target_agent, "cases": 0, "pass": 0})
        a["cases"] += 1
        a["pass"] += int(r.verdict == "PASS")
    aptos = tuple(sorted(
        n for n, a in agents.items() if a["cases"] >= MIN_CASOS_POR_AGENT and a["pass"] == a["cases"]
    ))
    for n, a in agents.items():
        a["apto"] = n in aptos
    if cliente is not None:
        modo = "sdk"
    elif any(r.verdict != "NOT_RUN" for r in resultados):
        modo = "offline"
    else:
        modo = "dry-run"
    return RelatorioParidade(
        mode=modo,
        baseline_ref=baseline_ref,
        total_cases=len(resultados),
        verdicts=verdicts,
        agents=agents,
        agentes_aptos=aptos,
        premium_requests_used=sum(r.premium_requests for r in resultados),
        limitacoes=_LIMITACOES,
        resultados=resultados,
    )


# ---------------------------------------------------------------- relatório


def _fmt(v: float | None) -> str:
    return "—" if v is None else f"{v:.2f}"


def renderizar_relatorio_md(rel: RelatorioParidade) -> str:
    """Tabela pronta para colar no plano da onda."""
    linhas = [
        "# Relatório de paridade de agents (D4)",
        "",
        f"- Modo: {rel.mode} | baseline_ref: {rel.baseline_ref or 'worktree'} | casos: {rel.total_cases}"
        f" | premium requests: {rel.premium_requests_used}",
        "- Vereditos: " + ", ".join(f"{k}={v}" for k, v in rel.verdicts.items() if v),
        "- Agents aptos à remoção: " + (", ".join(rel.agentes_aptos) or "nenhum"),
        "",
        "| Caso | Origem -> Destino (modo) | Baseline | Treatment | Veredito | Modelos (base/treat) | Faltando (treat) |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rel.resultados:
        faltando = ", ".join(r.missing_treatment) or (r.error or "—")
        linhas.append(
            f"| {r.case_id} | {r.source_agent} -> {r.target_agent} ({r.target_mode or '—'})"
            f" | {_fmt(r.baseline_score)} | {_fmt(r.treatment_score)} | {r.verdict}"
            f" | {r.baseline_model or 'default'} / {r.treatment_model or 'default'} | {faltando} |"
        )
    linhas += ["", "## Limitações", ""] + [f"- {x}" for x in rel.limitacoes]
    return "\n".join(linhas) + "\n"


def exportar_relatorio_paridade(
    rel: RelatorioParidade, *, out_dir: Path, run_id: str, repo_root: Path, formato: str = "both",
) -> tuple[Path, ...]:
    """Grava JSON (formato yaml|both) e Markdown (md|both) sob a guarda de escrita do synth."""
    if not re.match(r"^[A-Za-z0-9._-]{1,128}$", run_id):
        raise CasosParidadeInvalidosError(f"run_id inválido: {run_id!r}")
    destino = ensure_allowed_write_path(out_dir, repo_root=repo_root, allow_root=True)
    destino.mkdir(parents=True, exist_ok=True)
    gerados: list[Path] = []
    if formato in ("yaml", "both"):
        p = ensure_allowed_write_path(destino / f"{run_id}.json", repo_root=repo_root, allow_root=True)
        p.write_text(json.dumps(asdict(rel), ensure_ascii=False, indent=2), encoding="utf-8")
        gerados.append(p)
    if formato in ("md", "both"):
        p = ensure_allowed_write_path(destino / f"{run_id}.md", repo_root=repo_root, allow_root=True)
        p.write_text(renderizar_relatorio_md(rel), encoding="utf-8")
        gerados.append(p)
    return tuple(gerados)


def executar_synth_agent_parity(
    *,
    repo_root: Path,
    cases_path: str | Path | None = None,
    wave: int | None = None,
    agents: Sequence[str] | None = None,
    case_ids: Sequence[str] | None = None,
    baseline_ref: str | None = None,
    cliente_factory: Callable[[], ClienteAvaliacao] | None = None,
    max_premium_requests: int | None = None,
    modelo_override: str | None = None,
    out_dir: str | Path | None = None,
    formato: str = "both",
    run_id: str | None = None,
    progresso: Callable[[int, int, ResultadoCasoParidade], None] | None = None,
    paralelismo: int = 1,
) -> tuple[RelatorioParidade, tuple[Path, ...], int]:
    """Orquestra carga, validação, avaliação e exportação. Retorna (relatório, arquivos, exit_code).

    exit_code: 0 = todos PASS; 1 = algum FAIL/BASELINE_WEAK/ERROR/NOT_RUN.
    Casos inválidos levantam ``CasosParidadeInvalidosError`` (exit code 2 no CLI).
    """
    from governance_runner.synth.use_cases import _BudgetAdapter  # import tardio evita ciclo

    c_path = Path(cases_path) if cases_path else repo_root / DEFAULT_CASES_REL_PATH
    if not c_path.is_absolute():
        c_path = repo_root / c_path
    # Valida o conjunto completo do agent (D4 >= 3 casos) antes do filtro pontual por case_id.
    casos, model_map = carregar_casos_paridade(c_path, wave=wave, agents=agents)
    if not casos:
        raise CasosParidadeInvalidosError("nenhum caso após filtros de wave/agents")
    agents_dir, skills_dir = repo_root / DEFAULT_AGENTS_REL_DIR, repo_root / DEFAULT_SKILLS_REL_DIR
    erros = validar_casos_paridade(
        casos, agents_dir=agents_dir, skills_dir=skills_dir, exigir_source_no_worktree=baseline_ref is None,
    )
    if erros:
        raise CasosParidadeInvalidosError("; ".join(erros))
    if case_ids:
        ids = {i.strip() for i in case_ids if i.strip()}
        desconhecidos = sorted(ids - {c.case_id for c in casos})
        if desconhecidos:
            raise CasosParidadeInvalidosError(f"case-ids inexistentes após filtros: {', '.join(desconhecidos)}")
        casos = tuple(c for c in casos if c.case_id in ids)

    cache: dict[tuple[str, bool], AgentCarregado] = {}

    def carregar(nome: str, is_source: bool) -> AgentCarregado:
        chave = (nome, is_source)
        if chave not in cache:
            cache[chave] = carregar_agent(nome, repo_root=repo_root, ref=baseline_ref if is_source else None)
        return cache[chave]

    cliente = cliente_factory() if cliente_factory is not None else None
    budget = (
        _BudgetAdapter(max_requests=int(max_premium_requests))
        if cliente is not None and max_premium_requests
        else None
    )
    rel = avaliar_lote_paridade(
        casos, carregar=carregar, skills_dir=skills_dir, cliente=cliente, model_map=model_map,
        modelo_override=modelo_override, budget_callback=budget.consumir if budget else None,
        baseline_ref=baseline_ref, max_casos_sdk=(budget.max_requests // 2) if budget else None,
        progresso=progresso, paralelismo=paralelismo,
    )
    rid = run_id or time.strftime("parity-%Y%m%d-%H%M%S")
    destino = Path(out_dir) if out_dir else DEFAULT_OUT_REL_DIR
    arquivos = exportar_relatorio_paridade(rel, out_dir=destino, run_id=rid, repo_root=repo_root, formato=formato)
    ok = rel.total_cases > 0 and rel.verdicts.get("PASS", 0) == rel.total_cases
    return rel, arquivos, 0 if ok else 1
