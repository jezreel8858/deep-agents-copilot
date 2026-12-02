# Template de Plano — `refactor`

> Referência detalhada (lazy) — carregada via `references/`.

## Frontmatter YAML Comum R-064 (obrigatório)

```yaml
---
status: DRAFT
approved: false
author: "@arch-advisor (modo refactoring_planning)"
plan_type: "refactor"
created_at: "AAAA-MM-DD"
related-planning-doc: "docs/plans/architecture/<arquivo>.md | N/A"
review_verdict: PENDING
review_rounds: 0
reviewer: null
review_tier1: PENDING
session_id: "sess-20261115-exemplo"
workflow_id: "WORKFLOW-REFACTORING"
workflow_trace_id: "wf-trace-20261115-000001"
parent_plan_ref: "N/A — plano raiz"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: "@arch-advisor (modo refactoring_planning)"
allowed_files:
  - "caminho/ou/glob/**"
---
```

O materializador preenche os valores da sessão e do plano. Os vereditos `PASS`, `PASS_WITH_NITS`, `NEEDS_REVISION` e `ESCALATED_HITL` são gravados após parecer efetivo.

## Destino e Papel Read-Only (R-064)

- **Subpasta canônica de destino**: `docs/plans/refactor/<AAAAMMDD-HHMMSS>-<identificador>.md`.
- O agent planejador/advisor permanece **100% Read-Only**: emite o plano estruturado segundo este template; a **materialização física `.md`** ocorre no step de persistência do workflow, executado por `@docs-engineer` (ou `@governance-maintainer` em plano de governança). O planejador NUNCA escreve o arquivo diretamente nem terceiriza edição manual ao usuário (R-057).
- O plano nasce com `status: DRAFT` e `approved: false`; somente após aprovação humana (Gate R-064) passa a `APPROVED`/`true`.

## Estrutura do Corpo

1. Contexto e motivação (hotspots, acoplamento)
2. Estratégia (Mikado / Branch by Abstraction / Strangler Fig)
3. Safety Net (testes de caracterização)
4. DAG de tarefas atômicas (dependências e paralelismo)
5. **Alternativas Rejeitadas**
6. Matriz de Rollback multicamada e Reversibility Tier
7. Definition of Done


## Matriz de Micro-Tarefas Atômicas (`T-01` a `T-NN`)

Cada passo executável DEVE ser decomposto em micro-tarefas atômicas (`T-01` a `T-NN`, janela de **2–5 min** por micro-tarefa):

### `T-01` — <Título objetivo da micro-tarefa> (2–5 min)
- **`owner_agent`**: `@<executor-canônico>`
- **`depends_on`**: `[]`
- **`target_files`** (estritamente contidos em `allowed_files`):
  - `caminho/do/arquivo.ext`
- **`action`**: <Descrição cirúrgica e determinística da alteração>.
- **`verification_command`** (binário — falha antes e retorna `EXIT 0` depois):
```bash
<comando determinístico de verificação>
```
- **`done_criteria`**: <Critério objetivo de conclusão observável>.

## Parecer do Revisor Cético Pré-HITL (R-064)

- **Tier 1 (Determinístico)**: `PASS | FAIL`
- **Tier 2 (`@plan-critic`)**: `PASS | PASS_WITH_NITS | ESCALATED_HITL` (`review_rounds: 1..3`, Noise Budget ≤ 5 findings `BLOCKER`/`HIGH`)
- **Findings e Resoluções**: (resumo objetivo ou `Nenhum finding BLOCKER/HIGH`).

## Checklist

- [ ] Frontmatter R-064 completo (`plan_type: refactor`).
- [ ] `allowed_files` reflete o blast radius do DAG.
- [ ] Micro-tarefas `T-01`–`T-NN` (2–5 min) com `target_files` contidos em `allowed_files` e `verification_command` binário.
- [ ] Handoff de materialização para `@docs-engineer` declarado.

