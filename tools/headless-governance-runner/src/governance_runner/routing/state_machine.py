"""
state_machine — State machine em código dos 9 workflows canônicos (R-050).

Contrato (BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md §6.2): dado o estado
atual da `Sessao` e um `Evento` de entrada, calcula o próximo estado
consultando exclusivamente a `TabelaTransicao` compilada por
`graph_loader`. Qualquer transição fora do conjunto permitido (pular
etapa, retroceder sem gate, agente errado) deve levantar
`TransicaoInvalidaError` — nunca falhar silenciosamente.

Guard clauses aplicados, nesta ordem (subtask 3 do
PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md):
    0. R-042 (anti sticky-session / deriva): um evento `DERIVA_DETECTADA`
       sempre reseta a sessão para `Fase.ROUTER`, incondicionalmente,
       independente da fase/etapa atual — avaliado primeiro porque
       sobrepõe qualquer outro guard clause.
    1. R-037 (agent-router first): fora da `Fase.ROUTER` nenhuma transição
       pode originar/trocar de workflow; dentro da `Fase.ROUTER` só uma
       `TipoEvento.DECISAO_ROTEAMENTO` válida (workflow real dentre os 9
       canônicos + agente da etapa 1 correspondente) é aceita.
    2. R-050 (workflows canônicos — sem pular etapa): a única etapa-alvo
       legal é `sessao.etapa` (permanência) ou `sessao.etapa + 1`
       (avanço sequencial); a `EtapaSpec` deve existir na tabela.
    3. Validação de agente permitido: `evento.agente_solicitado` deve
       constar em `EtapaSpec.agent_permitidos` da etapa-alvo.
    4. R-064 (checkpoint humano obrigatório): se a etapa-alvo exige
       aprovação e ela ainda não foi concedida (nem já registrada em
       `sessao.aprovacoes`), a transição é rejeitada.
    5. R-052 (conclusão de workflow): se a etapa-alvo é a última do
       workflow (`EtapaSpec.proxima is None`) e o evento é uma
       `TipoEvento.CONCLUSAO_WORKFLOW`, o novo estado reseta
       mandatoriamente para `Fase.ROUTER` — nunca persiste workflow
       preenchido em fase concluída.
"""

from __future__ import annotations

from dataclasses import asdict, replace
from hashlib import sha256
from uuid import uuid4

from governance_runner.routing.model import (
    EtapaSpec,
    Evento,
    Fase,
    GraphDispatch,
    Sessao,
    TabelaTransicao,
    TipoEvento,
    Workflow,
)

_AGENTE_ROUTER = "agent-router"


from .graph_policy import (DELTA_MODES, PROFILES, compile_for_root, graph_json, prepare_baselines,
                           receipt_matches_dispatch, stage_has_possible_effect, structural_observation, validate_step)


class TransicaoInvalidaError(Exception):
    """Erro de domínio: transição de estado ilegal segundo R-037/R-042/R-050/R-064.

    Levantada quando o evento solicita um avanço de etapa não contíguo,
    um agente fora de `agent_permitidos` da etapa alvo, uma transição
    que ignora um gate de aprovação humana obrigatório, ou uma tentativa
    de originar/trocar de workflow fora da `Fase.ROUTER`.
    """


def _resetar_para_router(aprovacoes: frozenset[str]) -> Sessao:
    """Constrói a `Sessao` de reset mandatório para o router (R-042/R-052)."""
    return Sessao(
        fase=Fase.ROUTER,
        workflow=None,
        etapa=0,
        agente_ativo=_AGENTE_ROUTER,
        aprovacoes=aprovacoes,
    )


def _validar_agente_permitido(
    evento: Evento, etapa_spec: EtapaSpec, *, workflow: Workflow, etapa_alvo: int
) -> str:
    """Guard clause 3: valida `evento.agente_solicitado` contra `agent_permitidos`."""
    agente_solicitado = evento.agente_solicitado
    if agente_solicitado is None or agente_solicitado not in etapa_spec.agent_permitidos:
        raise TransicaoInvalidaError(
            f"Agente solicitado '{agente_solicitado}' não está entre os agentes "
            f"permitidos da etapa {etapa_alvo} de '{workflow}': "
            f"{sorted(etapa_spec.agent_permitidos)}"
        )
    return agente_solicitado


def _validar_checkpoint_humano(
    evento: Evento, sessao: Sessao, etapa_spec: EtapaSpec, *, etapa_alvo: int
) -> frozenset[str]:
    """Guard clause 4 (R-064): valida o checkpoint humano obrigatório da etapa-alvo.

    `Sessao.aprovacoes` é tipado como `frozenset[str]` — identificadores de
    etapas já aprovadas são armazenados como string (`str(etapa_alvo)`).
    """
    etapa_id = str(etapa_alvo)
    if not etapa_spec.requer_aprovacao or etapa_id in sessao.aprovacoes:
        return sessao.aprovacoes

    if not evento.aprovacao_concedida:
        raise TransicaoInvalidaError(
            f"R-064: etapa {etapa_alvo} exige checkpoint humano — aguardando aprovação "
            "explícita antes de avançar (evento sem aprovacao_concedida=True)"
        )
    return sessao.aprovacoes | {etapa_id}


def _transicionar_a_partir_do_router(
    sessao: Sessao, evento: Evento, tabela: TabelaTransicao, *, projection_only: bool
) -> Sessao:
    """Guard clause 1 (R-037), ramo `Fase.ROUTER`: única origem legal de workflow."""
    if evento.tipo is not TipoEvento.DECISAO_ROTEAMENTO:
        raise TransicaoInvalidaError(
            "R-037: a partir da Fase.ROUTER só é aceita uma decisão de roteamento "
            f"explícita (TipoEvento.DECISAO_ROTEAMENTO) — evento recebido tem "
            f"tipo={evento.tipo!r}"
        )

    workflow_solicitado = evento.workflow_solicitado
    if workflow_solicitado is None:
        raise TransicaoInvalidaError(
            "R-037: decisão de roteamento deve indicar um workflow_solicitado "
            "válido dentre os 9 workflows canônicos"
        )

    etapa_alvo = 1
    etapa_spec = tabela.etapas.get((workflow_solicitado, etapa_alvo))
    if etapa_spec is None:
        raise TransicaoInvalidaError(
            f"R-037: workflow '{workflow_solicitado}' não possui etapa {etapa_alvo} "
            "na tabela de transição compilada (workflow desconhecido)"
        )

    dispatch = evento.graph_dispatch
    if evento.workflow_root is not None:
        if dispatch is not None:
            raise TransicaoInvalidaError("graph_dispatch_locked")
        profile, impacts = evento.execution_profile or "STRICT", evento.impacts or ()
        dispatch, _ = _compile_dispatch(evento.workflow_root, workflow_solicitado, profile, impacts, evento.structural,
                                        trace=evento.workflow_trace_id or uuid4().hex,
                                        requested_capability=evento.requested_capability,
                                        authorized_project=evento.authorized_project,
                                        verified_non_code_basis=evento.verified_non_code_basis)
    elif any(value is not None for value in (
        evento.structural, evento.execution_profile, evento.impacts, evento.requested_capability,
        evento.authorized_project, evento.verified_non_code_basis,
    )):
        raise TransicaoInvalidaError("graph_policy_unavailable")
    elif not projection_only:
        _validar_agente_permitido(evento, etapa_spec, workflow=workflow_solicitado, etapa_alvo=etapa_alvo)
        raise TransicaoInvalidaError("graph_policy_unavailable")
    if dispatch is not None and (dispatch.workflow != workflow_solicitado
                                 or not dispatch.pipeline.get("etapas")):
        raise TransicaoInvalidaError("graph_policy_unavailable")
    if dispatch is None:
        agente_ativo = _validar_agente_permitido(
            evento, etapa_spec, workflow=workflow_solicitado, etapa_alvo=etapa_alvo
        )
        aprovacoes = _validar_checkpoint_humano(evento, sessao, etapa_spec, etapa_alvo=etapa_alvo)
    else:
        agente_ativo = _compiled_agent(dispatch.pipeline["etapas"][0], evento.agente_solicitado)
        aprovacoes = sessao.aprovacoes
    return Sessao(
        fase=Fase.EM_WORKFLOW,
        workflow=workflow_solicitado,
        etapa=etapa_alvo,
        agente_ativo=agente_ativo,
        aprovacoes=aprovacoes,
        graph_dispatch=dispatch,
        agent_mode=(dispatch.pipeline["etapas"][0].get("agent_modes", {}).get("@" + agente_ativo.lstrip("@"))
                    if dispatch else etapa_spec.agent_mode),
    )


def _compiled_agent(stage, requested=None):
    options = {value.lstrip("@") for value in (stage["agent"], *stage.get("alternativas", []))}
    if requested is None:
        return stage["agent"].lstrip("@")
    if requested.lstrip("@") not in options:
        raise TransicaoInvalidaError("receipt_dispatch_mismatch")
    return requested.lstrip("@")


def _compile_dispatch(root, workflow, profile, impacts, scope, *, trace=None, authorized_project=None, **history):
    try:
        compiled = compile_for_root(root, workflow, profile, impacts, scope, workflow_trace_id=trace,
                                    authorized_project=authorized_project, **history)
    except PermissionError as error:
        raise TransicaoInvalidaError(str(error)) from error
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise TransicaoInvalidaError("graph_policy_unavailable") from error
    return GraphDispatch(root, workflow, compiled["pipeline"], compiled["normalized_scope"],
                         profile, impacts, trace, authorized_project), compiled


def _replan(sessao, evento):
    dispatch = sessao.graph_dispatch
    if dispatch is None or evento.graph_dispatch is not None or evento.graph_completion is not None or (
        evento.workflow_solicitado not in (None, dispatch.workflow)
        or evento.workflow_root not in (None, dispatch.root)
        or evento.workflow_trace_id not in (None, dispatch.trace)
    ):
        raise TransicaoInvalidaError("graph_dispatch_locked")
    if dispatch.authorized_project and evento.authorized_project not in (None, dispatch.authorized_project):
        raise TransicaoInvalidaError("structural_project_changed")
    profile = evento.execution_profile or dispatch.profile
    if profile not in PROFILES or sessao.graph_locked and PROFILES.index(profile) < PROFILES.index(dispatch.profile):
        raise TransicaoInvalidaError("graph_profile_locked")
    impacts = dispatch.impacts if evento.impacts is None else evento.impacts
    updated, compiled = _compile_dispatch(
        dispatch.root, dispatch.workflow, profile, impacts, evento.structural,
        trace=dispatch.trace, previous_scope=dispatch.scope, locked=sessao.graph_locked,
        locking=evento.aprovacao_concedida and not sessao.graph_locked,
        completed=dict(sessao.graph_completed), previous_pipeline=dispatch.pipeline,
        requested_capability=evento.requested_capability,
        authorized_project=dispatch.authorized_project or evento.authorized_project,
        verified_non_code_basis=evento.verified_non_code_basis,
    )
    progress = len(compiled["completed"])
    remaining = updated.pipeline["etapas"][progress:]
    locked = sessao.graph_locked or evento.aprovacao_concedida
    ready = None
    if locked and remaining and remaining[0].get("mutates"):
        try:
            prepare_baselines(dispatch.root, updated.pipeline, stage=remaining[0])
            ready = remaining[0]["step_id"]
        except PermissionError as error:
            raise TransicaoInvalidaError(str(error)) from error
    approvals = sessao.aprovacoes
    if evento.aprovacao_concedida and remaining and remaining[0]["gate"] == "human_explicit":
        approvals |= {remaining[0]["step_id"]}
    return replace(sessao, graph_dispatch=updated, graph_progress=progress, graph_locked=locked,
                   graph_ready_step=ready, aprovacoes=approvals,
                   etapa=progress + 1 if remaining else progress,
                   agente_ativo=_compiled_agent(remaining[0]) if remaining else sessao.agente_ativo,
                   agent_mode=remaining[0].get("agent_mode") if remaining else sessao.agent_mode,
                   graph_completed=tuple(compiled["completed"].items()),
                   graph_receipts=tuple((step_id, value["claim"]) for step_id, value in compiled["completed"].items()
                                        if value.get("claim")))


def _graph_progress(sessao: Sessao, evento: Evento):
    dispatch = sessao.graph_dispatch
    completion = evento.graph_completion
    if evento.graph_dispatch is not None:
        raise TransicaoInvalidaError("graph_dispatch_locked")
    if dispatch is None:
        if completion is not None:
            raise TransicaoInvalidaError("graph_policy_unavailable")
        return sessao.graph_progress, sessao.graph_receipts, sessao.graph_completed, sessao.graph_locked
    if dispatch.pipeline.get("graph_revalidation_required"):
        raise TransicaoInvalidaError("graph_revalidation_required")
    stages = dispatch.pipeline["etapas"]
    if completion is None and sessao.graph_progress == len(stages):
        return sessao.graph_progress, sessao.graph_receipts, sessao.graph_completed, sessao.graph_locked
    receipt_digest = None
    if completion is not None and 0 < completion.number <= len(stages):
        recorded = stages[completion.number - 1]
        identity = {"agent": completion.agent}
        for key in ("agent_mode_contract", "agent_mode", "step_id", "workflow_trace_id"):
            value = getattr(completion, key)
            if value is not None:
                identity[key] = value
        if not receipt_matches_dispatch(identity, recorded, dispatch.trace):
            raise TransicaoInvalidaError("receipt_mode_mismatch")
        if recorded.get("agent_mode_contract") is not None:
            if completion.handoff_seq != recorded["n"]:
                raise TransicaoInvalidaError("receipt_dispatch_mismatch")
            try:
                receipt_digest = sha256(graph_json(asdict(completion)).encode("ascii")).hexdigest()
            except (ValueError, TypeError) as exc:
                raise TransicaoInvalidaError("receipt_invalid") from exc
            prior = dict(sessao.graph_completed).get(recorded["step_id"])
            if prior is not None:
                if prior.get("receipt_digest") != receipt_digest:
                    raise TransicaoInvalidaError("receipt_replay_conflict")
                return sessao.graph_progress, sessao.graph_receipts, sessao.graph_completed, sessao.graph_locked
    if completion is None or not sessao.graph_progress < completion.number <= len(stages) or any(
        not item.get("condicao") or item.get("graph_requirement", {}).get("level") == "required"
        for item in stages[sessao.graph_progress:completion.number - 1]
    ):
        raise TransicaoInvalidaError("graph_step_out_of_order")
    stage = stages[completion.number - 1]
    try:
        possible_effect = stage_has_possible_effect(stage)
    except PermissionError as error:
        raise TransicaoInvalidaError(str(error)) from error
    if possible_effect and dispatch.profile == "FAST":
        raise TransicaoInvalidaError("fast_profile_recheck_required")
    if stage.get("mutates") and stage.get("migration_batch") and sessao.graph_ready_step != stage.get("step_id"):
        raise TransicaoInvalidaError("graph_batch_preflight_required")
    if stage["gate"] == "human_explicit":
        if not evento.aprovacao_concedida and stage.get("step_id") not in sessao.aprovacoes:
            raise TransicaoInvalidaError("graph_step_human_approval_required")
        if dispatch.trace and not sessao.graph_locked and any(
            item.get("graph_requirement", {}).get("mode") in DELTA_MODES
            and item["graph_requirement"].get("level") == "required" for item in stages
        ):
            raise TransicaoInvalidaError("graph_baseline_preflight_required")
    receipts = dict(sessao.graph_receipts)
    completed = dict(sessao.graph_completed)
    step_id = stage.get("step_id", str(completion.number))
    if "step_id" in stage:
        for omitted in stages[sessao.graph_progress:completion.number - 1]:
            completed[omitted["step_id"]] = {"skip": "condition_not_met"}
    result = validate_step(dispatch.root, dispatch.pipeline, receipts, completion.number,
                           completion.agent, completion.delta, completed=completed if "step_id" in stage else None,
                           handoff_seq=completion.handoff_seq)
    if result["reasonCode"] != "allowed":
        raise TransicaoInvalidaError(result["reasonCode"])
    if "claim" in result:
        receipts[step_id] = result["claim"]
    completed[step_id] = {"agent": completion.agent, "claim": result.get("claim"), "skip": result.get("skip"),
                          "inconclusive": result.get("inconclusive", False),
                          "inconclusive_evidence_ids": result.get("inconclusive_evidence_ids", []),
                          "graph_dependencies": result.get("graph_dependencies", {})}
    if receipt_digest is not None:
        completed[step_id].update(receipt_digest=receipt_digest, agent_mode=completion.agent_mode)
    return (completion.number, tuple(receipts.items()), tuple(completed.items()),
            sessao.graph_locked or stage["gate"] == "human_explicit")


def _advance_compiled(sessao, evento):
    stages = sessao.graph_dispatch.pipeline["etapas"]
    completion = evento.graph_completion
    if completion and 0 < completion.number <= len(stages):
        stage = stages[completion.number - 1]
        _compiled_agent(stage, evento.agente_solicitado)
        if evento.etapa_solicitada not in (None, completion.number):
            raise TransicaoInvalidaError("graph_step_out_of_order")
    progress, receipts, completed, locked = _graph_progress(sessao, evento)
    if completion is not None and completion.number <= sessao.graph_progress:
        return sessao
    aprovacoes = sessao.aprovacoes
    if locked and not sessao.graph_locked and completion:
        stage = stages[completion.number - 1]
        aprovacoes |= {stage.get("step_id", str(completion.number))}
    if evento.tipo is TipoEvento.CONCLUSAO_WORKFLOW:
        if progress != len(stages):
            raise TransicaoInvalidaError("graph_pipeline_incomplete")
        return _resetar_para_router(aprovacoes)
    remaining = stages[progress:]
    updated = replace(sessao, etapa=progress + 1 if remaining else progress,
                   agente_ativo=_compiled_agent(remaining[0]) if remaining else sessao.agente_ativo,
                   agent_mode=remaining[0].get("agent_mode") if remaining else sessao.agent_mode,
                   aprovacoes=aprovacoes, graph_progress=progress, graph_receipts=receipts,
                   graph_completed=completed, graph_locked=locked, graph_ready_step=None)


    if completion and completion.delta.get("structural_observation") is not None:
        try:
            scope = structural_observation(
                sessao.graph_dispatch.scope, completion.delta["structural_observation"], completion.agent,
                completed=dict(completed), graph_inputs=stage.get("graph_inputs", ()),
            )
        except (TypeError, ValueError) as error:
            raise TransicaoInvalidaError("structural_observation_invalid") from error
        except PermissionError as error:
            raise TransicaoInvalidaError(str(error)) from error
        return _replan(updated, Evento(origem=evento.origem, tipo=TipoEvento.REPLANEJAMENTO_ESTRUTURAL,
                                      structural=scope))
    return updated


def _transicionar_dentro_do_workflow(
    sessao: Sessao, evento: Evento, tabela: TabelaTransicao, *, projection_only: bool
) -> Sessao:
    """Guard clauses 1 (R-037, negativo) a 5 (R-052), fora da `Fase.ROUTER`."""
    workflow_solicitado = evento.workflow_solicitado
    if workflow_solicitado is not None and workflow_solicitado != sessao.workflow:
        raise TransicaoInvalidaError(
            "R-037: não é permitido originar ou trocar de workflow fora da "
            f"Fase.ROUTER (workflow ativo='{sessao.workflow}', "
            f"workflow_solicitado='{workflow_solicitado}')"
        )

    if sessao.workflow is None:
        raise TransicaoInvalidaError(
            "Sessão fora da Fase.ROUTER deve possuir um workflow ativo definido"
        )

    if sessao.graph_dispatch is not None:
        return _advance_compiled(sessao, evento)
    etapa_alvo = evento.etapa_solicitada if evento.etapa_solicitada is not None else sessao.etapa
    if etapa_alvo not in (sessao.etapa, sessao.etapa + 1):
        raise TransicaoInvalidaError(
            f"R-050: etapa solicitada {etapa_alvo} não é uma transição legal a partir "
            f"da etapa atual {sessao.etapa} do workflow '{sessao.workflow}' "
            f"(permitido: permanecer em {sessao.etapa} ou avançar para {sessao.etapa + 1})"
        )

    etapa_spec = tabela.etapas.get((sessao.workflow, etapa_alvo))
    if etapa_spec is None:
        raise TransicaoInvalidaError(
            f"R-050: etapa {etapa_alvo} inexistente para o workflow '{sessao.workflow}' "
            "na tabela de transição (workflow concluído ou etapa fora do grafo)"
        )

    agente_ativo = _validar_agente_permitido(
        evento, etapa_spec, workflow=sessao.workflow, etapa_alvo=etapa_alvo
    )
    aprovacoes = _validar_checkpoint_humano(evento, sessao, etapa_spec, etapa_alvo=etapa_alvo)

    if sessao.graph_dispatch is None and not projection_only:
        raise TransicaoInvalidaError("graph_policy_unavailable")
    progress, receipts, completed, locked = _graph_progress(sessao, evento)
    if etapa_spec.proxima is None and evento.tipo is TipoEvento.CONCLUSAO_WORKFLOW:
        if sessao.graph_dispatch and progress != len(sessao.graph_dispatch.pipeline["etapas"]):
            raise TransicaoInvalidaError("graph_pipeline_incomplete")
        # R-052: conclusão da última etapa reseta mandatoriamente para o router.
        return _resetar_para_router(aprovacoes)

    return Sessao(
        fase=Fase.EM_WORKFLOW,
        workflow=sessao.workflow,
        etapa=etapa_alvo,
        agente_ativo=agente_ativo,
        aprovacoes=aprovacoes,
        graph_dispatch=sessao.graph_dispatch,
        agent_mode=etapa_spec.agent_mode,
        graph_progress=progress,
        graph_receipts=receipts,
        graph_completed=completed,
        graph_locked=locked,
    )


def transicionar(
    sessao: Sessao, evento: Evento, tabela: TabelaTransicao, *, projection_only: bool = False
) -> Sessao:
    """Calcula a próxima `Sessao` a partir do evento, aplicando os guard clauses.

    Args:
        sessao: Estado imutável atual da sessão de governança.
        evento: Evento de entrada (turno do usuário) a ser processado.
        tabela: `TabelaTransicao` imutável compilada por `graph_loader`.
        projection_only: permite percorrer as fases canônicas para análise, sem despacho executável.

    Returns:
        Sessao: Novo estado imutável da sessão após a transição.

    Raises:
        TransicaoInvalidaError: Se a transição solicitada não constar no
            conjunto de transições permitidas para o workflow/etapa atual,
            se o evento tentar originar um workflow fora da `Fase.ROUTER`,
            se o agente solicitado não for permitido na etapa-alvo, ou se
            um checkpoint humano obrigatório (R-064) não tiver sido
            satisfeito.
    """
    # Guard clause 0 (R-042): deriva de intenção sempre reseta para o router,
    # independentemente da fase/etapa atual — avaliado antes de qualquer
    # outro guard clause por design (nenhuma outra regra pode suprimi-lo).
    if evento.tipo is TipoEvento.DERIVA_DETECTADA:
        return _resetar_para_router(sessao.aprovacoes)

    if evento.tipo is TipoEvento.REPLANEJAMENTO_ESTRUTURAL:
        return _replan(sessao, evento)

    if sessao.fase is Fase.ROUTER:
        return _transicionar_a_partir_do_router(sessao, evento, tabela, projection_only=projection_only)

    return _transicionar_dentro_do_workflow(sessao, evento, tabela, projection_only=projection_only)
