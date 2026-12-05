---
title: Governance Receipt — Deterministic Execution Governance
status: APPROVED
approved: true
approved_by: mantenedor
approved_at: '2026-12-05'
author: '@codex'
plan_type: governance
tier: full
created_at: '2026-12-04'
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
session_id: sess-governance-receipt-epic
workflow_trace_id: wf-20261204-232842-receipt-epic
parent_plan_ref: 'N/A — plano raiz'
related-planning-doc: 'N/A — plano raiz'
baseline_commit: 2242404c0a89bc92a1d7041758f2a7731f78db5a
review_verdict: PENDING
review_tier1: PENDING
review_rounds: 0
reviewer: null
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: '@codex'
allowed_files:
  - docs/plans/governance/20261204-232842-governance-maintenance-deterministic-execution-governance.md
  - docs/plans/implementation/20261204-232842-governance-maintenance-governance-receipt-onda-1.md
---

# Governance Receipt — plano macro reconciliado com o PR #114

## Escopo, baseline e linhagem

Baseline original do discovery: `16ae39bafa96ea96b9707ed7dda66d3bab1926da`. Baseline de execução do planejamento reconciliado: `2242404c0a89bc92a1d7041758f2a7731f78db5a`, merge do [PR #114](https://github.com/jezreel8858/deep-agents-copilot/pull/114) em develop. Este documento preserva as seis ondas e os 24 findings originais. O teto do Agent Root é 4.096 B, com aviso de 3.840 B; a decisão GR-02 está fora do escopo. O kernel compartilhado, a fachada MCP, os 15 agentes, os dez workflows e os gates de host permanecem as fronteiras.

O [plano do PR #114](../implementation/20261205-002120-governance-maintenance-governance-receipt-onda-unica.md), o [runbook](../../architecture/governance-receipt-runbook.md), a [ADR](../../architecture/governance-receipt-runtime-adr.md) e a [campanha de benchmark](../../architecture/governance-receipt-baseline.md) documentam as entregas e os limites da Onda Única. Usar como evidência de implementação, não como aprovação deste plano ou prova de paridade nativa. O [Routing Quality Gate do merge](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47486207823) e o [CI de Subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47486207813) passaram em Windows e Linux. O discovery executou oito regressões focadas e reproduções stdio na árvore do merge; os resultados abaixo distinguem prova existente de trabalho a fazer. Os [PRs #102](https://github.com/jezreel8858/deep-agents-copilot/pull/102) e [#103](https://github.com/jezreel8858/deep-agents-copilot/pull/103) permanecem fontes de isolamento de sequência e conformidade de recibos.

## Matriz de GR-01 a GR-24

Os testes nomeados são evidência existente, salvo quando rotulados como residual. PARTIALLY_RESOLVED indica avanço concreto com lacunas em contratos, caminhos ou hosts. HOST_LIMITATION pode constar como limite da evidência sem encerrar um finding com residual tratável. Abreviações a seguir: MCP = `tools/hooks/receipt_mcp.js`; Hook = `tools/hooks/validate_step_receipt.js`; GP = `tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py`; EP = `tools/headless-governance-runner/src/governance_runner/execution_profile.py`; Gateway = `deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py`; Store = `deploy/local-chat-gateway/src/local_chat_gateway/session_store.py`. Testes MCP citados ficam em `tests/operational_flow/test_stop_hook_receipt_validator.py`, salvo indicação.

| Finding | Estado | Evidência atual | Fechamento residual |
| --- | --- | --- | --- |
| GR-01 | RESOLVED | MCP `formatReceiptYamlTemplate`; `test_mcp_roundtrip_receipt_yaml_e_dicas_de_formato` vigente, teste local e CI do merge nas duas plataformas. | Reexecutar em cada mudança de contrato; ampliar o round-trip na Onda 1 sem perder a regressão. |
| GR-02 | NOT_APPLICABLE | Decisão do mantenedor. `test_s7_corpo_do_agent_root_dentro_do_limite` verifica o teto aprovado. | Excluído; preservar aviso e teto. |
| GR-03 | PARTIALLY_RESOLVED | GP `compile_pipeline` projeta gate e MCP `prepareLifecycleStep` aplica o preflight vigente; `test_fast_mutative_profile_is_rechecked_before_initial_reservation` cobre reconferência. | O2: separar gates, autorização de efeito, lock, aprovação autenticada e retenção. Gate de host continua no host. |
| GR-04 | PARTIALLY_RESOLVED | MCP `completeLifecycleStep` distingue invalidez, suspensão, falha read-only e conclusão no v1. Testes `test_lifecycle_restart_holds_blocked_attempt_until_reconciled` e `test_lifecycle_failed_readonly_attempt_can_retry_but_historical_replay_never_dispatches`. | O3: integrar outcomes tipados e regras de avanço à máquina existente, incluindo legado e adapters. |
| GR-05 | PARTIALLY_RESOLVED | MCP `buildReceiptTemplate`, `preparedDispatch` e `readDispatchProjection` produzem molde. `test_initial_handoff_and_complete_omit_intermediate_preparation` cobre preparação inicial e seguinte. Stdio confirma defaults fixos nos dois caminhos. | O1: gerador comum dependente da etapa/destinatário em todos os pontos, valores aplicáveis e placeholders; sem molde em replay. |
| GR-06 | PARTIALLY_RESOLVED | Gateway `gateway_graph_receipt`/`gateway_graph_approve` mantêm `candidate_plan_ref`; `tools/plan_lineage_query/preflight.py` valida plano. Provas em `test_gateway_graph_dispatch_uses_canonical_next_stage_and_checks_receipt` e `test_plan_lineage_query_cli.py`. | O2: vínculo autoritativo de materialização, revisão, aprovação, projeto e execução entre adapters. |
| GR-07 | PARTIALLY_RESOLVED | Hook `validateReceiptPayload` e GP `validate_step`. `test_stop_receipt_conformance_matches_canonical_cases` e `test_approved_dependency_manifest_and_lockfile_changes_remain_on_disk` cobrem allowlist e efeito adicional. | O2: paridade de território, observação de efeitos, paths e autoridade por host. |
| GR-08 | PENDING | GP `compile_pipeline` e `pipeline-templates.json` ainda projetam `mutates`; materialização com `materialized_plan` em Bug Fix aparece sem mutação. `test_mcp_devolve_pipeline_do_molde_filtrado_pelo_perfil` cobre forma atual, não tipagem de efeitos. | O2: distinguir leitura, escrita de plano, intervenção de código e demais efeitos sem alterar gates por inferência. |
| GR-09 | PARTIALLY_RESOLVED | MCP `completeLifecycleStep` exige trace v1, tentativa e revisão; `test_lifecycle_negotiation` cobre negociação. Reprodução: `checkStepReceipt` legado retornou `canAdvance: true` para avaliação consultiva sem etapa. | O1: guarda comum, testes negativos nos dois protocolos, manter `validate_advisory_receipt`. |
| GR-10 | PARTIALLY_RESOLVED | MCP `reserveLifecycleStep`, `completeLifecycleStep` e Store `consume_write_revision`; testes `test_lifecycle_drift_replan_preserves_completed_steps_and_uses_cas` e `test_write_revision_is_single_use_bound_to_project_and_checkpoint`. | O4: vínculo da tentativa ao destinatário é tratado na O1; validar autoridade e efeitos nos hosts capazes. MCP não observa execução nativa única. |
| GR-11 | PARTIALLY_RESOLVED | GP `validate_output_contract` e templates de materialização; `test_mcp_graph_policy_enforces_receipt_and_prerequisite` cobre pré-condições, sem provar todos os contratos de capability. | O3: auditar os quinze agentes e ampliar só contratos proporcionais com consumidores e testes. |
| GR-12 | PARTIALLY_RESOLVED | EP `assess_execution` e MCP `needsFastRecheck`; `test_fast_mutative_profile_is_rechecked_before_initial_reservation` comprova guarda v1. Stdio legado retornou FAST/LOW em pipelines com etapas mutativas. | O4: alinhar risco aos efeitos compilados e validar contradições e exceções por host. |
| GR-13 | PENDING | EP `reassess_execution`; MCP `assess` descarta assessment temporariamente indisponível ao selecionar a comparação anterior. `test_mcp_avalia_perfil_pela_politica_e_respeita_lock` cobre lock normal. Reprodução pós-merge: HIGH → UNKNOWN → LOW com lock no legado. | O4: preservar o piso confirmado durante falha e recuperação; cobrir ambos os caminhos. |
| GR-14 | PARTIALLY_RESOLVED | Root, Router, `perfis-execucao-ide.md` e MCP `preparedDispatch` já separam v1 e legado. `test_initial_handoff_and_complete_omit_intermediate_preparation` cobre ausência da consulta redundante. | O1: formalizar bootstrap, seleção, diagnóstico, reentrada F11, conclusão, replay e replanejamento sem repetir efeitos. |
| GR-15 | PARTIALLY_RESOLVED | MCP `checkStepReceipt`/`completeLifecycleStep`; `test_lifecycle_restart_holds_blocked_attempt_until_reconciled` cobre suspensão. Stdio com etapa registrada: `pre_condicao_plano` retorna `receipt_invalid`; `failed` com diagnóstico livre continua válido sem avançar. | O1: motivo estruturado contextual, proveniência, compatibilidade F12 e transições v1 já existentes. |
| GR-16 | PENDING | Hook `parseSimpleYaml`/`extractReceiptFromText` e Gateway `gateway_graph_receipt` com loader de chaves únicas. `test_mcp_roundtrip_receipt_yaml_e_dicas_de_formato` e `test_shared_receipt_conformance_matches_canonical_cases` cobrem subconjuntos. | O6: corpus diferencial de parsing cobrindo escapes, tipos, duplicatas, Unicode, CRLF e limites; não refatorar parser na O1. |
| GR-17 | PARTIALLY_RESOLVED | MCP `preparedDispatch`/`readDispatchProjection`, `dispatch-envelope-schema.yaml` e `test_lifecycle_restart_preserves_completion_without_stale_next_dispatch`. | O4: matriz de recuperação sob mudança de política, binding, host e revisão; resultado histórico não devolve reserva. |
| GR-18 | PARTIALLY_RESOLVED | GP `replan_graph_history` e MCP `completeLifecycleStep`; `test_lifecycle_drift_replan_preserves_completed_steps_and_uses_cas`. | O3: invalidação dependente de contrato, artefato, plano, contexto, escopo e revisão quando mudarem. |
| GR-19 | PARTIALLY_RESOLVED | MCP `readDispatchProjection` emite ausência de etapa; `completeLifecycleStep` registra fim no v1. `test_lifecycle_capacity_preserves_active_state_and_expired_trace_stays_closed` cobre fechamento/expiração persistidos. | O3: distinguir terminal bem-sucedido, ressalvas, falha, bloqueio e estado incerto. |
| GR-20 | PARTIALLY_RESOLVED | MCP `loadWorkflowState`/`lifecycleDatabase`; testes `test_lifecycle_capacity_preserves_active_state_and_expired_trace_stays_closed`, `test_lifecycle_rejects_write_above_per_trace_budget` e `test_lifecycle_rollback_compatible_snapshot_retains_cas_and_completed_history`. | O5: carga sustentada, crash físico, retenção e recuperação nos filesystems e hosts aplicáveis. Legado e v1 têm fronteiras distintas. |
| GR-21 | PARTIALLY_RESOLVED | MCP `readRuntimeFingerprint` inclui resolvedor e `completeLifecycleStep` falha em divergência. `test_lifecycle_state_corruption_blocks_dispatch` cobre estado inválido, não alteração de cada dependência. | O5: inventariar parsers, schemas, política e dependências transitivas; provar invalidação seletiva e recuperação segura de traces ativos. |
| GR-22 | PARTIALLY_RESOLVED | `stack_context.py:_dependency_manifest`, dados técnicos em MCP `completeLifecycleStep` e submissão de skills no `runner/sdk_adapter.py`. `test_mcp_requires_prepared_technical_context_for_the_bound_dispatch` cobre fases. | O5: eventos do ciclo completo, distinguir declaração, submissão ao SDK e consumo; telemetria real por host. |
| GR-23 | PARTIALLY_RESOLVED | `tools/benchmarks/governance_receipt.py:benchmark_lifecycle`/`benchmark_legacy_transitions`; `test_runtime_bundles_initial_lifecycle_assessment` e campanha publicada. | O6: completar regimes, budgets e caudas. P99 frio excedeu o budget com probe, desvio não reproduzido sem probe e em ordem invertida. Sem cutover. |
| GR-24 | PENDING | GP `assess_dispatch_request` e `test_runtime_bundles_initial_lifecycle_assessment` provam consolidação de subprocessos. Essa evidência de desempenho não demonstra redução do acoplamento ou modularização do finding original. | O6: medir fronteiras e acoplamento e provar simplificação antes de modularizar. Manter kernel, harness e decisão de worker conforme a ADR. |

## Matriz de sobreposição com o PR #114

| Componente do PR | Reúso obrigatório | Limite ou trabalho remanescente |
| --- | --- | --- |
| Schema de envelope, `lifecycle_version`, `pipeline_revision`, `state_revision` e `policy_revision` | Conservar negociação explícita e versões. `dispatch_id` e `step_attempt_id` permanecem no contrato vigente. | A seleção precisa se refletir na tentativa existente; sem trocar identidade durante leitura ou introduzir nova autoridade de execução. |
| `prepare_first`, `prepare_step` e preparação após conclusão | Consumir a tentativa original quando devolvida; reutilizar a mesma projeção e compilação. | Etapa de alternativa ambígua fica candidata sem reserva até seleção válida. Revisar os seis pontos de molde na O1. |
| `reconcile_step`, CAS, SQLite, histórico, replay e suspensão | Preservar em v1 e testar no fluxo existente; replay é somente histórico. Legado continua sem dependência de SQLite. | O1 integra recibos; O3 integra outcomes; O4 prova autoridade e recuperação por host; O5 cobre durabilidade e retenção residual. |
| `stack_context.py`, manifestos/cache e `sdk_adapter.py` | Reusar digest e histórico por tentativa e fase. Diferenciar entrega ao SDK de consumo. | O1 cobre reentrada F11; O2 prova território; O5 trata observabilidade. |
| Store do Gateway e revisão de escrita | Reutilizar guarda contra trace/dispatch obsoletos e invalidação no encerramento. | Gateway mantém autoridade de sessão própria. O2/O4 verificam aprovação e efeito por host; sem migrar store na O1. |
| Benchmark, ADR e runbook | Manter opção B e harness único. Usar campanhas e testes da baseline como referência comparativa. | Completar regimes e budgets na O6. Worker persistente condicionado a evidência quantitativa e autorização de cutover em separado. |

## Ondas, fronteiras e dependências

| Onda | Dependências e critério de saída |
| --- | --- |
| 1 · GR-05, 09, 14, 15; GR-01 | [Plano da Onda 1](../implementation/20261204-232842-governance-maintenance-governance-receipt-onda-1.md). Corrigir contrato residual em legado e v1, mantendo reserva, preflight, estados e replay do PR #114. |
| 2 · GR-03, 06, 07, 08 | Depende do contrato da O1. Reconciliar aprovação humana, plano, território e tipos de efeito. Lock de risco ou de escopo não é aprovação autenticada; não promover declaração a evidência física. |
| 3 · GR-04, 11, 18, 19 | Depende de O1 e das distinções de efeito/gate da O2. Acrescentar outcomes à máquina existente e testar invalidação e terminal; não criar máquina paralela. |
| 4 · GR-12, 13, 17, 10 | Depende de O1–O3 para decisões aplicáveis. Reusar identidade, CAS, reserva e histórico. Limitar à recuperação, autoridade dos hosts, contradição de risco e piso confirmado. |
| 5 · GR-20, 21, 22 | Usar contratos estabilizados e autoridade da O4. Reusar SQLite, retenção, limites, cache e manifestos. Foco em durabilidade, fingerprint e observabilidade residual. |
| 6 · GR-16, 23, 24 | Corpus diferencial pode ser desenhado em paralelo após O1; aceite e medições finais dependem do runtime estabilizado em O2–O5. Manter B; worker apenas se os critérios quantitativos da ADR forem atingidos. |

Auditar a semântica dos dez workflows (Bug Fix, Feature Development, Refactoring, Technical Analysis, Governance Maintenance, Dependency Vulnerability Remediation, Framework Migration, Release Readiness, Prompt Synthesis e UI Layout) e dos quinze agentes mapeando norma, grafo, template, perfil, capability, efeito, gate, contrato, outcome, progressão e terminal. No Bug Fix, preservar a distinção entre etapas estruturais e contingência read-only, RCA, planejamento/revisão, RED, correção, GREEN, mini mutation-check, delta, rollback e conformidade. Cada onda tem escopo, microtarefas, rollback, evidência, revisão e gate próprios. Manter PR incremental e fechamento com matriz de GR, commit/PR, teste, host e residual.

## Riscos e autoridade por host

| Host | Prova disponível | Limite residual |
| --- | --- | --- |
| IntelliJ IDEA | Configuração `.config/idea_mcp.json` e bundle stdio. | HOST_LIMITATION: comprovar ao vivo delegação, hooks disponíveis, gates, efeito e recepção de contexto. SQLite depende do Node do servidor. |
| VS Code | Configuração `.config/vscode_mcp.json` e bundle stdio. | HOST_LIMITATION: comprovar ao vivo ferramentas, contexto, efeito e retry. Stdio não demonstra execução única. |
| Headless Governance Runner | GP, EP, `stack_context.py` e `sdk_adapter.py`; testes no CI do merge. | Validação de submissão ao SDK não atesta consumo; verificar efeitos e autoridade de integração em cada adapter. |
| Local Chat Gateway | Sessão própria, revisão de escrita, plano candidato, retomada Graph-First; CI do merge. | Continua sem autoridade delegada do store MCP; verificar aprovação, autorização de efeitos e transições da API em integração real. |

## Compatibilidade e reversão

Manter legado e opt-in explícito; nenhum cutover automático. Mudança em `receipt_mcp.js` e eventualmente em GP altera o runtime fingerprint. Para revisão incompatível, suspender adesão de novos traces v1, inventariar tentativas ativas e suspensas e drenar no binário/política que honrem a revisão. Reconciliar efeito incerto pelo fluxo do runbook com confirmação externa quando aplicável. Preservar SQLite, marcadores de versão, histórico, CAS e identidade, com snapshot consistente e conferência da última revisão confirmada. Restaurar binário e bundle juntos quando compatíveis. Se a correspondência e a segurança da retomada não puderem ser provadas, bloquear a progressão e documentar procedimento por host; não apagar banco, contornar fingerprint nem converter trace v1 em legado. A autorização de cutover depende da ADR, budgets e homologação.

## Critérios consolidados de encerramento (M02)

1. **Implementação por onda.** As seis ondas têm escopo tratado e evidência vinculada ao respectivo commit/PR, CI e rollback. Pendência em qualquer onda fica explícita no relatório.
2. **Resolução mecânica dos findings.** Cada GR aplicável tem estado, teste, caminho e host coberto. Um caso só recebe RESOLVED quando há prova da garantia exigida onde se aplica. A contagem de PRs mesclados ou o CI verde não substituem essa prova.
3. **Homologação por host.** Registrar host, versão, cenário, observação e resultado. Rodar as provas de IntelliJ e VS Code no host real, além dos testes do Headless Runner e do Gateway. Stdio e bundle comprovam a sua própria fronteira.
4. **Limitações residuais.** Documentar as limitações aceitas, autoridade ausente, impacto, escopo e confirmação explícita do mantenedor. Preservar HOST_LIMITATION ou estado parcial onde for o caso; limitações sem disposição não são fechamento.
5. **Decisão de cutover.** Segue o gate próprio da ADR do PR #114: critérios quantitativos, compatibilidade, retenção e autorização explícita para a mudança de versão padrão. É possível registrar implementação concluída com v1 opt-in e cutover pendente; não declarar adoção global do v1 nessa situação.
6. **Encerramento documental e pós-execução.** Atualizar matriz GR, matriz de hosts, resultados e riscos; vincular parecer e evidência às revisões entregues; verificar sincronização normativa, conformidade pós-execução e estados finais dos planos. Registrar separadamente o estado de implementação, homologação e decisão de cutover.

## Histórico pré-HITL

O snapshot macro anterior (`8295efc1a34dd9161573b16ae46e8b81a1e42b1731b0737e7b9883f9a2f5dc1f`) registrava PASS_WITH_NITS da mesma instância que o redigiu, com o nit de comprovar a taxonomia preliminar das lacunas por onda. A matriz de evidência acima incorpora essa disposição. O histórico não conta como parecer independente do plano reconciliado. O mantenedor preservou o gate pendente e o trabalho sem subagentes. Ambos os rascunhos exigem nova revisão independente dos snapshots correntes e o HITL aplicável, sem aprovação implícita do PR #114.

Revisão externa informada pelo mantenedor nesta rodada: 9,5/10, `PASS_WITH_NITS`. M01 e M02 incorporados. O relato não constitui parecer independente R-064 nem aprovação humana.

## Decisão do mantenedor em 2026-12-05

O mantenedor confirmou em conversa que o plano macro foi revisado e aprovado. Snapshot do DRAFT aprovado: a3f2d6d3ab4d96ef9cdbdf3c1bfa601c1c15d4ff3059f74b1750b3362f7aae13. Essa decisão registra a revisão informada e o HITL; os metadados de parecer independente permanecem sem atribuição de rodada ou identidade não comprovada.
