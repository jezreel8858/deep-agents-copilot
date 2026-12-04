---
title: Consolidação de evidências e encerramento
status: DRAFT
approved: false
author: '@codex'
plan_type: implementation
tier: full
created_at: '2026-12-04'
date: '2026-12-04'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
plan_ref: docs/plans/implementation/20261204-051848-governance-maintenance-documentation-governance-lote-12-encerramento-e-evidencias.md
parent_plan_ref: docs/plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md
related-planning-doc: docs/plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md
session_id: sess-01a23ff7-e0f7-7a71-8748-512e001d8a13
workflow_trace_id: wf-20261204-043801-documentation-governance
baseline_commit: 91173ec8710d6f92188db483c4252424b349b59b
review_verdict: PENDING
review_tier1: PENDING
review_rounds: 0
reviewer: null
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: '@codex'
reversibility: T1
progress: 0
rollback_plan: "Reverter apenas o documento de consolidação; registros de execução de cada lote permanecem."
allowed_files:
  - docs/reference/governanca-documental-evidencias.md
---

# Lote 12 — Consolidação de evidências e encerramento

## 1. Vínculo, estado e autorização

[Plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), frente T-07. **Pendente de autorização de escrita no Gate 2.** Descoberta realizada em leitura. O preflight determinístico deste rascunho verifica a forma; parecer pré-HITL e aprovação devem corresponder à versão executada. Nenhuma etapa de implementação, staging ou publicação está autorizada pelo rascunho.

## 2. Evidência de partida e dependências

Obrigação de fechamento do plano macro: CA-01 a CA-16, linha de base com resultados reais, compatibilidade por host e zero findings bloqueantes.

Lotes anteriores executados e com os pareceres cabíveis. O modo definitivo do gate precisa estar ativo sem tolerância transitória. Nenhum critério é aprovado por ter sido apenas planejado.

Fixar no início da execução o HEAD, hashes, estado preexistente de worktree e índice, e os contratos e consumidores em leitura. O SHA do frontmatter registra a referência usada nesta preparação; as medições específicas dos novos checks devem ser coletadas e registradas. Os lotes que compartilham caminhos devem validar o estado resultante do lote anterior antes da escrita.

## 3. Sequência de execução e evidências

Progresso: 0/2 tarefas concluídas.

- [ ] L12-01 — Medir novamente com os mesmos comandos e escopo da linha de base. Reunir registros dos runs Windows/Linux, prova de acionamento do CI, testes de classificação e anti-bypass, conformidade por lote e evidências de preservação do runtime. Vincular CA-01 a CA-16 a entradas, saídas, commit e limitações. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Governança; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: docs/reference/governanca-documental-evidencias.md.
  - Dependências: seção 2.
  - `verification_command`: `python -m tools.governance_sync --check`.
  - DoD e evidência esperada: Zero findings determinísticos bloqueantes no gate definitivo, sem tratamento transitório. Ausência de evidência ou regressão reprova o fechamento.
  - Rollback: Reverter apenas o documento de consolidação; registros de execução de cada lote permanecem.

- [ ] L12-02 — Registrar findings confirmados e descartados, correções, documentos criados/atualizados/arquivados, retiradas do índice, árvore antes/depois, decisões, fontes de verdade, blocos gerados, mudanças no Sync e Auditor, métricas, testes, pendências e critérios não atendidos. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Documentação; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: docs/reference/governanca-documental-evidencias.md.
  - Dependências: seção 2 e conclusão da tarefa anterior.
  - `verification_command`: `git diff --check -- docs/reference/governanca-documental-evidencias.md`.
  - DoD e evidência esperada: Relatório rastreável e somente com medições e pareceres que ocorreram. Estado pendente enquanto existir dependência ou critério obrigatório sem prova.
  - Rollback: Reverter apenas o documento de consolidação; registros de execução de cada lote permanecem.

## 4. Aceite e encerramento

CA-08 e CA-16, com verificação de CA-01 a CA-16. A conclusão da missão só pode ser registrada após a validação do relatório e das evidências.

Conferir o diff contra a allowlist literal, executar o preflight R-064 e registrar o checkpoint pré-HITL e o Gate 2 antes de alterar os alvos. Após a execução, registrar hashes, comandos e resultados e aguardar o parecer de conformidade pós-execução antes de marcar o lote concluído. Pendências de intervenção ficam no próprio plano.

## Pendências de fechamento

Revisão e aprovação humanas registradas no chat. O relatório final e a promoção do plano macro ficam pendentes de CA-01 a CA-16 com evidência, de revisão pós-execução dos lotes aplicados, da paridade atômica do auditor, dos cinco artefatos legados do Gateway e de um gate definitivo efetivamente executado com zero bloqueantes. Uma coleta `PARTIAL` com candidatos `UNKNOWN` não satisfaz esse critério.

## Parecer de Conformidade Pós-Execução (R-064)

Pendente de execução autorizada.
