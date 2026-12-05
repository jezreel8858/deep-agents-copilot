---
title: Governance Receipt — Onda 1
status: REVIEW_PENDING
approved: true
post_exec_review_verdict: null
post_exec_reviewer: null
post_exec_reviewed_at: null
approved_by: mantenedor
approved_at: '2026-12-05'
author: '@codex'
plan_type: implementation
tier: full
created_at: '2026-12-04'
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
session_id: sess-governance-receipt-epic
workflow_trace_id: wf-20261204-232842-receipt-epic
parent_plan_ref: 'docs/plans/governance/20261204-232842-governance-maintenance-deterministic-execution-governance.md'
related-planning-doc: 'docs/plans/governance/20261204-232842-governance-maintenance-deterministic-execution-governance.md'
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
plan_ref: docs/plans/implementation/20261204-232842-governance-maintenance-governance-receipt-onda-1.md
rollback_plan: Interromper novas adesões v1, reconciliar tentativas com revisão comprovada, preservar snapshot e marcadores e reverter código e bundle juntos somente quando compatíveis com a última revisão confirmada.
allowed_files:
  - docs/plans/implementation/20261204-232842-governance-maintenance-governance-receipt-onda-1.md
  - tools/hooks/receipt_mcp.js
  - tools/hooks/validate_step_receipt.js
  - tests/operational_flow/test_stop_hook_receipt_validator.py
  - .github/agents/agent-root.agent.md
  - .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
  - .github/skills/handoff-governance/references/perfis-execucao-ide.md
  - .github/agents/agent-router.agent.md
  - .github/skills/agent-contracts/references/dispatch-envelope-schema.yaml
  - deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
  - tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py
  - tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py
---

# Governance Receipt — Onda 1

## Escopo e dependências

Plano de implementação vinculado ao [plano macro](../governance/20261204-232842-governance-maintenance-deterministic-execution-governance.md). Trata GR-05, GR-09, GR-14 e GR-15. Confirma a regressão GR-01 e mantém o teto do Agent Root aprovado no GR-02. A autoridade universal de gates, efeitos, planos, outcomes e persistência pertence às ondas posteriores. A Onda 1 só vincula dados cuja autoridade já existe. Baseline após [PR #114](https://github.com/jezreel8858/deep-agents-copilot/pull/114): `2242404c`; a baseline do discovery anterior era `16ae39b`. A Onda Única já entregou partes da infraestrutura que este plano reaproveita. O legado permanece suportado e o v1 exige opt-in explícito.

## Tarefas e critérios de aceite

| Tarefa | Implementação | Aceite |
| --- | --- | --- |
| T1 · GR-09 | Validar a identidade do trace, pipeline, etapa e modo no fluxo de recibo de etapa. Manter o endpoint de recibo consultivo. | Trace consultivo, desconhecido, pipeline ausente e identidade incompatível ficam sem avanço e sem alteração de estado. O teste legado de aceitação é refeito sobre etapa registrada. |
| T2 · GR-05 | Gerar a representação do molde a partir da etapa e dos dados existentes de capability, plano, gate, entrega técnica e grafo. Renderizar YAML e objeto da mesma representação. Distinguir campos atestados, aplicáveis que aguardam preenchimento e campos realmente não aplicáveis. | Comparação semântica objeto/YAML em leitura, materialização, revisão, mutação, Graph-First e entrega técnica. Recibos pendentes de artefato, evidência ou conformidade exigida são rejeitados. Aceitar valores determinados como não aplicáveis quando o contrato permitir. |
| T3 · GR-15 | Definir códigos de bloqueio por contexto de etapa, com texto humano separado. Preservar o formato legado aceito quando a entrada puder ser mapeada sem ambiguidade. | Cobrir `artefato_nao_gravado`, `aguarda_confirmacao`, `alvo_divergente`, `pre_condicao_plano`, `plan_drift_detected`, `PREFLIGHT_REQUIRED`, `conformidade_reprovada_retorno_execucao`, `technical_context_unavailable` e `graph_evidence_inconclusive` conforme autoridade e aplicabilidade. O bloqueio válido permanece sem avanço; no v1 pode suspender a tentativa conforme a máquina existente. Código desconhecido ou incompatível não é promovido. |
| T4 · GR-14 | Documentar bootstrap, Q&A, operação externa, registro, consulta de revisão, entrega técnica e replanejamento. Usar o Root para as guardas essenciais e a referência para detalhes. | Legendas acionáveis para `candidate`, `blocked`, `no_pending_stage`, `pipeline_revision_mismatch`, `trace_authority_unavailable`, `replan_required`, `graph_context_error` e `technical_delivery_required`. Consulta obrigatória no fluxo legado; v1 usa tentativa emitida na resposta original quando já preparada. Sem retry cego ou edição do recibo pelo Root. |
| T5 · GR-01 e aceitação | Estender o harness stdio de forma a montar o recibo e enviá-lo à mesma instância que abriu o trace. | Assessment, consulta, YAML, inválidos, etapa pendente, sucesso, avanço, replay idêntico e rejeição do replay divergente. Atestar que entradas inválidas não alteram estado indevidamente e que negativas válidas só acionam a transição prevista. |

T1–T5 são agrupamentos temáticos. As microtarefas abaixo definem a ordem de execução. O plano prevê um PR coeso com código, teste e instruções sincronizados. Caso a solução exija Python compartilhado, mudanças de adapter ou novos arquivos, revisar o território antes de editar fora da allowlist.

## Limites verificáveis

O receipt distingue resposta do especialista, autoridade do runtime e prova observada. Nenhum placeholder de resultado pode satisfazer uma verificação; códigos pendentes não fabricam autorização. Só incluir fatos que o despacho observou. A consulta de despacho permanece leitura. A preparação v1 pode reservar exclusivamente pelos caminhos existentes e sob as revisões vigentes. Bootstrap do router e Q&A se mantêm antes ou fora da pipeline conforme o contrato vigente. A compatibilidade é demonstrada por cenários reais, incluindo Stop Hook e os recibos legados válidos.

## Testes, território e rollback

- Executar `node --check tools/hooks/receipt_mcp.js` e `node --check tools/hooks/validate_step_receipt.js`.
- Rodar `pytest -n 0 tests/operational_flow/test_stop_hook_receipt_validator.py` e o Routing Quality Gate completo em Windows/Linux, incluindo auditoria de governança e `python -m tools.governance_sync --check` e `--gate`.
- Executar obrigatoriamente a matriz F07, com a mesma revisão de código e relatório por comando e plataforma.
- Homologação IDE exige ensaio nativo separado. Registrar a conclusão stdio como evidência do servidor e marcar o host sem ensaio como pendente.
- Reverter código, documentação e schema como uma unidade se houver regressão de contrato. Confirmar testes da baseline e discriminar riscos de autoridade que impeçam rollback para um comportamento permissivo.

## Escopo territorial N1

A allowlist do frontmatter contém os seis arquivos técnicos originais, o Router, o schema do envelope e este plano. Pares JS/JSON/YAML não devem evoluir de forma incompatível. O sistema de gates, as pipelines, o mecanismo de persistência e o orçamento do Root são fronteiras desta onda.

## F01 · Microtarefas R-064/R-068

Aliases de target_files relativos à raiz: MCP = `tools/hooks/receipt_mcp.js`, HOOK = `tools/hooks/validate_step_receipt.js`, TESTE = `tests/operational_flow/test_stop_hook_receipt_validator.py`, ROOT = `.github/agents/agent-root.agent.md`, SCHEMA = `.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml`, HANDOFF = `.github/skills/handoff-governance/references/perfis-execucao-ide.md`, ROUTER = `.github/agents/agent-router.agent.md`, ENVELOPE = `.github/skills/agent-contracts/references/dispatch-envelope-schema.yaml`.

Cada linha entrega um resultado binário. Seletores novos nomeiam os testes que a própria tarefa entrega, com RED seguido de GREEN. Zero testes coletados é falha. T-14 a T-17 verificam consumidores sem assumir autorização de escrita neles.

| ID | Objetivo e finding | target_files | Dependências | verification_command | Aceite e resultado esperado |
| --- | --- | --- | --- | --- | --- |
| T-01 | Exigir pipeline registrada na validação de etapa (GR-09) | MCP, TESTE | — | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "workflow_trace_authority"` | Legado e v1: trace consultivo/desconhecido, pipeline ausente e tentativa/revisão não aplicável não avançam. Preservar Q&A legítimo. |
| T-02 | Conferir identidade do recibo na etapa autoritativa (GR-09) | MCP, TESTE | T-01 | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "capability_receipt_rejects or dispatch_selects_authorized_recipient"` | Preservar identidade e verificação de autoridade por revisão existente. Receipt de outro agente no mesmo passo só pode seguir o contrato legado aplicável; v1 exige o destinatário da tentativa. |
| T-03 | Selecionar capability para principal e alternativas (GR-05/F03) | MCP, TESTE | T-02 | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "dispatch_selects_authorized_recipient"` | Selecionar antes da reserva em todos os preparos. Principal ou alternativa inequívoca seguem a máquina existente; ambiguidade no preparo inicial ou automático retorna candidato sem reserva. Consulta nunca altera seleção ativa. F14: principal → alternativa → principal preserva a pipeline e o cache; só uma escolha concorrente vence o CAS. |
| T-04 | Projetar skills, contrato e digests por destinatário (GR-05/F03) | MCP, ENVELOPE, TESTE | T-03 | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "dispatch_selects_authorized_recipient or distinct_alternative_selections or requires_prepared_technical_context"` | Fixar agente, capability, output contract, manifesto e digests na projeção efetiva e na tentativa existente. Receipt de outro agente autorizado mas divergente, modo errado ou digest alheio é rejeitado. F13/F14: identidade reservada é estável, manifesto é reidratável. Vincular alternativa reservada, rejeitar destinatário/capability divergentes, digest anterior e alteração estrutural incompatível. Restaurar vínculo após restart. |
| T-05 | Distinguir campos autoritativos, pendentes e inaplicáveis (GR-05/F05) | SCHEMA, TESTE | T-04 | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "canonical_mutation_progression or receipt_done_rejects_applicable_placeholders or conditional_stage_without"` | Definir valores autoritativos, pendentes e condicionais para ambos os protocolos. F10: omissão, null, vazio, tipo, sentinelas e marcadores aninhados. plan_conformance estruturalmente obrigatório em todo done; aplicação territorial continua dependente da evidência. |
| T-06 | Compor a representação comum e serializar o YAML (GR-05) | MCP, TESTE | T-05 | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "canonical_mutation_progression or roundtrip_receipt_yaml or initial_handoff or dispatch_selects_authorized_recipient or graph_first_optional_template or graph_first_kernel_accepts or lifecycle_preserves_native_graph"` | Equivalência JSON/YAML nos seis pontos da matriz de caminhos de despacho, com leitura, materialização, revisão, mutação, grafo, contexto técnico e alternativas. Replay ou diagnóstico de tentativa ativa sem molde executável. F13/F17: molde reidratado na mesma tentativa, sem alterar identidade nem distribuir reserva/executável em replay v1. Preservar as respostas legadas e testar os quatro contratos F17. |
| T-07 | Rejeitar marcador emitido que permanece em conclusão (GR-05/F05) | MCP, TESTE | T-06 | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "receipt_done_rejects_applicable_placeholders"` | Cobrir todos os casos F10, incluindo plan_conformance read-only. Preservar negativos sem prova exclusiva de sucesso e aceitar texto livre legítimo. |
| T-08 | Definir os campos estruturados opcionais e validação de formato (GR-15/F06) | SCHEMA, TESTE | T-01 | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "stop_preserves_legacy_and_structured_receipts or exported_core_preserves_structured_and_legacy"` | Campo opcional aditivo, sem exigir código fechado no failed legado. Preservar schema/receipt vigente e validar os campos presentes conforme F12. F16: separar campos declarados de bloqueio do reasonCode utilizado pela máquina. |
| T-09 | Aplicar matriz fechada de motivos de bloqueio (GR-15/F06) | MCP, TESTE | T-08 | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "receipt_block_reason_policy or canonical_mutation_progression or graph_policy_enforces_receipt or requires_prepared_technical_context"` | Integrar códigos válidos aos caminhos negativos já existentes de v1 e legado. Receipts inválidos não alteram estado. Blocked pode suspender; failed read-only segue política existente, efeito incerto exige reconciliação, deriva exige replanejamento. Sem avanço e com origem preservada. F16: manter receipt_not_done para transições negativas legítimas, separar diagnóstico e origem, e testar suspensão, falha read-only, efeito incerto e deriva verificada versus declarada. |
| T-10 | Verificar a compatibilidade do Stop Hook (GR-15/F07) | HOOK, TESTE | T-08 | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "stop_preserves_legacy_and_structured_receipts"` | Executar testes Stop Hook, inclusive receipts legados failed/blocked, campos aditivos e o manifesto já aceito. Edição só se prova exigir. F16: verificar compatibilidade de campos estruturados e motivo legado, sem promover declaração a evidência do runtime nem mudar autorização. |
| T-11 | Documentar ordem das chamadas e condições de parada (GR-14/F04) | ROOT, ROUTER, HANDOFF | T-04, T-09 | `python -m pytest -n 0 -q tests/governance_audit/test_agent_root_contract.py tests/governance_audit/test_instruction_budget.py` | Distinguir consulta legada, tentativas v1, histórico e diagnóstico. F11: reentrada preserva trace, etapa, destinatário, capability e revisão. Manter ferramentas e teto. F17: documentação distingue replay legado, v1 histórico, conflitante e consulta diagnóstica; nenhuma resposta idempotente autoriza repetir efeitos. |
| T-12 | Provar fase, destinatário e digest técnicos (GR-05/14, F04) | MCP, TESTE | T-04, T-06 | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "requires_prepared_technical_context"` | Reusar manifesto e reidratação existentes; confirmar digest da tentativa correta, ausência de novo assessment e ausência de nova mutação no caminho controlado, inclusive fase resultado e indisponibilidade. F13–F15: mesmo vínculo após reidratação, rejeição do digest anterior e do destinatário incorreto, preservação Graph-First e da exceção hydrationOnly sem ampliar permissões. |
| T-13 | Provar preservação de estado em uma sessão stdio (GR-01/09, F08) | TESTE | T-02, T-07, T-09, T-12 | `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "roundtrip_receipt_yaml or lifecycle or initial_handoff or fast_mutative_profile or distinct_alternative_selections"` | Provar preservação de estado nos dois protocolos e a transição exata dos negativos válidos. Reusar fixtures e testes existentes de CAS, suspensão, reidratação, replay, terminal e restart. Adicionar só casos faltantes. F13–F17: restart após reidratação, digest antigo, tentativa divergente/suspensa, revisões corrente, tolerada e obsoleta, CAS entre escolhas, origens de deriva e replay negativo registrado sem nova autorização. |
| T-14 | Executar contrato compartilhado no Headless Runner (GR-05/09/15, F07) | SCHEMA | T-10, T-13 | `python -m pytest -c tools/headless-governance-runner/pyproject.toml -q tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py` | Validar schema, corpus e progressão existentes no Headless Runner, sem confundir submissão SDK com consumo. F18: provar consumo de casos legados, estruturados válidos/inválidos, condicionais e negativos; projeção/envelope conforme consumo efetivo. |
| T-15 | Executar regressões do Gateway (GR-05/09/14/15, F07) | SCHEMA | T-10, T-13 | `python -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py deploy/local-chat-gateway/tests/integration/test_governance_phase5.py deploy/local-chat-gateway/tests/integration/test_session_store.py` | Validar gateway_graph e Session Store com revisão de escrita e despacho vigente. Independência do estado MCP. F18: provar payload novo e legado no Gateway, valores inválidos, campos condicionais, destinatário aplicável e estado negativo sem impor lifecycle MCP. A extensão territorial aprovada exige que o Gateway valide e grave o agente efetivo da conclusão, preservando a pipeline canônica, e rejeite recibo de agente não autorizado. |
| T-16 | Validar exportação do Copilot Core (GR-01/05/14/15, F07) | MCP, HOOK, ROOT, ROUTER, SCHEMA, ENVELOPE, HANDOFF | T-11, T-13 | `python -m pytest -n 0 -q tests/governance_audit/test_export_bundle.py` | Exportação limpa comprova arquivos e execução stdio do Copilot Core. A execução das IDEs reais exige homologação distinta. F18: provar schema, projeção destinatário, equivalência objeto/YAML e receipts legados, estruturados, inválidos e negativos no Core exportado. |
| T-17 | Reexecutar o Routing Quality Gate (GR-01/05/09/14/15) | MCP, HOOK, TESTE, ROOT, ROUTER, SCHEMA, ENVELOPE, HANDOFF | T-14, T-15, T-16 | `python -m pytest -n 2 -q tests/routing_gate tests/governance_audit tests/operational_flow -m "slow or not slow"` | Routing Quality Gate, Governance Sync e benchmark smoke em Windows/Linux conforme matriz; sem executar cutover ou implantar novos workers. |

### Matriz GR → tarefas e testes

| Finding | Microtarefas | Provas de aceite |
| --- | --- | --- |
| GR-01 | T-13, T-16, T-17 | Round-trip no mesmo processo, exportação, CI Windows/Linux. |
| GR-05 | T-03 a T-07, T-12, T-14 a T-17 | Capability, contrato, digests, equivalência YAML, placeholders e consumidores. |
| GR-09 | T-01, T-02, T-13 a T-15, T-17 | Autoridade da etapa, Q&A separado, recibo legado legítimo, continuidade de estado. |
| GR-14 | T-11, T-12, T-15 a T-17 | Sequência da entrega técnica, guardas do Root e projeção em host. |
| GR-15 | T-08 a T-10, T-13 a T-17 | Códigos, origem, aplicabilidade, compatibilidade e bloqueio sem avanço. |

## F03–F04 · Destinatário e sequência operacional

### Seleção antes da reserva

Uma só seleção por etapa, validada pelo runtime contra principal e `alternativas` e resolvida para `agent_modes`, `agent_skills`, `output_contracts`, `technical_context` e `delivery_digests` do destinatário. Preservar a seleção consultiva por `requested_capability` onde já se aplica. Para a etapa registrada, planejar um seletor opcional e validado `requested_agent` nas variantes da consulta legada/v1 candidata e do `prepare_step` explícito, reusando os objetos de projeção existentes. O contrato exato deve permanecer compatível com chamadas atuais e com `tools/list`. Uma consulta com seletor é só uma projeção; não registra escolha, nem troca de tentativa. Na preparação, validar e resolver novamente sob a revisão corrente. Se opção predefinida pela pipeline/capability for inequívoca, conservar o fluxo automático. Se houver alternativas sem escolha autoritativa, retornar candidato sem reserva no assessment inicial ou na conclusão anterior. Para explicitar a escolha, usar o preparo v1 existente; não se introduz variante de reserva adicional.

Vincular destinatário, modo e contrato efetivos à tentativa e à identidade estável do `dispatch_id` sob o CAS existente. Distinguir essa projeção reservada dos dados técnicos reidratáveis da tentativa, conforme F13/F14. Revalidar essa mesma seleção na hidratação e na conclusão, em vez de inferir o destinatário a partir do receipt. Receipt de outro agente, mesmo autorizado na etapa, modo incorreto, contrato divergente e digest de outro destinatário não satisfazem a tentativa. Uma chamada diagnóstica com tentativa ativa devolve somente o estado diagnóstico e nunca substitui seleção, molde ou autorização de despacho. Não alterar a política de concorrência ou histórico do PR #114.

### F13–F14 · Identidade reservada, projeção efetiva e contexto reidratável

| Classe | Contrato e prova |
| --- | --- |
| Identidade estável da tentativa | Preservar `step_attempt_id` e `dispatch_id` conforme o contrato vigente, trace, etapa, ordem, destinatário, capability, modo e `pipeline_revision` da reserva. A política/revisão de revalidação vigente protege a mesma identidade sem criar novo despacho. |
| Evidência reidratável | Manifests de dependências, fases preparadas, artefatos/contexto entregues, histórico, digest técnico vigente e revisão de estado da hidratação. Troca legítima desses valores sob a mesma tentativa deve preservar sua identidade. Digest técnico anterior não satisfaz a nova entrega. |
| Mudança estrutural ou de autoridade | Não presumir que mudança no alvo, na evidência estrutural, no destinatário, na capability ou na política é mera hidratação. Aplicar a revalidação Graph-First e bloquear, reconciliar ou replanejar conforme os mecanismos existentes. |

Revisar juntos `canonicalDigest(next)`, `reserveLifecycleStep()`, `preparedDispatch()` e `completeLifecycleStep()`. Na implementação, conferir os atributos que entram hoje no digest do despacho; usar a mesma projeção efetiva para reservar, publicar e revalidar. Dados reidratáveis ficam sob a autoridade do manifesto e da revisão de fase, sem inclusão indiscriminada no identificador imutável. Preservar `dispatch_id` das tentativas persistidas e suas proteções. Se a identidade histórica não puder ser verificada, aplicar a reversão/reconciliação prevista, sem emitir novo ID para mascarar incompatibilidade.

`graph_dispatch_context()` no Python permanece a projeção canônica do principal e dos mapas autorizados. `normalizeGraphDispatch()` e `graphDispatch()` validam a projeção base. Derivar projeção efetiva por `requested_agent` em um objeto próprio, selecionando os mapas do destinatário sem alterar a pipeline ou o objeto armazenado em cache. Não compartilhar estado mutável entre as projeções. `prepareLifecycleStep()` revalida a alternativa e sua capability antes do CAS. `resolveTechnicalContext()` e `completeLifecycleStep()` conferem a identidade já vinculada à tentativa, inclusive após restart; presença no conjunto de alternativas não basta.

T-03/T-04/T-12/T-13 provam principal → alternativa → principal com `pipeline_revision` constante, sem contaminação do cache, seleção reservada para alternativa, restauração da identidade e apenas um vencedor no CAS entre duas escolhas. T-04/T-06/T-12/T-13 provam reidratação com digest novo na mesma tentativa, rejeição do digest anterior, destinatário ou capability divergente, alteração estrutural incompatível e restart após reidratar. Não reduzir a cobertura de dependências ou a revalidação Graph-First.

### Sequência legado × lifecycle v1

| Ponto | Legado | Lifecycle v1 opt-in |
| --- | --- | --- |
| Bootstrap, projeto e Q&A | Router resolve binding e assessment quando solicitado; Q&A usa `validate_advisory_receipt` e não progride etapa. | Mesmo bootstrap. O Router negocia v1 só na criação de trace de workflow com opt-in explícito e ferramenta que o suporte. Sem cutover automático. |
| Primeiro despacho | Root lê `dispatch_query` com trace e `expected_pipeline_revision`; escolhe capability autorizada e aplica gates. | Assessment pode entregar tentativa inicial com `prepare_first`. Usar a resposta original se preparada. Em candidato sem reserva, escolher capability quando necessário e usar `prepare_step` com `expected_state_revision`. |
| Entrega técnica | Router usa binding, trace, etapa, papel, modo e fase existentes. Root coordena gates e entrega. Consulta só emite molde e dados observados. | Usar manifestos e histórico por tentativa/fase, cache revalidado e digest vigente. Mudança de dependência pode reidratar a mesma tentativa e avançar `state_revision` conforme contrato. |
| Despacho | Root copia contexto/mode e o molde da projeção vigente para o especialista. | Despachar apenas com tentativa da resposta original de avaliação, preparo ou conclusão. Não exigir nova consulta de intermediação e não usar consulta diagnóstica para ganhar direito de executar. |
| Conclusão e próxima etapa | Especialista envia o próprio receipt. Root aplica fluxo de validação e próxima consulta sob revisão vigente. | Completar com `step_attempt_id` e revisão corrente. O runtime pode entregar a próxima tentativa preparada na mesma resposta. Se houver só candidato, escolher e preparar explicitamente quando elegível. |
| Consulta diagnóstica | `dispatch_query` lê passo, bloqueio ou ausência de etapa; não reserva nem permite deduzir terminal bem-sucedido. | No v1 sem tentativa ativa, leitura pode devolver candidato. Com tentativa ativa, `reconciliation_required` é diagnóstico, sem molde executável ou redistribuição. |
| Bloqueio, efeito incerto e replay | Preservar códigos, gates e resposta idempotente já contratada do legado. | Suspender/reconciliar com `reconcile_step` e CAS. `confirmed_not_run` só com confirmação externa do host/mantenedor. Replay exato é histórico e diagnóstico; replay divergente é rejeitado. Nenhum replay redistribui reserva ou novo despacho. |
| Revisão obsoleta e replanejamento | `pipeline_revision_mismatch` pede revisão autoritativa. `replan_required` volta ao Router, descartando a projeção anterior. | Divergência de estado bloqueia o preparo e, salvo a exceção hydrationOnly descrita em F15, a conclusão. Replanejar no mesmo trace pela revisão de estado vigente, sem pedir de novo reserva inicial. Preservar piso de risco, resultados ainda válidos e histórico. |

`blocked`, `trace_authority_unavailable` e `graph_context_error` suspendem o despacho. `technical_delivery_required` volta à entrega técnica dentro do limite de retry e sem reenvio cego. `no_pending_stage` encerra a consulta, sem declarar sucesso global por si só. `graph_revalidation_required` não admite progressão sob fingerprint incompatível.

### F11 · Reentrada técnica

A preparação reutiliza `workflow_trace_id`, `step_id`, destinatário efetivo, capability, `pipeline_revision` e a etapa pendente. No v1 vincula também `step_attempt_id` e `dispatch_id` se já houver tentativa; observar `state_revision` vigente após reidratar. Router usa `resolve_target_project` e ferramenta existente, sem nova triagem ou assessment apenas para hidratar a fase. Aplicar as fases de segurança e gates antes do efeito correspondente. Registrar somente provas observadas. Se uma fase obrigatória não puder ser cumprida no host, bloquear e explicitar a limitação.

A fase `resultado` complementa o contexto e o receipt do mesmo especialista após o efeito; não é novo despacho mutativo. O Root não completa receipt por conta própria. A regressão confirma identidade e digest atual, o manifesto anterior preservado quando reidratado e uma única submissão do efeito no caminho controlado pelo harness. Não generalizar essa observação para execução única de ferramentas nativas ou retries em hosts sem autoridade. Preservar Flat Delegation, gates e limites de retry.

### F15 · Compatibilidade de revisão hydrationOnly

Na conclusão v1, a revisão corrente é a regra. Preservar exatamente a exceção de `completeLifecycleStep()`: mesmo `step_attempt_id`, tentativa não suspensa, `hydratedThrough` igual à revisão de estado corrente e revisão recebida no intervalo da emissão da tentativa (inclusive) até a revisão corrente (exclusive), com avanço intermediário atribuído exclusivamente às hidratações permitidas da mesma tentativa. Essa exceção não dispensa o digest técnico vigente, a revisão de política, o vínculo ao destinatário, nem a autoridade Graph-First. CAS e persistência operam sobre a revisão corrente. T-12/T-13 cobrem revisão corrente, revisão tolerada, transição intermediária de outra natureza, digest incompatível, tentativa suspensa e outro `step_attempt_id`. Não ampliar o intervalo nem tratar falta de dados como hidratação.

## F05 · Semântica do molde e placeholders

`receipt_template` permanece um mapa e `receipt_yaml` codifica esse mesmo mapa como `receipt:`. Ambos vêm da mesma representação. O molde pode indicar pendência; o contrato de receipts concluídos valida fatos preenchidos. Usar valores de autoridade somente quando fornecidos pelo runtime.

| Campo | Origem e aplicação |
| --- | --- |
| Trace, etapa, ordem, destinatário e modo | Valores autoritativos imutáveis da projeção e da capability. |
| `plan_ref` e `gate_resolucao` | Autoritativos quando a prova já existe. Pendentes quando exigidos, porém ainda indisponíveis. `N/A` ou `none` se efetivamente inaplicáveis. A verificação existente permanece. |
| `receipt_id` e `verdict_from_agent` | Identidade e resultado preenchidos pelo especialista. Resultado e estado descrevem sucesso, bloqueio ou falha de forma efetiva. |
| `artefato` | Declaração do especialista. Obrigatório em `done` quando a capability produz artefato. A inexistência de artefato de sucesso não invalida por si só `blocked` ou `failed`. |
| `files_modified` e `files_created` | Declaração de alterações, inclusive parciais se houve efeito. Lista vazia representa ausência efetiva de alterações ou não aplicabilidade, sem presumir um efeito futuro. |
| `plan_conformance` | Estruturalmente obrigatório e válido em todo `done`, inclusive leitura. A verificação territorial é condicional aos efeitos e à autoridade existente. Usar a forma válida prevista no schema para leitura sem inventar prova territorial. Pendente no molde até a declaração aplicável; não preencher conformidade positiva antecipadamente em etapa mutativa. |
| Campos de evidência e digests técnicos/estruturais | Condicionais ao destinatário e ao contrato. IDs consumidos são indicados pelo especialista; digests e referências provêm da entrega observada. Campo aplicável indisponível permanece pendente. |

O validador rejeita em `done` os marcadores que o runtime realmente emitiu para campos obrigatórios ou condicionais aplicáveis, por comparação exata de caminho e valor, inclusive quando aninhados em listas e mapas. Não rejeitar texto livre com regex genérica. `blocked` e `failed` precisam de identidade, estado e motivo válidos e reportam o que de fato foi observado, sem exigir artefatos, conformidade ou provas exclusivas de sucesso. Campo inaplicável pode ser omitido ou usar sentinela já aceita; inaplicabilidade não satisfaz obrigação positiva.

O gerador canônico atende aos seis pontos que podem devolver molde de trabalho: assessment com `prepare_first`, consulta legada, consulta v1 sem tentativa ativa, `prepare_step`, conclusão com próximo preparado e conclusão com candidato sem reserva. Reusar `buildReceiptTemplate`, `formatReceiptYamlTemplate` e os pontos `candidateReceipt`/`preparedDispatch`, ajustando a projeção efetiva. O material estruturado e YAML devem ser comparados após parsing do mapa `receipt`. A prova negativa inclui replay histórico e consulta de tentativa ativa, sem molde, reserva ou próximo despacho. Não duplicar o gerador por versão.

### F10 · Validade do valor submetido

Avaliar a validade pelo contrato de cada campo aplicável. Além de detectar marcadores emitidos pelo runtime, rejeitar campo obrigatório omitido, `null`, string vazia, tipo incompatível, `N/A`/`none` usados para substituir valor devido e marcador remanescente em mapa ou lista aplicável. T-05/T-07 devem conter casos negativos para cada classe, pares positivos de campos inaplicáveis e um `done` read-only com `plan_conformance` válido. A presença estrutural do campo é distinta da verificação de território. Estas provas não introduzem autoridade física de planos ou mutações.

## F06 · Motivos estruturados

Adicionar ao `receipt` os campos opcionais `block_reason_code` e `block_reason_detail`. Detalhe humano registra a explicação sem criar autoridade. Preservar `step_delta.notes_for_next_step` e seu prefixo de perfil. Os três motivos legados já aceitos continuam mapeáveis pelo código fechado no início do trecho de motivo. Os demais motivos exigem o campo estruturado quando declarados no receipt; reason codes já emitidos pelo runtime preservam suas transições.

| Código | Contexto e origem admitida | Legado |
| --- | --- | --- |
| `artefato_nao_gravado` | Especialista responsável por capability que materializa artefato. Declaração de ausência. | Sim |
| `aguarda_confirmacao` | Espera declarada pelo especialista em etapa com checkpoint ou dependência de confirmação. Aprovação positiva permanece sob autoridade de gate. | Sim |
| `alvo_divergente` | Especialista detecta divergência de alvo no escopo da etapa. Preservar retorno ao Router. | Sim |
| `pre_condicao_plano` | Especialista em etapa com pré-condição de plano reporta ausência. Runtime continua aplicando os controles já observáveis. | Não |
| `plan_drift_detected` | Etapa com controle territorial; diagnóstico verificado vem do runtime. Declaração do especialista não comprova deriva. | Código atual do runtime preservado |
| `PREFLIGHT_REQUIRED` | Controle de preflight vigente registra falta para etapa que o exige. Runtime ou resultado autorizável do preflight. | Código atual do runtime preservado |
| `conformidade_reprovada_retorno_execucao` | Parecer da capability de revisão de conformidade com retorno previsto. | Não |
| `technical_context_unavailable` | Router ou runtime observam indisponibilidade de contexto requerido pelo destinatário. | Código atual observado preservado |
| `graph_evidence_inconclusive` | Kernel Graph-First comprova inconclusão conforme contrato. Preservar a transição já governada. | Código atual observado preservado |

Campo estruturado e motivo legado simultâneos têm de concordar no código. Desconhecido, incompatível, origem insuficiente ou conflito retorna diagnóstico explícito de validação com `tracking_status: failed` e `canAdvance: false`, sem consumo da etapa. Bloqueio legítimo resulta em `tracking_status: blocked` ou `failed` conforme o estado negativo validado, com código e detalhe, sem avanço. Um `done` não pode usar código negativo para substituir o veredito. A classificação completa de outcomes fica na Onda 3.

### F12 · Compatibilidade e transições negativas

`MOTIVOS_BLOCKED` permanece a lista fechada do motivo legado de `blocked`. Um `failed` legado aceita diagnóstico legítimo não vazio sem código fechado. Se os campos estruturados forem fornecidos, validar tipos, origem, aplicabilidade e coerência com o código legado mapeável. Preservar a proveniência de códigos comprovados no runtime, distinta da declaração do especialista.

| Resultado | Legado | v1 |
| --- | --- | --- |
| Receipt inválido, de agente/tentativa/revisão incompatível ou replay divergente | Rejeitar, sem consumir etapa ou alterar projeção indevidamente. | Rejeitar antes de persistir mudança indevida de revisão, tentativa ou histórico. |
| `blocked` legítimo | Preservar motivo e `canAdvance: false`, sem concluir a etapa. | Pode suspender a tentativa pelo estado vigente e atualizar revisão sob CAS, sem concluir a etapa. |
| `failed` read-only | Aceitar diagnóstico não vazio e não avançar. | Usar falha histórica e política de retry já existentes; uma tentativa posterior exige preparo autorizado, não replay. |
| `failed` com efeito incerto | Bloquear avanço e encaminhar conforme controles do host. | Suspender e usar reconciliação do PR #114; não repetir efeito por inferência. |
| `plan_drift_detected` | Preservar origem e transição governada do runtime. | Usar a transição de deriva existente, que encerra tentativa, invalida preparo e exige replanejamento sob CAS. |
| Suspensão, reconciliação ou replay | Preservar saídas já suportadas pelo legado. | Consulta e replay são diagnósticos; confirmação externa quando requerida. Nenhuma dessas respostas concede novo despacho. |

Estado negativo válido pode alterar a tentativa ou revisão pela transição prevista; não se confunde com mutação indevida causada por receipt inválido. Nenhum `failed` ou `blocked` avança a pipeline. Outcomes tipados completos permanecem na Onda 3.

### F16 · Diagnóstico de recibo e transição autorizada

`block_reason_code` e `block_reason_detail` registram declaração e explicação do especialista. O runtime valida esses campos e associa somente as evidências que observou. `tracking_status` e `canAdvance` refletem a decisão efetiva; `reasonCode` preserva a discriminação atual que `completeLifecycleStep()` usa para persistir a transição. Um `blocked` ou `failed` legítimo deve conservar `receipt_not_done` para a entrada já usada pela máquina, com o diagnóstico validado em campos separados. Uma classificação diferente só cabe se mantiver explicitamente a mesma decisão, proveniência e compatibilidade dos consumidores. `plan_drift_detected` de transição só decorre de deriva verificada; uma declaração homônima pode ser registrada como declaração, mas não aciona replanejamento verificado por si só.

T-08/T-09/T-10/T-13 cobrem bloqueio estruturado que suspende quando aplicável, invalidez sem mutação, falha read-only com diagnóstico legado, efeito mutativo incerto, deriva verificada versus apenas declarada e replay negativo registrado. As provas distinguem declaração, validação, observação e transição, preservando suspensão, histórico, reconciliação, deriva, replanejamento e CAS. Nenhuma falha ou bloqueio avança por causa de seu código; a máquina de outcomes completa fica na Onda 3.

## F07–F08 · Compatibilidade e estado

| Consumidor | Verificação obrigatória | Limite da evidência |
| --- | --- | --- |
| Governance Receipt MCP | T-01–T-09, T-12–T-13 e T-17 | Projeção, paridade YAML, autoridade e progressão do protocolo. |
| Stop Hook | T-10 e T-17 | Receipts legados e aditivos compatíveis com as guardas do Hook. |
| Headless Runner | T-14 | Corpus, schema e passos compartilhados do adapter. |
| Local Chat Gateway | T-15 | Unidade e integração sobre contratos e autoridade disponíveis. |
| Copilot Core exportado | T-16 | Exportação limpa e servidor MCP empacotado; não homologa IDE real. |

### F18 · Provas de consumo e sincronização normativa

| Consumidor | Prova explícita, além da suíte existente |
| --- | --- |
| Headless Runner · T-14 | Onde consome receipts compartilhados, validar receipt legado sem campos novos, campos de bloqueio estruturados válidos/inválidos, campos condicionais e negativo sem avanço. Para projeção do destinatário e envelope, provar os contratos que o runner realmente recebe; a autoridade do adapter permanece própria. |
| Local Chat Gateway · T-15 | Onde o Gateway parseia ou valida o contrato comum, passar casos legados, estruturados válidos/inválidos e condicionais; confirmar preservação da sessão, estados negativos e sem avanço. Verificar a projeção/identidade do destinatário que o Gateway consome. Não tornar SQLite do MCP ou tentativa v1 pré-requisito da sessão Gateway. |
| Copilot Core exportado · T-16 | Validar schema do envelope de candidato e preparado, projeção por destinatário e equivalência objeto/YAML no MCP empacotado. Executar receipts legado e estruturado, valor inválido e preservação do negativo nas variantes suportadas. O bundle comprova o servidor exportado; as IDEs continuam sujeitas à homologação nativa. |

Registrar cobertura por contrato e consumidor, informando o motivo quando um campo não é consumido. Quando a prova exigir novo teste/fixture compartilhado ou ajuste fora da allowlist, revisar território e aprovação antes de editar. Não declarar paridade por rodar só a suíte antiga ou por projetar o protocolo MCP v1 em adapter com autoridade própria.

Conferir alinhamento entre os schemas `dispatch-envelope-schema.yaml` e `receipt-step-delta-schema.yaml`, as instruções de Root/Router e `perfis-execucao-ide.md` na allowlist. Comparar em leitura com `.github/agents/workflows/invariantes-e-protocolos.md` (handoff, tracking, reserva v1 e origem dos controles), com os contratos do kernel e com o runbook/ADR. Atualizar apenas fontes autorizadas e executar Governance Sync e exportação conforme a matriz. Divergência que exigir editar fonte normativa fora da allowlist é condição de revisão territorial, não autorização implícita.

### Matriz de caminhos de despacho e provas

| Caminho ou cenário | Prova reaproveitada | Complemento da Onda 1 |
| --- | --- | --- |
| Assessment v1 com `prepare_first` | `test_initial_handoff_and_complete_omit_intermediate_preparation` e teste de reconferência FAST | T-03/T-06: par YAML/objeto no preparo inicial; ambiguidade retorna candidato com etapa, sem tentativa. |
| Consulta legada | `test_mcp_reads_registered_dispatch_without_authorizing_or_reserving` e round-trip GR-01 | T-03/T-06: principal e alternativa autorizada recebem contratos próprios; consulta não cria reserva. |
| Consulta v1 sem tentativa ativa | `test_lifecycle_negotiation` e `test_initial_handoff_and_complete_omit_intermediate_preparation` como regressões de versão | T-03/T-06: candidato e molde sem reserva; quando ativa, só saída diagnóstica, sem alteração ou molde. |
| `prepare_step` v1 | `test_lifecycle_drift_replan_preserves_completed_steps_and_uses_cas` e `test_lifecycle_rollback_compatible_snapshot_retains_cas_and_completed_history` | T-03/T-04/T-06/T-13: seleção antes do CAS; vencedor único, revisão velha e agente/mode/digest de tentativa alheia rejeitados. |
| Conclusão com próximo preparado | `test_initial_handoff_and_complete_omit_intermediate_preparation` | T-06/T-13: resposta original contém molde correspondente e dispensa consulta intermediária. |
| Conclusão com candidato sem reserva | `test_mcp_requires_prepared_technical_context_for_the_bound_dispatch` como regressão de fase, mais a prova de preparo automático | T-03/T-06/T-12: alternativa da próxima etapa ainda não escolhida, molde de candidato e comprovação de que não há tentativa no retorno. |
| Suspensão, falha e efeito incerto | `test_lifecycle_restart_holds_blocked_attempt_until_reconciled`, `test_lifecycle_failed_readonly_attempt_can_retry_but_historical_replay_never_dispatches` | T-09/T-13: negativos inválidos preservam estado; válidos seguem a transição existente, sem avanço. |
| Replay, restart e snapshot | `test_lifecycle_restart_preserves_completion_without_stale_next_dispatch` e `test_lifecycle_rollback_compatible_snapshot_retains_cas_and_completed_history` | T-13: histórico sem novo molde, próxima reserva ou despacho. Verificar integridade de revisão e identidade antes de retomar. |
| Reidratação e fase resultado | `test_mcp_requires_prepared_technical_context_for_the_bound_dispatch` e `test_approved_dependency_manifest_and_lockfile_changes_remain_on_disk` | T-12/T-13: digest atualizado no mesmo trace/tentativa, sem repetir o efeito observado pelo harness nem refazer assessment. |

### F17 · Replay e diagnóstico por versão

| Operação | Contrato a preservar |
| --- | --- |
| Replay legado idêntico | `checkStepReceipt()` pode devolver `replayed: true`, `canAdvance: true` histórico e projeção seguinte ou diagnóstico, conforme API existente. Trata-se de confirmação idempotente do receipt anterior; não é nova validação da etapa, nova delegação ou autorização de efeito. Consumidores legados continuam recebendo o contrato. |
| Replay histórico v1 | `historicalReplay()` preserva o resultado histórico e o diagnóstico corrente, com `canAdvance: false` conforme o contrato vigente. Não redistribui reserva, molde executável ou próximo despacho. |
| Replay conflitante | Nos caminhos que registram histórico, rejeitar conteúdo/identidade divergente; conservar revisão, tentativa e histórico vigentes sem progresso adicional. |
| Consulta diagnóstica de tentativa ativa v1 | Informar estado vigente da tentativa sem concluir ou reexecutar e sem entregar autoridade de despacho, reserva ou molde executável. |

T-06/T-11/T-13 verificam separadamente os quatro contratos, inclusive a presença legítima de projeção legada como dado de diagnóstico e a ausência de material executável no replay v1. Mudança de API legada, se necessária, exige justificativa, documentação e testes dos consumidores antes da alteração.

### Roteiro de estado no mesmo processo e após restart

T-13 usa a sessão stdio existente e o fixture `receipt_lifecycle` onde disponível. Em ambos os protocolos, comparar `pipeline_revision`, `status`, `next_dispatch.step_id` e `can_invoke`; no v1 comparar também `state_revision`, `step_attempt_id`, `dispatch_id` e histórico. Cobrir consulta repetida sem reserva, revisão obsoleta (respeitando a exceção hydrationOnly em v1), receipt inválido, bloqueio válido, sucesso, replay idêntico, replay conflitante e consulta terminal. Para v1, acrescentar preparação inicial/automática, candidato ambíguo, concorrência CAS com apenas uma reserva vencedora, tentativa ativa diagnóstica, suspensão, reconciliação e recuperação do snapshot. Para cada rejeição, comprovar que a próxima etapa e a autorização vigente não mudaram indevidamente. Para bloqueio e falha legítimos, comprovar a transição exata sem avanço. Para reidratação F11, confirmar mesma tentativa e um único efeito controlado, sem alegar execução única nativa.

As cinco provas são obrigatórias sobre a mesma revisão. Se a compatibilidade demandar mudanças em Python, adapters, corpus ou testes fora da allowlist, parar e revisar o plano e o território antes da implementação. O escopo não abrange autoridade universal de aprovação, classificação final de efeitos, vínculo completo de plano, outcomes tipados, reserva, persistência ou desempenho.

## Matriz de sobreposição, microtarefas retiradas e território

Os 17 IDs e a rastreabilidade GR → tarefa continuam. Nenhuma microtarefa inteira foi removida; as estratégias e subatividades duplicadas retiradas estão abaixo. Os testes do PR #114 permanecem ativos.

| Microtarefas | Disposição | Evidência reaproveitada do PR #114 | Regra ou atividade retirada/substituída |
| --- | --- | --- | --- |
| T-01–T-02 | Alteradas | `test_lifecycle_negotiation`, `test_capability_receipt_rejects_downgrade_and_conflicting_replay` e verificações atuais de tentativa/revisão. | Reusar o CAS e a validação existentes; corrigir trace consultivo residual no caminho comum, com casos legado e v1. |
| T-03–T-04 | Alteradas | `dispatch-envelope-schema.yaml`, `preparedDispatch`, `prepareLifecycleStep` e projeções Graph-First. | Retirar `requested_agent` somente na consulta como solução suficiente. Selecionar antes da reserva existente, formar candidato sem reserva em ambiguidade e validar identidade no receipt. |
| T-05–T-07 | Alteradas | `buildReceiptTemplate`, `candidateReceipt`/`preparedDispatch` e `test_initial_handoff_and_complete_omit_intermediate_preparation`. | Sem gerador paralelo ou molde para replay. Cobrir todos os pontos e F10 com a mesma semântica. |
| T-08–T-10 | T-08/T-09 alteradas, T-10 reaproveitada | `completeLifecycleStep`, testes de suspensão, falha read-only, manifesto e Stop Hook. | Retirar invariância de estado para todo negativo legítimo; integrar os motivos à transição existente e preservar F12. |
| T-11–T-13 | Alteradas | `test_mcp_requires_prepared_technical_context_for_the_bound_dispatch`, testes de preparo inicial, CAS, replay, suspensão e rollback compatível. | Retirar consulta obrigatória entre passos v1 já preparados, nova infraestrutura de estado e cenário duplicado de restart. Acrescentar só provas faltantes de reentrada e alternativas. |
| T-14–T-17 | Reaproveitadas com seleção de provas atualizada | CI do merge, corpus compartilhado, testes Gateway, exportador e benchmark smoke. | Rodar suites existentes. Não replicar harness, não alterar adapters só para declarar paridade. |

A reconciliação com o PR #114 acrescentou dois caminhos à allowlist original. A extensão aprovada após a prova de implementação acrescenta somente os dois arquivos do Gateway indicados em T-15. `.github/agents/agent-router.agent.md` destina-se à regra de seleção antes do preparo e à reentrada F11 sem nova triagem. `.github/skills/agent-contracts/references/dispatch-envelope-schema.yaml` documenta a forma de candidato/preparo e o vínculo ao destinatário que os consumidores já leem. Nenhum deles autoriza novas ferramentas. O plano, MCP, Stop Hook, teste operacional, Root, schema do receipt e handoff já estavam no território. `graph_policy.py`, `execution_profile.py`, `stack_context.py`, `sdk_adapter.py`, Session Store, benchmarks e os demais arquivos de adapters e testes permanecem alvos de verificação em leitura. Se a prova de contrato exigir mudança fora da allowlist, revisar o plano e obter aprovação territorial antes da edição. O teto do Root e as fronteiras das ondas posteriores ficam preservados.

### Reversão compatível com o PR #114

Antes de mudar fingerprint, parar novas adesões v1, inventariar traces ativos e suspensos e drenar/reconciliar sob servidor e bundle que honrem a versão e revisão vigentes. Registrar a última revisão confirmada e o resultado observável pelo host. Tirar snapshot SQLite consistente e verificar restauração compatível sem substituir estado mais recente. Preservar marcadores de versão, SQLite, histórico, CAS, `step_attempt_id` e `dispatch_id`. Restaurar o código da Onda 1 e o bundle juntos apenas sob compatibilidade comprovada da revisão, repetindo o teste de rollback do PR. Sem compatibilidade demonstrável ou efeito confirmado, bloquear os traces afetados e usar o procedimento do [runbook](../../architecture/governance-receipt-runbook.md). Não apagar banco, remover marcador, contornar fingerprint ou efetuar downgrade para legado. A decisão B e o cutover da ADR permanecem independentes.

## F02 e F09 · Histórico e estado da revisão

| Registro | Evidência e disposição |
| --- | --- |
| Parecer anterior | `PASS_WITH_NITS` registrado pela mesma instância que elaborou o rascunho, SHA-256 `a7dc37cd8e3ada0f9b3edaf73814d6fa80eb07762ee0dd9c2d6b345ce96c0cca`. O nit era a necessidade de conferir `receipt_yaml` com os exemplos consumidos pela IDE. Incorporado em T-06, T-11, T-16 e F07. Parecer preservado no histórico e retirado da contagem de rodadas independentes. |
| Avaliação do mantenedor | `NEEDS_REVISION` no complemento F01–F09. Os ajustes foram aplicados nesta revisão do rascunho. A avaliação do mantenedor não foi atribuída a um plan-critic. |
| Avaliação técnica informada pelo mantenedor | 9,5/10, `PASS_WITH_NITS`, sem novos blockers técnicos; refinamentos F10–F12. | Registrada como avaliação externa informada pelo mantenedor. Não conta como rodada pré-HITL, parecer de subagente ou aprovação humana. |
| Snapshot anterior à reconciliação | SHA-256 `11fa0e54bdad332e291a73ae9d1d88445dc3e2372279314fa800e59b81f60047`. Consolidou F01–F12; esses critérios permanecem, agora distinguidos por protocolo e transição. |
| Revisão externa informada pelo mantenedor | 9,2/10, `NEEDS_REVISION`; refinamentos F13–F18 aplicados nesta rodada. Não constitui parecer independente R-064 nem aprovação humana. |
| Parecer independente da versão atual | Pendente. O mantenedor optou expressamente por continuar sem subagentes e deixar o gate pendente. Não se aplicou exceção solo ao Context Firewall. `reviewer: null`, veredito `PENDING`, rodada 0 e contadores zerados registram a ausência de parecer independente válido. |
| Submissão futura | Entregar ao crítico em contexto independente só o caminho, snapshot e SHA-256 validados, requisitos originais e adapters R-043. Conferir o hash do parecer, atualizar a contagem com achados identificados e só então abrir o HITL. |

## Decisão do mantenedor em 2026-12-05

O mantenedor confirmou em conversa que o plano da Onda 1 e início da implementação foi revisado e aprovado. Snapshot do DRAFT aprovado: 62f743af89a38b1ac11ac20f1d6dada6d39de373fb97251505f8978b4b07a9a6. Essa decisão registra a revisão informada e o HITL; os metadados de parecer independente permanecem sem atribuição de rodada ou identidade não comprovada.

## Evidências de execução

- GR-09: regressão RED reproduziu `canAdvance: true` para assessment consultivo. A guarda exige pipeline registrada e etapa compatível, preservando o endpoint consultivo.
- GR-05/GR-14: o MCP compõe o molde estruturado e YAML da projeção autorizada. A preparação v1 liga a escolha à tentativa existente por CAS; consulta e replay não redistribuem autorização. A reentrada técnica preserva a identidade e observa o digest vigente.
- GR-15: os campos de motivo são aditivos. O Stop Hook rejeita forma inválida; o MCP decide aplicabilidade e preserva a transição `receipt_not_done` distinta de deriva verificada. Recibos `failed` legados mantêm diagnóstico livre não vazio.
- Verificações locais de consumidores: Gateway (86 testes), Headless Runner (55) e exportação do Copilot Core com prova explícita do schema e equivalência objeto/YAML de uma alternativa selecionada.
- O precedente de CI do merge #114 é baseline. O PR incremental deve registrar o próprio resultado nas duas plataformas. Homologação nativa de IntelliJ/VS Code e parecer pós-execução independente são evidências separadas. Não inferir execução única de ferramenta nativa a partir do harness stdio.

A aprovação registra as instruções dadas pelo mantenedor em conversa. A campanha permanece opt-in e o cutover continua fora desta entrega. O resultado de atribuição do Gateway foi inicialmente RED; o novo teste também cobre agente não autorizado, bloqueio legítimo sem avanço e preservação do agente principal no template.

### Extensão territorial aprovada pelo mantenedor — T-15

Em 2026-12-05, o mantenedor autorizou exclusivamente a edição de `deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py` e `deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py` para corrigir e testar a atribuição de receipts de alternativas no Gateway. A prova prévia reproduziu receipt legítimo de `@code-review` registrado com o agente principal `@arch-advisor` e modo `geral`. Preservar os controles de sessão e autorização existentes. A alteração deve validar a conclusão usando o destinatário efetivo já autorizado, gravar a mesma identidade e manter a pipeline canônica intacta. Não adotar lifecycle MCP v1 no Gateway.


## Revisão corretiva do PR #115 — W1-01 a W1-07

Base da revisão: `74359b9f2cb83a0faefcec93708e99de9cd9fa44`. A autorização humana original, a extensão de território para o Gateway e os limites da Onda 1 foram preservados. A inspeção abaixo é do executor para encaminhamento pós-execução; não registra aprovação independente, preflight retroativo ou rodada de crítica. O resultado anterior REQUEST_CHANGES é a avaliação informada pelo mantenedor.

| Finding | Causa raiz | Correção e arquivo | Regressão | Resultado observado | Limitação residual |
| --- | --- | --- | --- | --- | --- |
| W1-01 | O MCP validava itens de delta apenas como strings, contrariando o schema. | Aceitar registro canônico com caminho e descrição objetiva, preservando caminho string legado; usar normalização do Stop Hook. `tools/hooks/receipt_mcp.js:1212`. | `test_receipt_template_plan_and_canonical_mutation_progression`, incluindo objetos modificados/criados, strings legadas, campos ausentes, tipos, sentinelas, placeholders e progressão real. | Legado e v1 progridem com mutação legítima. A materialização DRAFT também progride. | A prova confirma o delta declarado e o progresso mecânico, sem afirmar extensão de autoridade física territorial. |
| W1-02 | Apenas a presença literal do marcador era rejeitada; sentinelas podiam ocupar campos aplicáveis. | Verificar aplicabilidade de artefato, plano e gate, texto de campos obrigatórios e estrutura de delta e contratos. `tools/hooks/receipt_mcp.js:1677`. | `test_receipt_done_rejects_applicable_placeholders_and_invalid_values` e progressão canônica. | Rejeita omissão, null, sentinelas, tipo e objeto aninhado inválidos. Casos legítimos read-only, mutação, materialização e revisão passam. | O recibo não é a autoridade de aprovação do host. |
| W1-03 | O molde considerava só escrita/materialização, omitindo revisão e verificações read-only sujeitas ao plano. | Mesma política no molde e na conclusão. Reaproveitar referência registrada e referência da materialização aceita pelo kernel; desconhecido aplicável fica pendente. `tools/hooks/receipt_mcp.js:1188`, `:1220` e `:1330`. | `test_receipt_template_plan_and_canonical_mutation_progression` nos workflows Bug Fix e Governance Maintenance; revisão rejeita referência divergente. | Plan Critic, mutação e revisão pós-execução recebem o plano da etapa pertinente. | A confirmação documental do Bug Fix é uma prova controlada de host seguida do compilador e validador reais. |
| W1-04 | Matriz não reconhecia preflight do Plan Critic e usava agentes isolados para a revisão de conformidade. | Derivar contexto de contrato efetivo, papel de revisão, etapa anterior de execução, gate, requisito técnico e Graph-First. Separar diagnóstico declarado de transição. `tools/hooks/receipt_mcp.js:1554`. | Progressão canônica, `test_mcp_graph_policy_enforces_receipt_and_prerequisite` e `test_mcp_requires_prepared_technical_context_for_the_bound_dispatch`. | Plan Critic, Code Review, Agent Auditor, Developer e fases técnicas/estruturais são avaliados no contexto correspondente. | Declaração não atesta deriva física nem aprovação. |
| W1-05 | A prova do Gateway só demonstrava seu filtro de status. | Exercitar a forma compartilhada no Stop Hook/MCP, e a seleção e recibo executados no Core exportado. `tools/hooks/validate_step_receipt.js:523`, `tests/operational_flow/test_stop_hook_receipt_validator.py:2232` e `:2342`. | `test_stop_preserves_legacy_and_structured_receipts`, `test_exported_core_preserves_structured_and_legacy_receipt_contract`, suítes Headless (55) e Gateway (87). | Consumidores de campos rejeitam forma inválida e combinação done/negativo. Gateway mantém atribuição correta e não avança com negativo; Runner valida os campos compartilhados que consome. | Runner/Gateway não consomem a estrutura de transição MCP v1 nem validam o catálogo declarativo de motivos. Bundle não homologa IDE nativa. |
| W1-06 | A matriz de motivos não tinha prova por contexto nem uso explícito de motivo estruturado no Root. | Provar os nove códigos em etapas reais e suspensão/replay v1. Root prefere o código estruturado validado de alvo divergente e preserva a leitura legada. `tools/hooks/receipt_mcp.js:1554` e `.github/agents/agent-root.agent.md:23`. | Progressão canônica parametrizada, `test_receipt_block_reason_policy_preserves_suspension_and_provenance` e regressões Graph-First/entrega técnica. | Rejeições preservam estado; negativo válido não avança; a declaração de deriva não substitui a prova do kernel. | Retorno efetivo do Root nas IDEs depende de homologação nativa. |
| W1-07 | Parte dos critérios se apoiava em seletores sem testes e em provas incompletas dos caminhos de molde e reserva. | Reconciliar comandos com testes existentes e verificar todos os envelopes; testar duas escolhas distintas sob CAS. `tests/operational_flow/test_stop_hook_receipt_validator.py:2204`, `:2388` e `:2842`. | `test_initial_handoff_and_complete_omit_intermediate_preparation`, consulta legada/v1, preparo explícito, conclusão candidata/preparada e integração Graph-First. | Seis caminhos cobertos por equivalência objeto/YAML; uma reserva vence; guards de reinício, histórico, suspensão e hidratação preservados. | Garantia demonstrada pelo CAS do MCP; não equivale a execução única de efeito nativo. |

Os 17 comandos de verificação coletaram testes. A suíte local de governança e exportação aprovou 107 testes. A prova nativa de CodeGraph passou no checkout local, incluindo a rejeição de referências de outro alvo e coexistência indevida de referência com evidência inline. Governance Sync passou em check e gate, com cobertura documental PARTIAL.

**Conformidade pós-execução do executor.** N1 conferido contra a allowlist e o registro de autorização adicional do Gateway. N2 preserva T-01 a T-17 e usa seletores coletáveis. N3 preserva opt-in, isolamento legado, CAS, SQLite e fronteiras Graph-First/Capability-First, com verificação independente pós-execução pendente. O plano fica em `REVIEW_PENDING` e o PR em draft; homologação nativa e cutover são gates separados.

### Extensão territorial W1-09 aprovada pelo mantenedor

Em 2026-12-05, o mantenedor autorizou a alteração de `tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py` e `tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py` exclusivamente para partilhar e testar a forma dos motivos estruturados no contrato Python já usado pelo Gateway e pelo Runner. A extensão não altera transições, política Graph-First ou autoridade de execução dos adapters.


## Revisão residual W1-08 a W1-10

Base revisada `26670f244cb564848a534525eb5ae9b94541c19c`. O resultado técnico comunicado pelo mantenedor foi 9,2/10 e REQUEST_CHANGES. A aprovação humana e os limites anteriores permanecem. A alteração segue em `REVIEW_PENDING` para o parecer pós-execução independente.

| Finding | Causa raiz | Correção e código | Prova | Resultado local | Limitação residual |
| --- | --- | --- | --- | --- | --- |
| W1-08 | A capacidade mutativa obrigava um artefato mesmo quando uma condição canônica desobrigava escrever. | A regra compartilhada reconhece apenas as seis condições canônicas. Exige código correspondente, verificação registrada, listas vazias e artefato N/A. Confere ordem de teste quando observada e exige RED concluído com alterações para dispensar autoria pós-implementação. Plano, gate, modo e demais guardas permanecem. `tools/hooks/receipt_mcp.js:1201` e `:1228`. | `test_conditional_stage_without_new_artifact_uses_canonical_condition`, 14 combinações legado/v1, incluindo etapa obrigatória. Provas adicionais de materialização, CAS e hidratação. | 20 testes focados passaram. Avanço real depois de confirmar a condição, com negativas de falta de verificação, mudanças declaradas, condição indevida e plano/gate inválidos. | Os testes isolam etapas dos moldes canônicos e modelam a confirmação estrutural anterior quando ela está fora do recorte; compilação, gate e validação do recibo continuam reais. Diagnóstico declarado não comprova efeito físico do host. |
| W1-09 | O Gateway podia concluir etapa com `status: done` e motivo negativo apesar de identidade e delta válidos. | Validar estrutura em `receipt_matches_dispatch` no kernel Python comum, alinhada ao validador que MCP e Stop Hook já compartilham. Manter o vínculo do agente efetivo. `tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py:335`. | `test_gateway_graph_receipt_attributes_completion_to_authorized_alternative` e `test_shared_python_receipt_rejects_contradictory_block_fields`. | RED no Gateway para done contraditório, GREEN após correção. Gateway 29 e Runner 63 testes locais. Receipts negativos sem avanço e positivos legados continuam cobertos. | O Runner usa conclusão tipada; os adapters não recebem reserva, CAS ou SQLite do lifecycle MCP. O kernel Python valida estrutura, sem copiar o catálogo contextual. |
| W1-10 | O molde pré-preenchia referência pendente mesmo quando a evidência inline, uma lista ou um skip legítimo era a forma aplicável. | O molde deixa as opções livres de valores de exemplo. A orientação YAML indica a escolha válida, e a conclusão rejeita combinar skip e evidência. Kernel existente verifica ordem, escopo, digest, IDs e formas incompatíveis. `tools/hooks/receipt_mcp.js:1287` e `:1732`. | Provas nativas de referência e inline em `test_lifecycle_preserves_native_graph_evidence_after_rejected_scope_and_restart`, `test_graph_first_optional_template_accepts_authorized_skip` e `test_graph_first_kernel_accepts_ordered_multiple_evidence`. | Cinco testes Graph-First passaram localmente, incluindo positivos, negativos e equivalência objeto/YAML. | A prova de lista exerce ordenação/cardinalidade no kernel com o verificador injetado da fixture; referência e inline foram verificadas com CodeGraph nativo. Nenhuma homologação de IDE ou cutover resultou desses testes. |

Revisão territorial do executor: os arquivos tocados nesta correção pertencem à allowlist, incluindo a extensão W1-09 aprovada e registrada acima. Preservados W1-01 a W1-07, identidade, histórico, CAS, SQLite, `hydrationOnly`, opt-in e orçamento do Root. Não foi emitido parecer independente nem declarada homologação nativa.
