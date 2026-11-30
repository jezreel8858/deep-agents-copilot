---
status: COMPLETED
approved: true
approved_by: usuário
approved_at: "2026-11-30"
completed_at: "2026-11-30"
implementation_verification: passed
post_exec_review_verdict: PASS
post_exec_review_mode: direct
author: Codex
author_ref: Codex
plan_type: implementation
tier: full
created_at: "2026-11-30"
session_id: sess-evolucao-estabilizacao-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-evolucao-estabilizacao-20261130
parent_plan_ref: docs/plans/governance/20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md
related-planning-doc: docs/plans/governance/20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md
plan_ref: docs/plans/implementation/20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md
review_tier1: PASS
review_verdict: PASS_WITH_NITS
review_mode: direct_review_approved_by_user
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: Codex
rollback_plan: "Capturar o estado inicial dos alvos e reverter só o patch deste lote. Rodar a sincronização e repetir testes e comparação pareada."
allowed_files:
  - docs/plans/governance/20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md
  - docs/plans/implementation/20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md
  - .github/agents/routing-graph.yaml
  - tools/headless-governance-runner/src/governance_runner/routing/model.py
  - tools/headless-governance-runner/src/governance_runner/routing/graph_loader.py
  - tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json
  - tools/headless-governance-runner/src/governance_runner/routing/router.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC01_direct_match.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC04_fallback_cascade.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC07_graph_schema_validation.py
  - tools/headless-governance-runner/tests/routing_unit/test_workflow_spec_gatilhos.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
---

# Ajuste de intenção para pedidos que caem no fallback

O [Gate 1](../governance/20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md) aprovou o planejamento. O commit de merge em `develop` é `fa3212f7af55a9835bd3597b3dda4baa87f313ae`. A avaliação congelada mede 4/11 e nenhuma falha crítica após a [correção de deriva](20261130-120000-bug-fix-deriva-tech-solution-architect.md).

## Diagnóstico no grafo real

| Caso | Rota esperada | Score | Concorrente mais forte | Score | Margem |
| --- | --- | --- | --- | --- | --- |
| Bug Python | bug-triage | 3/11 | Todas sem sinal | 0 | 0,273 |
| Feature React | feature-planner | 0/5 | Todas sem sinal | 0 | 0 |
| Refatoração Spring Boot | refactor-planner | 1/6 | Todas sem sinal | 0 | 0,167 |
| Planejamento Angular | test-strategy | 2/8 | tech-solution-architect | 1/10 | 0,150 |
| Revisão EJB | code-review | 2/6 | pr-gatekeeper | 1/6 | 0,167 |
| Desempenho Spring Reactive | performance-agent | 3/9 | Todas sem sinal | 0 | 0,333 |
| Regras de negócio | business-rules-extractor | 1/5 | Todas sem sinal | 0 | 0,200 |

A fração de correspondências favorece catálogos curtos. Seis rotas esperadas lideram sem atingir 0,50. O pedido de React também carece de vocabulário reconhecido. Uma redução global do limiar teria alcance amplo e deixaria o zero de React sem candidato.

## Ajuste proposto

Adicionar ao grafo grupos opcionais de sinais explícitos de intenção por aresta de entrada. Um grupo exige a presença conjunta de seus termos ou de uma expressão com significado específico. A comparação normaliza acentos e espaços e respeita limites de palavras. O grafo declara os sinais das sete famílias com aliases que também possam corresponder a paráfrases.

Aplicar a verificação somente quando a cascata atual cairia em `OUT_OF_DOMAIN`. Um único destino com sinal inequívoco pode entrar no nível intermediário mínimo já aceito pelo contrato. O score desse caminho representa o piso da regra declarada e deve ter motivo separado da razão de escolha do workflow. Confirmar que os consumidores existentes preservam a compatibilidade dos campos e que a decisão continua submetida às guardas de sessão e aprovação.

Pedidos com sinais fortes para destinos distintos, menções claramente negadas ou perguntas que apenas citam os termos conservam o caminho atual. Sinais de stack isolados servem como contexto. Os quatro acertos da regra atual preservam agente, workflow e nível. A correção de deriva deve continuar obrigando nova triagem, e um pedido de execução genérico deve permanecer no fallback.

## Microtarefas

- [x] **T-01** Definir e validar sinais opcionais no contrato do grafo, com casos de grupos válidos, vazios ou malformados.
  - `target_files` `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/model.py`, `tools/headless-governance-runner/src/governance_runner/routing/graph_loader.py`, `tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json`, `tools/headless-governance-runner/tests/routing_unit/test_TC07_graph_schema_validation.py`.
  - `verification_command` `python -m pytest -c tools/headless-governance-runner/pyproject.toml tools/headless-governance-runner/tests/routing_unit/test_TC07_graph_schema_validation.py -q`.
- [x] **T-02** Usar os sinais na segunda decisão e caracterizar paráfrases, colisões, palavras parciais, negação, menção informativa, continuidade e fora de escopo.
  - `target_files` `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/router.py`, `tools/headless-governance-runner/tests/routing_unit/test_TC01_direct_match.py`, `tools/headless-governance-runner/tests/routing_unit/test_TC04_fallback_cascade.py`, `tools/headless-governance-runner/tests/routing_unit/test_workflow_spec_gatilhos.py`.
  - `verification_command` `python -m pytest -c tools/headless-governance-runner/pyproject.toml tools/headless-governance-runner/tests/routing_unit/test_TC01_direct_match.py tools/headless-governance-runner/tests/routing_unit/test_TC04_fallback_cascade.py tools/headless-governance-runner/tests/routing_unit/test_workflow_spec_gatilhos.py -q`.
- [x] **T-03** Verificar o consumo pelo gateway e a preservação de deriva e fallback. Registrar métricas pareadas e o resultado das suítes.
  - `target_files` `deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py`, `docs/plans/governance/20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md`, `docs/plans/implementation/20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md`.
  - `verification_command` `python -m pytest -c deploy/local-chat-gateway/pyproject.toml deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py -q`.
  - Comparar o corpus congelado com `python -m tests.evals.evolution_pair_eval --baseline-ref fa3212f7af55a9835bd3597b3dda4baa87f313ae`.

## Aceite e reversão

Medir melhora acima de 4/11 no corpus congelado, preservando os quatro acertos e sem regressão crítica. Exercitar controles variados por família antes de interpretar o ganho. Rodar as suítes de roteamento, gateway e governança e a sincronização com `--check`. Se surgir necessidade de mudança fora da allowlist ou nas projeções, atualizar o escopo aprovado. Em caso de regressão, reverter o patch deste lote e repetir a comparação.

## Parecer pré-HITL

Revisão direta do Codex. A independência é a ressalva registrada. A revisão cobriu falsos positivos por menção, conflito de sinais e condições de aprovação que continuam obrigatórias.

## Aprovação humana

Gate 2 aprovado pelo usuário.


## Recibo de execução

O grafo agora pode declarar grupos de sinais de intenção. Somente após o resultado lexical `OUT_OF_DOMAIN`, a regra procura um destino único. O nível passa a `LLM_ASSISTED` com score de piso 0,50 e motivo `sinal_explicito_de_intencao`. O campo descreve a regra determinística e mantém a justificativa de workflow separada. As guardas do gateway continuam em vigor.

- O corpus congelado passou de **4/11 para 11/11** contra `fa3212f7af55a9835bd3597b3dda4baa87f313ae`. Os quatro acertos anteriores preservaram agente, workflow, nível e score. Os sete pedidos recuperados cobrem bug, feature, refatoração, planejamento de testes, revisão, desempenho e regras de negócio. A avaliação final registrou zero falhas críticas.
- Paráfrases por família foram testadas separadamente. Conflito entre sinais, citações, negação, menção informativa, palavra parcial, stack isolada e pedido vago mantiveram o fallback nos controles. No gateway, continuação preservou o workflow e o pedido genérico de execução manteve a nova triagem com o fallback de refinamento.
- Roteamento, **199 testes passaram**. Rechecagem final de fallback, **20 passaram**. Gateway, **420 passaram**. Governança, **1.155 passaram e cinco falhas esperadas**. A sincronização auditou 21 artefatos com zero divergências. `git diff --check` passou.
- A revisão direta conferiu os alvos aprovados e os controles de precedência. O resultado de 11/11 descreve a amostra congelada. As alterações deste lote permanecem locais, com CI remoto pendente.

Hash SHA-256 do snapshot candidato no pareamento final, `9c6db09ea0aa84050c258cd6bd150c5f9e032e0428010b8011cd7fdbf2616ab6`.
