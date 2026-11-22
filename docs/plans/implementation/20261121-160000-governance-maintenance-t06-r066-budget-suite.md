---
plan_id: "20261121-160000-governance-maintenance-t06-r066-budget-suite"
title: "Plano de Implementação Técnica (T-06) — Adequação da Suíte de Orçamento R-066"
status: APPROVED
approved: true
author: "@python-arch-advisor"
plan_type: "implementation"
tier: "light"
created_at: "2026-11-21"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-gov-plan-rereview-001"
session_id: "sess-20261121-gov-rereview-001"
parent_plan_ref: "docs/plans/governance/20261121-173000-emenda-t02g-prompts-skill-r066-progressive-disclosure.md"
related-planning-doc: "docs/plans/governance/20261121-173000-emenda-t02g-prompts-skill-r066-progressive-disclosure.md"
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
  nits: 1
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@python-arch-advisor"
rollback_plan: "Pré-commit: git restore tests/governance_audit/test_r066_progressive_disclosure_budget.py (ou git checkout -- tests/governance_audit/test_r066_progressive_disclosure_budget.py). Pós-commit: git revert --no-edit HEAD seguido de reexecução da suíte escopada tests/governance_audit/."
allowed_files:
  - "tests/governance_audit/test_r066_progressive_disclosure_budget.py"
---

# Plano de Implementação Técnica (`T-06`) — Adequação da Suíte de Orçamento `R-066`

## 1. Escopo e Vínculo de Linhagem (`R-064` / `R-055`)

Subplano técnico **Tier Light** (Gate 2) subordinado diretamente ao **plano pai** `docs/plans/governance/20261121-173000-emenda-t02g-prompts-skill-r066-progressive-disclosure.md` (`parent_plan_ref` / `related-planning-doc`, que sucede a emenda ancestral `20261121-154500-emenda-migracao-r066-progressive-disclosure.md` mantida `APPROVED` e imutável), detalhando exclusivamente a micro-tarefa `T-06`. Atende à fronteira territorial `R-055` (Q3), delegando a manutenção e execução de `pytest` sobre `*.py` à cadeia `@python-router` → `@python-arch-advisor` → `@python-test-engineer`.

- **Plano pai direto (`parent_plan_ref`)**: `docs/plans/governance/20261121-173000-emenda-t02g-prompts-skill-r066-progressive-disclosure.md`.
- **Arquivo único autorizado (`allowed_files`)**: `tests/governance_audit/test_r066_progressive_disclosure_budget.py` (`352` linhas via `splitlines()` no baseline atual), em simetria `1:1` estrita com as sub-tarefas mutáveis `T-02a`..`T-02e`.
- **Método canônico fixo de contagem de linhas (`R-066`)**: toda aferição de linhas em `source_docs:`, `source_docs_lazy:`, `.agent.md` e `SKILL.md` DEVE usar exclusivamente `len(path.read_text(encoding="utf-8").splitlines())` (via helper `_doc_line_count` / `.splitlines()`, vedado `.split("\n")` ou `wc -l`, garantindo invariância CRLF/LF e trailing newline).
- **Executor designado**: `@python-test-engineer`.
- **Script canônico de teste verificado**: `scripts/dev/py-test.sh` (presente no repositório com `scripts/dev/lib/resolve.sh`).
- **Pré-condição obrigatória de execução (`depends_on: ["T-02g"]`)**: a tarefa `T-02g` (`@governance-maintainer`) do plano pai `20261121-173000-emenda-t02g-prompts-skill-r066-progressive-disclosure.md` DEVE estar concluída e aprovada em seu `verification_command` não-vacuoso antes do início de `T-01`/`T-02a` neste subplano (com auditoria independente *read-only* pós-`T-02g` consolidada em `T-10 do plano 1`).
- **Incertezas registradas (fase Read-Only)**: o tempo real de execução da suíte pós-`T-02g` será cronometrado empiricamente em `T-01`.

## 2. Diagnóstico Técnico Verificado no Código-Fonte

A inspeção estática de `tests/governance_audit/test_r066_progressive_disclosure_budget.py` contra o estado pós-enxugamento do repositório evidencia acoplamentos obsoletos que causam falha imediata na suíte `R-066`, resíduos textuais de CLI em descontinuação e lacunas de cobertura:

1. **`test_lazy_allowlist_docs_never_in_full_source_docs` (L98), `fix_hint` (L118) e `LAZY_ALLOWLIST` (L40–44)**: a constante estática `LAZY_ALLOWLIST` lista `CLAUDE.md` (145 linhas), `.github/copilot-instructions.md` (43 linhas) e `.github/agents/workflows.md` (199 linhas), já enxugados abaixo de `LAZY_LINE_THRESHOLD = 300` e promovidos a `source_docs:` (`R-066`). Adicionalmente, o `fix_hint` (L118) ainda instrui rodar `tools/agent_source_docs_sync/sync_lazy_source_docs.py --apply`.
2. **`test_sync_lazy_source_docs_check_returns_zero` (L184), docstring de módulo (L9–10, L13) e preservação de `import subprocess` / `import sys` (L22–23)**: `test_sync_lazy_source_docs_check_returns_zero` invoca via subprocesso `tools/agent_source_docs_sync/sync_lazy_source_docs.py --check` (sujeito a remoção na tarefa `T-08 do plano 1` — `20261121-173000`) e a docstring de módulo no item 5 (L13) e item 2 (L9–10) ainda documenta `sync_lazy_source_docs.py` e `LAZY_ALLOWLIST`; contudo, **`import subprocess` e `import sys` (L22–23) NÃO são órfãos e DEVEM ser mantidos**, pois são utilizados ativamente por `test_standard_agents_execution_protocol_propagated_with_source_docs_lazy_item` (L224–228).
3. **`test_full_load_docs_under_line_budget` (L124) e `fix_hint` (L144)**: restringe a checagem de `> 300` linhas em `source_docs:` apenas a itens de `LAZY_ALLOWLIST` (deixando sem cobertura novos documentos acima de `LAZY_LINE_THRESHOLD`) e mantém no `fix_hint` (L144) referência obsoleta a `sync_lazy_source_docs.py --apply`.
4. **Cobertura de teto de 300 linhas e cardinalidade rígida (L308)**: `test_all_skills_respect_300_lines_ceiling` exige cardinalidade rígida `== 81` skills e não há teste homólogo dedicado garantindo o teto de `300` linhas sobre 100% dos `.agent.md` e `SKILL.md` ativos unificados sob `test_all_agents_respect_300_lines_ceiling`.

## 3. Fora de Escopo e Exceções HITL Aceitas

| Item / Caminho | Tratamento neste Plano | Justificativa de Governança |
|---|---|---|
| `test_generic_placeholders_in_workflow_and_router` (`tests/test_governance_invariants.py`) | **Fora de escopo** (isolado via `-k "not test_generic_placeholders_in_workflow_and_router"`) | Exceção HITL pré-existente formalizada na Seção 3.2 do plano pai (`20261121-173000-emenda-t02g-prompts-skill-r066-progressive-disclosure.md`); refere-se ao marcador `[PROJETO-ALVO]` em `.github/agents/agent-router.agent.md`. |
| `HITL_ACCEPTED_OUT_OF_SCOPE` (`frozenset()`) | Constante vazia `frozenset()` em `test_r066_progressive_disclosure_budget.py` (**sem waiver**) | O HITL rejeitou waivers de `R-066` e determinou a correção real em `T-02g`; arquivos fora de escopo aceitos pelo HITL na worktree (`.config/*`, `agent-router.agent.md`, `agent-root.agent.md`) já respeitam `R-066`, mantendo `HITL_ACCEPTED_OUT_OF_SCOPE: frozenset[str] = frozenset()`. |
| `T-07 do plano 1`..`T-10 do plano 1` (`20261121-173000`), `tools/agent_source_docs_sync/**` e `tools/agent_protocol_sync/**` | **Fora de execução neste subplano** (`target_files: []` / zero mutação em `T-06`) | `T-07 do plano 1`, `T-08 do plano 1`, `T-09 do plano 1` e `T-10 do plano 1` pertencem exclusivamente à DAG subsequente do plano 1 (`20261121-173000`), onde `T-07 do plano 1` e `T-10 do plano 1` são *read-only* (`target_files: []`) e `T-08 do plano 1` / `T-09 do plano 1` possuem seus próprios `allowed_files` no plano 1; vedado ampliar `allowed_files` deste subplano. |
| Pré-condição `T-02g` no plano pai (`20261121-173000`) | **Pré-condição bloqueante externa** (`T-02g → T-06`) | Executada por `@governance-maintainer` e validada pelo `verification_command` de `T-02g` antes deste subplano (auditoria independente consolidada em `T-10 do plano 1`); os 3 arquivos de `T-02g` permanecem fora de `allowed_files` de `T-06`. |
| Artefatos `.github/agents/**`, `.github/skills/**`, `.github/prompts/**` | **Fora de escopo** (somente leitura pelos testes) | `allowed_files` restringe mutação unicamente a `tests/governance_audit/test_r066_progressive_disclosure_budget.py`. |

## 4. Micro-Tarefas Atômicas de Execução

### T-01 — Diagnóstico Empírico e Medição de Tempo Pré-Edição (Read-Only)

- **Executor**: `@python-test-engineer`
- **`depends_on`**: `[]`
- **`target_files`**: `[]` *(diagnóstico estritamente read-only; zero mutação em disco)*
- **Ação**: Confirmar que a pré-condição `T-02g` do plano pai (`20261121-173000`) encontra-se concluída e validada, cronometrar o tempo real de execução da suíte, inspecionar o output bruto sem filtro (confirmando que `exit != 0` ocorre **exclusivamente** pelas 2 falhas legadas esperadas: `test_lazy_allowlist_docs_never_in_full_source_docs` e `test_sync_lazy_source_docs_check_returns_zero`), validar o comando binário com `--deselect` dessas 2 falhas e confirmar zero necessidade de waiver (`HITL_ACCEPTED_OUT_OF_SCOPE = frozenset()`).
- **`verification_command`**:
  ```bash
  timeout 60s bash scripts/dev/py-test.sh tests/governance_audit/test_r066_progressive_disclosure_budget.py --deselect tests/governance_audit/test_r066_progressive_disclosure_budget.py::test_lazy_allowlist_docs_never_in_full_source_docs --deselect tests/governance_audit/test_r066_progressive_disclosure_budget.py::test_sync_lazy_source_docs_check_returns_zero -q
  ```
- **Critério binário de aceite**: Exit code `0` no `verification_command` com `--deselect` das 2 falhas esperadas (e confirmação empírica de `exit != 0` esperado com exatamente essas 2 falhas na execução completa), tempo de execução medido e registrado no recibo e zero arquivos modificados.

### T-02a — Remoção de Acoplamentos Legados e Docstring L13 (Preservando `import subprocess` e `import sys`)

- **Executor**: `@python-test-engineer`
- **`depends_on`**: `["T-01"]`
- **`target_files`**:
  - `tests/governance_audit/test_r066_progressive_disclosure_budget.py`
- **Ação**: Remover `test_sync_lazy_source_docs_check_returns_zero` (L184), remover `LAZY_ALLOWLIST` (L40–44), **manter `import subprocess` e `import sys` (L22–23)** (usados por `test_standard_agents_execution_protocol_propagated_with_source_docs_lazy_item` em L224–228) e atualizar a docstring de módulo (especialmente L9–10 e o item 5 na L13 que cita `tools/agent_source_docs_sync/sync_lazy_source_docs.py`) para refletir a política pura de limiar `300` linhas (`R-066`).
- **`verification_command`**:
  ```bash
  timeout 60s bash scripts/dev/py-test.sh tests/governance_audit/test_r066_progressive_disclosure_budget.py --deselect tests/governance_audit/test_r066_progressive_disclosure_budget.py::test_lazy_allowlist_docs_never_in_full_source_docs --deselect tests/governance_audit/test_r066_progressive_disclosure_budget.py::test_full_load_docs_under_line_budget -q
  ```
- **Critério binário de aceite**: Exit code `0` para todas as asserções remanescentes e ausência de referências a `sync_lazy_source_docs.py` na docstring de módulo (L13) e no corpo de testes de subprocesso.

### T-02b — Renomeação para `test_source_docs_lazy_only_holds_docs_above_threshold` e Saneamento do `fix_hint` L118

- **Executor**: `@python-test-engineer`
- **`depends_on`**: `["T-02a"]`
- **`target_files`**:
  - `tests/governance_audit/test_r066_progressive_disclosure_budget.py`
- **Ação**: Renomear `test_lazy_allowlist_docs_never_in_full_source_docs` (L98) para `test_source_docs_lazy_only_holds_docs_above_threshold`, garantindo que `source_docs_lazy:` retenha apenas documentos `> LAZY_LINE_THRESHOLD` (300 linhas) e sem duplicidade com `source_docs:`, declarar `HITL_ACCEPTED_OUT_OF_SCOPE: frozenset[str] = frozenset()` (permanecendo vazia, **sem waiver**, dado o saneamento real em `T-02g`) e atualizar o `fix_hint` (L118) removendo a referência a `sync_lazy_source_docs.py --apply` em favor de orientação direta de migração para `source_docs:`.
- **`verification_command`**:
  ```bash
  timeout 60s bash scripts/dev/py-test.sh tests/governance_audit/test_r066_progressive_disclosure_budget.py -k "test_source_docs_lazy_only_holds_docs_above_threshold" -q
  ```
- **Critério binário de aceite**: Exit code `0` no teste renomeado e `fix_hint` livre de menção a `sync_lazy_source_docs.py`.

### T-02c — Reescrita Universal de `test_full_load_docs_under_line_budget` e Saneamento do `fix_hint` L144

- **Executor**: `@python-test-engineer`
- **`depends_on`**: `["T-02b"]`
- **`target_files`**:
  - `tests/governance_audit/test_r066_progressive_disclosure_budget.py`
- **Ação**: Reescrever `test_full_load_docs_under_line_budget` (L124) sem `LAZY_ALLOWLIST`, iterando sobre 100% dos documentos declarados em `source_docs:` nos arquivos-alvo com contagem estrita via `_doc_line_count(doc)` (`read_text(encoding="utf-8").splitlines() <= 300`) (ignorando apenas `HITL_ACCEPTED_OUT_OF_SCOPE`), falhando se qualquer documento exceder `LAZY_LINE_THRESHOLD` (300 linhas), e atualizar o `fix_hint` (L144) removendo a citação a `sync_lazy_source_docs.py --apply` em favor de orientação direta de migração para `source_docs_lazy:`.
- **`verification_command`**:
  ```bash
  timeout 60s bash scripts/dev/py-test.sh tests/governance_audit/test_r066_progressive_disclosure_budget.py -k "test_full_load_docs_under_line_budget" -q
  ```
- **Critério binário de aceite**: Exit code `0` no teste reescrito, zero referências residuais a `LAZY_ALLOWLIST` ou `sync_lazy_source_docs.py` no arquivo.

### T-02d — Adição de `test_all_agents_respect_300_lines_ceiling`

- **Executor**: `@python-test-engineer`
- **`depends_on`**: `["T-02c"]`
- **`target_files`**:
  - `tests/governance_audit/test_r066_progressive_disclosure_budget.py`
- **Ação**: Adicionar o novo teste `test_all_agents_respect_300_lines_ceiling` verificando via `len(path.read_text(encoding="utf-8").splitlines()) <= 300` todos os `.agent.md` ativos (`.github/agents/*.agent.md`) e `SKILL.md` ativos (`.github/skills/*/SKILL.md`, excluindo `templates/` e `HITL_ACCEPTED_OUT_OF_SCOPE`) contra o teto estrito `<= 300` linhas (`R-066`), com asserção de piso `>= 1` para ambos os conjuntos.
- **`verification_command`**:
  ```bash
  timeout 60s bash scripts/dev/py-test.sh tests/governance_audit/test_r066_progressive_disclosure_budget.py -k "test_all_agents_respect_300_lines_ceiling" -q
  ```
- **Critério binário de aceite**: Exit code `0` na execução isolada de `test_all_agents_respect_300_lines_ceiling`.

### T-02e — Ajuste de Piso Dinâmico (`>= 1`) em `test_all_skills_respect_300_lines_ceiling`

- **Executor**: `@python-test-engineer`
- **`depends_on`**: `["T-02d"]`
- **`target_files`**:
  - `tests/governance_audit/test_r066_progressive_disclosure_budget.py`
- **Ação**: Em `test_all_skills_respect_300_lines_ceiling` (L308), substituir a asserção rígida de cardinalidade `== 81` por piso `>= 1`, preservando integralmente a verificação de teto `len(sf.read_text(encoding="utf-8").splitlines()) <= 300` linhas em cada `SKILL.md` ativo.
- **`verification_command`**:
  ```bash
  timeout 60s bash scripts/dev/py-test.sh tests/governance_audit/test_r066_progressive_disclosure_budget.py -q
  ```
- **Critério binário de aceite**: Exit code `0` com 100% dos testes do módulo `test_r066_progressive_disclosure_budget.py` aprovados em `<= 60s`.

### T-03 — Regressão Escopada de `tests/governance_audit/`

- **Executor**: `@python-test-engineer`
- **`depends_on`**: `["T-02e"]`
- **`target_files`**: `[]` *(regressão escopada estritamente read-only pós-mutação; zero escrita em disco)*
- **Ação**: Executar a bateria completa de `tests/governance_audit/` com filtro explícito para a exceção HITL fora de escopo e validar ausência de erros estáticos (`get_errors`) e conformidade `git status` restrita a `allowed_files`.
- **`verification_command`**:
  ```bash
  timeout 60s bash scripts/dev/py-test.sh tests/governance_audit/ -k "not test_generic_placeholders_in_workflow_and_router" -q
  ```
- **Critério binário de aceite**: Exit code `0`, zero regressões na suíte `tests/governance_audit/` e `out_of_scope_files: []`.

### 4.1 Matriz de Simetria `allowed_files × Micro-Tarefas` (`1:1` — `R-064`)

| Micro-Tarefa / Escopo | Natureza | `target_files` | Cobertura em `allowed_files` |
|---|---|---|---|
| `T-01` (neste subplano) | *Read-Only* (diagnóstico `pytest`) | `[]` | Isenta de mutação (`0` arquivos tocados) |
| `T-02a`..`T-02e` (neste subplano) | Mutação atômica incremental | `["tests/governance_audit/test_r066_progressive_disclosure_budget.py"]` | **Simetria `1:1`** com a entrada única de `allowed_files` |
| `T-03` (neste subplano) | *Read-Only* (regressão `pytest`) | `[]` | Isenta de mutação (`0` arquivos tocados) |
| `T-07 do plano 1`..`T-10 do plano 1` (externas — plano 1 `20261121-173000`) | Fora deste subplano (`T-07 do plano 1` e `T-10 do plano 1` *read-only* `[]`; `T-08 do plano 1` e `T-09 do plano 1` mutáveis no plano 1) | `[]` *(neste subplano)* | Cobertas exclusivamente no plano 1 `20261121-173000` (vedado ampliar `allowed_files` de `T-06`) |

## 5. Alternativas Rejeitadas

| Alternativa Avaliada | Motivo da Rejeição |
|---|---|
| Enfraquecer asserções (elevar `LAZY_LINE_THRESHOLD` acima de 300 linhas ou suprimir validação de `source_docs:`/`source_docs_lazy:`) | Viola diretamente a regra normativa `R-066` (Smell 2.31) e permite regressão silenciosa de *context bloat* em agents e prompts. |
| Manter `LAZY_ALLOWLIST` atualizada manualmente ou preservar menções/chamada a `sync_lazy_source_docs.py` | Cria ponto cego para novos documentos `> 300` linhas fora da allowlist e retém acoplamento textual/funcional com script em descontinuação na tarefa `T-08 do plano 1`. |
| Incluir correção de `test_generic_placeholders_in_workflow_and_router` neste subplano | Extrapola `allowed_files` de `T-06` e contraria a decisão HITL registrada na Seção 3 do plano de governança pai. |
| Manter piso exato `== 81` para contagem de skills | Gera falso-positivo estrutural sempre que uma nova skill legítima é adicionada ou fundida no catálogo. |

## 6. Riscos e Mitigações

| Risco | Severidade | Mitigação Aplicada |
|---|---|---|
| Uso indevido de `HITL_ACCEPTED_OUT_OF_SCOPE` como válvula para mascarar violações | Alta | Manter `HITL_ACCEPTED_OUT_OF_SCOPE = frozenset()` (sem waiver), exigindo que `T-02g` esteja concluída e auditada antes da execução de `T-06`. |
| Inclusão acidental de `templates/` na varredura de `.agent.md` ou `SKILL.md` ativos | Média | Filtrar explicitamente diretórios `templates` (consistente com `_get_target_files()` no próprio módulo). |
| Indisponibilidade do binário `timeout` GNU em ambientes Windows/Git Bash mínimos | Baixa | Caso `timeout` não exista no `PATH`, executar `bash scripts/dev/py-test.sh ...` sob `timeoutMs: 60000` do sandbox `ctx_execute`. |
| Mutação acidental fora de `allowed_files` (ex.: artefatos `.pytest_cache` ou logs no repo) | Baixa | `scripts/dev/py-test.sh` grava logs fora do repositório; validar `git status --short` em `T-03`. |

## 7. Plano de Rollback

1. **Pré-commit (durante `T-02a`..`T-02e` ou `T-03`)**: executar `git restore tests/governance_audit/test_r066_progressive_disclosure_budget.py` (ou `git checkout -- tests/governance_audit/test_r066_progressive_disclosure_budget.py`) para restaurar imediatamente o baseline de 352 linhas.
2. **Pós-commit**: executar `git revert --no-edit HEAD` sobre o commit atômico de `T-06` e reexecutar `bash scripts/dev/py-test.sh tests/governance_audit/ -k "not test_generic_placeholders_in_workflow_and_router" -q` para confirmar restauração limpa.

## 8. Parecer do Revisor Cético Pré-HITL (R-064)

- **Revisor**: `@plan-critic`
- **Workflow Trace ID**: `wf-gov-plan-rereview-001`
- **Rodadas de Revisão (`review_rounds`)**: `2`
- **Validação Estrutural (`review_tier1`)**: `PASS`
- **Veredito (`review_verdict`)**: `PASS_WITH_NITS`
- **Resumo de Achados (`critic_findings_summary`)**: `0` `BLOCKER` / `0` `HIGH` (`majors`) / `0` `MEDIUM` / `0` `LOW` (`minors`) / `1` `NIT` (`author_ref: "@python-arch-advisor"`).

| # | Severidade | Achado / Observação Não-Bloqueante (`NIT`) | Status / Ajuste Aplicado |
|---|---|---|---|
| 1 | `NIT` | Referências às tarefas externas `T-07 do plano 1`..`T-10 do plano 1` devem dizer explicitamente `"T-NN do plano 1"` para evitar ambiguidade com as tarefas locais deste subplano (`T-01`..`T-03`). | **Aplicado no corpo**: todas as referências no corpo foram padronizadas explicitamente como `T-07 do plano 1`, `T-08 do plano 1`, `T-09 do plano 1` e `T-10 do plano 1`. |

## 9. Checklist Pré-HITL (`R-064` / `R-065` / `R-066`)

- [x] Frontmatter `R-064`/`R-065` em `status: DRAFT` e `approved: false`, com `parent_plan_ref` e `related-planning-doc` apontando para `20261121-173000-emenda-t02g-prompts-skill-r066-progressive-disclosure.md` e campos de revisão resetados sem resíduos.
- [x] `allowed_files` contém **somente** `tests/governance_audit/test_r066_progressive_disclosure_budget.py` em simetria `1:1` com `T-02a`..`T-02e` (`T-01` e `T-03` *read-only* `target_files: []`; `T-07 do plano 1`..`T-10 do plano 1` externas no plano 1).
- [x] Contagem de linhas fixada em `splitlines()`, docstring L13 e `fix_hint` L118/L144 cobertos em `T-02a`..`T-02e`.
- [x] Volume total do plano `<= 300` linhas (`R-066`) e livre de caminhos locais (`R-043`/`R-044`).
- [ ] Revisão cética Pré-HITL por `@plan-critic`.
