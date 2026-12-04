---
title: Paridade contratual do Agent Auditor
status: COMPLETED
approved: true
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
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_reviewer: '@code-review'
post_exec_reviewed_at: '2026-12-04'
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
progress: 100
rollback_plan: "Reverter versões do agente, catálogo, skill, contrato e testes como conjunto coerente."
allowed_files:
  - .github/agents/catalog.yaml
  - .github/skills/repository-hygiene-patterns/SKILL.md
  - .github/agents/agent-auditor.agent.md
  - tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py
---

# Lote 9 — Paridade contratual do Agent Auditor

## 1. Vínculo, estado e autorização

[Plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), frente T-06a. **Extensão territorial aprovada pelo solicitante no PR #108 sobre o baseline `3d334d6`.** Descoberta realizada em leitura. O preflight determinístico deste rascunho verifica a forma; parecer pré-HITL e aprovação devem corresponder à versão executada. A aprovação humana foi registrada nesta tramitação, sem emitir parecer de subagente. A execução mantém a allowlist literal.

## 2. Evidência de partida e dependências

DG-017 — a seção repo_hygiene do catálogo, linhas 178–188, concentra cobertura em raiz, manifests e CI. O auditor usa contrato Evidence-First com validação existente, inclusive NO_FINDINGS e PARTIAL.

Lotes 4–6 entregaram a coleta determinística. A extensão literal cobre catálogo e skill. Evidence Gate, evals e Governance Sync são dependências em leitura. O lote consome `--report` e `validate_report` existentes, preservando ambos os contratos.

Fixar no início da execução o HEAD, hashes, estado preexistente de worktree e índice, e os contratos e consumidores em leitura. O SHA do frontmatter registra a referência usada nesta preparação; as medições específicas dos novos checks devem ser coletadas e registradas. Os lotes que compartilham caminhos devem validar o estado resultante do lote anterior antes da escrita.

## 3. Sequência de execução e evidências

Progresso: 2/2 tarefas concluídas.

- [x] L09-01 — Após resolver o bloqueio, alinhar declaração, catálogo, skill e contrato estruturado em uma única mudança. Tier 1 consome os achados do Governance Sync; Tier 2 trata questões semânticas. Preservar read-only, external projects, disclosure, instruction budget e handoffs. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Governança; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: .github/agents/agent-auditor.agent.md, .github/agents/catalog.yaml e .github/skills/repository-hygiene-patterns/SKILL.md.
  - Dependências: seção 2.
  - `verification_command`: `python -m tools.governance_sync --check`.
  - DoD e evidência esperada: Paridade entre agente, catálogo, skill e saída; zero mudança parcial antes da autorização dos caminhos complementares.
  - Rollback: Reverter versões do agente, catálogo, skill, contrato e testes como conjunto coerente.

- [x] L09-02 — Cobrir NO_FINDINGS, PARTIAL, duplicação de Tier 1 e Tier 2 e paridade de modo/agente/skill. Reaproveitar evals existentes em leitura; caso os evals precisem mudar, propor os arquivos no mesmo Gate 2 atômico. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Testes; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py.
  - Dependências: seção 2 e conclusão da tarefa anterior.
  - `verification_command`: `python -m pytest -q tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py`.
  - DoD e evidência esperada: Fixtures positivas e negativas, validação do contrato e casos que demonstram que Tier 2 não repete checks determinísticos.
  - Rollback: Reverter versões do agente, catálogo, skill, contrato e testes como conjunto coerente.

## 4. Aceite e encerramento

CA-07, CA-10, CA-09 e CA-16. Gate 2 autorizado pelo solicitante para os alvos listados, sujeito ao preflight do rascunho territorial. Verificar que os testes de paridade estão no arquivo apropriado antes da aprovação final da lista de alvos.

Conferir o diff contra a allowlist literal, executar o preflight R-064 e registrar o checkpoint pré-HITL e o Gate 2 antes de alterar os alvos. Após a execução, registrar hashes, comandos e resultados e aguardar o parecer de conformidade pós-execução antes de marcar o lote concluído. Pendências de intervenção ficam no próprio plano.

## Gate 2 e extensão territorial

O solicitante aprovou expressamente em 2026-12-04 `.github/agents/catalog.yaml` e `.github/skills/repository-hygiene-patterns/SKILL.md`, além dos alvos previamente delimitados. A aprovação refere-se ao Lote 9 e à extensão do macro sobre o HEAD `3d334d6`. A decisão humana é preservada sem simular outro parecer nem alterar o histórico dos demais lotes. Executado preflight R-064 no rascunho territorial, com `PASS` e SHA-256 `80b1c1941b68eec3a6e3034a94d7a71198492cbd94a1265283dce0b8b7c9cfea`.

## Parecer de Conformidade Pós-Execução (R-064)

Execução registrada sobre o baseline `3d334d6`. A integração atômica alterou somente agente, catálogo, skill e teste da allowlist. O produtor Governance Sync e o validador Evidence Gate existentes permaneceram intactos. A validação direcionada registrou 200 testes aprovados e um ignorado. O gate passou sem bloqueios no recorte, com cobertura PARTIAL. Parecer independente de `@code-review` em 2026-12-04: **PASS_WITH_WARNINGS**. A revisão foi realizada em modo somente leitura, por autorização do solicitante.

- N1 — Os quatro arquivos do pacote de implementação coincidem com a allowlist do lote e estão cobertos pelo plano macro. Os registros de planos e evidências e os dois guias de triagem no mesmo commit foram examinados separadamente. Diff revisado: `3d334d647e3ad0060727bd92abae30561f476abc..981b6ab5c61a72523cc4048ac7488f77e8d4587b`.
- N2 — As duas tarefas foram concluídas. Os testes de integração exercitam snapshot, proveniência, rejeição de evidência obsoleta, `PARTIAL` e recusa de `NO_FINDINGS` com lacunas. O revisor reexecutou os dois casos focados de `repo_hygiene`; ambos passaram.
- N3 — A coleta real do Governance Sync, snapshot `745b0719d5942afb381fd3ec8b8f9369bc18ffc0a3cb52090fe2634384c72339`, passou no validador de findings. O relatório foi `PARTIAL`, com 64 candidatos e zero erros de descoberta. O gate passou sem bloqueios no recorte e o `--check` verificou 21 artefatos com zero drift. O `git diff --check` passou. CI no HEAD revisado: [Routing em Linux e Windows](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47346056114) e [Subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47346055900). Windows passou no retry após timeout de bootstrap.

Ressalva não bloqueante: a separação do Tier 2, os handoffs e o isolamento de projeto externo têm evidência declarativa. Esta revisão não homologou o comportamento do agente no IDE ou em um projeto externo. A ressalva permanece na cobertura macro.
