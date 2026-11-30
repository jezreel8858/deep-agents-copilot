---
status: "COMPLETED"
approved: true
approved_at: "2026-11-28"
approved_by: "HITL ask_questions (Aprovar e executar)"
author: "@docs-engineer"
diagnostic_origin: "@agent-auditor"
plan_type: "governance"
tier: "governance-normative"
reversibility: "T2"
created_at: "2026-11-28"
plan_ref: "docs/plans/governance/20261128-140000-governance-maintenance-session-lifecycle-cost-opt.md"
related-planning-doc: "docs/plans/governance/20260927-090000-governance-maintenance-session-checkpoint-recovery.md"
parent_plan_ref: "docs/plans/governance/20260927-090000-governance-maintenance-session-checkpoint-recovery.md"
review_verdict: "PASS_WITH_NITS"
review_rounds: 2
reviewer: "@plan-critic"
review_tier1: "PASS"
post_exec_review_verdict: "PASS_WITH_NITS"
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: "2026-11-28"
session_id: "sess-20261128-session-lifecycle"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-governance-session-lifecycle-cos-20261128"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 0
  nits: 2
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@docs-engineer"
allowed_files:
  - "tests/governance_audit/test_session_lifecycle_governance.py" # [A CRIAR]
  - "tests/governance_audit/test_root_instruction_file_budget.py"
  - "tests/governance_audit/test_session_checkpoint_recovery_governance.py"
  - "tests/governance_audit/test_root_agent_impersonation_governance.py"
  - "CLAUDE.md"
  - ".github/copilot-instructions.md"
  - ".github/skills/context-mode/SKILL.md"
  - ".github/prompts/ctx-checkpoint.prompt.md"
  - ".github/prompts/ctx-resume.prompt.md"
  - ".github/prompts/ctx-status.prompt.md"
  - ".github/prompts/implement.prompt.md"
progress:
  - task_id: "T-01"
    status: "done"
  - task_id: "T-02"
    status: "done"
  - task_id: "T-03"
    status: "done"
  - task_id: "T-04"
    status: "done"
  - task_id: "T-05"
    status: "done"
  - task_id: "T-06"
    status: "skipped_out_of_scope"
  - task_id: "T-07"
    status: "done"

---

# Plano Consolidado de Governança e Manutenção: Gestão do Ciclo de Vida de Sessões e Otimização de Créditos (`R-069` / Context Mode)

Plano técnico anterior: [20260927-090000-governance-maintenance-session-checkpoint-recovery](../../../docs/plans/implementation/20260927-090000-governance-maintenance-session-checkpoint-recovery.md).

> **Governança de Materialização (`R-064`)**:
> - **Materializador / Autor Formal (`author`)**: `@docs-engineer` (Etapa 2 — `motivo: "plano_materializacao_pendente"`, emitido por `@agent-router`).
> - **Origem do Diagnóstico e Auditoria (`F-01..F-18`)**: `@agent-auditor` (Etapa 1 Read-Only).
> - **Executor Designado (Etapa 5 pós-HITL)**: `@governance-maintainer`.
> - **Consolidação SSOT**: Este documento unifica o corpo técnico aproveitável de **P1** (`plano_de_implementa_o_ciclo_de_vida_de_sess_es_e_otimiza_o_de_cr_ditos.md`, rascunho de `@python-arch-advisor`) devidamente saneado contra os achados `F-01..F-18` da auditoria de `@agent-auditor`, descartando **P2** (`20261128-080000-governance-maintenance-session-lifecycle-cos.md`) como plano separado para eliminar duplicidade de SSOT. Ambos os rascunhos na raiz são removidos após a persistência deste plano em `status: "DRAFT"` e `approved: false`.

---

## 1. Escopo da Manutenção, Consolidação da Auditoria (`F-01..F-18`) e Diagnóstico Forense (`R-055 Q0`)

### 1.1 Problema Diagnosticado e Origem
Em execuções extensas de workflows multi-etapa (`WORKFLOW-GOVERNANCE-MAINTENANCE`, `WORKFLOW-FEATURE-DEVELOPMENT`), sessões longas acumulam dezenas de turnos de chat, provocando re-envio quadrático de histórico de entrada (*Input Tokens* $O(N^2)$) e risco de colisão de checkpoints quando múltiplos chats operam na mesma branch/slug (`checkpoint::<slug>::<YYYY-MM-DD-HHmm>` com granularidade de minuto e sem redação explícita de dados sensíveis).

### 1.2 Reclassificação de Tipo e Tier (`F-14`)
- **`plan_type`**: `governance` (reclassificado a partir de `implementation` em P1).
- **`tier` / `reversibility`**: Reclassificado de `reversibility: "T1"` para **`reversibility: "T2"` (`tier: "governance-normative"`)**, pois o plano altera artefatos normativos globais de instrução raiz (`CLAUDE.md` com 145 linhas / 26785 B e `.github/copilot-instructions.md` com 147 linhas / 19071 B), prompts operacionais transversais e, opcionalmente, o hook global `.github/hooks/context-mode.json`.
- **Executor Canônico**: `@governance-maintainer` (somente na Etapa 5, após revisão pré-HITL de `@plan-critic` e aprovação humana via `ask_questions`).

### 1.3 Matriz de Saneamento dos Achados da Auditoria (`F-01..F-18`)

| Achados | Divergência / Defeito nos Rascunhos P1 e P2 | Saneamento Aplicado neste Plano Consolidado |
|---|---|---|
| **F-01, F-02** | Duplicidade de planos na raiz (P1 `implementation` + P2 `governance`) e múltiplos `workflow_trace_id` conflitantes (`wf-trace-20261128-133500` vs `wf-trace-20261128-080000`). | Consolidação em único SSOT em `docs/plans/governance/`, remoção dos rascunhos da raiz e adoção exclusiva de `workflow_trace_id: "wf-governance-session-lifecycle-cos-20261128"`. |
| **F-03, F-04** | Campos do crítico pré-preenchidos indevidamente em P2 (`review_verdict: "PASS"`, `review_rounds: 1`) antes da revisão real e linhagem desconectada. | Campos iniciados zerados na materialização e atualizados na Rodada 1 apenas com o parecer real do `@plan-critic` (`review_verdict: "NEEDS_REVISION"`, `review_rounds: 1`, `review_tier1: "PASS"`, sem pré-preencher aprovação); linhagem ancorada em `docs/plans/governance/20260927-090000-governance-maintenance-session-checkpoint-recovery.md`. |
| **F-05, F-06** | Risco de reutilização do ID `R-066` (reservado/descontinuado) e duplicação integral do texto de `R-059`/`R-060` nos arquivos-raiz. | Confirmado no disco que `CLAUDE.md` contém `R-001..R-068` (sem `R-066`). Nova regra **`R-069`** curta, apenas com ponteiro para `R-059`/`R-060` e `context-mode/SKILL.md`, preservando os tetos de linhas/bytes de `CLAUDE.md` e `copilot-instructions.md`. |
| **F-07, F-08** | Inclusão indevida de `.github/agents/agent-router.agent.md` (P1) e `.github/agents/agent-root.agent.md` (P2) em `allowed_files`. | Ambos **excluídos**: `@agent-router` é protegido pela Baseline `R-054` (proibido `context-mode`) e `@agent-root` é governado pelo kernel único `R-068` sem inflar persona. |
| **F-09** | Caminho inexistente `.github/skills/context-mode-patterns/SKILL.md` citado em P2. | Corrigido para o caminho real verificado em disco: `.github/skills/context-mode/SKILL.md`. |
| **F-10** | Over-engineering com criação do pacote Python `tools/context_mode_session_manager/*` (`__init__.py`, `session_lifecycle.py`). | Pacote Python **excluído integralmente**. O contrato de checkpoint e ciclo de vida é declarativo (skill + prompts + sensor de auditoria Q3). |
| **F-11, F-12** | Proposta de novo prompt `/ctx-list`, quebra do formato v1 de checkpoint e ausência de sanitização/redação antes de `ctx_index`. | Proibido criar `/ctx-list` (listagem absorvida em `/ctx-status`); sufixo curto de unicidade retrocompatível com v1 `checkpoint::<slug>::<YYYY-MM-DD-HHmm>`; regra mandatória de redação de segredos, PII e caminhos locais; desambiguação com `ask_questions` (`R-027`) em `/ctx-resume`. |
| **F-13, F-15** | Sensor em `.github/hooks/context-mode.json` com limiar inviável de KB (`640 KB`/`800 KB`), omissão do risco de `-EncodedCommand` Base64 e flag CLI inexistente `--verify` em `governance_sync`. | Limiar de KB eliminado; verificado no disco na Rodada 1 que `context-mode.json` apenas delega estado/contadores aos scripts `.github/hooks/ctx-sequence-guard.sh`/`.ps1` e `ctx-sequence-reset.sh`/`.ps1` sob 4 entradas `-EncodedCommand` Base64 — `T-06` movida para **follow-up fora do escopo** (opção `1b`); sintaxe `python -m tools.governance_sync --check` confirmada em `tools/governance_sync/__main__.py` e `tools/governance_sync/core.py:82-110`. |
| **F-14, F-16** | Classificação incorreta `reversibility: "T1"` para mudança normativa e rollback destrutivo `git checkout HEAD~1 -- .github/`. | Reclassificado para `governance-normative` / `T2`; rollback restrito a `git restore` sobre lista exata de arquivos + remoção explícita do teste criado + `python -m tools.governance_sync --check`. |
| **F-17, F-18** | Ordem não *Testing-First* em P2 e ausência de suíte de regressão obrigatória sobre checkpoints e anti-impersonação. | Decomposição *Testing-First* (`T-01` cria `test_session_lifecycle_governance.py` antes das mutações) e regressão obrigatória sobre `test_session_checkpoint_recovery_governance.py`, `test_root_agent_impersonation_governance.py` e `test_root_instruction_file_budget.py`. |

### 1.4 Diagnóstico Forense — RCA Upstream (`R-055 Q0`)
- **Classificação de Intenção (`intencao_plano`)**: `hibrido` (evolução normativa de ciclo de vida de sessões + prevenção corretiva de inflação de créditos e colisão/vazamento em checkpoints).

| Dimensão Q0 | Análise Forense Verificada contra o Código-Fonte |
|---|---|
| **Origem Upstream (Fonte Geradora)** | Ausência de diretriz normativa enxuta (`R-069`) conectando orçamento de turnos (`R-059`/`R-060`) à rotação proativa de sessão via checkpoint; chave v1 `checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>` em `.github/prompts/ctx-checkpoint.prompt.md` sem sufixo de unicidade nem regra explícita de redação de segredos/PII/paths locais; `argument-hint` de `ctx-resume.prompt.md` ('[<task-slug>]') sem resolução explícita por sufixo curto ou desambiguação `R-027`. |
| **Análise de Escape (Falha de Contenção)** | `tests/governance_audit/test_session_checkpoint_recovery_governance.py` valida watchdog (`timeout -k`, `isBackground`), JSON válido de `context-mode.json` e menção genérica a `checkpoint` em `ctx-resume`, mas não audita unicidade de chave v2, retrocompatibilidade v1, cláusulas de redação (segredos/PII/paths), listagem em `ctx-status` nem presença da regra `R-069`. |
| **Neutralização na Fonte** | Criação *Testing-First* do sensor Q3 `tests/governance_audit/test_session_lifecycle_governance.py` (`T-01`), formalização concisa de `R-069` sem duplicação e com teto explícito `<= 400 B` em `.github/copilot-instructions.md` fora do kernel `R-068` (`T-02`), consolidação do contrato na skill `.github/skills/context-mode/SKILL.md` (`T-03`), atualização coordenada dos 4 prompts (`T-04`, `T-05`) e adiamento explícito da mutação de hooks (`ex-T-06`) para follow-up fora do escopo. |

### 1.5 Exclusões Explícitas (Não-Escopo)
- ❌ **`tools/context_mode_session_manager/*`** (`__init__.py`, `session_lifecycle.py`): rejeitado por over-engineering (`F-10`).
- ❌ **`.github/agents/agent-router.agent.md`**: intocável para manter conformidade estrita com `R-054` (`F-07`).
- ❌ **`.github/agents/agent-root.agent.md`**: fora de escopo (governança raiz reside no kernel `R-068` sem inflar persona).
- ❌ **Prompt `/ctx-list` (`.github/prompts/ctx-list.prompt.md`)**: proibido criar comando redundante; a listagem de checkpoints ativos ocorre em `/ctx-status`.
- ❌ **Limiar de KB de histórico (`640 KB` / `800 KB`)**: proibido por inviabilidade técnica de medição fidedigna via hook local.
- ❌ **Contador de turnos em `.github/hooks/context-mode.json`, `.github/hooks/ctx-sequence-guard.sh`/`.ps1` e `ctx-sequence-reset.sh`/`.ps1` (ex-`T-06` → Follow-up Fora do Escopo)**: verificado fisicamente no disco que `context-mode.json` atua apenas como bootstrap de `cwd` delegando o contador/estado aos scripts `.sh`/`.ps1` (`.github/hooks/.state/`) e utiliza 4 entradas PowerShell `-EncodedCommand` Base64 UTF-16LE; movido para follow-up dedicado **fora do escopo** deste plano (opção `1b` de menor risco na Rodada 1), removendo `.github/hooks/context-mode.json` de `allowed_files`, de `T-07` e do rollback `git restore`.
- ❌ **Flag CLI `--check-prompts`** em `tools.plan_lineage_query`: inexistente na CLI real do repositório.
- ❌ **Reutilização do identificador `R-066`**: vedada historicamente; utilizar exclusivamente `R-069`.

---

## 2. Artefatos Afetados e `allowed_files` Verificados no Disco

Dos artefatos originalmente inventariados (**11 existentes + 1 a criar**), a exclusão de `.github/hooks/context-mode.json` para follow-up fora do escopo (opção `1b`) define os **11 caminhos** ativos em `allowed_files` (**10 existentes + 1 a criar** em `T-01`), todos auditados contra o estado físico do repositório:

| # | Caminho (`allowed_files`) | Estado no Disco | Papel no Plano |
|---|---|---|---|
| 1 | `tests/governance_audit/test_session_lifecycle_governance.py` | **A criar** (`exists=false`) | Sensor determinístico Q3 (*Testing-First* em `T-01`) validando `R-069`, prompts, skill, redação e exclusões arquiteturais. |
| 2 | `tests/governance_audit/test_root_instruction_file_budget.py` | Existente | Atualização do teto de continuidade normativa de `R-068` para `R-069` (mantendo exceção de `R-066`) e verificação de orçamento de linhas/bytes. |
| 3 | `tests/governance_audit/test_session_checkpoint_recovery_governance.py` | Existente | Suíte de regressão obrigatória de recuperação de sessão e integridade pré-existente de `context-mode.json` (somente execução de regressão, sem mutação de hooks). |
| 4 | `tests/governance_audit/test_root_agent_impersonation_governance.py` | Existente | Suíte de regressão obrigatória de anti-impersonação `R-062` em `CLAUDE.md` e `copilot-instructions.md` (somente verificação). |
| 5 | `CLAUDE.md` | Existente (145 linhas, 26785 B) | Registro conciso da regra normativa `R-069` no índice `R-001..R-069` com ponteiro para `R-059`/`R-060` e `context-mode/SKILL.md`. |
| 6 | `.github/copilot-instructions.md` | Existente (147 linhas, 19071 B) | Propagação enxuta de `R-069` **fora** da seção Kernel `R-068`, com **teto explícito de acréscimo `<= 400 B`** (folga atual de `486 B` para `COPILOT_BASELINE_BYTES + 2048 = 19557 B`; teto de bytes exclusivo deste arquivo) e `<= 250` linhas. |
| 7 | `.github/skills/context-mode/SKILL.md` | Existente | Fonte técnica do contrato de ciclo de vida de sessão, chave v2 retrocompatível com v1, redação obrigatória e rotação por checkpoint. |
| 8 | `.github/prompts/ctx-checkpoint.prompt.md` | Existente | Emissão de `source` v2 `checkpoint::<slug>::<YYYY-MM-DD-HHmm>::<short-id>` retrocompatível com v1 + redação de segredos, PII e paths locais. |
| 9 | `.github/prompts/ctx-resume.prompt.md` | Existente | Atualização de `argument-hint`, resolução por `slug` ou sufixo curto (v1/v2) e desambiguação via `ask_questions` (`R-027`). |
| 10 | `.github/prompts/ctx-status.prompt.md` | Existente | Listagem de checkpoints ativos (v1 e v2) na sessão/worktree sem criar `/ctx-list`. |
| 11 | `.github/prompts/implement.prompt.md` | Existente | Alinhamento da emissão de checkpoints de execução ao novo formato v2 com redação obrigatória. |

---

## 3. Plano de Correção e Execução em Lote (`Plan-Then-Batch`)

### 3.1 Especificação Normativa e Técnica Consolidada

1. **Regra Normativa `R-069` (Gestão de Ciclo de Vida de Sessão e Higiene de Checkpoint)**:
   - **Texto-alvo enxuto (1 bullet curto)** em `CLAUDE.md` (atualizando título da seção para `R-001..R-069`) e em `.github/copilot-instructions.md` (fora do bloco `## Raiz = Executor de Workflow (R-068)`):
     - Definir que sessões extensas devem rotacionar proativamente via `/ctx-checkpoint` + `/ctx-resume` ao aproximar ~20 turnos de ferramentas, usando identificador com sufixo curto de unicidade e redação obrigatória de segredos, PII e caminhos locais, remetendo diretamente a `R-059`/`R-060` e `[context-mode](.github/skills/context-mode/SKILL.md)` **sem duplicar** o texto de `R-059`/`R-060`.
   - **Invariantes Orçamentárias Verificadas e Teto Explícito de `R-069`**:
     - Em `.github/copilot-instructions.md` (atualmente `19071 B`, folga atual de `486 B` até `COPILOT_BASELINE_BYTES + 2048 = 19557 B`), o **acréscimo líquido de `R-069` fica limitado ao teto explícito de `<= 400 B` UTF-8**, mantendo o arquivo `<= 250` linhas e `<= 19557 B`. **O teto em bytes vale exclusivamente para `.github/copilot-instructions.md`**.
     - **Proibição de inserção no Kernel `R-068`**: `R-069` **não** pode ser colocada dentro da seção `## Raiz = Executor de Workflow (R-068)`, preservando o bloco do kernel `R-068` intacto e `<= 2048 B`.
     - Em `CLAUDE.md`, aplica-se exclusivamente o teto de linhas (`<= 250` linhas) e continuidade normativa `R-001..R-069` (sem `R-066`).

2. **Contrato de Checkpoint v2 Retrocompatível e Regra de Redação (`SKILL.md` + Prompts)**:
   - **Formato v2 de `source`**: `checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>`, onde `<short-id>` é um sufixo hexadecimal curto de 6 a 8 caracteres (`[a-f0-9]{6,8}`, gerado em Node.js sem invocar `python.exe`).
   - **Retrocompatibilidade v1**: Parsers/buscas em `/ctx-resume` e `/ctx-status` aceitam transparentemente registros legados v1 `checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>` (3 segmentos separados por `::`) e registros v2 (4 segmentos separados por `::`).
   - **Redação Obrigatória Pré-Indexação (`OWASP ASI06` / `R-043`-`R-044`)**: Antes de persistir qualquer payload via `ctx_index`, substituir:
     - Segredos, tokens, chaves de API, `Bearer`, senhas e connection strings por `[REDACTED_SECRET]`;
     - PII (e-mails, documentos pessoais, telefones identificáveis) por `[REDACTED_PII]`;
     - Caminhos locais absolutos de estação (`C:\Users\...`, `D:\workspace\...`, `/home/...`) e referências a `.github/instructions/local/**` por `<REPO_ROOT>` ou `[PROJETO-ALVO]`.
   - **Resolução e Desambiguação (`/ctx-resume` + `/ctx-status`)**:
     - `ctx-resume.prompt.md`: atualizar `argument-hint` para indicar `"<task-slug | short-id> (opcional)"`; resolver diretamente quando houver match único por `slug` exato ou `short-id`; quando houver múltiplos checkpoints candidatos para o mesmo `slug`/filtro, invocar `ask_questions` em conformidade com **`R-027`** (`header` `<= 25` chars, `allowFreeformInput: true`, 2–4 opções reais ordenadas do mais recente com 1ª opção `(Recomendado)` e `description` no formato `[Consequência prática + Trade-off]`).
     - `ctx-status.prompt.md`: adicionar seção/consulta de listagem dos checkpoints ativos (`checkpoint::*`), exibindo `slug`, timestamp, `short-id` (ou `v1-legacy`) e status resumido, dispensando `/ctx-list`.
     - `implement.prompt.md`: alinhar instruções de emissão de checkpoint de etapa para o formato v2 com sufixo curto e cláusula de redação.

3. **Follow-up Declarado Fora do Escopo — Contador de Turnos em Hooks (ex-`T-06` dispensada na Rodada 1, Opção `1b`)**:
   - **Verificação física no disco**: a inspeção de `.github/hooks/` comprovou que `.github/hooks/context-mode.json` atua apenas como bootstrap de resolução de `cwd` (`ROOT`) com 4 entradas PowerShell `-EncodedCommand` Base64 UTF-16LE, delegando toda a lógica de estado e contagem aos scripts `.github/hooks/ctx-sequence-guard.sh`/`.ps1` e `.github/hooks/ctx-sequence-reset.sh`/`.ps1` (estado em `.github/hooks/.state/`).
   - **Decisão de escopo (opção `1b`)**: por ser opcional e apresentar fragilidade de manutenção/paridade nos payloads Base64, o contador aproximado de ~20 turnos via hook fica **formalmente movido para um follow-up dedicado fora do escopo deste plano**, removendo `.github/hooks/context-mode.json` de `allowed_files`, removendo `T-06` e `-k "hook"` da execução/verificação e excluindo hooks do rollback `git restore`.
   - **Sintaxe CLI de sincronização verificada no código-fonte**: confirmado em `tools/governance_sync/__main__.py` (`L1-L12`), `tools/governance_sync/sync_docs_counts_and_mermaid.py` (`L432-L440`) e `tools/governance_sync/core.py` (`L82-L110`) que `create_sync_parser` / `parse_sync_options` expõem a flag canônica `--check` (modo fail-safe padrão), validando o comando `python -m tools.governance_sync --check` em todos os gates.

---

### 3.2 Decomposição em Micro-Tarefas Atômicas (`T-01..T-05` e `T-07` — Testing-First; `T-06` movida para Follow-up Fora do Escopo)

#### `T-01` — Criar sensor determinístico Q3 `test_session_lifecycle_governance.py` (Testing-First / Red Phase)
- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `[]`
- **`target_files`**:
  - `tests/governance_audit/test_session_lifecycle_governance.py` *(a criar)*
- **`verification_command`**: `python -m pytest tests/governance_audit/test_session_lifecycle_governance.py --collect-only`
- **`done_criteria`**: Arquivo criado e coletável pelo `pytest` sem erros de sintaxe, contendo testes determinísticos para: (a) presença de `R-069` em `CLAUDE.md` e `.github/copilot-instructions.md` (**fora** da seção Kernel `## Raiz = Executor de Workflow (R-068)` e respeitando o acréscimo `<= 400 B` exclusivo de `.github/copilot-instructions.md`), com ponteiro para `R-059`/`R-060`, sem reusar `R-066` e sem duplicar `<execution_protocol>`; (b) documentação em `.github/skills/context-mode/SKILL.md` e inexistência de `.github/skills/context-mode-patterns`; (c) formato v2 com sufixo curto, retrocompatibilidade com v1 `checkpoint::<slug>::<YYYY-MM-DD-HHmm>` e cláusula de redação (segredos, PII, caminhos locais) em `ctx-checkpoint.prompt.md` e `implement.prompt.md`; (d) `argument-hint` atualizado, resolução por `slug`/sufixo e desambiguação `ask_questions` (`R-027`) em `ctx-resume.prompt.md`; (e) listagem de checkpoints ativos em `ctx-status.prompt.md` e inexistência de `.github/prompts/ctx-list.prompt.md` e `tools/context_mode_session_manager`. **Não inclui testes de contador de hook (`-k "hook"`)**, pois `T-06` foi movida para follow-up fora do escopo (opção `1b`).

#### `T-02` — Formalizar regra normativa curta `R-069` e atualizar sensor de continuidade de `CLAUDE.md`
- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `["T-01"]`
- **`target_files`**:
  - `CLAUDE.md`
  - `.github/copilot-instructions.md`
  - `tests/governance_audit/test_root_instruction_file_budget.py`
- **`verification_command`**: `python -m pytest tests/governance_audit/test_root_instruction_file_budget.py tests/governance_audit/test_root_agent_impersonation_governance.py`
- **`done_criteria`**: `R-069` declarada de forma concisa em `CLAUDE.md` (`R-001..R-069`, sem `R-066`, teto `<= 250` linhas) e em `.github/copilot-instructions.md` **fora** da seção do kernel `R-068`, apontando para `R-059`/`R-060` sem duplicar seu texto e respeitando o **teto explícito de acréscimo `<= 400 B`** (exclusivo de `.github/copilot-instructions.md`, dentro da folga atual de `486 B` para `COPILOT_BASELINE_BYTES + 2048 = 19557 B`, com seção Kernel `R-068` intacta `<= 2048 B`); `test_claude_md_normative_rules_continuity` atualizado para `max == 69` / `range(1, 70)` exceto `66`.

#### `T-03` — Atualizar `.github/skills/context-mode/SKILL.md` com ciclo de vida de sessão, formato v2/v1 e redação
- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `["T-02"]`
- **`target_files`**:
  - `.github/skills/context-mode/SKILL.md`
- **`verification_command`**: `python -m pytest tests/governance_audit/test_session_lifecycle_governance.py -k "skill or r069"`
- **`done_criteria`**: Skill documenta rotação recomendada em ~20 turnos, chave `checkpoint::<slug>::<YYYY-MM-DD-HHmm>::<short-id>` retrocompatível com v1 e tabela/regras de redação obrigatória de segredos, PII e caminhos locais antes de `ctx_index`.

#### `T-04` — Atualizar `ctx-checkpoint.prompt.md` e `implement.prompt.md` (emissão v2 + redação)
- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `["T-03"]`
- **`target_files`**:
  - `.github/prompts/ctx-checkpoint.prompt.md`
  - `.github/prompts/implement.prompt.md`
- **`verification_command`**: `python -m pytest tests/governance_audit/test_session_lifecycle_governance.py -k "checkpoint or implement or redaction"`
- **`done_criteria`**: `ctx-checkpoint.prompt.md` e `implement.prompt.md` emitem checkpoints no formato v2 com sufixo curto de unicidade (mantendo compatibilidade documental com v1) e aplicam sanitização explícita de segredos, PII e caminhos locais antes de `ctx_index`.

#### `T-05` — Atualizar `ctx-resume.prompt.md` e `ctx-status.prompt.md` (resolução, `R-027` e listagem ativa)
- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `["T-04"]`
- **`target_files`**:
  - `.github/prompts/ctx-resume.prompt.md`
  - `.github/prompts/ctx-status.prompt.md`
- **`verification_command`**: `python -m pytest tests/governance_audit/test_session_lifecycle_governance.py tests/governance_audit/test_session_checkpoint_recovery_governance.py`
- **`done_criteria`**: `ctx-resume.prompt.md` possui `argument-hint` atualizado, resolve checkpoints v1 e v2 por `slug` ou sufixo curto e aciona `ask_questions` (`R-027`) quando ambíguo; `ctx-status.prompt.md` lista checkpoints ativos sem criação de `/ctx-list`; `test_session_checkpoint_recovery_governance.py` segue 100% verde.

> **Nota de Escopo (`ex-T-06` removida — Opção `1b`)**: A antiga micro-tarefa opcional `T-06` (contador aproximado de turnos em hooks) foi removida deste plano e transferida para **follow-up fora do escopo** após verificação no disco de que o estado/contador reside em `.github/hooks/ctx-sequence-guard.sh`/`.ps1` e `ctx-sequence-reset.sh`/`.ps1` (delegados por `.github/hooks/context-mode.json` via 4 payloads `-EncodedCommand` Base64). Consequentemente, a dependência `"T-06"` e a execução `-k "hook"` foram removidas abaixo, não havendo criação de testes de hook em `T-01` (os testes pré-existentes de integridade em `test_session_checkpoint_recovery_governance.py` seguem executando normalmente com `EXIT 0`).

#### `T-07` — Gate Final de Verificação, Regressão Obrigatória e Sincronização de Governança
- **`owner_agent`**: `@governance-maintainer`
- **`depends_on`**: `["T-02", "T-05"]`
- **`target_files`**:
  - `tests/governance_audit/test_session_lifecycle_governance.py`
- **`verification_command`**: `python -m pytest tests/governance_audit/test_session_lifecycle_governance.py tests/governance_audit/test_session_checkpoint_recovery_governance.py tests/governance_audit/test_root_instruction_file_budget.py tests/governance_audit/test_root_agent_impersonation_governance.py && python -m pytest tests/governance_audit/ -k "session or impersonation" && python -m tools.governance_sync --check`
- **`done_criteria`**: Sem dependência de `T-06` e sem filtro `-k "hook"` (dispensados pela opção `1b`), 100% dos testes nos 4 arquivos de auditoria (`test_session_lifecycle_governance.py`, `test_session_checkpoint_recovery_governance.py`, `test_root_instruction_file_budget.py` e `test_root_agent_impersonation_governance.py`), na suíte `pytest tests/governance_audit/ -k "session or impersonation"` e no comando verificado `python -m tools.governance_sync --check` (`tools/governance_sync/core.py:82-110`) retornando `EXIT 0`.

### 3.3 Checklist de Progresso de Execução (`progress`)

- [x] `T-01` — Criar sensor determinístico Q3 `test_session_lifecycle_governance.py` (Testing-First)
- [x] `T-02` — Formalizar regra normativa curta `R-069` e atualizar sensor de continuidade de `CLAUDE.md`
- [x] `T-03` — Atualizar `.github/skills/context-mode/SKILL.md` com ciclo de vida de sessão, formato v2/v1 e redação
- [x] `T-04` — Atualizar `ctx-checkpoint.prompt.md` e `implement.prompt.md` (emissão v2 + redação)
- [x] `T-05` — Atualizar `ctx-resume.prompt.md` e `ctx-status.prompt.md` (resolução, `R-027` e listagem ativa)
- [ ] `T-06` — Ignorada / movida para follow-up fora do escopo (opção `1b`)
- [x] `T-07` — Gate Final de Verificação, Regressão Obrigatória e Sincronização de Governança

---

## 4. Alternativas Rejeitadas (`R-064`)

| Alternativa Avaliada | Motivo Técnico e de Governança da Rejeição |
|---|---|
| **1. Criar pacote Python `tools/context_mode_session_manager/*` (`F-10`)** | Over-engineering: prompts e hooks em tempo de sessão não podem invocar `python.exe` repetidamente sem sofrer latência/bloqueio AMSI no Windows (`R-059`), tornando um pacote Python dedicado redundante frente ao contrato declarativo em `context-mode/SKILL.md` auditado por `pytest` Q3. |
| **2. Criar novo comando slash `/ctx-list` (`F-11`)** | Proliferação desnecessária de prompts utilitários: `/ctx-status` já consolida o diagnóstico de estado do `context-mode` e absorve naturalmente a listagem de checkpoints ativos. |
| **3. Medir limiar de histórico em KB (`640 KB` / `800 KB`) via hook (`F-13`)** | Inviável tecnicamente: hooks locais `PostToolUse` não têm acesso ao tamanho real do buffer de tokens/mensagens mantido internamente pelo host do IDE/LLM. |
| **4. Modificar `agent-router.agent.md` ou `agent-root.agent.md` (`F-07`, `F-08`)** | Viola a Baseline `R-054` (`@agent-router` nunca usa `context-mode`) e infla desnecessariamente a persona raiz fora do kernel enxuto `R-068`. |
| **5. Reutilizar `R-066` ou duplicar o texto de `R-059`/`R-060` em `CLAUDE.md` (`F-05`, `F-06`)** | `R-066` foi descontinuado e é explicitamente excluído em `test_root_instruction_file_budget.py`; duplicar `R-059`/`R-060` violaria DRY e consumiria o orçamento estrito de linhas/bytes dos arquivos-raiz. |
| **6. Rollback amplo com reescrita de árvore de diretório em `.github/` (`F-16`)** | Destrutivo em worktrees compartilhadas ou com alterações ortogonais; substituído por `git restore` escopado exatamente aos arquivos tocados pelo plano. |
| **7. Alterar `.github/hooks/context-mode.json` e scripts `.github/hooks/ctx-sequence-guard.sh`/`.ps1` + `ctx-sequence-reset.*` neste plano (`ex-T-06`, Rodada 1)** | Adiada para follow-up dedicado fora do escopo (opção `1b` de menor risco): `context-mode.json` apenas delega aos scripts `.sh`/`.ps1` e utiliza 4 entradas PowerShell `-EncodedCommand` Base64 UTF-16LE frágeis, sendo opcional frente à diretriz normativa `R-069` e aos prompts. |

---

## 5. Reúso Sistêmico e Sensores (`R-055`: `Q0`..`Q3`)

- **`Q0` (Análise de Causa Raiz Upstream)**: Documentada na Seção 1.4 — neutraliza a falta de unicidade/redação na emissão de checkpoints, a falta de desambiguação estruturada na retomada e a ausência de diretriz concisa (`R-069`) conectando orçamento de turnos à rotação de sessão.
- **`Q1` (Verificação de Reúso Antes de Criar)**: Reaproveita integralmente o servidor MCP `context-mode` existente (`ctx_index`, `ctx_search`), os prompts `/ctx-checkpoint`, `/ctx-resume`, `/ctx-status` e `/implement` (sem criar `/ctx-list` nem pacotes Python em `tools/`), o caminho real `.github/skills/context-mode/SKILL.md` e a CLI existente `python -m tools.governance_sync --check` (`tools/governance_sync/__main__.py` + `core.py`), mantendo os hooks `.github/hooks/*` intocados.
- **`Q2` (Generalização Transversal)**: A regra `R-069`, o formato v2 retrocompatível com v1 e a sanitização de segredos/PII/paths locais protegem todos os 10 workflows canônicos do catálogo (`WORKFLOW-FEATURE-DEVELOPMENT`, `WORKFLOW-BUG-FIX`, `WORKFLOW-GOVERNANCE-MAINTENANCE`, etc.) e qualquer retomada multi-chat na mesma branch.
- **`Q3` (Sensores Automáticos de Governança)**:
  - **Novo sensor**: `tests/governance_audit/test_session_lifecycle_governance.py` (valida `R-069` e seu teto de bytes em `.github/copilot-instructions.md` fora do kernel `R-068`, prompts, skill, redação e exclusões arquiteturais, sem testes de contador de hook).
  - **Sensores de regressão e orçamento**: `tests/governance_audit/test_session_checkpoint_recovery_governance.py`, `tests/governance_audit/test_root_agent_impersonation_governance.py` e `tests/governance_audit/test_root_instruction_file_budget.py`.

---

## 6. Plano de Rollback Escopado (`F-16`) e Critérios de Pronto (DoD)

### 6.1 Procedimento de Rollback Seguro (Lista Exata de Arquivos)
Caso qualquer verificação pós-mutação falhe de forma irrecuperável, reverter **exclusivamente** os arquivos tocados pelo plano (sem afetar outros artefatos em `.github/`):

```bash
git restore -- \
  CLAUDE.md \
  .github/copilot-instructions.md \
  .github/skills/context-mode/SKILL.md \
  .github/prompts/ctx-checkpoint.prompt.md \
  .github/prompts/ctx-resume.prompt.md \
  .github/prompts/ctx-status.prompt.md \
  .github/prompts/implement.prompt.md \
  tests/governance_audit/test_root_instruction_file_budget.py

rm -f tests/governance_audit/test_session_lifecycle_governance.py

python -m tools.governance_sync --check
python -m pytest tests/governance_audit/test_session_checkpoint_recovery_governance.py tests/governance_audit/test_root_instruction_file_budget.py tests/governance_audit/test_root_agent_impersonation_governance.py
python -m pytest tests/governance_audit/ -k "session or impersonation"
```

### 6.2 Critérios de Pronto (Definition of Done)
1. `tests/governance_audit/test_session_lifecycle_governance.py` implementado antes das mutações (*Testing-First*) e passando 100% ao final.
2. `R-069` presente em `CLAUDE.md` (`<= 250` linhas) e em `.github/copilot-instructions.md` **fora da seção do kernel `## Raiz = Executor de Workflow (R-068)`**, curta, com ponteiro para `R-059`/`R-060`, sem reutilizar `R-066`, respeitando o **teto explícito de acréscimo `<= 400 B` UTF-8** (folga atual de `486 B` até `COPILOT_BASELINE_BYTES + 2048 = 19557 B`; **o teto de bytes vale exclusivamente para `.github/copilot-instructions.md`**) e mantendo a seção Kernel `R-068` intacta (`<= 2048 B`), validado por `test_root_instruction_file_budget.py`.
3. Prompts `ctx-checkpoint`, `ctx-resume`, `ctx-status` e `implement` + skill `context-mode/SKILL.md` sincronizados com sufixo curto v2, retrocompatibilidade v1, desambiguação `ask_questions` (`R-027`) e redação de segredos, PII e caminhos locais.
4. Exclusões explícitas preservadas (inexistência de `tools/context_mode_session_manager/`, `ctx-list.prompt.md`, `context-mode-patterns/` e zero diff em `agent-router.agent.md`, `agent-root.agent.md` e `.github/hooks/*`, com `ex-T-06` movida para follow-up fora do escopo).
5. Verificações canônicas retornando `EXIT 0` (sem dependência de `T-06` e sem `-k "hook"`):
   - `python -m pytest tests/governance_audit/test_session_lifecycle_governance.py tests/governance_audit/test_session_checkpoint_recovery_governance.py tests/governance_audit/test_root_instruction_file_budget.py tests/governance_audit/test_root_agent_impersonation_governance.py`
   - `python -m pytest tests/governance_audit/ -k "session or impersonation"`
   - `python -m tools.governance_sync --check` (sintaxe confirmada em `tools/governance_sync/__main__.py` e `tools/governance_sync/core.py:82-110`)

---

## 7. Parecer do Revisor Cético Pré-HITL (`R-064`)

- **Status Atual do Plano**: `DRAFT` (`approved: false` — apto para o Gate de Aprovação Humana / HITL; não aprovado automaticamente)
- **Reviewer**: `@plan-critic`
- **Veredito Final (Rodada 2)**: `PASS_WITH_NITS` (`review_verdict: "PASS_WITH_NITS"`, `review_rounds: 2`)
- **Validação Estrutural Tier 1**: `PASS` (`review_tier1: "PASS"`)
- **Lacunas de Rubrica (`critic_rubric_gaps`)**: `[]`
- **Resumo Estruturado (`critic_findings_summary`)**: `{ rounds: 2, blockers: 0, majors: 0, minors: 0, nits: 2, last_verdict: "PASS_WITH_NITS", author_ref: "@docs-engineer" }`

### 7.1 Verificação dos Achados da Rodada 1 (`Findings 1–5` — Resolvidos)

| # | Severidade Original | Achado da Rodada 1 | Status na Rodada 2 | Evidência Verificada |
|---|---|---|---|---|
| **1** | **HIGH (Major)** | `T-06` (hook): contador e estado residem em `.github/hooks/ctx-sequence-guard.sh`/`.ps1` e `ctx-sequence-reset.*`, delegados por `context-mode.json` via Base64. | **RESOLVIDO** | Opção **(b)** aplicada integralmente: `ex-T-06` movida para follow-up fora do escopo (§1.5, §3.1, §4), removendo `.github/hooks/context-mode.json` de `allowed_files`, de `T-07` e do rollback `git restore` (§6.1). |
| **2** | **MEDIUM (Minor)** | Fixar teto explícito `<= 400 B` para `R-069` em `.github/copilot-instructions.md` (folga `486 B`), exclusivo desse arquivo, fora da seção Kernel `R-068`, e registrar no DoD. | **RESOLVIDO** | Teto `<= 400 B` UTF-8 e vedação de inserção na seção Kernel `R-068` registrados em §2, §3.1, `T-01`, `T-02` e DoD (§6.2). |
| **3** | **MEDIUM (Minor)** | Definir comportamento de `T-07` e `-k "hook"` após dispensa de `T-06`. | **RESOLVIDO** | Dependência `"T-06"` e filtro `-k "hook"` removidos de `T-07` (`depends_on: ["T-02", "T-05"]`), mantendo a suíte pré-existente `test_session_checkpoint_recovery_governance.py` com `EXIT 0`. |
| **4** | **LOW (Nit)** | §2: registrar explicitamente `"11 existentes + 1 a criar"`. | **RESOLVIDO** | §2 reconcilia explicitamente a contagem original (`"11 existentes + 1 a criar"`) com os `11` caminhos ativos pós-opção `1b` (`10 existentes + 1 a criar` em `T-01`). |
| **5** | **UNKNOWN** | Confirmar sintaxe real do modo check em `tools/governance_sync` e alinhar `verification_command`. | **RESOLVIDO** | Flag `--check` confirmada em `tools/governance_sync` (`__main__.py`, `core.py`) e padronizada em todos os `verification_command`. |

### 7.2 Nits Residuais da Rodada 2 (`2 Nits` — Saneados na Persistência da Etapa 3)

| # | Severidade | Nit Apontado na Rodada 2 (`@plan-critic`) | Tratamento na Persistência (Etapa 3) |
|---|---|---|---|
| **Nit 1** | **LOW (Nit)** | Em §2, trocar `"JSON do hook"` por `"exclusões arquiteturais"` no resumo do sensor Q3 (`test_session_lifecycle_governance.py`). | **APLICADO** — Resumo do item 1 em §2 atualizado para `validando R-069, prompts, skill, redação e exclusões arquiteturais.` |
| **Nit 2** | **LOW (Nit)** | Sobrescrever §7 com o parecer final da Rodada 2 (`PASS_WITH_NITS`, findings `1–5` resolvidos, `2` nits) mantendo §8 pós-execução em `PENDING`. | **APLICADO** — §7 consolidada com o veredito final da Rodada 2 e §8 preservada integralmente em `PENDING`. |

---

## 8. Parecer de Conformidade Pós-Execução (`R-064` / § 10.9)

- **Status do Plano**: `COMPLETED` (`approved: true`)
- **Post-Exec Reviewer (`post_exec_reviewer`)**: `@agent-auditor`
- **Post-Exec Review Verdict (`post_exec_review_verdict`)**: `PASS_WITH_NITS`
- **Post-Exec Reviewed At (`post_exec_reviewed_at`)**: `2026-11-28`
- **Workflow Trace ID (`workflow_trace_id`)**: `wf-governance-session-lifecycle-cos-20261128`
- **Auditoria em 3 Níveis (`plan-conformance-patterns`)**:
  - **N1 (Escopo Territorial `allowed_files` e Frontmatter `R-064`)**: `PASS` — mutações do plano contidas estritamente em `allowed_files` e frontmatter `R-064` / Schema v2 validado com transição para `status: "COMPLETED"` (`approved: true`).
  - **N2 (Completude 1:1 de Micro-Tarefas e Sensores)**: `PASS` — micro-tarefas previstas e cobertura de sensores de governança entregues integralmente.
  - **N3 (Aderência Semântica, Paridade de Sincronização e Regressão)**: `PASS` — invariantes operacionais, sincronismo de governança e regressão automatizada sem desvios.
- **Evidências de Validação Automatizada (Tier 1)**:
  - `pytest -k "session or impersonation"` = **20 passed**
  - `governance_sync --check` = **drift 0**
- **Registro de Nits (`PASS_WITH_NITS`)**:
  - **N-01 (Arquivos Untracked Alheios Fora do Commit)**: manter fora do staging/commit os artefatos untracked alheios a este plano: `codegraph-export.bat`, `repomix-export.bat`, `repomix*.json`, `sem_mensagem_commit.patch`, `docs/guides/vscode-agents-git-bash.md` e o plano `docs/plans/governance/20261129-100000-governance-maintenance-separacao-planejar-materializar-preflight.md`.
  - **N-02 (Diff Pré-Existente Alheio ao Plano)**: diff pré-existente em `.github/agents/agent-root.agent.md`, alheio ao escopo deste plano, deve ser tratado à parte.
