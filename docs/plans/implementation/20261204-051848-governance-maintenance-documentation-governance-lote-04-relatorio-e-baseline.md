---
title: Verificação documental em modo de relatório
status: REVIEW_PENDING
approved: true
post_exec_review_verdict: FAIL
post_exec_reviewer: '@agent-auditor'
post_exec_reviewed_at: '2026-12-04'
author: '@codex'
plan_type: implementation
tier: full
created_at: '2026-12-04'
date: '2026-12-04'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
plan_ref: docs/plans/implementation/20261204-051848-governance-maintenance-documentation-governance-lote-04-relatorio-e-baseline.md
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
rollback_plan: "Reverter a extensão opt-in e seus casos de teste. O modo anterior continua disponível."
allowed_files:
  - tools/governance_sync/sync_docs_counts_and_mermaid.py
  - tools/governance_sync/README.md
  - tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py
---

# Lote 4 — Verificação documental em modo de relatório

## 1. Vínculo, estado e autorização

[Plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), frente T-02a. **Revisão e aprovação humanas registradas no chat em 2026-12-04.** Descoberta realizada em leitura. O preflight determinístico deste rascunho verifica a forma; parecer pré-HITL e aprovação devem corresponder à versão executada. A aprovação do solicitante refere-se ao escopo literal deste lote. Não houve parecer de subagente.

## 2. Evidência de partida e dependências

DG-012 — o Governance Sync atual verificou 21 artefatos com zero drift, sem constituir inventário integral das novas classes. O contrato compartilhado já distingue CONFIRMED, UNKNOWN, DISMISSED e OPPORTUNITY.

O modo de relatório pode ser preparado sem o saneamento de T-01/T-04. Ativação de bloqueio é exclusiva do Lote 10.

Fixar no início da execução o HEAD, hashes, estado preexistente de worktree e índice, e os contratos e consumidores em leitura. O SHA do frontmatter registra a referência usada nesta preparação; as medições específicas dos novos checks devem ser coletadas e registradas. Os lotes que compartilham caminhos devem validar o estado resultante do lote anterior antes da escrita.

## 3. Sequência de execução e evidências

Progresso: 2/2 tarefas concluídas.

- [x] L04-01 — Acrescentar coleta opt-in somente leitura para referências e higiene, com saída estruturada no contrato existente. Formar conjunto de fontes e destinos do índice Git e do filesystem; emitir identidade estável por regra, entidade e localização sem depender do número de linha. A execução normal preserva semântica e código de saída atuais. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Governança; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: tools/governance_sync/sync_docs_counts_and_mermaid.py.
  - Dependências: seção 2.
  - `verification_command`: `python -m tools.governance_sync --check`.
  - DoD e evidência esperada: A checagem existente continua passando. Usar fixtures para provar finding estruturado, cobertura declarada e `PARTIAL` em descoberta incompleta.
  - Rollback: Reverter a extensão opt-in e seus casos de teste. O modo anterior continua disponível.

- [x] L04-02 — Testar descoberta, não mutação e identidade estável. Documentar invocação exata do modo de relatório depois de escolhida; capturar snapshot de findings iniciais com commit, hashes, severidade, cobertura, dono, prazo e lote de saneamento. Guardar resultados da coleta no registro de execução do plano, sem inventar números. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Testes e documentação; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: tools/governance_sync/README.md; tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py.
  - Dependências: seção 2 e conclusão da tarefa anterior.
  - `verification_command`: `python -m pytest -q tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py`.
  - DoD e evidência esperada: Casos positivos e negativos aprovados, relatório reproduzível e ausência de obrigação de sanear findings para ativar o modo de relatório.
  - Rollback: Reverter a extensão opt-in e seus casos de teste. O modo anterior continua disponível.

## 4. Aceite e encerramento

CA-02, CA-03, CA-04 e CA-16 parciais. O baseline inicial do novo modo será medido na execução, distinto da medição dos 21 artefatos do modo atual.

Conferir o diff contra a allowlist literal, executar o preflight R-064 e registrar o checkpoint pré-HITL e o Gate 2 antes de alterar os alvos. Após a execução, registrar hashes, comandos e resultados e aguardar o parecer de conformidade pós-execução antes de marcar o lote concluído. Pendências de intervenção ficam no próprio plano.

## Parecer de Conformidade Pós-Execução (R-064)

Execução verificada. O relatório em modo somente leitura passou com status PARTIAL; 306 documentos, 9 candidatos de referência relativa e 12 candidatos de higiene. Snapshot `fa5d489d79dd514a798d8f24ddc048b9d82be87b80ac9c2b2bc061b1626e9dcc`. Os candidatos permanecem UNKNOWN e o relatório inclui limites de cobertura. A linha de base reproduzível usa `python -m tools.governance_sync --report` a partir do checkout observado.

As verificações `git diff --check`, `python -m tools.governance_sync --check` e `python -m pytest -p no:cacheprovider -q tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py` passaram. Foram 22 testes, incluindo não mutação, estabilidade de ID e cobertura parcial. O próximo lote trata classificação e casos de bypass. Conformidade pós-execução pendente.

### Revisão independente em 2026-12-04

`FAIL` para o SHA `70d56d43316a3f24c74b4d7967615f92a109d772`. Revisão read-only executada em 2026-12-04 por `@agent-auditor`, instância `/root/post_exec_auditor`, com autorização explícita do solicitante.

N1 territorial e verificações de N3 foram conferidos. N2 falhou em L04-02: o baseline tem snapshot, contagens e cobertura, mas faltou um registro contemporâneo por finding com severidade, dono, prazo e lote.
