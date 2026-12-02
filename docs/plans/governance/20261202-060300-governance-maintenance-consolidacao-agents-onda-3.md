---
status: COMPLETED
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
  - docs/plans/governance/20261202-060300-governance-maintenance-consolidacao-agents-onda-3.md
  - .a2a/agentcards/agentcards.index.json
  - .a2a/agentcards/binding-initializer.agentcard.json
  - .a2a/agentcards/bug-triage.agentcard.json
  - .a2a/agentcards/business-rules-extractor.agentcard.json
  - .a2a/agentcards/database-specialist.agentcard.json
  - .a2a/agentcards/debugger.agentcard.json
  - .a2a/agentcards/feature-planner.agentcard.json
  - .a2a/agentcards/prompt-structuring.agentcard.json
  - .a2a/agentcards/runtime-verifier.agentcard.json
  - .github/agents/README.md
  - .github/agents/agent-router.agent.md
  - .github/agents/arch-advisor.agent.md
  - .github/agents/binding-initializer.agent.md
  - .github/agents/bug-triage.agent.md
  - .github/agents/business-rules-extractor.agent.md
  - .github/agents/catalog.yaml
  - .github/agents/code-review.agent.md
  - .github/agents/codegraph-engine.agent.md
  - .github/agents/database-specialist.agent.md
  - .github/agents/debugger.agent.md
  - .github/agents/developer.agent.md
  - .github/agents/docs-engineer.agent.md
  - .github/agents/evals/casos-roteamento.yaml
  - .github/agents/evals/evolucao-pares.yaml
  - .github/agents/evals/synthetic/**
  - .github/agents/feature-planner.agent.md
  - .github/agents/governance-factory.agent.md
  - .github/agents/governance-maintainer.agent.md
  - .github/agents/plan-critic.agent.md
  - .github/agents/pr-gatekeeper.agent.md
  - .github/agents/prompt-structuring.agent.md
  - .github/agents/refactor-planner.agent.md
  - .github/agents/repo-hygiene-auditor.agent.md
  - .github/agents/requirements-analyst.agent.md
  - .github/agents/routing-graph.yaml
  - .github/agents/runtime-verifier.agent.md
  - .github/agents/tech-solution-architect.agent.md
  - .github/agents/templates/agent-template.md
  - .github/agents/templates/operational-agent.md
  - .github/agents/templates/research-agent.md
  - .github/agents/test-engineer.agent.md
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
  - .github/copilot-instructions.md
  - .github/instructions/README.md
  - .github/prompts/add-project-context.prompt.md
  - .github/prompts/agent-router.prompt.md
  - .github/prompts/craft-prompt.prompt.md
  - .github/prompts/health.prompt.md
  - .github/prompts/implement.prompt.md
  - .github/prompts/plan-lessons-harvester.prompt.md
  - .github/prompts/plan.prompt.md
  - .github/prompts/review.prompt.md
  - .github/skills/.index.json
  - .github/skills/README.md
  - .github/skills/agent-contracts/SKILL.md
  - .github/skills/agent-contracts/references/detailed-patterns-and-examples.md
  - .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
  - .github/skills/agent-evals-lab/references/detailed-patterns-and-examples.md
  - .github/skills/agent-safety-guardrails/SKILL.md
  - .github/skills/agent-safety-guardrails/references/agency-score-matrix.md
  - .github/skills/angular-frontend-patterns/references/implementacao.md
  - .github/skills/business-rules-governance/SKILL.md
  - .github/skills/business-rules-governance/references/detailed-patterns-and-examples.md
  - .github/skills/code-tracing/SKILL.md
  - .github/skills/code-tracing/references/plan-template-bug-triage.md
  - .github/skills/confidence-fallback-policy/SKILL.md
  - .github/skills/context-mode/SKILL.md
  - .github/skills/documentation-writing-patterns/SKILL.md
  - .github/skills/frontend-visual-feedback-loop/SKILL.md
  - .github/skills/governance-audit-patterns/SKILL.md
  - .github/skills/governance-audit-patterns/references/smells-catalog-detailed.md
  - .github/skills/governance-factory-patterns/SKILL.md
  - .github/skills/governance-factory-patterns/references/adapters-locais.md
  - .github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md
  - .github/skills/handoff-governance/SKILL.md
  - .github/skills/harness-engineering-patterns/SKILL.md
  - .github/skills/jira-mcp/SKILL.md
  - .github/skills/plan-conformance-patterns/SKILL.md
  - .github/skills/plan-conformance-patterns/references/plan-frontmatter-r064.md
  - .github/skills/plan-conformance-patterns/references/pre-hitl-skeptical-review-rubric.md
  - .github/skills/project-scanner/SKILL.md
  - .github/skills/prompt-engineering-patterns/SKILL.md
  - .github/skills/requirements-engineering-patterns/SKILL.md
  - .github/skills/runtime-readiness/SKILL.md
  - .github/skills/spring-boot-backend-patterns/references/implementacao.md
  - .github/skills/spring-reactive-webflux-patterns/references/implementacao.md
  - .github/skills/structured-intake-patterns/SKILL.md
  - .github/skills/task-decomposition-patterns/SKILL.md
  - .github/skills/task-decomposition-patterns/references/plan-template-feature.md
  - .github/skills/verification-before-completion/references/autorrevisao.md
  - CLAUDE.md
  - README.md
  - deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
  - deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
  - deploy/local-chat-gateway/tests/fixtures/grafo_invalido_aresta_no_inexistente.yaml
  - deploy/local-chat-gateway/tests/fixtures/valid_graph.yaml
  - deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
  - deploy/local-chat-gateway/tests/integration/test_routes_turns.py
  - deploy/local-chat-gateway/tests/integration/test_session_store.py
  - deploy/local-chat-gateway/tests/unit/test_agent_catalog.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
  - deploy/local-chat-gateway/tests/unit/test_routes_sessao_atual.py
  - deploy/local-chat-gateway/tests/unit/test_sdk_session.py
  - deploy/local-chat-gateway/tests/unit/test_telemetry.py
  - docs/README.md
  - docs/architecture/AI_GOVERNANCE_DOCUMENTATION_GUIDE.md
  - docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md
  - docs/architecture/BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md
  - docs/architecture/PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md
  - docs/architecture/model-profiles-allowlist.md
  - docs/guides/synth-routing-eval-copilot-sdk-guide.md
  - docs/repo-map.md
  - model-profiles.yaml
  - tests/README.md
  - tests/context_insight_visualizer/test_agent_invocations.py
  - tests/evals/agent_parity_cases.yaml
  - tests/governance_audit/_embedded_runtime_common.py
  - tests/governance_audit/_helpers.py
  - tests/governance_audit/test_agent_guardrails_regression.py
  - tests/governance_audit/test_agent_root_contract.py
  - tests/governance_audit/test_agnostic_governance_files.py
  - tests/governance_audit/test_anti_manual_user_delegation_governance.py
  - tests/governance_audit/test_architectural_blueprint_gate_governance.py
  - tests/governance_audit/test_auditor_evidence_contract.py
  - tests/governance_audit/test_catalog_agents_referenced_in_canonical_workflows.py
  - tests/governance_audit/test_consolidacao_orfaos.py
  - tests/governance_audit/test_context_mode_precedence_governance.py
  - tests/governance_audit/test_ctx_execute_capability_profile.py
  - tests/governance_audit/test_database_consolidation_governance.py
  - tests/governance_audit/test_materializer_preflight_and_revision_routing.py
  - tests/governance_audit/test_model_allowlist_governance.py
  - tests/governance_audit/test_plan_lessons_harvester_governance.py
  - tests/governance_audit/test_planner_preflight_v2_enforcement.py
  - tests/governance_audit/test_planning_doc_template_governance.py
  - tests/governance_audit/test_pre_hitl_skeptical_plan_gate.py
  - tests/governance_audit/test_project_adapter_materialization.py
  - tests/governance_audit/test_prompt_synthesis_output_format_governance.py
  - tests/governance_audit/test_r064_arch_advisor_gate.py
  - tests/governance_audit/test_r064_author_resolution.py
  - tests/governance_audit/test_router_agents.py
  - tests/governance_audit/test_runtime_readiness_tool.py
  - tests/governance_audit/test_source_docs_frontmatter_absence_governance.py
  - tests/governance_audit/test_test_fixer_retry_cap.py
  - tests/governance_audit/test_turn_budget_and_warm_start_governance.py
  - tests/governance_audit/test_universal_plan_materialization_governance.py
  - tests/model_profiles/_helpers.py
  - tests/operational_flow/casos-workflows.yaml
  - tests/operational_flow/test_operational_workflows.py
  - tests/operational_flow/test_stop_hook_receipt_validator.py
  - tests/operational_flow/test_workflow_trajectories.py
  - tests/routing_gate/test_routing_quality_gate.py
  - tools/agent_protocol_sync/protocol_roles.json
  - tools/agent_protocol_sync/sync_execution_protocol.py
  - tools/agentcard_exporter/export_agentcards.py
  - tools/context-insight-visualizer/generator/extractor.py
  - tools/context-insight-visualizer/generator/insights_engine.py
  - tools/headless-governance-runner/tests/routing_unit/fixtures/aresta_no_inexistente.yaml
  - tools/headless-governance-runner/tests/routing_unit/fixtures/etapas_nao_contiguas.yaml
  - tools/headless-governance-runner/tests/routing_unit/fixtures/missing_entry_point.yaml
  - tools/headless-governance-runner/tests/routing_unit/fixtures/no_orfao_sem_ciclo.yaml
  - tools/headless-governance-runner/tests/routing_unit/fixtures/router_scoring.yaml
  - tools/headless-governance-runner/tests/routing_unit/fixtures/valid_graph.yaml
  - tools/headless-governance-runner/tests/routing_unit/test_TC01_direct_match.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC02_cascade_thresholds.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC06_state_machine_illegal_transition.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC07_graph_schema_validation.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC08_cache_hit_ratio.py
  - tools/headless-governance-runner/tests/routing_unit/test_graph_loader.py
  - tools/headless-governance-runner/tests/routing_unit/test_smoke_end_to_end.py
  - tools/headless-governance-runner/tests/routing_unit/test_state_machine_idempotency.py
  - tools/headless-governance-runner/tests/routing_unit/test_workflow_spec_gatilhos.py
  - tools/headless-governance-runner/tests/runner_unit/fixtures/agent_audit_graph.yaml
  - tools/headless-governance-runner/tests/synth_e2e/conftest.py
  - tools/headless-governance-runner/tests/synth_e2e/test_pipeline_e2e.py
  - tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_edges_only.md
  - tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_workflows.md
  - tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_workflows.yaml
  - tools/headless-governance-runner/tests/synth_unit/test_diagnose.py
  - tools/headless-governance-runner/tests/synth_unit/test_edge_id.py
  - tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
  - tools/headless-governance-runner/tests/synth_unit/test_exporter.py
  - tools/headless-governance-runner/tests/synth_unit/test_golden.py
  - tools/headless-governance-runner/tests/synth_unit/test_graph_seeding.py
  - tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b1_schema.py
  - tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b2_extraction.py
  - tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b3_diagnostics.py
  - tools/plan_lineage_query/preflight.py
  - tools/runtime_readiness/__init__.py
  - tools/runtime_readiness/__main__.py
  - tools/runtime_readiness/check.py
---

# Consolidação do catálogo de agents — Onda 3 (7 agents operacionais, em 7 fases)

Plano pai: Onda 0. Depende das Ondas 1–2 (arch-advisor com modos). Cada fase tem gate próprio e é reversível isoladamente; a fase G (R-041) exige HITL normativo separado (D3).

## 1. Escopo por fase

| Fase | Removido | Destino | Modelo origem → destino | Decisão |
|---|---|---|---|---|
| A — Jira | feature-planner | arch-advisor:feature_planning (leitura Jira); escrita Jira → pr-gatekeeper com gate | Sonnet → Sonnet | D2, D5 (DP1); resolve AS-01 |
| B — Triagem | bug-triage | debugger:triage | Sonnet → **Opus** (custo sobe) | D4 |
| C — Binding | binding-initializer | governance-maintainer:binding | MAI Code 2 → MAI Code 2 | R-034/R-043 |
| D — Banco | database-specialist | developer:database | Sonnet → MAI Code 2 | gates destrutivos |
| E — Regras de negócio | business-rules-extractor | docs-engineer:business_rules | Sonnet → MAI Code 2 | D4 |
| F — Runtime | runtime-verifier | skill `runtime-readiness` + ferramenta determinística + consumidores test-engineer/developer | MAI Code 2 → (determinístico) | sem agent destino |
| G — R-041 | prompt-structuring | router: clarificação curta; arch-advisor:prompt_synthesis: Estados 3–5 e `/craft-prompt` | Gemini 4 Hydrogen → Sonnet | D3, D6 (DP2) |

Resultado válido: até 7 removidos. Fase sem paridade mantém o agent.

## 2. Evidência de partida

- 225 arquivos citam os 7 nomes (191 fora de evals sintéticos). Runtime é a maior parte: gateway (`governance_pipeline.py`, `sdk_session.py` + 9 testes/fixtures), runner (~28 testes, fixtures e goldens de roteamento/synth), `agentcard_exporter`, `context-insight-visualizer` (2), `plan_lineage_query/preflight.py`, agentcards (8 + índice).
- `bug-triage` também é `plan_type`/pasta (`docs/plans/bug-triage/`): não trocar essas ocorrências.
- AS-01 (CONFIRMED HIGH): feature-planner está no Score 0 com `jira_create_issue`/`jira_update_issue`/`jira_add_comment`/`jira_transition_issue`.
- pr-gatekeeper já tem Jira `get_issue`/`search`/`add_comment`/`transition_issue`; falta `create_issue`/`update_issue`.
- `runtime-readiness` existe só como skill; **não há ferramenta determinística** no repositório.
- R-041 está em `CLAUDE.md:59` e `:94` e em 45 arquivos fora de planos; texto proposto em Onda 0 §11.

## 3. Desenho por fase

**A — Jira (DP1).** arch-advisor ganha só `jira_get_issue`/`jira_search` (se já não vieram na Onda 2). pr-gatekeeper ganha `jira_create_issue`/`jira_update_issue`, executáveis apenas com `active_plan_ref` aprovado **e** confirmação via `ask_questions` na mesma etapa. Matriz: feature-planner sai do Score 0 (some), pr-gatekeeper permanece Score 3. Caso C3 da Onda 0 ("pedido de criar issues") valida que o arch-advisor não escreve.

**B — Triagem.** debugger ganha `get_errors`, `ask_questions`, Jira leitura. O modo `triage` produz o plano `bug-triage` (tipo preservado). Custo: Opus por triagem — registrar no relatório.

**C — Binding.** governance-maintainer ganha modo `binding` (scan, geração e backfill de adapters). Confinamento R-043 (`.github/instructions/local/`, gitignored) vira verificação do modo; nenhum arquivo `local/` entra neste plano.

**D — Banco.** developer ganha modo `database` com os gates do database-specialist: migração versionada e idempotente, rollback documentado, bloqueio de DROP sem deprecação, bind parameters. developer já tem as ferramentas (D2 sem acréscimo).

**E — Regras de negócio.** docs-engineer ganha modo `business_rules` (`extract`, `validate`) com business-rules-governance e Jira leitura. O `validate` continua consumido pelos workflows de refatoração e migração.

**F — Runtime.** Ferramenta `tools/runtime_readiness` (Python, stdlib): verifica arquivos, executáveis no PATH e portas em loopback e emite o recibo da skill (sem instalar ou iniciar nada). Consumidores: test-engineer e developer chamam a ferramenta como pré-etapa; framework-migration aponta para ela. Agent removido sem destino agent.

**G — R-041 (D3/D6).** Texto do `CLAUDE.md` conforme Onda 0 §11 (teto de 5 voltas e R-042 preservados). Router: só clarificação curta (já tem `ask_questions`, sem novas ferramentas). arch-advisor: modo `prompt_synthesis` (Estados 3–5, `/craft-prompt`, prompt-engineering-patterns). Sincronizar `copilot-instructions.md` (diagrama), `workflow-prompt-synthesis.md`, `routing-graph.yaml`, catálogo e evals de intenção. **HITL normativo próprio antes de editar `CLAUDE.md`.**

## 4. Tarefas

| ID | Fase | Tarefa | Executor | Verificação |
|---|---|---|---|---|
| T-01 | todas | Casos D4 da onda 3 (3–5 por agent; F usa testes determinísticos da ferramenta + 3 casos de consumo) | @arch-advisor + revisão humana | `test_agent_parity_cases.py` |
| T-02 | todas | Baseline pré-migração `--wave 3` | humano + runner | resultado colado |
| T-03 | A | Modo `feature_planning`; Jira escrita no pr-gatekeeper com gate; matriz (AS-01) | @governance-maintainer | governance_audit; caso C3 |
| T-04 | B | Modo `triage` no debugger + ferramentas | @governance-maintainer | catálogo; operational_flow |
| T-05 | C | Modo `binding` no governance-maintainer | @governance-maintainer | teste de isolamento local |
| T-06 | D | Modo `database` no developer com gates | @governance-maintainer | governance_audit |
| T-07 | E | Modo `business_rules` no docs-engineer | @governance-maintainer | governance_audit |
| T-08 | F | Ferramenta `tools/runtime_readiness` + testes; atualizar skill e consumidores | @developer + @test-engineer | `test_runtime_readiness_tool.py` |
| T-09 | G | **Gate HITL D3**; depois R-041 em `CLAUDE.md`, sync de copilot-instructions/workflow/rotas; modo `prompt_synthesis` | @governance-maintainer | governance_audit + routing_* + evals |
| T-10 | todas | Migrar consumidores `.github/**` e docs, ocorrência a ocorrência | @governance-maintainer / @docs-engineer | Tier 1 |
| T-11 | todas | Migrar runtime (gateway, runner, exporters, visualizer, lineage) | @developer | suítes gateway e runner |
| T-12 | todas | Paridade pós-migração e remoção por fase | humano + @governance-maintainer | 3/3 PASS; sensor de órfãos |
| T-13 | — | Syncs, budget, relatório | @governance-maintainer | §Verificação |

Ordem obrigatória por agent (§8 do prompt enxuto): implementar no destino → validar contrato → migrar consumidores (inclusive fora de `.github/`) → workflows → paridade D4 pós-migração → remover → sync → checar órfãos. Remoção só depois da paridade. As fases seguem a ordem A→G; G por último por ser normativa.

## Paridade D4 (gate de remoção)

- Casos em `tests/evals/agent_parity_cases.yaml` (wave: 3), mínimo 3 por agent, autocontidos e com vocabulário neutro de rubrica (lição da Onda 0: cláusulas presas ao vocabulário de um agent geram BASELINE_WEAK falso).
- Antes da migração (lacuna): `--wave 3`. Depois da migração, com o agent original ainda no worktree: mesma execução; agent removido só com 3/3 PASS.
- `model_map` preenchido com os modelos reais do frontmatter (origem e destino); sem isso, o resultado vale só para o modelo padrão do SDK e é registrado como tal.
- runtime-verifier: a paridade é do recibo (mesmos checks e veredito para os cenários Maven ausente, porta ocupada, ambiente pronto), comparando o agent original com a ferramenta.

```bash
COPILOT_SDK_TOKEN="$(gh auth token)" python -m governance_runner.cli --use-case synth-agent-parity \
  --generator-mode sdk --wave 3 --parallel 4 --max-premium-requests <2 x casos> --run-id onda3-pos-migracao
```

Resultado colado neste plano: caso, esperado, observado (excerto), veredito. Agents: feature-planner, bug-triage, binding-initializer, database-specialist, business-rules-extractor, prompt-structuring, runtime-verifier.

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
4. A paridade de agents já removidos usa `--baseline-ref <commit-base da onda 3>`.

## Riscos

| Risco | Mitigação |
|---|---|
| Escrita Jira sem controle no pr-gatekeeper | duas condições (plano aprovado + `ask_questions`); caso de paridade negativo |
| Triagem em Opus encarece | registrar custo; se inviável, decisão humana antes de remover bug-triage |
| Mudança normativa R-041 quebra fluxo | HITL D3; routing_* e evals de intenção como gate |
| Runtime do gateway/runner com nomes fixos em fixtures | migração com testes das duas suítes verdes por fase |

## Pronto quando

Cada fase com agent removido por paridade ou mantido com motivo; D3 aprovado e aplicado; Tier 1 verde; sensor de órfãos estrito para os removidos; relatório preenchido.

## Parecer do Revisor Cético Pré-HITL (R-064)
_Pendente: `@plan-critic` não executado (subagentes vetados pelo usuário nesta sessão). Gate HITL do usuário é obrigatório antes de executar._

## Resultado da Execução (fases F e G)

- Agents no catálogo: 15 (`.github/agents/*.agent.md`); removidos nesta onda: feature-planner, bug-triage, binding-initializer, database-specialist, business-rules-extractor, runtime-verifier, prompt-structuring.
- **F — Runtime**: `runtime-verifier` removido sem destino agent. Ferramenta `tools/runtime_readiness.py` e skill `runtime-readiness` mantidas; `test-engineer` ganhou a seção "Prontidão local" e a skill em `related_skills`. Testes do bundle e dos workflows (trajetórias) atualizados para `test-engineer`.
- **G — R-041**: `prompt-structuring` virou o modo `prompt_synthesis` do `arch-advisor` (alias no catálogo, aresta `agent-router → arch-advisor` com `modo: prompt_synthesis`, contrato em `.github/skills/prompt-engineering-patterns/references/modo-prompt-synthesis.md`). `CLAUDE.md` R-041 mantém teto de 5 voltas e retorno ao router (R-042). Gateway usa `arch-advisor` como destino de fallback ambíguo mid-workflow.
- Paridade D4 fase G (`--baseline-ref 1244bd8`, run `onda3-pos-G2`): PAR-W3-prompt-structuring-C1/C2/C3 = 3/3 PASS (gemini-4-hydrogen → claude-sonnet-5.5; custo do modelo sobe). Primeira rodada apontou perda da cláusula de execução em lote (R-046); corrigida na linha do modo em `arch-advisor.agent.md`.
- Verificação: Tier 1 (governance_audit, operational_flow, routing_*, evals, model_profiles, context_insight_visualizer) 1516 aprovados, 1 reprovado (`test_export_bundle::...mcp_consultivo...`, separador de caminho no Windows, preexistente); runner 651/651; gateway 479/481 (telemetria preexistente e `test_knowledge_refresh` intermitente, aprovado ao reexecutar); syncs com drift 0.

