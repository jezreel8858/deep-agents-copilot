---
title: Portal, catálogos e decisões de estrutura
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
plan_ref: docs/plans/implementation/20261204-051848-governance-maintenance-documentation-governance-lote-08-estrutura-e-cobertura.md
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
rollback_plan: "Reverter apenas documentos do lote e restaurar links do portal."
allowed_files:
  - docs/README.md
  - CONTRIBUTING.md
  - tools/README.md
  - docs/adr/README.md
  - docs/reference/hosts-e-enforcement.md
  - docs/reference/contratos.md
---

# Lote 8 — Portal, catálogos e decisões de estrutura

## 1. Vínculo, estado e autorização

[Plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), frente T-04b/T-05. **Revisão e aprovação humanas registradas no chat em 2026-12-04.** Descoberta realizada em leitura. O preflight determinístico deste rascunho verifica a forma; parecer pré-HITL e aprovação devem corresponder à versão executada. A aprovação cobre os seis documentos da allowlist. Decisões de estrutura sem evidência ficam pendentes.

## 2. Evidência de partida e dependências

DG-007/DG-009 — diagrama de contexto e alegação absoluta ainda necessitam matriz de evidência. DG-014 — não há tools/README.md nem índice de ADRs. DG-015 — os dois HTMLs de CodeGraph têm hashes distintos. DG-016 — os dois documentos consolidar-agents-14 da raiz têm conteúdo e tamanho distintos; disposição ainda aberta.

Lotes 2, 5 e 6 para descrições e inventário, sem exigir ativação do gate. A migração do Gateway, arquivo de política de segurança e remoção/arquivamento de candidatos exigem evidência ou decisão própria.

Fixar no início da execução o HEAD, hashes, estado preexistente de worktree e índice, e os contratos e consumidores em leitura. O SHA do frontmatter registra a referência usada nesta preparação; as medições específicas dos novos checks devem ser coletadas e registradas. Os lotes que compartilham caminhos devem validar o estado resultante do lote anterior antes da escrita.

## 3. Sequência de execução e evidências

Progresso: 2/2 tarefas concluídas.

- [x] L08-01 — Consolidar portal, contribuição, ferramentas e índice de ADRs. Montar matriz de organização com caminho, responsabilidades, dono, consumidores, problema, decisão, destino, justificativa, raio, dependências, validação e rollback. Registrar KEEP para topologia sem benefício demonstrado e avaliar os HTMLs, temporários e Gateway sem mover arquivos neste lote. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Documentação; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: docs/README.md; CONTRIBUTING.md; tools/README.md; docs/adr/README.md.
  - Dependências: seção 2.
  - `verification_command`: `git diff --check -- docs/README.md CONTRIBUTING.md tools/README.md docs/adr/README.md`.
  - DoD e evidência esperada: Navegação verificável, decisões e recusas com evidência. Incluir inventário do Gateway, Docker/Compose/CI/bootstrap e consumidores, com rollback quando uma migração for proposta.
  - Rollback: Reverter apenas documentos do lote e restaurar links do portal.

- [x] L08-02 — Catalogar cobertura por host e ponto de enforcement com nível de prova e limitações. Catalogar contratos por ID, dono, produtor, consumidor, versão, compatibilidade e validação. Registrar lacunas de segurança no documento de contribuições apenas quando for uma orientação já comprovada no projeto. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Documentação; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: docs/reference/hosts-e-enforcement.md; docs/reference/contratos.md.
  - Dependências: seção 2 e conclusão da tarefa anterior.
  - `verification_command`: `python -m tools.governance_sync --check`.
  - DoD e evidência esperada: Matrizes e catálogos validados contra fontes. Identificar lacunas de publicação de SECURITY.md e campos que dependem de decisão humana no registro do lote.
  - Rollback: Reverter apenas documentos do lote e restaurar links do portal.

## 4. Aceite e encerramento

CA-01, CA-05, CA-06, CA-12 e CA-16 parciais. Ausência de evidência para suporte, política, migração ou arquivamento mantém a ação pendente.

Conferir o diff contra a allowlist literal, executar o preflight R-064 e registrar o checkpoint pré-HITL e o Gate 2 antes de alterar os alvos. Após a execução, registrar hashes, comandos e resultados e aguardar o parecer de conformidade pós-execução antes de marcar o lote concluído. Pendências de intervenção ficam no próprio plano.

## Parecer de Conformidade Pós-Execução (R-064)

Publicados os catálogos de ferramentas e contratos, o índice de ADRs, a matriz de capacidades/enforcement, os links do portal e a orientação de contribuição. Links relativos e Governance Sync verificados. Política de segurança e disposição de candidatos externos continuam pendentes. Conformidade pós-execução pendente.

### Revisão independente em 2026-12-04

`FAIL` para o SHA `70d56d43316a3f24c74b4d7967615f92a109d772`. Revisão read-only executada em 2026-12-04 por `@agent-auditor`, instância `/root/post_exec_auditor`, com autorização explícita do solicitante.

N1 territorial e verificações de N3 foram conferidos. N2 falhou em L08-01: portal, catálogos e matriz de cobertura foram entregues. A matriz de organização carece de dono, destino, raio, dependências, validação e rollback sistemáticos por caminho.

### F23 — Natureza do parecer anterior

O parecer real de `@agent-auditor` sobre `70d56d4` permanece no corpo como evidência complementar. Os campos canônicos aguardam execução de `@code-review`, conforme o contrato de frontmatter e a matriz `revisores-r064`.

### Parecer canônico F23 em 2026-12-04

`@code-review`, instância independente `/root/canonical_code_review`, emitiu `PASS_WITH_WARNINGS` sobre `c4a42a46b882f8547bd9117e4c8bee9e5048c9aa`. N1: contratos.md autorizado. N2: oito unidades e campos da matriz, sem deslocamentos. N3: proprietário nominal sem comprovação explicitado.
