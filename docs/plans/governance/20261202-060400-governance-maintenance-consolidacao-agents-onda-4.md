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
  - docs/plans/governance/20261202-060400-governance-maintenance-consolidacao-agents-onda-4.md
  - .a2a/agentcards/agentcards.index.json
  - .a2a/agentcards/security-reviewer.agentcard.json
  - .github/agents/README.md
  - .github/agents/agent-router.agent.md
  - .github/agents/catalog.yaml
  - .github/agents/code-review.agent.md
  - .github/agents/compliance-guardrails.agent.md
  - .github/agents/devops-engineer.agent.md
  - .github/agents/evals/casos-roteamento.yaml
  - .github/agents/evals/evolucao-pares.yaml
  - .github/agents/evals/synthetic/**
  - .github/agents/routing-graph.yaml
  - .github/agents/security-reviewer.agent.md
  - .github/agents/tech-solution-architect.agent.md
  - .github/agents/workflows.md
  - .github/agents/workflows/invariantes-e-protocolos.md
  - .github/agents/workflows/pipeline-templates.json
  - .github/agents/workflows/workflow-bug-fix.md
  - .github/agents/workflows/workflow-dependency-vulnerability-remediation.md
  - .github/agents/workflows/workflow-feature-development.md
  - .github/agents/workflows/workflow-framework-migration.md
  - .github/agents/workflows/workflow-refactoring.md
  - .github/agents/workflows/workflow-release-readiness.md
  - .github/agents/workflows/workflow-technical-analysis.md
  - .github/skills/.index.json
  - .github/skills/README.md
  - .github/skills/agent-contracts/references/detailed-patterns-and-examples.md
  - .github/skills/agent-safety-guardrails/references/agency-score-matrix.md
  - .github/skills/code-review-patterns/SKILL.md
  - .github/skills/governance-audit-patterns/references/smells-catalog-detailed.md
  - .github/skills/governance-factory-patterns/references/workflow-invariants.md
  - .github/skills/plan-conformance-patterns/SKILL.md
  - .github/skills/security-review-patterns/SKILL.md
  - README.md
  - deploy/local-chat-gateway/tests/unit/test_agent_catalog.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
  - deploy/local-chat-gateway/tests/unit/test_telemetry.py
  - docs/architecture/AI_GOVERNANCE_DOCUMENTATION_GUIDE.md
  - docs/architecture/APPLICATION_SECURITY_GUIDE.md
  - docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md
  - docs/architecture/BLUEPRINT_AGENT_OBSERVABILITY.md
  - docs/guides/roteiro-teste-host-agent-root.md
  - docs/guides/synth-routing-eval-copilot-sdk-guide.md
  - model-profiles.yaml
  - tests/evals/agent_parity_cases.yaml
  - tests/governance_audit/test_agent_guardrails_regression.py
  - tests/governance_audit/test_consolidacao_orfaos.py
  - tests/governance_audit/test_ctx_execute_capability_profile.py
  - tests/governance_audit/test_model_allowlist_governance.py
  - tests/governance_audit/test_r065_severity_guard.py
  - tests/model_profiles/test_security_hardening.py
  - tests/operational_flow/casos-workflows.yaml
  - tests/operational_flow/test_operational_workflows.py
  - tests/operational_flow/test_stop_hook_receipt_validator.py
  - tests/operational_flow/test_workflow_trajectories.py
  - tools/agent_protocol_sync/protocol_roles.json
  - tools/context-insight-visualizer/generator/extractor.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC03_intent_drift_trigger.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py
  - tools/headless-governance-runner/tests/routing_unit/test_smoke_end_to_end.py
  - tools/headless-governance-runner/tests/routing_unit/test_workflow_spec_gatilhos.py
---

# Consolidação do catálogo de agents — Onda 4 (security-reviewer, sob D1)

Plano pai: Onda 0. Depende da Onda 1 (modos do code-review).

## 1. Escopo

| Removido | Destino | Modelo origem → destino | Condição |
|---|---|---|---|
| security-reviewer | code-review:security | **Grok 4.7 → Gemini 4 Hydrogen** | **D1**: só sai com paridade em todos os cenários críticos no modelo do destino |

Resultado válido: 0 ou 1 removido. Sem paridade, o agent permanece e o relatório registra.

## 2. Evidência de partida

- 86 arquivos citam o nome (56 fora de evals sintéticos); 7 workflows o usam, incluindo revisão de segurança obrigatória por risco.
- Runtime: gateway (3 testes), runner (4 testes de roteamento), `protocol_roles.json`, visualizer, agentcard + índice, `model-profiles.yaml`.
- Diferença de modelo é a única razão de independência hoje entre revisão geral e de segurança.

## 3. Desenho

- Modo `security` no code-review com security-review-patterns (OWASP Top 10:2025, ASVS 5.0, LLM/Agentic, SCA/CVE, secret scanning). Sem ferramentas novas.
- **Independência (§6 do prompt enxuto):** workflows que exigem revisão geral **e** de segurança continuam com duas invocações separadas, recibos e vereditos separados. O relatório registra que, com o mesmo modelo, não há mais independência de modelo — risco aceito só se a paridade passar.
- Gatilhos de risco que tornam o modo `security` obrigatório ficam no workflow (não no julgamento do code-review).

## 4. Tarefas

| ID | Tarefa | Executor | Verificação |
|---|---|---|---|
| T-01 | Casos D4 de segurança: no mínimo 5 (SQL injection, authz quebrada, dependência com CVE, segredo em código, prompt injection em agent) + 1 negativo (diff seguro) | @arch-advisor + revisão humana | `test_agent_parity_cases.py` |
| T-02 | Baseline `--wave 4` com `model_map` real (Grok 4.7 / Gemini 4 Hydrogen) | humano + runner | resultado colado |
| T-03 | Modo `security` no code-review + catálogo + alias | @governance-maintainer | `test_catalog_modes.py` |
| T-04 | Workflows: etapa de segurança → `@code-review` `modo_revisao: security`, invocação separada | @governance-maintainer | operational_flow + routing_* |
| T-05 | Migrar consumidores `.github/**`, docs e runtime | @governance-maintainer / @docs-engineer / @developer | Tier 1 + suítes gateway/runner |
| T-06 | Paridade pós-migração: todos os cenários PASS → remover; qualquer FAIL → reverter T-03..T-05 e manter | humano + @governance-maintainer | 6/6 PASS ou agent mantido |
| T-07 | Syncs, budget, relatório | @governance-maintainer | §Verificação |

## Paridade D4 (gate de remoção)

- Casos em `tests/evals/agent_parity_cases.yaml` (wave: 4), mínimo 3 por agent, autocontidos e com vocabulário neutro de rubrica (lição da Onda 0: cláusulas presas ao vocabulário de um agent geram BASELINE_WEAK falso).
- Antes da migração (lacuna): `--wave 4`. Depois da migração, com o agent original ainda no worktree: mesma execução; agent removido só com 3/3 PASS.
- `model_map` preenchido com os modelos reais do frontmatter (origem e destino); sem isso, o resultado vale só para o modelo padrão do SDK e é registrado como tal.
- Gate desta onda é mais estrito que 3/3: **todos** os cenários críticos PASS no modelo do destino.

```bash
COPILOT_SDK_TOKEN="$(gh auth token)" python -m governance_runner.cli --use-case synth-agent-parity \
  --generator-mode sdk --wave 4 --parallel 4 --max-premium-requests <2 x casos> --run-id onda4-pos-migracao
```

Resultado colado neste plano: caso, esperado, observado (excerto), veredito. Agents: security-reviewer.

## Verificação

Executar ao fim de cada agent migrado e ao fim da onda (saída filtrada, sem watch):

```bash
python -m pytest tests/governance_audit tests/operational_flow tests/routing_unit tests/routing_gate tests/evals -q --tb=short 2>&1 | tail -15
(cd tools/headless-governance-runner && python -m pytest -q --tb=short tests 2>&1 | tail -5)
(cd deploy/local-chat-gateway && python -m pytest -q --tb=short tests 2>&1 | tail -5)
python -m tools.governance_sync --check
python -m tools.agent_protocol_sync --check
python -m pytest tests/governance_audit/test_consolidacao_orfaos.py tests/governance_audit/test_instruction_budget.py -q --tb=short
```

Registrar cada comando como executado/aprovado, executado/reprovado, não executado ou indisponível. Não declarar sucesso não executado.

## Rollback

Sem git destrutivo. Cada agent é uma unidade reversível:
1. Antes de remover, o `.agent.md` original e o agentcard continuam no worktree; a remoção é o último passo do agent.
2. Se a paridade pós-migração falhar, reverter só as edições do agent (consumidores, modo e alias) restaurando os trechos a partir de `git --no-pager show 5095bbc:<arquivo>`, e registrar o agent como mantido.
3. Agent já removido e com regressão detectada depois: restaurar `.agent.md`, entrada do `catalog.yaml`, rotas e agentcard a partir do commit-base da onda e rodar os syncs.
4. A paridade de agents já removidos usa `--baseline-ref <commit-base da onda 4>`.

## Riscos

| Risco | Mitigação |
|---|---|
| Perda de independência de modelo entre revisão geral e de segurança | invocações separadas; D1 bloqueia remoção sem paridade; risco residual declarado |
| Falso negativo de segurança no modelo do destino | cenários críticos obrigatórios; qualquer FAIL mantém o agent |

## Pronto quando

security-reviewer removido com todos os cenários PASS ou mantido com motivo; workflows com revisão de segurança preservada; Tier 1 verde; relatório preenchido.

## Parecer do Revisor Cético Pré-HITL (R-064)
_Pendente: `@plan-critic` não executado (subagentes vetados pelo usuário nesta sessão). Gate HITL do usuário é obrigatório antes de executar._
