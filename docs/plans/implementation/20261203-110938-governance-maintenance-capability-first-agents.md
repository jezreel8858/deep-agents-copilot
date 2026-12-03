---
title: Implementação Capability-First Agents — contratos, implantação e regressão
status: APPROVED
approved: true
author: '@codex'
plan_type: implementation
created_at: '2026-12-03'
plan_ref: docs/plans/implementation/20261203-110938-governance-maintenance-capability-first-agents.md
parent_plan_ref: docs/plans/architecture/20261203-104529-capability-first-agents.md
session_id: sess-20261203-104529-capability-first
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-20261203-104529-capability-first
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
baseline_commit: 64ef469ad2e67881ae2a34f464a17b94117c1b04
rollback_plan: Reverter por fronteira de contrato e regenerar derivados, preservando traces e políticas.
allowed_files:
- .a2a/agentcards/agent-auditor.agentcard.json
- .a2a/agentcards/agent-root.agentcard.json
- .a2a/agentcards/agent-router.agentcard.json
- .a2a/agentcards/agentcards.index.json
- .a2a/agentcards/arch-advisor.agentcard.json
- .a2a/agentcards/code-review.agentcard.json
- .a2a/agentcards/codegraph-engine.agentcard.json
- .a2a/agentcards/debugger.agentcard.json
- .a2a/agentcards/deep-search.agentcard.json
- .a2a/agentcards/developer.agentcard.json
- .a2a/agentcards/docs-engineer.agentcard.json
- .a2a/agentcards/governance-maintainer.agentcard.json
- .a2a/agentcards/plan-critic.agentcard.json
- .a2a/agentcards/pr-gatekeeper.agentcard.json
- .a2a/agentcards/security-reviewer.agentcard.json
- .a2a/agentcards/test-engineer.agentcard.json
- .githooks/pre-push
- .github/agents/README.md
- .github/agents/agent-auditor.agent.md
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- .github/agents/arch-advisor.agent.md
- .github/agents/catalog.yaml
- .github/agents/code-review.agent.md
- .github/agents/codegraph-engine.agent.md
- .github/agents/debugger.agent.md
- .github/agents/deep-search.agent.md
- .github/agents/developer.agent.md
- .github/agents/docs-engineer.agent.md
- .github/agents/governance-maintainer.agent.md
- .github/agents/plan-critic.agent.md
- .github/agents/pr-gatekeeper.agent.md
- .github/agents/routing-graph.yaml
- .github/agents/security-reviewer.agent.md
- .github/agents/test-engineer.agent.md
- .github/agents/workflows.md
- .github/agents/workflows/invariantes-e-protocolos.md
- .github/agents/workflows/pipeline-templates.json
- .github/prompts/agent-router.prompt.md
- .github/prompts/craft-prompt.prompt.md
- .github/prompts/implement.prompt.md
- .github/prompts/plan-lessons-harvester.prompt.md
- .github/prompts/plan.prompt.md
- .github/skills/agent-contracts/SKILL.md
- .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
- .github/skills/business-rules-governance/SKILL.md
- .github/skills/business-rules-governance/references/detailed-patterns-and-examples.md
- .github/skills/business-rules-governance/references/modo-business-rules.md
- .github/skills/handoff-governance/SKILL.md
- .github/skills/handoff-governance/references/detailed-patterns-and-examples.md
- .github/skills/handoff-governance/references/perfis-execucao-ide.md
- .github/skills/jira-writing-patterns/SKILL.md
- .github/skills/project-scanner/references/modo-binding.md
- deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
- deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
- deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
- deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
- deploy/local-chat-gateway/src/local_chat_gateway/telemetry.py
- deploy/local-chat-gateway/src/local_chat_gateway/turn_recorder.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
- deploy/local-chat-gateway/tests/unit/test_permission_policy.py
- docs/agent-context/ecosystem-bootstrap.md
- docs/agent-context/graph-first-evidence.md
- docs/architecture/model-profiles-allowlist.md
- docs/guides/synth-routing-eval-copilot-sdk-guide.md
- docs/plans/architecture/20261203-104529-capability-first-agents.md
- docs/plans/implementation/20261203-110938-governance-maintenance-capability-first-agents.md
- model-capabilities.yaml
- model-profiles.yaml
- tests/bootstrap/test_ecosystem.py
- tests/bootstrap/test_graph_first.py
- tests/bootstrap/test_protocol_extensions.py
- tests/context_insight_visualizer/test_agent_invocations.py
- tests/evals/agent_parity_cases.yaml
- tests/evals/evolution_pair_eval.py
- tests/evals/test_agent_parity_cases.py
- tests/governance_audit/test_catalog_modes.py
- tests/governance_audit/test_consolidacao_orfaos.py
- tests/governance_audit/test_model_allowlist_governance.py
- tests/governance_audit/test_otel_handoff_hydration_governance.py
- tests/governance_audit/test_pipeline_templates.py
- tests/governance_audit/test_sync_execution_protocol_invariants.py
- tests/model_profiles/test_capabilities.py
- tests/model_profiles/test_hierarchy_allowlist.py
- tests/model_profiles/test_local_profiles.py
- tests/model_profiles/test_restore.py
- tests/model_profiles/test_safety_and_resolver_reuse.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- tests/otel_langfuse/test_models.py
- tools/agent_protocol_sync/sync_execution_protocol.py
- tools/agent_router_return_sync/sync_router_return.py
- tools/agentcard_exporter/export_agentcards.py
- tools/bootstrap/__main__.py
- tools/bootstrap/cli.js
- tools/context-insight-visualizer/generator/extractor.py
- tools/context-insight-visualizer/hooks/record-subagent.js
- tools/context-insight-visualizer/schemas/insight-data.schema.json
- tools/export_bundle.py
- tools/headless-governance-runner/src/governance_runner/execution_profile.py
- tools/headless-governance-runner/src/governance_runner/routing/graph_loader.py
- tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py
- tools/headless-governance-runner/src/governance_runner/routing/handoff.py
- tools/headless-governance-runner/src/governance_runner/routing/model.py
- tools/headless-governance-runner/src/governance_runner/routing/router.py
- tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json
- tools/headless-governance-runner/src/governance_runner/routing/state_machine.py
- tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
- tools/headless-governance-runner/src/governance_runner/synth/agent_parity.py
- tools/headless-governance-runner/src/governance_runner/synth/evaluator.py
- tools/headless-governance-runner/src/governance_runner/synth/use_cases.py
- tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py
- tools/headless-governance-runner/tests/routing_unit/test_TC06_state_machine_illegal_transition.py
- tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py
- tools/headless-governance-runner/tests/routing_unit/test_graph_loader.py
- tools/headless-governance-runner/tests/routing_unit/test_handoff.py
- tools/headless-governance-runner/tests/routing_unit/test_smoke_end_to_end.py
- tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
- tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
- tools/hooks/receipt_mcp.js
- tools/hooks/validate_step_receipt.js
- tools/model_profiles/apply.py
- tools/model_profiles/capabilities.py
- tools/model_profiles/hierarchy.py
- tools/model_profiles/planning.py
- tools/model_profiles/resolver.py
- tools/model_profiles/restore.py
related-planning-doc: docs/plans/architecture/20261203-104529-capability-first-agents.md
tier: full
approved_at: '2026-12-03'
approved_by: Usuário — autorização expressa nesta conversa
independent_review_disposition: Dispensada expressamente pelo usuário nesta conversa, após explicação do gate
  pendente. Nenhum parecer emitido.
---

# Implementação Capability-First Agents

Plano de origem aprovado pelo usuário: [arquitetura Capability-First](../architecture/20261203-104529-capability-first-agents.md).
Baseline fixada: `64ef469ad2e67881ae2a34f464a17b94117c1b04`. A branch isolada é `codex/capability-first-agents`.

## Gate de entrada

A autorização expressa do usuário cobre a implementação da arquitetura. O parecer independente não foi emitido. A instrução vigente nesta conversa mantém router e subagentes desabilitados para esta execução. O preflight estrutural se limita à conferência documental. A mutação funcional depende dos gates R-064/R-065 aplicáveis, incluindo a prova Graph-First exigida para o lote.

A T-01 verifica a publicação do grafo, a cobertura, o SHA e os consumidores. Na preparação, o primeiro status retornou zero projetos registrados e zero grafos prontos, e a proposta inicial de binding retornou `BOOTSTRAP_INPUT_OR_STATE_INVALID`. A proposta de provisionamento explicitou ausência dos pacotes CodeGraph 3.17.0 e Context Mode 2.1.10 no checkout isolado. A configuração principal e a IDE do usuário ficam fora do alvo da recuperação.

## Execução incremental

As 22 unidades executivas e seu DAG estão no plano de arquitetura aprovado. Os blocos a seguir são a projeção do escopo dos lotes para o plano de implementação. Cada lote usa a decomposição, a verificação por unidade, a regra de serialização e o rollback da origem. Esta projeção preserva os 15 agentes, a configuração dos modelos e os controles existentes. A estrutura dos receipts e validação de clientes são capacidades de runtime, sem tratar modos como autorização.

Integração exige o comparativo das suites do SHA fixado, preservação dos dois checks herdados e decisão de integração aplicável. A homologação comportamental fica para o usuário no IntelliJ IDEA e não exige chamadas reais ou benchmark pago.

### T-01

```yaml
id: T-01
dependencies: []
target_files: []
allowed_files: []
verification_command: node tools/bootstrap/cli.js status --allow-root "<ROOT>" && node tools/bootstrap/cli.js
  dry-run --client idea --allow-root "<ROOT>" && python -m tools.bootstrap.graph_evidence collect --project
  "<ID>" --allow-root "<ROOT>" --mode context_grounding --mode impact_analysis --target-file tools/hooks/receipt_mcp.js
acceptance: Registro, configuração, revisão, geração e snapshot conferidos. Grounding e impacto com cobertura
  e participantes verificados em cada fronteira, incluindo consumidores. Verificar delta pós-mudança conforme
  o roteiro Graph-First. Diagnóstico ou código de saída isolado não equivale a prova.
rollback: Etapa somente leitura.
responsible: Planejamento e operação do workspace
producer_consumer_impact: Catálogo, contratos e grafo como entradas; inventário e evidências para os lotes.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-02

```yaml
id: T-02
dependencies:
- T-01
target_files:
- .github/agents/catalog.yaml
- .github/skills/agent-contracts/SKILL.md
- tests/governance_audit/test_catalog_modes.py
allowed_files:
- .github/agents/catalog.yaml
- .github/skills/agent-contracts/SKILL.md
- tests/governance_audit/test_catalog_modes.py
verification_command: python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py -q
acceptance: Defaults autorizados, skills referenciadas, aliases canônicos e transições verificáveis; entradas
  ambíguas são bloqueadas.
rollback: Reverter catálogo, contrato e validação juntos.
responsible: Governança e arquitetura
producer_consumer_impact: Catálogo é produzido; grafo, templates, runner e validação mantêm leitor compatível.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-03

```yaml
id: T-03
dependencies:
- T-02
target_files:
- .github/agents/routing-graph.yaml
- .github/agents/workflows/pipeline-templates.json
- .github/agents/workflows.md
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- tests/governance_audit/test_pipeline_templates.py
- tools/headless-governance-runner/src/governance_runner/execution_profile.py
- tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py
- .github/agents/workflows/invariantes-e-protocolos.md
- .github/skills/handoff-governance/references/perfis-execucao-ide.md
- .github/prompts/agent-router.prompt.md
- .github/prompts/plan.prompt.md
- .github/prompts/implement.prompt.md
- .github/prompts/craft-prompt.prompt.md
- .github/prompts/plan-lessons-harvester.prompt.md
allowed_files:
- .github/agents/routing-graph.yaml
- .github/agents/workflows/pipeline-templates.json
- .github/agents/workflows.md
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- tests/governance_audit/test_pipeline_templates.py
- tools/headless-governance-runner/src/governance_runner/execution_profile.py
- tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py
- .github/agents/workflows/invariantes-e-protocolos.md
- .github/skills/handoff-governance/references/perfis-execucao-ide.md
- .github/prompts/agent-router.prompt.md
- .github/prompts/plan.prompt.md
- .github/prompts/implement.prompt.md
- .github/prompts/craft-prompt.prompt.md
- .github/prompts/plan-lessons-harvester.prompt.md
verification_command: python -m pytest -n 0 tests/governance_audit/test_pipeline_templates.py tests/routing_gate
  -q && python -m pytest -c tools/headless-governance-runner/pyproject.toml -n 0 tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py
  -q
acceptance: Cada etapa governada produz um par, com modo explícito quando exigido; a seleção não duplica delegações.
rollback: Desativar a projeção nova mantendo a leitura legada durante a transição.
responsible: Roteamento e governança
producer_consumer_impact: Grafo, templates, perfil de execução e prompts produzem despacho para runner, gateway
  e IDE.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-04

```yaml
id: T-04
dependencies:
- T-03
target_files:
- tools/headless-governance-runner/src/governance_runner/routing/model.py
- tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json
- tools/headless-governance-runner/src/governance_runner/routing/graph_loader.py
- tools/headless-governance-runner/src/governance_runner/routing/router.py
- tools/headless-governance-runner/src/governance_runner/routing/state_machine.py
- tools/headless-governance-runner/src/governance_runner/routing/handoff.py
- tools/headless-governance-runner/tests/routing_unit/test_graph_loader.py
- tools/headless-governance-runner/tests/routing_unit/test_handoff.py
- tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py
- tools/headless-governance-runner/tests/routing_unit/test_TC06_state_machine_illegal_transition.py
- tools/headless-governance-runner/tests/routing_unit/test_smoke_end_to_end.py
allowed_files:
- tools/headless-governance-runner/src/governance_runner/routing/model.py
- tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json
- tools/headless-governance-runner/src/governance_runner/routing/graph_loader.py
- tools/headless-governance-runner/src/governance_runner/routing/router.py
- tools/headless-governance-runner/src/governance_runner/routing/state_machine.py
- tools/headless-governance-runner/src/governance_runner/routing/handoff.py
- tools/headless-governance-runner/tests/routing_unit/test_graph_loader.py
- tools/headless-governance-runner/tests/routing_unit/test_handoff.py
- tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py
- tools/headless-governance-runner/tests/routing_unit/test_TC06_state_machine_illegal_transition.py
- tools/headless-governance-runner/tests/routing_unit/test_smoke_end_to_end.py
verification_command: python -m pytest -c tools/headless-governance-runner/pyproject.toml -n 0 tools/headless-governance-runner/tests/routing_unit/
  -q
acceptance: Aresta, decisão, spec de etapa, estado e handoff preservam o mesmo modo do pipeline; modos indevidos
  e reenvios conflitantes bloqueiam.
rollback: Reverter schema, loader e consumidores como lote.
responsible: Runtime headless
producer_consumer_impact: Schema, loader e máquina de estados produzem despacho e handoff consumidos por recibos
  e telemetria.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-05

```yaml
id: T-05
dependencies:
- T-03
- T-04
target_files:
- tools/hooks/receipt_mcp.js
- tools/hooks/validate_step_receipt.js
- .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
- .github/skills/handoff-governance/SKILL.md
- deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
- deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- deploy/local-chat-gateway/tests/unit/test_permission_policy.py
allowed_files:
- tools/hooks/receipt_mcp.js
- tools/hooks/validate_step_receipt.js
- .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
- .github/skills/handoff-governance/SKILL.md
- deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
- deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- deploy/local-chat-gateway/tests/unit/test_permission_policy.py
verification_command: python -m pytest -n 0 tests/operational_flow/test_stop_hook_receipt_validator.py tests/bootstrap/test_graph_first.py
  -q && python -m pytest -c deploy/local-chat-gateway/pyproject.toml -n 0 deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
  -q
acceptance: Validação liga agent, modo, etapa, handoff, trace, escopo e evidência ao despacho; contrato e leitura
  legada preservam a semântica de step_delta.mode. Replays idênticos são idempotentes, conflitantes são recusados;
  contrato novo recusa receipt legado e IDs divergentes no Stop Hook e no gateway.
rollback: Reverter publicação, schema e verificadores juntos; preservar traces.
responsible: Runtime Governance Receipt e gateway
producer_consumer_impact: Despacho e estado autoritativo alimentam stop-hook, validador e gateway.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-06

```yaml
id: T-06
dependencies:
- T-02
- T-05
target_files:
- .github/agents/catalog.yaml
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- .github/skills/handoff-governance/references/detailed-patterns-and-examples.md
- tests/governance_audit/test_catalog_modes.py
allowed_files:
- .github/agents/catalog.yaml
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- .github/skills/handoff-governance/references/detailed-patterns-and-examples.md
- tests/governance_audit/test_catalog_modes.py
verification_command: python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py tests/routing_gate
  -q
acceptance: Só entram as skills comuns e do modo autorizado; seleção e skills não ampliam ferramentas ou dados
  acessíveis.
rollback: Reverter seleção e projeção em conjunto.
responsible: Governança de contexto e skills
producer_consumer_impact: Catálogo produz referências; despacho e cliente consomem subconjunto autorizado.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-07

```yaml
id: T-07
dependencies:
- T-05
- T-06
target_files:
- .github/agents/catalog.yaml
- .github/agents/codegraph-engine.agent.md
- .github/agents/arch-advisor.agent.md
- .github/agents/code-review.agent.md
- tests/governance_audit/test_catalog_modes.py
- tests/bootstrap/test_graph_first.py
allowed_files:
- .github/agents/catalog.yaml
- .github/agents/codegraph-engine.agent.md
- .github/agents/arch-advisor.agent.md
- .github/agents/code-review.agent.md
- tests/governance_audit/test_catalog_modes.py
- tests/bootstrap/test_graph_first.py
verification_command: python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py tests/bootstrap/test_graph_first.py
  -q
acceptance: Nove operações de grafo preservam snapshots; requisitos, solução e síntese mantêm fronteiras; revisão
  de estilo não substitui geral.
rollback: Reverter por família e regenerar derivados.
responsible: Responsáveis pelos contratos de grafo, arquitetura e revisão
producer_consumer_impact: Modos em catálogo e fontes; templates, runner, receipts e testes consomem contratos.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-08

```yaml
id: T-08
dependencies:
- T-05
- T-06
- T-07
target_files:
- .github/agents/catalog.yaml
- .github/agents/agent-auditor.agent.md
- .github/agents/governance-maintainer.agent.md
- .github/agents/debugger.agent.md
- tests/governance_audit/test_catalog_modes.py
- tests/bootstrap/test_graph_first.py
- .github/skills/project-scanner/references/modo-binding.md
- tools/bootstrap/cli.js
- tools/bootstrap/__main__.py
- tests/bootstrap/test_ecosystem.py
- tests/bootstrap/test_protocol_extensions.py
allowed_files:
- .github/agents/catalog.yaml
- .github/agents/agent-auditor.agent.md
- .github/agents/governance-maintainer.agent.md
- .github/agents/debugger.agent.md
- tests/governance_audit/test_catalog_modes.py
- tests/bootstrap/test_graph_first.py
- .github/skills/project-scanner/references/modo-binding.md
- tools/bootstrap/cli.js
- tools/bootstrap/__main__.py
- tests/bootstrap/test_ecosystem.py
- tests/bootstrap/test_protocol_extensions.py
verification_command: python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py tests/bootstrap/test_ecosystem.py
  tests/bootstrap/test_protocol_extensions.py -q
acceptance: Auditoria aceita zero achados fundamentados; binding preserva limites e idempotência; triage e
  profundo são read-only. Demonstrar equivalência e testes de replay/backfill sem sobrescrita antes de alterar
  cada operação; manter as demais no binding.
rollback: Restaurar o contrato anterior, preservando binding até paridade do bootstrap.
responsible: Manutenção de governança e bootstrap
producer_consumer_impact: Binding seleciona a CLI existente; adapters e MCPs consomem apenas operações comprovadas.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-09

```yaml
id: T-09
dependencies:
- T-05
- T-06
- T-08
target_files:
- .github/agents/catalog.yaml
- .github/agents/workflows/pipeline-templates.json
- .github/agents/docs-engineer.agent.md
- .github/agents/developer.agent.md
- .github/skills/business-rules-governance/SKILL.md
- tests/governance_audit/test_pipeline_templates.py
- .github/agents/routing-graph.yaml
- .github/agents/workflows.md
- .github/agents/arch-advisor.agent.md
- .github/agents/code-review.agent.md
- .github/agents/test-engineer.agent.md
- .github/skills/business-rules-governance/references/modo-business-rules.md
- .github/skills/business-rules-governance/references/detailed-patterns-and-examples.md
- tests/operational_flow/test_stop_hook_receipt_validator.py
allowed_files:
- .github/agents/catalog.yaml
- .github/agents/workflows/pipeline-templates.json
- .github/agents/docs-engineer.agent.md
- .github/agents/developer.agent.md
- .github/skills/business-rules-governance/SKILL.md
- tests/governance_audit/test_pipeline_templates.py
- .github/agents/routing-graph.yaml
- .github/agents/workflows.md
- .github/agents/arch-advisor.agent.md
- .github/agents/code-review.agent.md
- .github/agents/test-engineer.agent.md
- .github/skills/business-rules-governance/references/modo-business-rules.md
- .github/skills/business-rules-governance/references/detailed-patterns-and-examples.md
- tests/operational_flow/test_stop_hook_receipt_validator.py
verification_command: python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py tests/governance_audit/test_pipeline_templates.py
  tests/operational_flow/test_stop_hook_receipt_validator.py -q
acceptance: BR-NNN e revisão independente rastreáveis; banco mantém autorização, evidências e gates de migração.
rollback: Reverter projeções documental e de banco por lote.
responsible: Documentação, arquitetura, revisão e engenharia de testes
producer_consumer_impact: Catálogo e skills produzem rota única; templates e receipt validam artefatos e consumidores.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-10

```yaml
id: T-10
dependencies:
- T-05
- T-06
- T-09
target_files:
- .github/agents/catalog.yaml
- .github/agents/pr-gatekeeper.agent.md
- deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
- deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- deploy/local-chat-gateway/tests/unit/test_permission_policy.py
- tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
- tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
- .github/skills/jira-writing-patterns/SKILL.md
allowed_files:
- .github/agents/catalog.yaml
- .github/agents/pr-gatekeeper.agent.md
- deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
- deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- deploy/local-chat-gateway/tests/unit/test_permission_policy.py
- tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
- tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
- .github/skills/jira-writing-patterns/SKILL.md
verification_command: python -m pytest -c deploy/local-chat-gateway/pyproject.toml -n 0 deploy/local-chat-gateway/tests/unit/test_permission_policy.py
  deploy/local-chat-gateway/tests/integration/test_governance_phase5.py -q && python -m pytest -c tools/headless-governance-runner/pyproject.toml
  -n 0 tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py -q
acceptance: Bloquear antes do efeito externo sem modo e autorização específicos; em cliente sem enforcement
  comprovado, expor limitação ou caminho suportado.
rollback: Reverter a integração e preservar trilha de operações inconclusivas.
responsible: Governança de permissões e integrações
producer_consumer_impact: Estado do despacho alimenta handler e bridges; tool call valida autorização específica
  antes do efeito.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-11

```yaml
id: T-11
dependencies:
- T-07
- T-08
- T-09
- T-10
target_files:
- model-capabilities.yaml
- tools/model_profiles/capabilities.py
- tests/model_profiles/test_capabilities.py
- docs/architecture/model-profiles-allowlist.md
- tools/model_profiles/resolver.py
- tools/model_profiles/apply.py
- tools/model_profiles/restore.py
- tools/model_profiles/planning.py
- tools/model_profiles/hierarchy.py
- tests/model_profiles/test_local_profiles.py
- tests/model_profiles/test_restore.py
- tests/model_profiles/test_hierarchy_allowlist.py
- tests/model_profiles/test_safety_and_resolver_reuse.py
allowed_files:
- model-capabilities.yaml
- tools/model_profiles/capabilities.py
- tests/model_profiles/test_capabilities.py
- docs/architecture/model-profiles-allowlist.md
- tools/model_profiles/resolver.py
- tools/model_profiles/apply.py
- tools/model_profiles/restore.py
- tools/model_profiles/planning.py
- tools/model_profiles/hierarchy.py
- tests/model_profiles/test_local_profiles.py
- tests/model_profiles/test_restore.py
- tests/model_profiles/test_hierarchy_allowlist.py
- tests/model_profiles/test_safety_and_resolver_reuse.py
verification_command: python -m pytest -n 0 tests/model_profiles tests/model_allowlist -q && python -m pytest
  -n 0 tests/governance_audit/test_model_allowlist_governance.py::test_default_execution_cost_and_cross_provider_review
  -q
acceptance: Vínculo usa governança existente; nenhum modelo muda ou é promovido; piso e D6 não se enfraquecem.
rollback: Reverter vínculo de responsabilidade, mantendo perfis e allowlist.
responsible: Manutenção da governança de modelos
producer_consumer_impact: Catálogo de capacidades alimenta resolução, apply, restore, alternativas e D6.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-12

```yaml
id: T-12
dependencies:
- T-04
- T-05
- T-11
target_files:
- tests/evals/agent_parity_cases.yaml
- tests/evals/test_agent_parity_cases.py
- tests/evals/evolution_pair_eval.py
- tools/headless-governance-runner/src/governance_runner/synth/agent_parity.py
- tools/headless-governance-runner/src/governance_runner/synth/evaluator.py
- tools/headless-governance-runner/src/governance_runner/synth/use_cases.py
- tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
- deploy/local-chat-gateway/src/local_chat_gateway/turn_recorder.py
- deploy/local-chat-gateway/src/local_chat_gateway/telemetry.py
- tools/context-insight-visualizer/hooks/record-subagent.js
- tools/context-insight-visualizer/generator/extractor.py
- tools/context-insight-visualizer/schemas/insight-data.schema.json
- tests/context_insight_visualizer/test_agent_invocations.py
- tests/otel_langfuse/test_models.py
- tests/governance_audit/test_otel_handoff_hydration_governance.py
allowed_files:
- tests/evals/agent_parity_cases.yaml
- tests/evals/test_agent_parity_cases.py
- tests/evals/evolution_pair_eval.py
- tools/headless-governance-runner/src/governance_runner/synth/agent_parity.py
- tools/headless-governance-runner/src/governance_runner/synth/evaluator.py
- tools/headless-governance-runner/src/governance_runner/synth/use_cases.py
- tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
- deploy/local-chat-gateway/src/local_chat_gateway/turn_recorder.py
- deploy/local-chat-gateway/src/local_chat_gateway/telemetry.py
- tools/context-insight-visualizer/hooks/record-subagent.js
- tools/context-insight-visualizer/generator/extractor.py
- tools/context-insight-visualizer/schemas/insight-data.schema.json
- tests/context_insight_visualizer/test_agent_invocations.py
- tests/otel_langfuse/test_models.py
- tests/governance_audit/test_otel_handoff_hydration_governance.py
verification_command: python -m pytest -c tools/headless-governance-runner/pyproject.toml -n 0 tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
  -q && python -m pytest -n 0 tests/evals tests/context_insight_visualizer tests/otel_langfuse -q
acceptance: Fixtures exercitam modo solicitado, despachado e relatado; eventos preservam proveniência e compatibilidade
  com resultados anteriores. Preservar rastreio no Context Insight e confirmar fixtures de avaliação/OTLP;
  skill carregada/aplicada sem prova fica não observável.
rollback: Reverter campos aditivos preservando traces e avaliações.
responsible: Runtime e avaliação
producer_consumer_impact: Runner, gateway e hooks produzem; avaliação, OTLP, traces e Context Insight consomem.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-13

```yaml
id: T-13
dependencies:
- T-07
- T-08
- T-09
- T-10
- T-11
- T-12
target_files:
- .github/agents/README.md
- docs/guides/synth-routing-eval-copilot-sdk-guide.md
- docs/agent-context/graph-first-evidence.md
- tools/agentcard_exporter/export_agentcards.py
- .a2a/agentcards/agent-auditor.agentcard.json
- .a2a/agentcards/agent-root.agentcard.json
- .a2a/agentcards/agent-router.agentcard.json
- .a2a/agentcards/agentcards.index.json
- .a2a/agentcards/arch-advisor.agentcard.json
- .a2a/agentcards/code-review.agentcard.json
- .a2a/agentcards/codegraph-engine.agentcard.json
- .a2a/agentcards/debugger.agentcard.json
- .a2a/agentcards/deep-search.agentcard.json
- .a2a/agentcards/developer.agentcard.json
- .a2a/agentcards/docs-engineer.agentcard.json
- .a2a/agentcards/governance-maintainer.agentcard.json
- .a2a/agentcards/plan-critic.agentcard.json
- .a2a/agentcards/pr-gatekeeper.agentcard.json
- .a2a/agentcards/security-reviewer.agentcard.json
- .a2a/agentcards/test-engineer.agentcard.json
- tools/agent_protocol_sync/sync_execution_protocol.py
- tools/agent_router_return_sync/sync_router_return.py
- tests/governance_audit/test_sync_execution_protocol_invariants.py
- docs/agent-context/ecosystem-bootstrap.md
allowed_files:
- .github/agents/README.md
- docs/guides/synth-routing-eval-copilot-sdk-guide.md
- docs/agent-context/graph-first-evidence.md
- tools/agentcard_exporter/export_agentcards.py
- .a2a/agentcards/agent-auditor.agentcard.json
- .a2a/agentcards/agent-root.agentcard.json
- .a2a/agentcards/agent-router.agentcard.json
- .a2a/agentcards/agentcards.index.json
- .a2a/agentcards/arch-advisor.agentcard.json
- .a2a/agentcards/code-review.agentcard.json
- .a2a/agentcards/codegraph-engine.agentcard.json
- .a2a/agentcards/debugger.agentcard.json
- .a2a/agentcards/deep-search.agentcard.json
- .a2a/agentcards/developer.agentcard.json
- .a2a/agentcards/docs-engineer.agentcard.json
- .a2a/agentcards/governance-maintainer.agentcard.json
- .a2a/agentcards/plan-critic.agentcard.json
- .a2a/agentcards/pr-gatekeeper.agentcard.json
- .a2a/agentcards/security-reviewer.agentcard.json
- .a2a/agentcards/test-engineer.agentcard.json
- tools/agent_protocol_sync/sync_execution_protocol.py
- tools/agent_router_return_sync/sync_router_return.py
- tests/governance_audit/test_sync_execution_protocol_invariants.py
- docs/agent-context/ecosystem-bootstrap.md
verification_command: python tools/agent_protocol_sync/sync_execution_protocol.py --check && python tools/agent_router_return_sync/sync_router_return.py
  --check && python tools/agentcard_exporter/export_agentcards.py --check && python -m tools.governance_sync
  --check && git diff --check
acceptance: Zero drift, suites registradas, manual de uso, relatório com limites e homologação pendente. Código
  zero em cada sincronizador, suites de CI registradas e guia condizente com as limitações. Check obrigatório
  vermelho permanece bloqueante.
rollback: Regenerar derivados a partir das fontes restauradas.
responsible: Sincronização, QA e documentação
producer_consumer_impact: Geradores publicam projeções e AgentCards; CI e usuários consomem fontes e derivados.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

## Checkpoint de preparação

CodeGraph 3.17.0 publicado a partir de um checkout limpo separado do cache. A saúde do índice, o grounding e o impacto foram verificados no commit `64ef469ad2e67881ae2a34f464a17b94117c1b04`, revisão de grafo `56382529a2a44a83a4166c8dab4c7ad6`. A indisponibilidade inicial foi recuperada para a coleta da baseline. Restam a ampliação da prova aos alvos literais de cada lote e os deltas pós-alteração. O registro anterior de indisponibilidade descreve a primeira tentativa.

| Entrada observada | Grounding | Impacto |
|---|---|---|
| `buildPipeline` | `6e154f040f27c5eb8642f119c401792333d5969624da3cd058c8186fb7857f36` | `14519c287512ecef456b34e5dff31cb9319c391e48ca5bd23d544f1a1741634a` |
| `validateDispatchReceipt` | `ac15c66677832c283062db6beb08f08b980a319dcfb4db80fb7a76430a00d495` | `1b6b3ed500c4033fbd68f1ef8ec9f0a12bf0cc5d97ec31f49bec08db7c309537` |
| `DecisaoRota` | `dc24dcc4069433fe209faf97209923046d087749cfa4877bef2706c86f21ef29` | `98b0e69da8abeeef078b0e32e929df11e2ced8c1dd2ef0a56519409fec63c34f` |
| `_resolver_decisao_rota` | `18d0b997b3e098c85f0062f2b3db2c2da20fca30d593868b641557d96fa45339` (complete) | `76a1228870d8f48ee24b20d5930e36fa6d156963e30b5602f33f48c665b8c82c` (complete) |
| `assess_execution` | `b3b0d5fc6ab75bdde51c361c6da70558e50956fda8e42ac149c7bceecf0a87c0` (complete) | `b48ba5c5d09f1356237aef236af2d0b25c60d40cb4927b4954673d82673a47d9` (complete) |

O usuário dispensou expressamente o parecer independente e autorizou a execução direta. Os gates técnicos permanecem aplicáveis. A aprovação do usuário já consta no plano de arquitetura. Ambos os planos passaram no preflight como DRAFT, em conformidade com a admissão para revisão.

## Parecer do Revisor Cético Pré-HITL (R-064)

Pendente. Parecer independente dispensado expressamente pelo usuário. A aprovação humana está registrada e autoriza a execução direta com os gates técnicos do plano.

A autorização de execução direta foi registrada após a explicitação do parecer pendente. O arquivo `tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py` é alvo de composição e projeção do despacho em T-03/T-05.


## Registro local de implementação e testes

A execução direta foi autorizada expressamente pelo usuário. A branch local de trabalho foi materializada no checkout isolado `.worktrees/capability-first-agents`.

- O contrato de modo foi publicado no catálogo e nas 101 etapas dos dez templates canônicos. Grafo, composição, handoff, runner, gateway e receipts carregam a identidade. Contrato de capacidade 1 rejeita receipt legado, modo/trace incorretos e replay conflitante.
- Skills obrigatórias são projetadas por modo e verificadas no catálogo e no layout de skills. Os AgentCards foram regenerados. Os 15 agentes, o perfil de modelos e a allowlist de modelos foram preservados.
- Gateway e runner bloqueiam Jira sem autorização prévia específica disponível. A validação de enforcement no IntelliJ e VS Code e a homologação comportamental seguem pendentes. Binding reutiliza os caminhos existentes onde a equivalência é confirmada; a retirada de caminhos locais legados permanece condicionada à verificação de paridade no ambiente do usuário.
- Verificações locais ao longo da implementação: catálogo, templates, receipt e Context Insight (57 testes); runner e avaliação offline focados (70); transições headless após o último ajuste (33); gateway e permissões (106); grafos offline focados (6); hooks MCP focados (5); bootstrap e protocolo (11, com dois skips por ausência de oasdiff e Buf). Os subconjuntos têm sobreposição e não constituem resultado de todas as suites.
- O check de sincronização de workflows e documentos, o sync de protocolos e retorno, o exportador de AgentCards e `git diff --check` passaram. As execuções amplas que atingiram seu limite de tempo não são contabilizadas como aprovadas.
- O Graph-First inicial foi recuperado. A prova de delta após mutação permaneceu parcial, `GRAPH_EXPORT_AMBIGUOUS_SYMBOL_IDENTITY`, evidência `7c1c078363d6b706e773e6ae9a702ee02a02c12d2c700ce76585a5f167bc0abc`. A publicação do grafo e a retenção da baseline foram verificadas no ambiente isolado. O verificador do delta alega identidade ambígua na exportação e não fornece veredito estrutural conclusivo.
- Os dois testes de governança de modelos reproduzidos no SHA de origem seguem falhando: `test_default_execution_cost_and_cross_provider_review` e `test_active_catalog_is_used_by_profile_plan`. Os modelos e gates herdados foram preservados. A CI completa, a prova de delta e a validação por cliente permanecem pendentes.

Veredito: `PARTIALLY_COMPLETED`. Esta entrega registra o contrato implementado no checkout local e as verificações realizadas. Não há promoção, PR ou merge nesta etapa.

Verificação de publicação: o pre-push limpa as variáveis Git locais herdadas antes de rodar fixtures em repositórios temporários. Os checks continuam obrigatórios; escopo técnico desta correção: `.githooks/pre-push`.

Verificação do PR #98: corrigir compatibilidade do bundle Copilot e cenários de integração do gateway e do catálogo. Alvos: `tests/governance_audit/test_consolidacao_orfaos.py`, `deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py`, `tools/export_bundle.py`. A exportação usa o catálogo e as skills necessárias ao pipeline vigente.

### Ajuste da CI com preservação do perfil anterior

Por decisão posterior do usuário, a matriz do PR #97 volta ao `default`. O perfil, os frontmatters, o catálogo e os AgentCards retornam byte a byte aos valores anteriores à tentativa de regularização por rollback. A CI passa a verificar a conformidade da matriz legada com custo e diversidade e a comparar a matriz candidata com os bloqueios esperados. Uma atribuição ou aresta nova sem autorização falha na CI. O resolvedor e seus diagnósticos de homologação e D6 permanecem em vigor e a matriz atual segue inelegível para aplicação canônica sob essa política. CI verde documenta conformidade dos testes com o estado conhecido, sem homologar modelos.
