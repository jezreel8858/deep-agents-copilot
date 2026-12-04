---
title: Aditivo Graph-First F06 a F09
status: COMPLETED
progress: 100
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_reviewer: '@code-review'
post_exec_reviewed_at: '2026-12-04'
approved: true
plan_type: implementation
tier: full
author: '@codex'
created_at: '2026-12-04'
workflow: WORKFLOW-BUG-FIX
workflow_id: WORKFLOW-BUG-FIX
baseline_commit: 33e549633461603cbf3ecd3d23454014106016af
session_id: sess-01a24228-4658-7130-80e2-102fb061209a
workflow_trace_id: wf-20261204-175100-graph-first-enforcement
review_verdict: PENDING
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
rollback_plan: Reverter a implementação aditiva e reiniciar o MCP com o bundle correspondente.
parent_plan_ref: docs/plans/implementation/20261204-175100-bug-fix-graph-first-pipeline-enforcement.md
plan_ref: docs/plans/implementation/20261204-182500-bug-fix-graph-first-aditivo-f06-f09.md
allowed_files:
  - '.github/agents/agent-router.agent.md'
  - '.github/agents/debugger.agent.md'
  - 'docs/plans/implementation/20261204-175100-bug-fix-graph-first-pipeline-enforcement.md'
  - 'docs/plans/implementation/20261204-182500-bug-fix-graph-first-aditivo-f06-f09.md'
  - 'docs/agent-context/graph-first-evidence.md'
  - 'tools/hooks/receipt_mcp.js'
  - 'tools/bootstrap/graph_evidence.py'
  - 'tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py'
  - 'tools/headless-governance-runner/src/governance_runner/routing/model.py'
  - 'tools/headless-governance-runner/src/governance_runner/routing/state_machine.py'
  - 'tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py'
  - 'deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py'
  - 'deploy/local-chat-gateway/src/local_chat_gateway/session_store.py'
  - 'deploy/local-chat-gateway/src/local_chat_gateway/checkpoint_engine.py'
  - 'deploy/local-chat-gateway/tests/integration/test_governance_phase5.py'
  - 'deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py'
  - 'deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py'
  - 'tests/bootstrap/test_graph_first.py'
  - 'tests/evals/test_routing_accuracy_evals.py'
  - 'tests/operational_flow/test_stop_hook_receipt_validator.py'
---

Aprovado pelo usuário na conversa para execução solo. A revisão preparatória registrou a ausência de identidade confiável por chamada no MCP stdio nativo e a necessidade de manter uma exceção vinculada ao escopo confirmado. Revisão pós-execução segregada é registrada separadamente.

- F06. Correlacionar o projeto ao contexto autorizado pelo host, sem estado implícito. Na IDE nativa, preservar a descoberta preliminar e o bloqueio da etapa dependente quando a identidade foi omitida.
- F07. Separar classificação declarada e confirmação confiável de escopo. O valor da classificação isolada não autoriza retirar o grounding.
- F08. Tratar a observação como hipótese de replanejamento e requerer os fatos verificáveis no provedor existente.
- F09. Cobrir regressões nas três integrações, validar os dez workflows e o bundle e documentar o roteiro manual do Copilot IntelliJ.


A revisão de encerramento de F08 identificou F10 no mesmo escopo aprovado. A regressão cobre coleta inconclusiva quando há apenas resultados aproximados, contingência de leitura e replanejamento com seletor corrigido.

## Parecer pós-execução R-064

`@code-review` emitiu `PASS_WITH_WARNINGS` em 2026-12-04, sem findings bloqueantes, sobre o HEAD técnico `597de23476b904e42cc29c8f1585865855c66a12` do PR #113. O revisor conferiu os 20 arquivos do intervalo `33e5496..597de23` contra a allowlist aprovada. Confirmou a autoridade por host, a confirmação de exceções, a proveniência das observações e a recuperação F10. Reproduziu no CodeGraph real a tentativa inconclusiva, a contingência somente leitura, o bloqueio do planejamento e o replanejamento no mesmo trace com evidência exata. A homologação manual no Copilot IntelliJ continua pendente. O teste local mais amplo do provedor atingiu o limite de tempo. A reprodução dirigida e o Actions passaram.

A revisão independente executou 23 testes focados em MCP, headless e Gateway e conferiu o Governance Sync sem divergências e os checks do HEAD em Linux e Windows. [Routing Quality Gate](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47403670507) · [CI de subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47403669954)
