---
title: Graph-First Evidence Delivery
status: APPROVED
approved: true
approved_at: '2026-12-03'
author: '@codex'
plan_type: implementation
created_at: '2026-12-03'
tier: full
plan_ref: docs/plans/implementation/20261203-061500-governance-maintenance-graph-first-evidence-delivery.md
related-planning-doc: docs/plans/implementation/20261203-040645-governance-maintenance-graph-first-evidence-propagation.md
parent_plan_ref: N/A — plano raiz
session_id: sess-20261203-graph-evidence-delivery
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-20261203-graph-evidence-delivery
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
rollback_plan: Reverter em conjunto o contrato de despacho, as dependências de etapa e a validação associada.
allowed_files:
- docs/plans/implementation/20261203-061500-governance-maintenance-graph-first-evidence-delivery.md
- .github/agents/agent-root.agent.md
- .github/agents/workflows/pipeline-templates.json
- .github/agents/workflows/invariantes-e-protocolos.md
- .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
- .github/skills/handoff-governance/SKILL.md
- .github/skills/handoff-governance/references/perfis-execucao-ide.md
- docs/agent-context/graph-first-evidence.md
- tools/hooks/receipt_mcp.js
- tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py
- tools/headless-governance-runner/src/governance_runner/routing/model.py
- tools/headless-governance-runner/src/governance_runner/routing/state_machine.py
- tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
- tools/headless-governance-runner/src/governance_runner/runner/use_cases.py
- tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
- tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py
- deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
- deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
- tests/bootstrap/test_graph_first.py
- tests/governance_audit/test_export_bundle.py
- tests/governance_audit/test_pipeline_templates.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- CHANGELOG.md
---

# Graph-First Evidence Delivery

Base do PR #93 em develop: 21f5566. Este plano mantém o desenho de projeção
compartilhada e cobre as dependências por etapa e a entrega no SDK headless.

| Achado revalidado | Correção prevista |
| --- | --- |
| A confirmação depende de quatro slugs fixos. | Declarar dependências de produtores no molde canônico, resolvidas pelo compilador por workflow, etapa e lote. O codemod depende do blast radius do lote correspondente. A paridade depende dos deltas incrementais pertinentes de todos os lotes. Etapas independentes continuam sem exigir confirmação. |
| O resumo pode conter só metadados e aceitar confirmação por ID. | Selecionar um mínimo de fatos pertinente ao modo e aos seletores a partir da prova aceita, antes de montar o despacho. Anexar automaticamente o trecho indispensável ao payload e bloquear a etapa dependente quando o mínimo faltar ou exceder o orçamento. Vincular o recibo à identidade do despacho factual, verificada pelo validador de cada superfície. IDs ou páginas opcionais não substituem esse mínimo. |
| A chave por projeto e modo colapsa escopos distintos. | Manter as provas complementares por escopo, seletores, snapshot, lote e dependência. Suprimir duplicatas por ID e versões equivalentes apenas quando a cobertura e os limites forem compatíveis. |
| O status da consulta pode prevalecer sobre a conclusão do validador. | Preservar os vereditos semânticos no estado e na projeção. Cobrir status complete com veredito inconclusivo e a combinação multimodo. Preservar RCA read-only e bloquear etapas dependentes conforme a política existente. |
| Gateway depende de comando manual para o que foi truncado e headless só expõe interfaces. | Resolver os fatos indispensáveis na projeção compartilhada e usar o mesmo contrato no task da IDE, no transporte existente do SDK headless e no prompt do Gateway. Preservar a consulta paginada para detalhes adicionais sem aumentar ferramentas ou exigir persistência. |

## Critérios de implementação

1. **Invalidação transitiva.** Vincular as aceitações consumidoras às provas
   obrigatórias que fundamentaram o despacho. Após replanejamento, revalidar
   compatibilidade de produtor, escopo, seletores, lote, snapshot e conteúdo.
   Invalidar as dependências afetadas em cadeia e preservar os demais recibos.
   Se uma mutação já executada depender de prova invalidada, preservar o
   histórico e os efeitos, suspender o avanço afetado e tratar a revalidação ou
   revisão pelo fluxo e gates existentes. A invalidação nunca reenfileira
   automaticamente a mutação.
2. **Dependências condicionais.** Resolver as dependências sobre as etapas
   efetivamente compiladas por perfil, impactos, escopo e lote, usando as
   condições e o nível do requisito do produtor. Um produtor legitimamente
   omitido ou opcional não cria sozinho uma dependência obrigatória. Uma etapa
   que de fato exija evidência obrigatória fica bloqueada se o produtor aplicável
   estiver pendente ou a prova faltar. Preservar workflows não estruturais e a
   contingência de RCA read-only para tentativa verificável inconclusiva.
3. **Mínimo factual.** Derivar suficiência dos formatos existentes do coletor,
   dos seletores exigidos e da decisão da etapa. Exemplos: blast radius por
   símbolo ou dependências por arquivo alvo para codemod, `changed_files` e
   mudanças em símbolos ou dependências pertinentes para delta, e vínculos e
   participantes para federação. Um resultado vazio só é conclusivo quando
   o modo e o formato o admitem e a cobertura valida os seletores. Tratar
   separadamente ausência de fatos, truncamento e inconclusão semântica.
   Selecionar os fatos essenciais antes dos metadados secundários. Completar o
   mínimo indispensável a partir da prova aceita antes de montar o payload.
   Se o mínimo não couber no orçamento, sinalizar o bloqueio da etapa
   dependente. Manter paginação para detalhes adicionais.
4. **Identidade da entrega.** Vincular a confirmação ao trace, `step_id`,
   agente efetivo, `handoff_seq`, conjunto de `evidence_ids` e digest canônico
   do conteúdo factual disponibilizado. Resolver a identidade no despacho
   efetivo, inclusive para agente alternativo autorizado. Usar o estado
   canônico da entrega vigente e rejeitar combinação incorreta, digest
   divergente ou confirmação anterior ao replanejamento. A confirmação cobre
   o conteúdo disponibilizado e a declaração de consumo do especialista.
5. **Migração por lotes.** Cada codemod recebe o blast radius do seu lote.
   Como `testes_paridade` roda depois do conjunto de lotes, ele recebe o mínimo
   pertinente de cada delta incremental aceito, inclusive quando um snapshot
   de um lote anterior já for histórico. Preservar a ordem do pipeline, o
   isolamento entre lotes, a baseline original e o Structural Impact Gate
   acumulado. O delta acumulado não substitui a cobertura individual exigida
   pela paridade.
6. **Transporte headless e verificação na IDE.** Integrar o payload ao
   transporte SDK existente, preservando os casos de uso e as permissões
   read-only. Exercitar o envio efetivo ao transporte usado pelo adaptador.
   Separar essa paridade de contrato da execução operacional dos dez
   workflows. Para a IDE, testar a resposta do MCP e o contrato do task.
   Registrar inspeção real do task de `run_subagent` e bloqueio pré-execução
   pelo host apenas se houver verificação direta dessa capacidade. Os testes
   locais do protocolo não comprovam comportamento do host.
7. **Orçamento e performance.** Manter inicialmente os limites existentes de
   4.800 bytes de projeção JSON e páginas de 2.048 caracteres. Reusar recibos
   aceitos, deduplicar provas equivalentes e aplicar progressive disclosure.
   A montagem do despacho não executa o CodeGraph novamente. Medir bytes do
   contexto efetivo por superfície, chamadas adicionais de hidratação e
   impacto operacional no fluxo, incluindo orçamento insuficiente e lotes
   combinados. Aplicar os limites de contexto já vigentes em cada cliente.

## Sequência de implementação

1. Resolver dependências no compilador compartilhado, revisar a retenção de
   recibos em replanejamento e preservar o veredito semântico por prova quando
   disponível. Propagar a invalidação apenas pelas dependências atingidas e
   proteger as mutações já realizadas.
2. Adequar a projeção aos mínimos factuais por modo e etapa, incluindo a
   paridade multilote. Vincular a entrega vigente ao recibo e manter a
   recuperação paginada no mecanismo existente.
3. Transportar o contexto necessário no task definido pelo contrato da IDE,
   no envio do SDK headless e no prompt do Gateway. Sincronizar molde, schema
   e documentação. Preservar SSOT, Flat Delegation, Zero Discovery, Least
   Tools, Context Mode, consentimento R-009 e os gates R-011, R-060, R-064,
   R-065 e R-068, além dos controles R-048, R-050 e R-055 já vigentes.
   Reusar os componentes atuais, sem novo executor, agent, MCP, motor ou
   orquestrador.

## Validação obrigatória

| Critério | Casos positivos e negativos |
| --- | --- |
| Invalidação transitiva | Preservar recibos compatíveis. Substituir uma prova por versão incompatível e demonstrar a invalidação de consumidor e dependente indireto. Preservar o registro de etapa mutativa já realizada e comprovar que ela não retorna à fila. |
| Dependências condicionais | Cobrir produtor ativo e obrigatório, produtor omitido por perfil, impacto ou escopo, produtor opcional, workflow não estrutural e RCA read-only. Rejeitar etapa dependente com prova obrigatória ausente ou inconclusiva fora da contingência. |
| Mínimo factual | Aceitar resultado vazio com cobertura conclusiva e rejeitar ausência de fatos, truncamento do mínimo ou inconclusão semântica apesar de status técnico completo. Preservar provas complementares do mesmo projeto e modo, recuperando inline apenas o necessário para o payload. |
| Identidade da entrega | Aceitar confirmação da entrega vigente para o agente autorizado. Rejeitar IDs trocados, digest alterado, sequência incorreta, agente diferente e reaproveitamento de confirmação anterior ao replanejamento. |
| Migração | Capturar o blast radius de cada lote no payload do Developer e os deltas pertinentes de múltiplos lotes no payload do Test Engineer. Rejeitar delta ausente ou de lote incompatível. Validar ordem, baseline original e gate acumulado. |
| Superfícies | Verificar contrato e payload via MCP JSON-RPC, configuração do task da IDE, envio efetivo pelo adaptador headless com permissões read-only e prompt enviado pelo Gateway. Rejeitar despacho incompatível ou hidratação insuficiente nos pontos sob controle do runtime. Reportar separadamente eventual inspeção no host Copilot IDE. |
| Orçamento e performance | Medir o contexto efetivamente transportado e as chamadas de hidratação com provas inline e grandes. Verificar o planejamento dentro do limite, o bloqueio controlado quando o mínimo não cabe e ausência de novas consultas CodeGraph para montar o despacho. |

Executar as suítes impactadas e os quality gates, com regressão dos dez
workflows nos perfis FAST, STANDARD e STRICT. Registrar bytes, chamadas e
limitações junto aos resultados. Distinguir a validação da estrutura compilada
dos workflows da execução operacional disponível em cada cliente.

## Revisão direta

Materializar o mínimo factual na projeção compartilhada mantém a paginação
como aprofundamento e evita redescobrir provas. A dependência por etapa
permite revalidar os consumidores certos e preservar aceites compatíveis.
A proteção de mutações já realizadas exige preservar histórico e tratar
incompatibilidades em um gate existente. O SDK headless permanece dentro de
seus casos de uso, e a verificação do protocolo MCP permanece separada de
eventual inspeção da execução na IDE.
