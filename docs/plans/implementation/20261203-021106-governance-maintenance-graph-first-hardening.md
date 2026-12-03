---
title: Graph-First Operational Hardening
status: APPROVED
approved: true
approved_at: '2026-12-03'
author: '@codex'
plan_type: implementation
created_at: '2026-12-03'
tier: full
plan_ref: docs/plans/implementation/20261203-021106-governance-maintenance-graph-first-hardening.md
related-planning-doc: N/A
parent_plan_ref: N/A — plano raiz
session_id: sess-20261203-graph-first-hardening
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-20261203-graph-first-hardening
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
rollback_plan: Reverter a alteração por lote. Preservar as publicações e pins ativos durante rollback e limpeza.
allowed_files:
- docs/plans/implementation/20261203-021106-governance-maintenance-graph-first-hardening.md
- docs/agent-context/graph-first-evidence.md
- tools/bootstrap/graph_evidence.py
- tools/bootstrap/projects.py
- tools/bootstrap/storage.py
- tools/export_bundle.py
- tools/hooks/receipt_mcp.js
- tools/headless-governance-runner/src/governance_runner/routing/*
- tools/headless-governance-runner/tests/routing_unit/*
- deploy/local-chat-gateway/src/local_chat_gateway/knowledge_refresh.py
- deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
- deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
- deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
- deploy/local-chat-gateway/src/local_chat_gateway/session*
- deploy/local-chat-gateway/tests/integration/*
- deploy/local-chat-gateway/tests/unit/*
- .github/agents/*.agent.md
- .github/agents/catalog.yaml
- .github/agents/workflows.md
- .github/agents/routing-graph.yaml
- .github/agents/workflows/*
- .github/schemas/graph-evidence.schema.json
- .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
- tests/bootstrap/*
- tests/operational_flow/*
- tests/governance_audit/test_export_bundle.py
- tests/governance_audit/test_pipeline_templates.py
- tests/evals/test_routing_accuracy_evals.py
- CHANGELOG.md
---

# Graph-First Operational Hardening

Escopo relacionado ao [plano Graph-First anterior](20261202-211500-governance-maintenance-graph-first-evidence.md), com novo trace e aprovação próprios.

## Diagnóstico revalidado

A base `9fdfd3c` corresponde a `origin/develop` e tem a mesma árvore Git da branch local neste diagnóstico.

| Problema | Evidência no checkout |
| --- | --- |
| Snapshot e baseline | `published_snapshot` rejeita alterações locais. A identidade auxiliar usa nomes e revisões, e o delta seleciona `publication.previous`. O refresh aposenta gerações antigas. |
| Política estrutural | `resolve_scope` distingue `unknown` explícito de omissão. `requirement` usa `local` para dispensar delta antes de considerar impactos. JavaScript e Python vetam seletores de categorias documentais e cosméticas. |
| Recibos | O validador exige uma prova conclusiva para abrir a triagem seguinte. Ainda falta registrar uma tentativa verificável como contingência read-only. |
| Federação | O catálogo seleciona participantes e verifica revisões. As consultas estruturais e o delta ainda usam o projeto principal. |
| Execução | O headless valida o agente da fase antes de compilar. O Gateway persiste fases e chama a projeção; ainda precisa persistir o pipeline e validar seus recibos antes dos efeitos. |
| Migração | O template inclui inventário e validação estrutural, e a documentação descreve lotes e auditoria reversa sem garantias equivalentes na seleção das etapas. |

## Sequência e pontos de validação

1. **Working tree e pin (P0).** Reusar materialização e cópia consistente do SQLite existentes. Gerar inventário determinístico de arquivos indexáveis do Git, incluindo arquivos novos não ignorados, remoções e renomeações. Medir o conteúdo em staging isolado e revalidá-lo antes de aceitar a prova. Usar `codegraph build --db` na cópia incremental do índice. Testar remoção e rename no próprio motor e, se a cópia incremental não provar o resultado nesses casos, reconstruir o staging explicitamente. Usar as mesmas regras de confinamento e exclusão do bootstrap. Vincular pins a trace, plano aprovado, projeto, revisão e identidade do índice. Manter pins independentes da rotação de publicações, com limites, descarte seguro e persistência consentida. Testar baseline entre várias gerações, retomada, descarte e invalidação de cache por conteúdo.
2. **Compilador e recibos (P1).** Uniformizar `unknown` e omissão com projeto. Manter runtime, infraestrutura e flaky no fluxo de diagnóstico. Separar seletores de necessidade estrutural e tornar o impacto verificado independente de `kind: local`. Registrar tentativa inconclusiva com snapshot e proveniência verificáveis e liberar apenas a investigação read-only definida pelo compilador. Exigir evidência conclusiva antes de decisões dependentes e mutações. Conservar a evidência inicial como histórico e exigir prova atual na validação pós-alteração.
3. **Federação e migração (P1).** Derivar participantes dos vínculos publicados e autorizados, consultar os grafos correspondentes e registrar revisão, cobertura e blast radius por participante. Exigir delta dos repositórios modificados, vinculado à baseline e ao escopo de cada um. Na migração, manter inventário, Matriz De-Para, blast radius e validação por lote, auditoria reversa e verificação final, com reuso apenas de provas compatíveis. Sincronizar o template, o grafo e as projeções.
4. **Execução entre clientes (P1).** Selecionar o agente executável a partir da primeira etapa pendente compilada. Preservar a projeção documental das fases. Adaptar o estado do Gateway e seus guardas de efeito para reusar o mesmo compilador e validador, persistindo trace, IDs, recibos e aprovações. Garantir que dados antigos possam ser migrados ou reconstruídos sem aprovar etapas pendentes. Rodar as matrizes de dez workflows, CodeGraph nativo, MCP JSON-RPC e testes do Gateway e headless.

## Revisão direta antes do gate

A revisão direta local confirmou o uso de CodeGraph 3.17.0 e do comando incremental real, os pontos de leitura e gravação no Gateway e a dependência da geração anterior. Os casos críticos do plano são captura concorrente de arquivos, consistência entre prova e índice, recusa de pins forjados e preservação de gates antes de efeitos no Gateway. A verificação deve incluir caminhos com symlink fora da raiz, alteração de conteúdo mantendo nome, pin atravessando a rotação e tentativa de avanço com evidência parcial. Os campos de parecer independente refletem que a revisão foi feita diretamente neste chat.

Aprovação humana explícita registrada no chat em 2026-12-03.
