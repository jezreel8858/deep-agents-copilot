---
title: Inventários gerados e Repo Map
status: COMPLETED
approved: true
post_exec_review_verdict: PASS
post_exec_reviewer: '@code-review'
post_exec_reviewed_at: '2026-12-04'
author: '@codex'
plan_type: implementation
tier: full
created_at: '2026-12-04'
date: '2026-12-04'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
plan_ref: docs/plans/implementation/20261204-051848-governance-maintenance-documentation-governance-lote-06-inventarios-e-repo-map.md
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
rollback_plan: "Reverter mudanças do sincronizador e a alteração gerada no Repo Map em conjunto."
allowed_files:
  - tools/governance_sync/sync_docs_counts_and_mermaid.py
  - tools/governance_sync/README.md
  - docs/repo-map.md
  - tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py
---

# Lote 6 — Inventários gerados e Repo Map

## 1. Vínculo, estado e autorização

[Plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), frente T-02b. **Revisão e aprovação humanas registradas no chat em 2026-12-04.** Descoberta realizada em leitura. O preflight determinístico deste rascunho verifica a forma; parecer pré-HITL e aprovação devem corresponder à versão executada. A autorização cobre somente a allowlist deste lote.

## 2. Evidência de partida e dependências

DG-005, DG-006 e DG-008 — guia mantém totais manuais de agentes, skills e workflows. O guia é fonte de diagnóstico somente leitura neste lote e pode ter blocos migrados por plano posterior específico.

Lotes 4 e 5. Receber os checks em modo de relatório antes de bloquear drift novo.

Fixar no início da execução o HEAD, hashes, estado preexistente de worktree e índice, e os contratos e consumidores em leitura. O SHA do frontmatter registra a referência usada nesta preparação; as medições específicas dos novos checks devem ser coletadas e registradas. Os lotes que compartilham caminhos devem validar o estado resultante do lote anterior antes da escrita.

## 3. Sequência de execução e evidências

Progresso: 2/2 tarefas concluídas.

- [x] L06-01 — Derivar inventários de catálogo, índices, grafo, manifests, entrypoints, workflows e índice Git. Validar paridade contra os arquivos físicos. Gerar blocos delimitados no Repo Map, incluindo classes de caminhos opcionais, locais e de runtime. Recusar marcadores ambíguos antes de escrever. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Governança; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: tools/governance_sync/sync_docs_counts_and_mermaid.py; docs/repo-map.md.
  - Dependências: seção 2.
  - `verification_command`: `python -m tools.governance_sync --dry-run`.
  - DoD e evidência esperada: Plano de alterações visível e bytes preservados. Snapshot gerado determinístico por entrada e SO.
  - Rollback: Reverter mudanças do sincronizador e a alteração gerada no Repo Map em conjunto.

- [x] L06-02 — Cobrir drift, fonte alterada, marker duplicado, falha antes da escrita, preservação fora do bloco e idempotência. Executar `--apply` somente com base em aprovação deste lote, conferir o diff autorizado e repetir o apply. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Testes e documentação; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py; tools/governance_sync/README.md.
  - Dependências: seção 2 e conclusão da tarefa anterior.
  - `verification_command`: `python -m pytest -q tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py`.
  - DoD e evidência esperada: Casos positivos e negativos aprovados. Segundo apply produz diff vazio. Hashes de `--check` e `--dry-run` preservados.
  - Rollback: Reverter mudanças do sincronizador e a alteração gerada no Repo Map em conjunto.

## 4. Aceite e encerramento

CA-03, CA-04, CA-13 e CA-16 parciais. Guardar entradas, saída, diff e hashes.

Conferir o diff contra a allowlist literal, executar o preflight R-064 e registrar o checkpoint pré-HITL e o Gate 2 antes de alterar os alvos. Após a execução, registrar hashes, comandos e resultados e aguardar o parecer de conformidade pós-execução antes de marcar o lote concluído. Pendências de intervenção ficam no próprio plano.

## Parecer de Conformidade Pós-Execução (R-064)

Inventário gerado no Repo Map. O bloco determinístico mantém a prosa externa. O teste com fixture comprovou idempotência da projeção e rejeição de marcador duplicado. `--check` e `git diff --check` passaram, bem como 32 testes direcionados. Suporte e paridade integrais por host, atualização dos demais inventários e revisão de conformidade permanecem pendentes.

### Revisão independente em 2026-12-04

`FAIL` para o SHA `70d56d43316a3f24c74b4d7967615f92a109d772`. Revisão read-only executada em 2026-12-04 por `@agent-auditor`, instância `/root/post_exec_auditor`, com autorização explícita do solicitante.

N1 territorial e verificações de N3 foram conferidos. N2 falhou em L06-01: `_repo_inventory` gera o inventário do Repo Map, mas a projeção não inclui o inventário de entrypoints exigido.

### F23 — Natureza do parecer anterior

O parecer real de `@agent-auditor` sobre `70d56d4` permanece no corpo como evidência complementar. Os campos canônicos aguardam execução de `@code-review`, conforme o contrato de frontmatter e a matriz `revisores-r064`.

### Parecer canônico F23, rodada 1

`@code-review` emitiu `FAIL` sobre `c4a42a46b882f8547bd9117e4c8bee9e5048c9aa` em N2/N3. O inventário confundia o `CMD` de continuação de `HEALTHCHECK` com o comando de inicialização. A correção interpreta a instrução completa e o caso entrou na fixture Docker do Sync. O parecer final depende de nova revisão.

### Parecer canônico F23, rodada 2

`@code-review`, instância independente `/root/canonical_code_review`, emitiu `PASS` sobre `45a549b98c69383a55d622fe4a5a1d40be24d377`. N1 confirmou Sync, Repo Map e teste literais. N2 confirmou o tratamento de HEALTHCHECK e CMD continuados, a retirada da sonda da projeção e a preservação dos lançamentos do Gateway e Web. N3 confirmou o contrato de marcadores, zero drift, zero bloqueios, 11 UNKNOWN e linhagem sem erros.
