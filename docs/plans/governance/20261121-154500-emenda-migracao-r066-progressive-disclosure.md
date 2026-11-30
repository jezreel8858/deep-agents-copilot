---
status: APPROVED
approved: true
author: "@governance-factory"
plan_type: "governance"
created_at: "2026-11-21"
parent_plan_ref: "docs/plans/governance/20261121-020000-migracao-r066-progressive-disclosure.md"
related-planning-doc: "docs/plans/governance/20261003-090100-governance-maintenance-progressive-disclosure-source-docs.md"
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
  minors: 0
  nits: 2
  unknowns: 1
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@governance-factory"
post_exec_review_verdict: null
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: null
lessons_extracted: false
allowed_files:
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
  - "tests/governance_audit/test_r066_progressive_disclosure_budget.py"
  - "tests/governance_audit/test_sync_required_source_docs_invariants.py"
  - "tests/governance_audit/test_playwright_mcp_frontend_governance.py"
  - "tests/governance_audit/test_telemetry_emission_governance.py"
  - "tools/agent_source_docs_sync/**"
  - ".github/workflows/routing-quality-gate.yml"
  - ".github/skills/governance-audit-patterns/references/smells-catalog-detailed.md"
  - "CHANGELOG.md"
rollback_plan:
  strategy: "git checkout HEAD -- para restauração atômica exclusivamente dos caminhos mutáveis listados em allowed_files desta emenda, preservando intactos os artefatos já concluídos em T-01 (audit_t01_report.json), T-03, T-04, T-05, a parcela validada de T-02 (pr-gatekeeper.agent.md e agent-router.prompt.md) e este próprio documento de plano."
  commands:
    - "git checkout HEAD -- .github/agents/bug-triage.agent.md .github/agents/adapter-generator.agent.md .github/agents/business-rules-extractor.agent.md .github/agents/binding-initializer.agent.md .github/agents/governance-factory.agent.md .github/agents/tech-solution-architect.agent.md"
    - "git clean -fd -- .github/skills/*/references/*-progressive-disclosure.md"
    - "git checkout HEAD -- tests/governance_audit/test_r066_progressive_disclosure_budget.py tests/governance_audit/test_sync_required_source_docs_invariants.py tests/governance_audit/test_playwright_mcp_frontend_governance.py tests/governance_audit/test_telemetry_emission_governance.py tools/agent_source_docs_sync/** .github/workflows/routing-quality-gate.yml .github/skills/governance-audit-patterns/references/smells-catalog-detailed.md CHANGELOG.md"
  verification: "python tools/agent_protocol_sync/sync_execution_protocol.py --check && node -e \"const {execFileSync}=require('child_process');execFileSync('python',['-m','pytest','tests/governance_audit/','-k','not test_generic_placeholders_in_workflow_and_router','-q'],{stdio:'inherit',timeout:60000});\""
---

# Emenda de Governança — Remediação Residual R-066 (Progressive Disclosure) e Reatribuição Territorial Python (R-055)

## 1. Contexto, Motivação da Emenda e Linhagem (`R-064`)

Esta emenda deriva do plano aprovado [`docs/plans/governance/20261121-020000-migracao-r066-progressive-disclosure.md`](../../plans/governance/20261121-020000-migracao-r066-progressive-disclosure.md) (`parent_plan_ref`), mantendo o documento pai integralmente imutável para rastreabilidade histórica de auditoria (`workflow_trace_id: wf-gov-plan-rereview-001`).

Durante a verificação de execução do plano pai:

1. As micro-tarefas `T-01`, `T-03`, `T-04` e `T-05` concluíram com *receipts* válidos e verificados.
2. O *receipt* anterior de `T-02` foi **invalidado** (`verification EXIT 1`): embora `.github/agents/pr-gatekeeper.agent.md` (191 linhas) e `.github/prompts/agent-router.prompt.md` (152 linhas) já cumpram o teto de 300 linhas (`R-066`), restam **6 arquivos `.agent.md`** acima de 300 linhas que exigem decomposição individual auditável (`T-02a` a `T-02f`).
3. As micro-tarefas `T-06` e `T-08` envolvem criação/edição de suítes `tests/**/*.py`, código Python em `tools/**` e execução de `pytest`. Conforme `R-055` (Q3 — Fronteira Territorial de Manutenção Python vs Governança), `@governance-maintainer` é **estritamente vetado** para editar `*.py` ou executar suítes de mutação `pytest`, exigindo reatribuição formal à tríade `@python-router` → `@python-arch-advisor` → `@python-test-engineer`.

> **Nota de Numeração Não Contígua (`NIT-1` — Linhagem `R-064`)**: as micro-tarefas `T-01`, `T-03`, `T-04` e `T-05` são herdadas diretamente do plano pai (`parent_plan_ref`) no estado `done` (sem reexecução nesta emenda — ver Seção 2). Por isso, a numeração das micro-tarefas ativas desta emenda não é contígua (`T-02a`..`T-02f`, `T-02-AUD`, saltando para `T-06`..`T-10`), preservando rastreabilidade 1:1 sem colisão com os *receipts* já homologados do plano pai.

## 2. Estado Herdado do Plano Pai (`done` — Sem Reexecução)

Os itens abaixo permanecem com status `done` herdado do plano pai e **não sofrem mutação** nesta emenda (excluídos de `allowed_files` deste ciclo para preservar simetria estrita 1:1 com as mutações pendentes):

| Item Herdado | Status | Agente Original | Evidência / Receipt Verificado |
|---|---|---|---|
| `T-01` — Baseline e Auditoria R-066 | `done` | `@agent-auditor` | Baseline consolidado em `audit_t01_report.json`. |
| `T-02` (parcela concluída) | `done` (parcial) | `@governance-maintainer` | `.github/agents/pr-gatekeeper.agent.md` (191L ≤ 300L) e `.github/prompts/agent-router.prompt.md` (152L ≤ 300L). |
| `T-03` — Desacoplamento Inverso em Skills | `done` | `@governance-maintainer` | 36 `SKILL.md` saneados sem acoplamento inverso (`0` referências reversas proibidas). |
| `T-04` — Saneamento de `source_docs` / `YAGNI` | `done` | `@governance-maintainer` | Orçamento `source_docs` full-load validado conforme baseline. |
| `T-05` — Padronização Tier 1 e Protocolo | `done` | `@governance-maintainer` | `81/81` skills com gatilho `"Use quando"` validado e `python tools/agent_protocol_sync/sync_execution_protocol.py --check` retornando `EXIT 0`. |

## 3. Exceção HITL Pré-Existente Fora de Escopo Explícito

- **Falha Pré-Existente Identificada**: `test_generic_placeholders_in_workflow_and_router` (em `tests/test_governance_invariants.py`), referente à presença/validação do marcador `[PROJETO-ALVO]` em `.github/agents/agent-router.agent.md` (atualmente com 226 linhas, já abaixo do teto `R-066` de 300 linhas).
- **Decisão de Escopo**: Registrada formalmente como **exceção HITL pré-existente fora de escopo explícito** desta emenda. O arquivo `.github/agents/agent-router.agent.md` **não** integra `allowed_files` e não deve ser editado oportunisticamente durante esta onda.
- **Isolamento Determinístico na Verificação**: Toda invocação de `pytest` nesta emenda deve apontar caminho explícito (`tests/governance_audit/`), aplicar timeout determinístico de processo (`60s`) e isolar defensivamente o teste pré-existente via filtro `-k "not test_generic_placeholders_in_workflow_and_router"`, garantindo que `EXIT 0` reflita fielmente a conformidade `R-066` sem mascarar regressões novas e sem bloquear o pipeline por débito externo pré-existente.

## 4. Resíduo Reaberto de `T-02` e Fronteira Territorial `R-055`

### 4.1 Tabela de Decomposição Residual (`T-02a` .. `T-02f`)

| Micro-tarefa | Arquivo Alvo (`.agent.md`) | Linhas Atuais | Meta `R-066` | Destino Progressive Disclosure (`references/*.md`) | Executor |
|---|---|---|---|---|---|
| `T-02a` | `.github/agents/bug-triage.agent.md` | 437L | ≤ 300L | `.github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md` | `@governance-maintainer` |
| `T-02b` | `.github/agents/adapter-generator.agent.md` | 429L | ≤ 300L | `.github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md` | `@governance-maintainer` |
| `T-02c` | `.github/agents/business-rules-extractor.agent.md` | 354L | ≤ 300L | `.github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md` | `@governance-maintainer` |
| `T-02d` | `.github/agents/binding-initializer.agent.md` | 347L | ≤ 300L | `.github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md` | `@governance-maintainer` |
| `T-02e` | `.github/agents/governance-factory.agent.md` | 339L | ≤ 300L | `.github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md` | `@governance-maintainer` |
| `T-02f` | `.github/agents/tech-solution-architect.agent.md` | 326L | ≤ 300L | `.github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md` | `@governance-maintainer` |

### 4.2 Guardrail Territorial `R-055` (Q3)

- **`@governance-maintainer`**: restrito exclusivamente a artefatos documentais Markdown de governança (`T-02a`..`T-02f` e `T-09`: `smells-catalog-detailed.md` e `CHANGELOG.md`). **Veto absoluto** à criação/edição de `*.py`, à autoedição deste próprio plano durante `T-09` e à execução de ciclos de implementação de testes `pytest`.
- **Tríade `@python-router` → `@python-arch-advisor` → `@python-test-engineer`**: responsável exclusiva por `T-06` (`tests/governance_audit/test_r066_progressive_disclosure_budget.py`) e `T-08` (remoção atômica de `tools/agent_source_docs_sync/**`, ajuste sincronizado de `.github/workflows/routing-quality-gate.yml` para evitar quebra transitória do gate CI entre `T-08` e `T-09`, e saneamento de `tests/governance_audit/` sob `pytest` com caminho e timeout explícitos).
- **`@agent-auditor`**: validação independente 100% *read-only* (`R-025`, `target_files: []`) no gate intermediário `T-02-AUD` (antes de `T-06`), no inventário pré-descomissionamento `T-07` (emitido via `ctx_index` e `receipt`/`step_delta`, sem escrita em disco) e no gate pós-execução `T-10` (`R-064` / `§ 10.9`).

## 5. Grafo de Dependências da Emenda (`Mermaid`)

```mermaid
flowchart TD
  subgraph Herdado["Baseline Herdado do Plano Pai (done)"]
    T01["T-01: Baseline audit_t01_report.json (done)"]
    T03["T-03: 36 SKILL.md sem acoplamento inverso (done)"]
    T04["T-04: Saneamento source_docs (done)"]
    T05["T-05: 81/81 Use quando + sync --check EXIT 0 (done)"]
  end

  subgraph ResiduoT02["Onda 1 — Resíduo T-02 (@governance-maintainer)"]
    T02a["T-02a: bug-triage.agent.md (437L -> <=300L)"]
    T02b["T-02b: adapter-generator.agent.md (429L -> <=300L)"]
    T02c["T-02c: business-rules-extractor.agent.md (354L -> <=300L)"]
    T02d["T-02d: binding-initializer.agent.md (347L -> <=300L)"]
    T02e["T-02e: governance-factory.agent.md (339L -> <=300L)"]
    T02f["T-02f: tech-solution-architect.agent.md (326L -> <=300L)"]
  end

  T05 --> T02a & T02b & T02c & T02d & T02e & T02f
  T02a & T02b & T02c & T02d & T02e & T02f --> T02AUD["T-02-AUD: Auditoria Read-Only Contagens <=300L (@agent-auditor)"]
  T02AUD --> T06["T-06: Suíte Pytest tests/governance_audit/ + Timeout (@python-router -> @python-arch-advisor -> @python-test-engineer)"]
  T06 --> T07["T-07: Inventário Read-Only target_files=[] (@agent-auditor)"]
  T07 --> T08["T-08: Remoção tools/agent_source_docs_sync + routing-quality-gate.yml + Testes (@python-router -> @python-arch-advisor -> @python-test-engineer)"]
  T08 --> T09["T-09: Sincronização Documental + CHANGELOG.md (@governance-maintainer)"]
  T09 --> T10["T-10: Conformidade Pós-Execução R-064 (@agent-auditor)"]
```

## 6. Especificação das Micro-Tarefas Ativas (`11 Micro-Tarefas Ativas`)

### T-02a — Compactação R-066 de `bug-triage.agent.md` (437L → ≤ 300L)

- **Status**: `pending`
- **Agente Responsável**: `@governance-maintainer`
- **`depends_on`**: `[]` *(parte do estado herdado de `T-01`/`T-05` já concluídos no plano pai)*
- **`target_files`**:
  - `.github/agents/bug-triage.agent.md`
  - `.github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md`
- **Escopo de Execução**:
  - Extrair tabelas extensas, exemplos verbosos, catálogos detalhados e blocos referenciais de `.github/agents/bug-triage.agent.md` (437 linhas atuais) para `.github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md` (ou apontamento em `source_docs_lazy` conforme `R-066`), preservando intactos no corpo do agent os invariantes operacionais, guardrails críticos, `<execution_protocol>` canônico e formato de saída.
  - Garantir contagem final estrita `<= 300` linhas em `.github/agents/bug-triage.agent.md` e paridade do protocolo de execução.
- **`verification_command`**:
  - `node -e "const fs=require('fs');const n=fs.readFileSync('.github/agents/bug-triage.agent.md','utf8').split(/\r?\n/).length;if(n>300||!fs.existsSync('.github/skills/structured-intake-patterns/references/bug-triage-progressive-disclosure.md')){console.error('FAIL:',n);process.exit(1);}console.log('PASS:',n);" && python tools/agent_protocol_sync/sync_execution_protocol.py --check`

### T-02b — Compactação R-066 de `adapter-generator.agent.md` (429L → ≤ 300L)

- **Status**: `pending`
- **Agente Responsável**: `@governance-maintainer`
- **`depends_on`**: `[]` *(parte do estado herdado de `T-01`/`T-05` já concluídos no plano pai)*
- **`target_files`**:
  - `.github/agents/adapter-generator.agent.md`
  - `.github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md`
- **Escopo de Execução**:
  - Extrair tabelas extensas, exemplos verbosos, catálogos detalhados e blocos referenciais de `.github/agents/adapter-generator.agent.md` (429 linhas atuais) para `.github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md` (ou apontamento em `source_docs_lazy` conforme `R-066`), preservando intactos no corpo do agent os invariantes operacionais, guardrails críticos, `<execution_protocol>` canônico e formato de saída.
  - Garantir contagem final estrita `<= 300` linhas em `.github/agents/adapter-generator.agent.md` e paridade do protocolo de execução.
- **`verification_command`**:
  - `node -e "const fs=require('fs');const n=fs.readFileSync('.github/agents/adapter-generator.agent.md','utf8').split(/\r?\n/).length;if(n>300||!fs.existsSync('.github/skills/handoff-governance/references/adapter-generator-progressive-disclosure.md')){console.error('FAIL:',n);process.exit(1);}console.log('PASS:',n);" && python tools/agent_protocol_sync/sync_execution_protocol.py --check`

### T-02c — Compactação R-066 de `business-rules-extractor.agent.md` (354L → ≤ 300L)

- **Status**: `pending`
- **Agente Responsável**: `@governance-maintainer`
- **`depends_on`**: `[]` *(parte do estado herdado de `T-01`/`T-05` já concluídos no plano pai)*
- **`target_files`**:
  - `.github/agents/business-rules-extractor.agent.md`
  - `.github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md`
- **Escopo de Execução**:
  - Extrair tabelas extensas, exemplos verbosos, catálogos detalhados e blocos referenciais de `.github/agents/business-rules-extractor.agent.md` (354 linhas atuais) para `.github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md` (ou apontamento em `source_docs_lazy` conforme `R-066`), preservando intactos no corpo do agent os invariantes operacionais, guardrails críticos, `<execution_protocol>` canônico e formato de saída.
  - Garantir contagem final estrita `<= 300` linhas em `.github/agents/business-rules-extractor.agent.md` e paridade do protocolo de execução.
- **`verification_command`**:
  - `node -e "const fs=require('fs');const n=fs.readFileSync('.github/agents/business-rules-extractor.agent.md','utf8').split(/\r?\n/).length;if(n>300||!fs.existsSync('.github/skills/business-rules-governance/references/business-rules-extractor-progressive-disclosure.md')){console.error('FAIL:',n);process.exit(1);}console.log('PASS:',n);" && python tools/agent_protocol_sync/sync_execution_protocol.py --check`

### T-02d — Compactação R-066 de `binding-initializer.agent.md` (347L → ≤ 300L)

- **Status**: `pending`
- **Agente Responsável**: `@governance-maintainer`
- **`depends_on`**: `[]` *(parte do estado herdado de `T-01`/`T-05` já concluídos no plano pai)*
- **`target_files`**:
  - `.github/agents/binding-initializer.agent.md`
  - `.github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md`
- **Escopo de Execução**:
  - Extrair tabelas extensas, exemplos verbosos, catálogos detalhados e blocos referenciais de `.github/agents/binding-initializer.agent.md` (347 linhas atuais) para `.github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md` (ou apontamento em `source_docs_lazy` conforme `R-066`), preservando intactos no corpo do agent os invariantes operacionais, guardrails críticos, `<execution_protocol>` canônico e formato de saída.
  - Garantir contagem final estrita `<= 300` linhas em `.github/agents/binding-initializer.agent.md` e paridade do protocolo de execução.
- **`verification_command`**:
  - `node -e "const fs=require('fs');const n=fs.readFileSync('.github/agents/binding-initializer.agent.md','utf8').split(/\r?\n/).length;if(n>300||!fs.existsSync('.github/skills/project-context-builder/references/binding-initializer-progressive-disclosure.md')){console.error('FAIL:',n);process.exit(1);}console.log('PASS:',n);" && python tools/agent_protocol_sync/sync_execution_protocol.py --check`

### T-02e — Compactação R-066 de `governance-factory.agent.md` (339L → ≤ 300L)

- **Status**: `pending`
- **Agente Responsável**: `@governance-maintainer`
- **`depends_on`**: `[]` *(parte do estado herdado de `T-01`/`T-05` já concluídos no plano pai)*
- **`target_files`**:
  - `.github/agents/governance-factory.agent.md`
  - `.github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md`
- **Escopo de Execução**:
  - Extrair tabelas extensas, exemplos verbosos, catálogos detalhados e blocos referenciais de `.github/agents/governance-factory.agent.md` (339 linhas atuais) para `.github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md` (ou apontamento em `source_docs_lazy` conforme `R-066`), preservando intactos no corpo do agent os invariantes operacionais, guardrails críticos, `<execution_protocol>` canônico e formato de saída.
  - Garantir contagem final estrita `<= 300` linhas em `.github/agents/governance-factory.agent.md` e paridade do protocolo de execução.
- **`verification_command`**:
  - `node -e "const fs=require('fs');const n=fs.readFileSync('.github/agents/governance-factory.agent.md','utf8').split(/\r?\n/).length;if(n>300||!fs.existsSync('.github/skills/prompt-engineering-patterns/references/governance-factory-progressive-disclosure.md')){console.error('FAIL:',n);process.exit(1);}console.log('PASS:',n);" && python tools/agent_protocol_sync/sync_execution_protocol.py --check`

### T-02f — Compactação R-066 de `tech-solution-architect.agent.md` (326L → ≤ 300L)

- **Status**: `pending`
- **Agente Responsável**: `@governance-maintainer`
- **`depends_on`**: `[]` *(parte do estado herdado de `T-01`/`T-05` já concluídos no plano pai)*
- **`target_files`**:
  - `.github/agents/tech-solution-architect.agent.md`
  - `.github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md`
- **Escopo de Execução**:
  - Extrair tabelas extensas, exemplos verbosos, catálogos detalhados e blocos referenciais de `.github/agents/tech-solution-architect.agent.md` (326 linhas atuais) para `.github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md` (ou apontamento em `source_docs_lazy` conforme `R-066`), preservando intactos no corpo do agent os invariantes operacionais, guardrails críticos, `<execution_protocol>` canônico e formato de saída.
  - Garantir contagem final estrita `<= 300` linhas em `.github/agents/tech-solution-architect.agent.md` e paridade do protocolo de execução.
- **`verification_command`**:
  - `node -e "const fs=require('fs');const n=fs.readFileSync('.github/agents/tech-solution-architect.agent.md','utf8').split(/\r?\n/).length;if(n>300||!fs.existsSync('.github/skills/documentation-writing-patterns/references/tech-solution-architect-progressive-disclosure.md')){console.error('FAIL:',n);process.exit(1);}console.log('PASS:',n);" && python tools/agent_protocol_sync/sync_execution_protocol.py --check`

### T-02-AUD — Validação Independente Read-Only de Contagens Pré-`T-06`

- **Status**: `pending`
- **Agente Responsável**: `@agent-auditor` *(100% Read-Only — `R-025`)*
- **`depends_on`**: `["T-02a", "T-02b", "T-02c", "T-02d", "T-02e", "T-02f"]`
- **`target_files`**:
  - `[]` *(inspeção estritamente read-only; nenhuma mutação em disco)*
- **Escopo de Execução**:
  - Auditar independentemente 100% dos arquivos `.github/agents/*.agent.md`, `.github/skills/*/SKILL.md` e `.github/prompts/agent-router.prompt.md`, confirmando `0` violações acima de 300 linhas (`R-066`) e integridade do `<execution_protocol>` antes de liberar a suíte automatizada em `T-06`.
- **`verification_command`**:
  - `node -e "const fs=require('fs'),p=require('path');const bad=[];for(const f of fs.readdirSync('.github/agents').filter(x=>x.endsWith('.agent.md'))){const n=fs.readFileSync(p.join('.github/agents',f),'utf8').split(/\r?\n/).length;if(n>300)bad.push(f+':'+n);}for(const d of fs.readdirSync('.github/skills')){const sf=p.join('.github/skills',d,'SKILL.md');if(fs.existsSync(sf)){const n=fs.readFileSync(sf,'utf8').split(/\r?\n/).length;if(n>300)bad.push(sf+':'+n);}}if(bad.length){console.error('VIOLATIONS:',bad);process.exit(1);}console.log('ALL_LE_300_OK');" && python tools/agent_protocol_sync/sync_execution_protocol.py --check`

### T-06 — Implementação/Validação da Suíte Automatizada de Orçamento `R-066`

- **Status**: `pending`
- **Agente Responsável**: `@python-router` → `@python-arch-advisor` → `@python-test-engineer` *(`R-055` Q3 — `@governance-maintainer` vetado para `*.py`/`pytest`)*
- **`depends_on`**: `["T-02-AUD"]`
- **`target_files`**:
  - `tests/governance_audit/test_r066_progressive_disclosure_budget.py`
- **Escopo de Execução**:
  - Implementar/ajustar e validar os testes automatizados de orçamento `R-066` (incluindo teto de 300 linhas para `.agent.md`, `SKILL.md` e `source_docs` full-load, desacoplamento unidirecional de skills e gatilho `"Use quando"`), executando `pytest` com caminho explícito (`tests/governance_audit/`), timeout de `60s` e isolamento defensivo da exceção HITL pré-existente `test_generic_placeholders_in_workflow_and_router`.
- **`verification_command`**:
  - `node -e "const {execFileSync}=require('child_process');execFileSync('python',['-m','pytest','tests/governance_audit/test_r066_progressive_disclosure_budget.py','-q'],{stdio:'inherit',timeout:60000});execFileSync('python',['-m','pytest','tests/governance_audit/','-k','not test_generic_placeholders_in_workflow_and_router','-q'],{stdio:'inherit',timeout:60000});"`

### T-07 — Inventário Read-Only de Referências Residuais Pré-Descomissionamento

- **Status**: `pending`
- **Agente Responsável**: `@agent-auditor` *(100% Read-Only — `R-025`)*
- **`depends_on`**: `["T-06"]`
- **`target_files`**:
  - `[]` *(inspeção estritamente read-only; inventário persistido apenas em `ctx_index` `wf:wf-gov-plan-rereview-001:t07:inventory` e em `step_delta.exports_and_signatures` do receipt, sem escrita em arquivo)*
- **Escopo de Execução**:
  - Executar varredura *read-only* determinística de todas as ocorrências remanescentes de `agent_source_docs_sync` nos escopos `.githooks`, `.github/workflows`, `tests`, `tools/toolsmith_verify`, `.github/agents` e `.github/skills` antes da deleção física em `T-08`, registrando a lista ordenada exata no `ctx_index` e em `step_delta.exports_and_signatures` do *receipt* de `T-07` e validando ausência de ocorrências não mapeadas fora dos alvos previstos em `T-08`/`T-09`.
- **`verification_command`**:
  - `node -e "const fs=require('fs'),p=require('path');const scopes=['.githooks','.github/workflows','tests','tools/toolsmith_verify','.github/agents','.github/skills'];const walk=d=>{if(!fs.existsSync(d))return[];const st=fs.statSync(d);if(st.isFile())return[d];let r=[];for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.name==='__pycache__'||e.name.endsWith('.pyc'))continue;const c=p.posix.join(d,e.name);r=r.concat(e.isDirectory()?walk(c):[c]);}return r;};const hits=[];for(const s of scopes){for(const f of walk(s)){if(fs.readFileSync(f,'utf8').includes('agent_source_docs_sync'))hits.push(f);}}hits.sort();const expected=['.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md','.github/workflows/routing-quality-gate.yml','tests/governance_audit/test_playwright_mcp_frontend_governance.py','tests/governance_audit/test_r066_progressive_disclosure_budget.py','tests/governance_audit/test_sync_required_source_docs_invariants.py','tests/governance_audit/test_telemetry_emission_governance.py'];const unmapped=hits.filter(h=>!expected.includes(h));if(!hits.length||unmapped.length){console.error('INVENTORY_MISMATCH',{hits,unmapped});process.exit(1);}console.log('INVENTORY_RECEIPT_OK',JSON.stringify(hits));"`

### T-08 — Descomissionamento Atômico de `tools/agent_source_docs_sync`, Ajuste de Workflow CI e Saneamento da Suíte Python

- **Status**: `pending`
- **Agente Responsável**: `@python-router` → `@python-arch-advisor` → `@python-test-engineer` *(`R-055` Q3 — `@governance-maintainer` vetado para `*.py`/`pytest`; atualização atômica de `routing-quality-gate.yml` evita janela de CI quebrado entre `T-08` e `T-09`)*
- **`depends_on`**: `["T-07"]`
- **`target_files`**:
  - `tests/governance_audit/test_sync_required_source_docs_invariants.py`
  - `tests/governance_audit/test_playwright_mcp_frontend_governance.py`
  - `tests/governance_audit/test_telemetry_emission_governance.py`
  - `tools/agent_source_docs_sync/**`
  - `.github/workflows/routing-quality-gate.yml`
- **Escopo de Execução**:
  - Remover o sincronizador legado em `tools/agent_source_docs_sync/**`, remover no mesmo passo atômico a invocação `python tools/agent_source_docs_sync/sync_required_source_docs.py --check` em `.github/workflows/routing-quality-gate.yml` (garantindo que o workflow de CI nunca fique quebrado entre `T-08` e `T-09`) e atualizar/remover testes Python acoplados em `tests/governance_audit/` reconciliados contra o *receipt* de `T-07`, validando `tests/governance_audit/` sob timeout explícito de `60s`.
- **`verification_command`**:
  - `node -e "const fs=require('fs'),p=require('path'),{execFileSync}=require('child_process');if(fs.existsSync('tools/agent_source_docs_sync')){console.error('DIR_STILL_EXISTS');process.exit(1);}const wf=fs.readFileSync('.github/workflows/routing-quality-gate.yml','utf8');if(wf.includes('agent_source_docs_sync')){console.error('WORKFLOW_STILL_REFERENCES_SYNC');process.exit(1);}const walk=d=>{if(!fs.existsSync(d))return[];let r=[];for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.name==='__pycache__'||e.name.endsWith('.pyc'))continue;const c=p.posix.join(d,e.name);r=r.concat(e.isDirectory()?walk(c):[c]);}return r;};const rem=['.githooks','.github/workflows','tests','tools/toolsmith_verify'].flatMap(walk).filter(f=>fs.readFileSync(f,'utf8').includes('agent_source_docs_sync'));if(rem.length){console.error('RESIDUAL_CODE_REFS:',rem);process.exit(1);}execFileSync('python',['-m','pytest','tests/governance_audit/','-k','not test_generic_placeholders_in_workflow_and_router','-q'],{stdio:'inherit',timeout:60000});console.log('T08_CLEAN_AND_GREEN');"`

### T-09 — Sincronização Documental de Governança e Registro em `CHANGELOG.md`

- **Status**: `pending`
- **Agente Responsável**: `@governance-maintainer` *(estritamente artefatos documentais `.md` — sem tocar `*.py`, sem autoeditar este plano e sem tocar o plano pai)*
- **`depends_on`**: `["T-08"]`
- **`target_files`**:
  - `.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md`
  - `CHANGELOG.md`
- **Escopo de Execução**:
  - Remover/atualizar referências residuais a `agent_source_docs_sync` nos artefatos documentais normativos ativos identificados em `T-07` (`.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md`) e registrar a migração `R-066` / descomissionamento em `CHANGELOG.md` (preservando entradas históricas anteriores e a imutabilidade de planos históricos em `docs/plans/**`), comprovando ausência total de `agent_source_docs_sync` nos docs normativos ativos além de `sync_execution_protocol.py --check`.
- **`verification_command`**:
  - `node -e "const fs=require('fs'),p=require('path');const walk=d=>{if(!fs.existsSync(d))return[];const st=fs.statSync(d);if(st.isFile())return[d];let r=[];for(const e of fs.readdirSync(d,{withFileTypes:true})){const c=p.posix.join(d,e.name);if(c==='docs/plans'||c.startsWith('docs/plans/'))continue;r=r.concat(e.isDirectory()?walk(c):[c]);}return r;};const docScopes=['.github/skills','.github/agents','.github/instructions','.github/prompts','.github/copilot-instructions.md','AGENTS.md','CLAUDE.md','README.md','docs'];const leaks=docScopes.flatMap(walk).filter(f=>fs.readFileSync(f,'utf8').includes('agent_source_docs_sync'));if(leaks.length){console.error('DOC_RESIDUAL_REFS:',leaks);process.exit(1);}if(!fs.existsSync('CHANGELOG.md')||!fs.readFileSync('CHANGELOG.md','utf8').trim()){console.error('CHANGELOG_MISSING');process.exit(1);}console.log('DOCS_ZERO_REFS_OK');" && python tools/agent_protocol_sync/sync_execution_protocol.py --check`

### T-10 — Verificação Independente de Conformidade Pós-Execução (`R-064` / `§ 10.9`)

- **Status**: `pending`
- **Agente Responsável**: `@agent-auditor` *(100% Read-Only — `R-025` / `R-064`)*
- **`depends_on`**: `["T-09"]`
- **`target_files`**:
  - `[]` *(auditoria pós-execução read-only; parecer registrado na Seção 9 pós-aprovação/execução)*
- **Escopo de Execução**:
  - Validar simetria de mutações contra `allowed_files` (`within_allowed_files: true`, `out_of_scope_files: []`), imutabilidade do plano pai, deste plano durante `T-02a`..`T-09` e de `.github/agents/agent-router.agent.md`, conformidade `<= 300` linhas em 100% dos agents/skills ativos e integridade de todos os *receipts* de `T-02a`..`T-09`.
- **`verification_command`**:
  - `python tools/agent_protocol_sync/sync_execution_protocol.py --check && node -e "const {execFileSync}=require('child_process');execFileSync('python',['-m','pytest','tests/governance_audit/','-k','not test_generic_placeholders_in_workflow_and_router','-q'],{stdio:'inherit',timeout:60000});"`

## 7. Critérios de Aceitação Globais e Estratégia de Rollback (`Reversibilidade T2`)

### 7.1 Critérios de Aceitação Globais

1. **Orçamento `R-066` Cumprido Integralmente**: os 6 agents residuais (`bug-triage`, `adapter-generator`, `business-rules-extractor`, `binding-initializer`, `governance-factory`, `tech-solution-architect`) reduzidos para `<= 300` linhas com conteúdo referencial preservado em `.github/skills/**/references/*.md` ou `source_docs_lazy`, auditados por `@agent-auditor` em `T-02-AUD`.
2. **Separação Territorial `R-055` e Atomicidade de CI Respeitadas**: zero edições em `*.py` ou execuções de mutação `pytest` conduzidas por `@governance-maintainer`; `T-06` e `T-08` (incluindo atualização atômica de `.github/workflows/routing-quality-gate.yml` junto à remoção de `tools/agent_source_docs_sync/**`) executadas via `@python-router` → `@python-arch-advisor` → `@python-test-engineer` com `pytest` escopado a `tests/governance_audit/` e timeout explícito (`60s`).
3. **Isolamento de Exceção HITL Pré-Existente**: `test_generic_placeholders_in_workflow_and_router` (`[PROJETO-ALVO]` em `agent-router.agent.md`) isolada explicitamente nas verificações sem tocar `agent-router.agent.md`.
4. **Simetria `R-064` e Fronteira `R-043`/`R-044`**: 100% de simetria entre `allowed_files` e a união dos `target_files` mutáveis das tarefas ativas (`T-02a`..`T-09`, com `T-02-AUD`, `T-07` e `T-10` em `target_files: []` e sem auto-referência ao próprio plano), zero referências a caminhos de contexto local inerte (`*.local.*`) e plano pai inalterado.

### 7.2 Estratégia de Rollback Coerente com `allowed_files`

Em caso de falha irrecuperável em qualquer etapa entre `T-02a` e `T-09`:

1. Restaurar os 6 arquivos `.agent.md` de `T-02a`..`T-02f` via `git checkout HEAD --`, preservando intactos `pr-gatekeeper.agent.md` e `agent-router.prompt.md`.
2. Remover apenas os arquivos novos `*-progressive-disclosure.md` criados em `.github/skills/*/references/` durante este ciclo.
3. Restaurar os caminhos mutáveis de `T-06`, `T-08` e `T-09` estritamente contidos em `allowed_files` (`tests/governance_audit/*.py`, `tools/agent_source_docs_sync/**`, `.github/workflows/routing-quality-gate.yml`, `.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md` e `CHANGELOG.md`) via `git checkout HEAD --`, preservando intactos `audit_t01_report.json` (`T-01`) e este documento de plano.
4. Revalidar `python tools/agent_protocol_sync/sync_execution_protocol.py --check` e `pytest` escopado a `tests/governance_audit/` com timeout de `60s`.

## 8. Parecer do Revisor Cético Pré-HITL (R-064)

- **Revisor**: `@plan-critic`
- **Workflow Trace ID**: `wf-gov-plan-rereview-001`
- **Rodadas de Revisão (`review_rounds`)**: `2`
- **Validação Estrutural (`review_tier1`)**: `PASS`
- **Veredito (`review_verdict`)**: `PASS_WITH_NITS`
- **Resumo de Achados (`critic_findings_summary`)**: `0 BLOCKER`, `0 HIGH`, `2 NIT`, `1 UNKNOWN`

| ID | Severidade | Descrição do Achado | Tratamento / Encaminhamento |
| :--- | :--- | :--- | :--- |
| `NIT-1` | `NIT` | Numeração não contígua das micro-tarefas ativas (`T-02a`..`T-02f`, `T-02-AUD`, `T-06`..`T-10`). | **Aplicado nesta emenda**: documentado explicitamente na Seção 1 que `T-01`, `T-03`, `T-04` e `T-05` são herdados do plano pai (`done`, sem reexecução). |
| `NIT-2` | `NIT` | `T-08` agrega remoção de `tools/**` (`tools/agent_source_docs_sync/**`), edição do YAML (`.github/workflows/routing-quality-gate.yml`) e saneamento de 3 testes Python. | **Diretriz de execução**: subdividir `T-08` na execução caso ultrapasse `5 min`, preservando a atomicidade entre remoção do pacote e atualização do workflow CI. |
| `UNKNOWN-1` | `UNKNOWN` | `verification_commands` não executados durante a fase Read-Only de planejamento/revisão cética e exceção HITL `test_generic_placeholders_in_workflow_and_router` excluída com `-k`. | **Pendente de confirmação humana no Gate HITL**: o aprovador humano confirma a aceitação deste recorte no Gate antes da transição para `APPROVED`. |

## 9. Parecer de Conformidade Pós-Execução (`R-064` / `§ 10.9`)

- `post_exec_review_verdict`: `null` *(aguardando aprovação HITL e execução das etapas `T-02a`..`T-09`)*
- `post_exec_reviewer`: `@agent-auditor`
- `post_exec_reviewed_at`: `null`

## 10. Checklist de Governança da Emenda (`R-064`)

- [x] Novo arquivo em `docs/plans/governance/` com timestamp novo e sem prefixos `PLAN-`/`REQ-`.
- [x] `status: "DRAFT"`, `approved: false`, `parent_plan_ref` apontando para `docs/plans/governance/20261121-020000-migracao-r066-progressive-disclosure.md`, `related-planning-doc` e `rollback_plan` preenchidos no frontmatter.
- [x] Plano pai `docs/plans/governance/20261121-020000-migracao-r066-progressive-disclosure.md` preservado sem nenhuma edição.
- [x] `allowed_files` livre de caminhos de contexto local inerte (`*.local.*`) (`R-043`/`R-044`) e em simetria 1:1 com os `target_files` mutáveis de `T-02a`..`T-09`.
- [x] `T-01`, `T-03`, `T-04`, `T-05` mantidas como `done` com *receipts* documentados; `T-02` dividida em `T-02a`..`T-02f` + exceção HITL `test_generic_placeholders_in_workflow_and_router` isolada.
- [x] `T-06` e `T-08` reatribuídas a `@python-router` → `@python-arch-advisor` → `@python-test-engineer` (`R-055` Q3) e `depends_on` encadeado (`T-02a..f` → `T-02-AUD` → `T-06` → `T-07` → `T-08` → `T-09` → `T-10`).
- [x] Revisão cética Pré-HITL por `@plan-critic` (`PASS_WITH_NITS`, `review_rounds: 2`, `review_tier1: "PASS"`, `0 BLOCKER`, `0 HIGH`, `2 NIT`, `1 UNKNOWN`).
- [ ] Aprovação explícita no Gate Humano (`HITL`).
