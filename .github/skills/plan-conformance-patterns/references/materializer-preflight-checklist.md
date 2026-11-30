# Checklist Pré-Voo do Materializador (P1–P12)

Referência **Nível 3** validada via Node.js por `@docs-engineer` antes de gravar em `docs/plans/<tipo>/`. `[F]` = forma (corrige); `[C]` = conteúdo (devolve via `plano_revisao_conteudo`).

- **P1:** [F] `implementation`: exigir `tier`, `plan_ref`, `rollback_plan` já definidos | [C] valor a decidir (M2).
- **P2:** [F] `plan_ref` autorreferencial: apontar ao pai ou omitir (`plan-frontmatter-r064.md`) | [C] plano pai correto (M4).
- **P3:** [F] bloquear placeholders (`TODO`, `TBD`, reticências isoladas), incl. `rollback_plan` | [C] texto substituto (M8).
- **P4:** [F] `created_at >= 2026-11-15`: 6 chaves v2, `reviewer != author`, `author_ref == author` (Node) | [C] `parent_plan_ref` (M4).
- **P5:** [F] `allowed_files`: validar existência/criação, vedar condicionais e alinhar contagem | [C] alvo sem tarefa (M6).
- **P6:** [F] regex `^\d{8}-\d{6}-[a-z0-9-]+\.md$`, `plan_type == subpasta` e seções do template | [C] slug/título (M1).
- **P7:** [F] IDs `T-NN`, `target_files` ⊆ `allowed_files` e `verification_command` não interativo | [C] atomicidade 2–5 min (M7).
- **P8:** [F] alinhar números entre frontmatter, lista e prosa sem ajuste sobre parecer pendente | [C] escopo/números (M10).
- **P9:** [F] vedar `.github/instructions/local/**`, `*.local.*`, slug local (exceto `<path_externo>/docs/**`); Prosa↔Mermaid | [C] fluxo (M9).
- **P10:** [F] presença de Origem Upstream, Análise de Escape e Neutralização na Fonte (ou isenção) | [C] substância RCA (M5).
- **P11:** [F] sincronizar `## Parecer do Revisor Cético Pré-HITL (R-064)` com `review_rounds`, `review_verdict`, `critic_findings_summary` | [C] findings (M11).
- **P12:** [F] listar testes de `tests/governance_audit/` aplicáveis aos alvos e registrar lacunas | [C] suficiência de testes (M12).
