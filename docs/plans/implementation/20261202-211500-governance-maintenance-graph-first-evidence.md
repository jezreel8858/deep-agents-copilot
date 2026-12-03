---
title: Graph-First Evidence-Driven Workflows
status: APPROVED
approved: true
author: '@codex'
plan_type: implementation
created_at: '2026-12-02'
tier: full
plan_ref: docs/plans/implementation/20261202-211500-governance-maintenance-graph-first-evidence.md
related-planning-doc: N/A
parent_plan_ref: N/A — plano raiz
session_id: sess-20261202-graph-first
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-20261202-graph-first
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
rollback_plan: Reverter o commit da etapa no branch isolado ou em PR de reversão após
  a integração.
allowed_files:
- docs/plans/implementation/20261202-211500-governance-maintenance-graph-first-evidence.md
- tools/bootstrap/graph_evidence.py
- tools/bootstrap/graph_policy.py
- tools/hooks/*
- tools/export_bundle.py
- tools/ci/resolve_scope.py
- tools/headless-governance-runner/src/governance_runner/routing/*
- tools/headless-governance-runner/src/governance_runner/execution_profile.py
- .github/schemas/*
- .github/agents/*.agent.md
- .github/agents/catalog.yaml
- .github/agents/routing-graph.yaml
- .github/agents/workflows.md
- .github/agents/workflows/*
- .github/skills/agent-contracts/references/*
- .github/skills/codegraph-optave-usage/*
- docs/agent-context/graph-first-evidence.md
- tests/bootstrap/*
- tests/operational_flow/*
- tests/governance_audit/test_pipeline_templates.py
- .a2a/agentcards/code-review.agentcard.json
- .a2a/agentcards/codegraph-engine.agentcard.json
- tools/headless-governance-runner/tests/routing_unit/*
- .github/workflows/ci-subprojects.yml
- CHANGELOG.md
approved_at: '2026-12-02'
---

# Graph-First Evidence-Driven Workflows

## Diagnóstico e escopo aprovado

Base develop 5722b89. CodeGraph 3.17.0. Cinco dos dez templates atuais incluem o agente estrutural. A suíte inicial de transições headless teve 11 testes aprovados. O PR #89 é independente desta entrega.

1. Usar as publicações do bootstrap como fonte de identidade e revisão. Reusar o provedor existente e acrescentar um contrato de evidências com estados de cobertura, comparação rastreável e persistência opt-in.
2. Estender templates, recibos, instruções de orquestração e transições headless. Aplicar o mesmo critério proporcional ao risco às dez trilhas. Preservar gates humanos, testes, segurança e escopo de mudança.
3. Verificar CodeGraph real com fixtures, prontidão e expiração de evidência, paridade mecânica e resultados de cache. Sincronizar a documentação e registrar cobertura observada.

## Aprovação e revisão

Aprovação humana explícita no chat em 2026-12-02. O solicitante autorizou materialização e revisão pelo Codex no mesmo chat. A revisão direta verifica confinamento por projeto, bloqueio para evidência obrigatória indisponível e preservação dos checkpoints. Os campos de parecer independente permanecem pendentes por refletirem as invocações efetivamente realizadas.
