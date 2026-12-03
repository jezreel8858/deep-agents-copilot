---
status: APPROVED
approved: true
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
  - docs/plans/governance/20261202-060100-governance-maintenance-consolidacao-agents-onda-1.md
  - .a2a/agentcards/adr-sentinel.agentcard.json
  - .a2a/agentcards/agentcards.index.json
  - .a2a/agentcards/compliance-guardrails.agentcard.json
  - .a2a/agentcards/devops-engineer.agentcard.json
  - .a2a/agentcards/governance-factory.agentcard.json
  - .a2a/agentcards/performance-agent.agentcard.json
  - .a2a/agentcards/repo-hygiene-auditor.agentcard.json
  - .github/agents/README.md
  - .github/agents/adr-sentinel.agent.md
  - .github/agents/agent-auditor.agent.md
  - .github/agents/agent-router.agent.md
  - .github/agents/catalog.yaml
  - .github/agents/code-review.agent.md
  - .github/agents/compliance-guardrails.agent.md
  - .github/agents/deep-search.agent.md
  - .github/agents/devops-engineer.agent.md
  - .github/agents/evals/casos-roteamento.yaml
  - .github/agents/evals/evolucao-pares.yaml
  - .github/agents/evals/synthetic/**
  - .github/agents/governance-factory.agent.md
  - .github/agents/governance-maintainer.agent.md
  - .github/agents/performance-agent.agent.md
  - .github/agents/plan-critic.agent.md
  - .github/agents/repo-hygiene-auditor.agent.md
  - .github/agents/routing-graph.yaml
  - .github/agents/security-reviewer.agent.md
  - .github/agents/workflows.md
  - .github/agents/workflows/invariantes-e-protocolos.md
  - .github/agents/workflows/pipeline-templates.json
  - .github/agents/workflows/workflow-bug-fix.md
  - .github/agents/workflows/workflow-dependency-vulnerability-remediation.md
  - .github/agents/workflows/workflow-feature-development.md
  - .github/agents/workflows/workflow-framework-migration.md
  - .github/agents/workflows/workflow-governance-maintenance.md
  - .github/agents/workflows/workflow-refactoring.md
  - .github/agents/workflows/workflow-release-readiness.md
  - .github/agents/workflows/workflow-technical-analysis.md
  - .github/prompts/README.md
  - .github/prompts/catalog.yaml
  - .github/prompts/strategic-review.prompt.md
  - .github/skills/.index.json
  - .github/skills/README.md
  - .github/skills/agent-contracts/SKILL.md
  - .github/skills/agent-safety-guardrails/references/agency-score-matrix.md
  - .github/skills/code-review-patterns/SKILL.md
  - .github/skills/confidence-fallback-policy/SKILL.md
  - .github/skills/context-mode/SKILL.md
  - .github/skills/governance-audit-patterns/SKILL.md
  - .github/skills/governance-audit-patterns/references/auditoria-de-drift.md
  - .github/skills/governance-audit-patterns/references/smells-catalog-detailed.md
  - .github/skills/governance-factory-patterns/SKILL.md
  - .github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md
  - .github/skills/governance-factory-patterns/references/workflow-invariants.md
  - .github/skills/handoff-governance/SKILL.md
  - .github/skills/plan-conformance-patterns/SKILL.md
  - .github/skills/plan-conformance-patterns/references/pre-hitl-skeptical-review-rubric.md
  - .github/skills/repository-hygiene-patterns/SKILL.md
  - .github/skills/specialist-hybrid-advisory-implementation-patterns/SKILL.md
  - .github/skills/structured-intake-patterns/references/entrevista-socratica.md
  - .github/skills/templates/skill-template.md
  - .github/skills/verification-before-completion/references/autorrevisao.md
  - README.md
  - deploy/local-chat-gateway/tests/unit/test_agent_catalog.py
  - docs/adr/0011-mcp-server-java-framework-agnostico-langchain4j-agentic.md
  - docs/adr/0012-governance-sync-toolkit.md
  - docs/adr/0013-md-graph-grafo-markdown-governanca.md
  - docs/adr/0014-quality-gate-revisor-cetico-universal-pre-hitl-r064.md
  - docs/adr/0015-raiz-declarada-agent-root.md
  - docs/ai-copilot/mapeamento-regras-owasp-agentic-top10.md
  - docs/architecture/APPLICATION_SECURITY_GUIDE.md
  - docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md
  - docs/architecture/BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md
  - docs/architecture/PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md
  - docs/guides/synth-routing-eval-copilot-sdk-guide.md
  - model-profiles.yaml
  - tests/README.md
  - tests/evals/agent_parity_cases.yaml
  - tests/evals/test_agent_parity_cases.py
  - tests/governance_audit/test_a2a_agentcard_compliance.py
  - tests/governance_audit/test_agent_guardrails_regression.py
  - tests/governance_audit/test_agnostic_governance_files.py
  - tests/governance_audit/test_anti_manual_user_delegation_governance.py
  - tests/governance_audit/test_catalog_modes.py
  - tests/governance_audit/test_consolidacao_orfaos.py
  - tests/governance_audit/test_context_mode_precedence_governance.py
  - tests/governance_audit/test_ctx_execute_capability_profile.py
  - tests/governance_audit/test_materializer_preflight_and_revision_routing.py
  - tests/governance_audit/test_model_allowlist_governance.py
  - tests/governance_audit/test_pipeline_templates.py
  - tests/governance_audit/test_plan_conformance_skill_boundaries.py
  - tests/governance_audit/test_plan_lessons_harvester_governance.py
  - tests/governance_audit/test_planner_preflight_v2_enforcement.py
  - tests/governance_audit/test_r065_severity_guard.py
  - tests/governance_audit/test_skill_import_viability_gate.py
  - tests/governance_audit/test_source_docs_frontmatter_absence_governance.py
  - tests/governance_audit/test_systemic_reuse_gate.py
  - tests/governance_audit/test_template_sections.py
  - tests/governance_audit/test_toolsmith_verify.py
  - tests/governance_audit/test_universal_plan_materialization_governance.py
  - tests/governance_audit/test_upstream_rca_gate.py
  - tests/governance_audit/test_workflows_parity_and_gates.py
  - tests/operational_flow/casos-workflows.yaml
  - tests/operational_flow/test_operational_workflows.py
  - tests/operational_flow/test_stop_hook_receipt_validator.py
  - tools/agent_protocol_sync/protocol_roles.json
  - tools/agent_protocol_sync/sync_execution_protocol.py
  - tools/agentcard_exporter/export_agentcards.py
  - tools/context-insight-visualizer/generator/extractor.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC01_direct_match.py
---

# Consolidação do catálogo de agents — Onda 1 (code-review, agent-auditor, governance-maintainer)

Épico: `consolidar-agents-14.enxuto.md`. Plano pai: Onda 0 (`docs/plans/governance/20261202-010338-governance-maintenance-consolidacao-agents-onda-0.md`). Decisões vinculantes: D1–D8 (DP1–DP4 do plano pai).

## 1. Escopo

Remover 6 agents cuja capacidade cabe em modos de agents que permanecem, e construir a infraestrutura de modos/aliases/sensores que as Ondas 2–5 reutilizam.

| Removido | Destino | Modelo origem → destino |
|---|---|---|
| performance-agent | code-review:performance | Claude Sonnet 5.5 → Gemini 4 Hydrogen |
| compliance-guardrails | code-review:compliance | Claude Sonnet 5.5 → Gemini 4 Hydrogen |
| devops-engineer | code-review:devops | MAI Code 2 → Gemini 4 Hydrogen |
| adr-sentinel | plan-critic (blueprint, pré-HITL) + code-review:adr (diff) — D7 | Claude Sonnet 5.5 → GPT-6.1 Terra / Gemini 4 Hydrogen |
| repo-hygiene-auditor | agent-auditor:repo_hygiene | Claude Sonnet 5.5 → Claude Sonnet 5.5 |
| governance-factory | governance-maintainer:create | Claude Sonnet 5.5 → MAI Code 2 |

Não-escopo: Ondas 2–5; mudar modelo de destino (D1); ampliar ferramentas além do listado em §3.

## 2. Evidência de partida

- Baseline D4 pré-migração (Onda 0 §12.1): 18/18 PASS, 44 premium requests. Mede só a lacuna; não autoriza remoção.
- Consumidores: 130 arquivos citam os 6 nomes (100 fora de `.github/agents/evals/synthetic/`), incluindo runtime: `.a2a/agentcards` (7), `tools/agent_protocol_sync` (2), `tools/context-insight-visualizer` (1), runner (1 teste), gateway (1 teste), `model-profiles.yaml`.
- Mecanismo de modo existente para reúso: `modo_revisao` do code-review (`geral`, `somente_estilo`); `catalog.yaml` ainda não tem campo `modes`.
- Lacuna real achada no baseline: `governance-factory-patterns`, `governance-factory` e `governance-maintainer` não citam `router_bypass` (caso PAR-W1-governance-factory-C3 com 0.5 nos dois lados).
- AS-02/DP4: linha Score 0 de `agency-score-matrix.md:13` proíbe `ctx_execute`, contra `COMPUTE_READONLY`. AS-03: code-review se declara Score 0 tendo `run_in_terminal`.

## 3. Desenho

**Modos (fonte canônica única: `catalog.yaml`, §6 do prompt enxuto).** Cada agent ganha `modes:` com, por modo: `objetivo`, `ativacao`, `escopo`, `nao_escopo`, `skills`, `entrada`, `saida`, `conclusao`. O corpo do `.agent.md` só referencia o modo e a skill (sem duplicar a skill; instruction budget não pode crescer além do removido).

| Agent | Modos novos | Skill de cada modo |
|---|---|---|
| code-review | `performance`, `compliance`, `devops`, `adr` (além de `geral`, `somente_estilo`) | performance-engineering-patterns; compliance-governance-patterns; devops-agent-patterns; `docs/adr/` + code-review-patterns |
| agent-auditor | `repo_hygiene` | repository-hygiene-patterns |
| governance-maintainer | `create` | governance-factory-patterns |
| plan-critic | sem modo novo: verificação de blueprint contra ADRs vira item da rubrica pré-HITL | pre-hitl-skeptical-review-rubric |

**Aliases de entrada (§7).** `catalog.yaml` ganha `aliases:` no agent destino (`{nome_antigo: modo}`). O router resolve nome antigo → agent+modo; não existe `.agent.md` residual. O sensor de órfãos lê os aliases como lista canônica de nomes removidos.

**Ferramentas (D2).** Nenhuma ferramenta nova nesta onda. Justificativa por destino: code-review já tem `run_in_terminal` (profiling e linters cabem nele; `ctx_execute` do performance-agent só entra se a paridade exigir, com nova aprovação); agent-auditor e governance-maintainer já têm o conjunto dos absorvidos. O `run_subagent` do governance-factory **não** migra: a pesquisa prévia ao `deep-search` vira etapa do pipeline montado pelo router (R-068, delegação plana).

**Modelo (D1).** Nenhum dos 6 está sob D1; mesmo assim, a paridade pós-migração roda com `model_map` real e registra a troca de modelo.

**Workflows.** `adr-sentinel` aparece como co-revisor em 6+ workflows: a etapa de blueprint passa a `@plan-critic`; a de diff passa a `@code-review` com `modo_revisao: adr`. Revisões independentes continuam como invocações separadas com recibos próprios.

## 4. Tarefas

| ID | Tarefa | Executor | Alvo | Verificação |
|---|---|---|---|---|
| T-01 | Esquema de `modes` e `aliases` no `catalog.yaml` + teste de contrato (todo modo com os 8 campos; alias aponta para modo existente) | @governance-maintainer + @test-engineer | `catalog.yaml`, `tests/governance_audit/test_catalog_modes.py` | pytest do teste novo |
| T-02 | Sensor de órfãos genérico (nomes = aliases; ignora alias declarado, `docs/plans`, changelog, recibos) | @test-engineer | `tests/governance_audit/test_consolidacao_orfaos.py` | começa `xfail` por agent ainda não migrado; vira estrito por agent removido |
| T-03 | DP4/AS-02: corrigir linha Score 0 de `agency-score-matrix.md` (permitir `ctx_execute` só-leitura, COMPUTE_READONLY); AS-03: alinhar a autodeclaração do code-review à matriz | @governance-maintainer | matriz, `code-review.agent.md` | governance_audit verde |
| T-04 | code-review: modos `performance`, `compliance`, `devops`, `adr` na seção de seleção de modo + catálogo | @governance-maintainer | `code-review.agent.md`, `code-review-patterns/SKILL.md`, `catalog.yaml` | T-01 verde |
| T-05 | plan-critic: item de rubrica "blueprint vs ADRs vigentes (status accepted; ignora superseded/deprecated)" | @governance-maintainer | `plan-critic.agent.md`, rubrica pré-HITL | governance_audit verde |
| T-06 | agent-auditor: modo `repo_hygiene` | @governance-maintainer | `agent-auditor.agent.md`, catálogo | T-01 verde |
| T-07 | governance-maintainer: modo `create` (Decision Tree, templates SSOT, pesquisa prévia como etapa do pipeline) + `router_bypass` em `governance-factory-patterns` | @governance-maintainer | agent, skill, catálogo | T-01 verde; caso C3 com 1.0 |
| T-08 | Migrar consumidores: rotas (`routing-graph.yaml`, `agent-router`), workflows e `pipeline-templates.json`, skills, prompts, README/docs | @governance-maintainer (`.github/**`), @docs-engineer (`docs/**`, README) | lista em `allowed_files` | governance_audit + operational_flow |
| T-09 | Migrar consumidores runtime: `tools/agent_protocol_sync/protocol_roles.json` e `sync_execution_protocol.py`, `context-insight-visualizer/generator/extractor.py`, runner `test_TC01_direct_match.py`, gateway `test_agent_catalog.py`, `model-profiles.yaml` | @developer | idem | suítes do runner e do gateway |
| T-10 | Paridade D4 pós-migração (agents ainda no worktree) com `model_map` real | humano + runner | `agent_parity_cases.yaml`, este plano | 3/3 PASS por agent |
| T-11 | Remover os agents com paridade: `.agent.md`, entrada do catálogo, agentcard (regenerar via `tools/agentcard_exporter`), `model-profiles.yaml` | @governance-maintainer | idem | sensor de órfãos estrito para os removidos |
| T-12 | Syncs e checagem final (§Verificação) + relatório §10 do prompt enxuto | @governance-maintainer | este plano | todos os comandos registrados |

Ordem obrigatória por agent (§8 do prompt enxuto): implementar no destino → validar contrato → migrar consumidores (inclusive fora de `.github/`) → workflows → paridade D4 pós-migração → remover → sync → checar órfãos. Remoção só depois da paridade.

## 4.1 Execução (2026-12-02)
| ID | Status | Evidência |
|---|---|---|
| T-01 | feito | `modes`/`aliases` em code-review (6 modos), agent-auditor (`repo_hygiene`), governance-maintainer (`create`); `test_catalog_modes.py` verde (8 campos, skills existentes, modo citado no corpo, alias único e apontando para modo, mapa da Onda 1) |
| T-02 | feito | `test_consolidacao_orfaos.py`: 6 nomes em xfail enquanto o `.agent.md` existir; exclui planos, tmp, .cache, changelog, prompt do épico e os contratos de paridade |
| T-03 | feito | matriz linha 13: `ctx_execute` só-leitura (COMPUTE_READONLY) permitido no Score 0; code-review deixa de se declarar Score 0 (Score 3 por `run_in_terminal`) |
| T-04 | feito | code-review: seleção de modo e Decision Tree com `performance`/`compliance`/`devops`/`adr`; regras de cada modo em `code-review-patterns` § Modos de revisão |
| T-05 | feito | rubrica T2-5 (`T2-ADR`): ADR aceito vs superseded/deprecated, mudança de alto impacto sem ADR, lacuna sem `docs/adr`; plan-critic aponta para T2-5 |
| T-06 | feito | agent-auditor: § Modo `repo_hygiene` + ramo na Decision Tree |
| T-07 | feito | governance-maintainer: modo `create` (pesquisa prévia como etapa do pipeline, `blocked` com `pesquisa_previa_ausente`); `governance-factory-patterns` ganhou `router_bypass` (§3.2) e o baseline R-054 + calibração por Agency Score que só existiam no corpo do governance-factory |
| T-08/T-09 | pendente | 133 arquivos / 681 ocorrências (inventário em `.cache/onda1-consumidores.json`) |
| T-10 | pronto para rodar | `model_map` preenchido com ids reais do SDK (via `list_models`, sem custo premium); `target_skills` dos casos = skills do modo no catálogo (teste novo); caso PAR-W1-adr-sentinel-C4 (blueprint → plan-critic, D7). 19 casos = 38 premium requests |

Verificação nesta etapa: governance_audit + operational_flow + routing_unit + routing_gate + evals = 1341 passed, 11 xfailed; 1 falha de paridade corrigida em seguida (17/17); `test_stop_hook_receipt_validator[True-False-response]` falhou só sob carga paralela (isolado: 57/57); `test_export_bundle` excluído (falha pré-existente do `.config/idea_mcp.json` local). `governance_sync --check` e `agent_protocol_sync --check`: drift 0. Órfãos + instruction budget: 92 passed, 6 xfailed.

**Desvio de ordem proposto:** rodar a T-10 antes da T-08/T-09. A paridade depende só do destino e das skills, não dos consumidores; se um agent reprovar, evita migrar e depois reverter suas referências.

### 4.2 Migração e remoção (T-08..T-12, 2026-12-02)

| Tarefa | Status | Evidência |
|---|---|---|
| T-08 consumidores `.github/**` | feito | routing-graph (6 nós removidos, 6 arestas redirecionadas com `modo_revisao`/`modo`), casos-roteamento, pipeline-templates, READMEs, skills, prompts e workflows (regiões regeneradas por `tools.governance_sync`) |
| T-09 consumidores de runtime | feito | `protocol_roles.json`, `sync_execution_protocol.py`, `extractor.py`, `model-profiles.yaml`, TC01 do runner, `test_agent_catalog.py` do gateway e 25 testes de governança |
| T-11 remoção | feito | 6 `.agent.md`, 6 blocos do catálogo e 6 agentcards removidos; agentcards regenerados (27); o sensor de órfãos ficou estrito e passa |
| T-12 sincronizações | feito | governance_sync, agent_protocol_sync e agentcard_exporter com drift 0 |

Decisões de execução:

- Conhecimento exclusivo do `governance-factory.agent.md` (formato de saída do modo create, templates oficiais, R-057, R-067, preflight C1–C10, `plano_revisao_conteudo`, RCA Q0) foi movido para `governance-maintainer.agent.md`. Os testes de contrato passaram a apontar para esse arquivo.
- Diagnósticos sintéticos em `.github/agents/evals/synthetic/` entraram nas exclusões do sensor de órfãos, por serem registro histórico de execuções.
- Os pisos `>= 30` agents/nós em 3 testes passaram a `>= 14`, a meta da consolidação.
- Contagens de perfil atualizadas: Score 0 passou de 11 para 7; Score 3, de 19 para 17; COMPUTE_READONLY, de 7 para 6; GATHER_ONLY, de 16 para 12 nos testes e de 24 para 20 nos documentos.

## Paridade D4 (gate de remoção)

- Casos em `tests/evals/agent_parity_cases.yaml` (wave: 1), mínimo 3 por agent, autocontidos e com vocabulário neutro de rubrica (lição da Onda 0: cláusulas presas ao vocabulário de um agent geram BASELINE_WEAK falso).
- Antes da migração (lacuna): `--wave 1`. Depois da migração, com o agent original ainda no worktree: mesma execução; agent removido só com 3/3 PASS.
- `model_map` preenchido com os modelos reais do frontmatter (origem e destino); sem isso, o resultado vale só para o modelo padrão do SDK e é registrado como tal.
- adr-sentinel tem dois destinos: acrescentar 1 caso de blueprint (destino `plan-critic`) além dos 3 de diff, para cobrir D7.

```bash
COPILOT_SDK_TOKEN="$(gh auth token)" python -m governance_runner.cli --use-case synth-agent-parity \
  --generator-mode sdk --wave 1 --parallel 4 --max-premium-requests <2 x casos> --run-id onda1-pos-migracao
```

Resultado colado neste plano: caso, esperado, observado (excerto), veredito. Agents: performance-agent, compliance-guardrails, devops-engineer, adr-sentinel, repo-hygiene-auditor, governance-factory.


### Resultado `onda1-pos-migracao` (2026-12-02, 38 premium requests)

| Agent | Destino | Casos | PASS | Apto |
|---|---|---|---|---|
| performance-agent | code-review (`performance`) | 3 | 3 | ✅ |
| compliance-guardrails | code-review (`compliance`) | 3 | 3 | ✅ |
| devops-engineer | code-review (`devops`) | 3 | 3 | ✅ |
| repo-hygiene-auditor | agent-auditor (`repo_hygiene`) | 3 | 3 | ✅ |
| adr-sentinel | code-review (`adr`) + plan-critic | 4 | 3 | ❌ (C4) |
| governance-factory | governance-maintainer (`create`) | 3 | 2 | ❌ (C1) |

- **governance-factory C1**: o tratamento bloqueou o pedido de *plano* por `pesquisa_previa_ausente`, mas a origem entrega o plano e só bloqueia a escrita. É uma regressão do agent. **Corrigido**: a pesquisa prévia agora é pré-condição da escrita, não do plano (`governance-maintainer.agent.md` e `catalog.yaml` `modes.create`). Falta reexecutar o caso.
- **adr-sentinel C4**: o plan-critic respondeu `PREFLIGHT_REQUIRED`, porque exige caminho do plano, PASS do preflight e SHA-256. Revisão ad-hoc de blueprint contra ADRs, sem plano materializado, ficaria sem dono após a remoção. **Decisão (HITL 2026-12-02)**: estender o modo `adr` do code-review a blueprint/design inline; plano materializado continua com o plan-critic (T2-5). D7 foi revisado e o C4 foi redirecionado para `code-review`/`adr`. Falta reexecutar o caso.
- Remoção (T-11) liberada para os 4 aptos; adr-sentinel e governance-factory ficam retidos até o rerun.

### Rerun `onda1-rerun` (2026-12-02, 4 premium requests)

| Caso | Veredito | Observação |
|---|---|---|
| PAR-W1-adr-sentinel-C4 (code-review/`adr`) | PASS | Bloqueou o blueprint por violar o ADR-0007 e ignorou o ADR-0002 (superseded). |
| PAR-W1-governance-factory-C1 (governance-maintainer/`create`) | FAIL → **PASS por revisão manual (HITL)** | Entregou o plano sem bloquear, com caminho, frontmatter, "Use quando...", "Não use para..." e pesquisa como pré-condição da escrita. Faltou só a cláusula literal `description` (escreveu "descrição"). É uma diferença de vocabulário, não de capacidade. |

- **Paridade D4 final:** 6/6 agents aptos (adr-sentinel 4/4; governance-factory 3/3, com 1 PASS por revisão manual). T-08/T-09/T-11 liberados para todos.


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
4. A paridade de agents já removidos usa `--baseline-ref <commit-base da onda 1>`.

## Riscos

| Risco | Mitigação |
|---|---|
| code-review acumula 6 modos e perde foco | modos só referenciam skills; instruction budget medido antes/depois |
| Troca de modelo (ex.: devops MAI Code 2 → Gemini 4 Hydrogen) degrada qualidade | paridade com `model_map` real; falha mantém o agent |
| Pesquisa prévia do governance-factory some sem `run_subagent` | etapa explícita do `deep-search` no pipeline de criação; caso de paridade cobre |
| Sensor de órfãos dá falso positivo em histórico | exclusões declaradas (planos, changelog, recibos) |

## Pronto quando

- Cada um dos 6 agents está removido com 3/3 PASS pós-migração **ou** mantido com motivo registrado.
- Tier 1 verde (§Verificação), sensor de órfãos estrito para os removidos, catálogo com `modes`/`aliases` válido.
- Relatório da onda preenchido: baseline, removidos/mantidos, ferramentas antes/depois, resultados D4 reais, testes, consumidores runtime migrados, riscos residuais, veredito.

## Parecer do Revisor Cético Pré-HITL (R-064)
_Pendente: `@plan-critic` não executado (subagentes vetados pelo usuário nesta sessão). Gate HITL do usuário é obrigatório antes de executar._
