---
status: APPROVED
approved: true
author: "@governance-factory"
plan_type: "governance"
created_at: "2026-11-21"
parent_plan_ref: "docs/plans/governance/20261121-154500-emenda-migracao-r066-progressive-disclosure.md"
related-planning-doc: "docs/plans/governance/20261121-154500-emenda-migracao-r066-progressive-disclosure.md"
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
  majors: 0
  minors: 0
  nits: 2
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@governance-factory"
post_exec_review_verdict: null
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: null
lessons_extracted: false
allowed_files:
  - ".github/prompts/connect-integration-graphs.prompt.md"
  - ".github/prompts/strategic-review.prompt.md"
  - ".github/skills/handoff-governance/SKILL.md"
  - "tests/governance_audit/test_r066_progressive_disclosure_budget.py"
  - "tests/governance_audit/test_sync_required_source_docs_invariants.py"
  - "tests/governance_audit/test_playwright_mcp_frontend_governance.py"
  - "tests/governance_audit/test_telemetry_emission_governance.py"
  - "tools/agent_source_docs_sync/**"
  - ".github/workflows/routing-quality-gate.yml"
  - ".github/skills/governance-audit-patterns/references/smells-catalog-detailed.md"
  - "CHANGELOG.md"
rollback_plan:
  strategy: "Reversão atômica seletiva restrita exclusivamente aos arquivos de allowed_files da DAG remanescente (T-02g..T-10), preservando intactos os artefatos já entregues em T-01..T-05 e T-02a..T-02f, os planos APPROVED imutáveis e os arquivos fora de escopo aceitos por HITL (.config/*, agent-router.agent.md, agent-root.agent.md)."
  commands:
    - "git checkout HEAD -- .github/prompts/connect-integration-graphs.prompt.md .github/prompts/strategic-review.prompt.md .github/skills/handoff-governance/SKILL.md"
    - "git checkout HEAD -- tests/governance_audit/test_r066_progressive_disclosure_budget.py tests/governance_audit/test_sync_required_source_docs_invariants.py tests/governance_audit/test_playwright_mcp_frontend_governance.py tests/governance_audit/test_telemetry_emission_governance.py tools/agent_source_docs_sync/** .github/workflows/routing-quality-gate.yml .github/skills/governance-audit-patterns/references/smells-catalog-detailed.md CHANGELOG.md"
  verification: "python tools/agent_protocol_sync/sync_execution_protocol.py --check && node -e \"const fs=require('fs');JSON.parse(fs.readFileSync('.github/skills/.index.json','utf8'));const {execFileSync}=require('child_process');execFileSync('python',['-m','pytest','tests/governance_audit/','-k','not test_generic_placeholders_in_workflow_and_router','-q'],{stdio:'inherit',timeout:60000});\""
---

# Emenda de Governança (`T-02g`) — Saneamento `R-066`/`R-067` em Prompts e Skill Pré-`T-06`

## 1. Contexto, Imutabilidade de Planos `APPROVED` e Linhagem (`R-064`)

Durante o diagnóstico pré-mutação da tarefa `T-06` (`docs/plans/implementation/20261121-160000-governance-maintenance-t06-r066-budget-suite.md`), a inspeção universal sobre `TARGET_GLOBS` (`.github/agents/**/*.agent.md`, `.github/skills/**/SKILL.md`, `.github/prompts/**/*.prompt.md`) revelou **3 artefatos reais fora de `allowed_files`** da emenda anterior que violam a política pura de limiar de `300` linhas (`R-066` / `R-067`):

1. `.github/prompts/connect-integration-graphs.prompt.md` (`264` linhas): mantém `.github/agents/tech-solution-architect.agent.md` em `source_docs_lazy:`, embora o agent tenha sido enxugado em `T-02f` para **`211` linhas** (`splitlines()`, `212` no split bruto com quebra final — `<= 300`).
2. `.github/prompts/strategic-review.prompt.md` (`213` linhas): mantém `.github/agents/governance-factory.agent.md` em `source_docs_lazy:`, embora o agent tenha sido enxugado em `T-02e` para **`268` linhas** (`<= 300`).
3. `.github/skills/handoff-governance/SKILL.md` (`296` linhas): mantém `.github/agents/catalog.yaml` (**`2168` linhas**, `> 300`) em `source_docs:` (*full-load*), exigindo migração para `source_docs_lazy:`.

Em deliberação **HITL**, o humano decidiu **emendar o plano de governança e corrigir os 3 artefatos na raiz** (sem *waiver* em `HITL_ACCEPTED_OUT_OF_SCOPE`). Em conformidade estrita com a **imutabilidade de planos `APPROVED`** (`R-064`):

- Plano raiz `docs/plans/governance/20261121-020000-migracao-r066-progressive-disclosure.md` (`APPROVED`): **preservado intacto**.
- Primeira emenda `docs/plans/governance/20261121-154500-emenda-migracao-r066-progressive-disclosure.md` (`APPROVED`): **preservada intacta** (`parent_plan_ref` desta nova emenda).
- Subplano técnico `docs/plans/implementation/20261121-160000-governance-maintenance-t06-r066-budget-suite.md`: reaberto como `DRAFT` (`approved: false`) apontando `parent_plan_ref` para esta nova emenda.

## 2. Evidências Empíricas e Contagens Reais Verificadas no Repositório

| Artefato Verificado | Linhas Reais (`splitlines()`) | Relação com Limiar `R-066` (`300L`) | Estado Atual no Frontmatter / Catálogo | Ação Determinada nesta Emenda (`T-02g`) |
|---|---:|---|---|---|
| `.github/agents/tech-solution-architect.agent.md` | `211` | `<= 300` (*full-load*) | Referenciado em `source_docs_lazy:` de `connect-integration-graphs.prompt.md` | Mover para `source_docs:` no prompt e remover chave vazia `source_docs_lazy:` |
| `.github/agents/governance-factory.agent.md` | `268` | `<= 300` (*full-load*) | Referenciado em `source_docs_lazy:` de `strategic-review.prompt.md` | Mover para `source_docs:` no prompt e remover chave vazia `source_docs_lazy:` |
| `.github/agents/catalog.yaml` | `2168` | `> 300` (*lazy-load*) | Referenciado em `source_docs:` de `handoff-governance/SKILL.md` | Mover para `source_docs_lazy:` no frontmatter de `handoff-governance/SKILL.md` |
| `.github/prompts/connect-integration-graphs.prompt.md` | `264` | `<= 300` | Contém `CLAUSE_LAZY_DOCS` em `<execution_protocol>` devido a `source_docs_lazy:` | Sincronizar `<execution_protocol>` via `sync_execution_protocol.py --apply`/`--check` |
| `.github/prompts/strategic-review.prompt.md` | `213` | `<= 300` | Contém `CLAUSE_LAZY_DOCS` em `<execution_protocol>` devido a `source_docs_lazy:` | Sincronizar `<execution_protocol>` via `sync_execution_protocol.py --apply`/`--check` |
| `.github/skills/handoff-governance/SKILL.md` | `296` | `<= 300` (margem de `4L`) | `source_docs:` lista `catalog.yaml`, `CLAUDE.md` (`145L`) e `copilot-instructions.md` (`43L`) | Adicionar `source_docs_lazy:` com `catalog.yaml` (`296` → `297` linhas `<= 300`) |
| `.github/skills/.index.json` | `1366` | Catálogo JSON | Entrada `handoff-governance` serializa `{name, tier, category, path, tools, related_agents, description}` | Não serializa `source_docs`/`source_docs_lazy`; permanece **íntegro e inalterado** |

### Validação do Mecanismo Lazy em Skills (`R-066` / `R-067`)

1. **Template Canônico (`.github/skills/templates/skill-template.md`, L19–20)**: define expressamente no frontmatter YAML que *"docs <= 300 linhas residem em `source_docs:` (full-load); apenas documentos volumosos (> 300 linhas) vão em `source_docs_lazy:` (consulta exclusiva via `context-mode/ctx_search` sob demanda)"*, vedando seções de herança ou pré-carregamento no corpo markdown.
2. **Validador Automatizado (`tests/governance_audit/test_r066_progressive_disclosure_budget.py`)**: inclui `(REPO_ROOT / ".github" / "skills", "**/SKILL.md")` em `TARGET_GLOBS` e inspeciona `fm.get("source_docs")` e `fm.get("source_docs_lazy")` via `_parse_frontmatter()`.
3. **Integridade de `.github/skills/.index.json`**: a entrada de `handoff-governance` no array `skills` de `.index.json` não armazena chaves `source_docs` ou `source_docs_lazy`; logo, a migração no frontmatter de `SKILL.md` preserva `.github/skills/.index.json` 100% íntegro sem mutação.

## 3. Estado Herdado e Exceções HITL Fora de Escopo Explícito

### 3.1 Tarefas Concluídas nos Planos Ancestrais (Não Reexecutadas)

- **Concluídas no plano raiz (`20261121-020000`) e ratificadas na emenda pai (`20261121-154500`)**: `T-01`, `T-03`, `T-04`, `T-05`.
- **Concluídas sob a emenda pai (`20261121-154500`)**: `T-02a`, `T-02b`, `T-02c`, `T-02d`, `T-02e` e `T-02f` (todos os 6 `.agent.md` alvo enxugados abaixo de `300` linhas; `T-02g` sucede **apenas** `T-02a`..`T-02f`).
- **Decisão Formal sobre `T-02-AUD` do Plano Pai (Sem Editar o Pai `APPROVED`)**: no plano pai/ancestral (`depends_on: ["T-09"]` / restrita ao lote `T-02a`..`T-02f`), registra-se a decisão de governança de preservar o plano pai `20261121-154500` **100% imutável** (sem edição) e realizar a **auditoria independente *read-only* pós-`T-02g` por `@agent-auditor` consolidada em `T-10` (`depends_on: ["T-09"]`)** — equivalente à re-execução integral da auditoria de orçamento `splitlines() <= 300` e partição `source_docs:`/`source_docs_lazy:` sobre `T-02a`..`T-02g`, complementando o gate determinístico imediato do `verification_command` de `T-02g` e a suíte `pytest` em `T-06`.

### 3.2 Arquivos Alterados na Worktree Aceitos como Fora de Escopo por Decisão HITL

| Artefato / Escopo | Estado na Worktree | Decisão Formal HITL |
|---|---|---|
| `.config/*` (`.config/idea_mcp.json`, `.config/vscode_mcp.json`) | Modificados (`M`) | **Aceitos como fora de escopo por HITL**. Não integram `allowed_files` e não devem sofrer edição, stage seletivo indevido nem rollback nesta onda. |
| `.github/agents/agent-router.agent.md` (`226L <= 300`) e `.github/agents/agent-root.agent.md` (`29L <= 300`) | Modificados (`M`) | **Aceitos como fora de escopo por HITL**. Permanecem fora de `allowed_files`; a falha pré-existente `test_generic_placeholders_in_workflow_and_router` continua isolada via `-k "not test_generic_placeholders_in_workflow_and_router"`, e ambos os arquivos já cumprem `R-066` (dispensando qualquer *waiver* em `HITL_ACCEPTED_OUT_OF_SCOPE`, que permanece `frozenset()`). |
| Contexto local inerte (`.github/instructions/local/**`, `*.local.*`) | Fora do repositório global | **Excluído estritamente de `allowed_files`** (`R-043` / `R-044`). |

## 4. DAG Remanescente e Micro-Tarefas de Execução

```text
T-02g (@governance-maintainer)
  └──► T-06 (@python-router → @python-arch-advisor → @python-test-engineer)
         └──► T-07 (@agent-auditor — Read-Only)
                └──► T-08 (@python-router → @python-arch-advisor → @python-test-engineer + @governance-maintainer)
                       └──► T-09 (@governance-maintainer)
                              └──► T-10 (@agent-auditor — Read-Only Pós-Execução)
```

### T-02g — Migração `R-066`/`R-067` em `connect-integration-graphs.prompt.md`, `strategic-review.prompt.md` e `handoff-governance/SKILL.md`

- **Status**: `pending`
- **Agente Responsável**: `@governance-maintainer`
- **`depends_on`**: `[]` *(raiz da DAG remanescente; sucede apenas `T-02a..T-02f` concluídas sob o plano pai `20261121-154500`; auditoria independente pós-`T-02g` consolidada/re-executada em `T-10` [`depends_on: ["T-09"]`], sem editar o plano pai `APPROVED`)*
- **`target_files`**:
  - `.github/prompts/connect-integration-graphs.prompt.md`
  - `.github/prompts/strategic-review.prompt.md`
  - `.github/skills/handoff-governance/SKILL.md`
- **Escopo de Execução**:
  1. Em `.github/prompts/connect-integration-graphs.prompt.md` (`264` linhas): mover `'.github/agents/tech-solution-architect.agent.md'` (`211` linhas `<= 300`) de `source_docs_lazy:` para `source_docs:` e remover a chave vazia `source_docs_lazy:`.
  2. Em `.github/prompts/strategic-review.prompt.md` (`213` linhas): mover `'.github/agents/governance-factory.agent.md'` (`268` linhas `<= 300`) de `source_docs_lazy:` para `source_docs:` e remover a chave vazia `source_docs_lazy:`.
  3. Executar `python tools/agent_protocol_sync/sync_execution_protocol.py --apply` e validar com `--check`, sincronizando a remoção de `CLAUSE_LAZY_DOCS` no bloco `<execution_protocol>` dos dois prompts (sem tocar em nenhum arquivo fora de `target_files`).
  4. Em `.github/skills/handoff-governance/SKILL.md` (`296` linhas): mover `.github/agents/catalog.yaml` (`2168` linhas `> 300`) de `source_docs:` para `source_docs_lazy:` no frontmatter YAML (conforme `.github/skills/templates/skill-template.md` e `R-066`/`R-067`), mantendo `CLAUDE.md` e `.github/copilot-instructions.md` em `source_docs:`, garantindo que `handoff-governance/SKILL.md` permaneça `<= 300` linhas (`297` linhas esperadas) e que `.github/skills/.index.json` permaneça inalterado e íntegro.
- **`verification_command`**:
  ```bash
  python tools/agent_protocol_sync/sync_execution_protocol.py --check && node -e "const fs=require('fs'),path=require('path');const linesTxt=t=>!t?0:t.split(/\r\n|\r|\n/).length-(/(?:\r\n|\r|\n)$/.test(t)?1:0);const lines=f=>linesTxt(fs.readFileSync(f,'utf8'));for(const f of['.github/prompts/connect-integration-graphs.prompt.md','.github/prompts/strategic-review.prompt.md','.github/skills/handoff-governance/SKILL.md']){if(lines(f)>300)throw new Error(f+'>300L');}const parseFm=txt=>{const m=txt.match(/^---\r?\n([\s\S]*?)\r?\n---/);if(!m)return{sd:[],sdl:[]};const ext=re=>{const r=re.exec(m[1]);return r?r[1].split(/\r?\n/).map(l=>l.replace(/^\s*-\s*|\s*$/g,'').replace(/^['\x22]|['\x22]$/g,'')).filter(Boolean):[];};return{sd:ext(/^source_docs:[ \t]*\r?\n((?:[ \t]+-[ \t]+[^\r\n]+(?:\r?\n|$))+)/m),sdl:ext(/^source_docs_lazy:[ \t]*\r?\n((?:[ \t]+-[ \t]+[^\r\n]+(?:\r?\n|$))+)/m)};};const walk=(d,re,out=[])=>{for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.name==='templates')continue;const p=path.join(d,e.name);if(e.isDirectory())walk(p,re,out);else if(re.test(e.name))out.push(p);}return out;};const targets=[...walk('.github/agents',/\.agent\.md$/),...walk('.github/skills',/^SKILL\.md$/),...walk('.github/prompts',/\.prompt\.md$/)];let checked=0;for(const tf of targets){const {sd,sdl}=parseFm(fs.readFileSync(tf,'utf8'));checked+=sd.length+sdl.length;for(const d of sd)if(lines(d)>300)throw new Error('full-load>300:'+tf+'->'+d);for(const d of sdl)if(lines(d)<=300)throw new Error('lazy<=300:'+tf+'->'+d);}if(checked===0)throw new Error('vacuous-parse:0-docs');const idx=JSON.parse(fs.readFileSync('.github/skills/.index.json','utf8'));if(!Array.isArray(idx.skills)||!idx.skills.some(s=>s.name==='handoff-governance'&&s.path==='.github/skills/handoff-governance/SKILL.md'))throw new Error('.index.json invalid');console.log('T-02g VERIFIED OK:',targets.length,'targets,',checked,'doc-refs');"
  ```
- **Prova de Não-Vacuidade (Caso Negativo e Positivo Validados em Memória)**:
  - *Causa raiz corrigida*: eliminado `new RegExp('^'+k+':\s*...')` (onde `\s` degradava para `'s'` dentro de literal de string JS, zerando os matches) em favor de literais de regex `/^source_docs:.../` e `/^source_docs_lazy:.../`, contagem idêntica a `splitlines()` e guarda `checked===0` contra parse vacuoso.
  - *Caso negativo reproduzível (`catalog.yaml` em `source_docs:` → `rc = 1`)*: `node -e "const fs=require('fs');const linesTxt=t=>!t?0:t.split(/\r\n|\r|\n/).length-(/(?:\r\n|\r|\n)$/.test(t)?1:0);const lines=f=>linesTxt(fs.readFileSync(f,'utf8'));const parseFm=txt=>{const m=txt.match(/^---\r?\n([\s\S]*?)\r?\n---/);if(!m)return{sd:[],sdl:[]};const ext=re=>{const r=re.exec(m[1]);return r?r[1].split(/\r?\n/).map(l=>l.replace(/^\s*-\s*|\s*$/g,'').replace(/^['\x22]|['\x22]$/g,'')).filter(Boolean):[];};return{sd:ext(/^source_docs:[ \t]*\r?\n((?:[ \t]+-[ \t]+[^\r\n]+(?:\r?\n|$))+)/m),sdl:ext(/^source_docs_lazy:[ \t]*\r?\n((?:[ \t]+-[ \t]+[^\r\n]+(?:\r?\n|$))+)/m)};};const {sd}=parseFm('---\nname: fixture\nsource_docs:\n  - .github/agents/catalog.yaml\n---\n');for(const d of sd)if(lines(d)>300)throw new Error('full-load>300:fixture/SKILL.md->'+d);"` falha deterministicamente com `exit code 1` (`Error: full-load>300:fixture/SKILL.md->.github/agents/catalog.yaml`); contra a worktree pré-`T-02g` também retorna `rc = 1` em `.github/skills/handoff-governance/SKILL.md`.
  - *Caso positivo em memória (estado pós-`T-02g` simulado sobre os `169` alvos ativos)*: retorna `rc = 0` (`T-02g VERIFIED OK: 169 targets, 1048 doc-refs`).
- **Critério Binário de Aceite**: Exit code `0`, zero artefatos ativos em `TARGET_GLOBS` com documento `> 300` linhas em `source_docs:` ou `<= 300` linhas em `source_docs_lazy:`, `sync_execution_protocol.py --check` com drift zero, `handoff-governance/SKILL.md <= 300` linhas, `.github/skills/.index.json` JSON válido e íntegro, e recibo auditável emitido para desbloqueio de `T-06`.

### T-06 — Implementação/Validação da Suíte Automatizada de Orçamento `R-066`

- **Status**: `pending`
- **Agente Responsável**: `@python-router` → `@python-arch-advisor` → `@python-test-engineer` *(`R-055` Q3 — `@governance-maintainer` vetado para `*.py`/`pytest`)*
- **`depends_on`**: `["T-02g"]`
- **Subplano Técnico Vinculado (Gate 2)**: `docs/plans/implementation/20261121-160000-governance-maintenance-t06-r066-budget-suite.md` *(reaberto em `DRAFT` / `approved: false`)*
- **`target_files`**:
  - `tests/governance_audit/test_r066_progressive_disclosure_budget.py`
- **Escopo de Execução**:
  - Executar o subplano técnico `20261121-160000-governance-maintenance-t06-r066-budget-suite.md` somente após `T-02g` concluída e validada por seu `verification_command` não-vacuoso (com auditoria independente pós-`T-02g` consolidada em `T-10`, `depends_on: ["T-09"]`), preservando `import subprocess` e `import sys` (usados por `test_standard_agents_execution_protocol_propagated_with_source_docs_lazy_item`), mantendo `HITL_ACCEPTED_OUT_OF_SCOPE = frozenset()` (sem *waiver*), removendo `LAZY_ALLOWLIST` e `test_sync_lazy_source_docs_check_returns_zero`, e validando universalmente o teto de `300` linhas sobre `source_docs:`, `source_docs_lazy:`, `.agent.md` e `SKILL.md`.
- **`verification_command`**:
  ```bash
  timeout 60s bash scripts/dev/py-test.sh tests/governance_audit/ -k "not test_generic_placeholders_in_workflow_and_router" -q
  ```
- **Critério Binário de Aceite**: Exit code `0` na suíte `tests/governance_audit/` (isolada apenas da falha pré-existente `test_generic_placeholders_in_workflow_and_router`), `HITL_ACCEPTED_OUT_OF_SCOPE == frozenset()` e zero arquivos fora de `target_files` alterados.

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
  - Executar a auditoria independente *read-only* pós-`T-02g` (consolidando/re-executando a aferição de contagens `splitlines() <= 300` e partição `source_docs:` vs `source_docs_lazy:` acumulada sobre `T-02a..T-02g` sem editar o plano pai `20261121-154500`), além de validar simetria de mutações contra `allowed_files` (`within_allowed_files: true`, `out_of_scope_files: []`), imutabilidade do plano pai, deste plano durante `T-02a`..`T-09` e de `.github/agents/agent-router.agent.md`, conformidade `<= 300` linhas em 100% dos agents/skills ativos e integridade de todos os *receipts* de `T-02a`..`T-09`.
- **`verification_command`**:
  - `python tools/agent_protocol_sync/sync_execution_protocol.py --check && node -e "const {execFileSync}=require('child_process');execFileSync('python',['-m','pytest','tests/governance_audit/','-k','not test_generic_placeholders_in_workflow_and_router','-q'],{stdio:'inherit',timeout:60000});"`

### 4.1 Matriz de Simetria `allowed_files × T-NN` (`R-064`)

| # | Entrada em `allowed_files` | Tarefa(s) Alvo (`T-NN`) | Operação Prevista |
|---|---|---|---|
| 1 | `.github/prompts/connect-integration-graphs.prompt.md` | `T-02g` | Promoção para `source_docs:` + sync `<execution_protocol>` (`<= 300L`) |
| 2 | `.github/prompts/strategic-review.prompt.md` | `T-02g` | Promoção para `source_docs:` + sync `<execution_protocol>` (`<= 300L`) |
| 3 | `.github/skills/handoff-governance/SKILL.md` | `T-02g` | Migração de `catalog.yaml` para `source_docs_lazy:` (`<= 300L`) |
| 4 | `tests/governance_audit/test_r066_progressive_disclosure_budget.py` | `T-06` | Adequação da suíte de orçamento `R-066` (`splitlines()`) |
| 5 | `tests/governance_audit/test_sync_required_source_docs_invariants.py` | `T-08` | Saneamento pós-remoção de `agent_source_docs_sync` |
| 6 | `tests/governance_audit/test_playwright_mcp_frontend_governance.py` | `T-08` | Saneamento de referências ao sincronizador legado |
| 7 | `tests/governance_audit/test_telemetry_emission_governance.py` | `T-08` | Saneamento de referências ao sincronizador legado |
| 8 | `tools/agent_source_docs_sync/**` | `T-08` | Descomissionamento/remoção atômica do diretório legado |
| 9 | `.github/workflows/routing-quality-gate.yml` | `T-08` | Remoção do step CI `sync_lazy_source_docs.py` |
| 10 | `.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md` | `T-09` | Saneamento documental normativo pós-`T-07` |
| 11 | `CHANGELOG.md` | `T-09` | Registro auditável da migração `R-066` e descomissionamento |

> **Cobertura `1:1` verificada**: `11/11` entradas de `allowed_files` são alvo de ao menos uma micro-tarefa mutável (`0` entradas órfãs); `T-07` e `T-10` operam com `target_files: []` (*read-only* sob `@agent-auditor` `R-025`).

## 5. Checklist de Conformidade Pré-HITL (`R-064` / `R-043` / `R-066`)

- [x] Planos `APPROVED` (`20261121-020000` e `20261121-154500`) preservados 100% imutáveis.
- [x] Frontmatter `R-064` completo em `status: DRAFT` / `approved: false`, com `parent_plan_ref`, `related-planning-doc`, `rollback_plan` e `allowed_files` livre de `.github/instructions/local/**` e `*.local.*`.
- [x] Contagens reais verificadas antes da escrita (`tech-solution-architect.agent.md`: `211L`; `governance-factory.agent.md`: `268L`; `catalog.yaml`: `2168L`; `handoff-governance/SKILL.md`: `296L`; `.index.json`: `1366L`).
- [x] Mecanismo lazy em `SKILL.md` (`source_docs_lazy:`) validado contra `.github/skills/templates/skill-template.md` e `test_r066_progressive_disclosure_budget.py`, mantendo `.github/skills/.index.json` íntegro.
- [x] Exceções HITL fora de escopo (`.config/*`, `agent-router.agent.md`, `agent-root.agent.md`) formalmente documentadas.
- [x] DAG remanescente encadeada `T-02g → T-06 → T-07 → T-08 → T-09 → T-10`.
- [ ] Revisão cética Pré-HITL por `@plan-critic`.

## 6. Parecer do Revisor Cético Pré-HITL (R-064)

- **Revisor**: `@plan-critic`
- **Workflow Trace ID**: `wf-gov-plan-rereview-001`
- **Rodadas de Revisão (`review_rounds`)**: `2`
- **Validação Estrutural (`review_tier1`)**: `PASS`
- **Veredito (`review_verdict`)**: `PASS_WITH_NITS`
- **Resumo de Achados (`critic_findings_summary`)**: `0` `BLOCKER` / `0` `HIGH` (`majors`) / `0` `MEDIUM` / `0` `LOW` (`minors`) / `2` `NIT` (`author_ref: "@governance-factory"`).

| # | Severidade | Achado / Observação Não-Bloqueante (`NIT`) | Orientação para Execução / Gate HITL |
|---|---|---|---|
| 1 | `NIT` | Os `verification_command` de `T-07`..`T-10` são *one-liners* longos (`node -e` + `pytest`). | Durante a execução de `T-07`..`T-10`, o executor deve conferir explicitamente o *exit code* (`0`) e a saída esperada de cada comando antes de emitir o `receipt`. |
| 2 | `NIT` | Exceção HITL `test_generic_placeholders_in_workflow_and_router` mantida (§ 3.2). | Filtro `-k "not test_generic_placeholders_in_workflow_and_router"` permanece vigente conforme exceção HITL formalizada na § 3.2. |
