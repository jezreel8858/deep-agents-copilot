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
tier: light
created_at: "2026-11-30"
session_id: sess-evolucao-estabilizacao-20261130
workflow_id: WORKFLOW-BUG-FIX
workflow_trace_id: wf-evolucao-estabilizacao-20261130
parent_plan_ref: docs/plans/governance/20261130-110000-governance-maintenance-avaliacao-fase-f.md
related-planning-doc: docs/plans/governance/20261130-110000-governance-maintenance-avaliacao-fase-f.md
plan_ref: docs/plans/implementation/20261130-120000-bug-fix-deriva-tech-solution-architect.md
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
rollback_plan: "Registrar o estado local dos quatro arquivos de código e teste. Reverter apenas o patch deste lote e rodar as regressões focadas."
allowed_files:
  - docs/plans/implementation/20261130-120000-bug-fix-deriva-tech-solution-architect.md
  - tools/headless-governance-runner/src/governance_runner/routing/drift.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC03_intent_drift_trigger.py
  - deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
  - deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
---

# Corrigir a deriva do arquiteto em um pedido de execução

O [recibo da Fase F](20261130-110000-governance-maintenance-avaliacao-fase-f.md) identifica a falha herdada. Com o grafo real, “Preciso implementar a alteração agora” ainda retorna `houve=False` em análise com `tech-solution-architect`. O mesmo pedido retorna `houve=True` com `agent-auditor`. “continue” preserva a sessão em ambos.

## Diagnóstico e escopo

A detecção usa marcadores no identificador do agente para reconhecer papéis de somente leitura. Os marcadores atuais não identificam `tech-solution-architect`, cujo contrato proíbe mutação física de código. Atribuir o papel explicitamente preserva a semântica dos marcadores atuais.

No gateway, a nova decisão é enviada diretamente à máquina de estados com a sessão ainda dentro do workflow anterior. A máquina exige o evento `DERIVA_DETECTADA` antes de iniciar um workflow diferente. O gateway deve usar a transição existente e passar o estado resultante à validação da nova decisão. A troca de workflow precisa de aprovações próprias. Se a nova decisão ou o contexto falhar, preservar o estado persistido. Usar o fallback já existente para pedido insuficientemente específico.

## Microtarefas

- [x] **T-01** Reconhecer o arquiteto no predicado de deriva. Cobrir o pedido reproduzido, continuidade e um papel executor.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `tools/headless-governance-runner/src/governance_runner/routing/drift.py` e `tools/headless-governance-runner/tests/routing_unit/test_TC03_intent_drift_trigger.py`.
  - `verification_command` `python -m pytest -c tools/headless-governance-runner/pyproject.toml tools/headless-governance-runner/tests/routing_unit/test_TC03_intent_drift_trigger.py -q`.
- [x] **T-02** Exercitar deriva pelo endpoint, validar o reset antes da nova decisão e impedir o reaproveitamento de aprovações de outro workflow. Cobrir a continuidade e uma nova rota rejeitada.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py` e `deploy/local-chat-gateway/tests/integration/test_governance_phase5.py`.
  - `verification_command` `python -m pytest -c deploy/local-chat-gateway/pyproject.toml deploy/local-chat-gateway/tests/integration/test_governance_phase5.py -q`.

## Aceite e reversão

Rodar os testes focados nos ambientes do runner e do gateway, com os pacotes locais no caminho de importação. Reexecutar o corpus pareado congelado e verificar que o caso herdado `drift-approval` passa no candidato. Confirmar continuidade e gates de aprovação, além da higiene do diff. Registrar no recibo o destino observado no gateway e a condição do fallback.

O alcance do patch cobre a detecção e o despacho de uma sessão em andamento. O rollback reverte só as alterações desse lote e repete as verificações focadas.

## Parecer do Revisor Cético Pré-HITL

Revisão direta do Codex. A independência é a ressalva. A revisão incluiu o risco de reaproveitar aprovações e o de persistir a troca antes de validar a nova rota. A lista de arquivos cobre as duas fronteiras reproduzidas.

## Aprovação humana

Gate de implementação aprovado pelo usuário.


## Recibo de execução

O runner reconhece `tech-solution-architect` como papel de somente leitura para detecção de deriva. O gateway aplica `DERIVA_DETECTADA` à sessão em memória antes de validar a nova rota. Na troca de workflow, a nova etapa precisa das suas próprias aprovações. Quando a validação falha, o fluxo persistido e as respectivas aprovações são preservados.

- Com o grafo real, “Preciso implementar a alteração agora” provoca nova triagem e segue para `prompt-structuring` pelo fallback existente. “continue” mantém o arquiteto e o workflow atual. Um gate exigido na nova rota bloqueia o despacho e conserva o estado anterior.
- Runner, 18 testes passaram. Integração do gateway, 20 passaram. Sessão, permissões e regressões adjacentes, 115 passaram. Sincronização, 21 artefatos com zero drift. O diff passou em `git diff --check`.
- No corpus pareado congelado, `drift-approval` mudou de `false` na referência para `true` no candidato. Nenhuma falha crítica foi observada no candidato. A acurácia de roteamento permaneceu 4/11 na mesma amostra.
- A revisão direta conferiu os quatro alvos técnicos aprovados. O aviso existente de deprecação no TestClient apareceu na integração do gateway.
