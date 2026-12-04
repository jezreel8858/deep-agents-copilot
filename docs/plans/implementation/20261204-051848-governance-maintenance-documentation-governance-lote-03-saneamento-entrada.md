---
title: Saneamento da entrada e das instruções de teste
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
plan_ref: docs/plans/implementation/20261204-051848-governance-maintenance-documentation-governance-lote-03-saneamento-entrada.md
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
progress: 100
rollback_plan: "Inverter apenas os hunks aprovados de cada README."
allowed_files:
  - tests/README.md
---

# Lote 3 — Saneamento da entrada e das instruções de teste

## 1. Vínculo, estado e autorização

[Plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), frente T-01. **Revisão e aprovação humanas registradas no chat em 2026-12-04.** Descoberta realizada em leitura. O preflight determinístico deste rascunho verifica a forma; parecer pré-HITL e aprovação devem corresponder à versão executada. O solicitante aceitou e aprovou a versão do lote como revisor humano; a autorização cobre apenas a escrita no alvo literal.

## 2. Evidência de partida e dependências

DG-011 — tests/README.md:200 apresenta 108 testes e ~7 s como instrução permanente. A descoberta não confirmou links relativos quebrados no recorte auditado.

Lote 2 para consistência editorial do guia; a remoção da métrica estática dos testes é independente. Gate 2 por lote.

Fixar no início da execução o HEAD, hashes, estado preexistente de worktree e índice, e os contratos e consumidores em leitura. O SHA do frontmatter registra a referência usada nesta preparação; as medições específicas dos novos checks devem ser coletadas e registradas. Os lotes que compartilham caminhos devem validar o estado resultante do lote anterior antes da escrita.

## 3. Sequência de execução e evidências

Progresso: 1/1 tarefas concluídas.

- [x] L03-01 — Substituir a medição estática por uma instrução de coleta reproduzível com o mesmo comando e explicar cobertura por suíte; preservar o restante. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Documentação; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: tests/README.md.
  - Dependências: seção 2.
  - `verification_command`: `rg -n '108 testes|~7s' tests/README.md`.
  - DoD e evidência esperada: A correspondência inicial fica registrada; saída 1 após a correção indica ausência desse texto. Código 2 é erro.
  - Rollback: Inverter apenas os hunks aprovados de cada README.

## 4. Aceite e encerramento

CA-01, CA-02, CA-09 e CA-16 parciais. Guardar resultado baseline e final, evidência por arquivo e decisões sobre candidatos descartados.

Conferir o diff contra a allowlist literal, executar o preflight R-064 e registrar o checkpoint pré-HITL e o Gate 2 antes de alterar os alvos. Após a execução, registrar hashes, comandos e resultados e aguardar o parecer de conformidade pós-execução antes de marcar o lote concluído. Pendências de intervenção ficam no próprio plano.

## Parecer de Conformidade Pós-Execução (R-064)

Execução verificada. O único alvo, `tests/README.md`, passou a usar coleta de testes no checkout atual e preserva o comando anterior de execução. A busca pelo texto antigo encontrou a linha no baseline e retornou ausência após a escrita. `git diff --check` passou. Conformidade pós-execução pendente.

### Revisão independente em 2026-12-04

`PASS` para o SHA `70d56d43316a3f24c74b4d7967615f92a109d772`. Revisão read-only executada em 2026-12-04 por `@agent-auditor`, instância `/root/post_exec_auditor`, com autorização explícita do solicitante.

N1 confirmou `tests/README.md` como único alvo. N2 comprovou a coleta reproduzível no checkout e a preservação do comando de execução. N3 confirmou a aderência ao plano e às verificações no SHA revisado.

### F23 — Natureza do parecer anterior

O parecer real de `@agent-auditor` sobre `70d56d4` permanece no corpo como evidência complementar. Os campos canônicos aguardam execução de `@code-review`, conforme o contrato de frontmatter e a matriz `revisores-r064`.

### Parecer canônico F23 em 2026-12-04

`@code-review`, instância independente `/root/canonical_code_review`, emitiu `PASS` sobre `c4a42a46b882f8547bd9117e4c8bee9e5048c9aa`. N1: alvo literal tests/README.md. N2: instrução collect-only e comando original preservado. N3: coleta e verificações aderentes ao plano.
