---
title: Paridade contratual do Agent Auditor
status: DRAFT
approved: false
author: '@codex'
plan_type: implementation
tier: full
created_at: '2026-12-04'
date: '2026-12-04'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
plan_ref: docs/plans/implementation/20261204-051848-governance-maintenance-documentation-governance-lote-09-auditoria-repo-hygiene.md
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
reversibility: T2
progress: 0
rollback_plan: "Reverter versões do agente, catálogo, skill, contrato e testes como conjunto coerente."
allowed_files:
  - .github/agents/agent-auditor.agent.md
  - tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py
---

# Lote 9 — Paridade contratual do Agent Auditor

## 1. Vínculo, estado e autorização

[Plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), frente T-06a. **Pendente de autorização de escrita no Gate 2.** Descoberta realizada em leitura. O preflight determinístico deste rascunho verifica a forma; parecer pré-HITL e aprovação devem corresponder à versão executada. Nenhuma etapa de implementação, staging ou publicação está autorizada pelo rascunho.

## 2. Evidência de partida e dependências

DG-017 — a seção repo_hygiene do catálogo, linhas 178–188, concentra cobertura em raiz, manifests e CI. O auditor usa contrato Evidence-First com validação existente, inclusive NO_FINDINGS e PARTIAL.

Lotes 4–6. BLOQUEIO DE ESCOPO: o macro atual não autoriza `.github/agents/catalog.yaml` nem `.github/skills/repository-hygiene-patterns/SKILL.md`, embora a extensão atômica exija ambos. `governance-audit-patterns` e Evidence Gate entram somente com impacto comprovado. Submeter revisão da allowlist do macro e deste plano antes de Gate 2. O escopo listado é um subconjunto válido para preparação e não autoriza entrega parcial.

Fixar no início da execução o HEAD, hashes, estado preexistente de worktree e índice, e os contratos e consumidores em leitura. O SHA do frontmatter registra a referência usada nesta preparação; as medições específicas dos novos checks devem ser coletadas e registradas. Os lotes que compartilham caminhos devem validar o estado resultante do lote anterior antes da escrita.

## 3. Sequência de execução e evidências

Progresso: 0/2 tarefas concluídas.

- [ ] L09-01 — Após resolver o bloqueio, alinhar declaração, catálogo, skill e contrato estruturado em uma única mudança. Tier 1 consome os achados do Governance Sync; Tier 2 trata questões semânticas. Preservar read-only, external projects, disclosure, instruction budget e handoffs. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Governança; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: .github/agents/agent-auditor.agent.md.
  - Dependências: seção 2.
  - `verification_command`: `python -m tools.governance_sync --check`.
  - DoD e evidência esperada: Paridade entre agente, catálogo, skill e saída; zero mudança parcial antes da autorização dos caminhos complementares.
  - Rollback: Reverter versões do agente, catálogo, skill, contrato e testes como conjunto coerente.

- [ ] L09-02 — Cobrir NO_FINDINGS, PARTIAL, duplicação de Tier 1 e Tier 2 e paridade de modo/agente/skill. Reaproveitar evals existentes em leitura; caso os evals precisem mudar, propor os arquivos no mesmo Gate 2 atômico. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Testes; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py.
  - Dependências: seção 2 e conclusão da tarefa anterior.
  - `verification_command`: `python -m pytest -q tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py`.
  - DoD e evidência esperada: Fixtures positivas e negativas, validação do contrato e casos que demonstram que Tier 2 não repete checks determinísticos.
  - Rollback: Reverter versões do agente, catálogo, skill, contrato e testes como conjunto coerente.

## 4. Aceite e encerramento

CA-07, CA-10, CA-09 e CA-16. Estado pendente de aprovação de escopo e Gate 2. Verificar que os testes de paridade estão no arquivo apropriado antes da aprovação final da lista de alvos.

Conferir o diff contra a allowlist literal, executar o preflight R-064 e registrar o checkpoint pré-HITL e o Gate 2 antes de alterar os alvos. Após a execução, registrar hashes, comandos e resultados e aguardar o parecer de conformidade pós-execução antes de marcar o lote concluído. Pendências de intervenção ficam no próprio plano.

## Pendência territorial

O solicitante declarou ter revisado e aprovado os lotes no chat em 2026-12-04. O Lote 9 conserva o bloqueio autônomo de escopo descrito na seção 2: a entrega é atômica e os arquivos `.github/agents/catalog.yaml` e `.github/skills/repository-hygiene-patterns/SKILL.md` continuam fora da allowlist aprovada do macro. O lote fica pendente até existir autorização territorial formal para os caminhos efetivamente necessários. Nenhuma alteração parcial foi aplicada.

## Proposta de extensão territorial submetida no PR #108

Para revisão e aprovação formal, acrescentar ao plano macro e ao Lote 9 estes caminhos exatos:

- `.github/agents/catalog.yaml` para alinhar a declaração de `repo_hygiene` à etapa e ao resultado do detector.
- `.github/skills/repository-hygiene-patterns/SKILL.md` para referenciar a saída determinística existente e delimitar a análise semântica, com tratamento de falhas de descoberta e `PARTIAL`.

A mudança atômica inclui o agente, consumo em leitura do Governance Sync e os testes do contrato de findings. O mapeamento de arquivos está apresentado também no aditivo do plano macro. Enquanto DRAFT, o lote não autoriza alterações no agente, catálogo, skill, contratos ou evals. Evidence Gate e evals permanecem dependências de leitura até demonstração concreta de necessidade de alteração. Validar paridade de agente, catálogo, skill e contrato de saída em uma única revisão. Reverter o conjunto se a paridade falhar. Esta proposta não modifica a allowlist aprovada nem autoriza a execução do lote.

## Parecer de Conformidade Pós-Execução (R-064)

Pendente de execução autorizada.
