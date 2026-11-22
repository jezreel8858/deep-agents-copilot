---
plan_id: "20261122-100000-governance-maintenance-remocao-source-docs-py"
title: "Subplano de Implementação Python — Remoção de source_docs/R-066 (T-02, T-03, T-13..T-16)"
status: APPROVED
critic_rubric_gaps: []
approved: true
author: "@python-arch-advisor"
plan_type: "implementation"
tier: "light"
created_at: "2026-11-22"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-gov-plan-rereview-001"
session_id: "sess-20261121-gov-rereview-001"
parent_plan_ref: "docs/plans/governance/20261122-090000-remocao-frontmatter-source-docs-r066-progressive-disclosure.md"
related-planning-doc: "docs/plans/governance/20261122-090000-remocao-frontmatter-source-docs-r066-progressive-disclosure.md"
review_verdict: PASS_WITH_NITS
review_rounds: 2
review_tier1: PASS
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 1
  minors: 1
  nits: 1
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@python-arch-advisor"
reviewer: "@plan-critic"
post_exec_review_verdict: null
post_exec_reviewer: "@agent-auditor"
lessons_extracted: false
rollback_plan: "Pré-commit: git restore --staged --worktree -- tests/governance_audit/test_r066_progressive_disclosure_budget.py tests/governance_audit/test_instruction_budget.py tests/governance_audit/test_sync_execution_protocol_invariants.py tools/agent_protocol_sync/sync_execution_protocol.py tools/toolsmith_verify.py deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py deploy/local-chat-gateway/tests/unit/test_agent_catalog.py tests/governance_audit/test_governance_smells.py tests/governance_audit/test_router_agents.py tests/governance_audit/test_template_sections.py tests/routing_gate/test_routing_quality_gate.py tests/governance_audit/test_harness_engineering_governance.py tests/governance_audit/test_hybrid_model_routing_and_zero_noise_governance.py tests/governance_audit/test_plan_conformance_skill_boundaries.py tests/governance_audit/test_plan_lessons_harvester_governance.py tests/governance_audit/test_planning_doc_template_governance.py tests/governance_audit/test_playwright_mcp_frontend_governance.py tests/governance_audit/test_pre_hitl_skeptical_plan_gate.py tests/governance_audit/test_stack_skills_cross_reference_and_size_outlier.py tests/governance_audit/test_telemetry_emission_governance.py tests/governance_audit/_helpers.py tests/governance_audit/test_agent_guardrails_regression.py tests/governance_audit/test_anti_manual_user_delegation_governance.py tests/governance_audit/test_architectural_blueprint_gate_governance.py tests/governance_audit/test_local_project_isolation.py tests/governance_audit/test_migration_engine_governance.py tests/governance_audit/test_otel_handoff_hydration_governance.py tests/governance_audit/test_prompt_synthesis_output_format_governance.py tests/governance_audit/test_r064_otel_correlation_fields.py tests/governance_audit/test_systemic_reuse_gate.py tests/governance_audit/test_universal_plan_materialization_governance.py tests/operational_flow/test_git_boundary_gates.py tests/operational_flow/test_operational_workflows.py (restaura inclusive o teste removido por git rm); remover os arquivos novos com git clean -f -- tests/governance_audit/test_source_docs_frontmatter_absence_governance.py tmp/baseline-routing-operational-gateway-failures.txt. Pós-commit: git revert --no-edit $(git log -1 --format=%H -- tests/governance_audit/test_source_docs_frontmatter_absence_governance.py) seguido de pytest tests/governance_audit/ deploy/local-chat-gateway/tests."
allowed_files:
  - "tests/governance_audit/test_r066_progressive_disclosure_budget.py"
  - "tests/governance_audit/test_instruction_budget.py"
  - "tests/governance_audit/test_sync_execution_protocol_invariants.py"
  - "tools/agent_protocol_sync/sync_execution_protocol.py"
  - "tools/toolsmith_verify.py"
  - "deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py"
  - "deploy/local-chat-gateway/tests/unit/test_agent_catalog.py"
  - "tests/governance_audit/test_governance_smells.py"
  - "tests/governance_audit/test_router_agents.py"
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
  - "tests/operational_flow/test_git_boundary_gates.py"
  - "tests/operational_flow/test_operational_workflows.py"
  - "tests/governance_audit/test_source_docs_frontmatter_absence_governance.py"
  - "tmp/baseline-routing-operational-gateway-failures.txt"

---

# Subplano Python — Remoção de `source_docs` / R-066 (Tarefas Python do plano pai)

## 1. Contexto e Mapeamento Pai → Subplano

Subplano de implementação (tier `light`) derivado do plano pai APPROVED `docs/plans/governance/20261122-090000-remocao-frontmatter-source-docs-r066-progressive-disclosure.md` (não editado). Cobre apenas as partes Python/testes; `.githooks/*` (parte de `T-15`), agents, skills, prompts e fragmentos ficam com `@governance-maintainer` no pai.

| Tarefa do pai | Micro-tarefas | Executor |
|---|---|---|
| `T-00` (baseline pré-mutação) | T-20 | @python-test-engineer |
| `T-02` (depende `T-01`) | T-21..T-26 | @python-developer (tools) / @python-test-engineer (tests) |
| `T-03` (depende `T-00`) | T-27..T-29 | @python-developer (src) / @python-test-engineer (tests) |
| `T-13` (depende `T-07`, `T-12`) | T-30..T-32 | @python-test-engineer |
| `T-14` (depende `T-13`) | T-33..T-34 | @python-test-engineer |
| `T-15` parte *.py (depende `T-14`) | T-35..T-37 | @python-test-engineer |
| `T-16` (depende `T-03`, `T-15`) | T-38..T-39 | @python-test-engineer |

IDs `T-20`..`T-39` não colidem com `T-00`..`T-16` (e `T-05a..f`) do pai; cada micro-tarefa declara `parent_task`. Total: 20 micro-tarefas, 35 arquivos em `allowed_files` (união exata de `target_files`; sensor novo e `git rm` incluídos).

**Divergências corrigidas contra o disco** (proposta → caminho real):

| Proposta | Caminho real |
|---|---|
| `tools/sync_execution_protocol.py` | `tools/agent_protocol_sync/sync_execution_protocol.py` |
| `deploy/local-chat-gateway/src/agent_catalog.py` | `deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py` |
| `deploy/local-chat-gateway/tests/test_agent_catalog.py` | `deploy/local-chat-gateway/tests/unit/test_agent_catalog.py` |

Demais arquivos existem em disco; `test_source_docs_frontmatter_absence_governance.py` é o único novo. Linhas citadas conferidas: `sync_execution_protocol.py` L64-65/141/194/208 e `toolsmith_verify.py` L6/50 contêm os tokens; `agent_catalog.py` L144-167 contém `_SKILL_TERMINAL_GOVERNANCE`.

## 2. Restrição de Ordem de Execução (Intercalação sem Ciclo)

**Regra obrigatória:** T-27..T-29 (gateway, `T-03`) DEVEM concluir ANTES de `T-05a`..`T-05f` do pai. Motivo: o predicado atual exige `source_docs` com `terminal-governance`; ao removê-lo dos agents, os 27 agents autorizados perderiam bash. O pai declara `T-03` dependente só de `T-00` e `T-05x` só de `T-02`, portanto a restrição é registrada aqui (o pai APPROVED NÃO é emendado).

**Mecanismo de aplicação:** o orquestrador raiz despacha UMA etapa por vez e só libera `T-05a`..`T-05f` do pai após o receipt de `T-29` com `status: done`. O receipt de `T-05a` DEVE citar o receipt (ou commit) de `T-29`; sem essa citação, `T-05a` não inicia. **Pré-condição binária verificável** (embutida no `verification_command` de `T-29`): `agent_catalog.py` sem `source_docs`/`_SKILL_TERMINAL_GOVERNANCE` e com o predicado novo `"run_in_terminal" in tools` (grep/AST).

Ordem linear (sem ciclo): `T-00` → `T-20` (baseline) → `T-01` → T-21..T-26 → T-27..T-29 → `T-05a..f` → `T-06` → `T-07` → `T-08`..`T-12` → T-30..T-32 → T-33..T-34 → T-35..T-37 (+ `.githooks` pelo governance-maintainer) → T-38..T-39.

Arestas do subplano: T-38 depende de T-29 e T-37 (espelha `T-16` ← `T-03`, `T-15`); nenhuma aresta aponta para trás.

## 3. Mini-ADR — Allowlist de Bash do Gateway Somente por `tools:`

- **Contexto:** a autorização de `run_in_terminal` → bash combinava `tools:` e `source_docs:` (`terminal-governance`). A chave `source_docs` será removida do frontmatter.
- **Decisão:** autorizar bash exclusivamente por `isinstance(tools, list) and "run_in_terminal" in tools`. Mantém deny-by-default: sem `tools` lista, ou sem a entrada, a ferramenta é omitida.
- **Invariantes de aceitação (T-28/T-29):** GAINED == `[]` (nenhum agent ganha bash); 27 KEPT; 37 DENIED, comparados por CONJUNTO DE NOMES (não só contagem). Routers e consultivos continuam negados.
- **Medição em disco (verificada pelo @plan-critic, rodada 1):** o catálogo percorre `rglob("*.agent.md")` (`agent_catalog.py:365`); a varredura anterior desta nota ignorou esse `rglob`. Total real: **64** `.agent.md` (32 na raiz + 32 em 8 subpastas de stacks); **27** declaram `run_in_terminal` em `tools:`, e todos os 27 também têm `terminal-governance` em `source_docs:` → **GAINED == []**, **27 KEPT**, **37 DENIED**. Único agent com `terminal-governance` sem `run_in_terminal`: `devops-engineer` (negado nos dois predicados). Valores 64/27/37/GAINED==[] fixados como verificados; T-27 ainda mede antes de editar e divergência bloqueia a execução (reportar ao `@python-arch-advisor`).
- **Conjunto autorizado (27 nomes, travado em T-28):** angular-developer, angular-test-engineer, bug-triage, code-review, code-style-enforcer, codegraph-engine, database-specialist, debugger, deep-search, ejb-developer, ejb-test-engineer, informix-database-specialist, oracle-database-specialist, performance-agent, pr-gatekeeper, python-developer, python-test-engineer, react-developer, react-test-engineer, runtime-verifier, security-reviewer, spring-boot-developer, spring-boot-test-engineer, spring-reactive-developer, spring-reactive-test-engineer, struts-developer, struts-test-engineer.
- **Alternativas rejeitadas:** manter leitura de `source_docs` (contradiz o pai); allowlist estática por nome (acopla código a catálogo).
- **Consequência:** a segurança passa a depender só de `tools:`; mudanças nesse campo exigem revisão de governança.

## 4. Comandos de Verificação (Templates)

Todo `verification_command` é binário (exit 0 = PASS) e usa `DAC_TEST_TIMEOUT=180` (≥ 180). Tratados como falha: FAILED, ERROR, timeout, exit fora de {0,1}, "no tests ran".

**VCB** — falha se `NEW_FAILURES != []` contra `tmp/baseline-governance-audit-failures.txt` (45 nodeids). Invocação: `VCB -- <paths>` = comando abaixo + `-- <paths>`. Variável opcional `BASE=<arquivo>` troca o baseline (usada se T-20 registrar falhas).

```bash
node -e "const fs=require('fs'),cp=require('child_process');const a=process.argv.slice(1);const r=cp.spawnSync('python',['-m','pytest',...a,'-q','-rfE','-p','no:cacheprovider'],{env:{...process.env,DAC_TEST_TIMEOUT:'180'},encoding:'utf8',timeout:1500000,maxBuffer:1<<28});const o=(r.stdout||'')+(r.stderr||'');if(r.error||r.status===null||(r.status!==0&&r.status!==1)||/no tests ran/.test(o)){console.error('FALHA infra/timeout/no-tests',r.status,r.error&&r.error.code);process.exit(2)}const base=new Set(fs.readFileSync(process.env.BASE||'tmp/baseline-governance-audit-failures.txt','utf8').split(/\r?\n/).filter(Boolean));const cur=[...new Set([...o.matchAll(/^(?:FAILED|ERROR) (\S+)/gm)].map(m=>m[1]))];const nf=cur.filter(x=>!base.has(x));console.log('NEW_FAILURES='+JSON.stringify(nf));process.exit(nf.length?1:0)"
```

**BSL** — baseline dos três caminhos fora de `governance_audit` (T-20); grava `tmp/baseline-routing-operational-gateway-failures.txt` (vazio se verde). Exit 0 se a execução for íntegra, 2 em infra/timeout/no-tests.

```bash
node -e "const fs=require('fs'),cp=require('child_process');const r=cp.spawnSync('python',['-m','pytest','tests/routing_gate','tests/operational_flow','deploy/local-chat-gateway/tests','-q','-rfE','-p','no:cacheprovider'],{env:{...process.env,DAC_TEST_TIMEOUT:'180'},encoding:'utf8',timeout:1500000,maxBuffer:1<<28});const o=(r.stdout||'')+(r.stderr||'');if(r.error||r.status===null||(r.status!==0&&r.status!==1)||/no tests ran/.test(o)){console.error('FALHA infra',r.status);process.exit(2)}const f=[...new Set([...o.matchAll(/^(?:FAILED|ERROR) (\S+)/gm)].map(m=>m[1]))];fs.mkdirSync('tmp',{recursive:true});fs.writeFileSync('tmp/baseline-routing-operational-gateway-failures.txt',f.join('\n')+(f.length?'\n':''));console.log('BASELINE_FAILURES='+f.length);process.exit(0)"
```

**PYG** — pytest 100% verde (sem baseline). Invocação: `PYG -- <paths>`.

```bash
node -e "const r=require('child_process').spawnSync('python',['-m','pytest',...process.argv.slice(1),'-q'],{stdio:'inherit',env:{...process.env,DAC_TEST_TIMEOUT:'180'},timeout:1500000});process.exit(r.status===0?0:1)"
```

**TOK** — zero tokens residuais nos arquivos listados. Invocação: `TOK -- <paths>`.

```bash
node -e "const fs=require('fs');const re=/source_docs|CLAUSE_LAZY_DOCS|_SKILL_TERMINAL_GOVERNANCE|R-066|\br066\b/;const bad=process.argv.slice(1).filter(f=>fs.existsSync(f)&&re.test(fs.readFileSync(f,'utf8')));console.log('HITS='+JSON.stringify(bad));process.exit(bad.length?1:0)"
```

## 5. Micro-Tarefas

### T-20 — Baseline pré-mutação de `tests/routing_gate`, `tests/operational_flow` e `deploy/local-chat-gateway/tests`

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-00`
- **`depends_on`**: T-00
- **`target_files`**:
  - `tmp/baseline-routing-operational-gateway-failures.txt`
- **Ação**: ANTES de qualquer mutação, rodar `PYG` nos três caminhos e registrar o resultado. Verde → arquivo de baseline vazio (`BASELINE_FAILURES=0`). Com falhas → o arquivo lista os nodeids falhos; nesse caso toda verificação posterior desses caminhos que hoje usa `PYG` passa a usar `BASE=tmp/baseline-routing-operational-gateway-failures.txt VCB -- <paths>` (falha só por NEW_FAILURES), registrando a troca no receipt. Infra/timeout/no-tests aborta (exit 2).
- **`verification_command`** (binário, exit 0 = PASS; grava o baseline): `BSL` (ver seção 4)

### T-21 — `git rm tests/governance_audit/test_r066_progressive_disclosure_budget.py` (remoção física

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-02`
- **`depends_on`**: T-01, T-20
- **`target_files`**: 
  - `tests/governance_audit/test_r066_progressive_disclosure_budget.py`
- **Ação**: `git rm tests/governance_audit/test_r066_progressive_disclosure_budget.py` (remoção física e do índice).
- **`verification_command`** (binário, exit 0 = PASS): `node -e "process.exit(require('fs').existsSync('tests/governance_audit/test_r066_progressive_disclosure_budget.py')?1:0)"`

### T-22 — Reconciliar `test_instruction_budget.py`

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-02`
- **`depends_on`**: T-21
- **`target_files`**: 
  - `tests/governance_audit/test_instruction_budget.py`
- **Ação**: Reconciliar `test_instruction_budget.py`: remover asserções/imports R-066 e `source_docs`; excluir `check_returns_zero` até `T-07` do pai.
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tests/governance_audit/test_instruction_budget.py && VCB -- tests/governance_audit/test_instruction_budget.py`

### T-23 — Reconciliar `test_sync_execution_protocol_invariants.py`

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-02`
- **`depends_on`**: T-21
- **`target_files`**: 
  - `tests/governance_audit/test_sync_execution_protocol_invariants.py`
- **Ação**: Reconciliar `test_sync_execution_protocol_invariants.py`: excluir `check_returns_zero`/`apply_is_idempotent` até `T-07` do pai; remover casos de `CLAUSE_LAZY_DOCS`/`source_docs_lazy`.
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tests/governance_audit/test_sync_execution_protocol_invariants.py && VCB -- tests/governance_audit/test_sync_execution_protocol_invariants.py`

### T-24 — `sync_execution_protocol.py`

- **Executor**: @python-developer
- **`parent_task`**: `T-02`
- **`depends_on`**: T-21
- **`target_files`**: 
  - `tools/agent_protocol_sync/sync_execution_protocol.py`
- **Ação**: `sync_execution_protocol.py`: remover tratamento de `source_docs_lazy` (L64-65), seção `CLAUSE_LAZY_DOCS` (L141), `has_lazy` (L194) e inclusão de fragmento (L208).
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tools/agent_protocol_sync/sync_execution_protocol.py && python -c "import ast,sys;ast.parse(open('tools/agent_protocol_sync/sync_execution_protocol.py',encoding='utf-8').read())"`

### T-25 — `toolsmith_verify.py`

- **Executor**: @python-developer
- **`parent_task`**: `T-02`
- **`depends_on`**: T-21
- **`target_files`**: 
  - `tools/toolsmith_verify.py`
- **Ação**: `toolsmith_verify.py`: remover menção a R-066 no docstring (L6) e no label (L50), mantendo o comando pytest.
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tools/toolsmith_verify.py && python -c "import ast;ast.parse(open('tools/toolsmith_verify.py',encoding='utf-8').read())"`

### T-26 — Verificação do bloco A (read-only).

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-02`
- **`depends_on`**: T-22, T-23, T-24, T-25
- **`target_files`**: `[]` (read-only)
- **Ação**: Verificação do bloco A (read-only).
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tests/governance_audit/test_instruction_budget.py tests/governance_audit/test_sync_execution_protocol_invariants.py tools/agent_protocol_sync/sync_execution_protocol.py tools/toolsmith_verify.py && VCB -- tests/governance_audit/test_instruction_budget.py tests/governance_audit/test_sync_execution_protocol_invariants.py`

### T-27 — `agent_catalog.py

- **Executor**: @python-developer
- **`parent_task`**: `T-03`
- **`depends_on`**: T-00, T-20
- **`target_files`**: 
  - `deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py`
- **Ação**: `agent_catalog.py:144-167`: remover `_SKILL_TERMINAL_GOVERNANCE` e a leitura de `source_docs`; predicado `isinstance(tools, list) and "run_in_terminal" in tools` (ver mini-ADR). ANTES de editar, medir KEPT/DENIED/GAINED com o catálogo real (`rglob("*.agent.md")`) e comparar com 64/27/37/`[]`; divergência bloqueia.
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py && python -c "import ast;ast.parse(open('deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py',encoding='utf-8').read())"`

### T-28 — `test_agent_catalog.py

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-03`
- **`depends_on`**: T-27
- **`target_files`**: 
  - `deploy/local-chat-gateway/tests/unit/test_agent_catalog.py`
- **Ação**: `test_agent_catalog.py:243-293`: casos baseados somente em `tools:`; routers/consultivos negados; travar o CONJUNTO EXATO dos 27 nomes com bash (`frozenset` literal, lista na seção 3) e assertar `set(agents_com_bash) == AUTORIZADOS`, `len(DENIED) == 37`, `GAINED == []` (conjunto novo − conjunto antigo) e `devops-engineer` negado; asserção por nomes, não só contagem.
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- deploy/local-chat-gateway/tests/unit/test_agent_catalog.py && PYG -- deploy/local-chat-gateway/tests/unit/test_agent_catalog.py`

### T-29 — Verificação do gateway (read-only)

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-03`
- **`depends_on`**: T-27, T-28
- **`target_files`**: `[]` (read-only)
- **Ação**: Verificação do gateway (read-only): suíte completa `deploy/local-chat-gateway/tests`. Pré-condição binária (predicado novo sem `source_docs`): `agent_catalog.py` não contém `source_docs`/`_SKILL_TERMINAL_GOVERNANCE` e contém `"run_in_terminal" in tools`. Seu receipt (`done`) libera `T-05a..f` do pai.
- **`verification_command`** (binário, exit 0 = PASS): `node -e "const s=require('fs').readFileSync('deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py','utf8');process.exit(!/source_docs|_SKILL_TERMINAL_GOVERNANCE/.test(s)&&/\"run_in_terminal\"\s+in\s+tools/.test(s)?0:1)" && TOK -- deploy/local-chat-gateway/src/local_chat_gateway/agent_catalog.py deploy/local-chat-gateway/tests/unit/test_agent_catalog.py && PYG -- deploy/local-chat-gateway/tests`

### T-30 — `test_governance_smells.py`

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-13`
- **`depends_on`**: T-07, T-12, T-29
- **`target_files`**: 
  - `tests/governance_audit/test_governance_smells.py`
- **Ação**: `test_governance_smells.py`: reconciliar Smells 2.9 e 2.12; remover Smell 2.31 (R-066).
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tests/governance_audit/test_governance_smells.py && VCB -- tests/governance_audit/test_governance_smells.py`

### T-31 — Reconciliar `test_router_agents.py`, `test_template_sections.py` e `test_routing_quality_g

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-13`
- **`depends_on`**: T-30
- **`target_files`**: 
  - `tests/governance_audit/test_router_agents.py`
  - `tests/governance_audit/test_template_sections.py`
  - `tests/routing_gate/test_routing_quality_gate.py`
- **Ação**: Reconciliar `test_router_agents.py`, `test_template_sections.py` e `test_routing_quality_gate.py` (sem `source_docs`/R-066).
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tests/governance_audit/test_router_agents.py tests/governance_audit/test_template_sections.py tests/routing_gate/test_routing_quality_gate.py && VCB -- tests/governance_audit/test_router_agents.py tests/governance_audit/test_template_sections.py tests/routing_gate/test_routing_quality_gate.py`

### T-32 — Verificação completa do Lote A (read-only)

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-13`
- **`depends_on`**: T-30, T-31
- **`target_files`**: `[]` (read-only)
- **Ação**: Verificação completa do Lote A (read-only): suíte `tests/governance_audit/` (NEW_FAILURES) + `tests/routing_gate/`.
- **`verification_command`** (binário, exit 0 = PASS): `VCB -- tests/governance_audit/ && PYG -- tests/routing_gate/`

### T-33 — Reconciliar os 5 primeiros testes do Lote B (`harness_engineering` … `playwright_mcp_front

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-14`
- **`depends_on`**: T-32
- **`target_files`**: 
  - `tests/governance_audit/test_harness_engineering_governance.py`
  - `tests/governance_audit/test_hybrid_model_routing_and_zero_noise_governance.py`
  - `tests/governance_audit/test_plan_conformance_skill_boundaries.py`
  - `tests/governance_audit/test_plan_lessons_harvester_governance.py`
  - `tests/governance_audit/test_planning_doc_template_governance.py`
- **Ação**: Reconciliar os 5 primeiros testes do Lote B (`harness_engineering` … `playwright_mcp_frontend`).
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tests/governance_audit/test_harness_engineering_governance.py tests/governance_audit/test_hybrid_model_routing_and_zero_noise_governance.py tests/governance_audit/test_plan_conformance_skill_boundaries.py tests/governance_audit/test_plan_lessons_harvester_governance.py tests/governance_audit/test_planning_doc_template_governance.py && VCB -- tests/governance_audit/test_harness_engineering_governance.py tests/governance_audit/test_hybrid_model_routing_and_zero_noise_governance.py tests/governance_audit/test_plan_conformance_skill_boundaries.py tests/governance_audit/test_plan_lessons_harvester_governance.py tests/governance_audit/test_planning_doc_template_governance.py`

### T-34 — Reconciliar os 4 últimos testes do Lote B; em `test_telemetry_emission_governance.py` remo

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-14`
- **`depends_on`**: T-33
- **`target_files`**: 
  - `tests/governance_audit/test_playwright_mcp_frontend_governance.py`
  - `tests/governance_audit/test_pre_hitl_skeptical_plan_gate.py`
  - `tests/governance_audit/test_stack_skills_cross_reference_and_size_outlier.py`
  - `tests/governance_audit/test_telemetry_emission_governance.py`
- **Ação**: Reconciliar os 4 últimos testes do Lote B; em `test_telemetry_emission_governance.py` remover o import `sync_agent_source_docs`.
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tests/governance_audit/test_playwright_mcp_frontend_governance.py tests/governance_audit/test_pre_hitl_skeptical_plan_gate.py tests/governance_audit/test_stack_skills_cross_reference_and_size_outlier.py tests/governance_audit/test_telemetry_emission_governance.py && VCB -- tests/governance_audit/test_playwright_mcp_frontend_governance.py tests/governance_audit/test_pre_hitl_skeptical_plan_gate.py tests/governance_audit/test_stack_skills_cross_reference_and_size_outlier.py tests/governance_audit/test_telemetry_emission_governance.py`

### T-35 — Reconciliar `_helpers.py` e 5 testes do Lote C (`agent_guardrails_regression` … `migration

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-15 (parte *.py)`
- **`depends_on`**: T-34
- **`target_files`**: 
  - `tests/governance_audit/_helpers.py`
  - `tests/governance_audit/test_agent_guardrails_regression.py`
  - `tests/governance_audit/test_anti_manual_user_delegation_governance.py`
  - `tests/governance_audit/test_architectural_blueprint_gate_governance.py`
  - `tests/governance_audit/test_local_project_isolation.py`
  - `tests/governance_audit/test_migration_engine_governance.py`
- **Ação**: Reconciliar `_helpers.py` e 5 testes do Lote C (`agent_guardrails_regression` … `migration_engine_governance`).
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tests/governance_audit/_helpers.py tests/governance_audit/test_agent_guardrails_regression.py tests/governance_audit/test_anti_manual_user_delegation_governance.py tests/governance_audit/test_architectural_blueprint_gate_governance.py tests/governance_audit/test_local_project_isolation.py tests/governance_audit/test_migration_engine_governance.py && VCB -- tests/governance_audit/_helpers.py tests/governance_audit/test_agent_guardrails_regression.py tests/governance_audit/test_anti_manual_user_delegation_governance.py tests/governance_audit/test_architectural_blueprint_gate_governance.py tests/governance_audit/test_local_project_isolation.py tests/governance_audit/test_migration_engine_governance.py`

### T-36 — Reconciliar 5 testes restantes em `governance_audit/` e 2 em `operational_flow/`.

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-15 (parte *.py)`
- **`depends_on`**: T-35
- **`target_files`**: 
  - `tests/governance_audit/test_otel_handoff_hydration_governance.py`
  - `tests/governance_audit/test_prompt_synthesis_output_format_governance.py`
  - `tests/governance_audit/test_r064_otel_correlation_fields.py`
  - `tests/governance_audit/test_systemic_reuse_gate.py`
  - `tests/governance_audit/test_universal_plan_materialization_governance.py`
  - `tests/operational_flow/test_git_boundary_gates.py`
  - `tests/operational_flow/test_operational_workflows.py`
- **Ação**: Reconciliar 5 testes restantes em `governance_audit/` e 2 em `operational_flow/`.
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tests/governance_audit/test_otel_handoff_hydration_governance.py tests/governance_audit/test_prompt_synthesis_output_format_governance.py tests/governance_audit/test_r064_otel_correlation_fields.py tests/governance_audit/test_systemic_reuse_gate.py tests/governance_audit/test_universal_plan_materialization_governance.py tests/operational_flow/test_git_boundary_gates.py tests/operational_flow/test_operational_workflows.py && VCB -- tests/governance_audit/test_otel_handoff_hydration_governance.py tests/governance_audit/test_prompt_synthesis_output_format_governance.py tests/governance_audit/test_r064_otel_correlation_fields.py tests/governance_audit/test_systemic_reuse_gate.py tests/governance_audit/test_universal_plan_materialization_governance.py && PYG -- tests/operational_flow/test_git_boundary_gates.py tests/operational_flow/test_operational_workflows.py`

### T-37 — Dry-run pré-`T-16` (read-only)

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-15 (parte *.py)`
- **`depends_on`**: T-35, T-36
- **`target_files`**: `[]` (read-only)
- **Ação**: Dry-run pré-`T-16` (read-only): suíte completa + operational_flow + routing_gate.
- **`verification_command`** (binário, exit 0 = PASS): `VCB -- tests/governance_audit/ && PYG -- tests/operational_flow/ tests/routing_gate/`

### T-38 — Criar sensor de ausência (tokens compostos programaticamente; frontmatter `.github/**` sem

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-16`
- **`depends_on`**: T-29, T-37
- **`target_files`**: 
  - `tests/governance_audit/test_source_docs_frontmatter_absence_governance.py`
- **Ação**: Criar sensor de ausência (tokens compostos programaticamente; frontmatter `.github/**` sem chaves de fontes; zero tokens em `git ls-files` exceto `docs/plans/**` e `CHANGELOG.md`; inexistência dos 6 `*-progressive-disclosure.md` e do teste r066).
- **`verification_command`** (binário, exit 0 = PASS): `TOK -- tests/governance_audit/test_source_docs_frontmatter_absence_governance.py && VCB -- tests/governance_audit/test_source_docs_frontmatter_absence_governance.py`

### T-39 — Varredura final read-only em `tests/governance_audit/`, `tests/routing_gate/`, `tests/oper

- **Executor**: @python-test-engineer
- **`parent_task`**: `T-16`
- **`depends_on`**: T-38
- **`target_files`**: `[]` (read-only)
- **Ação**: Varredura final read-only em `tests/governance_audit/`, `tests/routing_gate/`, `tests/operational_flow/`, `deploy/local-chat-gateway/tests/`.
- **`verification_command`** (binário, exit 0 = PASS): `VCB -- tests/governance_audit/ && PYG -- tests/routing_gate/ tests/operational_flow/ deploy/local-chat-gateway/tests/`

## 6. Riscos

| Risco | Mitigação |
|---|---|
| Executar `T-05x` antes de T-27..T-29 remove bash dos agents | Restrição da seção 2; T-29 é pré-requisito explícito |
| Baseline com 45 nodeids mascara regressão parcial | VCB compara por nodeid; ERROR de coleta conta como falha nova |
| Timeout no Windows gera falso verde | Timeout/exit inesperado retorna 2 |
| Testes excluídos em T-23 ficam sem cobertura | Reativação em `T-07` do pai (registrar no receipt) |
| Sensor T-38 conter tokens literais | Tokens compostos programaticamente; TOK roda sobre o próprio arquivo |
| `task_id` do schema exige `^T-[0-9]{2,}$` | Resolvido: IDs `T-20`..`T-39` únicos, sem colisão com o pai; `parent_task` em cada micro-tarefa |
| Falhas pré-existentes em routing_gate/operational_flow/gateway mascaradas | T-20 registra baseline antes das mutações; `BASE=` + VCB se houver falhas |
| Ordem T-27..T-29 antes de T-05a..f garantida só pelo orquestrador/receipt (sem enforcement mecânico) | RISCO RESIDUAL ACEITO (MEDIUM do revisor): T-05a DEVE citar o receipt de T-29 (`status: done`); a checar no Gate de Aprovação Humana |

## Parecer do Revisor Cético Pré-HITL (R-064)

- **Revisor**: @plan-critic — veredito `PASS_WITH_NITS`, 2 rodadas, Tier 1 `PASS`.
- **Achados**: 0 BLOCKER, 0 HIGH, 1 MEDIUM, 1 LOW, 1 NIT, 2 UNKNOWN.
- **LOW (resolvido)**: `rollback_plan` sem placeholders genéricos; os 35 caminhos de `allowed_files` estão expandidos por extenso (34 em `git restore`/`git clean` de testes e código, mais o baseline `tmp/`), e o revert pós-commit usa `git log -1 --format=%H` literal, sem hash fictício.
- **MEDIUM (risco residual aceito)**: a ordem T-27..T-29 antes de T-05a..f é garantida apenas pelo orquestrador/receipt; T-05a deve citar o receipt de T-29. Verificar no Gate Humano.
- **NIT/UNKNOWN**: registrados sem alteração de escopo.

## 7. Rollback

Ver `rollback_plan` no frontmatter. Reversão por bloco: A/B/C/D/E restauram os arquivos do bloco via `git restore`; F remove o sensor novo; o baseline `tmp/baseline-routing-operational-gateway-failures.txt` é removido com `git clean -f`. Reverter B exige reverter `T-05x` do pai em conjunto só se já aplicados (ordem inversa).
