---
title: Classificação documental, descoberta e proteção contra bypass
status: COMPLETED
approved: true
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_reviewer: '@code-review'
post_exec_reviewed_at: '2026-12-04'
author: '@codex'
plan_type: implementation
tier: full
created_at: '2026-12-04'
date: '2026-12-04'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
plan_ref: docs/plans/implementation/20261204-051848-governance-maintenance-documentation-governance-lote-05-ciclo-de-vida-descoberta.md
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
progress: 100
rollback_plan: "Reverter o classificador e as regras do consumidor efetivamente alterado, mantendo os registros de lineage."
allowed_files:
  - tools/governance_sync/sync_docs_counts_and_mermaid.py
  - tools/governance_sync/README.md
  - docs/plans/README.md
  - tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py
---

# Lote 5 — Classificação documental, descoberta e proteção contra bypass

## 1. Vínculo, estado e autorização

[Plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), frente T-03. **Revisão e aprovação humanas registradas no chat em 2026-12-04.** Descoberta realizada em leitura. O preflight determinístico deste rascunho verifica a forma; parecer pré-HITL e aprovação devem corresponder à versão executada. A autorização cobre somente a allowlist deste lote. Outros consumidores precisam de cobertura e autorização próprias.

## 2. Evidência de partida e dependências

DG-002 — exclusão ampla de docs/plans/ na linha 45 do sincronizador. DG-010 — metadados/vigência do guia aguardam confirmação. ADR 0013 descreve MD Graph como proposto, insuficiente para alegar disponibilidade.

Lote 4 para saída e baseline. Consumidores fora da allowlist exigem evidência de mecanismo real e aprovação de plano específico antes da escrita.

Fixar no início da execução o HEAD, hashes, estado preexistente de worktree e índice, e os contratos e consumidores em leitura. O SHA do frontmatter registra a referência usada nesta preparação; as medições específicas dos novos checks devem ser coletadas e registradas. Os lotes que compartilham caminhos devem validar o estado resultante do lote anterior antes da escrita.

## 3. Sequência de execução e evidências

Progresso: 2/2 tarefas concluídas.

- [x] L05-01 — Reconciliar classe e vigência com a descoberta existente preservando os planos históricos. Aplicar classificação por convenção aos READMEs e metadados somente quando necessário. Distinguir consulta histórica, contexto técnico e instrução normativa. Inventariar consumidores Context Mode, CodeGraph, bootstrap, resolução de contexto e Router em leitura; registrar suporte e lacunas por host. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Governança; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: tools/governance_sync/sync_docs_counts_and_mermaid.py; docs/plans/README.md.
  - Dependências: seção 2.
  - `verification_command`: `python -m tools.plan_lineage_query --strict`.
  - DoD e evidência esperada: Planos históricos, lineage e provas anteriores preservados. O README normativo volta ao escopo e fixtures/drafts mantêm proteção.
  - Rollback: Reverter o classificador e as regras do consumidor efetivamente alterado, mantendo os registros de lineage.

- [x] L05-02 — Provar que a classificação afeta cada consumidor coberto, com criação, alteração, renomeação e remoção. Verificar referências normativas a histórico, sucessão obrigatória, exceções amplas e bypass por reclassificação. Onde enforcement depender de extensão do consumidor, emitir pendência com path, evidência e dependências. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Testes e documentação; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py; tools/governance_sync/README.md.
  - Dependências: seção 2 e conclusão da tarefa anterior.
  - `verification_command`: `python -m pytest -q tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py`.
  - DoD e evidência esperada: Casos negativos reprovam bypass, positivos preservam histórico consultável e a documentação indica quais consumidores foram realmente testados.
  - Rollback: Reverter o classificador e as regras do consumidor efetivamente alterado, mantendo os registros de lineage.

## 4. Aceite e encerramento

CA-01, CA-04, CA-11, CA-13, CA-15 e CA-16 parciais. A matriz por consumidor é evidência obrigatória; o suporte não comprovado fica pendente.

Conferir o diff contra a allowlist literal, executar o preflight R-064 e registrar o checkpoint pré-HITL e o Gate 2 antes de alterar os alvos. Após a execução, registrar hashes, comandos e resultados e aguardar o parecer de conformidade pós-execução antes de marcar o lote concluído. Pendências de intervenção ficam no próprio plano.

## Parecer de Conformidade Pós-Execução (R-064)

Executado e verificado no Governance Sync. Índices de planos entram na validação, registros históricos são preservados, e metadados não podem suprimir checagens em caminhos vigentes. Os 31 testes direcionados e o check existente passaram. A cobertura dos demais consumidores permanece pendente de evidência por host. Conformidade pós-execução pendente.

### Revisão independente em 2026-12-04

`PASS_WITH_WARNINGS` para o SHA `70d56d43316a3f24c74b4d7967615f92a109d772`. Revisão read-only executada em 2026-12-04 por `@agent-auditor`, instância `/root/post_exec_auditor`, com autorização explícita do solicitante.

N1 confirmou o escopo. N2 comprovou classificação, descoberta e controles no consumidor homologado. N3 registrou a falta de homologação da recuperação nos demais consumidores e o aceite explícito do solicitante para esse limite.

### F23 — Natureza do parecer anterior

O parecer real de `@agent-auditor` sobre `70d56d4` permanece no corpo como evidência complementar. Os campos canônicos aguardam execução de `@code-review`, conforme o contrato de frontmatter e a matriz `revisores-r064`.

### Parecer canônico F23 em 2026-12-04

`@code-review`, instância independente `/root/canonical_code_review`, emitiu `PASS_WITH_WARNINGS` sobre `c4a42a46b882f8547bd9117e4c8bee9e5048c9aa`. N1: escopo preservado. N2: vigência, descoberta e anti-bypass comprovados no Sync. N3: recortes sem homologação de recuperação aceitos em CA-11.
