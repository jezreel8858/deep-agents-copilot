---
title: "Protocolo Estruturado de Recibo e Delta de Etapa (receipt + step_delta)"
status: "APPROVED"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-20261118-203500-receipt-step-delta-protocol"
session_id: "sess-20261118-203500-receipt-step-delta-protocol"
parent_plan_ref: "N/A — plano raiz"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: "PASS"
  author_ref: "governance-maintainer"
review_verdict: "PASS"
approved: true
author: "governance-maintainer"
plan_type: "governance"
created_at: "2026-11-18T20:35:00-03:00"
related_rules:
  - "R-003"
  - "R-042"
  - "R-051"
  - "R-059"
  - "R-064"
  - "R-068"
ssot_schema: ".github/skills/agent-contracts/references/receipt-step-delta-schema.yaml"
---

# Protocolo Estruturado de Recibo e Delta de Etapa (`receipt` + `step_delta`)

## 1. VisÃ£o Geral

Com a adoÃ§Ã£o do contrato `receipt` + `step_delta`, a centralizaÃ§Ã£o do schema em **Fonte Ãšnica de Verdade (SSOT YAML)** e a sincronizaÃ§Ã£o automatizada para todos os **63 agentes** e **24 prompts** mapeados, o ecossistema multi-agente substitui a passagem de contexto em prosa livre por um **pipeline determinÃ­stico, auditÃ¡vel e econÃ´mico em tokens**.

## 2. Ganhos Arquiteturais e Operacionais

| DimensÃ£o | Antes (Prosa Livre) | Agora (`receipt` + `step_delta`) | Impacto PrÃ¡tico |
| :--- | :--- | :--- | :--- |
| **Continuidade entre Etapas (`R-068` / `R-059`)** | O agente receptor (`N+1`) recebia um resumo textual genÃ©rico e precisava redescobrir arquivos e assinaturas via `ctx_batch` / `grep_search`. | O `agent-root` extrai `files_modified`, `files_created`, `exports_and_signatures` e `notes_for_next_step` e injeta no despacho seguinte. | Elimina turnos redundantes de descoberta e reduz consumo de tokens por pipeline. |
| **Janela de Contexto (`overflow_ref`)** | RefatoraÃ§Ãµes em lote com dezenas de arquivos inflavam o chat ou sofriam truncamento silencioso no handoff. | Teto rÃ­gido de **10 itens inline** por lista; excedentes sÃ£o indexados no `context-mode` MCP sob `wf:<trace>:delta:step-<n>`. | MantÃ©m o histÃ³rico do chat enxuto sem perda de inventÃ¡rio tÃ©cnico (*Claim-Check Pattern*). |
| **DetecÃ§Ã£o de *Plan Drift* (`R-064`)** | AderÃªncia a `allowed_files` dependia apenas de auditoria pÃ³s-execuÃ§Ã£o ou revisÃ£o humana. | Todo executor preenche `step_delta.plan_conformance` (`within_allowed_files` e `out_of_scope_files`). | Bloqueio imediato antes da prÃ³xima etapa com retorno ao `@agent-router` (`motivo: "plan_drift_detected"`). |
| **Paridade Executores vs. AnalÃ­ticos (`Score 0`)** | Agentes *read-only* / *advisory* nÃ£o possuÃ­am formato estruturado padrÃ£o para repassar contratos e regras descobertas. | Suporte nativo a `mode: mutation` e `mode: readonly_analysis` no mesmo schema YAML. | Fluxo uniforme entre descoberta (`@business-rules-extractor`, `@tech-solution-architect`) e execuÃ§Ã£o. |
| **SSOT e SincronizaÃ§Ã£o (`R-003` / `R-055`)** | Blocos YAML duplicados em mÃºltiplos `.md` e cabeÃ§alhos duplicados nos templates. | Schema Ãºnico em `receipt-step-delta-schema.yaml` e propagaÃ§Ã£o via `sync_execution_protocol.py --apply`. | Zero deriva documental (`0 drift` validado em 63 agentes e 24 prompts). |
| **Auditoria Automatizada (`pytest`)** | ValidaÃ§Ã£o contratual dependia de *parsing* frÃ¡gil de texto livre em Markdown. | Contrato formalizado em YAML versionado e estruturado. | Base pronta para validaÃ§Ã£o determinÃ­stica em CI (`tests/governance_audit/`). |

## 3. Artefatos Alterados e Sincronizados

- **Contrato CanÃ´nico (SSOT):** `.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml`
- **Orquestrador e Regras Globais:**
  - `.github/agents/agent-root.agent.md`
  - `.github/copilot-instructions.md`
  - `.github/agents/workflows/invariantes-e-protocolos.md` (Â§ 4.2â€“4.3)
- **Skills de GovernanÃ§a:**
  - `.github/skills/agent-contracts/SKILL.md` (Â§ 4.1)
  - `.github/skills/handoff-governance/SKILL.md` (Â§ 4.1)
- **Templates Higienizados:**
  - `.github/agents/templates/agent-template.md`
  - `.github/agents/templates/operational-agent.md`
  - `.github/agents/templates/research-agent.md`
- **SincronizaÃ§Ã£o Transversal:**
  - `tools/agent_protocol_sync/_execution-protocol-fragment.md` (propagado via `python tools/agent_protocol_sync/sync_execution_protocol.py --apply` e validado com `--check`).

## 4. PrÃ³ximo Passo Recomendado

- Adicionar suÃ­te de regressÃ£o determinÃ­stica em `tests/governance_audit/` para validar a integridade estrutural do `receipt-step-delta-schema.yaml`, o limite `max_inline_items: 10` e a paridade de referÃªncias entre `agent-root.agent.md`, `invariantes-e-protocolos.md` e as skills de contrato.
