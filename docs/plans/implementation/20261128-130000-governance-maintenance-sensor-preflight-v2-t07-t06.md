---
status: "COMPLETED"
approved: true
approved_by: "humano (usuário)"
approved_at: "2026-11-28"
author: "@python-arch-advisor"
reviewer: "@plan-critic"
plan_type: "implementation"
tier: "light"
created_at: "2026-11-28"
plan_ref: "docs/plans/implementation/20261128-130000-governance-maintenance-sensor-preflight-v2-t07-t06.md"
rollback_plan: "Pre-commit (preservando as 15 mutacoes T-01..T-05 do plano pai): rm -f tests/governance_audit/test_planner_preflight_v2_enforcement.py. Pos-commit (exigindo commit previo separado dos 15 arquivos T-01..T-05 do plano pai): SENSOR_COMMIT_SHA=$(git log -n 1 --format=%H -- tests/governance_audit/test_planner_preflight_v2_enforcement.py) && test -n \"$SENSOR_COMMIT_SHA\" && git show --pretty=\"\" --name-only \"$SENSOR_COMMIT_SHA\" | grep -qvE \"^\\.github/(agents|skills)/\" && git revert --no-edit \"$SENSOR_COMMIT_SHA\" && python -m pytest tests/governance_audit/ -q --tb=short"
allowed_files:
  - "tests/governance_audit/test_planner_preflight_v2_enforcement.py"
  - "docs/plans/implementation/20261128-130000-governance-maintenance-sensor-preflight-v2-t07-t06.md"
related-planning-doc: "docs/plans/governance/20261128-120000-governance-maintenance-plan-critic-v2-rejeicoes.md"
review_verdict: "PASS_WITH_NITS"
post_exec_review_verdict: "PASS_WITH_WARNINGS"
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: "2026-11-28"
review_rounds: 2
review_tier1: "PASS"
session_id: "sess-20261128-gov-plan-critic-v2-001"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-governance-plan-critic-v2-001"
parent_plan_ref: "docs/plans/governance/20261128-120000-governance-maintenance-plan-critic-v2-rejeicoes.md"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 0
  nits: 3
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@python-arch-advisor"
---

# Plano de Implementação (Tier Light) — Sensor Determinístico de Enforcement Preflight e Schema v2 (`T-07` / `T-06`)

## 1. Resumo, Escopo, Não-Escopo e Pré-Condições Verificadas em Disco

Este plano `implementation` (**Tier Light**, Gate 2) detalha a implementação do sensor automatizado `tests/governance_audit/test_planner_preflight_v2_enforcement.py` (`T-07`) e a verificação regressiva associada (`T-06`), derivados do plano pai `docs/plans/governance/20261128-120000-governance-maintenance-plan-critic-v2-rejeicoes.md` (`WORKFLOW-GOVERNANCE-MAINTENANCE`, `workflow_trace_id: wf-governance-plan-critic-v2-001`).

- **Escopo**: Criar exclusivamente o sensor `tests/governance_audit/test_planner_preflight_v2_enforcement.py` via `@python-router` → `@python-test-engineer` (`C7`) e validar a regressão de `tests/governance_audit/`.
- **Não-Escopo**: Proibido alterar `tools/plan_lineage_query/schema.py`, `V2_CUTOFF_DATE` (`"2026-11-15"`), `.github/agents/**`, `.github/skills/**` ou adicionar suítes fora do escopo de `T-06` do plano pai (`tests/routing_gate/` e `tests/operational_flow/` não são citadas em `T-06` do plano pai e ficam excluídas por YAGNI `R-011`).
- **Estado Verificado em Disco**: As mutações declarativas do plano pai (`T-01` a `T-05`, totalizando **15 arquivos**: `.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md`, os 2 templates `plan-template-implementation.md` e `plan-template-refactor.md`, os 3 planejadores de domínio, os 7 `*-arch-advisor` não-Python e os 2 materializadores `docs-engineer.agent.md` e `governance-maintainer.agent.md`) já estão aplicadas na working tree e confirmam os **15 agentes emissores `D-01A`** abaixo (com `.github/agents/governance-factory.agent.md` preservando seu ponteiro pré-existente fora da constante obrigatória do sensor), bem como os literais reais `validate_plan_v2_frontmatter` e `V2_CUTOFF_DATE = "2026-11-15"` em `.github/agents/docs-engineer.agent.md` (L120) e `.github/agents/governance-maintainer.agent.md` (L107).
- **Pré-Condição Obrigatória de Commit Isolado do Plano Pai**: Antes da execução/commit do sensor (`T-01` deste plano), os **15 arquivos** modificados pelas micro-tarefas `T-01` a `T-05` do plano pai **DEVEM estar commitados em commit próprio e separado** no repositório Git (`git status --porcelain -- .github/skills/ .github/agents/` limpo para os 15 alvos do plano pai), garantindo fronteira atômica entre o lote declarativo do plano pai e o commit do sensor Python.

### 1.1 Lista Nominal Real dos 15 Agentes Emissores `D-01A` Auditados pelo Sensor

| # | Agente Emissor | Caminho Relativo Verificado em Disco | Categoria R-064 | Estado em Disco |
|---|---|---|---|---|
| 1 | `@agent-auditor` | `.github/agents/agent-auditor.agent.md` | Emissor R-064 (Raiz) | Confirmado (`planner-preflight-checklist.md`) |
| 2 | `@database-arch-advisor` | `.github/agents/backend/database/database-arch-advisor.agent.md` | Advisor Backend (`*-arch-advisor`) | Confirmado (`planner-preflight-checklist.md`) |
| 3 | `@ejb-arch-advisor` | `.github/agents/backend/ejb/ejb-arch-advisor.agent.md` | Advisor Backend (`*-arch-advisor`) | Confirmado (`planner-preflight-checklist.md`) |
| 4 | `@python-arch-advisor` | `.github/agents/backend/python/python-arch-advisor.agent.md` | Advisor Backend (`*-arch-advisor`) | Confirmado (`planner-preflight-checklist.md`) |
| 5 | `@spring-boot-arch-advisor` | `.github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md` | Advisor Backend (`*-arch-advisor`) | Confirmado (`planner-preflight-checklist.md`) |
| 6 | `@spring-reactive-arch-advisor` | `.github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md` | Advisor Backend (`*-arch-advisor`) | Confirmado (`planner-preflight-checklist.md`) |
| 7 | `@struts-arch-advisor` | `.github/agents/backend/struts/struts-arch-advisor.agent.md` | Advisor Backend (`*-arch-advisor`) | Confirmado (`planner-preflight-checklist.md`) |
| 8 | `@bug-triage` | `.github/agents/bug-triage.agent.md` | Emissor R-064 (Raiz) | Confirmado (`planner-preflight-checklist.md`) |
| 9 | `@feature-planner` | `.github/agents/feature-planner.agent.md` | Emissor R-064 (Raiz) | Confirmado (`planner-preflight-checklist.md`) |
| 10 | `@angular-arch-advisor` | `.github/agents/frontend/angular/angular-arch-advisor.agent.md` | Advisor Frontend (`*-arch-advisor`) | Confirmado (`planner-preflight-checklist.md`) |
| 11 | `@react-arch-advisor` | `.github/agents/frontend/react/react-arch-advisor.agent.md` | Advisor Frontend (`*-arch-advisor`) | Confirmado (`planner-preflight-checklist.md`) |
| 12 | `@refactor-planner` | `.github/agents/refactor-planner.agent.md` | Emissor R-064 (Raiz) | Confirmado (`planner-preflight-checklist.md`) |
| 13 | `@requirements-analyst` | `.github/agents/requirements-analyst.agent.md` | Emissor R-064 (Raiz) | Confirmado (`planner-preflight-checklist.md`) |
| 14 | `@tech-solution-architect` | `.github/agents/tech-solution-architect.agent.md` | Emissor R-064 (Raiz) | Confirmado (`planner-preflight-checklist.md`) |
| 15 | `@test-strategy` | `.github/agents/test-strategy.agent.md` | Emissor R-064 (Raiz) | Confirmado (`planner-preflight-checklist.md`) |

> **Fronteira `D-01A`**: `.github/agents/governance-factory.agent.md` mantém ponteiro legítimo para `planner-preflight-checklist.md` (16º arquivo no diretório), permanecendo **fora** da constante nominal dos 15 emissores exigida pelo sensor.

## 2. Checklist GFM de Passos Executáveis

- [ ] **Passo 0 (Pré-Condição Git)**: Confirmar que as mutações `T-01` a `T-05` do plano pai (15 arquivos em `.github/skills/` e `.github/agents/`) já se encontram commitadas em commit dedicado antes de criar/commitar o sensor.
- [ ] **Passo 1 (`T-01`)**: Implementar `tests/governance_audit/test_planner_preflight_v2_enforcement.py` cobrindo os contratos (a), (b), (c) e (d) via `@python-router` → `@python-test-engineer` e validar execução binária verde via `scripts/dev/py-test.sh`.
- [ ] **Passo 2 (`T-02`)**: Executar a regressão read-only completa em `tests/governance_audit/` (com máximo de 1 retry trocando `scripts/dev/py-test.sh` por `bash -o pipefail -c 'python -m pytest ...'` em caso de falha do wrapper) e validar `0` erros em `get_errors`.

## 3. `allowed_files`, Roteamento `C7` e Blast Radius

- **Rota Canônica (`C7`)**: `@python-router` → `@python-test-engineer`.
- **Blast Radius**: Baixo e estritamente isolado (adição de 1 arquivo de teste read-only em `tests/governance_audit/`, zero impacto em código produtivo ou em `tools/plan_lineage_query/schema.py`).
- **Isolamento Territorial (`C10` / `R-043` / `R-044`)**: Zero referências a diretórios de instruções locais (`R-043`), slugs de projetos locais externos (`R-044`) ou caminhos absolutos de estação local.

| # | Arquivo em `allowed_files` | Ação Permitida | Responsável |
|---|---|---|---|
| 1 | `tests/governance_audit/test_planner_preflight_v2_enforcement.py` | Criação do módulo de teste (`T-01`) | `@python-test-engineer` (via `@python-router`) |
| 2 | `docs/plans/implementation/20261128-130000-governance-maintenance-sensor-preflight-v2-t07-t06.md` | Ciclo de vida documental R-064 | `@docs-engineer` / `@governance-maintainer` |

## 4. Estratégia de Testes (Testing-First) — Contratos do Sensor

O arquivo `tests/governance_audit/test_planner_preflight_v2_enforcement.py` importará `V2_KEYS`, `V2_CUTOFF_DATE` e `validate_plan_v2_frontmatter` de `tools.plan_lineage_query.schema` (sem mutar `schema.py`) e validará quatro contratos determinísticos baseados exclusivamente nos literais reais verificados em disco:

| Contrato | Alvo Auditado em Disco | Invariante Asserida pelo Sensor |
|---|---|---|
| **(a) Emissores `D-01A`** | Os 15 arquivos nominais da Seção 1.1 em `.github/agents/**` (`governance-factory.agent.md` fora do sensor) | Existência física dos 15 arquivos e presença literal de `planner-preflight-checklist.md` em cada um. |
| **(b) Templates Atômicos** | `plan-template-implementation.md` e `plan-template-refactor.md` em `.github/skills/**` | Presença obrigatória dos marcadores `T-01`, `target_files` e `verification_command` em ambos os templates. |
| **(c) Hard-Stop Schema v2** | `.github/agents/docs-engineer.agent.md` (L120) e `.github/agents/governance-maintainer.agent.md` (L107) | Presença dos literais reais verificados em disco `validate_plan_v2_frontmatter`, `V2_CUTOFF_DATE = "2026-11-15"`, `created_at >= "2026-11-15"` e `V2_KEYS` em ambos os agentes, além da confirmação de `V2_CUTOFF_DATE == "2026-11-15"` no SSoT `tools.plan_lineage_query.schema`. |
| **(d) 6 Chaves `V2_KEYS`** | `planner-preflight-checklist.md`, `plan-template-implementation.md` e `plan-template-refactor.md` | Presença das 6 chaves (`session_id`, `workflow_id`, `workflow_trace_id`, `parent_plan_ref`, `critic_rubric_gaps`, `critic_findings_summary`) e validação unitária em memória de `validate_plan_v2_frontmatter`. |

## 5. Rollback (`tier: light`; `rollback_plan`)

- **`tier`**: `light`
- **Proteção das 15 Mutações do Plano Pai (`T-01..T-05`)**: O rollback deste plano atua exclusivamente sobre `tests/governance_audit/test_planner_preflight_v2_enforcement.py`. É proibido usar `git reset --hard` ou `git checkout -- .` para não descartar nem reverter os 15 arquivos de `T-01..T-05` do plano pai.
- **`rollback_plan` (pré-commit)**: `rm -f tests/governance_audit/test_planner_preflight_v2_enforcement.py` (como nenhum arquivo preexistente é editado por este plano, a remoção direta restaura 100% do estado anterior preservando intactas as mutações `T-01..T-05` do plano pai).
- **`rollback_plan` (pós-commit, com os 15 arquivos `T-01..T-05` do plano pai previamente commitados em commit separado)**: `SENSOR_COMMIT_SHA=$(git log -n 1 --format=%H -- tests/governance_audit/test_planner_preflight_v2_enforcement.py) && test -n "$SENSOR_COMMIT_SHA" && git show --pretty="" --name-only "$SENSOR_COMMIT_SHA" | grep -qvE "^\.github/(agents|skills)/" && git revert --no-edit "$SENSOR_COMMIT_SHA"` (se por violação operacional o commit contiver arquivos de `.github/agents/` ou `.github/skills/` do plano pai, executar remoção cirúrgica `git rm -f tests/governance_audit/test_planner_preflight_v2_enforcement.py && git commit -m "revert(tests): remove sensor test_planner_preflight_v2_enforcement"` sem reverter o lote `T-01..T-05`), seguido de `python -m pytest tests/governance_audit/ -q --tb=short`.

## Matriz de Micro-Tarefas Atômicas (`T-01` a `T-02`)

### `T-01` — Criar sensor determinístico `test_planner_preflight_v2_enforcement.py` (4 min)

- **`owner_agent`**: `@python-router` → `@python-test-engineer`
- **`depends_on`**: `[]` (exige pré-condição externa cumprida: os 15 arquivos de `T-01..T-05` do plano pai já commitados separadamente)
- **`target_files`** (estritamente contidos em `allowed_files`):
  - `tests/governance_audit/test_planner_preflight_v2_enforcement.py`
- **`baseline_before`** (estado "antes" verificado em disco): `tests/governance_audit/test_planner_preflight_v2_enforcement.py` inexistente em disco (`test ! -f tests/governance_audit/test_planner_preflight_v2_enforcement.py` retorna `EXIT 0`; `bash scripts/dev/py-test.sh tests/governance_audit/test_planner_preflight_v2_enforcement.py` falha com `EXIT != 0`).
- **`action`**: Confirmar inicialmente que os 15 arquivos `T-01..T-05` do plano pai estão commitados em commit separado e, em seguida, criar `tests/governance_audit/test_planner_preflight_v2_enforcement.py` implementando testes `pytest` puros e determinísticos que validam: (a) `planner-preflight-checklist.md` referenciado nos 15 emissores nominais `D-01A` da Seção 1.1 (`governance-factory.agent.md` fora do sensor); (b) `T-01`, `target_files` e `verification_command` nos templates `plan-template-implementation.md` e `plan-template-refactor.md`; (c) os literais reais `validate_plan_v2_frontmatter`, `V2_CUTOFF_DATE = "2026-11-15"`, `created_at >= "2026-11-15"` e `V2_KEYS` verificados em disco nos agentes `.github/agents/docs-engineer.agent.md` e `.github/agents/governance-maintainer.agent.md`, além de `V2_CUTOFF_DATE == "2026-11-15"` no módulo `tools.plan_lineage_query.schema`; e (d) as 6 chaves `V2_KEYS` no `planner-preflight-checklist.md` e nos dois templates, sem alterar `tools/plan_lineage_query/schema.py`.
- **`verification_command`** (binário — falha no baseline "antes" e retorna `EXIT 0` depois):

```bash
bash scripts/dev/py-test.sh tests/governance_audit/test_planner_preflight_v2_enforcement.py
```

- **`done_criteria`**: Arquivo `tests/governance_audit/test_planner_preflight_v2_enforcement.py` criado, compatível com o contrato de `T-07` do plano pai, retornando `EXIT 0` na execução binária de `bash scripts/dev/py-test.sh tests/governance_audit/test_planner_preflight_v2_enforcement.py` e `0` erros em `get_errors`.

### `T-02` — Executar regressão read-only em `tests/governance_audit/` com política de 1 retry (3 min)

- **`owner_agent`**: `@python-router` → `@python-test-engineer`
- **`depends_on`**: `["T-01"]`
- **`target_files`** (estritamente contidos em `allowed_files`): `[]`
- **`action`**: Executar a regressão completa em `tests/governance_audit/` em modo read-only (única suíte citada em `T-06` do plano pai). Caso `scripts/dev/py-test.sh` falhe por timeout ou bloqueio de subprocesso, executar no máximo **1 retry** trocando `scripts/dev/py-test.sh` por execução direta com `pipefail` explícito (`bash -o pipefail -c 'python -m pytest tests/governance_audit/ -q --tb=short | grep -E "FAILED|ERROR|passed|failed" | head -40'`), acionando Circuit Breaker Fail-Fast (`R-059`) sem novos retries se persistir erro.
- **`verification_command`** (binário — retorna `EXIT 0` com 100% da suíte verde):

```bash
bash scripts/dev/py-test.sh tests/governance_audit/ || bash -o pipefail -c 'python -m pytest tests/governance_audit/ -q --tb=short | grep -E "FAILED|ERROR|passed|failed" | head -40'
```

- **`done_criteria`**: Suíte `tests/governance_audit/` integralmente aprovada (`EXIT 0`) em até 1 retry de estratégia, sem regressões e sem qualquer mutação fora de `allowed_files`.

## Parecer do Revisor Cético Pré-HITL (R-064)

### Rodada 1 — Histórico de Revisão (`@plan-critic`)

- **Tier 1 (Determinístico)**: `FAIL` (`T1-4`)
- **Tier 2 (`@plan-critic`)**: `NEEDS_REVISION` (`review_rounds: 1`)
- **Registro Factual da Rodada 1**: Revisão anterior concluída pelo `@plan-critic` com achados `1 HIGH`, `1 MEDIUM`, `2 LOW` e `1 UNKNOWN` integralmente tratados na revisão do plano para submissão à Rodada 2.

### Rodada 2 — Parecer Final (`@plan-critic`)

- **Correlação (`workflow_trace_id`)**: `wf-governance-plan-critic-v2-001` (`session_id: sess-20261128-gov-plan-critic-v2-001`)
- **Rodada (`review_rounds`)**: `2`
- **Tier 1 (`review_tier1`)**: `PASS` (`critic_rubric_gaps: []`)
- **Veredito (`review_verdict`)**: `PASS_WITH_NITS` — **APPROVED para avanço ao Gate Humano (HITL)**, mantendo `status: "DRAFT"` e `approved: false` até deliberação humana.
- **Resumo Consolidado (`critic_findings_summary`)**: `rounds: 2`, `blockers: 0`, `majors: 0`, `minors: 0` (`1` resolvido), `nits: 3`, `last_verdict: "PASS_WITH_NITS"`, `author_ref: "@python-arch-advisor"`.
- **Observações Não-Bloqueantes da Rodada 2 (`3 NITs`)**:
  1. **`NIT-01` (`plan_ref` autorreferencial)**: O campo `plan_ref` no frontmatter aponta para o próprio plano (`docs/plans/implementation/20261128-130000-governance-maintenance-sensor-preflight-v2-t07-t06.md`) — metadado opcional neste estágio e sem impacto na linhagem, que já está ancorada em `parent_plan_ref` e `related-planning-doc`.
  2. **`NIT-02` (Pré-condição procedimental de commit separado)**: A rotina pós-commit de `rollback_plan` assume a pré-condição procedimental de commit separado prévio dos 15 arquivos de `T-01..T-05` do plano pai — aceitável para escopo **Tier Light**, mitigado pela verificação explícita com `git show --pretty="" --name-only` antes de `git revert`.
  3. **`NIT-03` (`T-02` com `target_files: []`)**: A micro-tarefa `T-02` declara `target_files: []` — coerente com sua natureza estritamente *read-only* de execução regressiva da suíte `tests/governance_audit/` sem mutação em disco.

### Deliberação do Gate Humano (HITL)

- **Correlação (`workflow_trace_id`)**: `wf-governance-plan-critic-v2-001`
- **Decisão**: Aprovado integralmente (`status: "APPROVED"`, `approved: true`).
- **Aprovador (`approved_by`)**: `humano (usuário)`
- **Data de Aprovação (`approved_at`)**: `2026-11-28`

## Checklist

- [x] Frontmatter R-064 e Schema v2 validados deterministicamente (`plan_ref`, `rollback_plan`, 6 chaves `V2_KEYS`, `reviewer != author` e `parent_plan_ref` verificados).
- [ ] Pré-condição confirmada antes da execução: 15 arquivos de `T-01..T-05` do plano pai commitados separadamente.
- [x] Revisão cética pré-HITL (`@plan-critic` Rodada 2) aprovada e Gate Humano (`approved: true`) concluído.
- [ ] Handoff de execução para `@python-router` → `@python-test-engineer` concluído pós-aprovação HITL.

## Parecer de Conformidade Pós-Execução (R-064)

| Campo | Valor |
| :--- | :--- |
| `workflow_trace_id` | `wf-governance-plan-critic-v2-001` |
| `post_exec_reviewer` | `@agent-auditor` |
| `post_exec_review_verdict` | `PASS_WITH_WARNINGS` |
| `post_exec_reviewed_at` | `2026-11-28` |
| Transição de `status` | `APPROVED` → `COMPLETED` |
| Papel do Plano na Cadeia | Plano filho de implementação (`plan_type: "implementation"`, autor `@python-arch-advisor` — sensor `T-07` / `T-06`) |

### Auditoria em 3 Níveis (`N1` / `N2` / `N3`) — `@agent-auditor`

| Nível | Escopo Avaliado | Resultado | Evidências Verificadas |
| :--- | :--- | :--- | :--- |
| `N1` — Escopo e Fronteira Territorial | `allowed_files`, `C10` (`R-043` / `R-044`) e artefatos protegidos | `PASS` | 15 arquivos declarativos alterados dentro de `allowed_files`; verificação `C10` limpa (zero vazamento de caminhos locais ou slugs externos); `tools/plan_lineage_query/schema.py`, `V2_CUTOFF_DATE` (`"2026-11-15"`) e `.github/agents/catalog.yaml` intactos. |
| `N2` — Completude Normativa | Questões `Q0`–`Q3` e ausência de placeholders | `PASS` | Requisitos e decisões `Q0`–`Q3` integralmente atendidos nos contratos declarativos e no sensor determinístico; zero placeholders residuais. |
| `N3` — Verificação Executável e Regressão | Sensor `test_planner_preflight_v2_enforcement.py` e suíte `tests/governance_audit/` | `PASS_WITH_WARNINGS` | Sensor `tests/governance_audit/test_planner_preflight_v2_enforcement.py`: `48 passed` (`0 failed`); regressão `tests/governance_audit/`: `1245 passed, 1 failed` pré-existente `S1` (`test_agent_root_contract.py::test_s1_tools_exatas_do_agent_root`). |

### Desvios e Decisões HITL Registrados

1. **Desvio HITL — Commit Prévio Dispensado**: O commit prévio da árvore de trabalho antes da execução das mutações foi explicitamente dispensado pelo usuário.
2. **Decisão HITL — Diff de `.github/agents/agent-root.agent.md` Fora de Escopo (Falha `S1`)**: O diff de `.github/agents/agent-root.agent.md` (`tools` `5`→`11` e newline final) foi declarado pelo usuário **FORA DE ESCOPO** desta demanda e causa a falha `S1` `test_agent_root_contract.py::test_s1_tools_exatas_do_agent_root` — mantido como pendência separada, não corrigida neste workflow.
