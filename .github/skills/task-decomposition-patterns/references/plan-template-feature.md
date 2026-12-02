# Template de Plano — `feature` e `architecture`

> Referência detalhada (lazy) — carregada via `references/`.

## Frontmatter YAML Comum R-064 (obrigatório)

```yaml
---
status: DRAFT
approved: false
author: "@arch-advisor (modo feature_planning) | @arch-advisor (modo solution)"
plan_type: "feature | architecture"
created_at: "AAAA-MM-DD"
related-planning-doc: "docs/plans/requirements/<AAAAMMDD-HHMMSS>-<modulo>.md | N/A"
review_verdict: PENDING
review_rounds: 0
reviewer: null
review_tier1: PENDING
session_id: "sess-20261115-exemplo"
workflow_id: "WORKFLOW-FEATURE-DEVELOPMENT"
workflow_trace_id: "wf-trace-20261115-000001"
parent_plan_ref: "docs/plans/requirements/<AAAAMMDD-HHMMSS>-<modulo>.md | N/A — plano raiz"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: "@arch-advisor (modo feature_planning)"
allowed_files:
  - "caminho/ou/glob/**"
---
```

O materializador preenche os valores da sessão e do plano. Os vereditos `PASS`, `PASS_WITH_NITS`, `NEEDS_REVISION` e `ESCALATED_HITL` são gravados após parecer efetivo.

## Destino e Papel Read-Only (R-064)

- **Subpasta canônica de destino**: `docs/plans/feature | architecture/<AAAAMMDD-HHMMSS>-<identificador>.md`.
- O agent planejador/advisor permanece **100% Read-Only**: emite o plano estruturado segundo este template; a **materialização física `.md`** ocorre no step de persistência do workflow, executado por `@docs-engineer` (ou `@governance-maintainer` em plano de governança). O planejador NUNCA escreve o arquivo diretamente nem terceiriza edição manual ao usuário (R-057).
- O plano nasce com `status: DRAFT` e `approved: false`; somente após aprovação humana (Gate R-064) passa a `APPROVED`/`true`.

## Destinos

| `plan_type` | Destino | Autor |
|---|---|---|
| `feature` | `docs/plans/feature/` | `@arch-advisor` (modo `feature_planning`) |
| `architecture` | `docs/plans/architecture/` | `@arch-advisor` (modo `solution`), `<stack>-arch-advisor` |

## Estrutura do Corpo

1. Contexto/Problema
2. Opções consideradas
3. Decisão
4. **Alternativas Rejeitadas** (obrigatória)
5. Modelagem de Ameaças & Requisitos de Segurança (Shift-Left)
6. Subtasks (DAG com [P]/[S], tracer-bullet, blocking edges — ver SKILL.md §3.1/§5)
7. Convergência e Definition of Done
8. Reversibility Tier (T1/T2/T3) e Rollback


## Parecer do Revisor Cético Pré-HITL (R-064)

- **Tier 1 (Determinístico)**: `PASS | FAIL`
- **Tier 2 (`@plan-critic`)**: `PASS | PASS_WITH_NITS | ESCALATED_HITL` (`review_rounds: 1..3`, Noise Budget ≤ 5 findings `BLOCKER`/`HIGH`)
- **Findings e Resoluções**: (resumo objetivo ou `Nenhum finding BLOCKER/HIGH`).

## Checklist

- [ ] Frontmatter R-064 completo e `plan_type` correto.
- [ ] `allowed_files` cobre todos os arquivos das subtasks.
- [ ] Handoff de materialização para `@docs-engineer` declarado.

