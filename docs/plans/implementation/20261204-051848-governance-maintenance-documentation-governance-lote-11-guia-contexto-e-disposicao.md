---
title: Contexto do guia e disposição de documentos temporários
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
plan_ref: docs/plans/implementation/20261204-051848-governance-maintenance-documentation-governance-lote-11-guia-contexto-e-disposicao.md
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
rollback_plan: "Reverter apenas hunks de §1, §3, §4 e frontmatter aprovados."
allowed_files:
  - docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md
---

# Lote 11 — Contexto do guia e disposição de documentos temporários

## 1. Vínculo, estado e autorização

[Plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), frente T-01/T-04b/T-05. **Revisão e aprovação humanas registradas no chat em 2026-12-04.** Descoberta realizada em leitura. O preflight determinístico deste rascunho verifica a forma; parecer pré-HITL e aprovação devem corresponder à versão executada. A autorização cobre somente a allowlist deste lote.

## 2. Evidência de partida e dependências

DG-005 a DG-010 — contagens estáticas e topologia antiga no guia; DG-015 e DG-016 permanecem em discovery para decisão de disposição.

Lotes 2, 5, 6 e 8. Arquivamento dos documentos da raiz, remoção de HTMLs e decisão sobre Gateway exigem plano próprio se a disposição comprovada implicar escrita. Nenhum desses caminhos tem autorização de escrita por este lote.

Fixar no início da execução o HEAD, hashes, estado preexistente de worktree e índice, e os contratos e consumidores em leitura. O SHA do frontmatter registra a referência usada nesta preparação; as medições específicas dos novos checks devem ser coletadas e registradas. Os lotes que compartilham caminhos devem validar o estado resultante do lote anterior antes da escrita.

## 3. Sequência de execução e evidências

Progresso: 2/2 tarefas concluídas.

- [x] L11-01 — Reconciliar §1, §3, §4 e metadados com evidência de topologia, inventários gerados e vigência; preservar §5, §5.1 e §6.1 do Lote 2 e registrar limites de escopo e de host. Não ampliar para alterações de runtime. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Documentação; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md.
  - Dependências: seção 2.
  - `verification_command`: `git diff --check -- docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md`.
  - DoD e evidência esperada: Evidências por finding, diagramas coerentes e ausência das alegações absolutas sem suporte. Conferir a preservação das seções do Lote 2.
  - Rollback: Reverter apenas hunks de §1, §3, §4 e frontmatter aprovados.

- [x] L11-02 — Somente em leitura, confirmar consumidores dos temporários da raiz, origem dos dois HTMLs, e custo, benefício e rollback de eventual migração do Gateway; registrar decisão KEEP ou proposta de lote separado com destinos e justificativa na evidência do plano de execução. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Governança; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md.
  - Dependências: seção 2 e conclusão da tarefa anterior.
  - `verification_command`: `git ls-files -- consolidar-agents-14.md consolidar-agents-14.enxuto.md apps/web/codegraph-view.html deploy/local-chat-gateway/codegraph-view.html`.
  - DoD e evidência esperada: Relatório com decisão por artefato, consumidores e raio de impacto; a allowlist de escrita permanece o guia.
  - Rollback: Reverter apenas hunks de §1, §3, §4 e frontmatter aprovados.

## 4. Aceite e encerramento

CA-01, CA-05, CA-06, CA-09, CA-12 e CA-16 parciais. Dúvidas de disposição ou política permanecem pendentes de validação, sem remoção ou migração por inferência.

Conferir o diff contra a allowlist literal, executar o preflight R-064 e registrar o checkpoint pré-HITL e o Gate 2 antes de alterar os alvos. Após a execução, registrar hashes, comandos e resultados e aguardar o parecer de conformidade pós-execução antes de marcar o lote concluído. Pendências de intervenção ficam no próprio plano.

## Parecer de Conformidade Pós-Execução (R-064)

Contexto e fronteiras atualizados. O guia usa fontes canônicas para inventários e delimita alegações por host. Os trechos do Lote 2 foram preservados byte a byte. O Mermaid de §3 passou na checagem estrutural, e `git diff --check`, o Governance Sync e as suítes direcionadas passaram.

Disposição em leitura, sem mudança estrutural: manter os dois HTMLs de CodeGraph nesta rodada, pois os hashes são distintos e guia/configuração de CodeGraph ainda referenciam a visualização. Manter os dois documentos da raiz até classificar todo o conteúdo e sua linhagem. A versão enxuta referencia a versão integral e não se comprovou ausência de relevância histórica. Manter o Gateway em `deploy/local-chat-gateway/`; Compose, Dockerfile e CI são consumidores de caminho e o benefício/rollback da migração não foi homologado.

Conformidade pós-execução pendente.

### Revisão independente em 2026-12-04

`PASS` para o SHA `70d56d43316a3f24c74b4d7967615f92a109d772`. Revisão read-only executada em 2026-12-04 por `@agent-auditor`, instância `/root/post_exec_auditor`, com autorização explícita do solicitante.

N1 confirmou o guia como alvo. N2 comprovou mudanças de contexto e decisões de disposição. N3 confirmou que §5–§6.1 foram preservadas byte a byte entre `9f553b9` e `70d56d4`, com SHA-256 `2bdf0a9b00e648a2fbf08c4d8ff903cc1815be5954e49c26a315a29cbe990bb9`.

### F23 — Natureza do parecer anterior

O parecer real de `@agent-auditor` sobre `70d56d4` permanece no corpo como evidência complementar. Os campos canônicos aguardam execução de `@code-review`, conforme o contrato de frontmatter e a matriz `revisores-r064`.

### Parecer canônico F23 em 2026-12-04

`@code-review`, instância independente `/root/canonical_code_review`, emitiu `PASS` sobre `c4a42a46b882f8547bd9117e4c8bee9e5048c9aa`. N1: guia como único alvo. N2: disposição sustentada. N3: seções §5–§6.1 idênticas entre 9f553b9 e c4a42a4, SHA-256 2bdf0a9b00e648a2fbf08c4d8ff903cc1815be5954e49c26a315a29cbe990bb9.
