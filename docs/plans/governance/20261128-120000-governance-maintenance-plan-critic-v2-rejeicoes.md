---
status: COMPLETED
approved: true
approved_by: "humano (usuário)"
approved_at: "2026-11-28"
author: "@agent-auditor"
plan_type: "governance"
created_at: "2026-11-28"
related-planning-doc: "N/A"
review_verdict: PASS_WITH_NITS
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: "2026-11-28"
review_rounds: 2
reviewer: "@plan-critic"
review_tier1: PASS
session_id: "sess-20261128-gov-plan-critic-v2-001"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-governance-plan-critic-v2-001"
parent_plan_ref: "N/A — plano raiz"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 0
  nits: 2
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@agent-auditor"
allowed_files:
  - ".github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md"
  - ".github/skills/specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md"
  - ".github/skills/refactoring-planning-patterns/references/plan-template-refactor.md"
  - ".github/agents/docs-engineer.agent.md"
  - ".github/agents/governance-maintainer.agent.md"
  - ".github/agents/feature-planner.agent.md"
  - ".github/agents/refactor-planner.agent.md"
  - ".github/agents/test-strategy.agent.md"
  - ".github/agents/backend/database/database-arch-advisor.agent.md"
  - ".github/agents/backend/ejb/ejb-arch-advisor.agent.md"
  - ".github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md"
  - ".github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md"
  - ".github/agents/backend/struts/struts-arch-advisor.agent.md"
  - ".github/agents/frontend/angular/angular-arch-advisor.agent.md"
  - ".github/agents/frontend/react/react-arch-advisor.agent.md"
  - "tests/governance_audit/test_planner_preflight_v2_enforcement.py"
---

# Plano de Manutenção de Governança — Neutralização de Rejeições Recorrentes no Quality Gate `@plan-critic` (Schema v2 OTel e Micro-Tarefas)

## Destino e Papel Read-Only (R-064)

- **Subpasta canônica de destino**: `docs/plans/governance/20261128-120000-governance-maintenance-plan-critic-v2-rejeicoes.md`.
- **Autoria intelectual Read-Only (R-025 / R-057)**: diagnóstico e estruturação emitidos por `@agent-auditor` a partir da auditoria cruzada entre a proposta `solucao-tecnica-rejeicoes-plan-critic-v2.md` e o estado real do repositório em `2026-11-28`.
- **Persistência física pré-HITL (Etapa 2/6 e revisão pós-Rodada 1 na Etapa 3/6)**: materializada e revisada por `@docs-engineer` em `status: DRAFT` e `approved: false`, precedendo a Rodada 2 de revisão cética isolada de `@plan-critic` (Etapa 3) e a deliberação humana no Gate HITL (Etapa 4).
- **Execução segregada pós-HITL (Etapa 5 / C7)**: mutações declarativas em `.github/**` executadas por `@governance-maintainer`; criação de teste Python em `tests/governance_audit/` delegada obrigatoriamente à cadeia `@python-router` → `@python-arch-advisor` → `@python-developer` / `@python-test-engineer`.

## 1. Escopo da Manutenção, Achados Auditados e Diagnóstico Forense (Q0)

- **Classificação de Intenção (`intencao_plano`)**: `corretivo`
- **Workflow Correlacionado**: `WORKFLOW-GOVERNANCE-MAINTENANCE` (`workflow_trace_id: wf-governance-plan-critic-v2-001`)
- **Motivação**: Eliminar na fonte as rejeições determinísticas (`T1-8` Schema v2 OTel) e semânticas (`T2-MICRO-TASKS`) observadas no Quality Gate pré-HITL (`@plan-critic`, ADR 0014 / R-064), filtrando rigorosamente por YAGNI (`R-011`) aquilo que já se encontra implementado na base.

### 1.1 Lacunas Reais Confirmadas contra o Código-Fonte (Escopo Ativo)

| ID | Smell / Regra | Evidência Verificada no Repositório | Severidade |
|---|---|---|---|
| `G-01` | Smell 2.34 / `T1-8` / `R-064` | `.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md` existe (`1983 bytes`, teto `<= 2048 bytes` e `<= 40 linhas` em `tests/governance_audit/test_plan_lessons_harvester_governance.py:104-105`, itens `C1`–`C10`), mas não menciona as 6 chaves obrigatórias do Schema v2 OTel (`session_id`, `workflow_id`, `workflow_trace_id`, `parent_plan_ref`, `critic_rubric_gaps`, `critic_findings_summary`) nem `reviewer` distinto de `author`. Em verificação determinística por `grep` literal em `.github/agents/**` (corroborada por `PLANNER_AGENTS` em `test_plan_lessons_harvester_governance.py:45-56`), **apenas 6 arquivos** contêm `planner-preflight-checklist.md` hoje (`agent-auditor.agent.md:143`, `backend/python/python-arch-advisor.agent.md:112`, `bug-triage.agent.md:391`, `governance-factory.agent.md:289`, `requirements-analyst.agent.md:170`, `tech-solution-architect.agent.md:277`). Faltam **10 agentes** com `0` ocorrências de `planner-preflight-checklist.md` em disco: 3 planejadores de domínio (`feature-planner`, `refactor-planner`, `test-strategy`) e os 7 `*-arch-advisor` não-Python (`database`, `ejb`, `spring-boot`, `spring-reactive`, `struts`, `angular`, `react`, que hoje citam apenas `plan-template-implementation.md` e `plan-frontmatter-r064.md`). | `HIGH` |
| `G-02` | Smell 2.34 / `T1-8` / Hard-Stop | `validate_plan_v2_frontmatter`, `V2_KEYS` e `V2_CUTOFF_DATE = "2026-11-15"` já existem em `tools/plan_lineage_query/schema.py`, porém `.github/agents/docs-engineer.agent.md` e `.github/agents/governance-maintainer.agent.md` não exigem sua invocação pré-gravação, e `@docs-engineer` não possui exceção contratual de CLI read-only para acionar o validador. | `HIGH` |
| `G-03` | Smell 2.34 / `T2-MICRO-TASKS` | `.github/skills/specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md` e `.github/skills/refactoring-planning-patterns/references/plan-template-refactor.md` não exigem a matriz de micro-tarefas atômicas (`T-01` a `T-NN`, janela de 2–5 min, `target_files` e `verification_command` binário), induzindo bloqueio sistemático por `@plan-critic`. | `HIGH` |
| `G-04` | Smell 2.29 / `R-055 Q3` | Inexiste sensor em `tests/governance_audit/` que garanta simultaneamente as 6 chaves v2 no checklist pré-voo, o ponteiro nos agentes planejadores canônicos, a matriz `T-01` + `verification_command` nos 2 templates e a cláusula do validador nos 2 agentes materializadores. | `MEDIUM` |

### 1.2 Itens Já Implementados na Base (Reduzidos a Verificação de Paridade — YAGNI R-011)

| Componente Citado no Documento-Fonte | Evidência de Implementação Vigente | Tratamento neste Plano (R-011) |
|---|---|---|
| `T2-RCA / Q0` (Diagnóstico Forense Upstream) | Já ativo em `@plan-critic` (item 9), `pre-hitl-skeptical-review-rubric.md`, `plan-template-governance.md` e coberto por `tests/governance_audit/test_upstream_rca_gate.py`. | Apenas verificação read-only de paridade em `T-06`; zero reescrita. |
| Selos de Idempotência e `/plan-lessons-harvester` | Chaves `lessons_extracted`, `lessons_applied_to`, `lessons_at` e fluxo `/plan-lessons-harvester` já implementados e auditados por `tests/governance_audit/test_plan_lessons_harvester_governance.py`. | Escopo de mutação excluído; preservação validada por regressão em `T-06`. |
| Auditoria Pós-Execução (`N1` / `N2` / `N3`) | Campos `post_exec_review_verdict`, `post_exec_reviewer`, `post_exec_reviewed_at` e níveis `N1`–`N3` já presentes em `plan-template-governance.md`. | Escopo de mutação excluído; zero duplicação normativa. |
| Motor Python do Schema v2 OTel | `validate_plan_v2_frontmatter`, `V2_KEYS` e `V2_CUTOFF_DATE = "2026-11-15"` já operacionais em `tools/plan_lineage_query/schema.py`. | Reúso integral do módulo existente sem criar script paralelo em `tools/`. |
| Catálogo Declarativo `.github/agents/catalog.yaml` | Metadados catalogáveis (`id`, `path`, `role`, `domain`, `skills`) dos agentes-alvo já estão íntegros; a injeção de referência lazy Nível 3 ocorre apenas no corpo Markdown dos `.agent.md`. | Excluído de `allowed_files` e de todos os `target_files` (zero mutação desnecessária). |

### 1.3 Inconsistências Registradas no Documento-Fonte (`solucao-tecnica-rejeicoes-plan-critic-v2.md`)

| # | Inconsistência Detectada no Documento-Fonte | Tratamento Adotado neste Plano |
|---|---|---|
| 1 | **Numeração fora de sequência**: a seção `6` aparece posicionada antes da seção `5`. | Estrutura deste plano normalizada segundo a numeração sequencial canônica de `plan-template-governance.md`. |
| 2 | **Divergência na contagem de ações**: a prosa anuncia `"6 ações"`, mas a tabela técnica apresenta apenas **5 ações**. | Decomposição reconstruída sobre os 4 gaps reais (`G-01` a `G-04`) em 7 micro-tarefas verificáveis (`T-01` a `T-07`). |
| 3 | **KPIs sem lastro empírico rastreável**: percentuais de `65%` (aprovação em 1ª rodada) e `35%` (falhas de Tier 1) não possuem log ou dataset auditável no repositório. | Classificados formalmente como **premissas estimativas não verificadas**; metas operacionais ancoradas em critérios binários de teste. |
| 4 | **Contagem nominal dos `"14 agentes planejadores"`**: 6 arquivos com referência verificada em disco + 10 sem referência totalizam **16 agentes** (ou **15 emissores de planos R-064** ao excluir `governance-factory`). | Escalado como **Decisão `D-01`** para fixação explícita no Gate HITL antes da execução de `T-03`, `T-04` e `T-07`. |

## Diagnóstico Forense — RCA Upstream (R-055 Q0)

- **Classificação de Intenção**: `corretivo`

| Dimensão Q0 | Análise Obrigatória (plano `corretivo`) |
|---|---|
| Origem Upstream (Fonte Geradora) | Assimetria entre artefatos geradores SSoT e o gate consumidor: (a) `plan-template-implementation.md` e `plan-template-refactor.md` não contêm a matriz de micro-tarefas `T-01`–`T-NN` com `target_files` e `verification_command`; (b) `planner-preflight-checklist.md` omite as 6 chaves `V2_KEYS` e está ausente (`0` ocorrências literais em disco) de 10 agentes planejadores/consultores (3 planejadores de domínio e os 7 `*-arch-advisor` não-Python); (c) `@docs-engineer` e `@governance-maintainer` persistem planos sem acionar `validate_plan_v2_frontmatter`. |
| Análise de Escape (Falha de Contenção) | `tests/governance_audit/test_plan_lessons_harvester_governance.py` audita apenas 6 arquivos em `PLANNER_AGENTS` e não verifica as 6 chaves `V2_KEYS` em `planner-preflight-checklist.md`, o vínculo nos demais 10 planejadores/advisors R-064, a matriz `T-01` + `verification_command` nos templates `implementation`/`refactor` nem a invocação de `validate_plan_v2_frontmatter` nos agentes materializadores. |
| Neutralização na Fonte | Atualização direta do checklist pré-voo (`T-01`), dos templates SSoT (`T-02`), dos contratos dos 3 planejadores de domínio (`T-03`) e dos 7 `*-arch-advisor` não-Python (`T-04`), além do hard-stop pré-escrita nos 2 materializadores (`T-05`), seguida de gate consolidado read-only (`T-06`) e blindagem pelo sensor determinístico `tests/governance_audit/test_planner_preflight_v2_enforcement.py` (`T-07`). |

## 2. Artefatos Afetados e `allowed_files`

Todos os 16 caminhos em `allowed_files` correspondem estritamente a arquivos com mutação real planejada (15 existentes em disco + 1 novo arquivo de teste em `T-07`, sem alvos condicionais).

| # | Caminho em `allowed_files` | Estado | Executor Canônico (C7) | Papel na Manutenção |
|---|---|---|---|---|
| 1 | `.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md` | Existente | `@governance-maintainer` | Inclusão concisa das 6 chaves `V2_KEYS` e `reviewer` distinto de `author` preservando `C1`–`C10` e limites `<= 2048 bytes` / `<= 40 linhas`. |
| 2 | `.github/skills/specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md` | Existente | `@governance-maintainer` | Adição da matriz `T-01`–`T-NN` (2–5 min, `target_files`, `verification_command`) e chaves v2 no frontmatter. |
| 3 | `.github/skills/refactoring-planning-patterns/references/plan-template-refactor.md` | Existente | `@governance-maintainer` | Adição da matriz `T-01`–`T-NN` (2–5 min, `target_files`, `verification_command`) e chaves v2 no frontmatter. |
| 4 | `.github/agents/docs-engineer.agent.md` | Existente | `@governance-maintainer` | Hard-stop pré-escrita com `validate_plan_v2_frontmatter` e exceção restrita de CLI read-only. |
| 5 | `.github/agents/governance-maintainer.agent.md` | Existente | `@governance-maintainer` | Hard-stop pré-escrita com `validate_plan_v2_frontmatter` para planos e emendas em `docs/plans/governance/`. |
| 6 | `.github/agents/feature-planner.agent.md` | Existente | `@governance-maintainer` | Injeção de referência lazy Nível 3 (`C1`–`C10`) ao `planner-preflight-checklist.md`. |
| 7 | `.github/agents/refactor-planner.agent.md` | Existente | `@governance-maintainer` | Injeção de referência lazy Nível 3 (`C1`–`C10`) ao `planner-preflight-checklist.md`. |
| 8 | `.github/agents/test-strategy.agent.md` | Existente | `@governance-maintainer` | Injeção de referência lazy Nível 3 (`C1`–`C10`) ao `planner-preflight-checklist.md`. |
| 9 | `.github/agents/backend/database/database-arch-advisor.agent.md` | Existente | `@governance-maintainer` | Injeção de referência lazy Nível 3 (`C1`–`C10`) ao `planner-preflight-checklist.md`. |
| 10 | `.github/agents/backend/ejb/ejb-arch-advisor.agent.md` | Existente | `@governance-maintainer` | Injeção de referência lazy Nível 3 (`C1`–`C10`) ao `planner-preflight-checklist.md`. |
| 11 | `.github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md` | Existente | `@governance-maintainer` | Injeção de referência lazy Nível 3 (`C1`–`C10`) ao `planner-preflight-checklist.md`. |
| 12 | `.github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md` | Existente | `@governance-maintainer` | Injeção de referência lazy Nível 3 (`C1`–`C10`) ao `planner-preflight-checklist.md`. |
| 13 | `.github/agents/backend/struts/struts-arch-advisor.agent.md` | Existente | `@governance-maintainer` | Injeção de referência lazy Nível 3 (`C1`–`C10`) ao `planner-preflight-checklist.md`. |
| 14 | `.github/agents/frontend/angular/angular-arch-advisor.agent.md` | Existente | `@governance-maintainer` | Injeção de referência lazy Nível 3 (`C1`–`C10`) ao `planner-preflight-checklist.md`. |
| 15 | `.github/agents/frontend/react/react-arch-advisor.agent.md` | Existente | `@governance-maintainer` | Injeção de referência lazy Nível 3 (`C1`–`C10`) ao `planner-preflight-checklist.md`. |
| 16 | `tests/governance_audit/test_planner_preflight_v2_enforcement.py` | Novo | `@python-router` → `@python-arch-advisor` → `@python-developer` / `@python-test-engineer` | Sensor determinístico Q3 garantindo chaves v2 no preflight, ponteiro nos planejadores fixados em `D-01`, `T-01` + `verification_command` nos 2 templates e invocação do validador nos 2 executores. |

## 3. Plano de Correção em Lote (Plan-Then-Batch)

As micro-tarefas abaixo respeitam duração atômica de **2 a 5 minutos** cada, `target_files` estritamente contidos em `allowed_files` (sem arquivos condicionais), `verification_command` binário e não-interativo que **falha antes da mutação (`EXIT != 0`) e passa após a mutação (`EXIT 0`)**, e segregação explícita entre a trilha declarativa (`@governance-maintainer`, `T-01` a `T-06`) e a trilha Python (`@python-router`, `T-07`, conforme invariante `C7`).

### `T-01` — Atualização do `planner-preflight-checklist.md` com as 6 chaves v2 OTel (3 min)

- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `[]`
- **`target_files`**:
  - `.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md`
- **`action`**: Incorporar de forma enxuta em `C5`/`C9` as 6 chaves obrigatórias de `V2_KEYS` (`session_id`, `workflow_id`, `workflow_trace_id`, `parent_plan_ref`, `critic_rubric_gaps`, `critic_findings_summary`) e a segregação `reviewer` distinto de `author`, compactando prosa redundante para preservar integralmente `C1`–`C10`, os tokens obrigatórios e os tetos `<= 2048 bytes` e `<= 40 linhas` auditados por `test_plan_lessons_harvester_governance.py:104-105`.
- **`verification_command`**:
```bash
node -e "const fs=require('fs');const b=fs.readFileSync('.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md');const s=b.toString('utf8');const req=['session_id','workflow_id','workflow_trace_id','parent_plan_ref','critic_rubric_gaps','critic_findings_summary','reviewer'];if(b.length>2048||s.split(/\r?\n/).length>40||req.some(k=>!s.includes(k)))process.exit(1);console.log('T01_V2_KEYS_OK');" && python -m pytest tests/governance_audit/test_upstream_rca_gate.py tests/governance_audit/test_workflows_parity_and_gates.py tests/governance_audit/test_local_project_isolation.py tests/governance_audit/test_plan_lessons_harvester_governance.py -q --tb=short
```
- **`done_criteria`**: O comando falha no estado pré-mutação (chaves `V2_KEYS` ausentes) e retorna `EXIT 0` pós-mutação com `<= 2048 bytes`, `<= 40 linhas` e as 4 suítes regressivas verdes.

### `T-02` — Inclusão da Matriz de Micro-Tarefas `T-01`–`T-NN` nos Templates `implementation` e `refactor` (4 min)

- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `["T-01"]`
- **`target_files`**:
  - `.github/skills/specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md`
  - `.github/skills/refactoring-planning-patterns/references/plan-template-refactor.md`
- **`action`**: Adicionar em ambos os templates a seção padronizada de decomposição atômica (`T-01` a `T-NN`, janela de 2–5 min por micro-tarefa, `target_files` contidos em `allowed_files` e `verification_command` binário) e alinhar o exemplo de frontmatter R-064 com as 6 chaves do Schema v2 OTel.
- **`verification_command`**:
```bash
node -e "const fs=require('fs');const req=['T-01','target_files','verification_command','session_id','workflow_id','workflow_trace_id','parent_plan_ref','critic_rubric_gaps','critic_findings_summary'];for(const f of ['.github/skills/specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md','.github/skills/refactoring-planning-patterns/references/plan-template-refactor.md']){const s=fs.readFileSync(f,'utf8');if(req.some(k=>!s.includes(k)))process.exit(1);}console.log('T02_OK');"
```
- **`done_criteria`**: O comando falha antes da mutação e retorna `EXIT 0` após ambos os templates exigirem `T-01`, `target_files`, `verification_command` e as 6 chaves v2 OTel, sem marcadores vedados por `T1-7`.

### `T-03` — Injeção do Checklist Pré-Voo nos 3 Planejadores de Domínio Faltantes (4 min)

- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `["T-01"]`
- **`target_files`**:
  - `.github/agents/feature-planner.agent.md`
  - `.github/agents/refactor-planner.agent.md`
  - `.github/agents/test-strategy.agent.md`
- **`action`**: Injetar em lote único no corpo Markdown dos 3 planejadores de domínio a linha canônica `- **Checklist Pré-Voo (C1–C10)**: Antes do Gate @plan-critic, validar .github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md.` (`<= 280 chars`), conforme escopo aprovado na Decisão HITL `D-01`, sem alterar frontmatter nem `catalog.yaml`.
- **`verification_command`**:
```bash
node -e "const fs=require('fs');for(const f of ['.github/agents/feature-planner.agent.md','.github/agents/refactor-planner.agent.md','.github/agents/test-strategy.agent.md']){const s=fs.readFileSync(f,'utf8');if(!s.includes('planner-preflight-checklist.md')||!s.includes('C1–C10'))process.exit(1);}console.log('T03_OK');"
```
- **`done_criteria`**: O comando falha antes da mutação (`0` ocorrências atuais nos 3 arquivos) e retorna `EXIT 0` pós-mutação respeitando o orçamento de bytes/linhas `R-065`.

### `T-04` — Injeção do Checklist Pré-Voo nos 7 Consultores Arquiteturais Não-Python Faltantes (5 min)

- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `["T-01"]`
- **`target_files`**:
  - `.github/agents/backend/database/database-arch-advisor.agent.md`
  - `.github/agents/backend/ejb/ejb-arch-advisor.agent.md`
  - `.github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md`
  - `.github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md`
  - `.github/agents/backend/struts/struts-arch-advisor.agent.md`
  - `.github/agents/frontend/angular/angular-arch-advisor.agent.md`
  - `.github/agents/frontend/react/react-arch-advisor.agent.md`
- **`action`**: Injetar em lote único na seção `Materialização Universal de Planos e Contrato Read-Only (R-064)` dos 7 `*-arch-advisor` não-Python (que hoje referenciam apenas `plan-template-implementation.md` e `plan-frontmatter-r064.md`, com `0` ocorrências de `planner-preflight-checklist.md` em disco) o ponteiro lazy Nível 3 `C1–C10` para `.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md`, conforme escopo aprovado na Decisão HITL `D-01`, sem tocar em `catalog.yaml`.
- **`verification_command`**:
```bash
node -e "const fs=require('fs');for(const p of ['.github/agents/backend/database/database-arch-advisor.agent.md','.github/agents/backend/ejb/ejb-arch-advisor.agent.md','.github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md','.github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md','.github/agents/backend/struts/struts-arch-advisor.agent.md','.github/agents/frontend/angular/angular-arch-advisor.agent.md','.github/agents/frontend/react/react-arch-advisor.agent.md']){const s=fs.readFileSync(p,'utf8');if(!s.includes('planner-preflight-checklist.md')||!s.includes('C1–C10'))process.exit(1);}console.log('T04_OK');"
```
- **`done_criteria`**: O comando falha antes da mutação (`EXIT 1` verificado contra o disco atual) e retorna `EXIT 0` após os 7 consultores arquiteturais referenciarem `planner-preflight-checklist.md` dentro dos limites `R-065`.

### `T-05` — Hard-Stop Pré-Escrita com `validate_plan_v2_frontmatter` em `@docs-engineer` e `@governance-maintainer` (4 min)

- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `["T-01"]`
- **`target_files`**:
  - `.github/agents/docs-engineer.agent.md`
  - `.github/agents/governance-maintainer.agent.md`
- **`action`**: Adicionar instrução obrigatória pré-persistência no corpo de `docs-engineer.agent.md` e `governance-maintainer.agent.md` exigindo validação sem erros contra `tools.plan_lineage_query.schema.validate_plan_v2_frontmatter` antes de gravar planos em `docs/plans/` (observada a política aprovada na Decisão HITL `D-02` para `V2_CUTOFF_DATE = "2026-11-15"`), incluindo em `docs-engineer.agent.md` exceção estrita de CLI read-only para esse validador (com verificação determinística equivalente em Node.js no sandbox Windows), sem mutar `catalog.yaml`.
- **`verification_command`**:
```bash
node -e "const fs=require('fs');for(const f of ['.github/agents/docs-engineer.agent.md','.github/agents/governance-maintainer.agent.md']){if(!fs.readFileSync(f,'utf8').includes('validate_plan_v2_frontmatter'))process.exit(1);}console.log('T05_OK');"
```
- **`done_criteria`**: O comando falha antes da mutação (`0` menções atuais nos 2 agentes) e retorna `EXIT 0` após ambos os agentes materializadores declararem o gate pré-escrita `validate_plan_v2_frontmatter`.

### `T-06` — Verificação Read-Only Consolidada Pós-Mutações Declarativas e Regressão Integral (2 min)

- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `["T-01", "T-02", "T-03", "T-04", "T-05"]`
- **`target_files`**: `[]`
- **`action`**: Executar gate estritamente read-only (zero escrita em disco) validando em conjunto a aplicação efetiva do lote declarativo (`T-01` a `T-05`) e a regressão completa de `tests/governance_audit/`, confirmando paridade integral dos mecanismos já vigentes (`T2-RCA/Q0`, selos `lessons_*`, auditoria pós-execução `N1`/`N2`/`N3`, orçamentos `R-065` e isolamento `C10`).
- **`verification_command`**:
```bash
node -e "const fs=require('fs');const checks=[['.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md','critic_findings_summary'],['.github/skills/specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md','verification_command'],['.github/skills/refactoring-planning-patterns/references/plan-template-refactor.md','verification_command'],['.github/agents/feature-planner.agent.md','planner-preflight-checklist.md'],['.github/agents/docs-engineer.agent.md','validate_plan_v2_frontmatter'],['.github/agents/governance-maintainer.agent.md','validate_plan_v2_frontmatter']];for(const [f,k] of checks){if(!fs.readFileSync(f,'utf8').includes(k))process.exit(1);}console.log('T06_BATCH_STATE_OK');" && python -m pytest tests/governance_audit/ -q --tb=short
```
- **`done_criteria`**: O comando falha antes do lote declarativo (`EXIT 1`) e retorna `EXIT 0` após `T-01`–`T-05` sem nenhuma regressão na suíte `tests/governance_audit/`.

### `T-07` — Criação do Sensor Determinístico `test_planner_preflight_v2_enforcement.py` via Rota Python (5 min)

- **`owner_agent`**: `@python-router` (`@python-arch-advisor` → `@python-developer` / `@python-test-engineer`)
- **`depends_on`**: `["T-06"]`
- **`target_files`**:
  - `tests/governance_audit/test_planner_preflight_v2_enforcement.py`
- **`action`**: Delegar ao `@python-router` (respeitando `C7` e emitindo plano filho `plan_type: "implementation"` com `parent_plan_ref` apontando para este plano caso exigido pelo Gate 2 do domínio Python) a implementação de `tests/governance_audit/test_planner_preflight_v2_enforcement.py`, cobrindo 4 invariantes determinísticas: (1) presença das 6 chaves `V2_KEYS` e `reviewer` em `planner-preflight-checklist.md`; (2) referência a `planner-preflight-checklist.md` na lista nominal de planejadores fixada em `D-01`; (3) presença de `T-01`, `target_files` e `verification_command` em `plan-template-implementation.md` e `plan-template-refactor.md`; (4) menção a `validate_plan_v2_frontmatter` em `docs-engineer.agent.md` e `governance-maintainer.agent.md`.
- **`verification_command`**:
```bash
node -e "const fs=require('fs');const f='tests/governance_audit/test_planner_preflight_v2_enforcement.py';if(!fs.existsSync(f))process.exit(1);const s=fs.readFileSync(f,'utf8');for(const k of ['def test_','V2_KEYS','planner-preflight-checklist.md','verification_command','validate_plan_v2_frontmatter']){if(!s.includes(k))process.exit(1);}console.log('T07_SENSOR_STRUCTURE_OK');" && python -m pytest tests/governance_audit/test_planner_preflight_v2_enforcement.py tests/governance_audit/ -q --tb=short
```
- **`done_criteria`**: O comando é 100% binário e não-interativo, falha antes da criação do sensor (`EXIT 1`) e retorna `EXIT 0` após `test_planner_preflight_v2_enforcement.py` e toda a suíte `tests/governance_audit/` passarem integralmente via rota `@python-router` (`C7`).

## 4. Alternativas Rejeitadas

| Alternativa Avaliada | Motivo da Rejeição |
|---|---|
| Criar novo módulo Python de validação de frontmatter v2 em `tools/` | Rejeitada por violar DRY/SSoT: `tools/plan_lineage_query/schema.py` já implementa `validate_plan_v2_frontmatter`, `V2_KEYS` e `V2_CUTOFF_DATE`. |
| Expandir `planner-preflight-checklist.md` adicionando itens `C11` e `C12` ou excedendo `2048 bytes` | Rejeitada por quebrar asserções determinísticas (`len(lines) <= 40`, `len(raw_bytes) <= 2048` e `C1`–`C10`) em `test_plan_lessons_harvester_governance.py:104-109`. |
| Reimplementar `T2-RCA/Q0`, selos `lessons_*` e níveis `N1`–`N3` conforme texto bruto do documento-fonte | Rejeitada por violação direta de YAGNI (`R-011`): auditoria empírica confirmou que tais mecanismos já estão ativos e cobertos por testes. |
| Implementar `test_planner_preflight_v2_enforcement.py` diretamente via `@governance-maintainer` | Rejeitada por violar a Segregação Territorial `C7`, que determina roteamento obrigatório de arquivos `*.py` ao `@python-router`. |
| Incluir `.github/agents/catalog.yaml` de modo condicional em `allowed_files` e `target_files` | Rejeitada na revisão pós-Rodada 1 por adicionar escopo condicional desnecessário: mutações restritas ao corpo Markdown dos `.agent.md` não alteram chaves catalogadas em `catalog.yaml`. |

## 5. Reúso Sistêmico (R-055: Q0/Q1/Q2/Q3) e Sensores `tests/governance_audit/`

| Questão R-055 | Aplicação Sistêmica neste Plano |
|---|---|
| **Q0 (RCA Upstream)** | Neutraliza a causa geradora nos 2 templates defasados (`implementation` e `refactor`), no checklist pré-voo compartilhado e nos contratos de autoria/persistência, eliminando correções pontuais plano a plano. |
| **Q1 (Generalização Horizontal)** | Cobre toda a classe de planejadores R-064 (6 já conformes em disco + 10 planejadores/advisors faltantes conforme `D-01`) e 100% dos agentes com permissão de escrita em `docs/plans/` (`@docs-engineer` e `@governance-maintainer`). |
| **Q2 (Prevenção Estrutural / Hard-Stop)** | Desloca a detecção de falhas `T1-8` para antes da gravação em disco via `validate_plan_v2_frontmatter`, poupando ciclos LLM de `@plan-critic` em planos estruturalmente inválidos. |
| **Q3 (Sensor Determinístico)** | Materializa `tests/governance_audit/test_planner_preflight_v2_enforcement.py` (`T-07`), impedindo regressão silenciosa em PRs futuros sobre o checklist, os planejadores, os templates e os executores. |

## 6. Riscos, Mitigações e Decisões Pendentes para o Gate HITL

### 6.1 Matriz de Riscos Operacionais e de Regressão

| ID | Risco Identificado | Impacto | Mitigação Determinística |
|---|---|---|---|
| `R-01` | Falsos positivos em planos legados devido a `V2_CUTOFF_DATE = "2026-11-15"` em `is_v2_eligible` (caso recebam edição parcial ou atualização de data). | `MEDIUM` | Preservar isenção para `created_at` anterior a `2026-11-15` sem opt-in e aplicar regra explícita da Decisão HITL `D-02` nos agentes materializadores. |
| `R-02` | Estouro do teto `<= 2048 bytes` / `<= 40 linhas` em `planner-preflight-checklist.md` (`1983 bytes` atuais, margem de `65 bytes`) ou quebra de tokens auditados por `test_plan_lessons_harvester_governance.py`. | `HIGH` | Compactar redundâncias verbais em `C1`–`C10` sem remover tokens obrigatórios (`agent-contracts`, `handoff-governance`, `terminal-governance`, `Exceção Única Canônica`, `OWASP ASI06`, `plano_materializacao_pendente`, `R-065`) e validar bytes/linhas diretamente no `verification_command` de `T-01`. |
| `R-03` | Bloqueio contratual de `@docs-engineer` para invocar CLI Python no sandbox Windows (prevenção Defender/AMSI). | `MEDIUM` | Formalizar em `T-05` exceção restrita de CLI read-only para `validate_plan_v2_frontmatter` acompanhada de validação determinística equivalente em Node.js no sandbox. |
| `R-04` | Adoção indevida dos KPIs `65%` / `35%` do documento-fonte como baseline oficial sem evidência empírica. | `LOW` | Registrar ambos como premissas não auditáveis (§ 1.3) e medir aceite exclusivamente por `0` erros no validador e `100%` de aprovação em `pytest tests/governance_audit/`. |

### 6.2 Decisões Pendentes para Deliberação Humana no Gate HITL (Etapa 4)

1. **Decisão `D-01` — Fixação da Lista Nominal dos Agentes Sujeitos ao `planner-preflight-checklist.md`**:
   - **Opção D-01A (Recomendada)**: Fixar os **15 agentes emissores de planos R-064** (`agent-auditor`, `bug-triage`, `requirements-analyst`, `tech-solution-architect`, `feature-planner`, `refactor-planner`, `test-strategy` e os 8 `*-arch-advisor` incluindo `python-arch-advisor`), preservando adicionalmente o ponteiro já existente em `governance-factory` (6 já presentes em disco + delta real de 10 agentes em `T-03`/`T-04` = 16 arquivos com referência no total; 15 planejadores R-064 exigidos pelo sensor `T-07`).
   - **Opção D-01B**: Restringir estritamente a **14 agentes**, indicando nominalmente no Gate HITL qual agente da lista acima deve ser excluído da obrigatoriedade do sensor `T-07`.
2. **Decisão `D-02` — Tratamento do `V2_CUTOFF_DATE = "2026-11-15"` no Hard-Stop Pré-Escrita**:
   - **Opção D-02A (Recomendada)**: Manter `V2_CUTOFF_DATE = "2026-11-15"` inalterado em `tools/plan_lineage_query/schema.py`; exigir `validate_plan_v2_frontmatter` em 100% dos planos novos (`created_at` igual ou posterior a `2026-11-15`) e, ao editar metadados pós-execução de planos legados anteriores ao cutoff, vedar inserção parcial de chaves `V2_KEYS`.
   - **Opção D-02B**: Executar o Hard-Stop pré-escrita apenas quando `status == "DRAFT"` e `created_at` for igual ou posterior a `2026-11-15`, isentando qualquer atualização de fechamento (`lessons_*` / `post_exec_*`) em planos já aprovados.

#### Registro de Deliberação e Aprovação Humana — Gate HITL (Etapa 4)

- **Status do Gate HITL**: `APPROVED` (`approved: true`)
- **Aprovado por (`approved_by`)**: `humano (usuário)`
- **Data da aprovação (`approved_at`)**: `2026-11-28`
- **Rastreabilidade (`workflow_trace_id`)**: `wf-governance-plan-critic-v2-001`
- **Decisões Deliberadas**:
  - **`D-01`**: **Opção A do plano (`Opção D-01A` — lista nominal completa)** — fixados os 15 agentes emissores de planos R-064 sujeitos ao `planner-preflight-checklist.md` no sensor `T-07` (`agent-auditor`, `bug-triage`, `requirements-analyst`, `tech-solution-architect`, `feature-planner`, `refactor-planner`, `test-strategy` e os 8 `*-arch-advisor` incluindo `python-arch-advisor`), preservando adicionalmente o ponteiro já existente em `governance-factory`.
  - **`D-02`**: **Opção A (`Opção D-02A` — manter `V2_CUTOFF_DATE` `2026-11-15`)** — mantido `V2_CUTOFF_DATE = "2026-11-15"` inalterado em `tools/plan_lineage_query/schema.py`, exigindo `validate_plan_v2_frontmatter` em 100% dos planos novos a partir de `2026-11-15` e vedando inserção parcial de chaves `V2_KEYS` em edições pós-execução de planos legados.
- **Invariante de Escopo**: Escopo, micro-tarefas e `allowed_files` mantidos integralmente inalterados.

## 7. Rollback e Critério de Pronto

### 7.1 Procedimento de Rollback

1. **Pré-commit (reversão imediata na worktree)**:
```bash
git restore --staged --worktree -- .github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md .github/skills/specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md .github/skills/refactoring-planning-patterns/references/plan-template-refactor.md .github/agents/
rm -f tests/governance_audit/test_planner_preflight_v2_enforcement.py
```
2. **Pós-commit (reversão auditável sem reescrever histórico)**:
```bash
GOV_COMMIT_SHA=$(git log -n 1 --format=%H --grep="20261128-120000-governance-maintenance-plan-critic-v2-rejeicoes")
test -n "$GOV_COMMIT_SHA" && git revert --no-edit "$GOV_COMMIT_SHA"
python -m pytest tests/governance_audit/ -q --tb=short
```

### 7.2 Critério de Pronto (Definition of Done)

- Decisões `D-01` e `D-02` deliberadas no Gate HITL e plano promovido para `status: APPROVED` / `approved: true`.
- Micro-tarefas declarativas `T-01` a `T-05` e verificação consolidada `T-06` concluídas por `@governance-maintainer` com `0` erros em `get_errors` e suítes regressivas verdes.
- Micro-tarefa Python `T-07` concluída via `@python-router` (`C7`) com `tests/governance_audit/test_planner_preflight_v2_enforcement.py` passando integralmente.
- Auditoria pós-execução (`N1`, `N2`, `N3`) registrada por `@agent-auditor` na Etapa 5b com veredito `PASS`.

## Parecer do Revisor Cético Pré-HITL (R-064)

### Rodada 1 — Histórico de Revisão (`@plan-critic`)

- **Tier 1 (Determinístico)**: `PASS`
- **Tier 2 (`@plan-critic`)**: `NEEDS_REVISION` registrado na Rodada 1 (`review_rounds: 1`); plano revisado na Etapa 3 aguardando Rodada 2 do `@plan-critic`.
- **Resumo de Achados da Rodada 1 (`critic_findings_summary`)**: `0 BLOCKER`, `1 HIGH` (`majors: 1`), `2 MEDIUM + 1 LOW` (`minors: 3`), `0 NIT`.
- **Registro Factual de Tratamento Pós-Rodada 1**:
  1. **Achado 1 (`HIGH` — `T2-SCOPE`, contagem de agentes com `planner-preflight-checklist.md` e remoção de alvos sem mutação)**:
     - *Contraprova empírica em disco sobre os 7 `*-arch-advisor`*: Inspeção literal em `.github/agents/**` confirmou que apenas **6** arquivos contêm `planner-preflight-checklist.md` (`agent-auditor.agent.md:143`, `backend/python/python-arch-advisor.agent.md:112`, `bug-triage.agent.md:391`, `governance-factory.agent.md:289`, `requirements-analyst.agent.md:170`, `tech-solution-architect.agent.md:277`, mesma lista de `PLANNER_AGENTS` em `tests/governance_audit/test_plan_lessons_harvester_governance.py:45-56`). Os 7 `*-arch-advisor` não-Python (`database`, `ejb`, `spring-boot`, `spring-reactive`, `struts`, `angular`, `react`) possuem **`0` ocorrências** de `planner-preflight-checklist.md` em disco (referenciam apenas `plan-template-implementation.md` e `plan-frontmatter-r064.md`, fazendo o `verification_command` de `T-04` retornar `EXIT 1` no estado atual). Mantidos os 7 `*-arch-advisor` em `G-01`, `Q0`, `D-01`, `allowed_files` e `T-04` em estrita observância à verificação contra fonte real.
     - *Remoção de `catalog.yaml` acolhida*: `.github/agents/catalog.yaml` removido integralmente de `allowed_files`, da Tabela § 2 e de `T-03`, `T-04` e `T-05`.
  2. **Achado 2 (`MEDIUM` — `T2-TEST`, `verification_command` binário discriminando antes/depois)**: Acolhido integralmente em `T-01` a `T-07`; todos os 7 comandos falham com `EXIT != 0` no estado pré-mutação atual do repositório e retornam `EXIT 0` somente após a mutação esperada e aprovação regressiva (`T-01` também valida os limites `<= 2048 bytes` e `<= 40 linhas`).
  3. **Achado 3 (`MEDIUM` — `T2-CONS`, `target_files` em `T-06`)**: Acolhido integralmente; `T-06` ajustado para `target_files: []`, removendo `planner-preflight-checklist.md`.
  4. **Achado 4 (`LOW` — `T2-CONS`, `catalog.yaml` condicional em `target_files`)**: Acolhido integralmente com exclusão completa de `.github/agents/catalog.yaml` dos alvos condicionais.
  5. **Reforço de `T-07` (`T2-TEST` / `C7`)**: `verification_command` de `T-07` tornado composto, binário e não-interativo (`--tb=short -q`), validando estrutura das 4 invariantes e execução do pytest com rota `@python-router` (`C7`) preservada.


### Rodada 2 — Parecer Final (`@plan-critic`)

- **Workflow Trace ID**: `wf-governance-plan-critic-v2-001`
- **Rodada (`review_rounds`)**: `2`
- **Tier 1 Determinístico (`review_tier1`)**: `PASS`
- **Veredito (`review_verdict`)**: `PASS_WITH_NITS` (**APPROVED para Gate Humano** — `status: DRAFT` e `approved: false` preservados até deliberação explícita no Gate HITL)
- **Lacunas de Rubrica (`critic_rubric_gaps`)**: `[]` (nenhuma lacuna aberta)
- **Adjudicação da Rodada 1**: o apontamento `HIGH` (`MAJOR`) da Rodada 1 foi formalmente adjudicado pelo `@plan-critic` como **retirado**, e os apontamentos `MINOR` da Rodada 1 foram integralmente endereçados na revisão do plano.
- **Registro de NITs da Rodada 2 (`nits: 2`)**:
  1. **NIT-01 (Frontmatter desatualizado — Resolvido)**: sincronização do frontmatter YAML com o parecer da Rodada 2 (`review_rounds: 2`, `review_verdict: PASS_WITH_NITS`, `critic_findings_summary.last_verdict: "PASS_WITH_NITS"`, `critic_rubric_gaps: []`) concluída nesta persistência.
  2. **NIT-02 (KPIs `65%`/`35%` como premissas estimativas — Informativo)**: percentuais históricos citados no diagnóstico permanecem explicitados como premissas estimativas de distribuição, sem impacto bloqueante na execução determinística nem no Gate HITL.

## Parecer de Conformidade Pós-Execução (R-064)

| Campo | Valor |
| :--- | :--- |
| `workflow_trace_id` | `wf-governance-plan-critic-v2-001` |
| `post_exec_reviewer` | `@agent-auditor` |
| `post_exec_review_verdict` | `PASS_WITH_WARNINGS` |
| `post_exec_reviewed_at` | `2026-11-28` |
| Transição de `status` | `APPROVED` → `COMPLETED` |
| Papel do Plano na Cadeia | Plano raiz de governança (`plan_type: "governance"`, autor `@agent-auditor`) |

### Auditoria em 3 Níveis (`N1` / `N2` / `N3`) — `@agent-auditor`

| Nível | Escopo Avaliado | Resultado | Evidências Verificadas |
| :--- | :--- | :--- | :--- |
| `N1` — Escopo e Fronteira Territorial | `allowed_files`, `C10` (`R-043` / `R-044`) e artefatos protegidos | `PASS` | 15 arquivos declarativos alterados dentro de `allowed_files`; verificação `C10` limpa (zero vazamento de caminhos locais ou slugs externos); `tools/plan_lineage_query/schema.py`, `V2_CUTOFF_DATE` (`"2026-11-15"`) e `.github/agents/catalog.yaml` intactos. |
| `N2` — Completude Normativa | Questões `Q0`–`Q3` e ausência de placeholders | `PASS` | Requisitos e decisões `Q0`–`Q3` integralmente atendidos nos contratos declarativos e no sensor determinístico; zero placeholders residuais. |
| `N3` — Verificação Executável e Regressão | Sensor `test_planner_preflight_v2_enforcement.py` e suíte `tests/governance_audit/` | `PASS_WITH_WARNINGS` | Sensor `tests/governance_audit/test_planner_preflight_v2_enforcement.py`: `48 passed` (`0 failed`); regressão `tests/governance_audit/`: `1245 passed, 1 failed` pré-existente `S1` (`test_agent_root_contract.py::test_s1_tools_exatas_do_agent_root`). |

### Desvios e Decisões HITL Registrados

1. **Desvio HITL — Commit Prévio Dispensado**: O commit prévio da árvore de trabalho antes da execução das mutações foi explicitamente dispensado pelo usuário.
2. **Decisão HITL — Diff de `.github/agents/agent-root.agent.md` Fora de Escopo (Falha `S1`)**: O diff de `.github/agents/agent-root.agent.md` (`tools` `5`→`11` e newline final) foi declarado pelo usuário **FORA DE ESCOPO** desta demanda e causa a falha `S1` `test_agent_root_contract.py::test_s1_tools_exatas_do_agent_root` — mantido como pendência separada, não corrigida neste workflow.
