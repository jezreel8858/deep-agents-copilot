---
status: DRAFT
approved: false
author: '@copilot'
plan_type: governance
created_at: '2026-12-02'
related-planning-doc: docs/plans/governance/20261202-010338-governance-maintenance-consolidacao-agents-onda-0.md
baseline_commit: 5095bbc82916ef75c78ab66beaf5c244e2297f21
tier: full
review_verdict: PENDING
review_tier1: PENDING
review_rounds: 0
reviewer: null
post_exec_review_verdict: null
post_exec_reviewer: '@agent-auditor'
post_exec_reviewed_at: null
session_id: sess-20261202-010338-consolidacao-onda-0
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-governance-consolidacao-agents-onda-0-20261202-010338
parent_plan_ref: docs/plans/governance/20261202-010338-governance-maintenance-consolidacao-agents-onda-0.md
intencao_plano: mutacao
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: '@copilot'
# allowed_files: consumidores reais dos nomes removidos (scan do worktree em 2026-12-02,
# excluídos docs/plans, tmp e changelog) + destinos + artefatos novos declarados nas tarefas.
allowed_files:
  - docs/plans/governance/20261202-060200-governance-maintenance-consolidacao-agents-onda-2.md
  - .a2a/agentcards/agentcards.index.json
  - .a2a/agentcards/ddd-bounded-context-mapper.agentcard.json
  - .a2a/agentcards/feature-planner.agentcard.json
  - .a2a/agentcards/refactor-planner.agentcard.json
  - .a2a/agentcards/requirements-analyst.agentcard.json
  - .a2a/agentcards/tech-solution-architect.agentcard.json
  - .a2a/agentcards/test-strategy.agentcard.json
  - .github/agents/README.md
  - .github/agents/adr-sentinel.agent.md
  - .github/agents/agent-router.agent.md
  - .github/agents/arch-advisor.agent.md
  - .github/agents/bug-triage.agent.md
  - .github/agents/business-rules-extractor.agent.md
  - .github/agents/catalog.yaml
  - .github/agents/code-review.agent.md
  - .github/agents/codegraph-engine.agent.md
  - .github/agents/database-specialist.agent.md
  - .github/agents/ddd-bounded-context-mapper.agent.md
  - .github/agents/deep-search.agent.md
  - .github/agents/docs-engineer.agent.md
  - .github/agents/evals/casos-roteamento.yaml
  - .github/agents/evals/evolucao-pares.yaml
  - .github/agents/evals/synthetic/**
  - .github/agents/feature-planner.agent.md
  - .github/agents/governance-factory.agent.md
  - .github/agents/plan-critic.agent.md
  - .github/agents/prompt-structuring.agent.md
  - .github/agents/refactor-planner.agent.md
  - .github/agents/requirements-analyst.agent.md
  - .github/agents/routing-graph.yaml
  - .github/agents/runtime-verifier.agent.md
  - .github/agents/tech-solution-architect.agent.md
  - .github/agents/templates/agent-template.md
  - .github/agents/templates/operational-agent.md
  - .github/agents/templates/research-agent.md
  - .github/agents/templates/router-agent.md
  - .github/agents/test-strategy.agent.md
  - .github/agents/workflows.md
  - .github/agents/workflows/invariantes-e-protocolos.md
  - .github/agents/workflows/pipeline-templates.json
  - .github/agents/workflows/workflow-bug-fix.md
  - .github/agents/workflows/workflow-dependency-vulnerability-remediation.md
  - .github/agents/workflows/workflow-feature-development.md
  - .github/agents/workflows/workflow-framework-migration.md
  - .github/agents/workflows/workflow-governance-maintenance.md
  - .github/agents/workflows/workflow-prompt-synthesis.md
  - .github/agents/workflows/workflow-refactoring.md
  - .github/agents/workflows/workflow-release-readiness.md
  - .github/agents/workflows/workflow-technical-analysis.md
  - .github/agents/workflows/workflow-ui-layout.md
  - .github/copilot-instructions.md
  - .github/prompts/README.md
  - .github/prompts/agent-router.prompt.md
  - .github/prompts/catalog.yaml
  - .github/prompts/connect-integration-graphs.prompt.md
  - .github/prompts/craft-prompt.prompt.md
  - .github/prompts/deep-search.prompt.md
  - .github/prompts/implement.prompt.md
  - .github/prompts/plan-lessons-harvester.prompt.md
  - .github/prompts/plan.prompt.md
  - .github/prompts/review.prompt.md
  - .github/prompts/strategic-review.prompt.md
  - .github/skills/.index.json
  - .github/skills/README.md
  - .github/skills/agent-contracts/SKILL.md
  - .github/skills/agent-contracts/references/detailed-patterns-and-examples.md
  - .github/skills/agent-evals-lab/SKILL.md
  - .github/skills/agent-evals-lab/references/detailed-patterns-and-examples.md
  - .github/skills/agent-memory-policy/SKILL.md
  - .github/skills/agent-observability-otel/SKILL.md
  - .github/skills/agent-safety-guardrails/references/agency-score-matrix.md
  - .github/skills/angular-frontend-patterns/references/implementacao.md
  - .github/skills/business-rules-governance/SKILL.md
  - .github/skills/code-tracing/SKILL.md
  - .github/skills/codegraph-optave-usage/SKILL.md
  - .github/skills/confidence-fallback-policy/SKILL.md
  - .github/skills/context-mode/SKILL.md
  - .github/skills/context-mode/references/compactacao.md
  - .github/skills/documentation-writing-patterns/SKILL.md
  - .github/skills/figma-mcp/SKILL.md
  - .github/skills/git-governance/references/conflitos.md
  - .github/skills/governance-audit-patterns/SKILL.md
  - .github/skills/governance-audit-patterns/references/smells-catalog-detailed.md
  - .github/skills/governance-factory-patterns/SKILL.md
  - .github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md
  - .github/skills/handoff-governance/SKILL.md
  - .github/skills/harness-engineering-patterns/SKILL.md
  - .github/skills/jira-mcp/SKILL.md
  - .github/skills/plan-conformance-patterns/SKILL.md
  - .github/skills/plan-conformance-patterns/references/plan-frontmatter-r064.md
  - .github/skills/plan-conformance-patterns/references/pre-hitl-skeptical-review-rubric.md
  - .github/skills/refactoring-planning-patterns/SKILL.md
  - .github/skills/refactoring-planning-patterns/references/plan-template-refactor.md
  - .github/skills/requirements-engineering-patterns/SKILL.md
  - .github/skills/requirements-engineering-patterns/references/plan-template-requirements.md
  - .github/skills/spring-boot-backend-patterns/references/implementacao.md
  - .github/skills/structured-intake-patterns/SKILL.md
  - .github/skills/structured-intake-patterns/references/entrevista-socratica.md
  - .github/skills/task-decomposition-patterns/SKILL.md
  - .github/skills/task-decomposition-patterns/references/plan-template-feature.md
  - .github/skills/test-coverage-governance/SKILL.md
  - .github/skills/test-coverage-governance/references/plan-template-test-strategy.md
  - .github/skills/verification-before-completion/references/autorrevisao.md
  - CLAUDE.md
  - README.md
  - deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
  - deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
  - deploy/local-chat-gateway/tests/unit/test_routes_sessao_atual.py
  - docs/README.md
  - docs/adr/0011-mcp-server-java-framework-agnostico-langchain4j-agentic.md
  - docs/adr/0012-governance-sync-toolkit.md
  - docs/adr/0013-md-graph-grafo-markdown-governanca.md
  - docs/adr/0014-quality-gate-revisor-cetico-universal-pre-hitl-r064.md
  - docs/adr/0015-raiz-declarada-agent-root.md
  - docs/architecture/AI_GOVERNANCE_DOCUMENTATION_GUIDE.md
  - docs/architecture/APPLICATION_SECURITY_GUIDE.md
  - docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md
  - docs/architecture/BLUEPRINT_AGENT_OBSERVABILITY.md
  - docs/architecture/BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md
  - docs/architecture/BLUEPRINT_LOCAL_CHAT_GATEWAY.md
  - docs/architecture/EVALS_TEST_STRATEGY.md
  - docs/architecture/RUNBOOK_VALIDACAO_Q01_COPILOT_SDK_CI.md
  - docs/architecture/model-profiles-allowlist.md
  - docs/guides/synth-routing-eval-copilot-sdk-guide.md
  - model-profiles.yaml
  - tests/context_insight_visualizer/test_agent_invocations.py
  - tests/evals/agent_parity_cases.yaml
  - tests/evals/evolution_pair_eval.py
  - tests/governance_audit/_helpers.py
  - tests/governance_audit/test_agent_guardrails_regression.py
  - tests/governance_audit/test_agent_model_tier_governance.py
  - tests/governance_audit/test_agnostic_governance_files.py
  - tests/governance_audit/test_anti_manual_user_delegation_governance.py
  - tests/governance_audit/test_architectural_blueprint_gate_governance.py
  - tests/governance_audit/test_consolidacao_orfaos.py
  - tests/governance_audit/test_context_mode_precedence_governance.py
  - tests/governance_audit/test_ctx_execute_capability_profile.py
  - tests/governance_audit/test_materializer_preflight_and_revision_routing.py
  - tests/governance_audit/test_model_allowlist_governance.py
  - tests/governance_audit/test_model_profiles_parity.py
  - tests/governance_audit/test_pipeline_templates.py
  - tests/governance_audit/test_plan_lessons_harvester_governance.py
  - tests/governance_audit/test_plan_lineage_query_cli.py
  - tests/governance_audit/test_planner_preflight_v2_enforcement.py
  - tests/governance_audit/test_planning_doc_template_governance.py
  - tests/governance_audit/test_pre_hitl_skeptical_plan_gate.py
  - tests/governance_audit/test_prompt_synthesis_output_format_governance.py
  - tests/governance_audit/test_r064_author_resolution.py
  - tests/governance_audit/test_r064_otel_correlation_fields.py
  - tests/governance_audit/test_r065_severity_guard.py
  - tests/governance_audit/test_source_docs_frontmatter_absence_governance.py
  - tests/governance_audit/test_universal_plan_materialization_governance.py
  - tests/model_profiles/_helpers.py
  - tests/model_profiles/test_hierarchy_allowlist.py
  - tests/model_profiles/test_safety_and_resolver_reuse.py
  - tests/operational_flow/casos-workflows.yaml
  - tests/operational_flow/test_operational_workflows.py
  - tests/operational_flow/test_stop_hook_receipt_validator.py
  - tools/agent_protocol_sync/protocol_roles.json
  - tools/agent_protocol_sync/sync_execution_protocol.py
  - tools/context-insight-visualizer/generator/extractor.py
  - tools/headless-governance-runner/src/governance_runner/routing/drift.py
  - tools/headless-governance-runner/tests/routing_unit/fixtures/ciclo_entre_downstream.yaml
  - tools/headless-governance-runner/tests/routing_unit/fixtures/router_scoring.yaml
  - tools/headless-governance-runner/tests/routing_unit/test_TC01_direct_match.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC03_intent_drift_trigger.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC04_fallback_cascade.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC06_state_machine_illegal_transition.py
  - tools/headless-governance-runner/tests/routing_unit/test_graph_consistency_cross_ref.py
  - tools/headless-governance-runner/tests/routing_unit/test_state_machine_idempotency.py
  - tools/headless-governance-runner/tests/routing_unit/test_workflow_spec_gatilhos.py
  - tools/hooks/validate_step_receipt.js
  - tools/plan_lineage_query/__main__.py
  - tools/plan_lineage_query/preflight.py
---

# Consolidação do catálogo de agents — Onda 2 (arch-advisor)

Plano pai: Onda 0. Depende da Onda 1 (modos, aliases e sensor de órfãos prontos).

## 1. Escopo

| Removido | Destino | Modelo origem → destino | Condição |
|---|---|---|---|
| requirements-analyst | arch-advisor:requirements | Sonnet 5.5 → Sonnet 5.5 | D4 |
| refactor-planner | arch-advisor:refactoring_planning | Sonnet 5.5 → Sonnet 5.5 | D4 |
| test-strategy | arch-advisor:test_strategy | Sonnet 5.5 → Sonnet 5.5 | D4 |
| ddd-bounded-context-mapper | arch-advisor:ddd | Sonnet 5.5 → Sonnet 5.5 | D4 |
| tech-solution-architect | arch-advisor:solution | **Opus 5.5 → Sonnet 5.5** | **D1**: só sai com paridade no Sonnet; senão permanece |

Resultado válido: 4 ou 5 removidos. Não-escopo: `prompt_synthesis` (Onda 3, DP2), `feature_planning` (Onda 3, DP1).

## 2. Evidência de partida

- arch-advisor: 72 linhas, Score 0, sem modos, ferramentas só de leitura (`file_search`, `grep_search`, `list_dir`, ctx_search/batch/index/resume). Sem `ask_questions`, Figma, Jira ou `ctx_execute`.
- 205 arquivos citam os 5 nomes (172 fora de evals sintéticos). Runtime: gateway `governance_pipeline.py` + 3 testes; runner `routing/drift.py` + 9 testes/fixtures de roteamento; `tools/hooks/validate_step_receipt.js`; `tools/plan_lineage_query` (2); agentcards (6 + índice).
- **Falso positivo do scan:** `test-strategy` e `bug-triage` também são `plan_type`/pastas de `docs/plans/`. Essas ocorrências **não** são referência ao agent e não podem ser trocadas.
- Os removidos são donos de tipos de plano: `requirements`, `refactor`, `test-strategy`, `architecture` (`plan-frontmatter-r064.md`, tabela de taxonomia).

## 3. Desenho

**Modos em `catalog.yaml`** (mesmo contrato de 8 campos da Onda 1): `requirements` (requirements-engineering-patterns), `refactoring_planning` (refactoring-planning-patterns), `test_strategy` (test-coverage-governance), `ddd` (sem skill dedicada hoje: conteúdo do agent vai para reference de skill existente, sem skill nova por agent), `solution` (task-decomposition-patterns + design-pattern-selection-patterns).

**Ferramentas (D2)** — cada uma fica disponível em todos os modos; justificativa:
| Ferramenta | Modos que exigem | Justificativa |
|---|---|---|
| `ask_questions` | requirements, refactoring_planning, test_strategy, ddd, solution | todos os absorvidos têm; elicitação é núcleo do modo requirements |
| Figma (leitura: `get_file_nodes`, `get_styles`, `get_component_sets`) | requirements, solution | requirements-analyst e tech-solution-architect leem Figma |
| Jira (leitura: `jira_get_issue`, `jira_search`) | requirements, refactoring_planning, solution | contexto de issue; escrita fica fora (D2/DP1) |
| `ctx_execute` | — | **não** migra: métrica de acoplamento (ddd) vem do `@codegraph-engine` como etapa; só volta com evidência de paridade e nova aprovação |

Score do arch-advisor continua 0 (DP4 já permite COMPUTE_READONLY; aqui nem isso é necessário).

**Tipos de plano preservados (gate de saída):** a taxonomia passa a indicar `arch-advisor:<modo>` como planejador de `requirements`, `refactor`, `test-strategy`, `architecture`; pastas, `plan_type` e validadores não mudam.

**D1 para tech-solution-architect:** paridade com `model_map` (origem = id real do Opus, destino = id real do Sonnet), com casos de profundidade arquitetural (trade-off complexo, integração com contrato, Figma). Falha em qualquer caso → agent mantido, modo `solution` não é criado e o relatório registra 15+ agents.

## 4. Tarefas

| ID | Tarefa | Executor | Verificação |
|---|---|---|---|
| T-01 | Casos D4 da onda 2 no YAML (3–5 por agent; tech-solution-architect com 5, incluindo os da Onda 0 §10) | @arch-advisor + revisão humana | `test_agent_parity_cases.py` |
| T-02 | Baseline pré-migração (lacuna) `--wave 2` | humano + runner | resultado colado no §Paridade |
| T-03 | arch-advisor: modos `requirements`, `refactoring_planning`, `test_strategy`, `ddd` + ferramentas de leitura da tabela | @governance-maintainer | `test_catalog_modes.py` |
| T-04 | Taxonomia de planos: planejador por tipo → `arch-advisor:<modo>` | @governance-maintainer | test_r064 + governance_audit |
| T-05 | Migrar consumidores `.github/**` (rotas, 13 workflows citam tech-solution-architect/test-strategy, pipeline-templates, skills, prompts `/plan` e afins) — ocorrência a ocorrência, nunca substituição global | @governance-maintainer | governance_audit + operational_flow |
| T-06 | Migrar runtime: gateway `governance_pipeline.py`, runner `routing/drift.py` e fixtures, `validate_step_receipt.js`, `plan_lineage_query` | @developer | suítes do gateway e do runner |
| T-07 | Paridade pós-migração (4 agents sem D1) → remoção dos aprovados | humano + @governance-maintainer | 3/3 PASS; sensor de órfãos |
| T-08 | D1: paridade do tech-solution-architect no Sonnet → criar modo `solution`, migrar e remover **só** se 5/5 PASS | humano + @governance-maintainer | 5/5 PASS ou agent mantido |
| T-09 | Syncs, budget e relatório da onda | @governance-maintainer | §Verificação |

Ordem obrigatória por agent (§8 do prompt enxuto): implementar no destino → validar contrato → migrar consumidores (inclusive fora de `.github/`) → workflows → paridade D4 pós-migração → remover → sync → checar órfãos. Remoção só depois da paridade.

## Paridade D4 (gate de remoção)

- Casos em `tests/evals/agent_parity_cases.yaml` (wave: 2), mínimo 3 por agent, autocontidos e com vocabulário neutro de rubrica (lição da Onda 0: cláusulas presas ao vocabulário de um agent geram BASELINE_WEAK falso).
- Antes da migração (lacuna): `--wave 2`. Depois da migração, com o agent original ainda no worktree: mesma execução; agent removido só com 3/3 PASS.
- `model_map` preenchido com os modelos reais do frontmatter (origem e destino); sem isso, o resultado vale só para o modelo padrão do SDK e é registrado como tal.

```bash
COPILOT_SDK_TOKEN="$(gh auth token)" python -m governance_runner.cli --use-case synth-agent-parity \
  --generator-mode sdk --wave 2 --parallel 4 --max-premium-requests <2 x casos> --run-id onda2-pos-migracao
```

Resultado colado neste plano: caso, esperado, observado (excerto), veredito. Agents: requirements-analyst, refactor-planner, test-strategy, ddd-bounded-context-mapper, tech-solution-architect.

## Verificação

Executar ao fim de cada agent migrado e ao fim da onda (saída filtrada, sem watch):

```bash
python -m pytest tests/governance_audit tests/operational_flow tests/routing_unit tests/routing_gate tests/evals -q --tb=short 2>&1 | tail -15
(cd tools/headless-governance-runner && python -m pytest -q --tb=short tests 2>&1 | tail -5)
(cd deploy/local-chat-gateway && python -m pytest -q --tb=short tests 2>&1 | tail -5)
python -m tools.governance_sync --check
python -m tools.agent_protocol_sync --check
python -m pytest tests/governance_audit/test_consolidacao_orfaos.py tests/governance_audit/test_instruction_budget.py -q --tb=short
```

Registrar cada comando como executado/aprovado, executado/reprovado, não executado ou indisponível. Não declarar sucesso não executado.

## Rollback

Sem git destrutivo. Cada agent é uma unidade reversível:
1. Antes de remover, o `.agent.md` original e o agentcard continuam no worktree; a remoção é o último passo do agent.
2. Se a paridade pós-migração falhar, reverter só as edições do agent (consumidores, modo e alias) restaurando os trechos a partir de `git --no-pager show 5095bbc:<arquivo>`, e registrar o agent como mantido.
3. Agent já removido e com regressão detectada depois: restaurar `.agent.md`, entrada do `catalog.yaml`, rotas e agentcard a partir do commit-base da onda e rodar os syncs.
4. A paridade de agents já removidos usa `--baseline-ref <commit-base da onda 2>`.

## Riscos

| Risco | Mitigação |
|---|---|
| arch-advisor vira "agent de tudo" e estoura o budget | modos referenciam skills; medir linhas antes/depois; budget é gate |
| Ferramentas novas (Figma/Jira leitura) valem para todos os modos | só leitura; justificativa por ferramenta registrada |
| Troca `test-strategy`/`bug-triage` quebra taxonomia de planos | migração ocorrência a ocorrência; teste de taxonomia antes da remoção |
| Perda de profundidade sem Opus | D1: agent permanece sem paridade |

## Pronto quando

4–5 agents removidos com paridade (ou mantidos com motivo), tipos de plano preservados, Tier 1 verde, sensor de órfãos estrito para os removidos, relatório preenchido.

## Parecer do Revisor Cético Pré-HITL (R-064)
_Pendente: `@plan-critic` não executado (subagentes vetados pelo usuário nesta sessão). Gate HITL do usuário é obrigatório antes de executar._
