# Template de Plano — `implementation` (Gate 2)

> Referência detalhada (lazy) — carregada via `references/`.

## Frontmatter YAML Comum R-064 (obrigatório)

```yaml
---
status: DRAFT
approved: false
author: "@arch-advisor"
plan_type: "implementation"
tier: "<light ou full definido pelo autor>"
plan_ref: "docs/plans/implementation/<arquivo-deste-plano>.md"
rollback_plan: "<estratégia definida pelo autor>"
created_at: "AAAA-MM-DD"
related-planning-doc: "docs/plans/architecture/<arquivo>.md | N/A"
review_verdict: PENDING
review_rounds: 0
reviewer: null
review_tier1: PENDING
session_id: "sess-20261115-exemplo"
workflow_id: "WORKFLOW-FEATURE-DEVELOPMENT"
workflow_trace_id: "wf-trace-20261115-000001"
parent_plan_ref: "docs/plans/architecture/<AAAAMMDD-HHMMSS>-<slug>.md | N/A — plano raiz"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: "@<specialist-agent>"
allowed_files:
  - "caminho/ou/glob/**"
---
```

O materializador preenche os valores da sessão e do plano. Os vereditos `PASS`, `PASS_WITH_NITS`, `NEEDS_REVISION` e `ESCALATED_HITL` são gravados após parecer efetivo.

## Destino e Papel Read-Only (R-064)

- **Subpasta canônica de destino**: `docs/plans/implementation/<AAAAMMDD-HHMMSS>-<identificador>.md`.
- O agent planejador/advisor permanece **100% Read-Only**: emite o plano estruturado segundo este template; a **materialização física `.md`** ocorre no step de persistência do workflow, executado por `@docs-engineer` (ou `@governance-maintainer` em plano de governança). O planejador NUNCA escreve o arquivo diretamente nem terceiriza edição manual ao usuário (R-057).
- O plano nasce com `status: DRAFT` e `approved: false`; somente após aprovação humana (Gate R-064) passa a `APPROVED`/`true`.

## Destinos

- Gate 2: `docs/plans/implementation/`.
- Modo arquitetural/migração: `docs/plans/architecture/` (`plan_type: architecture`).

## Estrutura do Corpo

1. Resumo e escopo/não-escopo
2. Checklist GFM de passos executáveis (obrigatório em implementação)
3. `allowed_files` e blast radius
4. Estratégia e ordem de testes por módulo, conforme o workflow aprovado
5. Rollback (`tier`: full | light | governance; `rollback_plan`)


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

- [ ] Frontmatter R-064 completo.
- [ ] Passos mapeados em `allowed_files`.
- [ ] Micro-tarefas `T-01`–`T-NN` (2–5 min) com `target_files` contidos em `allowed_files` e `verification_command` binário.
- [ ] Handoff de materialização para `@docs-engineer` declarado.

