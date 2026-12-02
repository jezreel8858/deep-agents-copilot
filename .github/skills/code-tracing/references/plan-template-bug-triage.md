# Template de Plano — `bug-triage`

> Referência detalhada (lazy) — carregada via `references/`.

## Frontmatter YAML Comum R-064 (obrigatório)

```yaml
---
status: DRAFT
approved: false
author: "@debugger (modo triage)"
plan_type: "bug-triage"
created_at: "AAAA-MM-DD"
related-planning-doc: "N/A"
review_verdict: PENDING
review_rounds: 0
reviewer: null
review_tier1: PENDING
session_id: "sess-20261115-exemplo"
workflow_id: "WORKFLOW-BUG-FIX"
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
  author_ref: "@code-tracer"
allowed_files:
  - "caminho/ou/glob/**"
---
```

O materializador preenche os valores da sessão e do plano. Os vereditos `PASS`, `PASS_WITH_NITS`, `NEEDS_REVISION` e `ESCALATED_HITL` são gravados após parecer efetivo.

## Destino e Papel Read-Only (R-064)

- **Subpasta canônica de destino**: `docs/plans/bug-triage/<AAAAMMDD-HHMMSS>-<identificador>.md`.
- O agent planejador/advisor permanece **100% Read-Only**: emite o plano estruturado segundo este template; a **materialização física `.md`** ocorre no step de persistência do workflow, executado por `@docs-engineer` (ou `@governance-maintainer` em plano de governança). O planejador NUNCA escreve o arquivo diretamente nem terceiriza edição manual ao usuário (R-057).
- O plano nasce com `status: DRAFT` e `approved: false`; somente após aprovação humana (Gate R-064) passa a `APPROVED`/`true`.

## Estrutura do Corpo

1. Sintoma normalizado e reprodução (Feedback Loop First)
2. Evidências de Rastreio (call chain, arquivo:linha)
3. Hipótese(s) com classificação de confiança
4. Causa raiz provável e correção proposta
5. **Alternativas Rejeitadas**
6. Plano de teste de regressão


## Parecer do Revisor Cético Pré-HITL (R-064)

- **Tier 1 (Determinístico)**: `PASS | FAIL`
- **Tier 2 (`@plan-critic`)**: `PASS | PASS_WITH_NITS | ESCALATED_HITL` (`review_rounds: 1..3`, Noise Budget ≤ 5 findings `BLOCKER`/`HIGH`)
- **Findings e Resoluções**: (resumo objetivo ou `Nenhum finding BLOCKER/HIGH`).

## Checklist

- [ ] Frontmatter R-064 completo (`plan_type: bug-triage`).
- [ ] Segredos redigidos nas evidências.
- [ ] Handoff de materialização para `@docs-engineer` declarado.

