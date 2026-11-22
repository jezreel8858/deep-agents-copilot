---
status: APPROVED
approved: true
author: "@agent-root"
plan_type: "governance"
created_at: "2026-11-22"
parent_plan_ref: "docs/plans/governance/20261121-173000-emenda-t02g-prompts-skill-r066-progressive-disclosure.md"
related-planning-doc: "docs/plans/governance/20261121-173000-emenda-t02g-prompts-skill-r066-progressive-disclosure.md"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-gov-plan-rereview-001"
session_id: "sess-20261121-gov-rereview-001"
review_verdict: "PASS_WITH_NITS"
review_rounds: 2
review_tier1: "PASS"
reviewer: "@plan-critic"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  highs: 0
  majors: 0
  mediums: 0
  lows: 2
  minors: 2
  nits: 1
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@agent-root"
post_exec_review_verdict: null
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: null
lessons_extracted: false
allowed_files:
  - "tmp/baseline-governance-audit-failures.txt"
  - "tools/agent_protocol_sync/_execution-protocol-fragment.md"
  - "tools/agent_protocol_sync/README.md"
  - "tools/agent_protocol_sync/sync_execution_protocol.py"
  - "tools/toolsmith_verify.py"
  - "deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py"
  - "deploy/local-chat-gateway/tests/unit/test_agent_catalog.py"
  - ".github/agents/bug-triage.agent.md"
  - ".github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md"
  - ".github/agents/adapter-generator.agent.md"
  - ".github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md"
  - ".github/agents/business-rules-extractor.agent.md"
  - ".github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md"
  - ".github/agents/binding-initializer.agent.md"
  - ".github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md"
  - ".github/agents/governance-factory.agent.md"
  - ".github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md"
  - ".github/agents/tech-solution-architect.agent.md"
  - ".github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md"
  - ".github/agents/*.agent.md"
  - ".github/agents/templates/*.md"
  - ".github/prompts/*.prompt.md"
  - ".github/prompts/templates/prompt-template.md"
  - ".github/skills/*/SKILL.md"
  - ".github/skills/templates/skill-template.md"
  - ".github/skills/agent-safety-guardrails/references/agency-score-matrix.md"
  - ".github/skills/code-tracing/references/plan-template-bug-triage.md"
  - ".github/skills/code-tracing/references/tracing-search-and-parsing-details.md"
  - ".github/skills/governance-audit-patterns/references/plan-template-governance.md"
  - ".github/skills/governance-audit-patterns/references/smells-catalog-detailed.md"
  - ".github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md"
  - ".github/skills/governance-factory-patterns/references/workflow-invariants.md"
  - ".github/skills/harness-eval/references/PROTOCOL.md"
  - ".github/skills/plan-conformance-patterns/references/plan-frontmatter-r064.md"
  - ".github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md"
  - ".github/skills/plan-conformance-patterns/references/pre-hitl-skeptical-review-rubric.md"
  - ".github/skills/refactoring-planning-patterns/references/plan-template-refactor.md"
  - ".github/skills/requirements-engineering-patterns/references/plan-template-requirements.md"
  - ".github/skills/specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md"
  - ".github/skills/test-coverage-governance/references/coverage-calculation-and-reporting.md"
  - ".github/skills/test-coverage-governance/references/plan-template-test-strategy.md"
  - ".github/agents/catalog.yaml"
  - ".github/agents/routing-graph.yaml"
  - ".github/skills/.index.json"
  - ".github/agents/README.md"
  - ".github/agents/workflows.md"
  - ".github/agents/workflows/workflow-governance-maintenance.md"
  - ".github/copilot-instructions.md"
  - ".github/prompts/README.md"
  - ".github/skills/README.md"
  - "CLAUDE.md"
  - "CHANGELOG.md"
  - "README.md"
  - "docs/adr/0013-md-graph-grafo-markdown-governanca.md"
  - "docs/adr/0015-raiz-declarada-agent-root.md"
  - "docs/ai-copilot/mapeamento-regras-owasp-agentic-top10.md"
  - "docs/architecture/AI_GOVERNANCE_DOCUMENTATION_GUIDE.md"
  - "docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md"
  - "docs/repo-map.md"
  - "tests/governance_audit/test_governance_smells.py"
  - "tests/governance_audit/test_instruction_budget.py"
  - "tests/governance_audit/test_r066_progressive_disclosure_budget.py"
  - "tests/governance_audit/test_router_agents.py"
  - "tests/governance_audit/test_sync_execution_protocol_invariants.py"
  - "tests/governance_audit/test_template_sections.py"
  - "tests/routing_gate/test_routing_quality_gate.py"
  - "tests/governance_audit/test_harness_engineering_governance.py"
  - "tests/governance_audit/test_hybrid_model_routing_and_zero_noise_governance.py"
  - "tests/governance_audit/test_plan_conformance_skill_boundaries.py"
  - "tests/governance_audit/test_plan_lessons_harvester_governance.py"
  - "tests/governance_audit/test_planning_doc_template_governance.py"
  - "tests/governance_audit/test_playwright_mcp_frontend_governance.py"
  - "tests/governance_audit/test_pre_hitl_skeptical_plan_gate.py"
  - "tests/governance_audit/test_stack_skills_cross_reference_and_size_outlier.py"
  - "tests/governance_audit/test_telemetry_emission_governance.py"
  - "tests/governance_audit/_helpers.py"
  - "tests/governance_audit/test_agent_guardrails_regression.py"
  - "tests/governance_audit/test_anti_manual_user_delegation_governance.py"
  - "tests/governance_audit/test_architectural_blueprint_gate_governance.py"
  - "tests/governance_audit/test_local_project_isolation.py"
  - "tests/governance_audit/test_migration_engine_governance.py"
  - "tests/governance_audit/test_otel_handoff_hydration_governance.py"
  - "tests/governance_audit/test_prompt_synthesis_output_format_governance.py"
  - "tests/governance_audit/test_r064_otel_correlation_fields.py"
  - "tests/governance_audit/test_systemic_reuse_gate.py"
  - "tests/governance_audit/test_universal_plan_materialization_governance.py"
  - ".githooks/pre-commit"
  - ".githooks/pre-push"
  - "tests/operational_flow/test_git_boundary_gates.py"
  - "tests/operational_flow/test_operational_workflows.py"
  - "tests/governance_audit/test_source_docs_frontmatter_absence_governance.py"
rollback_plan:
  strategy: "Reversão atômica seletiva restrita exclusivamente aos 91 caminhos declarados em allowed_files deste plano (incluindo restauração via git checkout HEAD dos 7 arquivos deletados — 6 referências *-progressive-disclosure.md em T-05a..T-05f e test_r066_progressive_disclosure_budget.py em T-02 —, reversão dos hooks .githooks/pre-commit e .githooks/pre-push reconciliados em T-15, e remoção dos 2 artefatos novos criados: tests/governance_audit/test_source_docs_frontmatter_absence_governance.py em T-16 e o baseline efêmero tmp/baseline-governance-audit-failures.txt em T-00), preservando intactos os planos históricos APPROVED imutáveis em docs/plans/** e quaisquer artefatos não rastreados pré-existentes no worktree."
  commands:
    - "git checkout HEAD -- .github/ .githooks/pre-commit .githooks/pre-push CLAUDE.md README.md CHANGELOG.md docs/adr/0013-md-graph-grafo-markdown-governanca.md docs/adr/0015-raiz-declarada-agent-root.md docs/ai-copilot/mapeamento-regras-owasp-agentic-top10.md docs/architecture/AI_GOVERNANCE_DOCUMENTATION_GUIDE.md docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md docs/repo-map.md"
    - "git checkout HEAD -- tools/agent_protocol_sync/ tools/toolsmith_verify.py deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py deploy/local-chat-gateway/tests/unit/test_agent_catalog.py tests/governance_audit/ tests/operational_flow/ tests/routing_gate/"
    - "rm -f tests/governance_audit/test_source_docs_frontmatter_absence_governance.py tmp/baseline-governance-audit-failures.txt"
  verification: "node -e \"const cp=require('child_process');const env={...process.env,DAC_TEST_TIMEOUT:'180'};for(const cmd of [['python',['tools/agent_protocol_sync/sync_execution_protocol.py','--check']],['python',['-m','pytest','deploy/local-chat-gateway/tests/unit/test_agent_catalog.py','tests/routing_gate/','-q']]]){const r=cp.spawnSync(cmd[0],cmd[1],{stdio:'inherit',env});if(r.status!==0)process.exit(r.status||1);}\""
---

# Plano de Governança — Remoção Integral de `source_docs`, `source_docs_lazy`, `CLAUSE_LAZY_DOCS`, `R-066` e Smell `2.31`

## 1. Crítica de Propósito, Premissa Falsificada e Escopo Normativo

### 1.1 Premissa Técnica Falsificada

A arquitetura de frontmatter introduzida nas ondas anteriores (`source_docs`, `source_docs_lazy`, `CLAUSE_LAZY_DOCS`, `R-066` e Smell `2.31`) partiu da premissa de que chaves customizadas no frontmatter YAML de `.agent.md`, `.prompt.md` e `SKILL.md` promoveriam **injeção automática ou carregamento seletivo gerenciado pelo host** (VS Code GitHub Copilot, Claude Code e SDK headless). Essa premissa é **empiricamente falsa**:

- Nenhum runtime suportado interpreta `source_docs` ou `source_docs_lazy` como diretiva de injeção de contexto; campos desconhecidos no frontmatter são silenciosamente descartados pelo parser do IDE/SDK.
- O mecanismo gerou sobrecarga mecânica em **175 artefatos ativos** de governança, **40 entradas** em `catalog.yaml`, **9 blocos** em `.index.json`, dezenas de asserções de auditoria artificialmente acopladas e um teto arbitrário de **300 linhas (`R-066`)** que forçou a mutilação de 6 agents coesos em arquivos satélites `*-progressive-disclosure.md`.
- No `local-chat-gateway`, `source_docs` acabou reutilizado como sinal secundário de allowlist para `run_in_terminal`, criando dependência de segurança sobre um metadado documental obsoleto.

### 1.2 Decisões HITL Vinculantes Incorporadas

| ID | Decisão HITL Tomada | Regra Operacional Aplicada no Plano |
|---|---|---|
| `HITL-01` | Gateway Headless (`agent_catalog.py:144-167`) | Conceder allowlist de `run_in_terminal` (`bash`) usando **exclusivamente** o campo declarativo `tools:` do frontmatter (`"run_in_terminal" in tools`), removendo `_SKILL_TERMINAL_GOVERNANCE` e leitura de `source_docs`; reconciliar `deploy/local-chat-gateway/tests/unit/test_agent_catalog.py:243-293`. |
| `HITL-02` | Política de Links Inline e Lista `IGNORE` | Manter/inserir links inline no corpo **somente onde genuinamente úteis** em agents/prompts; **IGNORAR estritamente** (proibido adicionar links substitutivos — apenas remover campos/menções) em **skills (`.github/skills/**`)**, **`CLAUDE.md`** e **`.github/copilot-instructions.md`**. |
| `HITL-03` | Erradicação Total de `R-066` e Smell `2.31` | Apagar **100% sem tombstone** (sem `[REVOGADA]` ou placeholder) a regra `R-066`, o teto de 300 linhas e o Smell `2.31`, reconciliando a contagem de smells em `smells-catalog-detailed.md` e deletando `test_r066_progressive_disclosure_budget.py` por completo. |
| `HITL-04` | Remoção de `CLAUSE_LAZY_DOCS` e `*-progressive-disclosure.md` | Remover `CLAUSE_LAZY_DOCS` do fragmento SSOT, do `sync_execution_protocol.py` e de todos os agents/prompts; **reincorporar integralmente o conteúdo operacional útil** das 6 referências `*-progressive-disclosure.md` de volta aos corpos dos 6 agents de origem **antes** de apagá-las via `git rm`. |

### 1.3 Invariantes de Imutabilidade e Fronteira Territorial (`R-043`, `R-044`, `R-064`)

- **Imutabilidade de Planos Históricos (`R-064`)**: Os 2 planos históricos em `docs/plans/**` que contêm `source_docs` em exemplos/frontmatter (`docs/plans/governance/20261115-183000-synth-waves-prompt.md` e `docs/plans/implementation/20261003-090100-governance-maintenance-progressive-disclosure-source-docs.md`) e os planos da linhagem `R-066` já `APPROVED` são registros históricos **imutáveis** e **NÃO** entram em `allowed_files`/`target_files`.
- **Preservação Histórica de `CHANGELOG.md`**: Entradas de releases passados permanecem intactas; apenas adiciona-se o registro da nova mudança na seção corrente.
- **Isolamento Territorial (`R-043`/`R-044`)**: Nenhum arquivo em `.github/instructions/local/**` ou `*.local.*` integra `allowed_files` ou `target_files`.
- **Divisão Territorial de Executores (`R-055 Q3`)**:
  - Artefatos `.github/**`, `*.md`, `*.yaml` e `.github/skills/.index.json` → `@governance-maintainer`.
  - Artefatos Python `*.py` de código (`tools/**`, `deploy/**/src/**`) → tríade `@python-router` → `@python-arch-advisor` → `@python-developer`.
  - Artefatos Python `*.py` de testes (`tests/**`, `deploy/**/tests/**`) → tríade `@python-router` → `@python-arch-advisor` → `@python-test-engineer`.

## 2. Alternativas Avaliadas e Rejeitadas

| Alternativa | Descrição | Motivo Objetivo da Rejeição |
|---|---|---|
| **A1 — Manter `source_docs` como metadado passivo (sem `R-066`)** | Remover apenas o teto de 300L e `source_docs_lazy`, preservando `source_docs` para documentação humana/grafos. | Perpetua falsa affordance cognitiva (sugere ao autor que o IDE injeta os documentos listados) e mantém custo de sincronização em 175 frontmatters + `catalog.yaml` + `.index.json` com ganho zero em runtime. |
| **A2 — Deprecar `R-066` e Smell `2.31` via Tombstone (`[REVOGADA]`)** | Substituir o texto da regra e do smell por marcadores `REVOGADA` para preservar numeração sequencial. | Vedada pela Decisão `HITL-03`; polui instruções globais sempre ativas (`copilot-instructions.md`) violando Zero-Noise Governance e impede validação limpa por grep zero-hits. |
| **A3 — Deletar `*-progressive-disclosure.md` sem reincorporar conteúdo aos 6 agents** | Executar `git rm` direto nos 6 arquivos satélites assumindo que o resumo residual nos agents basta. | Causaria perda silenciosa de regras operacionais, tabelas de decisão e formatos de saída que haviam sido extraídos dos 6 agents unicamente para cumprir o teto artificial de 300L. |
| **A4 — Converter `source_docs` automaticamente em seção de links no rodapé de todos os artefatos** | Scriptar a migração de cada item de `source_docs` para uma seção `## Referências` em todos os 175 arquivos, `CLAUDE.md` e `copilot-instructions.md`. | Vedada pela Decisão `HITL-02` (que proíbe links substitutivos em skills, `CLAUDE.md` e `copilot-instructions.md`) e recriaria ruído de tokens no corpo dos prompts. |
| **A5 — Substituir checagem de `source_docs` no gateway por regex no corpo Markdown do agent** | Verificar em `agent_catalog.py` se o texto do agent menciona `terminal-governance` para liberar `run_in_terminal`. | Vedada pela Decisão `HITL-01`; acoplar fronteira de segurança de shell a substring em prosa é frágil (agents consultivos citam regras para proibi-las). O campo `tools:` do frontmatter já é estrito e deny-by-default. |

## 3. Inventário Verificado no Repositório e Blast Radius

| Categoria / Território | Quantidade Verificada | Ação Planejada | Executor |
|---|---|---|---|
| Agents (`.github/agents/*.agent.md`) + Templates (`templates/*.md`) | `64 + 4 = 68` | Remover `source_docs`/`source_docs_lazy`, sincronizar `<execution_protocol>` sem `CLAUSE_LAZY_DOCS`, reincorporar conteúdo nos 6 agents afetados por PD e limpar citações `R-066`. | `@governance-maintainer` |
| Prompts (`.github/prompts/*.prompt.md`) + Template (`prompt-template.md`) | `24 + 1 = 25` | Remover `source_docs`/`source_docs_lazy`, remover `CLAUSE_LAZY_DOCS` e limpar citações `R-066`/`source_docs` em 6 prompts + template. | `@governance-maintainer` |
| Skills principais (`.github/skills/*/SKILL.md`) + `templates/skill-template.md` | `81 + 1 = 82` | Remover apenas `source_docs`/`source_docs_lazy` e citações `R-066`/`2.31` em 5 skills + template (**sem adicionar links inline**). | `@governance-maintainer` |
| Referências `*-progressive-disclosure.md` (`.github/skills/*/references/`) | `6` | Reincorporar conteúdo útil nos 6 agents de origem e deletar via `git rm`. | `@governance-maintainer` |
| Demais referências internas de skills (`.github/skills/*/references/*.md`) | `16` | Apagar Smell `2.31` e `R-066` em `smells-catalog-detailed.md` (reconciliando `2.9`/`2.12` e contagem) e limpar cabeçalhos `(R-066)`/`source_docs` em 15 referências. | `@governance-maintainer` |
| Catálogos e grafos (`catalog.yaml`, `.index.json`, `routing-graph.yaml`) | `3` | Remover 40 ocorrências em `catalog.yaml`, 9 blocos + menção em `.index.json` e `source_docs_consumidores` + `R-066` em `routing-graph.yaml` (curadoria direta validada por parse + `sync_docs_counts_and_mermaid.py`). | `@governance-maintainer` |
| Instruções raiz, READMEs, guias `docs/**`, ADRs e `CHANGELOG.md` | `15` | Limpar `CLAUDE.md` e `.github/copilot-instructions.md` (**sem links inline**), 5 guias `.github/**`, `README.md`, 6 docs/ADRs em `docs/**` e registrar nota em `CHANGELOG.md`. | `@governance-maintainer` |
| Planos históricos em `docs/plans/**` com `source_docs` | `2` (de 177 frontmatters) | **NÃO EDITAR** — imutabilidade estrita de planos históricos (`R-064`). | Nenhum (Imutável) |
| Ferramental de protocolo/verificação (`tools/**`) | `4` (`2 .md` + `2 .py`) | Limpar `tools/agent_protocol_sync/_execution-protocol-fragment.md`, `tools/agent_protocol_sync/README.md`, `sync_execution_protocol.py` e `toolsmith_verify.py`. | `@governance-maintainer` / Tríade Python |
| Boundary Quality Gates Git (`.githooks/*`) | `2` (`pre-commit` + `pre-push`) | Remover citações e rótulo `[R-066]`/`R-066` em sincronia atômica com `tests/operational_flow/test_git_boundary_gates.py`. | Tríade Python (`R-055 Q3`) |
| Gateway Local Headless (`deploy/local-chat-gateway/**`) | `2` (`1 src` + `1 test`) | Allowlist de `run_in_terminal` baseada exclusivamente em `tools:` + reconciliação de `tests/unit/test_agent_catalog.py`. | Tríade Python (`R-055 Q3`) |
| Suítes de auditoria e fluxo (`tests/**`) | `1 rm + 28 edit + 1 new = 30` | `git rm` em `test_r066_progressive_disclosure_budget.py`; reconciliar 15 suítes de `source_docs`/Smells + 13 suítes com menções `R-066`; executar dry-run pré-`T-16` e criar sensor determinístico de ausência com regex contextual restrita. | Tríade Python (`R-055 Q3`) |

> **Nota de Higiene de Worktree Pré-Existente**: Foram identificados no workspace artefatos residuais de sessões anteriores fora de escopo (`audit_t01_report.json`, `tmp/pre-commit-fix-snapshot/**` e deleção pendente no índice Git de `tests/governance_audit/test_sync_required_source_docs_invariants.py`). O único caminho sob `tmp/` autorizado em `allowed_files` é `tmp/baseline-governance-audit-failures.txt` (criado por `T-00` sob `/tmp/` gitignored como oráculo local de nodeids para `NEW_FAILURES == []`); nenhum executor deve incluir `tmp/**` ou `audit_t01_report.json` em `git add`/staging/commit.

## 4. Riscos, Mitigações e Sinalizações Explícitas ao `@plan-critic`

### 4.1 Sinalização Crítica ao `@plan-critic` — Decisão de Tratamento das 6 Referências `*-progressive-disclosure.md`

Durante a migração anterior para `R-066`, seis agents tiveram blocos substanciais de instruções operacionais extraídos para arquivos satélites em `.github/skills/*/references/*-progressive-disclosure.md` para ficarem abaixo do teto de 300 linhas:

1. `bug-triage.agent.md` (atualmente 193L) ← `.github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md`
2. `adapter-generator.agent.md` (atualmente 216L) ← `.github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md`
3. `business-rules-extractor.agent.md` (atualmente 196L) ← `.github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md`
4. `binding-initializer.agent.md` (atualmente 219L) ← `.github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md`
5. `governance-factory.agent.md` (atualmente 268L) ← `.github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md`
6. `tech-solution-architect.agent.md` (atualmente 212L) ← `.github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md`

**Decisão Explícita Registrada (`T-05a`..`T-05f`)**: Com a queda integral do teto de 300 linhas (`HITL-03`), o tratamento foi decomposto em **6 micro-tarefas unitárias (`T-05a` a `T-05f`, um agent por task)** onde o conteúdo normativo/operacional útil de cada referência **DEVE ser reincorporado ao corpo do respectivo agent e validado ANTES da execução de `git rm`** na respectiva referência `*-progressive-disclosure.md`. Apenas o cabeçalho boilerplate de progressive disclosure/`R-066` e eventuais parágrafos já duplicados no agent são descartados.

**Pontos de Atenção Sinalizados ao `@plan-critic`**:

- **Crescimento legítimo acima de 300 linhas**: Após a reincorporação (especialmente em `governance-factory.agent.md`, hoje com 268L), os agents ultrapassarão 300 linhas. `T-02` (`toolsmith_verify.py`, remoção antecipada de `test_r066_progressive_disclosure_budget.py` e reconciliação imediata de `test_instruction_budget.py` e `test_sync_execution_protocol_invariants.py`, executadas antes de `T-05a`..`T-05f`) garante que nenhum gate legado bloqueie esse tamanho durante a execução da DAG.
- **Risco de regressão por duplicação de headings, violação do Smell `2.9` ou deleção prematura**: Suítes como `test_template_sections.py` (Smell `2.9`), `test_agent_guardrails_regression.py` e `test_architectural_blueprint_gate_governance.py` inspecionam seções canônicas e invariantes nos corpos desses agents; cada `T-05a`..`T-05f` impõe guarda de existência da reference **antes** do `git rm`, verificação explícita dos headings canônicos (`Contrato Operacional`/`Formato de Saída` e `Checklist Antes de Executar`/variante canônica, Smell `2.9`), prova determinística de não-duplicação do conteúdo reincorporado e confirmação de ausência da reference após o `git rm`.

### 4.2 Matriz Geral de Riscos e Mitigações

| ID | Risco Identificado | Severidade | Mitigação Determinística no Plano |
|---|---|---|---|
| `R-01` | Perda semântica, violação de headings canônicos (Smell `2.9`) ou duplicação de seções ao apagar as 6 referências `*-progressive-disclosure.md`. | Alta | Decomposição unitária em `T-05a`..`T-05f` (1 agent + 1 reference por micro-tarefa) com barreira pré-`git rm` (existência da reference em disco + headings canônicos + zero duplicação) e `verification_command` individual validando `HEAD:<ref>` vs disco + Smell `2.9` (`test_template_sections.py -k smell_2_9`), além de `NEW_FAILURES == []` em `T-13..T-16`. |
| `R-02` | Ampliação indevida da superfície de execução de `run_in_terminal` (`bash`) no `local-chat-gateway` após remover checagem de `source_docs`. | Alta | Delta determinístico auditado nos 64 `.agent.md` comprova `GAINED == []` (os mesmos 27 agents seguem autorizados e 37 permanecem negados, incluindo 100% dos routers e consultivos); `T-03` unifica código + testes em lote único exigindo asserção explícita de negação para routers/consultivos. |
| `R-03` | Quebra de numeração/referências cruzadas em `smells-catalog-detailed.md` e `test_governance_smells.py` ao apagar o Smell `2.31` (contagem `"2.1 a 2.35"`). | Média | `T-09` e `T-13` reconciliam simultaneamente o texto do catálogo (`smells-catalog-detailed.md:385-394,419`) e as asserções de `test_governance_smells.py`, mantendo IDs `2.32`–`2.35` sem referências órfãs a `2.31`. |
| `R-04` | Adição acidental de links inline em `.github/skills/**`, `CLAUDE.md` ou `.github/copilot-instructions.md` violando `HITL-02`. | Média | Separação física em micro-tarefas distintas (`T-08`, `T-09` e `T-11`) com instrução expressa de apenas-remoção sem inserção de links nesses alvos. |
| `R-05` | Falha na varredura final zero-hits por menções secundárias a `R-066` em referências de templates de planos, ADRs ou docstrings de testes (`Lote C`). | Média | O inventário pré-materialização mapeou todas as 15 referências de skills (`T-09`), 2 ADRs (`T-12`), `toolsmith_verify.py` (`T-02`) e 13 arquivos auxiliares de teste (`T-15`), todos incluídos explicitamente em `allowed_files`. |
| `R-06` | Auto-detecção (falso positivo) do próprio arquivo `test_source_docs_frontmatter_absence_governance.py` ao varrer strings proibidas no repositório. | Baixa | `T-16` constrói os tokens proibidos por concatenação/tuplas em Python para que até o próprio arquivo do sensor tenha zero ocorrências literais das strings banidas. |
| `R-07` | Mascaramento de regressões novas por falhas pré-existentes em `tests/governance_audit/` ou falsos timeouts de subprocesso/AMSI no Windows. | Alta | `T-00` grava os nodeids de falhas pré-existentes em `tmp/baseline-governance-audit-failures.txt` **antes** de `T-01` com `DAC_TEST_TIMEOUT=180` (`>= 180` no Windows); as verificações e o gate final `T-16` exigem `NEW_FAILURES == []` por comparação de nodeids e 100% verde nos testes novos/reconciliados isolados. |
| `R-07` | Contaminação de staging por arquivos sujos pré-existentes no worktree (`tmp/**`, `audit_t01_report.json`). | Baixa | Rollback e staging restritos exclusivamente aos caminhos de `allowed_files`. |

## 5. Decomposição em Micro-Tarefas Atômicas (DAG `T-00` a `T-16`, com `T-03`+`T-04` em Lote Único e `T-05a`..`T-05f` Unitárias)

### 5.1 Resumo da DAG de Execução

> **Nota de Rastreabilidade de Numeração**: `T-00` foi inserida como raiz única pré-mutação para captura do baseline determinístico de nodeids; `T-03` e `T-04` foram consolidadas em lote atômico único sob `T-03`; e a etapa 05 foi dividida em 6 micro-tarefas atômicas disjuntas `T-05a`..`T-05f` (1 agent + sua reference `*-progressive-disclosure.md` cada, preservando os IDs `T-06`..`T-16` estáveis para rastreabilidade direta entre rodadas de revisão cética).

| Task | Fase | Executor Territorial | `depends_on` | Duração |
|---|---|---|---|---|
| `T-00` | Fase 0 | @python-router → @python-arch-advisor → @python-test-engineer (R-055 Q3) | — | 4 min |
| `T-01` | Fase 1 | @governance-maintainer | `T-00` | 3 min |
| `T-02` | Fase 1 | @python-router → @python-arch-advisor → @python-developer + @python-test-engineer (R-055 Q3) | `T-01` | 6 min |
| `T-03` | Fase 2 | @python-router → @python-arch-advisor → @python-developer + @python-test-engineer (R-055 Q3) | `T-00` | 6 min |
| `T-05a` | Fase 3 | @governance-maintainer | `T-02` | 2 min |
| `T-05b` | Fase 3 | @governance-maintainer | `T-02` | 2 min |
| `T-05c` | Fase 3 | @governance-maintainer | `T-02` | 2 min |
| `T-05d` | Fase 3 | @governance-maintainer | `T-02` | 2 min |
| `T-05e` | Fase 3 | @governance-maintainer | `T-02` | 3 min |
| `T-05f` | Fase 3 | @governance-maintainer | `T-02` | 3 min |
| `T-06` | Fase 4 | @governance-maintainer | `T-02`, `T-05a`, `T-05b`, `T-05c`, `T-05d`, `T-05e`, `T-05f` | 5 min |
| `T-07` | Fase 4 | @governance-maintainer | `T-02`, `T-06` | 4 min |
| `T-08` | Fase 4 | @governance-maintainer | `T-05a`, `T-05b`, `T-05c`, `T-05d`, `T-05e`, `T-05f` | 4 min |
| `T-09` | Fase 4 | @governance-maintainer | `T-08` | 5 min |
| `T-10` | Fase 5 | @governance-maintainer | `T-06`, `T-08` | 4 min |
| `T-11` | Fase 5 | @governance-maintainer | `T-09`, `T-10` | 4 min |
| `T-12` | Fase 5 | @governance-maintainer | `T-11` | 5 min |
| `T-13` | Fase 6 | @python-router → @python-arch-advisor → @python-test-engineer (R-055 Q3) | `T-07`, `T-12` | 4 min |
| `T-14` | Fase 6 | @python-router → @python-arch-advisor → @python-test-engineer (R-055 Q3) | `T-13` | 5 min |
| `T-15` | Fase 6 | @python-router → @python-arch-advisor → @python-developer + @python-test-engineer (R-055 Q3) | `T-14` | 5 min |
| `T-16` | Fase 6 | @python-router → @python-arch-advisor → @python-test-engineer (R-055 Q3) | `T-03`, `T-15` | 5 min |

```mermaid
graph TD
  T00["T-00: Baseline Nodeids (tests/governance_audit/)"] --> T01["T-01: Fragmento SSOT & README Protocolo"]
  T00 --> T03["T-03 (ex-T-03+T-04): Gateway Allowlist run_in_terminal + Testes"]
  T01 --> T02["T-02: sync_execution_protocol + toolsmith_verify + Rm R-066 Test + Budget/Protocol Tests"]
  T02 --> T05a["T-05a: Reincorporação bug-triage + Rm PD ref"]
  T02 --> T05b["T-05b: Reincorporação adapter-generator + Rm PD ref"]
  T02 --> T05c["T-05c: Reincorporação business-rules-extractor + Rm PD ref"]
  T02 --> T05d["T-05d: Reincorporação binding-initializer + Rm PD ref"]
  T02 --> T05e["T-05e: Reincorporação governance-factory + Rm PD ref"]
  T02 --> T05f["T-05f: Reincorporação tech-solution-architect + Rm PD ref"]
  T02 --> T06["T-06: 58 Agents + 4 Templates + Sync Protocol"]
  T05a & T05b & T05c & T05d & T05e & T05f --> T06
  T02 --> T07["T-07: 24 Prompts + Template + Sync Protocol"]
  T06 --> T07
  T05a & T05b & T05c & T05d & T05e & T05f --> T08["T-08: 81 SKILL.md + skill-template (IGNORE links)"]
  T08 --> T09["T-09: 15 Referências de Skills + Catálogo Smells"]
  T06 --> T10["T-10: catalog.yaml + .index.json + routing-graph.yaml"]
  T08 --> T10
  T09 --> T11["T-11: CLAUDE.md + copilot-instructions.md + Guias .github/**"]
  T10 --> T11
  T11 --> T12["T-12: README.md + Docs/ADRs + CHANGELOG.md"]
  T07 --> T13["T-13: Reconciliação Testes Governança — Lote A"]
  T12 --> T13
  T13 --> T14["T-14: Reconciliação Testes Governança — Lote B"]
  T14 --> T15["T-15: Hooks .githooks/* + Testes Lote C + Dry-Run Zero-Hits"]
  T03 --> T16["T-16: Sensor Zero-Hits Contextual + Gate Final NEW_FAILURES == []"]
  T15 --> T16
```

### 5.2 Especificação Atômica por Micro-Tarefa

### T-00 — Captura de Baseline Determinístico de Falhas Pré-Existentes (`tests/governance_audit/`)

- **Fase**: Fase 0 — Baseline Determinístico Pré-Mutação
- **Executor territorial**: @python-router → @python-arch-advisor → @python-test-engineer (R-055 Q3)
- **Duração estimada**: 4 min
- **`depends_on`**: `[]`
- **`target_files`**:
  - `tmp/baseline-governance-audit-failures.txt`
- **Ações atômicas**:
  1. **Antes de qualquer mutação (`T-01`+ e `T-03`)**, executar a suíte completa `tests/governance_audit/` com `DAC_TEST_TIMEOUT=180` (`>= 180` no Windows para evitar falsos positivos de timeout por contenção de I/O/AMSI) e extrair todos os nodeids com resultado `FAILED` ou `ERROR`.
  2. Gravar a lista ordenada e sem duplicatas (1 nodeid canônico `tests/governance_audit/<arquivo>.py::<item>` por linha, UTF-8, LF; arquivo vazio de 0 bytes caso zero falhas) em `tmp/baseline-governance-audit-failures.txt` (coberto por `/tmp/` no `.gitignore`, proibido em `git add`/commit). Este artefato é o oráculo imutável para aferir `NEW_FAILURES == []` (`set(CURRENT_FAILURES) - set(BASELINE_FAILURES) == set()`) nos `verification_command`s subsequentes e no gate final pós-`T-16`.
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');fs.mkdirSync('tmp',{recursive:true});const env={...process.env,DAC_TEST_TIMEOUT:'180'};const r=cp.spawnSync('python',['-m','pytest','tests/governance_audit/','-q','--tb=no','-rfE'],{encoding:'utf8',env,maxBuffer:64*1024*1024});if(r.error)process.exit(1);const out=(r.stdout||'')+'\n'+(r.stderr||'');const ids=[...new Set([...out.matchAll(/^(?:FAILED|ERROR)\s+(tests\/governance_audit\/\S+)/gm)].map(m=>m[1]))].sort();fs.writeFileSync('tmp/baseline-governance-audit-failures.txt',ids.length?ids.join('\n')+'\n':'','utf8');if(!fs.existsSync('tmp/baseline-governance-audit-failures.txt'))process.exit(1);console.log('BASELINE_CAPTURED_COUNT=' + ids.length);"
  ```

### T-01 — Saneamento do Fragmento SSOT de Protocolo e README (`agent_protocol_sync`)

- **Fase**: Fase 1 — Protocolo de Execução e Ferramental
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 3 min
- **`depends_on`**: [`T-00`]
- **`target_files`**:
  - `tools/agent_protocol_sync/_execution-protocol-fragment.md`
  - `tools/agent_protocol_sync/README.md`
- **Ações atômicas**:
  1. Remover integralmente a cláusula `CLAUSE_LAZY_DOCS` e todas as referências a `source_docs`, `source_docs_lazy` e `R-066` em `tools/agent_protocol_sync/_execution-protocol-fragment.md`, preservando intactas as demais cláusulas (`Plan-Then-Batch`, `R-060`, `R-068`, `R-051/R-064`, `CLAUSE_OTEL_PASSTHROUGH`, `CLAUSE_CONTEXT_HYDRATION`).
  2. Atualizar `tools/agent_protocol_sync/README.md` removendo documentação e exemplos de `CLAUSE_LAZY_DOCS`, `source_docs_lazy` e `R-066`.
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs');for(const f of ['tools/agent_protocol_sync/_execution-protocol-fragment.md','tools/agent_protocol_sync/README.md']){const t=fs.readFileSync(f,'utf8');if(/source_docs|CLAUSE_LAZY_DOCS|R-066/i.test(t))process.exit(1);}"
  ```

### T-02 — Saneamento de `sync_execution_protocol.py`, `toolsmith_verify.py`, Remoção de `test_r066_progressive_disclosure_budget.py` e Reconciliação de Testes de Protocolo/Budget

- **Fase**: Fase 1 — Protocolo de Execução e Ferramental
- **Executor territorial**: @python-router → @python-arch-advisor → @python-developer + @python-test-engineer (R-055 Q3)
- **Duração estimada**: 6 min
- **`depends_on`**: [`T-01`]
- **`target_files`**:
  - `tests/governance_audit/test_instruction_budget.py`
  - `tests/governance_audit/test_r066_progressive_disclosure_budget.py`
  - `tests/governance_audit/test_sync_execution_protocol_invariants.py`
  - `tools/agent_protocol_sync/sync_execution_protocol.py`
  - `tools/toolsmith_verify.py`
- **Ações atômicas**:
  1. Remover de `tools/agent_protocol_sync/sync_execution_protocol.py` qualquer constante, injeção condicional ou verificação de invariantes associada a `CLAUSE_LAZY_DOCS`, `source_docs` e `source_docs_lazy`.
  2. Remover de `tools/toolsmith_verify.py` qualquer validação de `source_docs`, `source_docs_lazy`, `CLAUSE_LAZY_DOCS` e teto legado de 300 linhas vinculado a `R-066`.
  3. Deletar integralmente `tests/governance_audit/test_r066_progressive_disclosure_budget.py` via `git rm` já nesta etapa (destravando de imediato a reincorporação legítima acima de 300 linhas em `T-05a`..`T-05f`).
  4. Reconciliar `tests/governance_audit/test_instruction_budget.py` (remover `<!-- BEGIN:CLAUSE_LAZY_DOCS -->`, `<!-- END:CLAUSE_LAZY_DOCS -->` e `"R-066"` em `test_execution_protocol_fragment_compact_and_well_formed`, além das citações textuais a `R-066` na docstring e na mensagem de erro de `test_skill_files_respect_progressive_disclosure_budget`) e `tests/governance_audit/test_sync_execution_protocol_invariants.py` (remover asserções `has_lazy`/`source_docs_lazy` em `test_dynamic_composition_by_capabilities`).
  5. Validar isoladamente em 100% verde (`DAC_TEST_TIMEOUT=180`) `test_instruction_budget.py` completo e os testes unitários/estruturais de `test_sync_execution_protocol_invariants.py` excetuando `check_returns_zero` e `apply_is_idempotent` (pois `apply_is_idempotent` dispara `--apply` mutando `.github/agents/**` e `.github/prompts/**` fora de `target_files` de `T-02`; a execução integral incluindo `check_returns_zero` e `apply_is_idempotent` ocorre em `T-07` após a sincronização de agents e prompts).
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');if(fs.existsSync('tests/governance_audit/test_r066_progressive_disclosure_budget.py'))process.exit(1);for(const f of ['tools/agent_protocol_sync/sync_execution_protocol.py','tools/toolsmith_verify.py','tests/governance_audit/test_instruction_budget.py','tests/governance_audit/test_sync_execution_protocol_invariants.py']){const t=fs.readFileSync(f,'utf8');if(/source_docs|CLAUSE_LAZY_DOCS|R-066|r066/.test(t))process.exit(1);}const env={...process.env,DAC_TEST_TIMEOUT:'180'};for(const args of [['-m','py_compile','tools/agent_protocol_sync/sync_execution_protocol.py','tools/toolsmith_verify.py'],['-m','pytest','tests/governance_audit/test_instruction_budget.py','-q'],['-m','pytest','tests/governance_audit/test_sync_execution_protocol_invariants.py','-k','not check_returns_zero and not apply_is_idempotent','-q']]){const r=cp.spawnSync('python',args,{stdio:'inherit',env});if(r.status!==0)process.exit(r.status||1);}"
  ```

### T-03 — Reconciliação em Lote Único da Allowlist `run_in_terminal` e Testes no Gateway Headless (`agent_catalog.py` + `test_agent_catalog.py`, absorve ex-`T-04`)

- **Fase**: Fase 2 — Gateway Local Headless (Decisão HITL #1 — Lote Único Código + Testes)
- **Executor territorial**: @python-router → @python-arch-advisor → @python-developer + @python-test-engineer (R-055 Q3)
- **Duração estimada**: 6 min
- **`depends_on`**: [`T-00`]
- **`target_files`**:
  - `deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py`
  - `deploy/local-chat-gateway/tests/unit/test_agent_catalog.py`
- **Delta Determinístico Auditado nos 64 `.agent.md` (`.github/agents/**`)**:
  - **Conjunto anterior com `source_docs: [...terminal-governance...]` (28 agents)**: 27 agents com `run_in_terminal` em `tools:` + `devops-engineer` (que declarava `terminal-governance` em `source_docs`, mas **não** declarava `run_in_terminal` em `tools:`, resultando já em `False` na conjunção `declara_run_in_terminal and vincula_skill`).
  - **Conjunto novo por `"run_in_terminal" in tools` (27 agents autorizados = `KEPT`)**: `angular-developer`, `angular-test-engineer`, `bug-triage`, `code-review`, `code-style-enforcer`, `codegraph-engine`, `database-specialist`, `debugger`, `deep-search`, `ejb-developer`, `ejb-test-engineer`, `informix-database-specialist`, `oracle-database-specialist`, `performance-agent`, `pr-gatekeeper`, `python-developer`, `python-test-engineer`, `react-developer`, `react-test-engineer`, `runtime-verifier`, `security-reviewer`, `spring-boot-developer`, `spring-boot-test-engineer`, `spring-reactive-developer`, `spring-reactive-test-engineer`, `struts-developer`, `struts-test-engineer`.
  - **`GAINED` (agents que ganham `bash` por `tools: run_in_terminal` vs. os que tinham `terminal-governance` em `source_docs` e vs. regra anterior)**: **`[]` (`0` agents)** — zero expansão de superfície de execução de shell nativo.
  - **Diferença `source_docs[terminal-governance] \ tools[run_in_terminal]`**: `["devops-engineer"]` (`1` agent — já negado antes por não declarar `run_in_terminal` em `tools:`, permanece negado).
  - **`DENIED` (37 agents negados por `deny-by-default`)**: inclui **100% dos 9 routers** (`agent-router`, `angular-router`, `database-router`, `ejb-router`, `python-router`, `react-router`, `spring-boot-router`, `spring-reactive-router`, `struts-router`), **100% dos 8 consultores arquiteturais** (`angular-arch-advisor`, `database-arch-advisor`, `ejb-arch-advisor`, `python-arch-advisor`, `react-arch-advisor`, `spring-boot-arch-advisor`, `spring-reactive-arch-advisor`, `struts-arch-advisor`) e **todos os 20 agents consultivos/planejadores/críticos/governança** (`adapter-generator`, `adr-sentinel`, `agent-auditor`, `agent-root`, `binding-initializer`, `business-rules-extractor`, `compliance-guardrails`, `ddd-bounded-context-mapper`, `devops-engineer`, `docs-engineer`, `feature-planner`, `governance-factory`, `governance-maintainer`, `plan-critic`, `prompt-structuring`, `refactor-planner`, `repo-hygiene-auditor`, `requirements-analyst`, `tech-solution-architect`, `test-strategy`).
- **Ações atômicas**:
  1. Em `deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py` (linhas 140–170), remover `_SKILL_TERMINAL_GOVERNANCE` e toda leitura de `frontmatter.get("source_docs")`, atualizando `_agent_autorizado_para_shell_nativo(frontmatter)` e sua docstring para autorizar `run_in_terminal` (`bash`) exclusivamente quando `isinstance(tools, list) and "run_in_terminal" in tools` (`deny-by-default`).
  2. No mesmo lote atômico, reconciliar `deploy/local-chat-gateway/tests/unit/test_agent_catalog.py` (linhas 243–293 e testes de catálogo) removendo fixtures baseadas em `source_docs` e exigindo testes explícitos que comprovem: (a) concessão de `bash` quando `tools:` declara `"run_in_terminal"`; (b) omissão `deny-by-default` quando `tools:` não declara `"run_in_terminal"`, é ausente ou inválido (mesmo que o corpo mencione `run_in_terminal` textualmente); (c) **permanência estrita de negação (`bash` ausente e `_agent_autorizado_para_shell_nativo(fm) is False`) para todos os routers (`agent-router`, `*-router`) e agents consultivos/críticos/governança (`*-arch-advisor`, `plan-critic`, `agent-auditor`, `governance-maintainer`, `docs-engineer`, `devops-engineer`)**, validando contra o diretório real `.github/agents` que exatamente os 27 agents do inventário recebem `bash` (`GAINED == []`).
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');for(const f of ['deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py','deploy/local-chat-gateway/tests/unit/test_agent_catalog.py']){const t=fs.readFileSync(f,'utf8');if(/source_docs|_SKILL_TERMINAL_GOVERNANCE/.test(t))process.exit(1);}const env={...process.env,DAC_TEST_TIMEOUT:'180'};const r=cp.spawnSync('python',['-m','pytest','deploy/local-chat-gateway/tests/unit/test_agent_catalog.py','-q'],{stdio:'inherit',env});if(r.status!==0)process.exit(r.status||1);"
  ```

### T-05a — Reincorporação Semântica em `bug-triage.agent.md` e Deleção de `bug-triage-progressive-disclosure.md`

- **Fase**: Fase 3 — Reincorporação Progressive Disclosure Unitária (Decisão HITL #4)
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 2 min
- **`depends_on`**: [`T-02`]
- **`target_files`**:
  - `.github/agents/bug-triage.agent.md`
  - `.github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md`
- **Ações atômicas**:
  1. **Pré-check bloqueante ANTES do `git rm`**: confirmar a existência física de `.github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md` em disco (`fs.existsSync('.github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md') === true`), inspecionar via diff seu conteúdo integral contra `.github/agents/bug-triage.agent.md` e mapear todas as seções normativas, tabelas, templates, exemplos e heurísticas operacionais úteis a reincorporar.
  2. **Reincorporação semântica sem duplicação e saneamento do agent**: reincorporar o conteúdo útil em `.github/agents/bug-triage.agent.md` (descartando apenas o H1 boilerplate `(Progressive Disclosure R-066)` e deduplicando títulos/parágrafos já presentes), remover `source_docs:`/`source_docs_lazy:` do frontmatter, menções a `R-066` e links a `*-progressive-disclosure.md`, e sincronizar `<execution_protocol>` sem `CLAUSE_LAZY_DOCS`.
  3. **Validação estrutural pré-`git rm` (barreira obrigatória com a reference ainda presente em disco)**: com `fs.existsSync('.github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md') === true`, validar em `.github/agents/bug-triage.agent.md` a presença dos headings canônicos do Smell `2.9` (`## Formato de Saída` / Contrato Operacional e `## Checklist Antes de Responder` / Checklist Antes de Executar), hierarquia sequencial de headings sem `## ` duplicados e ausência de blocos reincorporados duplicados (`node -e "const fs=require('fs');if(!fs.existsSync('.github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md'))process.exit(1);const t=fs.readFileSync('.github/agents/bug-triage.agent.md','utf8');if(!/^##\s+.*(?:Contrato Operacional|Formato de Saída)/m.test(t)||!/^##\s+.*Checklist Antes de (?:Executar|Responder)/m.test(t))process.exit(1);"`).
  4. **Deleção rastreada pós-validação**: somente após aprovação na barreira do item 3, remover fisicamente `git rm .github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md`.
- **`verification_command` (binário — comprova existência prévia em `HEAD` antes do `git rm`, ausência em disco pós-`git rm`, headings canônicos Smell `2.9` + `test_template_sections.py -k smell_2_9` e zero duplicação do conteúdo reincorporado)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const ag='.github/agents/bug-triage.agent.md',ref='.github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md';if(cp.spawnSync('git',['cat-file','-e','HEAD:'+ref]).status!==0){console.error('MISSING_BEFORE_GIT_RM_IN_HEAD:',ref);process.exit(1);}if(fs.existsSync(ref)){console.error('REF_STILL_EXISTS_AFTER_GIT_RM:',ref);process.exit(1);}const t=fs.readFileSync(ag,'utf8'),refHead=cp.execSync('git show HEAD:'+ref,{encoding:'utf8'});if(/source_docs|CLAUSE_LAZY_DOCS|R-066|r066|progressive-disclosure/i.test(t))process.exit(1);if(!/^##\s+.*CRÍTICO:/m.test(t)||!/^##\s+.*(?:Contrato Operacional|Formato de Saída)/m.test(t)||!/^##\s+.*Checklist Antes de (?:Executar|Responder)/m.test(t)||!/^##\s+.*Retorno ao Router/m.test(t)){console.error('MISSING_CANONICAL_SMELL_2_9_HEADINGS');process.exit(1);}const h2=[...t.matchAll(/^##\s+(.+)$/gm)].map(m=>m[1].replace(/[^\p{L}\p{N}\s]/gu,'').trim().toLowerCase());if(new Set(h2).size!==h2.length){console.error('DUPLICATE_H2_HEADINGS:',h2);process.exit(1);}const refParas=refHead.split(/\r?\n\r?\n/).map(p=>p.trim()).filter(p=>p.length>=80&&!p.startsWith('# ')&&!p.startsWith('```')&&!/Progressive Disclosure R-066/i.test(p));let matched=0;for(const p of refParas){const occ=t.split(p).length-1;if(occ>1){console.error('DUPLICATED_REINCORPORATED_BLOCK:',p.slice(0,80));process.exit(1);}if(occ===1)matched++;}if(refParas.length>0&&matched===0){console.error('NO_REINCORPORATED_CONTENT_FOUND');process.exit(1);}const normRe=/\b(?:NÃO|SEMPRE|PROIBIDO|OBRIGAT[ÓO]RIO|NUNCA|CRÍTICO)\b|❌|✅/;const normLines=refHead.split(/\r?\n/).map(s=>s.trim()).filter(s=>s.length>=40&&normRe.test(s)&&!/Progressive Disclosure|R-066|source_docs|CLAUSE_LAZY_DOCS/i.test(s));const normMissing=normLines.filter(s=>!t.includes(s));if(normLines.length>0&&normMissing.length>normLines.length*0.1){console.error('SEMANTIC_REGRESSION_NORMATIVE_LINES_MISSING:',normMissing.length+'/'+normLines.length,normMissing.slice(0,3));process.exit(1);}const p=cp.spawnSync('python',['-m','pytest','tests/governance_audit/test_template_sections.py','-k','smell_2_9','-q'],{stdio:'inherit',env:{...process.env,DAC_TEST_TIMEOUT:'180'}});if(p.status!==0)process.exit(p.status||1);"
  ```

### T-05b — Reincorporação Semântica em `adapter-generator.agent.md` e Deleção de `adapter-generator-progressive-disclosure.md`

- **Fase**: Fase 3 — Reincorporação Progressive Disclosure Unitária (Decisão HITL #4)
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 2 min
- **`depends_on`**: [`T-02`]
- **`target_files`**:
  - `.github/agents/adapter-generator.agent.md`
  - `.github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md`
- **Ações atômicas**:
  1. **Pré-check bloqueante ANTES do `git rm`**: confirmar a existência física de `.github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md` em disco (`fs.existsSync('.github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md') === true`), inspecionar via diff seu conteúdo integral contra `.github/agents/adapter-generator.agent.md` e mapear todas as seções normativas, tabelas, templates, exemplos e heurísticas operacionais úteis a reincorporar.
  2. **Reincorporação semântica sem duplicação e saneamento do agent**: reincorporar o conteúdo útil em `.github/agents/adapter-generator.agent.md` (descartando apenas o H1 boilerplate `(Progressive Disclosure R-066)` e deduplicando títulos/parágrafos já presentes), remover `source_docs:`/`source_docs_lazy:` do frontmatter, menções a `R-066` e links a `*-progressive-disclosure.md`, e sincronizar `<execution_protocol>` sem `CLAUSE_LAZY_DOCS`.
  3. **Validação estrutural pré-`git rm` (barreira obrigatória com a reference ainda presente em disco)**: com `fs.existsSync('.github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md') === true`, validar em `.github/agents/adapter-generator.agent.md` a presença dos headings canônicos do Smell `2.9` (`## Formato de Saída` / Contrato Operacional e `## Checklist Antes de Criar Arquivos` / Checklist Antes de Executar), hierarquia sequencial de headings sem `## ` duplicados e ausência de blocos reincorporados duplicados (`node -e "const fs=require('fs');if(!fs.existsSync('.github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md'))process.exit(1);const t=fs.readFileSync('.github/agents/adapter-generator.agent.md','utf8');if(!/^##\s+.*(?:Contrato Operacional|Formato de Saída)/m.test(t)||!/^##\s+.*Checklist Antes de (?:Executar|Criar Arquivos)/m.test(t))process.exit(1);"`).
  4. **Deleção rastreada pós-validação**: somente após aprovação na barreira do item 3, remover fisicamente `git rm .github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md`.
- **`verification_command` (binário — comprova existência prévia em `HEAD` antes do `git rm`, ausência em disco pós-`git rm`, headings canônicos Smell `2.9` + `test_template_sections.py -k smell_2_9` e zero duplicação do conteúdo reincorporado)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const ag='.github/agents/adapter-generator.agent.md',ref='.github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md';if(cp.spawnSync('git',['cat-file','-e','HEAD:'+ref]).status!==0){console.error('MISSING_BEFORE_GIT_RM_IN_HEAD:',ref);process.exit(1);}if(fs.existsSync(ref)){console.error('REF_STILL_EXISTS_AFTER_GIT_RM:',ref);process.exit(1);}const t=fs.readFileSync(ag,'utf8'),refHead=cp.execSync('git show HEAD:'+ref,{encoding:'utf8'});if(/source_docs|CLAUSE_LAZY_DOCS|R-066|r066|progressive-disclosure/i.test(t))process.exit(1);if(!/^##\s+.*CRÍTICO:/m.test(t)||!/^##\s+.*(?:Contrato Operacional|Formato de Saída)/m.test(t)||!/^##\s+.*Checklist Antes de (?:Executar|Criar Arquivos)/m.test(t)||!/^##\s+.*Retorno ao Router/m.test(t)){console.error('MISSING_CANONICAL_SMELL_2_9_HEADINGS');process.exit(1);}const h2=[...t.matchAll(/^##\s+(.+)$/gm)].map(m=>m[1].replace(/[^\p{L}\p{N}\s]/gu,'').trim().toLowerCase());if(new Set(h2).size!==h2.length){console.error('DUPLICATE_H2_HEADINGS:',h2);process.exit(1);}const refParas=refHead.split(/\r?\n\r?\n/).map(p=>p.trim()).filter(p=>p.length>=80&&!p.startsWith('# ')&&!p.startsWith('```')&&!/Progressive Disclosure R-066/i.test(p));let matched=0;for(const p of refParas){const occ=t.split(p).length-1;if(occ>1){console.error('DUPLICATED_REINCORPORATED_BLOCK:',p.slice(0,80));process.exit(1);}if(occ===1)matched++;}if(refParas.length>0&&matched===0){console.error('NO_REINCORPORATED_CONTENT_FOUND');process.exit(1);}const normRe=/\b(?:NÃO|SEMPRE|PROIBIDO|OBRIGAT[ÓO]RIO|NUNCA|CRÍTICO)\b|❌|✅/;const normLines=refHead.split(/\r?\n/).map(s=>s.trim()).filter(s=>s.length>=40&&normRe.test(s)&&!/Progressive Disclosure|R-066|source_docs|CLAUSE_LAZY_DOCS/i.test(s));const normMissing=normLines.filter(s=>!t.includes(s));if(normLines.length>0&&normMissing.length>normLines.length*0.1){console.error('SEMANTIC_REGRESSION_NORMATIVE_LINES_MISSING:',normMissing.length+'/'+normLines.length,normMissing.slice(0,3));process.exit(1);}const p=cp.spawnSync('python',['-m','pytest','tests/governance_audit/test_template_sections.py','-k','smell_2_9','-q'],{stdio:'inherit',env:{...process.env,DAC_TEST_TIMEOUT:'180'}});if(p.status!==0)process.exit(p.status||1);"
  ```

### T-05c — Reincorporação Semântica em `business-rules-extractor.agent.md` e Deleção de `business-rules-extractor-progressive-disclosure.md`

- **Fase**: Fase 3 — Reincorporação Progressive Disclosure Unitária (Decisão HITL #4)
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 2 min
- **`depends_on`**: [`T-02`]
- **`target_files`**:
  - `.github/agents/business-rules-extractor.agent.md`
  - `.github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md`
- **Ações atômicas**:
  1. **Pré-check bloqueante ANTES do `git rm`**: confirmar a existência física de `.github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md` em disco (`fs.existsSync('.github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md') === true`), inspecionar via diff seu conteúdo integral contra `.github/agents/business-rules-extractor.agent.md` e mapear todas as seções normativas, tabelas, templates, exemplos e heurísticas operacionais úteis a reincorporar.
  2. **Reincorporação semântica sem duplicação e saneamento do agent**: reincorporar o conteúdo útil em `.github/agents/business-rules-extractor.agent.md` (descartando apenas o H1 boilerplate `(Progressive Disclosure R-066)` e deduplicando títulos/parágrafos já presentes), remover `source_docs:`/`source_docs_lazy:` do frontmatter, menções a `R-066` e links a `*-progressive-disclosure.md`, e sincronizar `<execution_protocol>` sem `CLAUSE_LAZY_DOCS`.
  3. **Validação estrutural pré-`git rm` (barreira obrigatória com a reference ainda presente em disco)**: com `fs.existsSync('.github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md') === true`, validar em `.github/agents/business-rules-extractor.agent.md` a presença dos headings canônicos do Smell `2.9` (`## Contrato Operacional` / Contrato Operacional e `## Checklist Antes de Executar` / Checklist Antes de Executar), hierarquia sequencial de headings sem `## ` duplicados e ausência de blocos reincorporados duplicados (`node -e "const fs=require('fs');if(!fs.existsSync('.github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md'))process.exit(1);const t=fs.readFileSync('.github/agents/business-rules-extractor.agent.md','utf8');if(!/^##\s+Contrato Operacional\b/m.test(t)||!/^##\s+Checklist Antes de Executar\b/m.test(t))process.exit(1);"`).
  4. **Deleção rastreada pós-validação**: somente após aprovação na barreira do item 3, remover fisicamente `git rm .github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md`.
- **`verification_command` (binário — comprova existência prévia em `HEAD` antes do `git rm`, ausência em disco pós-`git rm`, headings canônicos Smell `2.9` + `test_template_sections.py -k smell_2_9` e zero duplicação do conteúdo reincorporado)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const ag='.github/agents/business-rules-extractor.agent.md',ref='.github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md';if(cp.spawnSync('git',['cat-file','-e','HEAD:'+ref]).status!==0){console.error('MISSING_BEFORE_GIT_RM_IN_HEAD:',ref);process.exit(1);}if(fs.existsSync(ref)){console.error('REF_STILL_EXISTS_AFTER_GIT_RM:',ref);process.exit(1);}const t=fs.readFileSync(ag,'utf8'),refHead=cp.execSync('git show HEAD:'+ref,{encoding:'utf8'});if(/source_docs|CLAUSE_LAZY_DOCS|R-066|r066|progressive-disclosure/i.test(t))process.exit(1);if(!/^##\s+.*CRÍTICO:/m.test(t)||!/^##\s+Contrato Operacional\b/m.test(t)||!/^##\s+Checklist Antes de Executar\b/m.test(t)||!/^##\s+.*Retorno ao Router/m.test(t)){console.error('MISSING_CANONICAL_SMELL_2_9_HEADINGS');process.exit(1);}const h2=[...t.matchAll(/^##\s+(.+)$/gm)].map(m=>m[1].replace(/[^\p{L}\p{N}\s]/gu,'').trim().toLowerCase());if(new Set(h2).size!==h2.length){console.error('DUPLICATE_H2_HEADINGS:',h2);process.exit(1);}const refParas=refHead.split(/\r?\n\r?\n/).map(p=>p.trim()).filter(p=>p.length>=80&&!p.startsWith('# ')&&!p.startsWith('```')&&!/Progressive Disclosure R-066/i.test(p));let matched=0;for(const p of refParas){const occ=t.split(p).length-1;if(occ>1){console.error('DUPLICATED_REINCORPORATED_BLOCK:',p.slice(0,80));process.exit(1);}if(occ===1)matched++;}if(refParas.length>0&&matched===0){console.error('NO_REINCORPORATED_CONTENT_FOUND');process.exit(1);}const normRe=/\b(?:NÃO|SEMPRE|PROIBIDO|OBRIGAT[ÓO]RIO|NUNCA|CRÍTICO)\b|❌|✅/;const normLines=refHead.split(/\r?\n/).map(s=>s.trim()).filter(s=>s.length>=40&&normRe.test(s)&&!/Progressive Disclosure|R-066|source_docs|CLAUSE_LAZY_DOCS/i.test(s));const normMissing=normLines.filter(s=>!t.includes(s));if(normLines.length>0&&normMissing.length>normLines.length*0.1){console.error('SEMANTIC_REGRESSION_NORMATIVE_LINES_MISSING:',normMissing.length+'/'+normLines.length,normMissing.slice(0,3));process.exit(1);}const p=cp.spawnSync('python',['-m','pytest','tests/governance_audit/test_template_sections.py','-k','smell_2_9','-q'],{stdio:'inherit',env:{...process.env,DAC_TEST_TIMEOUT:'180'}});if(p.status!==0)process.exit(p.status||1);"
  ```

### T-05d — Reincorporação Semântica em `binding-initializer.agent.md` e Deleção de `binding-initializer-progressive-disclosure.md`

- **Fase**: Fase 3 — Reincorporação Progressive Disclosure Unitária (Decisão HITL #4)
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 2 min
- **`depends_on`**: [`T-02`]
- **`target_files`**:
  - `.github/agents/binding-initializer.agent.md`
  - `.github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md`
- **Ações atômicas**:
  1. **Pré-check bloqueante ANTES do `git rm`**: confirmar a existência física de `.github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md` em disco (`fs.existsSync('.github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md') === true`), inspecionar via diff seu conteúdo integral contra `.github/agents/binding-initializer.agent.md` e mapear todas as seções normativas, tabelas, templates, exemplos e heurísticas operacionais úteis a reincorporar.
  2. **Reincorporação semântica sem duplicação e saneamento do agent**: reincorporar o conteúdo útil em `.github/agents/binding-initializer.agent.md` (descartando apenas o H1 boilerplate `(Progressive Disclosure R-066)` e deduplicando títulos/parágrafos já presentes), remover `source_docs:`/`source_docs_lazy:` do frontmatter, menções a `R-066` e links a `*-progressive-disclosure.md`, e sincronizar `<execution_protocol>` sem `CLAUSE_LAZY_DOCS`.
  3. **Validação estrutural pré-`git rm` (barreira obrigatória com a reference ainda presente em disco)**: com `fs.existsSync('.github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md') === true`, validar em `.github/agents/binding-initializer.agent.md` a presença dos headings canônicos do Smell `2.9` (`## Formato de Saída` / Contrato Operacional e `## Checklist Antes de Criar Arquivos` / Checklist Antes de Executar), hierarquia sequencial de headings sem `## ` duplicados e ausência de blocos reincorporados duplicados (`node -e "const fs=require('fs');if(!fs.existsSync('.github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md'))process.exit(1);const t=fs.readFileSync('.github/agents/binding-initializer.agent.md','utf8');if(!/^##\s+.*(?:Contrato Operacional|Formato de Saída)/m.test(t)||!/^##\s+.*Checklist Antes de (?:Executar|Criar Arquivos)/m.test(t))process.exit(1);"`).
  4. **Deleção rastreada pós-validação**: somente após aprovação na barreira do item 3, remover fisicamente `git rm .github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md`.
- **`verification_command` (binário — comprova existência prévia em `HEAD` antes do `git rm`, ausência em disco pós-`git rm`, headings canônicos Smell `2.9` + `test_template_sections.py -k smell_2_9` e zero duplicação do conteúdo reincorporado)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const ag='.github/agents/binding-initializer.agent.md',ref='.github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md';if(cp.spawnSync('git',['cat-file','-e','HEAD:'+ref]).status!==0){console.error('MISSING_BEFORE_GIT_RM_IN_HEAD:',ref);process.exit(1);}if(fs.existsSync(ref)){console.error('REF_STILL_EXISTS_AFTER_GIT_RM:',ref);process.exit(1);}const t=fs.readFileSync(ag,'utf8'),refHead=cp.execSync('git show HEAD:'+ref,{encoding:'utf8'});if(/source_docs|CLAUSE_LAZY_DOCS|R-066|r066|progressive-disclosure/i.test(t))process.exit(1);if(!/^##\s+.*CRÍTICO:/m.test(t)||!/^##\s+.*(?:Contrato Operacional|Formato de Saída)/m.test(t)||!/^##\s+.*Checklist Antes de (?:Executar|Criar Arquivos)/m.test(t)||!/^##\s+.*Retorno ao Router/m.test(t)){console.error('MISSING_CANONICAL_SMELL_2_9_HEADINGS');process.exit(1);}const h2=[...t.matchAll(/^##\s+(.+)$/gm)].map(m=>m[1].replace(/[^\p{L}\p{N}\s]/gu,'').trim().toLowerCase());if(new Set(h2).size!==h2.length){console.error('DUPLICATE_H2_HEADINGS:',h2);process.exit(1);}const refParas=refHead.split(/\r?\n\r?\n/).map(p=>p.trim()).filter(p=>p.length>=80&&!p.startsWith('# ')&&!p.startsWith('```')&&!/Progressive Disclosure R-066/i.test(p));let matched=0;for(const p of refParas){const occ=t.split(p).length-1;if(occ>1){console.error('DUPLICATED_REINCORPORATED_BLOCK:',p.slice(0,80));process.exit(1);}if(occ===1)matched++;}if(refParas.length>0&&matched===0){console.error('NO_REINCORPORATED_CONTENT_FOUND');process.exit(1);}const normRe=/\b(?:NÃO|SEMPRE|PROIBIDO|OBRIGAT[ÓO]RIO|NUNCA|CRÍTICO)\b|❌|✅/;const normLines=refHead.split(/\r?\n/).map(s=>s.trim()).filter(s=>s.length>=40&&normRe.test(s)&&!/Progressive Disclosure|R-066|source_docs|CLAUSE_LAZY_DOCS/i.test(s));const normMissing=normLines.filter(s=>!t.includes(s));if(normLines.length>0&&normMissing.length>normLines.length*0.1){console.error('SEMANTIC_REGRESSION_NORMATIVE_LINES_MISSING:',normMissing.length+'/'+normLines.length,normMissing.slice(0,3));process.exit(1);}const p=cp.spawnSync('python',['-m','pytest','tests/governance_audit/test_template_sections.py','-k','smell_2_9','-q'],{stdio:'inherit',env:{...process.env,DAC_TEST_TIMEOUT:'180'}});if(p.status!==0)process.exit(p.status||1);"
  ```

### T-05e — Reincorporação Semântica em `governance-factory.agent.md` e Deleção de `governance-factory-progressive-disclosure.md`

- **Fase**: Fase 3 — Reincorporação Progressive Disclosure Unitária (Decisão HITL #4)
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 3 min
- **`depends_on`**: [`T-02`]
- **`target_files`**:
  - `.github/agents/governance-factory.agent.md`
  - `.github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md`
- **Ações atômicas**:
  1. **Pré-check bloqueante ANTES do `git rm`**: confirmar a existência física de `.github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md` em disco (`fs.existsSync('.github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md') === true`), inspecionar via diff seu conteúdo integral contra `.github/agents/governance-factory.agent.md` e mapear todas as seções normativas, tabelas, templates, exemplos e heurísticas operacionais úteis a reincorporar.
  2. **Reincorporação semântica sem duplicação e saneamento do agent**: reincorporar o conteúdo útil em `.github/agents/governance-factory.agent.md` (descartando apenas o H1 boilerplate `(Progressive Disclosure R-066)` e deduplicando títulos/parágrafos já presentes), remover `source_docs:`/`source_docs_lazy:` do frontmatter, menções a `R-066` e links a `*-progressive-disclosure.md`, e sincronizar `<execution_protocol>` sem `CLAUSE_LAZY_DOCS`.
  3. **Validação estrutural pré-`git rm` (barreira obrigatória com a reference ainda presente em disco)**: com `fs.existsSync('.github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md') === true`, validar em `.github/agents/governance-factory.agent.md` a presença dos headings canônicos do Smell `2.9` (`## Formato de Saída` / Contrato Operacional e `## Checklist Antes de Codar` / Checklist Antes de Executar), hierarquia sequencial de headings sem `## ` duplicados e ausência de blocos reincorporados duplicados (`node -e "const fs=require('fs');if(!fs.existsSync('.github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md'))process.exit(1);const t=fs.readFileSync('.github/agents/governance-factory.agent.md','utf8');if(!/^##\s+.*(?:Contrato Operacional|Formato de Saída)/m.test(t)||!/^##\s+.*Checklist Antes de (?:Executar|Codar)/m.test(t))process.exit(1);"`).
  4. **Deleção rastreada pós-validação**: somente após aprovação na barreira do item 3, remover fisicamente `git rm .github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md`.
- **`verification_command` (binário — comprova existência prévia em `HEAD` antes do `git rm`, ausência em disco pós-`git rm`, headings canônicos Smell `2.9` + `test_template_sections.py -k smell_2_9` e zero duplicação do conteúdo reincorporado)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const ag='.github/agents/governance-factory.agent.md',ref='.github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md';if(cp.spawnSync('git',['cat-file','-e','HEAD:'+ref]).status!==0){console.error('MISSING_BEFORE_GIT_RM_IN_HEAD:',ref);process.exit(1);}if(fs.existsSync(ref)){console.error('REF_STILL_EXISTS_AFTER_GIT_RM:',ref);process.exit(1);}const t=fs.readFileSync(ag,'utf8'),refHead=cp.execSync('git show HEAD:'+ref,{encoding:'utf8'});if(/source_docs|CLAUSE_LAZY_DOCS|R-066|r066|progressive-disclosure/i.test(t))process.exit(1);if(!/^##\s+.*CRÍTICO:/m.test(t)||!/^##\s+.*(?:Contrato Operacional|Formato de Saída)/m.test(t)||!/^##\s+.*Checklist Antes de (?:Executar|Codar)/m.test(t)||!/^##\s+.*Retorno ao Router/m.test(t)){console.error('MISSING_CANONICAL_SMELL_2_9_HEADINGS');process.exit(1);}const h2=[...t.matchAll(/^##\s+(.+)$/gm)].map(m=>m[1].replace(/[^\p{L}\p{N}\s]/gu,'').trim().toLowerCase());if(new Set(h2).size!==h2.length){console.error('DUPLICATE_H2_HEADINGS:',h2);process.exit(1);}const refParas=refHead.split(/\r?\n\r?\n/).map(p=>p.trim()).filter(p=>p.length>=80&&!p.startsWith('# ')&&!p.startsWith('```')&&!/Progressive Disclosure R-066/i.test(p));let matched=0;for(const p of refParas){const occ=t.split(p).length-1;if(occ>1){console.error('DUPLICATED_REINCORPORATED_BLOCK:',p.slice(0,80));process.exit(1);}if(occ===1)matched++;}if(refParas.length>0&&matched===0){console.error('NO_REINCORPORATED_CONTENT_FOUND');process.exit(1);}const normRe=/\b(?:NÃO|SEMPRE|PROIBIDO|OBRIGAT[ÓO]RIO|NUNCA|CRÍTICO)\b|❌|✅/;const normLines=refHead.split(/\r?\n/).map(s=>s.trim()).filter(s=>s.length>=40&&normRe.test(s)&&!/Progressive Disclosure|R-066|source_docs|CLAUSE_LAZY_DOCS/i.test(s));const normMissing=normLines.filter(s=>!t.includes(s));if(normLines.length>0&&normMissing.length>normLines.length*0.1){console.error('SEMANTIC_REGRESSION_NORMATIVE_LINES_MISSING:',normMissing.length+'/'+normLines.length,normMissing.slice(0,3));process.exit(1);}const p=cp.spawnSync('python',['-m','pytest','tests/governance_audit/test_template_sections.py','-k','smell_2_9','-q'],{stdio:'inherit',env:{...process.env,DAC_TEST_TIMEOUT:'180'}});if(p.status!==0)process.exit(p.status||1);"
  ```

### T-05f — Reincorporação Semântica em `tech-solution-architect.agent.md` e Deleção de `tech-solution-architect-progressive-disclosure.md`

- **Fase**: Fase 3 — Reincorporação Progressive Disclosure Unitária (Decisão HITL #4)
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 3 min
- **`depends_on`**: [`T-02`]
- **`target_files`**:
  - `.github/agents/tech-solution-architect.agent.md`
  - `.github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md`
- **Ações atômicas**:
  1. **Pré-check bloqueante ANTES do `git rm`**: confirmar a existência física de `.github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md` em disco (`fs.existsSync('.github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md') === true`), inspecionar via diff seu conteúdo integral contra `.github/agents/tech-solution-architect.agent.md` e mapear todas as seções normativas, tabelas, templates, exemplos e heurísticas operacionais úteis a reincorporar.
  2. **Reincorporação semântica sem duplicação e saneamento do agent**: reincorporar o conteúdo útil em `.github/agents/tech-solution-architect.agent.md` (descartando apenas o H1 boilerplate `(Progressive Disclosure R-066)` e deduplicando títulos/parágrafos já presentes), remover `source_docs:`/`source_docs_lazy:` do frontmatter, menções a `R-066` e links a `*-progressive-disclosure.md`, e sincronizar `<execution_protocol>` sem `CLAUSE_LAZY_DOCS`.
  3. **Validação estrutural pré-`git rm` (barreira obrigatória com a reference ainda presente em disco)**: com `fs.existsSync('.github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md') === true`, validar em `.github/agents/tech-solution-architect.agent.md` a presença dos headings canônicos do Smell `2.9` (`## 🤝 Contrato Operacional e Formatos de Saída` / Contrato Operacional e `## 🎯 Checklist Antes de Entregar` / Checklist Antes de Executar), hierarquia sequencial de headings sem `## ` duplicados e ausência de blocos reincorporados duplicados (`node -e "const fs=require('fs');if(!fs.existsSync('.github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md'))process.exit(1);const t=fs.readFileSync('.github/agents/tech-solution-architect.agent.md','utf8');if(!/^##\s+.*Contrato Operacional/m.test(t)||!/^##\s+.*Checklist Antes de (?:Executar|Entregar)/m.test(t))process.exit(1);"`).
  4. **Deleção rastreada pós-validação**: somente após aprovação na barreira do item 3, remover fisicamente `git rm .github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md`.
- **`verification_command` (binário — comprova existência prévia em `HEAD` antes do `git rm`, ausência em disco pós-`git rm`, headings canônicos Smell `2.9` + `test_template_sections.py -k smell_2_9` e zero duplicação do conteúdo reincorporado)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const ag='.github/agents/tech-solution-architect.agent.md',ref='.github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md';if(cp.spawnSync('git',['cat-file','-e','HEAD:'+ref]).status!==0){console.error('MISSING_BEFORE_GIT_RM_IN_HEAD:',ref);process.exit(1);}if(fs.existsSync(ref)){console.error('REF_STILL_EXISTS_AFTER_GIT_RM:',ref);process.exit(1);}const t=fs.readFileSync(ag,'utf8'),refHead=cp.execSync('git show HEAD:'+ref,{encoding:'utf8'});if(/source_docs|CLAUSE_LAZY_DOCS|R-066|r066|progressive-disclosure/i.test(t))process.exit(1);if(!/^##\s+.*CRÍTICO:/m.test(t)||!/^##\s+.*Contrato Operacional/m.test(t)||!/^##\s+.*Checklist Antes de (?:Executar|Entregar)/m.test(t)||!/^##\s+.*Retorno ao Router/m.test(t)){console.error('MISSING_CANONICAL_SMELL_2_9_HEADINGS');process.exit(1);}const h2=[...t.matchAll(/^##\s+(.+)$/gm)].map(m=>m[1].replace(/[^\p{L}\p{N}\s]/gu,'').trim().toLowerCase());if(new Set(h2).size!==h2.length){console.error('DUPLICATE_H2_HEADINGS:',h2);process.exit(1);}const refParas=refHead.split(/\r?\n\r?\n/).map(p=>p.trim()).filter(p=>p.length>=80&&!p.startsWith('# ')&&!p.startsWith('```')&&!/Progressive Disclosure R-066/i.test(p));let matched=0;for(const p of refParas){const occ=t.split(p).length-1;if(occ>1){console.error('DUPLICATED_REINCORPORATED_BLOCK:',p.slice(0,80));process.exit(1);}if(occ===1)matched++;}if(refParas.length>0&&matched===0){console.error('NO_REINCORPORATED_CONTENT_FOUND');process.exit(1);}const normRe=/\b(?:NÃO|SEMPRE|PROIBIDO|OBRIGAT[ÓO]RIO|NUNCA|CRÍTICO)\b|❌|✅/;const normLines=refHead.split(/\r?\n/).map(s=>s.trim()).filter(s=>s.length>=40&&normRe.test(s)&&!/Progressive Disclosure|R-066|source_docs|CLAUSE_LAZY_DOCS/i.test(s));const normMissing=normLines.filter(s=>!t.includes(s));if(normLines.length>0&&normMissing.length>normLines.length*0.1){console.error('SEMANTIC_REGRESSION_NORMATIVE_LINES_MISSING:',normMissing.length+'/'+normLines.length,normMissing.slice(0,3));process.exit(1);}const p=cp.spawnSync('python',['-m','pytest','tests/governance_audit/test_template_sections.py','-k','smell_2_9','-q'],{stdio:'inherit',env:{...process.env,DAC_TEST_TIMEOUT:'180'}});if(p.status!==0)process.exit(p.status||1);"
  ```

### T-06 — Lote Agents Restantes (58 `.agent.md`) e Templates de Agents (4 `.md`)

- **Fase**: Fase 4 — Saneamento em Lote de Frontmatters e Protocolos
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 5 min
- **`depends_on`**: [`T-02`, `T-05a`, `T-05b`, `T-05c`, `T-05d`, `T-05e`, `T-05f`]
- **`target_files`**:
  - `.github/agents/*.agent.md`
  - `.github/agents/templates/*.md`
- **Ações atômicas**:
  1. Em lote atômico (`ctx_execute`), remover os blocos `source_docs:` e `source_docs_lazy:` dos frontmatters dos 58 `.github/agents/*.agent.md` restantes e dos 4 `.github/agents/templates/*.md` (totalizando 64 + 4 = 68 artefatos limpos somados a `T-05a`..`T-05f`).
  2. Executar `python tools/agent_protocol_sync/sync_execution_protocol.py` para propagar o `<execution_protocol>` sem `CLAUSE_LAZY_DOCS` em todos os agents elegíveis.
  3. Limpar menções residuais a `R-066` e `source_docs` nos corpos de `agent-root.agent.md`, `agent-router.agent.md`, `codegraph-engine.agent.md`, `runtime-verifier.agent.md` e templates; preservar links inline já úteis e inserir link inline pontual apenas onde estritamente necessário para referência nominal órfã (sem listas artificiais de `source_docs`, Decisão HITL #2).
- **`verification_command` (binário)**:
  ```bash
  python tools/agent_protocol_sync/sync_execution_protocol.py --check && node -e "const fs=require('fs'),p=require('path');const walk=d=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(p.join(d,e.name)):[p.join(d,e.name)]);const files=walk('.github/agents').filter(f=>f.endsWith('.agent.md')||f.includes('templates'));for(const f of files){const t=fs.readFileSync(f,'utf8');if(/source_docs|CLAUSE_LAZY_DOCS|R-066|r066/.test(t))process.exit(1);}"
  ```

### T-07 — Lote Prompts (24 `.prompt.md`) e Template de Prompt (1 `.md`)

- **Fase**: Fase 4 — Saneamento em Lote de Frontmatters e Protocolos
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 4 min
- **`depends_on`**: [`T-02`, `T-06`]
- **`target_files`**:
  - `.github/prompts/*.prompt.md`
  - `.github/prompts/templates/prompt-template.md`
- **Ações atômicas**:
  1. Em lote atômico, remover `source_docs:` e `source_docs_lazy:` dos frontmatters dos 24 `.github/prompts/*.prompt.md` e de `.github/prompts/templates/prompt-template.md` (25 arquivos) e sincronizar `<execution_protocol>` sem `CLAUSE_LAZY_DOCS`.
  2. Limpar referências textuais a `source_docs` e `R-066` nos corpos de `agent-router.prompt.md`, `eval-workflows.prompt.md`, `health.prompt.md`, `init-context.prompt.md`, `plan-lessons-harvester.prompt.md`, `synth-waves.prompt.md` e `prompt-template.md`, mantendo links inline apenas onde genuinamente úteis à navegação (Decisão HITL #2).
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs'),p=require('path');const walk=d=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(p.join(d,e.name)):[p.join(d,e.name)]);const files=walk('.github/prompts').filter(f=>f.endsWith('.prompt.md')||f.endsWith('prompt-template.md'));for(const f of files){const t=fs.readFileSync(f,'utf8');if(/source_docs|CLAUSE_LAZY_DOCS|R-066|r066/.test(t))process.exit(1);}" && node -e "const cp=require('child_process');const r=cp.spawnSync('python',['-m','pytest','tests/governance_audit/test_sync_execution_protocol_invariants.py','-q'],{stdio:'inherit',env:{...process.env,DAC_TEST_TIMEOUT:'180'}});if(r.status!==0)process.exit(r.status||1);"
  ```

### T-08 — Lote Skills Principais (81 `SKILL.md`) e `skill-template.md` (Lista IGNORE de Links)

- **Fase**: Fase 4 — Saneamento em Lote de Frontmatters e Protocolos
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 4 min
- **`depends_on`**: [`T-05a`, `T-05b`, `T-05c`, `T-05d`, `T-05e`, `T-05f`]
- **`target_files`**:
  - `.github/skills/*/SKILL.md`
  - `.github/skills/templates/skill-template.md`
- **Ações atômicas**:
  1. Remover exclusivamente os blocos `source_docs:` e `source_docs_lazy:` dos frontmatters dos 81 `.github/skills/*/SKILL.md` e de `.github/skills/templates/skill-template.md` (82 arquivos) — **PROIBIDO adicionar quaisquer links inline substitutivos** em `.github/skills/**` (Decisão HITL #2).
  2. Remover menções normativas a `source_docs`, `R-066`, teto de 300L e Smell `2.31` nos corpos de `agent-memory-policy/SKILL.md`, `continuous-garbage-collection-patterns/SKILL.md`, `governance-audit-patterns/SKILL.md` (linhas ~44, ~143), `governance-factory-patterns/SKILL.md`, `plan-conformance-patterns/SKILL.md` e `templates/skill-template.md` (sem tombstone, Decisão HITL #3).
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs'),p=require('path');const dirs=fs.readdirSync('.github/skills',{withFileTypes:true}).filter(d=>d.isDirectory()&&d.name!=='templates').map(d=>p.join('.github/skills',d.name,'SKILL.md')).filter(f=>fs.existsSync(f));dirs.push('.github/skills/templates/skill-template.md');for(const f of dirs){const t=fs.readFileSync(f,'utf8');if(/\bsource_docs(?:_lazy|_consumidores)?\b|\bCLAUSE_LAZY_DOCS\b|\bR-066\b|\br066\b|\bSmell\s+2\.31\b|###\s*2\.31\b/.test(t))process.exit(1);}"
  ```

### T-09 — Saneamento das 15 Referências de Skills e Catálogo de Smells (`2.31` / `2.9` / `2.12`)

- **Fase**: Fase 4 — Saneamento em Lote de Frontmatters e Protocolos
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 5 min
- **`depends_on`**: [`T-08`]
- **`target_files`**:
  - `.github/skills/agent-safety-guardrails/references/agency-score-matrix.md`
  - `.github/skills/code-tracing/references/plan-template-bug-triage.md`
  - `.github/skills/code-tracing/references/tracing-search-and-parsing-details.md`
  - `.github/skills/governance-audit-patterns/references/plan-template-governance.md`
  - `.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md`
  - `.github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md`
  - `.github/skills/governance-factory-patterns/references/workflow-invariants.md`
  - `.github/skills/harness-eval/references/PROTOCOL.md`
  - `.github/skills/plan-conformance-patterns/references/plan-frontmatter-r064.md`
  - `.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md`
  - `.github/skills/plan-conformance-patterns/references/pre-hitl-skeptical-review-rubric.md`
  - `.github/skills/refactoring-planning-patterns/references/plan-template-refactor.md`
  - `.github/skills/requirements-engineering-patterns/references/plan-template-requirements.md`
  - `.github/skills/specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md`
  - `.github/skills/test-coverage-governance/references/coverage-calculation-and-reporting.md`
  - `.github/skills/test-coverage-governance/references/plan-template-test-strategy.md`
- **Ações atômicas**:
  1. Em `.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md` (linhas ~385–394, ~419), apagar integralmente o Smell `2.31` e qualquer menção a `R-066`/teto de 300L/`*-progressive-disclosure.md` (sem tombstone, Decisão HITL #3), remover exigências de `source_docs` nos Smells `2.9` e `2.12` e atualizar o cabeçalho/resumo de contagem da família 2 (preservando IDs `2.32`–`2.35` estáveis ou ajustando o total explícito de itens ativos conforme asserções reconciliadas em T-13, sem deixar referência a `2.31`).
  2. Nas demais 15 referências listadas de `.github/skills/*/references/*.md`, remover citações a `(R-066)`, teto 300L e `source_docs`/`source_docs_lazy` sem adicionar links inline substitutivos (Decisões HITL #2 e #3).
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs'),p=require('path');const walk=d=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(p.join(d,e.name)):[p.join(d,e.name)]);for(const f of walk('.github/skills').filter(x=>x.endsWith('.md'))){const t=fs.readFileSync(f,'utf8');if(/\bsource_docs(?:_lazy|_consumidores)?\b|\bCLAUSE_LAZY_DOCS\b|\bR-066\b|\br066\b|\bSmell\s+2\.31\b|###\s*2\.31\b|(?:bug-triage|adapter-generator|business-rules-extractor|binding-initializer|governance-factory|tech-solution-architect)-progressive-disclosure|Progressive Disclosure\s*\(?R-066\)?/.test(t))process.exit(1);}"
  ```

### T-10 — Higienização de Catálogo e Grafos (`catalog.yaml`, `.index.json`, `routing-graph.yaml`)

- **Fase**: Fase 5 — Índices Declarativos e Documentação Normativa
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 4 min
- **`depends_on`**: [`T-06`, `T-08`]
- **`target_files`**:
  - `.github/agents/catalog.yaml`
  - `.github/agents/routing-graph.yaml`
  - `.github/skills/.index.json`
- **Ações atômicas**:
  1. Como verificado no repositório (inexiste script gerador dedicado para `catalog.yaml` e `.index.json`), remover deterministicamente em lote as 40 chaves/listas `source_docs` de `.github/agents/catalog.yaml`, os 9 arrays `source_docs` e a menção textual na linha ~1364 de `.github/skills/.index.json`, e o bloco `source_docs_consumidores` (~linha 539) + menções `R-066` de `.github/agents/routing-graph.yaml`.
  2. Validar integridade sintática (`JSON.parse` e `yaml.safe_load`) e paridade de contagens (`python tools/governance_sync/sync_docs_counts_and_mermaid.py --check`).
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs');JSON.parse(fs.readFileSync('.github/skills/.index.json','utf8'));for(const f of ['.github/agents/catalog.yaml','.github/agents/routing-graph.yaml','.github/skills/.index.json']){if(/source_docs|R-066|r066/.test(fs.readFileSync(f,'utf8')))process.exit(1);}" && python -c "import yaml; yaml.safe_load(open('.github/agents/catalog.yaml',encoding='utf-8')); yaml.safe_load(open('.github/agents/routing-graph.yaml',encoding='utf-8'))" && python tools/governance_sync/sync_docs_counts_and_mermaid.py --check
  ```

### T-11 — Saneamento de `CLAUDE.md`, `copilot-instructions.md` e Guias Internos `.github/**`

- **Fase**: Fase 5 — Índices Declarativos e Documentação Normativa
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 4 min
- **`depends_on`**: [`T-09`, `T-10`]
- **`target_files`**:
  - `.github/agents/README.md`
  - `.github/agents/workflows.md`
  - `.github/agents/workflows/workflow-governance-maintenance.md`
  - `.github/copilot-instructions.md`
  - `.github/prompts/README.md`
  - `.github/skills/README.md`
  - `CLAUDE.md`
- **Ações atômicas**:
  1. Apagar integralmente a regra `R-066` (sem tombstone, incl. teto de 300L — Decisão HITL #3) e referências a `source_docs`/`source_docs_lazy` em `.github/copilot-instructions.md` (linhas ~18, ~38) e `CLAUDE.md` (linha ~85), **SEM adicionar quaisquer links inline substitutivos** nesses dois arquivos (Decisão HITL #2).
  2. Remover exigências e menções a `source_docs`, `source_docs_lazy` e `R-066` em `.github/agents/README.md`, `.github/agents/workflows.md`, `.github/agents/workflows/workflow-governance-maintenance.md`, `.github/prompts/README.md` e `.github/skills/README.md`.
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs');for(const f of ['CLAUDE.md','.github/copilot-instructions.md','.github/agents/README.md','.github/agents/workflows.md','.github/agents/workflows/workflow-governance-maintenance.md','.github/prompts/README.md','.github/skills/README.md']){if(/\bsource_docs(?:_lazy|_consumidores)?\b|\bCLAUSE_LAZY_DOCS\b|\bR-066\b|\br066\b|\bSmell\s+2\.31\b|###\s*2\.31\b/.test(fs.readFileSync(f,'utf8')))process.exit(1);}"
  ```

### T-12 — Saneamento de `README.md`, Guias Arquiteturais `docs/**` e Registro em `CHANGELOG.md`

- **Fase**: Fase 5 — Índices Declarativos e Documentação Normativa
- **Executor territorial**: @governance-maintainer
- **Duração estimada**: 5 min
- **`depends_on`**: [`T-11`]
- **`target_files`**:
  - `CHANGELOG.md`
  - `README.md`
  - `docs/adr/0013-md-graph-grafo-markdown-governanca.md`
  - `docs/adr/0015-raiz-declarada-agent-root.md`
  - `docs/ai-copilot/mapeamento-regras-owasp-agentic-top10.md`
  - `docs/architecture/AI_GOVERNANCE_DOCUMENTATION_GUIDE.md`
  - `docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md`
  - `docs/repo-map.md`
- **Ações atômicas**:
  1. Remover `R-066`, teto de 300L e menções prescritivas a `source_docs`/`source_docs_lazy` em `README.md` (:381), `docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md` (:44, :276), `docs/architecture/AI_GOVERNANCE_DOCUMENTATION_GUIDE.md` (:117), `docs/repo-map.md`, `docs/ai-copilot/mapeamento-regras-owasp-agentic-top10.md`, `docs/adr/0013-md-graph-grafo-markdown-governanca.md` e `docs/adr/0015-raiz-declarada-agent-root.md`.
  2. Sincronizar contagens/diagramas caso afetados (`python tools/governance_sync/sync_docs_counts_and_mermaid.py --check`) e registrar entrada em `CHANGELOG.md` documentando a remoção (preservando entradas históricas anteriores e sem tocar em `docs/plans/**` imutáveis).
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs');for(const f of ['README.md','docs/adr/0013-md-graph-grafo-markdown-governanca.md','docs/adr/0015-raiz-declarada-agent-root.md','docs/ai-copilot/mapeamento-regras-owasp-agentic-top10.md','docs/architecture/AI_GOVERNANCE_DOCUMENTATION_GUIDE.md','docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md','docs/repo-map.md']){if(/\bsource_docs(?:_lazy|_consumidores)?\b|\bCLAUSE_LAZY_DOCS\b|\bR-066\b|\br066\b|\bSmell\s+2\.31\b|###\s*2\.31\b/.test(fs.readFileSync(f,'utf8')))process.exit(1);}" && python tools/governance_sync/sync_docs_counts_and_mermaid.py --check
  ```

### T-13 — Reconciliação de Testes de Governança — Lote A (Smells, Routers, Templates e Routing Gate)

- **Fase**: Fase 6 — Remoção/Reconciliação de Testes e Novo Sensor de Ausência
- **Executor territorial**: @python-router → @python-arch-advisor → @python-test-engineer (R-055 Q3)
- **Duração estimada**: 4 min
- **`depends_on`**: [`T-07`, `T-12`]
- **`target_files`**:
  - `tests/governance_audit/test_governance_smells.py`
  - `tests/governance_audit/test_router_agents.py`
  - `tests/governance_audit/test_template_sections.py`
  - `tests/routing_gate/test_routing_quality_gate.py`
- **Ações atômicas**:
  1. Reconciliar `test_governance_smells.py` (linhas ~300, 324, 356, 388, 802 — Smells `2.9`, `2.12` e remoção de `2.31`/`R-066`), `test_template_sections.py` (:321–380 — contratos de templates sem `source_docs`), `test_router_agents.py` (:274) e `tests/routing_gate/test_routing_quality_gate.py` (:179 — `R-015`/`R-040` sem `source_docs`). *(Nota: a remoção de `test_r066_progressive_disclosure_budget.py` e a reconciliação de `test_instruction_budget.py` e `test_sync_execution_protocol_invariants.py` já foram executadas antecipadamente em `T-02`).*
  2. Executar verificação com `DAC_TEST_TIMEOUT=180` exigindo `tests/routing_gate/test_routing_quality_gate.py` 100% verde e `NEW_FAILURES == []` por comparação de nodeids contra `tmp/baseline-governance-audit-failures.txt` nas suítes de `tests/governance_audit/` do lote.
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const base=new Set(fs.readFileSync('tmp/baseline-governance-audit-failures.txt','utf8').split(/\r?\n/).filter(Boolean));const env={...process.env,DAC_TEST_TIMEOUT:'180'};const rg=cp.spawnSync('python',['-m','pytest','tests/routing_gate/test_routing_quality_gate.py','-q'],{stdio:'inherit',env});if(rg.status!==0)process.exit(rg.status||1);const r=cp.spawnSync('python',['-m','pytest','tests/governance_audit/test_governance_smells.py','tests/governance_audit/test_router_agents.py','tests/governance_audit/test_template_sections.py','-q','--tb=no','-rfE'],{encoding:'utf8',env,maxBuffer:32*1024*1024});const out=(r.stdout||'')+'\n'+(r.stderr||'');const cur=[...new Set([...out.matchAll(/^(?:FAILED|ERROR)\s+(tests\/governance_audit\/\S+)/gm)].map(m=>m[1]))];const nf=cur.filter(x=>!base.has(x));if(nf.length||(r.status!==0&&cur.length===0)){console.error('NEW_FAILURES:',nf,out);process.exit(1);}console.log('NEW_FAILURES=[]');"
  ```

### T-14 — Reconciliação de Testes de Governança — Lote B (`source_docs` em Skills/Prompts/Agents)

- **Fase**: Fase 6 — Remoção/Reconciliação de Testes e Novo Sensor de Ausência
- **Executor territorial**: @python-router → @python-arch-advisor → @python-test-engineer (R-055 Q3)
- **Duração estimada**: 5 min
- **`depends_on`**: [`T-13`]
- **`target_files`**:
  - `tests/governance_audit/test_harness_engineering_governance.py`
  - `tests/governance_audit/test_hybrid_model_routing_and_zero_noise_governance.py`
  - `tests/governance_audit/test_plan_conformance_skill_boundaries.py`
  - `tests/governance_audit/test_plan_lessons_harvester_governance.py`
  - `tests/governance_audit/test_planning_doc_template_governance.py`
  - `tests/governance_audit/test_playwright_mcp_frontend_governance.py`
  - `tests/governance_audit/test_pre_hitl_skeptical_plan_gate.py`
  - `tests/governance_audit/test_stack_skills_cross_reference_and_size_outlier.py`
  - `tests/governance_audit/test_telemetry_emission_governance.py`
- **Ações atômicas**:
  1. Remover asserções que exigiam presença de `source_docs`/`source_docs_lazy` nos frontmatters ou em `.index.json`/`catalog.yaml` e limpar citações a `R-066` nas 9 suítes do Lote B (`test_hybrid_model_routing_and_zero_noise_governance.py:94`, `test_plan_conformance_skill_boundaries.py`, `test_playwright_mcp_frontend_governance.py`, `test_plan_lessons_harvester_governance.py:113`, `test_stack_skills_cross_reference_and_size_outlier.py`, `test_telemetry_emission_governance.py`, `test_planning_doc_template_governance.py`, `test_pre_hitl_skeptical_plan_gate.py`, `test_harness_engineering_governance.py`), preservando todas as demais invariantes funcionais de cada suíte e exigindo `NEW_FAILURES == []` contra o baseline de `T-00` (`DAC_TEST_TIMEOUT=180`).
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const base=new Set(fs.readFileSync('tmp/baseline-governance-audit-failures.txt','utf8').split(/\r?\n/).filter(Boolean));const env={...process.env,DAC_TEST_TIMEOUT:'180'};const r=cp.spawnSync('python',['-m','pytest','tests/governance_audit/test_harness_engineering_governance.py','tests/governance_audit/test_hybrid_model_routing_and_zero_noise_governance.py','tests/governance_audit/test_plan_conformance_skill_boundaries.py','tests/governance_audit/test_plan_lessons_harvester_governance.py','tests/governance_audit/test_planning_doc_template_governance.py','tests/governance_audit/test_playwright_mcp_frontend_governance.py','tests/governance_audit/test_pre_hitl_skeptical_plan_gate.py','tests/governance_audit/test_stack_skills_cross_reference_and_size_outlier.py','tests/governance_audit/test_telemetry_emission_governance.py','-q','--tb=no','-rfE'],{encoding:'utf8',env,maxBuffer:32*1024*1024});const out=(r.stdout||'')+'\n'+(r.stderr||'');const cur=[...new Set([...out.matchAll(/^(?:FAILED|ERROR)\s+(tests\/governance_audit\/\S+)/gm)].map(m=>m[1]))];const nf=cur.filter(x=>!base.has(x));if(nf.length||(r.status!==0&&cur.length===0)){console.error('NEW_FAILURES:',nf,out);process.exit(1);}console.log('NEW_FAILURES=[]');"
  ```

### T-15 — Saneamento dos Hooks Git (`.githooks/*`), Limpeza de Referências Residuais `R-066` em Testes (Lote C) e Dry-Run Pré-`T-16`

- **Fase**: Fase 6 — Remoção/Reconciliação de Testes e Novo Sensor de Ausência
- **Executor territorial**: @python-router → @python-arch-advisor → @python-developer + @python-test-engineer (R-055 Q3)
- **Duração estimada**: 5 min
- **`depends_on`**: [`T-14`]
- **`target_files`**:
  - `.githooks/pre-commit`
  - `.githooks/pre-push`
  - `tests/governance_audit/_helpers.py`
  - `tests/governance_audit/test_agent_guardrails_regression.py`
  - `tests/governance_audit/test_anti_manual_user_delegation_governance.py`
  - `tests/governance_audit/test_architectural_blueprint_gate_governance.py`
  - `tests/governance_audit/test_local_project_isolation.py`
  - `tests/governance_audit/test_migration_engine_governance.py`
  - `tests/governance_audit/test_otel_handoff_hydration_governance.py`
  - `tests/governance_audit/test_prompt_synthesis_output_format_governance.py`
  - `tests/governance_audit/test_r064_otel_correlation_fields.py`
  - `tests/governance_audit/test_systemic_reuse_gate.py`
  - `tests/governance_audit/test_universal_plan_materialization_governance.py`
  - `tests/operational_flow/test_git_boundary_gates.py`
  - `tests/operational_flow/test_operational_workflows.py`
- **Ações atômicas**:
  1. Saneamento atômico sincronizado de `.githooks/pre-commit` (linhas 3, 135, 164, 172) e `.githooks/pre-push` (linhas 2, 21) com `tests/operational_flow/test_git_boundary_gates.py`: remover todas as citações a `R-066` nos comentários/mensagens dos hooks (substituindo o prefixo `[R-066]` por `[Instruction Budget]` no gate de linhas de `.githooks/pre-commit` e alinhando `test_pre_commit_blocks_agent_exceeding_instruction_budget` em `test_git_boundary_gates.py` na mesma entrega).
  2. Remover citações textuais residuais a `R-066`/`r066` (docstrings, comentários e mensagens de erro de assert) nos demais 12 arquivos de `tests/governance_audit/` e `tests/operational_flow/` do Lote C sem enfraquecer nenhuma asserção de segurança, isolamento local (`R-043`/`R-044`), telemetria OTel ou materialização universal (`R-064`).
  3. **Dry-Run Obrigatório Pré-`T-16` da Regex Contextual Zero-Hits**: executar varredura em modo dry-run sobre todo `git ls-files` antes de iniciar `T-16`, auditando explicitamente a contagem de falsos positivos aceitos (`CHANGELOG.md` e `docs/plans/**` históricos imutáveis) e exigindo `0` hits residuais fora dessa allowlist.
- **`verification_command` (binário — inclui validação dos hooks + Lote C + Dry-Run obrigatório pré-`T-16`)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const re=/\bsource_docs(?:_lazy|_consumidores)?\b|\bCLAUSE_LAZY_DOCS\b|\bR-066\b|\br066\b|\bSmell\s+2\.31\b|###\s*2\.31\b|\|\s*`?2\.31`?\s*\||(?:bug-triage|adapter-generator|business-rules-extractor|binding-initializer|governance-factory|tech-solution-architect)-progressive-disclosure(?:\.md)?|Progressive Disclosure\s*\(?R-066\)?/;for(const h of ['.githooks/pre-commit','.githooks/pre-push']){if(re.test(fs.readFileSync(h,'utf8'))){console.error('HOOK_HIT:',h);process.exit(1);}}const all=cp.execSync('git ls-files',{encoding:'utf8'}).trim().split(/\r?\n/).filter(f=>fs.existsSync(f));const accepted=[],active=[];for(const f of all){if(!re.test(fs.readFileSync(f,'utf8')))continue;if(f==='CHANGELOG.md'||f.startsWith('docs/plans/'))accepted.push(f);else active.push(f);}console.log('DRY_RUN_PRE_T16_ACCEPTED_FALSE_POSITIVES:',accepted.length);if(active.length){console.error('DRY_RUN_PRE_T16_UNEXPECTED_HITS:',active);process.exit(1);}const base=new Set(fs.readFileSync('tmp/baseline-governance-audit-failures.txt','utf8').split(/\r?\n/).filter(Boolean));const env={...process.env,DAC_TEST_TIMEOUT:'180'};const op=cp.spawnSync('python',['-m','pytest','tests/operational_flow/test_git_boundary_gates.py','tests/operational_flow/test_operational_workflows.py','-q'],{stdio:'inherit',env});if(op.status!==0)process.exit(op.status||1);const r=cp.spawnSync('python',['-m','pytest','tests/governance_audit/test_agent_guardrails_regression.py','tests/governance_audit/test_anti_manual_user_delegation_governance.py','tests/governance_audit/test_architectural_blueprint_gate_governance.py','tests/governance_audit/test_local_project_isolation.py','tests/governance_audit/test_migration_engine_governance.py','tests/governance_audit/test_otel_handoff_hydration_governance.py','tests/governance_audit/test_prompt_synthesis_output_format_governance.py','tests/governance_audit/test_r064_otel_correlation_fields.py','tests/governance_audit/test_systemic_reuse_gate.py','tests/governance_audit/test_universal_plan_materialization_governance.py','-q','--tb=no','-rfE'],{encoding:'utf8',env,maxBuffer:32*1024*1024});const out=(r.stdout||'')+'\n'+(r.stderr||'');const cur=[...new Set([...out.matchAll(/^(?:FAILED|ERROR)\s+(tests\/governance_audit\/\S+)/gm)].map(m=>m[1]))];const nf=cur.filter(x=>!base.has(x));if(nf.length||(r.status!==0&&cur.length===0)){console.error('NEW_FAILURES:',nf,out);process.exit(1);}console.log('DRY_RUN_ZERO_HITS_AND_NEW_FAILURES=[]');"
  ```

### T-16 — Criação do Sensor Determinístico de Ausência (Regex Contextual Restrita) e Varredura Final Zero-Hits

- **Fase**: Fase 6 — Remoção/Reconciliação de Testes e Novo Sensor de Ausência
- **Executor territorial**: @python-router → @python-arch-advisor → @python-test-engineer (R-055 Q3)
- **Duração estimada**: 5 min
- **`depends_on`**: [`T-03`, `T-15`]
- **`target_files`**:
  - `tests/governance_audit/test_source_docs_frontmatter_absence_governance.py`
- **Ações atômicas**:
  1. **Confirmação de Dry-Run Pré-Criação**: confirmar a saída limpa do dry-run de `T-15` sobre `git ls-files` validando que apenas o conjunto registrado de falsos positivos aceitos (`CHANGELOG.md` e `docs/plans/**` históricos imutáveis) apresenta ocorrências históricas antes de materializar o sensor permanente.
  2. Criar `tests/governance_audit/test_source_docs_frontmatter_absence_governance.py` assegurando deterministicamente (com construção programática dos tokens `("source", "_docs")`, `("CLAUSE", "_LAZY_DOCS")`, `("R-", "066")`, `("Smell ", "2.31")` e dos 6 prefixos `*-progressive-disclosure` para que até o próprio arquivo de teste tenha zero match literal):
     - (1) zero frontmatters em `.github/**` contendo `source_docs` ou `source_docs_lazy`;
     - (2) zero ocorrências pela **regex contextual restrita** em todo o repositório rastreado (`git ls-files` existentes em disco) exceto `docs/plans/**` e `CHANGELOG.md`:
       - tokens diretos: `\bsource_docs(?:_lazy|_consumidores)?\b`, `\bCLAUSE_LAZY_DOCS\b`, `\bR-066\b`, `\br066\b`;
       - `2.31` **restrito ao contexto `"Smell 2.31"` e `R-066`**: `(?:\bSmell\s+2\.31\b|###\s*2\.31\b|\|\s*`?2\.31`?\s*\||2\.31[^\n]{0,80}\bR-066\b|\bR-066\b[^\n]{0,80}2\.31)` (evitando falsos positivos em versões SemVer ou decimais genéricos);
       - `progressive-disclosure` **restrito aos 6 nomes de arquivo e cabeçalhos de seção conhecidos**: `(?:bug-triage|adapter-generator|business-rules-extractor|binding-initializer|governance-factory|tech-solution-architect)-progressive-disclosure(?:\.md)?|Progressive Disclosure\s*\(?R-066\)?` (evitando falsos positivos em menções conceituais genéricas);
     - (3) inexistência física dos 6 arquivos `*-progressive-disclosure.md` em `.github/skills/**` e de `tests/governance_audit/test_r066_progressive_disclosure_budget.py`.
  3. Executar com `DAC_TEST_TIMEOUT=180` (`>= 180` no Windows): (a) **testes novos e reconciliados isolados 100% verdes (`EXIT 0`)** (`test_source_docs_frontmatter_absence_governance.py`, `deploy/local-chat-gateway/tests/unit/test_agent_catalog.py`, `test_instruction_budget.py`, `test_sync_execution_protocol_invariants.py`, `tests/routing_gate/`, `tests/operational_flow/`); e (b) **suíte completa `tests/governance_audit/` comparada por nodeids contra `tmp/baseline-governance-audit-failures.txt` exigindo `NEW_FAILURES == []`**.
- **`verification_command` (binário)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const env={...process.env,DAC_TEST_TIMEOUT:'180'};const mustPass=['tests/governance_audit/test_source_docs_frontmatter_absence_governance.py','deploy/local-chat-gateway/tests/unit/test_agent_catalog.py','tests/governance_audit/test_instruction_budget.py','tests/governance_audit/test_sync_execution_protocol_invariants.py','tests/routing_gate/','tests/operational_flow/'];const p1=cp.spawnSync('python',['-m','pytest',...mustPass,'-q'],{stdio:'inherit',env});if(p1.status!==0)process.exit(p1.status||1);const base=new Set(fs.readFileSync('tmp/baseline-governance-audit-failures.txt','utf8').split(/\r?\n/).filter(Boolean));const p2=cp.spawnSync('python',['-m','pytest','tests/governance_audit/','-q','--tb=no','-rfE'],{encoding:'utf8',env,maxBuffer:64*1024*1024});const out=(p2.stdout||'')+'\n'+(p2.stderr||'');const cur=[...new Set([...out.matchAll(/^(?:FAILED|ERROR)\s+(tests\/governance_audit\/\S+)/gm)].map(m=>m[1]))];const nf=cur.filter(x=>!base.has(x));if(nf.length||(p2.status!==0&&cur.length===0)){console.error('NEW_FAILURES:',nf,out);process.exit(1);}console.log('ISOLATED_100_GREEN_AND_NEW_FAILURES=[]');"
  ```

## 6. Matriz de Simetria `allowed_files` ↔ `target_files`, Falsos Positivos Aceitos e Verificação Integrada Final

- **Simetria Estrita (`R-064`)**: O array `allowed_files` no frontmatter YAML deste plano corresponde à **união exata, ordenada por fluxo e sem duplicatas** de todos os `target_files` declarados em `T-00`..`T-16` (incluindo `T-05a`..`T-05f` e confirmação explícita de `.githooks/pre-commit`, `.githooks/pre-push` em `T-15` e `tools/agent_protocol_sync/_execution-protocol-fragment.md`, `tools/agent_protocol_sync/README.md` em `T-01` — **91 entradas simétricas**: zero itens órfãos no frontmatter e zero itens fora de escopo nas tasks).
- **Exclusão Territorial (`R-043`/`R-044`)**: Zero ocorrências de `.github/instructions/local/**` ou `*.local.*`; zero planos históricos de `docs/plans/**` incluídos; `tmp/baseline-governance-audit-failures.txt` listado explicitamente para `T-00` e excluído de `git add`/commit via `.gitignore` (`/tmp/`) e `rollback_plan`.
- **Conjunto Canônico Registrado de Falsos Positivos Aceitos / Exclusões do Sensor Zero-Hits**:
  1. `CHANGELOG.md`: registro histórico auditável de releases anteriores que introduziram `source_docs`/`R-066` e da própria nota de remoção registrada em `T-12`.
  2. `docs/plans/**` (43 artefatos históricos detectados no dry-run + este próprio plano): planos passados sob cláusula de imutabilidade estrita (`R-064`), incluindo os 2 planos históricos com `source_docs` no frontmatter e planos anteriores de ondas de governança/implementação.
  3. **Refinamento Semântico Anti-Falso-Positivo na Regex**: ocorrências numéricas/versões `2.31` fora do contexto `"Smell 2.31"`/cabeçalho `### 2.31`/tabela de smells/`R-066` e menções conceituais genéricas a *progressive disclosure* que não referenciem nenhum dos 6 arquivos `(bug-triage|adapter-generator|business-rules-extractor|binding-initializer|governance-factory|tech-solution-architect)-progressive-disclosure(.md)` nem o marcador de seção `Progressive Disclosure (R-066)`.
- **Dry-Run Obrigatório Antes de `T-16` (Auditoria de Hits Ativos vs Falsos Positivos Aceitos)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const re=/\bsource_docs(?:_lazy|_consumidores)?\b|\bCLAUSE_LAZY_DOCS\b|\bR-066\b|\br066\b|\bSmell\s+2\.31\b|###\s*2\.31\b|\|\s*`?2\.31`?\s*\||(?:bug-triage|adapter-generator|business-rules-extractor|binding-initializer|governance-factory|tech-solution-architect)-progressive-disclosure(?:\.md)?|Progressive Disclosure\s*\(?R-066\)?/;const files=cp.execSync('git ls-files',{encoding:'utf8'}).trim().split(/\r?\n/).filter(f=>fs.existsSync(f));const accepted=[],unexpected=[];for(const f of files){if(!re.test(fs.readFileSync(f,'utf8')))continue;if(f==='CHANGELOG.md'||f.startsWith('docs/plans/'))accepted.push(f);else unexpected.push(f);}console.log('ACCEPTED_FALSE_POSITIVES:',accepted.length);if(unexpected.length){console.error('UNEXPECTED_ACTIVE_HITS:',unexpected);process.exit(1);}console.log('DRY_RUN_PRE_T16_OK');"
  ```
- **Gate Binário Final Pós-`T-16` (Zero-Hits Contextual + Testes Novos Isolados 100% Verdes + `NEW_FAILURES == []` por Nodeid com `DAC_TEST_TIMEOUT=180`)**:
  ```bash
  node -e "const fs=require('fs'),cp=require('child_process');const re=/\bsource_docs(?:_lazy|_consumidores)?\b|\bCLAUSE_LAZY_DOCS\b|\bR-066\b|\br066\b|\bSmell\s+2\.31\b|###\s*2\.31\b|\|\s*`?2\.31`?\s*\||(?:bug-triage|adapter-generator|business-rules-extractor|binding-initializer|governance-factory|tech-solution-architect)-progressive-disclosure(?:\.md)?|Progressive Disclosure\s*\(?R-066\)?/;const files=cp.execSync('git ls-files',{encoding:'utf8'}).trim().split(/\r?\n/).filter(f=>fs.existsSync(f)&&!f.startsWith('docs/plans/')&&f!=='CHANGELOG.md');const bad=[];for(const f of files){const t=fs.readFileSync(f,'utf8');if(re.test(t))bad.push(f);}if(bad.length){console.error('HITS:',bad);process.exit(1);}console.log('ZERO_HITS_OK:',files.length);const env={...process.env,DAC_TEST_TIMEOUT:'180'};const isolated=cp.spawnSync('python',['-m','pytest','tests/governance_audit/test_source_docs_frontmatter_absence_governance.py','deploy/local-chat-gateway/tests/unit/test_agent_catalog.py','tests/governance_audit/test_instruction_budget.py','tests/governance_audit/test_sync_execution_protocol_invariants.py','tests/routing_gate/','tests/operational_flow/','-q'],{stdio:'inherit',env});if(isolated.status!==0)process.exit(isolated.status||1);const base=new Set(fs.readFileSync('tmp/baseline-governance-audit-failures.txt','utf8').split(/\r?\n/).filter(Boolean));const audit=cp.spawnSync('python',['-m','pytest','tests/governance_audit/','-q','--tb=no','-rfE'],{encoding:'utf8',env,maxBuffer:64*1024*1024});const out=(audit.stdout||'')+'\n'+(audit.stderr||'');const cur=[...new Set([...out.matchAll(/^(?:FAILED|ERROR)\s+(tests\/governance_audit\/\S+)/gm)].map(m=>m[1]))];const nf=cur.filter(x=>!base.has(x));if(nf.length||(audit.status!==0&&cur.length===0)){console.error('NEW_FAILURES:',nf,out);process.exit(1);}console.log('GATE_FINAL_PASS: NEW_FAILURES=[]');"
  ```

## 7. Parecer do Revisor Cético Pré-HITL (R-064)

- **Revisor**: `@plan-critic` (R-065) — 2 rounds; Tier 1 determinístico: **PASS**.
- **Veredito**: `PASS_WITH_NITS` — 0 BLOCKER, 0 HIGH, 0 MEDIUM, 2 LOW, 1 NIT.

| ID | Severidade | Achado | Tratamento |
|---|---|---|---|
| LOW1 | LOW | `T-10` prometia paridade de contagens via `sync_docs_counts_and_mermaid.py`, sem exercê-la no `verification_command`. | Aplicado: `verification_command` de `T-10` agora encadeia `python tools/governance_sync/sync_docs_counts_and_mermaid.py --check`. |
| LOW2 | LOW | Risco aceito para o Gate humano: após a remoção de `R-066` não há teto de 300 linhas nem sensor de tamanho dedicado para agents. | **Risco aceito (decisão HITL pendente)**. Mitigação limitada a `test_instruction_budget`. Agents como `governance-factory.agent.md` (268L) tendem a crescer acima de 300L após `T-05a`..`T-05f`. |
| NIT1 | NIT | `T-05a`..`T-05f` não comparavam trechos normativos da referência com o corpo do agent (anti-regressão semântica). | Aplicado: cada `verification_command` compara linhas normativas de `refHead` (NÃO/SEMPRE/PROIBIDO/OBRIGATÓRIO/NUNCA/CRÍTICO/❌/✅) com o corpo do agent (tolerância de 10% de ausências). |

### 7.1 Risco Aceito para o Gate Humano (LOW2)

- Sem teto de 300 linhas e sem sensor de tamanho após a remoção de `R-066`, agents podem crescer sem limite detectável.
- Mitigação existente: apenas `tests/governance_audit/test_instruction_budget.py`.
- Ação exigida do Gate Humano: aceitar explicitamente o risco ou solicitar sensor de tamanho substituto em plano futuro.

