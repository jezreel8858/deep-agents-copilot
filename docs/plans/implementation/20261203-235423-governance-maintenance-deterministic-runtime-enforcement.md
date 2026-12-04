---
title: "Deterministic Runtime Enforcement — hooks de sequência"
status: APPROVED
approved: true
author: '@codex'
plan_type: implementation
tier: light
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
created_at: '2026-12-03'
date: '2026-12-03'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-20261203-235423-deterministic-runtime-enforcement
session_id: sess-deterministic-runtime-enforcement
plan_ref: docs/plans/implementation/20261203-235423-governance-maintenance-deterministic-runtime-enforcement.md
parent_plan_ref: docs/plans/governance/20261203-233325-deterministic-runtime-enforcement.md
related-planning-doc: docs/plans/governance/20261203-233325-deterministic-runtime-enforcement.md
baseline_commit: 422ed95803e67f5f57b1c2f9effb52a3944b54c1
rollback_plan: "Reverter o commit produtivo e revalidar a configuração de hooks."
allowed_files:
  - .github/hooks/context-mode.json
  - .github/hooks/ctx-sequence-guard.sh
  - .github/hooks/ctx-sequence-guard.ps1
  - .github/hooks/ctx-sequence-reset.sh
  - .github/hooks/ctx-sequence-reset.ps1
  - .github/hooks/README.md
  - tests/governance_audit/test_sync_execution_protocol_invariants.py

---

# Deterministic Runtime Enforcement — plano executivo

O usuário aprovou o plano vinculado e autorizou implementar e abrir o PR. A revisão direta confirmou que o lote preserva as entradas de hook existentes, o limiar de sequência vigente, o processamento de receipts e o ponto de decisão de autorização. A extensão de estado é limitada a eventos com identidade explícita no envelope do host. A avaliação depende de evidência por host. A semântica nativa de IntelliJ, slash prompts e subagentes segue como checkpoint externo e conserva guidance. Os contratos documentados são referência para fixtures e para os formatos aceitos. Não há invocação de agentes nesta execução.

| Tarefa | Território | Critério de aceite |
|---|---|---|
| T-01 | Guardas e resets Bash e PowerShell | Eliminar registro de payload. Isolar sequência por sessão do host e diretório do hook. Usar operação atômica, preservar o corte e o reset em ferramenta intermediária, degradar quando faltarem fatos ou estado confiável. |
| T-02 | context-mode.json e README de hooks | Encaminhar o envelope ao reset. Emitir diagnóstico sanitizado quando houver indisponibilidade. Preservar registro dos callbacks e comportamentos críticos. |
| T-03 | Teste de invariantes de protocolo | Exercitar formato camelCase e snake_case, sessões, workspaces, concorrência, reset, batch, ausência de identidade, JSON inválido, erro de estado, falta de dependência e script ausente. |
| T-04 | Verificações e PR | Executar a suíte afetada e verificações de CI, publicar branch própria para develop e acompanhar os checks. Registrar limitações de host e estado da entrega. |

## Riscos, segurança e rollback

Payload sem identidade confiável, ambíguo ou inválido aciona degradação observável pelo canal aceito. O identificador do host é validado e transformado em hash antes de compor o caminho. Os logs locais do guard só recebem códigos fixos. Nenhuma mudança em Kernel, Budget, retry de timeout, autorização, skills, receipts ou telemetria do Gateway foi justificada pelo diagnóstico. O teste de contrato não homologa a IDE. Se uma regressão exigir rollback, reverter o lote por commit e repetir a verificação no host afetado. O estado legado permanece segregado do formato de marcadores novos.
