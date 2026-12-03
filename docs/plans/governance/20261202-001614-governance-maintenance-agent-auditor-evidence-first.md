---
status: REVIEW_PENDING
approved: true
approved_by: usuário
approved_at: '2026-12-02'
approval_note: Aprovação explícita no chat (ask_questions) para executar as Ondas 1–5; sem @plan-critic por veto do usuário a subagentes.
author: '@copilot'
plan_type: governance
created_at: '2026-12-02'
related-planning-doc: N/A
baseline_commit: 368c69857f52f48d8fce252e9b310d9b535376d0
baseline_worktree: "M .config/idea_mcp.json (alteração do usuário, fora de escopo, preservada)"
review_verdict: PENDING
review_tier1: PASS
review_rounds: 0
reviewer: null
post_exec_review_verdict: null
post_exec_reviewer: '@agent-auditor'
post_exec_reviewed_at: null
session_id: sess-20261202-001614-auditor-evidence-first
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-governance-auditor-evidence-first-20261202-001614
parent_plan_ref: N/A — plano raiz
intencao_plano: hibrido
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: '@copilot'
allowed_files:
  - docs/plans/governance/20261202-001614-governance-maintenance-agent-auditor-evidence-first.md
  - .github/agents/agent-auditor.agent.md
  - .github/skills/governance-audit-patterns/SKILL.md
  - .github/skills/governance-audit-patterns/references/smells-catalog-detailed.md
  - .github/skills/governance-audit-patterns/references/plan-template-governance.md
  - .github/skills/governance-audit-patterns/references/evidence-gate.md
  - .github/agents/workflows/workflow-governance-maintenance.md
  - tools/agent_protocol_sync/_execution-protocol-fragment.md
  - tools/agent_protocol_sync/sync_execution_protocol.py
  - .github/agents/*.agent.md   # somente regeneração do bloco <execution_protocol> pelo sync (T1.2)
  - .github/prompts/*.prompt.md   # emenda pós-aprovação: prompts COMPUTE_READONLY regenerados pelo mesmo sync (T1.2)
  - .github/agents/evals/auditor-evidence-cases.yaml
  # emenda Q1 aprovada no chat: cláusula afirmativa de mutação em peers COMPUTE_READONLY e template de origem
  - .github/agents/codegraph-engine.agent.md
  - .github/agents/ddd-bounded-context-mapper.agent.md
  - .github/agents/performance-agent.agent.md
  - .github/agents/refactor-planner.agent.md
  - .github/agents/tech-solution-architect.agent.md
  - .github/agents/templates/research-agent.md
  - tests/governance_audit/test_agent_guardrails_regression.py
  - tests/governance_audit/test_auditor_evidence_contract.py
  - tests/governance_audit/test_sync_execution_protocol_invariants.py   # emenda: sensor acoplado a T1.2 codificava ctx_execute = mutação
  - tests/governance_audit/fixtures/auditor_findings/**
  - tests/evals/test_auditor_evidence_evals.py
  - tools/governance_audit_findings/**   # somente se T4.1 comprovar ausência de validador reutilizável
  - CHANGELOG.md
---

# Evolução do agent-auditor para Evidence-First Governance Audit

> Execução sem `@agent-router`/subagentes por decisão explícita do usuário no chat (2026-12-02). Autor do plano: Copilot (raiz). Gate HITL: aprovação deste arquivo.

## 1. Escopo e achados revalidados (snapshot `368c698`)

| ID | Status | Severidade | Evidência (snapshot) | Critério |
|---|---|---|---|---|
| A01 | CONFIRMED | HIGH | `agent-auditor.agent.md:25` ("leituras e modificações"); `:164` ("Execute mutações em lote atômico") | Score 0 / COMPUTE_READONLY (`agency-score-matrix.md:13,36`; `test_ctx_execute_capability_profile.py:60`) |
| A01-RCA | CONFIRMED | HIGH | `tools/agent_protocol_sync/_execution-protocol-fragment.md:20` injeta "Pós-Mutação" em todo agent (≥15 ocorrências, incl. Score 0) sem resolução por perfil; `sync_execution_protocol.py:163` já resolve só a cláusula de consolidação | R-055 Q0 |
| A02 | CONFIRMED | MEDIUM | "2.1 a 2.33 (e 2.34)" em `:20,:55,:84,:104`; skill já contém 2.35 (`SKILL.md:157`) | Hardcoded Normative Range Coupling |
| A03 | CONFIRMED | MEDIUM | Agent: Bloqueador/Alto/Sugestão (`:61,:84-88,:113,:131`); skill: CRITICAL/HIGH/MEDIUM/LOW (`SKILL.md:157`); catálogo detalhado: Alta/Bloqueador (`smells-catalog-detailed.md:184,194,231`) | Taxonomia única |
| A04 | DISMISSED (provisório) | — | Matriz Score 0 proíbe tools de edição (`agency-score-matrix.md:36`), não `ctx_execute`; skill e teste classificam o auditor como COMPUTE_READONLY. Revalidar `ctx_index` em T1.5 | Sem contradição material identificada |
| A05 | CONFIRMED | MEDIUM | "limiar de 5 arquivos" em `agent-auditor:58,:110` e `smells-catalog-detailed.md:459` vs "Limiar >= 2" (`agent-auditor:158`, R-059) | Critério obsoleto induz falsa violação |
| A06 | CONFIRMED (precedência a fixar em T1.6) | MEDIUM | `agent-auditor:136` ("DEVE emitir o plano"); `workflow-governance-maintenance.md:61` e `plan-template-governance.md` ("ou @governance-maintainer"); `copilot-instructions.md` §1.1 ("@docs-engineer materializador único") | R-064/R-065 |
| A07 | CONFIRMED (gap de sensor) | MEDIUM | `test_agent_guardrails_regression.py:104` não detectou A01 (linhas 25/164 coexistem com teste verde) | R-055 Q3 / análise de escape |

Nenhuma OPPORTUNITY está incluída como tarefa corretiva. As Ondas 2–4 são **evolutivas por solicitação explícita do usuário**.

## 2. Diagnóstico Forense (Q0)

| Dimensão | Análise |
|---|---|
| Origem upstream | Fragmento `_execution-protocol-fragment.md:20` (A01); texto manual com intervalo fixo e taxonomia herdada de `code-review-patterns` (A02/A03); revisões assíncronas de R-046→R-059 não propagadas (A05); template/workflow divergentes do SSOT (A06) |
| Escape | Teste Score 0 verifica tools proibidas e marcadores, não cláusulas afirmativas de mutação; não há sensor de intervalo de smells nem de taxonomia de severidade |
| Neutralização na fonte | T1.2 (sync por perfil), T1.3 (descoberta dinâmica), T4.2 (sensores) |

## 3. Plano em lote (Plan-Then-Batch)

### Onda 1 — Consistência normativa
- **T1.1** Remover `:25` "modificações" e reescrever como "inspeções/leituras read-only" no auditor.
- **T1.2** Condicionar a cláusula "Pós-Mutação" no fragmento/sync: emitir só para COMPUTE_MUTATE; para COMPUTE_READONLY/GATHER_ONLY emitir variante "Pós-Leitura: nenhuma mutação; reportar evidências". Rodar `python -m tools.agent_protocol_sync` (ou entrypoint vigente) e revisar o diff de cada agent regenerado (Q1 por grupo homogêneo de perfil).
- **T1.3** Substituir intervalos fixos por "todas as categorias `### 2.N` presentes em `governance-audit-patterns/SKILL.md` § 2 (descoberta dinâmica; IDs não necessariamente consecutivos)".
- **T1.4** Taxonomia única CRITICAL/HIGH/MEDIUM/LOW no auditor e no catálogo detalhado; alias documentado na skill: Bloqueador→CRITICAL, Alto/Alta→HIGH; "Sugestão" deixa de ser severidade (vira OPPORTUNITY).
- **T1.5** Alinhar limiar de batching a ">= 2" (R-059) no auditor e em `smells-catalog-detailed.md:459`; confirmar necessidade de `ctx_index` (overflow R-068) e registrar justificativa.
- **T1.6** Fixar precedência do materializador lendo CLAUDE.md (R-064); alinhar `agent-auditor:136`, workflow:61 e template para "auditor emite o plano estruturado; persistência pelo materializador canônico via router". Não alterar estados do workflow.

### Onda 2 — Evidence-First (skill, Progressive Disclosure)
- **T2.1** Nova reference `governance-audit-patterns/references/evidence-gate.md`: gate E1–E9 (finding: E1–E7+E9; recomendação: +E8), hierarquia de evidências, contraprova (10 perguntas, proporcional), gate N1–N8, Freshness (SHA + hash quando há working tree sujo; 8 estados de teste), controle de vieses, classificações CONFIRMED/UNKNOWN/DISMISSED/OPPORTUNITY, status de auditoria FINDINGS_CONFIRMED/NO_FINDINGS/PARTIAL/INCONCLUSIVE/BLOCKED, fingerprint lógico (critério+artefato+natureza).
- **T2.2** SKILL.md: ponteiro curto (≤ 10 linhas) para a reference; sem duplicar plan-critic nem confidence-fallback-policy.

### Onda 3 — Contrato e integração
- **T3.1** Auditor: substituir "Formato de Saída" por tabela de findings estendida (campos condicionais aceitam `N/A — <motivo>`/`UNKNOWN`), `audit_status` e "Escopo verificado / Limitações"; NO_FINDINGS e UNKNOWN não geram plano; findings extensos por referência `ctx_index` (R-068 overflow), reusando `receipt`+`step_delta` (`agent-contracts` §4.1) sem novo schema concorrente.
- **T3.2** Pós-execução (5b): veredito só com N1–N3 + evidências válidas do snapshot; ausência de evidência → `FAIL`/escalonamento existente (sem novo enum); proibido introduzir preferências fora do plano.
- **T3.3** Auditor deve caber em ≤ 460 linhas (orçamento atual 193); meta ≤ 230.

### Onda 4 — Blindagem
- **T4.1** Verificar reúso (`tests/operational_flow/test_stop_hook_receipt_validator.py`, `tools/headless-governance-runner`); só então criar validador mínimo puro-Python sem dependências.
- **T4.2** Testes T01–T21 em `test_auditor_evidence_contract.py` com fixtures positivas/negativas; estender `test_score_0_read_only_guardrails` para cláusulas afirmativas de mutação em todos os Score 0 (T16/T17); sensor de intervalo fixo de smells e de taxonomia (T12/T14/T15).
- **T4.3** `auditor-evidence-cases.yaml` com EVAL-01..18 sintéticos + `test_auditor_evidence_evals.py` validando schema/expected; protocolo manual reproduzível na IDE. Relatório distinguirá validação de fixture de execução real do agente.

### Onda 5 — Simplificação
- **T5.1** Remover duplicações introduzidas; rodar instruction budget; CHANGELOG.

## 4. Alternativas rejeitadas
- Novo agente validador de findings ou nova skill "evidence-gate" (duplicação; viola R-038/§32).
- Remover `ctx_execute` do auditor (quebra `test_ctx_execute_capability_profile.py` e perfil COMPUTE_READONLY vigente sem evidência de ganho).
- Corrigir A01 só no auditor (sync reintroduz).

## 5. Reúso sistêmico (R-055)
Q0 §2 · Q1 agents regenerados por perfil (T1.2) · Q2 fragmento/template (T1.2/T1.6) · Q3 T4.2.

## 6. Verificação, rollback e pronto
- `pytest tests/governance_audit/ -q --tb=short`; `pytest tests/evals -q --tb=short`; `python -m tools.governance_sync --check`; `git --no-pager diff --stat` ⊆ `allowed_files`.
- Rollback: `git checkout -- <allowed_files>` (sem tocar `.config/idea_mcp.json`).
- Pronto: critérios §35 do pedido; nenhuma regressão nos testes existentes; sem afrouxar asserts.

## 7. Resultado da execução (2026-12-02)

- **T1.1–T1.6**: aplicadas. Desvios: T1.2 omite a cláusula de mutação em COMPUTE_READONLY, sem criar a variante "Pós-Leitura" (o protocolo read-only já a cobre). T1.4 usa aliases legados na skill em vez de reescrever cerca de 30 linhas do catálogo detalhado. A04 continua DISMISSED. A06 foi resolvido no template e no workflow, porque o auditor já citava `@docs-engineer`.
- **Emendas Q1, aprovadas no chat**: 5 peers COMPUTE_READONLY e o template `research-agent.md`. `business-rules-extractor` ficou UNKNOWN (tem `get_errors` e não há prova de perfil). O sensor acoplado `test_sync_execution_protocol_invariants.py` foi atualizado: ele tratava todo `ctx_execute` como mutação.
- **T2–T4**: `references/evidence-gate.md`; `tools/governance_audit_findings/validate_findings.py` (stdlib, sem dependências); `test_auditor_evidence_contract.py` (T01–T20 com fixtures positivas e negativas em um mini-repositório sintético); `auditor-evidence-cases.yaml` com EVAL-01..18 e `test_auditor_evidence_evals.py` (apenas schema; **nenhum eval foi executado contra o modelo**).
- **Tier 1**: `pytest tests/governance_audit tests/evals` → 1218 passed, 5 xfailed, 1 failed. A falha é `test_export_bundle::test_bundle_copilot_distribui_mcp_consultivo_para_ambos_os_hosts`, causada pela alteração local do usuário em `.config/idea_mcp.json` (separador `\\`); ela passa no worktree de `HEAD`. `governance_sync --check`: drift 0. `sync_execution_protocol --check`: drift 0. Instruction budget: aprovado (auditor com 205 linhas, limite 460).

## Parecer do Revisor Cético Pré-HITL (R-064)
- Tier 1: PENDING · Tier 2: não executado (subagentes vetados pelo usuário) — limitação declarada.

## Parecer de Conformidade Pós-Execução (R-064 / § 10.9)
- Post-Exec Review Verdict: PENDING
