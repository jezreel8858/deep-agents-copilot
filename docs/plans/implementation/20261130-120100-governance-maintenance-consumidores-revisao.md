---
status: COMPLETED
approved: true
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: "2026-11-30"
author: "@arch-advisor"
plan_type: implementation
tier: light
created_at: "2026-11-30"
related-planning-doc: "docs/plans/governance/20261130-120000-governance-maintenance-consolidacao-review-procedimentos.md"
plan_ref: "docs/plans/governance/20261130-120000-governance-maintenance-consolidacao-review-procedimentos.md"
rollback_plan: "Reverter coordenadamente os commits autorizados do plano pai e do plano filho e repetir as verificações de catálogo, rotas e consumidores."
review_verdict: PASS_WITH_NITS
review_rounds: 2
reviewer: "@plan-critic"
review_tier1: PASS
session_id: "sess-20261130-consolidacao-agentes"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-governance-20261130-consolidacao-agentes"
parent_plan_ref: "docs/plans/governance/20261130-120000-governance-maintenance-consolidacao-review-procedimentos.md"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: "@arch-advisor"
allowed_files:
  - "docs/plans/implementation/20261130-120100-governance-maintenance-consumidores-revisao.md"
  - "model-profiles.yaml"
  - "tools/agent_protocol_sync/protocol_roles.json"
  - "tools/context-insight-visualizer/generator/extractor.py"
  - ".a2a/agentcards/agentcards.index.json"
  - ".a2a/agentcards/code-review.agentcard.json"
  - ".a2a/agentcards/code-style-enforcer.agentcard.json"
  - "tests/operational_flow/test_operational_workflows.py"
  - "tests/governance_audit/test_ctx_execute_capability_profile.py"
  - "tests/governance_audit/test_agent_guardrails_regression.py"
  - "tests/governance_audit/test_a2a_agentcards_parity.py"
  - "tests/context_insight_visualizer/test_agent_invocations.py"
  - "deploy/local-chat-gateway/tests/unit/test_agent_catalog.py"
---

# Consumidores e testes da revisão consolidada

## Escopo e decisão

O [plano de governança pai](../governance/20261130-120000-governance-maintenance-consolidacao-review-procedimentos.md) aposenta o ID `code-style-enforcer` das rotas ativas. Este plano implementa a compatibilidade de seus consumidores e o sensor Q3. O mantenedor de governança atua no plano pai. O desenvolvedor cuida dos consumidores e dos manifestos deste plano, e o engenheiro de testes cuida dos testes e de sua execução. Os mesmos IDs de correlação unem os dois planos. A revisão e aprovação humana antecedem tanto a etapa vermelha como as mutações dos consumidores.

O estilo passa a ser uma capacidade de `code-review` no catálogo, no mapa de papéis, nos consumidores correntes e no card A2A. A fonte do exportador é `.github/agents/catalog.yaml`, editada pelo mantenedor no plano pai. O desenvolvedor executa o exportador canônico `tools/agentcard_exporter/export_agentcards.py` como gerador, sem alterar seu código, e atualiza exclusivamente os três arquivos A2A autorizados. Preserve o modelo e o conjunto de ferramentas aprovados para `code-review`. O legado em registros históricos mantém sua identidade de origem. Em sessões retomadas, o teste deve refletir a re-triagem documentada pelo pai se houver caminho ativo que consuma o ID antigo. Use as estruturas em disco e os parsers existentes. Um alias ativo manteria dois destinos e duplicaria a configuração de modelo, por isso migre os dados ativos e siga o contrato documentado de re-triagem.

## Tarefas de implementação e testes

Progresso 5/5. Os testes de regressão em roteamento, visualizador, A2A e gateway reproduziram a presença do ID aposentado antes das mudanças. Os testes unitários do catálogo do gateway passaram (28), e a execução focal de roteamento e visualizador teve 22 passes e duas falhas de contagem reproduzidas na base. Os checks de protocolo e AgentCards passaram, incluindo 34 cartões com zero divergências. A suíte ampla de auditoria permanece vermelha, com os detalhes da comparação registrados no plano pai.

- [x] `T-01` — Atualizar primeiro a cobertura de roteamento, gates e contrato de estilo. Demonstrar falha por comportamento com a topologia anterior, incluindo destino único no modo de estilo, severidade cosmética, ferramentas read-only, checks dos Estados 3 e 5 do release e paridade exata de IDs entre catálogo, manifestações de agente, arquivos de card e índice A2A. A paridade deve falhar diante de um card órfão, mesmo quando o índice estiver correto. {paralelizavel: false, responsavel: "@test-engineer"}
  - `target_files` — `tests/operational_flow/test_operational_workflows.py`, `tests/governance_audit/test_ctx_execute_capability_profile.py`, `tests/governance_audit/test_agent_guardrails_regression.py`, `tests/governance_audit/test_a2a_agentcards_parity.py`.
  - `verification_command` — `python -m pytest tests/operational_flow/test_operational_workflows.py tests/governance_audit/test_ctx_execute_capability_profile.py tests/governance_audit/test_agent_guardrails_regression.py tests/governance_audit/test_a2a_agentcards_parity.py -q`.
- [x] `T-02` — Atualizar o teste unitário de catálogo do gateway e confirmar a falha específica do contrato modificado antes do patch. Cobrir `code-review` como identidade atual e ausência do ID aposentado entre agentes disponíveis para despacho. {paralelizavel: true, responsavel: "@test-engineer"}
  - `target_files` — `deploy/local-chat-gateway/tests/unit/test_agent_catalog.py`, `tests/context_insight_visualizer/test_agent_invocations.py` para completar eventual lacuna na cobertura de identificação atual e registro histórico.
  - `verification_command` — `python -m pytest deploy/local-chat-gateway/tests/unit/test_agent_catalog.py -q`, em processo separado com o ambiente do gateway. Executar também `python -m pytest tests/context_insight_visualizer/test_agent_invocations.py tests/context_insight_visualizer/test_visualizer.py -q` e confirmar a falha do sensor do extrator antes do patch se a cobertura precisar ser acrescentada.
- [x] `T-03` — Sincronizar perfis de modelos, mapa de papéis do protocolo e identificação do extrator com o pai. Confirmar que o extrator resolve a identidade ativa nos fluxos correntes, preserva o schema e não reclassifica registros históricos indevidamente. Executar após a evidência de falha das tarefas T-01 e T-02, em sincronia com a alteração declarativa do pai. {paralelizavel: false, responsavel: "@developer"}
  - `target_files` — `model-profiles.yaml`, `tools/agent_protocol_sync/protocol_roles.json`, `tools/context-insight-visualizer/generator/extractor.py`.
  - `verification_command` — `python -m tools.toolsmith_verify`.
- [x] `T-04` — Validar o inventário A2A atual com o modo `--check`, aplicar `--dry-run` após a mudança de catálogo e confirmar que só o card de review e o índice precisam ser gerados. Usar `--apply`, que grava os cartões do catálogo e o índice. Excluir explicitamente o único card aposentado, pois o exportador atual não remove órfãos. Se o gerador produzir outros diffs, interromper e revisar a allowlist antes de publicar. {paralelizavel: false, responsavel: "@developer"}
  - `target_files` — `.a2a/agentcards/agentcards.index.json`, `.a2a/agentcards/code-review.agentcard.json`, `.a2a/agentcards/code-style-enforcer.agentcard.json`.
  - `verification_command` — `python tools/agentcard_exporter/export_agentcards.py --check` e `python -m pytest tests/governance_audit/test_a2a_agentcards_parity.py -q` pelo engenheiro de testes.
- [x] `T-05` — Reexecutar os testes focalizados com a mudança completa, os checks de sincronização e as avaliações de roteamento. Anexar evidências ao plano pai para conformidade e PR. {paralelizavel: false, responsavel: "@test-engineer"}
  - `target_files` — `[]`.
  - `verification_command` — `python -m pytest tests/evals/test_routing_accuracy_evals.py tests/routing_gate/test_routing_quality_gate.py -q`.

## Aceite e reversão

A suíte focal de governança e operações, as verificações do Toolsmith, a avaliação de roteamento, os dois testes focais do visualizador e o teste de catálogo do gateway passam ou têm falhas de linha de base identificadas e sem regressão. O catálogo, a configuração de modelos, o mapa de papéis e os consumidores concordam sobre a identidade ativa. Exportador com drift zero, conjunto de AgentCards idêntico ao catálogo, revisão de estilo presente como capacidade textual de `code-review` e ausência do ID aposentado como card, rota e entrada no índice. A execução registra `git diff --check` e confere cada arquivo com o plano pai ou filho. A reversão restaura fontes e consumidores na mesma entrega e repete as validações focais. A revisão pós-execução confere os diffs dos dois planos antes de solicitar merge.

## Parecer do Revisor Cético Pré-HITL (R-064)

Tier 1: PASS. Parecer após duas rodadas: PASS_WITH_NITS. O efeito da troca de modelo descreve o perfil padrão. Overrides configurados para `code-review` continuam aplicáveis.
