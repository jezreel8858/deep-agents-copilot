---
status: DRAFT
approved: false
author: '@copilot'
plan_type: governance
created_at: '2026-12-02'
related-planning-doc: docs/plans/governance/20261202-010338-governance-maintenance-consolidacao-agents-onda-0.md
baseline_commit: 5095bbc82916ef75c78ab66beaf5c244e2297f21
tier: full
review_verdict: PENDING
review_tier1: PENDING
review_rounds: 0
reviewer: null
post_exec_review_verdict: null
post_exec_reviewer: '@agent-auditor'
post_exec_reviewed_at: null
session_id: sess-20261202-010338-consolidacao-onda-0
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-governance-consolidacao-agents-onda-0-20261202-010338
parent_plan_ref: docs/plans/governance/20261202-010338-governance-maintenance-consolidacao-agents-onda-0.md
intencao_plano: mutacao
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: '@copilot'
# allowed_files: consumidores reais dos nomes removidos (scan do worktree em 2026-12-02,
# excluídos docs/plans, tmp e changelog) + destinos + artefatos novos declarados nas tarefas.
allowed_files:
  - docs/plans/governance/20261202-060500-governance-maintenance-consolidacao-agents-onda-5.md
  - .a2a/agentcards/agentcards.index.json
  - .github/agents/README.md
  - .github/agents/catalog.yaml
  - .github/agents/routing-graph.yaml
  - .github/agents/workflows.md
  - .github/skills/.index.json
  - AGENTS.md
  - README.md
  - consolidar-agents-14.enxuto.md
  - docs/architecture/**
  - docs/guides/**
  - docs/repo-map.md
  - model-allowlist.yaml
  - model-profiles.yaml
  - tests/governance_audit/test_consolidacao_orfaos.py
---

# Consolidação do catálogo de agents — Onda 5 (limpeza e auditoria final)

Plano pai: Onda 0. Executa depois das Ondas 1–4 (com ou sem todas as remoções).

## 1. Escopo

Fechar o épico sem remover nenhum agent novo: referências órfãs, contagens e diagramas, syncs, instruction budget, auditoria final e relatório consolidado. Histórico (planos concluídos, changelog, recibos) não é reescrito.

## 2. Tarefas

| ID | Tarefa | Executor | Verificação |
|---|---|---|---|
| T-01 | Sensor de órfãos estrito para todos os removidos (sem `xfail`); corrigir o que restar | @test-engineer + @governance-maintainer | `test_consolidacao_orfaos.py` verde |
| T-02 | Contagens e diagramas (README, AGENTS.md, `.github/agents/README.md`, `docs/repo-map.md`, `docs/architecture`, `docs/guides`) via sync canônico | @docs-engineer | `python -m tools.governance_sync --check` |
| T-03 | Regenerar agentcards e índice; conferir `model-profiles.yaml` e `model-allowlist.yaml` sem agent inexistente | @developer | suítes gateway/runner; schema de agentcard |
| T-04 | Instruction budget antes/depois do épico (soma de linhas de `.agent.md` + skills tocadas) | @agent-auditor | `test_instruction_budget.py`; tabela no relatório |
| T-05 | Auditoria pós-execução do épico (Evidence Gate) | @agent-auditor | parecer anexado |
| T-06 | Relatório final (§10 do prompt enxuto): agents finais e motivo dos mantidos, ferramentas antes/depois, D4 por onda, testes, consumidores runtime migrados, riscos residuais, veredito | @docs-engineer | este plano |
| T-07 | Marcar `consolidar-agents-14.enxuto.md` como concluído (ou arquivar) e status dos planos das ondas | @docs-engineer | — |

## 3. Verificação

```bash
python -m pytest tests/governance_audit tests/operational_flow tests/routing_unit tests/routing_gate tests/evals -q --tb=short 2>&1 | tail -15
(cd tools/headless-governance-runner && python -m pytest -q --tb=short tests 2>&1 | tail -5)
(cd deploy/local-chat-gateway && python -m pytest -q --tb=short tests 2>&1 | tail -5)
python -m tools.governance_sync --check
python -m tools.agent_protocol_sync --check
```

## 4. Rollback

Sem remoções nesta onda: reverter só as edições de documentação/contagem a partir do commit-base da onda.

## 5. Pronto quando

Zero referência operacional órfã; syncs e Tier 1 verdes; budget igual ou menor que o inicial; auditoria final registrada; relatório consolidado com o número final de agents (14 é alvo, não critério).

## Parecer do Revisor Cético Pré-HITL (R-064)
_Pendente: `@plan-critic` não executado (subagentes vetados pelo usuário nesta sessão). Gate HITL do usuário é obrigatório antes de executar._
