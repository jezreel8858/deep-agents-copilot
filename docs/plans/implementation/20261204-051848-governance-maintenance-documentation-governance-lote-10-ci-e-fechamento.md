---
title: CI por dependências e retirada da tolerância transitória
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
plan_ref: docs/plans/implementation/20261204-051848-governance-maintenance-documentation-governance-lote-10-ci-e-fechamento.md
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
rollback_plan: "Reverter individualmente mudanças do resolvedor e dos gatilhos, preservando o detector em relatório e os gates pré-existentes."
allowed_files:
  - tools/ci/resolve_scope.py
  - tests/governance_audit/test_ci_scope.py
  - .github/workflows/routing-quality-gate.yml
---

# Lote 10 — CI por dependências e retirada da tolerância transitória

## 1. Vínculo, estado e autorização

[Plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), frente T-06b. **Revisão e aprovação humanas registradas no chat em 2026-12-04.** Descoberta realizada em leitura. O preflight determinístico deste rascunho verifica a forma; parecer pré-HITL e aprovação devem corresponder à versão executada. A autorização cobre somente a allowlist deste lote.

## 2. Evidência de partida e dependências

DG-018 — CI já usa resolve_scope com parsing de diff name-status e Governance Sync. Precisa evidência de que os gatilhos cobrem todas as fontes de derivados, sem ampliar indiscriminadamente os jobs.

Lote 4 para baseline estruturado, Lotes 5 e 6 para escopo e blocos gerados. Regressão incremental pode ser preparada antes do saneamento; retirar tolerância provisória somente após resolver findings preexistentes e obter zero bloqueantes.

Fixar no início da execução o HEAD, hashes, estado preexistente de worktree e índice, e os contratos e consumidores em leitura. O SHA do frontmatter registra a referência usada nesta preparação; as medições específicas dos novos checks devem ser coletadas e registradas. Os lotes que compartilham caminhos devem validar o estado resultante do lote anterior antes da escrita.

## 3. Sequência de execução e evidências

Progresso: 2/2 tarefas executadas ou reconciliadas.

- [x] L10-01 — Modelar fonte canônica → derivados → job em cima das categorias existentes. Testar adição, alteração, exclusão, rename com ambas as pontas, mudança de categoria e alterações de conteúdo gerado. Cobrir catálogos, grafo, entrada de componentes, schemas, índices e topology inputs do Repo Map. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: CI e testes; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: tools/ci/resolve_scope.py; tests/governance_audit/test_ci_scope.py.
  - Dependências: seção 2.
  - `verification_command`: `python -m pytest -q tests/governance_audit/test_ci_scope.py`.
  - DoD e evidência esperada: Casos negativos e positivos mostram acionamento pertinente e preservação de jobs independentes.
  - Rollback: Reverter individualmente mudanças do resolvedor e dos gatilhos, preservando o detector em relatório e os gates pré-existentes.

- [x] L10-02 — Nos jobs comprovadamente afetados, ligar o relatório ao baseline versionado como registro de dívida temporária, bloquear findings novos ou agravados e reduzir o baseline quando resolvido. Retirar a tolerância com zero bloqueantes. Restringir o diff final aos jobs necessários; eliminar da allowlist efetiva os demais antes do Gate 2. Os workflows de subprojetos e auditoria são dependências de leitura e só entram em eventual delta de escopo. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: CI; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: .github/workflows/routing-quality-gate.yml.
  - Dependências: seção 2 e conclusão da tarefa anterior.
  - `verification_command`: `python -m tools.governance_sync --check`.
  - DoD e evidência esperada: Gate offline e reproduzível em Windows/Linux; nas fases de transição, baseline íntegro e sem adição silenciosa; no fechamento, zero bloqueantes com tolerância transitória removida.
  - Rollback: Reverter individualmente mudanças do resolvedor e dos gatilhos, preservando o detector em relatório e os gates pré-existentes.

## 4. Aceite e encerramento

CA-06, CA-08, CA-14, CA-15 e CA-16. Fechar somente após evidenciar CA-01 a CA-16, incluindo auditor independente quando exigido, métricas antes/depois e limitações por host. O relatório final depende dos resultados reais de todos os lotes.

Conferir o diff contra a allowlist literal, executar o preflight R-064 e registrar o checkpoint pré-HITL e o Gate 2 antes de alterar os alvos. Após a execução, registrar hashes, comandos e resultados e aguardar o parecer de conformidade pós-execução antes de marcar o lote concluído. Pendências de intervenção ficam no próprio plano.

## Execução parcial e condição de fechamento

A primeira tarefa foi executada. Mudanças em manifests do web, schemas e prompts que alimentam o inventário passaram a acionar também o job de governança. Regras de instructions e schemas canônicos acionam o job de governança sem disparar jobs independentes. O CI existente executa o check de documentação tanto em Windows quanto em Linux. Foram validados adição, alteração, exclusão, renomeação, mudanças nos derivados e preservação de fronteiras de jobs. As três suítes direcionadas passaram localmente com 72 testes.

O segundo passo fica pendente: o relatório ainda marca cobertura `PARTIAL`, a cobertura normativa e a classificação dos candidatos ainda não estão comprovadas, e a fila não tem baseline de severidade confirmado. O modo definitivo de regressão e a retirada da tolerância dependem de validação dos lotes anteriores. A execução real do CI remoto também permanece pendente.

## Parecer de Conformidade Pós-Execução (R-064)

Pendente de execução autorizada.

## Reconciliação de L10-02

O workflow `.github/workflows/routing-quality-gate.yml` executa `python -m tools.governance_sync --gate` em Windows e Linux. A regressão cobre sucesso quando a coleta tem apenas UNKNOWN e reprovação quando há violação confirmada; o gate rejeita argumentos de comparação de baseline. A comparação é informativa e reproduzível com `--report --compare-baseline`.

O [CI de roteamento do baseline](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47361543355) comprova a execução no commit `4040e6b`. O baseline contemporâneo tem contagens e snapshot. A reconstrução posterior está no Lote 4. O comportamento sem tolerância foi comprovado, e a condição documental do baseline inicial depende do tratamento de L04-02 e de parecer canônico.

### Parecer canônico F23 em 2026-12-04

`@code-review`, instância independente `/root/canonical_code_review`, emitiu `PASS_WITH_WARNINGS` sobre `c4a42a46b882f8547bd9117e4c8bee9e5048c9aa`. N1: workflow preservado. N2: gate estrito em Windows/Linux e comparação informativa comprovados. N3: fase transitória não demonstrada, lacuna histórica aceita sem tolerância atual.
