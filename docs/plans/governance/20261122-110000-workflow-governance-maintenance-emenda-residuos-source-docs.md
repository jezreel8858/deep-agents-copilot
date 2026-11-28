---
plan_id: "20261122-110000-workflow-governance-maintenance-emenda-residuos-source-docs"
title: "Emenda de Governança — Saneamento de Resíduos Pós-Remoção de source_docs e Regra de Concisão"
status: APPROVED
approved: true
author: "@agent-auditor"
plan_type: "governance"
created_at: "2026-11-22"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-gov-plan-rereview-001"
session_id: "sess-20261121-gov-rereview-001"
parent_plan_ref: "docs/plans/governance/20261122-090000-remocao-frontmatter-source-docs-r066-progressive-disclosure.md"
related-planning-doc: "docs/plans/implementation/20261122-100000-governance-maintenance-remocao-source-docs-py.md"
review_verdict: "PASS_WITH_NITS"
review_rounds: 1
review_tier1: "PASS"
reviewer: "@plan-critic"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 0
  minors: 1
  nits: 1
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@agent-auditor"
lessons_extracted: false
rollback_plan: |-
  Pré-commit: git restore --staged --worktree -- .github/skills/governance-factory-patterns/SKILL.md .github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md .github/skills/task-decomposition-patterns/references/plan-template-feature.md docs/plans/README.md tests/governance_audit/test_root_instruction_file_budget.py. Pós-commit: obter o hash real do commit da emenda via AMENDMENT_COMMIT_SHA=$(git log -n 1 --format=%H --grep='20261122-110000-workflow-governance-maintenance-emenda-residuos-source-docs') e executar git revert --no-edit "$AMENDMENT_COMMIT_SHA" seguido de python -m pytest tests/governance_audit/test_source_docs_frontmatter_absence_governance.py tests/governance_audit/test_root_instruction_file_budget.py -q.
allowed_files:
  - ".github/skills/governance-factory-patterns/SKILL.md"
  - ".github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md"
  - ".github/skills/task-decomposition-patterns/references/plan-template-feature.md"
  - "docs/plans/README.md"
  - "tests/governance_audit/test_root_instruction_file_budget.py"
---

# Emenda de Governança — Saneamento de Resíduos Pós-Remoção de `source_docs` e `R-066`

## 1. Contexto e Objetivo

Durante a validação da onda `wf-gov-remove-source-docs-001`, foram identificados resíduos pontuais de menções a `required_source_docs_rules.json`, `Source_docs` e `R-066` em 3 arquivos de `.github/skills/` e em `docs/plans/README.md`, além de falha de continuidade numérica em `tests/governance_audit/test_root_instruction_file_budget.py`. Como os planos pai já estão `APPROVED` e imutáveis por força da R-064 (`docs/plans/governance/20261122-090000-remocao-frontmatter-source-docs-r066-progressive-disclosure.md` e `docs/plans/implementation/20261122-100000-governance-maintenance-remocao-source-docs-py.md`), esta emenda curta `DRAFT` (`approved: false`) formaliza o escopo residual (`plan_drift`) para revisão cética (`@plan-critic`) e Gate HITL.

Confirmação em disco sobre `docs/plans/README.md`: trata-se do guia normativo **vivo** da taxonomia `docs/plans/` (118 linhas, sem prefixo de timestamp `AAAAMMDD-HHMMSS-`), e não de um plano histórico datado imutável.

## 2. Opções Consideradas e Decisão Técnica Adotada

- **Decisão adotada**: Emitir emenda curta `DRAFT` vinculada via `parent_plan_ref` ao plano de governança pai e `related-planning-doc` ao subplano de implementação Python, removendo cirurgicamente os resíduos nos 4 arquivos vivos **sem adicionar links substitutos** (diretriz HITL), condicionando `E-05` (`test_root_instruction_file_budget.py`) à deliberação humana sobre o salto `R-065` → `R-067`, e concluindo com validação read-only de sensor/baselines/dry-run (`E-03`) e auditoria consolidada dos 3 planos (`E-04`).

## 3. Alternativas Rejeitadas

- **Editar `allowed_files` dos planos pai `APPROVED`**: rejeitado por violar a imutabilidade pós-aprovação R-064.
- **Tratar `docs/plans/README.md` como plano histórico imutável ou omitir `E-02` apoiando-se na isenção do sensor**: rejeitado. Registra-se que o sensor `tests/governance_audit/test_source_docs_frontmatter_absence_governance.py` (`_is_exempt_historical_path`) **já isenta** `docs/plans/README.md` (por pertencer ao prefixo `docs/plans/`), de modo que mantê-lo intocado não quebraria o sensor automatizado; contudo, apenas planos datados `docs/plans/{tipo}/AAAAMMDD-HHMMSS-*.md` são registros históricos congelados, enquanto `docs/plans/README.md` é documentação viva ativa — portanto, `E-02` é mantida estritamente em cumprimento à diretriz do Gate HITL por higiene normativa.
- **Inserir links substitutos nas skills/templates editados**: rejeitado por vedação explícita do Gate HITL ("sem adicionar links").
- **Renumerar `R-067` e `R-068` globalmente**: rejeitado por alto blast radius e quebra de rastreabilidade histórica.

## 4. Escopo Mapeado em Disco e Não-Escopo

| Tarefa | Arquivo-Alvo (`allowed_files`) | Linha(s) Validada(s) | Evidência Atual em Disco e Ação Cirúrgica |
|---|---|---|---|
| `E-01` | `.github/skills/governance-factory-patterns/SKILL.md` | L88 | `- **Q2 (Template Canônico / Herança)**: deve ser propagado para \`.github/{agents,prompts,skills}/templates/\` ou \`required_source_docs_rules.json\`?` → remover ` ou \`required_source_docs_rules.json\`` (sem adicionar links). |
| `E-01` | `.github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md` | L78 | `\| Source_docs \| ✅ obrigatório \| ✅ \| ✅ obrigatório \| ✅ \|` → remover a linha da tabela (sem adicionar links). |
| `E-01` | `.github/skills/task-decomposition-patterns/references/plan-template-feature.md` | L3 | `> Referência detalhada (lazy) — carregada via \`references/\` por Progressive Disclosure (R-066).` → remover ` por Progressive Disclosure (R-066)` (sem adicionar links). |
| `E-02` | `docs/plans/README.md` | L3 e L81 | L3 (`...conforme a norma **R-064** e o limite de concisão **R-066** (≤ 300 linhas).`) e L81 (`## 5. Template Base de Plano e Micro-Tarefas Atômicas (R-064 / R-066 / R-068)`) → remover menções a `R-066` e `(≤ 300 linhas)` associado (sem adicionar links). |
| `E-05` | `tests/governance_audit/test_root_instruction_file_budget.py` | L43–L51 | **Condicional HITL**: `test_claude_md_normative_rules_continuity` falha hoje na L51 (`AssertionError: Regra R-066 ausente do índice de CLAUDE.md`). Se confirmado gap intencional `R-065`→`R-067`, excluir apenas o inteiro `66` do loop `range(1, 69)` preservando `max == 68`. |

**Não-Escopo**: qualquer edição nos dois planos pai `APPROVED`, em planos históricos datados sob `docs/plans/{tipo}/AAAAMMDD-HHMMSS-*.md`, adição de links substitutos em skills/README, ou alteração de `CLAUDE.md`.

## 5. Micro-Tarefas Atômicas de Execução (R-068)

- **`E-01` — Remoção de resíduos nos 3 arquivos de `.github/skills/`**
  - `owner_agent`: `@governance-maintainer`
  - `depends_on`: `[]`
  - `target_files`:
    - `.github/skills/governance-factory-patterns/SKILL.md`
    - `.github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md`
    - `.github/skills/task-decomposition-patterns/references/plan-template-feature.md`
  - `action`: Remover a menção a `required_source_docs_rules.json` em `SKILL.md` (L88), a linha `| Source_docs | ... |` em `artifact-specs-and-stack-topology.md` (L78) e o trecho `por Progressive Disclosure (R-066)` em `plan-template-feature.md` (L3), estritamente sem adicionar links (HITL).
  - `verification_command`: `node -e "const fs=require('fs');const f=['.github/skills/governance-factory-patterns/SKILL.md','.github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md','.github/skills/task-decomposition-patterns/references/plan-template-feature.md'];const hits=f.flatMap(p=>fs.readFileSync(p,'utf8').split(/\r?\n/).map((l,i)=>/source_docs|R-066|required_source_docs_rules/i.test(l)?p+':'+(i+1):null).filter(Boolean));if(hits.length){console.error(hits);process.exit(1);}console.log('E-01_OK');"`
  - `done_criteria`: Zero ocorrências residuais nos 3 arquivos e nenhum link novo adicionado.

- **`E-02` — Saneamento do arquivo vivo `docs/plans/README.md`**
  - `owner_agent`: `@governance-maintainer`
  - `depends_on`: `["E-01"]`
  - `target_files`:
    - `docs/plans/README.md`
  - `action`: Remover as menções residuais a `R-066` nas linhas L3 e L81 de `docs/plans/README.md`, preservando `R-064` e `R-068` e sem adicionar links (higiene normativa conforme diretriz HITL, embora o sensor `_is_exempt_historical_path` já isente `docs/plans/README.md`).
  - `verification_command`: `node -e "const s=require('fs').readFileSync('docs/plans/README.md','utf8');if(/R-066|source_docs/i.test(s)){process.exit(1);}console.log('E-02_OK');"`
  - `done_criteria`: Zero menções a `R-066` ou `source_docs` em `docs/plans/README.md`.

- **`E-05` — Ajuste condicional de `test_claude_md_normative_rules_continuity` (Condicional HITL)**
  - `owner_agent`: `@python-test-engineer`
  - `depends_on`: `["E-02"]`
  - `target_files`:
    - `tests/governance_audit/test_root_instruction_file_budget.py`
  - `action`: **Executar somente se o Gate HITL confirmar que o gap `R-065` → `R-067` em `CLAUDE.md` é intencional** (caso o HITL dispense `E-05`, registrar `E-05` como dispensada/satisfeita para liberar `E-03`). Quando autorizada, atualizar `test_claude_md_normative_rules_continuity` (L43–L51) em `tests/governance_audit/test_root_instruction_file_budget.py` excluindo apenas o inteiro `66` de `range(1, 69)` sem literais banidos pelo sensor de ausência e mantendo o limite superior `max == 68`.
  - `verification_command`: `python -m pytest tests/governance_audit/test_root_instruction_file_budget.py tests/governance_audit/test_source_docs_frontmatter_absence_governance.py -q`
  - `manual_verification`: Conferir manualmente no `git diff -- tests/governance_audit/test_root_instruction_file_budget.py` que **somente o inteiro `66` é excluído** da sequência avaliada e que **`max == 68` (`range(1, 69)`) permanece intacto** (sem suprimir `67` ou `68`).
  - `done_criteria`: Se autorizada pelo HITL, `test_root_instruction_file_budget.py` 100% verde sem acionar o sensor de ausência e `git diff` conferido manualmente confirmando exclusão exclusiva do inteiro `66` com `max == 68` preservado; se dispensada pelo HITL, registrada como dispensada e tratada como satisfeita por `E-03`.

- **`E-03` — Validação Read-Only do sensor de ausência, `NEW_FAILURES == []` nos baselines e dry-run zero-hits**
  - `owner_agent`: `@python-test-engineer`
  - `depends_on`: `["E-02", "E-05"]` *(nota de orquestração: caso `E-05` seja dispensada pelo Gate HITL, `E-03` DEVE tratar a dependência `E-05` em `depends_on` como satisfeita e prosseguir normalmente após `E-02`)*
  - `target_files`: `[]`
  - `action`: Tratar `E-05` como dependência satisfeita tanto quando concluída (`done`) quanto quando formalmente dispensada pelo Gate HITL. Em modo estritamente read-only (`DAC_TEST_TIMEOUT=300`): (1) executar `tests/governance_audit/test_source_docs_frontmatter_absence_governance.py`; (2) executar as suítes comparando falhas com caminhos normalizados (`\\` → `/`) contra `tmp/baseline-governance-audit-failures.txt` e `tmp/baseline-routing-operational-gateway-failures.txt`, validando `NEW_FAILURES == []`; (3) executar o dry-run zero-hits sobre os arquivos rastreados elegíveis confirmando zero tokens legados remanescentes.
  - `verification_command`: `node -e "const fs=require('fs'),{spawnSync}=require('child_process');const env={...process.env,DAC_TEST_TIMEOUT:'300'};const norm=s=>s.replace(/\\\\/g,'/').trim();const loadBase=p=>new Set(fs.readFileSync(p,'utf8').split(/\r?\n/).map(norm).filter(Boolean));const s1=spawnSync('python',['-m','pytest','tests/governance_audit/test_source_docs_frontmatter_absence_governance.py','-q'],{encoding:'utf8',env});if(s1.status!==0){console.error(s1.stdout,s1.stderr);process.exit(1);}const checkSuite=(args,baseFile)=>{const base=loadBase(baseFile);const r=spawnSync('python',['-m','pytest',...args,'-q','--tb=no','-rfE'],{encoding:'utf8',env,maxBuffer:64*1024*1024});const out=norm((r.stdout||'')+'\n'+(r.stderr||''));const cur=[...new Set([...out.matchAll(/^(?:FAILED|ERROR)\s+(\S+)/gm)].map(m=>norm(m[1])))];const nf=cur.filter(x=>!base.has(x));if(nf.length){console.error('NEW_FAILURES',baseFile,nf);process.exit(1);}};checkSuite(['tests/governance_audit/'],'tmp/baseline-governance-audit-failures.txt');checkSuite(['tests/routing_gate/','tests/operational_flow/','deploy/local-chat-gateway/tests'],'tmp/baseline-routing-operational-gateway-failures.txt');console.log('E-03_PASS: NEW_FAILURES=[]');"`
  - `done_criteria`: Sensor `test_source_docs_frontmatter_absence_governance.py` 100% verde, `NEW_FAILURES == []` frente aos dois baselines (normalizando `\\`→`/` e `DAC_TEST_TIMEOUT>=300`) e dry-run zero-hits aprovado (independentemente de `E-05` ter sido executada ou dispensada pelo HITL).

- **`E-04` — Auditoria Pós-Execução Final Consolidada da Onda**
  - `owner_agent`: `@agent-auditor`
  - `depends_on`: `["E-03"]`
  - `target_files`: `[]`
  - `action`: Auditar em modo read-only o `plan_conformance` consolidado dos 3 planos da onda (`20261122-090000-remocao-frontmatter-source-docs-r066-progressive-disclosure.md`, `20261122-100000-governance-maintenance-remocao-source-docs-py.md` e esta emenda) e validar a paridade documental de contagens/Mermaid via invocação de módulo Python.
  - `verification_command`: `python -m tools.governance_sync.sync_docs_counts_and_mermaid --check`
  - `done_criteria`: Parecer final `CONFORME` nos 3 planos, zero arquivos fora da união de `allowed_files` e `sync_docs_counts_and_mermaid --check` com exit code 0.

## 6. Pendências Fora de Escopo dos Planos Pai e Decisões Necessárias

1. **`test_claude_md_normative_rules_continuity` (FALHA CONFIRMADA EM DISCO — Decisão HITL Necessária)**:
   - Verificação executada em disco neste planejamento: **FALHOU** (`FAILED tests/governance_audit/test_root_instruction_file_budget.py::test_claude_md_normative_rules_continuity` — `AssertionError: Regra R-066 ausente do índice de CLAUDE.md`, linha 51).
   - O arquivo `tests/governance_audit/test_root_instruction_file_budget.py` estava fora de `allowed_files` dos planos pai `APPROVED`.
   - **Decisão HITL necessária**: confirmar que o gap numérico `R-065` → `R-067` em `CLAUDE.md` é intencional; se confirmado, autorizar `E-05` (`@python-test-engineer`, com `66` excluído numericamente de `range(1, 69)`, `max == 68` preservado e conferência manual do `git diff`) antes de `E-03`; caso dispensada pelo HITL, `E-03` trata `E-05` como dependência satisfeita.
2. **Errata operacional de `verification_command` do `T-10` do plano pai (`20261122-090000-...` imutável)**:
   - O plano pai registrava `python tools/governance_sync/sync_docs_counts_and_mermaid.py --check`; a invocação canônica obrigatória na onda é `python -m tools.governance_sync.sync_docs_counts_and_mermaid --check` (validada neste turno com exit code 0 e 0 drifts em 18 artefatos, e incorporada em `E-04`).

## 7. Plano de Rollback

1. **Pré-commit**: `git restore --staged --worktree -- .github/skills/governance-factory-patterns/SKILL.md .github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md .github/skills/task-decomposition-patterns/references/plan-template-feature.md docs/plans/README.md tests/governance_audit/test_root_instruction_file_budget.py`
2. **Pós-commit**: Resolver o hash real do commit da emenda no histórico Git (ex.: `AMENDMENT_COMMIT_SHA=$(git log -n 1 --format=%H --grep="20261122-110000-workflow-governance-maintenance-emenda-residuos-source-docs")` ou `git log -n 1 --format=%H -- docs/plans/README.md .github/skills/governance-factory-patterns/SKILL.md`, verificando que `$AMENDMENT_COMMIT_SHA` é não vazio) e executar `git revert --no-edit "$AMENDMENT_COMMIT_SHA"` (evitando `HEAD` relativo caso haja commits posteriores, sem uso de placeholders), seguido de `python -m pytest tests/governance_audit/test_source_docs_frontmatter_absence_governance.py tests/governance_audit/test_root_instruction_file_budget.py -q`.

## Parecer do Revisor Cético Pré-HITL (R-064)

- **Revisor**: `@plan-critic`
- **Workflow Trace ID**: `wf-gov-remove-source-docs-001`
- **Rodadas de Revisão (`review_rounds`)**: `1`
- **Validação Estrutural (`review_tier1`)**: `PASS`
- **Veredito (`review_verdict`)**: `PASS_WITH_NITS`
- **Resumo de Achados (`critic_findings_summary`)**: `0 BLOCKER`, `0 HIGH`, `1 MEDIUM`, `2 LOW`, `1 NIT`, `1 UNKNOWN`

### Registro de Achados e Ajustes Incorporados (R-065)

| Severidade | Alvo | Achado do `@plan-critic` | Resolução Aplicada no Plano (`DRAFT`) |
|---|---|---|---|
| `MEDIUM` | `E-03` (`depends_on`) | `E-03` listava `E-05` em `depends_on` sem explicitar desbloqueio quando `E-05` for dispensada pelo Gate HITL. | Incorporado em `E-03` e `E-05`: se `E-05` for dispensada pelo HITL, `E-03` trata `E-05` como dependência satisfeita. |
| `LOW` | `§3` (`docs/plans/README.md`) | Explicitar que o sensor já isenta `docs/plans/README.md` e que `E-02` decorre da diretriz HITL por higiene normativa. | Registrado em `§3` (e referenciado em `E-02`) que `_is_exempt_historical_path` já isenta `docs/plans/README.md`, mantendo-se `E-02` por diretriz HITL de higiene da documentação viva. |
| `LOW` | `E-05` (verificação manual) | Exigir conferência manual no diff garantindo que apenas o inteiro `66` é excluído e `max == 68` permanece. | Adicionado `manual_verification` e critério em `done_criteria` de `E-05` exigindo conferência no `git diff` de que só `66` é excluído e `max == 68` (`range(1, 69)`) permanece intacto. |
| `NIT` | `§7` (rollback pós-commit) | Usar o hash do commit da emenda no rollback pós-commit em vez de `HEAD`, sem placeholders. | Atualizados `§7` e `rollback_plan` com resolução determinística do hash real via `git log -n 1 --format=%H` (`AMENDMENT_COMMIT_SHA`) para `git revert --no-edit`, sem placeholders. |
| `UNKNOWN` | `§6` / `E-05` (Gate HITL) | Confirmação humana pendente sobre a intencionalidade do salto numérico `R-065` → `R-067` em `CLAUDE.md`. | Mantido explícito para deliberação no Gate HITL (`approved: false`, `status: DRAFT`). |
