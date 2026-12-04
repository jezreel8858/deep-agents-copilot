---
title: Enforcement Graph-First no pipeline compartilhado
status: APPROVED
approved: true
plan_type: implementation
tier: full
author: '@codex'
created_at: '2026-12-04'
workflow: WORKFLOW-BUG-FIX
workflow_id: WORKFLOW-BUG-FIX
baseline_commit: 9f852f3caddb04f0a2c24b1529f8f4e125905c79
review_verdict: PASS_WITH_NITS
review_rounds: 1
reviewer: '@codex'
rollback_plan: Reverter o commit da correção e reiniciar o MCP com o bundle correspondente.
plan_ref: docs/plans/implementation/20261204-175100-workflow-bug-fix-graph-first-pipeline-enforcement.md
allowed_files:
  - '.github/agents/agent-router.agent.md'
  - 'docs/agent-context/graph-first-evidence.md'
  - 'tools/hooks/receipt_mcp.js'
  - 'tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py'
  - 'tools/headless-governance-runner/src/governance_runner/routing/state_machine.py'
  - 'tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py'
  - 'deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py'
  - 'deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py'
  - 'deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py'
  - 'tests/bootstrap/test_graph_first.py'
  - 'tests/operational_flow/test_stop_hook_receipt_validator.py'
  - 'docs/plans/implementation/20261204-175100-workflow-bug-fix-graph-first-pipeline-enforcement.md'
---

Aprovação humana registrada na conversa. O usuário autorizou a materialização e a revisão pelo executor em modo solo. A revisão identificou o limite da IDE nativa: apenas chamadas ao MCP podem ser validadas pelo MCP.

## Diagnóstico e implementação

| Finding | Estado na base | Causa e correção | Evidência prevista |
| --- | --- | --- | --- |
| F01 | CONFIRMED | Vincular resolução e avaliação no MCP por trace de uso inicial, verificar o registro e preservar o projeto na recompilação. | Testes stdio com omissão, alteração, replay e isolamento. |
| F02 | CONFIRMED | Normalizar exceções por tipo e evidência de escopo no compilador compartilhado. Grounding obrigatório precede triagem em projeto de código conhecido. | Matriz por perfil, símbolos, seletores, impactos e exceções. |
| F03 | CONFIRMED | Projetar o modo efetivo no contrato de capacidade e preservar operações federadas adicionais. | Verificar despacho, skills e rejeição de recibos com modo incompatível. |
| F04 | CONFIRMED | Preservar triagem preliminar com identidade histórica e exigir nova triagem após o grounding. | Exercitar recebimento, replanejamento, continuidade do trace e despacho. |
| F05 | CONFIRMED | Estender cobertura do fluxo de host além da compilação com escopo pronto. | Testes do MCP, Runner, Gateway, exportação e workflows canônicos. |

O gate humano, a evidência, a baseline e as permissões de escrita continuam no pipeline autorizado.
