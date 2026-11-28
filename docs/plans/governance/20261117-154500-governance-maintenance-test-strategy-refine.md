---
title: "Plano de Manutenção de Governança — Refinamento Estrutural, Coleta Empírica Read-Only e Alinhamento Contratual de @test-strategy"
status: "DRAFT"
approved: false
author: "@agent-auditor"
materialized_by: "@docs-engineer"
reviewer: "@plan-critic"
plan_type: "governance"
created_at: "2026-11-17"
session_id: "sess-20261117-prompt-synth-01"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wt-20261117-test-strategy-audit-refine"
related-planning-doc: "N/A — plano raiz"
parent_plan_ref: "N/A — plano raiz"
review_tier1: "PASS"
review_verdict: "PASS_WITH_NITS"
review_rounds: 2
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  highs: 0
  mediums: 0
  lows: 2
  nits: 2
  majors: 0
  minors: 2
  summary: "blockers: 0, highs: 0, mediums: 0, lows: 2, nits: 2 (saneados na persistência pré-HITL)"
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@agent-auditor"
allowed_files:
  - ".a2a/agentcards/test-strategy.agentcard.json"
  - ".github/agents/catalog.yaml"
  - ".github/agents/test-strategy.agent.md"
---

# Plano de Manutenção de Governança — Refinamento de `@test-strategy` (`G-01` a `G-10`)

## 1. Contexto, Objetivo e Escopo (R-001 / YAGNI R-011)

### 1.1. Rastreabilidade do Fluxo (`correlation_context`)

| Campo | Valor |
|---|---|
| `workflow_id` | `WORKFLOW-GOVERNANCE-MAINTENANCE` (Etapa 2 — Materialização Física `DRAFT`) |
| `session_id` | `sess-20261117-prompt-synth-01` |
| `workflow_trace_id` | `wt-20261117-test-strategy-audit-refine` |
| `author` (Etapa 1 — Diagnóstico Read-Only) | `@agent-auditor` |
| `materialized_by` (Etapa 2 — Persistência R-064) | `@docs-engineer` |
| `reviewer` (Etapa 3 — Gate Cético Pré-HITL R-064/R-065) | `@plan-critic` |
| Executor pós-HITL (Etapa 5 — apenas após `APPROVED`) | `@governance-maintainer` |

### 1.2. Objetivo da Mudança

Refinar o contrato operacional, o manifesto de ferramentas (`tools:`), a descoberta empírica read-only em lote, o contrato dual de saída e o mapeamento de delegação por stack do agente folha consultivo `.github/agents/test-strategy.agent.md`, sincronizando simultaneamente sua entrada em `.github/agents/catalog.yaml` e seu Agent Card A2A em `.a2a/agentcards/test-strategy.agentcard.json` para sanar os 10 achados (`G-01` a `G-10`) diagnosticados pelo `@agent-auditor` na Etapa 1.

### 1.3. Fronteira de Escopo e Não-Escopo

- **Escopo incluído (Onda 1 — Governança Declarativa via `@governance-maintainer`)**:
  - Edição cirúrgica de `.github/agents/test-strategy.agent.md` (`156` linhas atuais) cobrindo `G-01` a `G-10`.
  - Sincronização atômica da entrada `test-strategy` em `.github/agents/catalog.yaml` e em `.a2a/agentcards/test-strategy.agentcard.json` (removendo `run_subagent`, removendo `context-mode/ctx_execute` residual e duplicado, adicionando `ask_questions` e `vscode/memory` conforme manifesto canônico de 8 tools, e alinhando `related_skills` / `skills`).
- **Não-Escopo explícito (Fronteira R-001 / R-055)**:
  - **Proibido alterar código Python (`tests/**/*.py`, `tools/**/*.py`) nesta execução**: qualquer criação ou evolução de testes de regressão em `tests/governance_audit/` pertence obrigatoriamente a uma **Onda 2 desacoplada** roteada via `@agent-router` → `@python-router` → `@python-arch-advisor` → `@python-developer` / `@python-test-engineer`.
  - **Proibido alterar workflows globais (`workflow-*.md`, `routing-graph.yaml`)**: o grafo de roteamento já contempla corretamente os dois fluxos de `test-strategy` (`WF4_TEST_STRATEGY_GATEWAY` e `DOMAIN_TEST_STRATEGY_CONSULT`); o gap reside exclusivamente na especificação interna do agente e no seu espelho em `catalog.yaml`.
  - **Refatoração em massa de peers `GATHER_ONLY`**: mapeada integralmente na Seção 2 (Portão R-055) para decisão informada de ondas futuras, evitando inflar o Blast Radius desta intervenção focada em `@test-strategy`.

---

## 2. Análise de Causa Raiz Upstream (`T2-RCA`) e Portão de Reúso Sistêmico (R-055)

### 2.1. `Q0` — Causa Raiz Upstream (`T2-RCA`)

A inspeção cruzada entre `.github/agents/test-strategy.agent.md`, `.github/agents/catalog.yaml` e o histórico recente de governança (`docs/plans/governance/20261117-120000-governance-maintenance-ctx-execute-profile-revisao.md`) evidencia três causas raízes convergentes:

1. **Migração parcial de perfil `GATHER_ONLY` sem sincronização de `catalog.yaml`**: quando `test-strategy` foi reclassificado para o perfil `GATHER_ONLY` (remoção de `context-mode/ctx_execute` em favor de `context-mode/ctx_batch`), o frontmatter de `test-strategy.agent.md` (`L8`) foi atualizado mas manteve `run_subagent` e 4 ferramentas administrativas de diagnóstico do MCP (`ctx_stats`, `ctx_doctor`, `ctx_upgrade`, `ctx_purge`), enquanto `.github/agents/catalog.yaml` permaneceu estagnado com `run_subagent` e **duas entradas duplicadas** de `context-mode/ctx_execute`.
2. **Evolução assíncrona entre a skill lazy R-064/R-066 e o prompt do agente**: o template canônico `.github/skills/test-coverage-governance/references/plan-template-test-strategy.md` e a referência `coverage-calculation-and-reporting.md` evoluíram para o modelo R-064/R-066 (`plan_type: "test-strategy"` em `docs/plans/test-strategy/` + Progressive Disclosure via `source_docs_lazy`), porém `test-strategy.agent.md` manteve um contrato de saída único legado, `source_docs` eager inflado (13 entradas, `source_docs_lazy` ausente: `false`) e linhas finais com duplicação textual.
3. **Ausência de protocolo operacional de descoberta empírica no Passo 2**: embora o agente possua `ctx_batch`, `grep_search`, `file_search` e `list_dir`, seu Passo 2 não prescreve comandos concretos de inspeção Git read-only, descoberta da topologia real de runners/CI/relatórios de cobertura nem consumo de blast radius (`@codegraph-engine`), induzindo planos abstratos desconectados da suíte real do repositório-alvo.

### 2.2. `Q1` — Varredura Sistêmica de Peers `GATHER_ONLY` (Mesma Classe)

Foram inspecionados programaticamente todos os **24** agentes do repositório que operam com `context-mode/ctx_batch` e sem `context-mode/ctx_execute` (perfil `GATHER_ONLY`):

| Agente Peer | Caminho | Status `G-01` (`run_subagent`) | Status `G-02` (`catalog.yaml`) | Tools Admin MCP (`G-09`) | `source_docs_lazy` (`G-09`) |
|---|---|---|---|---|---|
| `@adr-sentinel` | `.github/agents/adr-sentinel.agent.md` | Não (FM `run_subagent`: Sim; proibição no corpo: Não) | Drift (cat `ctx_execute`=true, dup=true) | 0 tools admin | Não |
| `@database-arch-advisor` | `.github/agents/backend/database/database-arch-advisor.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Não listado em `catalog.yaml` | 0 tools admin | Não |
| `@ejb-arch-advisor` | `.github/agents/backend/ejb/ejb-arch-advisor.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Não listado em `catalog.yaml` | 0 tools admin | Não |
| `@python-arch-advisor` | `.github/agents/backend/python/python-arch-advisor.agent.md` | Não (FM `run_subagent`: Sim; proibição no corpo: Não) | Não listado em `catalog.yaml` | 0 tools admin | Não |
| `@spring-boot-arch-advisor` | `.github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Não listado em `catalog.yaml` | 0 tools admin | Não |
| `@spring-reactive-arch-advisor` | `.github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Não listado em `catalog.yaml` | 0 tools admin | Não |
| `@struts-arch-advisor` | `.github/agents/backend/struts/struts-arch-advisor.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Não listado em `catalog.yaml` | 0 tools admin | Não |
| `@bug-triage` | `.github/agents/bug-triage.agent.md` | Não (FM `run_subagent`: Sim; proibição no corpo: Não) | Drift (cat `ctx_execute`=false, dup=false) | 0 tools admin | Não |
| `@code-review` | `.github/agents/code-review.agent.md` | Não (FM `run_subagent`: Sim; proibição no corpo: Não) | Drift (cat `ctx_execute`=true, dup=true) | 0 tools admin | Não |
| `@code-style-enforcer` | `.github/agents/code-style-enforcer.agent.md` | Não (FM `run_subagent`: Sim; proibição no corpo: Não) | Drift (cat `ctx_execute`=true, dup=true) | 0 tools admin | Não |
| `@compliance-guardrails` | `.github/agents/compliance-guardrails.agent.md` | Não (FM `run_subagent`: Sim; proibição no corpo: Não) | Drift (cat `ctx_execute`=true, dup=true) | 0 tools admin | Não |
| `@debugger` | `.github/agents/debugger.agent.md` | Não (FM `run_subagent`: Sim; proibição no corpo: Não) | Drift (cat `ctx_execute`=true, dup=true) | 0 tools admin | Não |
| `@deep-search` | `.github/agents/deep-search.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Drift (cat `ctx_execute`=true, dup=true) | 0 tools admin | Não |
| `@devops-engineer` | `.github/agents/devops-engineer.agent.md` | Não (FM `run_subagent`: Sim; proibição no corpo: Não) | Drift (cat `ctx_execute`=true, dup=true) | 0 tools admin | Não |
| `@feature-planner` | `.github/agents/feature-planner.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Drift (cat `ctx_execute`=false, dup=false) | 0 tools admin | Não |
| `@angular-arch-advisor` | `.github/agents/frontend/angular/angular-arch-advisor.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Não listado em `catalog.yaml` | 0 tools admin | Não |
| `@react-arch-advisor` | `.github/agents/frontend/react/react-arch-advisor.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Não listado em `catalog.yaml` | 0 tools admin | Não |
| `@plan-critic` | `.github/agents/plan-critic.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Drift (cat `ctx_execute`=false, dup=false) | 0 tools admin | Não |
| `@pr-gatekeeper` | `.github/agents/pr-gatekeeper.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Drift (cat `ctx_execute`=false, dup=false) | 0 tools admin | Não |
| `@repo-hygiene-auditor` | `.github/agents/repo-hygiene-auditor.agent.md` | Não (FM `run_subagent`: Sim; proibição no corpo: Não) | Drift (cat `ctx_execute`=true, dup=true) | 0 tools admin | Não |
| `@requirements-analyst` | `.github/agents/requirements-analyst.agent.md` | Não (FM `run_subagent`: Sim; proibição no corpo: Não) | Drift (cat `ctx_execute`=false, dup=false) | 0 tools admin | Não |
| `@runtime-verifier` | `.github/agents/runtime-verifier.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Drift (cat `ctx_execute`=false, dup=false) | 1 tools admin | Não |
| `@security-reviewer` | `.github/agents/security-reviewer.agent.md` | Não (FM `run_subagent`: Sim; proibição no corpo: Não) | Drift (cat `ctx_execute`=true, dup=true) | 0 tools admin | Não |
| `@test-strategy` | `.github/agents/test-strategy.agent.md` | Sim (FM `run_subagent`: Sim; proibição no corpo: Sim) | Drift (cat `ctx_execute`=true, dup=true) | 4 tools admin | Não |

**Conclusão `Q1`**: a anomalia `G-02` (resíduo de `ctx_execute` / dessincronização em `catalog.yaml`) e a presença das 4 tools administrativas (`ctx_stats`, `ctx_doctor`, `ctx_upgrade`, `ctx_purge`) também aparecem em outros peers `GATHER_ONLY`. Contudo, para respeitar o princípio de Escopo Mínimo Seguro (R-001) e isolamento de falha (OWASP ASI08), este plano corrige integralmente `@test-strategy` (que possui ainda gaps específicos de domínio `G-03` a `G-10`) e registra a recomendação formal de uma onda dedicada de higienização de catálogo/tools para os demais peers `GATHER_ONLY`.

### 2.3. `Q2` — Templates e Fontes Geradoras SSOT

- **Templates verificados**:
  - `.github/agents/templates/`: `agent-template.md`, `operational-agent.md`, `research-agent.md`, `router-agent.md`
  - `.github/skills/governance-factory-patterns/references/`: `artifact-specs-and-stack-topology.md`, `workflow-invariants.md`
  - `.a2a/agentcards/test-strategy.agentcard.json`: `presente`
- **Diagnóstico `Q2`**: os templates base em `.github/agents/templates/` definem esqueletos genéricos para agentes operacionais, enquanto a regra canônica de perfis `GATHER_ONLY` vs `SANDBOX_EXEC` já está normatizada em `test_ctx_execute_capability_profile.py` e nas referências de `governance-factory-patterns`. Não há gerador automático sobrescrevendo `test-strategy.agent.md`; logo, a correção direta em `test-strategy.agent.md` + `catalog.yaml` não sofrerá reversão por codegen.

### 2.4. `Q3` — Invariantes e Cobertura na Suíte `pytest` (`tests/governance_audit/`)

A varredura estática sobre `tests/governance_audit/*.py` (82 módulos) e `tools/*.py` (0 scripts) mapeou as seguintes funções de teste correlatas:

| Arquivo e Linha | Teste / Validador | Escopo Validado |
|---|---|---|
| `tests/governance_audit/test_agent_guardrails_regression.py:183` | `test_score_3_executor_guardrails(all_agents)` | governança geral |
| `tests/governance_audit/test_agent_guardrails_regression.py:197` | `test_agency_score_matrix_and_cross_references_and_r066_budget()` | governança geral |
| `tests/governance_audit/test_agent_model_tier_governance.py:77` | `test_deve_bloquear_modelo_premium_sem_excecao_documentada_em_agents() -> None` | `run_subagent` |
| `tests/governance_audit/test_agent_model_tier_governance.py:114` | `test_deve_validar_que_agentes_com_excecao_premium_possuem_justificativa_formal() -> None` | `run_subagent` |
| `tests/governance_audit/test_agent_model_tier_governance.py:137` | `test_deve_falhar_quando_novo_agente_operacional_declarar_modelo_opus_sem_excecao(tmp_path: Path) -> None` | `run_subagent` |
| `tests/governance_audit/test_angular_consolidation_governance.py:41` | `test_angular_directory_file_count_and_composition()` | `catalog.yaml` |
| `tests/governance_audit/test_angular_consolidation_governance.py:53` | `test_angular_catalog_triadic_structure()` | `catalog.yaml` |
| `tests/governance_audit/test_anti_manual_user_delegation_governance.py:40` | `test_r057_declared_in_copilot_instructions()` | governança geral |
| `tests/governance_audit/test_anti_manual_user_delegation_governance.py:50` | `test_smell_2_25_cataloged_in_governance_audit_patterns()` | governança geral |
| `tests/governance_audit/test_anti_manual_user_delegation_governance.py:60` | `test_templates_declare_anti_manual_user_delegation()` | governança geral |
| `tests/governance_audit/test_anti_manual_user_delegation_governance.py:78` | `test_canonical_analytical_agents_declare_anti_manual_user_delegation()` | governança geral |
| `tests/governance_audit/test_catalog_agents_referenced_in_canonical_workflows.py:31` | `test_catalog_and_workflows_files_exist()` | `catalog.yaml` |
| `tests/governance_audit/test_catalog_agents_referenced_in_canonical_workflows.py:37` | `test_all_catalog_agents_referenced_in_workflows_or_documented_exceptions()` | `catalog.yaml` |
| `tests/governance_audit/test_catalog_agents_referenced_in_canonical_workflows.py:65` | `test_bootstrap_exception_agents_documented_in_workflows()` | `catalog.yaml` |

**Verificações determinísticas confirmadas contra o código-fonte de `tests/governance_audit/`**:
1. **`test_ctx_execute_capability_profile.py`**: classifica `test-strategy` em `GATHER_ONLY` (confirmado na constante `GATHER_ONLY`), exigindo **ausência** de `context-mode/ctx_execute` e **presença** de `context-mode/ctx_batch`. **Nenhum teste** exige que `ctx_stats`, `ctx_doctor`, `ctx_upgrade` ou `ctx_purge` estejam presentes em `test-strategy` (`testRequiresAdminTools = false`).
2. **`_helpers.py` e `test_agent_guardrails_regression.py`**: a referência factual a `test-strategy` em `tests/governance_audit/_helpers.py` (`TRANSVERSAL_SCORE_0_PLANNERS: tuple[str, ...]`, linhas `L229–L235`, entrada `"test-strategy"` na `L232`) e as asserções em `tests/governance_audit/test_agent_guardrails_regression.py` validam guardrails de read-only e materialização pós-plano R-064; **nenhum teste** obriga um agente folha consultivo proibido de delegar no corpo a manter `run_subagent` no frontmatter. Pelo contrário, remover `run_subagent` elimina a contradição semântica entre manifesto YAML e corpo normativo (OWASP ASI02 — Least-Privilege Tool Confinement).
3. **Rota obrigatória para novos testes Python (`Q3` / R-055)**: caso se deseje adicionar um teste automatizado de paridade estrita `tools:` (`.agent.md` ↔ `catalog.yaml`) ou de proibição de `ctx_purge`/`ctx_upgrade` em agentes de domínio em `tests/governance_audit/`, essa entrega **NÃO** pode ser executada por `@governance-maintainer`; deverá ser despachada em **Onda 2** via `@agent-router` → `@python-router` → `@python-arch-advisor` → `@python-developer` / `@python-test-engineer`.

---

- **Invariantes Verificadas da Suíte `tests/governance_audit/` sobre `tools:` e Protocolo**:
  - `tests/governance_audit/test_context_mode_precedence_governance.py::test_eligible_53_agents_declare_ctx_resume_index_search`: exige que todos os 53 agentes elegíveis (incluindo `test-strategy`) declarem obrigatoriamente `context-mode/ctx_resume`, `context-mode/ctx_index` e `context-mode/ctx_search` — razão pela qual `context-mode/ctx_resume` **DEVE ser mantida**.
  - `tests/governance_audit/test_context_mode_v2_tool_names.py`: proíbe estritamente nomes legados v1 (`ctx_fetch_and_index`, `ctx_execute_file`, `ctx_batch_execute`); na v2, `context-mode/ctx_index` já cobre URLs nativamente — razão pela qual `context-mode/ctx_fetch_and_index` **NÃO deve ser adicionada** (resultando em exatamente **8 tools** finais: `grep_search`, `file_search`, `list_dir`, `ask_questions`, `context-mode/ctx_index`, `context-mode/ctx_search`, `context-mode/ctx_batch`, `context-mode/ctx_resume`).
  - `tests/governance_audit/test_sync_execution_protocol_invariants.py` e `tools/agent_protocol_sync/sync_execution_protocol.py`: governam canonicamente o bloco `<execution_protocol>...</execution_protocol>` (incluindo o item 6 padrão de telemetria `[HANDOFF]` na linha 145 de `.github/agents/test-strategy.agent.md`), que **DEVE permanecer intacto (verbatim)**.

## 3. Especificação Detalhada das Intervenções (`G-01` a `G-10`)

### 3.1. Bloco P0 — Manifesto `tools:`, Paridade `catalog.yaml` + `agentcard.json` e Higiene R-066 (`G-01`, `G-02`, `G-09`)

#### Estado Atual Verificado
- **`.github/agents/test-strategy.agent.md` (`L8`)**:
  - `tools:` atual (13 itens): `[grep_search, file_search, list_dir, ask_questions, run_subagent, context-mode/ctx_index, context-mode/ctx_search, context-mode/ctx_batch, context-mode/ctx_stats, context-mode/ctx_doctor, context-mode/ctx_upgrade, `context-mode/ctx_purge`]`.
  - Contradição interna (`G-01`): declara `run_subagent` no frontmatter, mas proíbe invocação de subagentes no corpo (`L31: 2. **Fluxo 2 (Consulta Interna por Domínio)**: Consultado internamente pelos routers de domínio (`@angular-router`, `@spring-boot-router`, `@spring-reactive-router`, etc.) via `run_subagent` para retornar cenários prioritários antes da criação de testes por seus test-writers. | L133: - **Cadeia Pós-Plano Obrigatória (R-064 + R-065 / Flat Delegation R-037)**: Este agente é 100% Read-Only (R-025) e proibido de invocar `run_subagent`. O `@docs-engineer` é o **Agente Materializador Canônico Único** dos planos técnicos R-064 (`materialized_by: "@docs-engineer"`, `reviewer: "@plan-critic"`, `status: "DRAFT"`, `approved: false`). Ao concluir um plano/blueprint em memória (**Modo Planejamento/Blueprint**), retorna ao router com `motivo: "plano_materializacao_pendente"` (`plan_gate_status: "pending_materialization"`) para que o `@agent-router` acione `@docs-engineer` (`status: "DRAFT"`) → `@plan-critic` (`review_verdict: "PASS" | "PASS_WITH_NITS"`, teto 2x R-065) → Gate Humano (`ask_questions`) → executor (somente após `status: "APPROVED"` e `approved: true` em `active_plan_ref`). No **Modo Consultivo (Q&A arquitetural puro sem geração de plano)**, encerra sem materialização nem `@plan-critic` (R-060). | L145: 6. **Emissão Obrigatória de Telemetria de Handoff (R-042 / handoff-governance § 2.4)**: a cada chamada real de `run_subagent`, emitir compulsoriamente um evento `telemetry_entry` (tag `[HANDOFF]`) via `ctx_index`, incluindo `session_id` (reaproveitado do `sessionStart` do hook `context-mode`) e `sequence_index` (ordenação determinística dentro da sessão). | L146: - **`CLAUSE_OTEL_PASSTHROUGH` (Routers)**: Todo roteador (`@agent-router` e domain routers) DEVE repassar inalterado o envelope `correlation_context` (`session_id`, `workflow_id`, `workflow_trace_id`, `active_plan_ref` / `"N/A — pré-plano"`, `parent_plan_ref` e `handoff_summary` declarativo <= 5 linhas / 500 chars) em 100% das chamadas `run_subagent`, preservando o `@agent-router` sem `context-mode` (R-054) e sem hidratação no roteador (Smell 2.23).`).
  - Excesso de privilégio MCP (`G-09`): inclui `context-mode/ctx_stats`, `context-mode/ctx_doctor`, `context-mode/ctx_upgrade` e `context-mode/ctx_purge` (utilitários operacionais/destrutivos de manutenção do servidor MCP, alheios ao domínio de estratégia de testes).
  - `source_docs` atual (13 itens eager, sem `source_docs_lazy`):
    - `.github/skills/task-decomposition-patterns/SKILL.md`
    - `.github/skills/confidence-fallback-policy/SKILL.md`
    - `.github/skills/context-mode/SKILL.md`
    - `.github/skills/mermaid-diagrams/SKILL.md`
    - `.github/skills/efficient-batch-code-modification/SKILL.md`
    - `.github/skills/structured-intake-patterns/SKILL.md`
    - `.github/skills/handoff-governance/SKILL.md`
    - `.github/skills/agent-contracts/SKILL.md`
    - `.github/skills/test-coverage-governance/SKILL.md`
    - `.github/skills/agent-evals-lab/SKILL.md`
    - `docs/plans/README.md`
    - `CLAUDE.md`
    - `.github/copilot-instructions.md`
- **`.github/agents/catalog.yaml` (bloco `test-strategy`)**:
  - `tools:` atual (10 itens): `[grep_search, file_search, list_dir, get_errors, run_subagent, context-mode/ctx_execute, context-mode/ctx_index, context-mode/ctx_search, context-mode/ctx_batch, context-mode/ctx_execute]` — contém `run_subagent` e **duas ocorrências** residuais de `context-mode/ctx_execute`, além de omitir `ask_questions` e `context-mode/ctx_resume`.

#### Estado Alvo Planejado (100% Sincronizado entre `.agent.md`, `catalog.yaml` e `.a2a/agentcards/test-strategy.agentcard.json`)
1. **Lista canônica `tools:` de `@test-strategy` (8 ferramentas — Least Privilege ASI02 + `GATHER_ONLY`)**:
   - `grep_search`
   - `file_search`
   - `list_dir`
   - `get_errors`
   - `ask_questions`
   - `context-mode/ctx_batch`
   - `context-mode/ctx_search`
   - `context-mode/ctx_index`
   - `context-mode/ctx_resume`
   *(Removidos: `run_subagent`, `context-mode/ctx_stats`, `context-mode/ctx_doctor`, `context-mode/ctx_upgrade`, `context-mode/ctx_purge`; e em `catalog.yaml` removidas ambas as ocorrências residuais de `context-mode/ctx_execute` e `run_subagent`).*
2. **Sincronização de `related_skills` em `catalog.yaml`**: incluir `test-coverage-governance` e `plan-conformance-patterns` ao lado de `context-mode` e `agent-contracts`.
3. **Progressive Disclosure R-066 (`source_docs` + `source_docs_lazy` em `test-strategy.agent.md`)**:
   - Manter em `source_docs` (eager) apenas os documentos nucleares sempre necessários na ativação:
     - `AGENTS.md`
     - `.github/copilot-instructions.md`
     - `.github/agents/workflows/invariantes-e-protocolos.md`
     - `.github/skills/test-coverage-governance/SKILL.md`
     - `.github/skills/agent-contracts/SKILL.md`
   - Mover referências pesadas/condicionais para `source_docs_lazy` (carregadas sob demanda conforme modo `WF4_TEST_STRATEGY_GATEWAY` ou cálculo de cobertura):
     - `.github/skills/test-coverage-governance/references/plan-template-test-strategy.md`
     - `.github/skills/test-coverage-governance/references/coverage-calculation-and-reporting.md`
     - `.github/skills/plan-conformance-patterns/references/plan-frontmatter-r064.md`
     - `.github/skills/handoff-governance/SKILL.md`

---

- **Sincronização A2A (`.a2a/agentcards/test-strategy.agentcard.json`)**: Atualizar `tools` (removendo `"run_subagent"` e as duas entradas `"context-mode/ctx_execute"`, alinhando às 8 ferramentas canônicas read-only/interativas) e `skills` (alinhando à lista `related_skills` de `catalog.yaml`), preservando 100% de paridade verificada por `tests/governance_audit/test_a2a_agentcards_parity.py` e `tests/governance_audit/test_a2a_agentcard_compliance.py`.

- **Preservação Integral (Verbatim) de `<execution_protocol>...</execution_protocol>`**: O bloco `<execution_protocol>...</execution_protocol>` de `.github/agents/test-strategy.agent.md` (incluindo o item 6 padrão de telemetria `[HANDOFF]` na linha 145) é governado e sincronizado canonicamente por `tools/agent_protocol_sync/sync_execution_protocol.py` (validado por `tests/governance_audit/test_sync_execution_protocol_invariants.py`) e **DEVE ser preservado intacto (verbatim)**, eliminando qualquer risco de divergência com o sincronizador de protocolo ou de texto órfão.

### 3.2. Bloco P1 — Protocolo de Coleta Empírica Read-Only em Lote Único no Passo 2 (`G-03`, `G-04`, `G-05`)

Atualizar o **Passo 2 (Coleta Empírica e Mapeamento de Superfície de Risco)** em `.github/agents/test-strategy.agent.md` para obrigar uma coleta determinística em **chamada consolidada `ctx_batch`** (respeitando o Protocolo Plan-Then-Batch R-059 e teto ≤ 5 turnos R-060, sem comandos mutáveis):

1. **Inspeção Git Read-Only de Mudanças Locais / Branch / PR (`G-03`)**:
   - Quando a demanda envolver código em andamento, revisão de PR, regressão ou validação pré-merge, executar no lote `ctx_batch`:
     - `git --no-pager status --short`
     - `git --no-pager diff --stat`
     - `git --no-pager diff <base>...HEAD --stat` (quando houver branch base identificável)
     - `git --no-pager log --oneline -5`
   - Objetivo: ancorar a matriz de risco exatamente nos arquivos/módulos alterados, distinguindo lógica de negócio crítica de arquivos triviais/configuração.
2. **Descoberta Obrigatória da Topologia Real de Testes e Cobertura (`G-04`)**:
   - Proibir recomendação genérica de ferramentas sem antes descobrir a infraestrutura real do `[PROJETO-ALVO]` no mesmo lote `ctx_batch` / `file_search` / `grep_search`:
     - **Runners e manifestos**: `package.json` (scripts `test*`, Vitest, Jest, Playwright, Cypress), `pyproject.toml` / `pytest.ini` / `tox.ini` (`pytest`, `coverage.py`), `pom.xml` / `build.gradle` (JUnit 4/5, Surefire, Failsafe, JaCoCo, Testcontainers).
     - **Pipelines CI**: `.github/workflows/*.yml`, `Jenkinsfile`, `azure-pipelines.yml` ou equivalente para identificar quais gates rodam de fato no CI.
     - **Convenções, fixtures e mocks existentes**: localização real das pastas de teste, utilitários de fábrica/builders, bancos in-memory/containers e helpers de contrato já adotados pelo projeto.
     - **Artefatos de cobertura existentes**: inspeção read-only de relatórios já gerados (`coverage/coverage-final.json`, `coverage/lcov.info`, `target/site/jacoco/jacoco.xml`, `coverage.xml`, relatórios JUnit XML) com vínculo explícito às regras de interpretação de `.github/skills/test-coverage-governance/references/coverage-calculation-and-reporting.md` (Line, Branch e Method Coverage — nunca inventando percentuais não medidos).
3. **Blast Radius e Impacto Cruzado em Monorepo (`G-05`)**:
   - Consumir prioritariamente o grafo de dependentes/símbolos já fornecido no `handoff_summary` (emitido por `@codegraph-engine` como co-agente prévio ou pelo router de domínio, conforme `routing-graph.yaml`).
   - Quando ausente no `handoff_summary`, executar busca consolidada em lote (`grep_search` / `ctx_batch`) de importadores diretos, contratos públicos compartilhados (DTOs, schemas OpenAPI/JSON, eventos, pacotes internos do monorepo) para dimensionar os testes de integração/contrato proporcionais ao raio de impacto.

---

### 3.3. Bloco P1 — Contrato Dual de Saída, Separação Código vs Critérios, Regra R-027 e Higiene Textual (`G-06`, `G-10`)

1. **Contrato Dual de Saída alinhado ao `routing-graph.yaml` e ao R-064 (`G-06`)**:
   Explicitar na seção **Formato / Contrato de Saída** dois modos mutuamente exclusivos determinados pelo envelope de entrada:
   - **Modo A — `DOMAIN_TEST_STRATEGY_CONSULT` (Consulta Tática / Fluxo TDD de Router de Domínio)**:
     - Quando acionado como consulta interna rápida por um domain router antes da codificação (ou Q&A consultivo puro do usuário, isento de R-064): emitir resposta inline enxuta contendo Matriz de Risco, Cenários Críticos (`Dado/Quando/Então` + partições/limites), Seams/Mocks recomendados e Comandos Canônicos verificados — **sem** acionar persistência em `docs/plans/test-strategy/`.
   - **Modo B — `WF4_TEST_STRATEGY_GATEWAY` / Planejamento Formal de Estratégia de Testes (R-064)**:
     - Quando acionado no workflow formal de planejamento ou solicitação explícita de plano de testes: estruturar o artefato estritamente segundo `.github/skills/test-coverage-governance/references/plan-template-test-strategy.md` (incluindo frontmatter YAML R-064 completo com `plan_type: "test-strategy"`, `status: "DRAFT"`, `approved: false`, `author: "@test-strategy"`, `allowed_files` restrito aos arquivos de teste-alvo, Matriz de Cobertura por Risco, Metas e Seams, Cenários por Camada, Ferramentas/Comandos, **Alternativas Rejeitadas** e Critério de Pronto) e retornar ao `@agent-router` com `motivo: "plano_materializacao_pendente"` (`plan_gate_status: "pending_materialization"`) para materialização física em `docs/plans/test-strategy/<AAAAMMDD-HHMMSS>-<slug>.md` por `@docs-engineer` → revisão cética por `@plan-critic` (§ 10.7) → Gate HITL.
2. **Separação Estrita entre Código Executável (Proibido) e Critérios Comportamentais Verificáveis (Obrigatórios) (`G-06`)**:
   - **Proibido**: escrever código executável de teste (`describe(...)`, `it(...)`, `def test_...()`, `@Test void ...`, implementações de mocks/stubs ou diffs de código).
   - **Obrigatório**: especificar **critérios comportamentais verificáveis** via cláusulas `Dado / Quando / Então`, partições de equivalência, análise de valores-limite, invariantes de estado/contrato e oráculos de asserção observáveis (status HTTP, payload de erro, efeitos colaterais em banco/eventos, idempotência).
3. **Governança de `ask_questions` sob R-027 (`G-10`)**:
   - Acionar `ask_questions` apenas após esgotar 1 ciclo de auto-reparo/hidratação (`CLAUSE_CONTEXT_HYDRATION`) quando restar ambiguidade real de escopo ou apetite de risco: 1–4 perguntas, `header` ≤ 25 caracteres, `allowFreeformInput: true`, 2–4 opções genuínas sem espantalhos, `description` obrigatório no formato `[Consequência prática + Trade-off/quando escolher]` e 1ª opção marcada como `(Recomendado)`.
4. **Eliminação de Duplicação Textual (`G-10`)**:
   - Remover a repetição/redundância identificada na seção final de `test-strategy.agent.md` nas linhas `L128–L133` — especificamente entre `L128` (``- `related-planning-doc` (caminho do plano de Gate 1 em `docs/plans/<tipo>/` ou `"N/A — plano raiz"`)``), `L129` (``- **Subpasta Canônica Alvo**: `docs/plans/test-strategy/` (padrão `docs/plans/test-strategy/<AAAAMMDD-HHMMSS>-<workflow>-<slug>.md`).``), `L130` (`Handoff Obrigatório de Materialização Física` para `@docs-engineer` com `motivo: "plano_materializacao_pendente"` e `plan_gate_status: "pending_materialization"`), `L131` (`Regra Específica de Fluxo` repetindo o handoff de persistência física para `@docs-engineer` antes do Gate R-064) e `L133` (`Cadeia Pós-Plano Obrigatória (R-064 + R-065 / Flat Delegation R-037)`) —, consolidando as diretrizes de materialização e anti-padrões sem repetição de regras.

---

### 3.4. Bloco P2 — Os 6 Cenários Práticos, Tabela de Fronteiras e Cobertura das 8 Stacks em "Quando Delegar" (`G-07`, `G-08`, `G-09`)

1. **Mapeamento dos 6 Cenários Práticos de Atuação (`G-07`)**:
   Adicionar tabela normativa orientando o foco analítico de `@test-strategy` para cada cenário:

   | Cenário de Atuação | Foco Principal da Estratégia | Evidência Empírica Prioritária | Camadas Priorizadas |
   |---|---|---|---|
   | **1. Diff / PR Regression** | Validar linhas/branches tocadas e dependentes diretos no blast radius | `git diff`, grafo de importadores, cobertura das branches alteradas | Unitário focado + Integração nos seams tocados |
   | **2. TDD Pré-Feature** | Derivar contratos verificáveis e casos de borda antes da implementação | Plano de requisitos/feature (`active_plan_ref`), contratos de domínio | Unitário de domínio + Contrato de API/Componente |
   | **3. Characterization / Legado** | Capturar comportamento atual como rede de segurança antes de refatorar | Pontos de entrada/saída estáveis (seams de Feathers), logs/fixtures reais | Testes de caracterização / Golden Master / Integração |
   | **4. Breaking Changes de Contrato API** | Detectar quebras de retrocompatibilidade (schemas, status, headers, eventos) | Especificações OpenAPI/JSON Schema, consumidores no monorepo | Testes de Contrato (Consumer/Provider) + Integração HTTP |
   | **5. Regressão Pós-Incidente** | Transformar a causa raiz de bug/incidente em caso determinístico anti-recorrência | Relatório de `@bug-triage` (`docs/plans/bug-triage/`), stack trace/input gatilho | Teste reprodutor mínimo na menor camada capaz de provar a falha |
   | **6. Fechamento de Gaps de Cobertura / Flaky** | Elevar branch coverage em zonas vermelhas/amarelas e isolar não-determinismo (tempo, rede, ordem) | `jacoco.xml` / `coverage-final.json` / `coverage.xml`, histórico de falhas intermitentes | Unitário de branches (`else/catch`) + saneamento de relógio/mocks/isolamento |

2. **Tabela de Fronteiras de Responsabilidade (`G-08`)**:
   Explicitar a separação com agentes adjacentes para zerar sobreposição de papel:

   | Agente | Responsabilidade Central | Fronteira com `@test-strategy` |
   |---|---|---|
   | `@test-strategy` | Planejar **o que**, **onde** e **com qual profundidade** testar (matriz de risco, seams, `Dado/Quando/Então`, metas de cobertura) — 100% Read-Only | Nunca investiga causa raiz de bug aberto nem escreve arquivos de teste |
   | `@bug-triage` | Reproduzir mental/estaticamente defeitos, isolar causa raiz (RCA) e emitir plano `bug-triage` | `@test-strategy` consome o RCA pronto para desenhar a blindagem de regressão pós-incidente |
   | `@code-review` | Auditar qualidade, corretude, arquitetura e aderência de código já escrito em diff/PR | `@code-review` avalia o código entregue; `@test-strategy` projeta a suíte e os critérios de cobertura |
   | `@security-reviewer` | Modelagem de ameaças (OWASP/STRIDE), vulnerabilidades SAST, segredos e controle de acesso | `@test-strategy` incorpora cenários de abuso/autorização apontados, mas auditoria profunda de segurança pertence ao `@security-reviewer` |
   | `*-test-engineer` (por stack) | Implementar fisicamente suítes de teste executáveis, mocks, fixtures e rodar runners no sandbox | Executores materiais do plano aprovado emitido por `@test-strategy` |

3. **Cobertura Integral das 8 Stacks em "Quando Delegar" (`G-09`)**:
   Como `@test-strategy` não possui `run_subagent` (retorno sempre via `@agent-router` com handoff estruturado), atualizar a seção **Quando Delegar (via retorno ao `@agent-router`)** substituindo a lista incompleta atual por todas as **8 stacks canônicas** + adjacentes de governança/diagnóstico:
   - **Angular**: retorno ao `@agent-router` → `@angular-router` → `@angular-test-engineer` (implementação de testes Vitest/TestBed/Testing Library/Playwright).
   - **React**: retorno ao `@agent-router` → `@react-router` → `@react-test-engineer` (implementação de testes Vitest/Jest/React Testing Library/Playwright).
   - **Python**: retorno ao `@agent-router` → `@python-router` → `@python-test-engineer` (implementação de suítes `pytest`, fixtures, `hypothesis` e `coverage.py`).
   - **Spring Boot**: retorno ao `@agent-router` → `@spring-boot-router` → `@spring-boot-test-engineer` (implementação JUnit 5, Mockito, `@WebMvcTest`, `@DataJpaTest`, Testcontainers).
   - **Spring Reactive**: retorno ao `@agent-router` → `@spring-reactive-router` → `@spring-reactive-test-engineer` (implementação `StepVerifier`, `WebTestClient`, Reactor Test, R2DBC/Testcontainers).
   - **Struts (Legado)**: retorno ao `@agent-router` → `@struts-router` → `@struts-test-engineer` (testes de `Action`/`ActionForm`, caracterização e seams legados JUnit/Servlet mocks).
   - **EJB (Legado)**: retorno ao `@agent-router` → `@ejb-router` → `@ejb-test-engineer` (testes de Session Beans/MDBs, transações JTA e caracterização de container).
   - **Database / SQL**: retorno ao `@agent-router` → `@database-router` (validação de migrations, integridade referencial, constraints, performance de queries e massa de dados de teste).
   - **Materialização Física R-064**: retorno ao `@agent-router` → `@docs-engineer` (`motivo: "plano_materializacao_pendente"` para gravar `docs/plans/test-strategy/<AAAAMMDD-HHMMSS>-<slug>.md`).
   - **Diagnóstico de Causa Raiz / Segurança / Regras de Negócio**: retorno ao `@agent-router` → `@bug-triage` (RCA de defeito), `@security-reviewer` (auditoria OWASP) ou `@business-rules-extractor` (extração de regras implícitas em código legado).

---

## 4. Ondas de Execução, Validação Pós-Mudança e Rollback (ASI08)

### 4.1. Sequenciamento de Ondas

| Onda | Executor Canônico | Escopo de Arquivos | Pré-Condição |
|---|---|---|---|
| **Onda 1 (Este Plano)** | `@governance-maintainer` | `.github/agents/test-strategy.agent.md`, `.github/agents/catalog.yaml` | `review_verdict` = `PASS` / `PASS_WITH_NITS` pelo `@plan-critic` + aprovação HITL (`status: "APPROVED"`, `approved: true`) |
| **Onda 2 (Opcional / Follow-up Python)** | `@python-router` → `@python-arch-advisor` → `@python-developer` / `@python-test-engineer` | `tests/governance_audit/test_ctx_execute_capability_profile.py` (ou teste dedicado de paridade `catalog.yaml` ↔ `.agent.md`) | Conclusão da Onda 1 + plano de implementação Python próprio |

> **Invariante de Sincronização de Protocolo (`tools/agent_protocol_sync`)**: Durante a execução da Onda 1 em `.github/agents/test-strategy.agent.md`, o bloco `<execution_protocol>...</execution_protocol>` (incluindo o item 6 padrão de telemetria `[HANDOFF]` na linha 145) é governado canonicamente por `tools/agent_protocol_sync/sync_execution_protocol.py` (validado em `tests/governance_audit/test_sync_execution_protocol_invariants.py`) e **DEVE ser preservado intacto (verbatim)** — nenhuma edição manual deve tocar esse bloco.

### 4.2. Validação Pré-Conclusão (Quality Gate Obrigatório)

Antes de transicionar o plano para `REVIEW_PENDING`, o `@governance-maintainer` DEVE executar e comprovar `exit code 0` (100% verde) na suíte completa de auditoria de governança e nos sincronizadores canônicos:

1. **Execução Completa da Suíte de Auditoria de Governança**:
   - Comando obrigatório: `pytest tests/governance_audit/ -q --tb=short`
   - Verificações críticas obrigatoriamente cobertas na execução da suíte completa:
     - `tests/governance_audit/test_context_mode_precedence_governance.py` (`test_eligible_53_agents_declare_ctx_resume_index_search` — presença obrigatória de `context-mode/ctx_resume`, `context-mode/ctx_index` e `context-mode/ctx_search`)
     - `tests/governance_audit/test_context_mode_v2_tool_names.py` (ausência total de nomes legados v1 como `ctx_fetch_and_index`, `ctx_execute_file` e `ctx_batch_execute`)
     - `tests/governance_audit/test_ctx_execute_capability_profile.py` (perfil estritamente Read-Only sem `ctx_execute` nem ferramentas nativas de escrita em `@test-strategy`)
     - `tests/governance_audit/test_agent_guardrails_regression.py` (integridade de frontmatter, guardrails R-042 e contratos dos agents)
     - `tests/governance_audit/test_a2a_agentcards_parity.py` (paridade 1:1 entre `.github/agents/test-strategy.agent.md`, `.github/agents/catalog.yaml` e `.a2a/agentcards/test-strategy.agentcard.json` com as exatas **8 tools**)
     - `tests/governance_audit/test_r066_progressive_disclosure_budget.py` (respeito estrito ao orçamento de linhas/tokens R-066 após o refinamento de `.github/agents/test-strategy.agent.md`)
     - `tests/governance_audit/test_sync_execution_protocol_invariants.py` (invariantes e idempotência do bloco `<execution_protocol>...</execution_protocol>`)
2. **Checagem Direta dos Sincronizadores Canônicos (Drift = 0)**:
   - `python tools/agent_protocol_sync/sync_execution_protocol.py --check` (confirmando preservação intacta/verbatim de `<execution_protocol>...</execution_protocol>`)
   - `python tools/agent_source_docs_sync/sync_required_source_docs.py --check`

### 4.3. Plano de Rollback Reversível

Em caso de qualquer falha na suíte `tests/governance_audit/` após a mutação da Onda 1, reverter atomicamente os três artefatos declarativos tocados:
- `git checkout -- .github/agents/test-strategy.agent.md .github/agents/catalog.yaml .a2a/agentcards/test-strategy.agentcard.json`

---

## 5. Alternativas Rejeitadas

1. **Manter `run_subagent` no frontmatter de `test-strategy.agent.md` alterando o corpo para permitir subdelegação direta**: **Rejeitada**. Na topologia Hub-and-Spoke deste repositório (R-042), `@test-strategy` é um agente especialista folha read-only consultado por múltiplos routers (`@agent-router` e domain routers); permitir subdelegação direta criaria risco de ciclos de roteamento e violaria o confinamento de privilégio mínimo (OWASP ASI02).
2. **Incluir na mesma entrega a edição de `tests/governance_audit/*.py` e de todos os demais peers `GATHER_ONLY`**: **Rejeitada**. Misturar mutação de governança declarativa (`.md`/`.yaml`) com código Python (`.py`) no mesmo executor violaria a fronteira arquitetural do `@governance-maintainer` (que exige roteamento Python via `@python-router` conforme R-055), além de ampliar desnecessariamente o Blast Radius de uma intervenção de refinamento profundo de domínio em `@test-strategy`.
3. **Conceder `context-mode/ctx_execute` a `@test-strategy` para inspecionar cobertura via scripts Node/Python**: **Rejeitada**. Quebraria diretamente a invariante de regressão de `tests/governance_audit/test_ctx_execute_capability_profile.py` (que classifica `test-strategy` como `GATHER_ONLY`) e é desnecessária, pois `ctx_batch` + `grep_search` + `file_search` suprem 100% da inspeção read-only de Git, runners e relatórios existentes.

---

## 6. Critérios de Aceite Verificáveis (Definition of Done)

- [ ] **CA-01 (`G-01` / `G-02` / `G-09`)**: `tools:` de `test-strategy.agent.md`, `catalog.yaml` e `.a2a/agentcards/test-strategy.agentcard.json` contêm exatamente as mesmas 8 ferramentas read-only/interativas (com `related_skills` / `skills` sincronizados), sem `run_subagent`, sem `ctx_execute` duplicado/residual e sem `ctx_stats`/`ctx_doctor`/`ctx_upgrade`/`ctx_purge`.
- [ ] **CA-02 (`G-09` / R-066)**: `test-strategy.agent.md` separa `source_docs` (5 referências essenciais) e `source_docs_lazy` (4 referências sob demanda), todas existentes fisicamente no repositório.
- [ ] **CA-03 (`G-03` / `G-04` / `G-05`)**: Passo 2 de `test-strategy.agent.md` especifica coleta empírica consolidada via `ctx_batch` cobrindo comandos Git read-only (`--no-pager`), descoberta de topologia real de testes/CI/relatórios de cobertura (vinculada a `coverage-calculation-and-reporting.md`) e blast radius (`@codegraph-engine` / importadores).
- [ ] **CA-04 (`G-06` / `G-10`)**: Contrato de Saída distingue explicitamente `DOMAIN_TEST_STRATEGY_CONSULT` vs `WF4_TEST_STRATEGY_GATEWAY` (`plan-template-test-strategy.md` / R-064), separa código executável (proibido) de critérios `Dado/Quando/Então` (obrigatórios), normatiza `ask_questions` sob R-027 e elimina a duplicação textual nas linhas finais.
- [ ] **CA-05 (`G-07` / `G-08` / `G-09`)**: Documento inclui a tabela dos 6 cenários práticos, a tabela de fronteiras (`@test-strategy` vs `@bug-triage` vs `@code-review` vs `@security-reviewer` vs `*-test-engineer`) e as 8 stacks canônicas em "Quando Delegar".
- [ ] **CA-06 (Regressão Zero)**: `pytest tests/governance_audit/` permanece 100% verde após a aplicação na Etapa 5.
- **CA-AUD-SUITE**: Suíte completa `pytest tests/governance_audit/ -q --tb=short` (incluindo `test_context_mode_precedence_governance.py`, `test_context_mode_v2_tool_names.py`, `test_ctx_execute_capability_profile.py`, `test_agent_guardrails_regression.py`, `test_a2a_agentcards_parity.py`, `test_r066_progressive_disclosure_budget.py` e `test_sync_execution_protocol_invariants.py`) e `python tools/agent_protocol_sync/sync_execution_protocol.py --check` executados com `exit code 0`, preservando intacto (verbatim) o bloco `<execution_protocol>...</execution_protocol>`.

---

## 7. Parecer do Revisor Cético Pré-HITL (`@plan-critic` — R-064 / § 10.7)

- **Status da Revisão**: `review_tier1: "PASS"` | `review_verdict: "PASS_WITH_NITS"` (Rodada 2/2 concluída com `0 BLOCKER` e `0 HIGH`; `2 LOW` e `2 NIT` saneados na persistência pré-HITL)
- **Revisor**: `@plan-critic` (segregação estrita `reviewer != author`, sendo `author: "@agent-auditor"`)
- **Contagem de Rodadas (`review_rounds`)**: `2`
  - *Nota de Rastreabilidade Ambiental (Tentativa 0 Invalidada)*: A tentativa inicial prévia falhou exclusivamente por falso negativo ambiental de diretório de trabalho (CWD do JetBrains Windows fora da raiz do repositório), sem execução da avaliação semântica Tier 2. Conforme decisão de orquestração do `@agent-router`, essa tentativa ambiental foi invalidada e não consumiu orçamento semântico R-065; `review_rounds: 2` reflete exatamente as 2 rodadas semânticas efetivamente concluídas pelo `@plan-critic` (Rodada 1: `NEEDS_REVISION`; Rodada 2: `PASS_WITH_NITS`).

### Registro Integral dos Achados da Rodada 1 Semântica e Rastreabilidade de Resolução

| ID | Severidade | Achado do `@plan-critic` e Evidência Verificada | Status | Rastreabilidade da Correção no Plano |
|---|---|---|---|---|
| **BLOCKER 1** | `BLOCKER` | **Remoção indevida de `context-mode/ctx_resume`**: `tests/governance_audit/test_context_mode_precedence_governance.py::test_eligible_53_agents_declare_ctx_resume_index_search` exige que todos os 53 agentes elegíveis (incluindo `test-strategy`) declarem `context-mode/ctx_resume`, `context-mode/ctx_index` e `context-mode/ctx_search`. Remover `ctx_resume` quebraria deterministicamente a suíte de governança. | **RESOLVIDO** | `context-mode/ctx_resume` mantida na lista final canônica de **8 tools** em `.github/agents/test-strategy.agent.md`, `.github/agents/catalog.yaml` e `.a2a/agentcards/test-strategy.agentcard.json`; justificativa documentada na **§ 2.4**, **§ 3.1**, **§ 4.2** e **§ 6 (CA-01)**. |
| **BLOCKER 2** | `BLOCKER` | **Inclusão proibida de `context-mode/ctx_fetch_and_index` (legado v1)**: `tests/governance_audit/test_context_mode_v2_tool_names.py` proíbe nomes legados v1 (`ctx_fetch_and_index`, `ctx_execute_file`, `ctx_batch_execute`). Na v2 do `context-mode`, `context-mode/ctx_index` já cobre indexação de URLs nativamente. | **RESOLVIDO** | `context-mode/ctx_fetch_and_index` removida integralmente da proposta de `tools:` e critérios (redução líquida de **13 para 8 tools**: remoção de `run_subagent` + 4 tools administrativas `ctx_stats`, `ctx_doctor`, `ctx_upgrade`, `ctx_purge`; zero adições); evidência registrada na **§ 2.4**, **§ 3.1**, **§ 4.2** e **§ 6 (CA-01)**. |
| **HIGH 3** | `MAJOR` (`HIGH`) | **Escopo incompleto de validação em § 4.2**: A validação pré-conclusão precisava exigir explicitamente a suíte completa `pytest tests/governance_audit/ -q --tb=short` cobrindo todos os módulos de precedência, nomes v2, perfil de capacidades, guardrails, paridade A2A, orçamento R-066 e sincronização de protocolo. | **RESOLVIDO** | **§ 4.2** e **§ 6** atualizadas com o comando obrigatório `pytest tests/governance_audit/ -q --tb=short` e listagem nominal de `test_context_mode_precedence_governance.py`, `test_context_mode_v2_tool_names.py`, `test_ctx_execute_capability_profile.py`, `test_agent_guardrails_regression.py`, `test_a2a_agentcards_parity.py`, `test_r066_progressive_disclosure_budget.py` e `test_sync_execution_protocol_invariants.py`. |
| **MEDIUM 4** | `MINOR` (`MEDIUM`) | **Risco de divergência em `<execution_protocol>` (linha 145 / `[HANDOFF]`)**: Necessidade de declarar explicitamente que o bloco `<execution_protocol>...</execution_protocol>` é governado por `tools/agent_protocol_sync` e não deve sofrer edição manual. | **RESOLVIDO** | Declarado explicitamente na **§ 2.4**, **§ 3.1**, **§ 4** e **§ 4.2** que `<execution_protocol>...</execution_protocol>` (incluindo o item 6 padrão de telemetria `[HANDOFF]` na linha 145) é sincronizado por `tools/agent_protocol_sync/sync_execution_protocol.py` e **DEVE ser preservado intacto (verbatim)**. |

### Registro Integral dos Achados da Rodada 2/2 (`PASS_WITH_NITS` — `0 BLOCKER`, `0 HIGH`) e Saneamento Pré-HITL

- **Veredito da Rodada 2/2**: `review_tier1: "PASS"` | `review_verdict: "PASS_WITH_NITS"` | `critic_rubric_gaps: []`
- **Resumo Quantitativo**: `blockers: 0, highs: 0, mediums: 0, lows: 2, nits: 2 (saneados na persistência pré-HITL)`
- **Decisão Operacional R-065**: Todos os achados bloqueantes e maiores da Rodada 1 foram validados como integralmente resolvidos pelo `@plan-critic`. Os 4 apontamentos residuais de baixa severidade/cosméticos (`2 LOW`, `2 NIT`) foram saneados diretamente nesta persistência pré-HITL sem necessidade de nova rodada, mantendo `status: "DRAFT"` e `approved: false` até a deliberação humana via `ask_questions`.

| ID | Severidade | Achado Residual do `@plan-critic` (Rodada 2/2) | Status | Saneamento Aplicado na Persistência Pré-HITL |
|---|---|---|---|---|
| **LOW 1** | `LOW` | **Marcadores de verificação pendente na tabela de peers `GATHER_ONLY` (§ 2.2)**: 15 linhas da coluna `Status G-01 (run_subagent)` continham marcação pendente de conferência em vez da medição empírica completa nos 24 `.agent.md`. | **SANEADO** | Verificação programática executada sobre os 24 arquivos `.agent.md` reais em `.github/agents/`, preenchendo 100% das linhas na **§ 2.2** com valores factuais verificados (`Sim` / `Não` para presença de `run_subagent` no frontmatter e proibição de `run_subagent` no corpo normativo fora de `<execution_protocol>`). |
| **LOW 2** | `LOW` | **Excerto truncado/desalinhado de `_helpers.py` (`L232: ...`) em § 2.4 (item 2)**: A citação entre parênteses misturava linhas anteriores (`safe_load_yaml_unique`) com o cabeçalho de `TRANSVERSAL_SCORE_0_PLANNERS`. | **SANEADO** | Excerto truncado removido na **§ 2.4 (item 2)** e substituído pela referência factual exata verificada em `tests/governance_audit/_helpers.py` (`TRANSVERSAL_SCORE_0_PLANNERS: tuple[str, ...]`, linhas `L229–L235`, entrada `"test-strategy"` na `L232`). |
| **NIT 3** | `NIT` | **Formatação de crases aninhadas na citação `L128/L129` (§ 3.3 / § 3.4)**: O excerto longo das linhas `L128–L133` de `test-strategy.agent.md` envolvia crases simples internas dentro de crase simples externa, prejudicando a legibilidade Markdown. | **SANEADO** | Citação `L128–L133` reformatada com delimitadores de código Markdown válidos e balanceados (crases duplas ```` ``...`` ```` para trechos com crases internas e placeholders `<tipo>`/`<AAAAMMDD-HHMMSS>`). |
| **NIT 4** | `NIT` | **Sincronização cosmética de metadados de fechamento R-064 v2 (`review_rounds`, `critic_rubric_gaps`, `critic_findings_summary`) e rastreabilidade da Rodada 2/2 na § 7**: Atualização do estado documental pós-Rodada 2 preservando o bloqueio pré-HITL (`DRAFT` / `approved: false`). | **SANEADO** | Frontmatter R-064 v2 atualizado (`review_verdict: "PASS_WITH_NITS"`, `review_rounds: 2`, `critic_rubric_gaps: []`, `critic_findings_summary` consolidado) e subseção da Rodada 2/2 registrada integralmente nesta **§ 7**, mantendo `status: "DRAFT"` e `approved: false`. |
