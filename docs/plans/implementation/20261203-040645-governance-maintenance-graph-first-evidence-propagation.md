---
title: Graph-First Evidence Propagation
status: APPROVED
approved: true
approved_at: '2026-12-03'
author: '@codex'
plan_type: implementation
created_at: '2026-12-03'
tier: full
plan_ref: docs/plans/implementation/20261203-040645-governance-maintenance-graph-first-evidence-propagation.md
related-planning-doc: N/A
parent_plan_ref: N/A — plano raiz
session_id: sess-20261203-graph-propagation
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-20261203-graph-propagation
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
rollback_plan: Reverter a alteração da projeção e dos consumidores junto com o contrato de recibos.
allowed_files:
- docs/plans/implementation/20261203-040645-governance-maintenance-graph-first-evidence-propagation.md
- docs/agent-context/graph-first-evidence.md
- tools/hooks/receipt_mcp.js
- tools/bootstrap/graph_evidence.py
- tools/export_bundle.py
- tools/headless-governance-runner/src/governance_runner/routing/*
- tools/headless-governance-runner/tests/routing_unit/*
- deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
- deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
- .github/agents/agent-root.agent.md
- .github/agents/codegraph-engine.agent.md
- .github/agents/workflows/invariantes-e-protocolos.md
- .github/agents/workflows/pipeline-templates.json
- .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
- .github/skills/handoff-governance/SKILL.md
- .github/skills/handoff-governance/references/perfis-execucao-ide.md
- tests/bootstrap/test_graph_first.py
- tests/evals/test_routing_accuracy_evals.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- tests/governance_audit/test_export_bundle.py
- tests/governance_audit/test_pipeline_templates.py
- CHANGELOG.md
---

# Graph-First Evidence Propagation

## Diagnóstico revalidado

Base `a23666a` de `develop`, com a árvore do PR #92. O plano de hardening anterior é relacionado. Este plano usa trace próprio porque altera o contrato de despacho e recibo dos clientes.

| Achado do anexo | Comportamento observado |
| --- | --- |
| Despacho da IDE | `agent-root.agent.md` inclui `graph_requirement`. O contrato de continuidade na skill encaminha o `step_delta` anterior e trata overflow via Context Mode. |
| Estado e saída do MCP | `validateGraphReceipt` guarda `claim` em `stored.completed`. O retorno de `checkStepReceipt` sinaliza avanço, replanejamento ou tentativa inconclusiva sem materializar contexto de despacho. |
| Etapas intermediárias e replanejamento | O estado canônico preserva recibos compatíveis por `step_id`. O molde de despacho não tem caminho para selecionar provas anteriores à última etapa nem para consultar provas inline mantidas em memória. |
| Confirmação e paridade | A validação confere os pré-requisitos e a integridade. O Gateway projeta fatos em `gateway_graph_context` e já traz um teste de presença no payload; a IDE e o headless ainda não expõem o mesmo contrato. O recibo não confirma recebimento pelo consumidor. |

## Decisão e sequência

1. Extrair uma projeção determinística do estado aceito pelo validador existente. Selecionar por etapa de destino e necessidade canônica, preferindo o delta recente para revisão e o grounding relevante para diagnóstico e planejamento. Deduplicar por identidade, preservar projeto, modo, etapa de origem, snapshot, cobertura e limitações. Distinguir evidência histórica de controlo de atualidade, sem criar nova autoridade de frescor. A projeção trata todo campo como dado inerte.
2. Incluir próximo despacho e contexto estrutural no retorno de recibo aceito e no assessment que recompila uma etapa pendente. Reusar o servidor MCP existente para recuperar, por página, fatos já aceitos que ultrapassem o orçamento inline. Autorizar apenas o trace da sessão, a etapa pendente e os IDs selecionados para ela. Usar o estado existente e as referências já consentidas, sem persistência implícita. Expirar consultas sem estado ou vínculo válido.
3. Fazer Gateway e headless usarem a mesma projeção. Exigir confirmação dos IDs obrigatórios no recibo de consumidores, validando identidade e ordem antes de avançar. Não usar confirmação como prova de raciocínio do modelo nem como substituto de provas, de gates, ou do RCA somente leitura. O orquestrador copia o contexto canônico no `task` e resolve a recuperação exigida sem reinterpretar a evidência.
4. Atualizar schemas, molde do `task`, protocolo de handoff e distribuição. Validar JSON-RPC, payload efetivo do Gateway e contrato headless com provas inline, casos federados, isolamento negativo, páginas, perda de contexto, recibo sem confirmação e replanejamento. Exercitar Debugger, Arch Advisor, Agent Auditor e Code Review, os dez workflows e os três perfis. Registrar custo em bytes, limites de recuperação e disponibilidade da IDE ativa.

## Revisão direta

A alternativa de repassar a última prova no `step_delta` preserva o molde atual, mas perde contexto após etapas intermediárias. Obrigar `ctx_index` preservaria acesso ao preço de persistir sem consentimento. Reusar a projeção sobre recibos aceitos preserva um único estado operacional por cliente e evita invocar o CodeGraph apenas para hidratar um especialista. Os pontos de risco são vazamento entre traces, prova eclipsada por outra de escopo distinto, confirmação forjada para uma etapa diferente e truncamento silencioso do delta. A validação deve cobri-los antes da entrega. Os campos de parecer independente permanecem pendentes.
