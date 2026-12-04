---
title: Verificação documental em modo de relatório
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

### F23 — Natureza do parecer anterior

O parecer real de `@agent-auditor` sobre `70d56d4` permanece no corpo como evidência complementar. Os campos canônicos aguardam execução de `@code-review`, conforme o contrato de frontmatter e a matriz `revisores-r064`.

## Reconstrução posterior de L04-02

Reexecução em clone isolado no commit `9f553b93bcd9255e6187af29a4f68bba41d5b156` com `python -X utf8 -B -m tools.governance_sync --report`. Encontrou 300 documentos, 14 UNKNOWN e cobertura PARTIAL no snapshot `82b0202e4db65a143473caf88c489702b437b7d52be9a2ae1df45c24fe221010`. O recibo contemporâneo registrou 306 documentos, 21 candidatos e snapshot `fa5d489d79dd514a798d8f24ddc048b9d82be87b80ac9c2b2bc061b1626e9dcc`. São coletas distintas. A saída reconstruída não declara severidade, dono, prazo ou lote de saneamento. A correspondência individual do recibo contemporâneo segue sem evidência.

| ID reconstruído | Tipo e localização | SHA-256 da evidência | Estado |
|---|---|---|---|
| `2af1dab2cad4c3d2544b7621a5c056b70365067511ad4a97e883e535204824e1` | unresolved_relative_link em `.github/skills/refactoring-planning-patterns/references/modo-ddd.md:11` | `5e7c0297225f6d130b5aa01442b7d942187058e49ea98d909a075f9634e5b2bd` | UNKNOWN |
| `54f13fe1a9e6f6c55cc0acbcb6d62758c1a7a850b210153fe80b757641d92443` | unresolved_relative_link em `.github/skills/specialist-hybrid-advisory-implementation-patterns/references/modo-database.md:21` | `889c29dc5b07d9104ef264421c8aa5794def77f5ee7a6dbedf5f3825ad3efe87` | UNKNOWN |
| `626024e2b3b7511925c832a4a0822f31ec7450208121752808c54ea2db56d00f` | unresolved_relative_link em `.github/instructions/README.md:7` | `75f47ba816f323b5a6d22415fa1953de1051815f49e1f9b3e1e2670af4735ea3` | UNKNOWN |
| `62f37674b8304d0d0322d041288013c55d7706aa3d3035b11ae5c7d8a57aee87` | unresolved_relative_link em `.github/skills/code-tracing/references/modo-triage.md:109` | `7d6e1a47f9199ca2c471d6f96f011d8c9233907c7a04233677c654a8f9e5fe65` | UNKNOWN |
| `6f3a87be50ebb074905530e0001620ce2fe4ec0366de294fe576b30e49042d3b` | unresolved_relative_link em `.github/skills/code-tracing/references/modo-triage.md:29` | `7d6e1a47f9199ca2c471d6f96f011d8c9233907c7a04233677c654a8f9e5fe65` | UNKNOWN |
| `77f7d03630b98287158c6bb3f7ef87da5db51ae3f60780351a9f214c57d71b3d` | tracked_generated_artifact em `deploy/local-chat-gateway/src/local_chat_gateway.egg-info/requires.txt` | Ausente na coleta | UNKNOWN |
| `78525727c3362f67796355499bc70abbbbeb9f17ed4887137e86aa6376bf983f` | tracked_generated_artifact em `deploy/local-chat-gateway/src/local_chat_gateway.egg-info/SOURCES.txt` | Ausente na coleta | UNKNOWN |
| `99a229ea60cc1b3fafff27c5ff981965f2fd759771c172a045994e582ad590c7` | tracked_generated_artifact em `deploy/local-chat-gateway/src/local_chat_gateway.egg-info/PKG-INFO` | Ausente na coleta | UNKNOWN |
| `bbb8e4b009464400b9fc47bb42f7b2d7fb03e91a34901d172aba504c9d097daa` | unresolved_relative_link em `.github/skills/business-rules-governance/references/modo-business-rules.md:68` | `734a7beb16ea1b074fc02bee62960724a643bafe3bda431651f2e21b4e29bac4` | UNKNOWN |
| `be1901d7f8b222be0e29ed8f0f70e19e2e985f9775cb843526903065d769a9d3` | unresolved_relative_link em `.github/skills/project-scanner/references/modo-binding.md:11` | `55b29ced74df97e0973865d8ded83059a40d7e8f2d73f026e3395e92cc83f9ec` | UNKNOWN |
| `c8a5bcd3c76152947251f4841e98ac162aff0de4ca2d206945b5b3d36aa4d9b5` | unresolved_relative_link em `.github/skills/code-tracing/references/modo-triage.md:25` | `7d6e1a47f9199ca2c471d6f96f011d8c9233907c7a04233677c654a8f9e5fe65` | UNKNOWN |
| `d4ec51119bfc1b46a2d7e00cfadef713f373bf459a4d233074549b26a4f038fa` | tracked_generated_artifact em `deploy/local-chat-gateway/src/local_chat_gateway.egg-info/dependency_links.txt` | Ausente na coleta | UNKNOWN |
| `e5609c5a1a2a532680a8491fd59a8a79a3780b104bed38979fd4b8394080d7a2` | tracked_generated_artifact em `deploy/local-chat-gateway/src/local_chat_gateway.egg-info/top_level.txt` | Ausente na coleta | UNKNOWN |
| `fdecd3b47098bfb24617ba4109c21deddf9f75f4a2b66983c3927e82d460f5cd` | unresolved_relative_link em `.github/skills/task-decomposition-patterns/references/modo-solution.md:67` | `c3b663776f2d91f7deedc3f7b19818c0393b920ba9f7c016ea35f582aa25af61` | UNKNOWN |

O solicitante declarou “Aceito a lacuna histórica documentada” em 2026-12-04, com os 14 registros reconstruídos separados do recibo contemporâneo de 21 candidatos. A reconstrução não é usada pelo gate definitivo como tolerância.

### Parecer canônico F23 em 2026-12-04

`@code-review`, instância independente `/root/canonical_code_review`, emitiu `PASS_WITH_WARNINGS` sobre `c4a42a46b882f8547bd9117e4c8bee9e5048c9aa`. N1: registro do próprio lote. N2: 14 achados reconstruídos, com recibo contemporâneo distinto de 21 candidatos. N3: aceite humano explícito da lacuna histórica, preservando o gate sem tolerância.
