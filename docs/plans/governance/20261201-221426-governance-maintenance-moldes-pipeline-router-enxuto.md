---
status: APPROVED
approved: true
approved_by: usuário
approved_at: '2026-12-01'
approval_note: Autorização explícita no chat para gerar o plano e implementar as duas fases; sem rodada do @plan-critic.
author: '@codex'
plan_type: governance
created_at: '2026-12-01'
related-planning-doc: docs/plans/governance/20261201-100442-simplificacao-catalogo-agentes-saneamento-skills.md
baseline_commit: 7a9587eee694eebef34585d76e67f83e7e2d1519
allowed_files:
  - docs/plans/governance/20261201-221426-governance-maintenance-moldes-pipeline-router-enxuto.md
  - .github/agents/workflows/pipeline-templates.json
  - .github/agents/workflows/invariantes-e-protocolos.md
  - .github/agents/agent-router.agent.md
  - .github/agents/routing-graph.yaml
  - tools/hooks/receipt_mcp.js
  - tests/governance_audit/test_pipeline_templates.py
  - tests/governance_audit/test_agent_root_contract.py
  - tests/governance_audit/test_router_agents.py
  - tests/operational_flow/test_stop_hook_receipt_validator.py
session_id: sess-20261201-moldes-router-enxuto
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-governance-moldes-router-enxuto-20261201
parent_plan_ref: N/A — plano raiz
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
intencao_plano: evolutivo
---

# Moldes de pipeline para todos os workflows e router enxuto

## 1. Objetivo e linha de base

Hoje o pipeline sai do MCP `governance-receipt/assess_execution_profile` apenas em 3 dos 10 workflows: BUG-FIX, REFACTORING e GOVERNANCE-MAINTENANCE. Nos outros 7, o retorno é `pipeline: null`, e o `@agent-router` monta as etapas a partir de regras em texto (§ 4.3 item 6 e o bullet "Pipeline sem molde"). Nos testes ao vivo, foi justamente nessa montagem que surgiram etapas fundidas, agents fora do catálogo e etapas adiadas.

O `agent-router.agent.md` tem 64.030 B e 504 linhas. Os maiores blocos são:

| Bloco | Tamanho |
|---|---:|
| Matriz R-006 + árvore de decisão | 18,3 KB |
| Bloco CRÍTICO | 12,3 KB |
| Quando Delegar | 6,3 KB |
| Checklist, Diretrizes e Anti-padrões (duplicados entre si) | ~10,4 KB |
| Matriz Jira | 2,0 KB |
| Guarda R-064 | 1,5 KB |

Depois da delegação plana (R-068), o pipeline é definido pelo molde. A rota, por sua vez, já vem determinada pela escolha do workflow. Grande parte do texto do router ficou redundante.

**Metas:**
- Fase 1: todo workflow canônico (9 + auxiliar UI-LAYOUT) tem molde. O MCP devolve erro explícito quando o workflow não tem molde, e as regras de composição manual são removidas.
- Fase 2: o router cai para ≤ 20 KB (−70%; o `<execution_protocol>` sincronizado ocupa ~2,5 KB), preservando os contratos testados: R-034, R-041/R-050, R-042, R-045, R-048/R-048.1, R-054, R-058, R-062/R-063, `router_bypass`, R-064/R-065 e Jira.

## 2. Fase 1 — Moldes determinísticos

| ID | Tarefa | Arquivo |
|---|---|---|
| T1.1 | Criar moldes para FEATURE-DEVELOPMENT, TECHNICAL-ANALYSIS, DEPENDENCY-VULNERABILITY-REMEDIATION, FRAMEWORK-MIGRATION, RELEASE-READINESS, PROMPT-SYNTHESIS e UI-LAYOUT a partir dos estados de `workflow-*.md` e `routing-graph.yaml`. Um slug do catálogo por etapa; materialização (`@docs-engineer`) e revisão (`@plan-critic`) antes da 1ª mutação; revisões finais como etapas próprias. Campos novos: `consultivo: true` (workflow sem etapa mutativa: TECHNICAL-ANALYSIS e PROMPT-SYNTHESIS) e `alternativas` (lista fechada de slugs que podem substituir o agent da etapa, conforme o tema do pedido). `version: 2`. | `pipeline-templates.json` |
| T1.2 | `buildPipeline` repassa `alternativas`. Workflow sem molde → `pipeline: null` + `pipeline_error: "workflow_sem_molde"` + `workflows_com_molde`. Arquivo ilegível → `pipeline_error: "moldes_indisponiveis"`. | `receipt_mcp.js` |
| T1.3 | Em § 4.3 item 6, o pipeline vem só do MCP (sem composição manual); `alternativas` é a única troca permitida; com `pipeline_error`, reavaliar com workflow válido ou parar. Em § 4.4 item 2, o efeito do perfil é aplicado pelo molde (`min_profile`/`impacts`). | `invariantes-e-protocolos.md` |
| T1.4 | Remover do router o bullet "Pipeline sem molde" e a instrução de montar `ordem_execucao`. Tirar da lista de workflows o `WORKFLOW-REQUIREMENTS-ELICITATION`, que não existe. | `agent-router.agent.md` |
| T1.5 | Testes: cobertura de molde por workflow do grafo, `consultivo`, `alternativas` no catálogo, ordem TDD na feature, `pipeline_error` no MCP. Ajustar asserções do contrato do raiz que citavam a composição manual. | `test_pipeline_templates.py`, `test_agent_root_contract.py`, `test_stop_hook_receipt_validator.py` |

**Ordem de testes em FEATURE:** o bloco sincronizado `router-ordem-testes` trocava as etapas 6 e 7 no modo test-last, o que contradiz "copiar sem editar". O molde passa a ter duas etapas condicionais:
- `testes_red` (antes do `@developer`): no modo test-last, conclui `done` registrando o modo;
- `testes_pos_implementacao` (depois do `@developer`): no modo TDD, conclui `done` registrando a cobertura já entregue.

O bloco e a entrada `documentacao_workflows.router-ordem-testes` em `routing-graph.yaml` são removidos.

## 3. Fase 2 — Router enxuto

| ID | Tarefa |
|---|---|
| T2.1 | Substituir a matriz R-006 e a árvore de decisão por duas tabelas: **intenção → workflow** (gatilhos de Fast-Path, com o molde definindo a 1ª etapa) e **rota direta fora de workflow** (agents de consulta pontual). Manter os 3 passos (R-034 → R-042 → R-041/R-050). |
| T2.2 | Reduzir o CRÍTICO a bullets únicos por regra, sem repetições: Zero Discovery R-054; Delegação Plana; R-062/R-063 com guard `router_bypass`; R-045; R-048/R-048.1; R-058; R-064 (cadeia `@docs-engineer` → `@plan-critic` `PASS`/`PASS_WITH_NITS` → gate → executor, `plano_materializacao_pendente`, `docs/plans/governance/`). |
| T2.3 | Remover `## Quando Delegar`, `## Diretrizes`, `## Anti-padrões` e `## Combina Com` (conteúdo coberto pelas tabelas e pelo CRÍTICO). Atualizar as seções obrigatórias em `test_router_agents.py`. |
| T2.4 | Compactar a matriz Jira (mantendo o título e os agents testados), a Model Awareness (só a linha de formato) e a Guarda R-064 pós-execução (mantendo o bloco sincronizado `router-revisores-r064`). |
| T2.5 | Checklist com no máximo 10 itens; o `<execution_protocol>` continua gerado pelo sync. |

## 4. Verificação

- `pytest tests/governance_audit tests/operational_flow tests/routing_gate tests/routing_unit` verde (linha de base: 1251 passed, 5 xfailed).
- `python -m tools.agent_protocol_sync.sync_execution_protocol --check` e `python -m tools.governance_sync --check` sem deriva.
- Router ≤ 20 KB; `git diff --check` limpo.

## 5. Riscos e rollback

| Risco | Mitigação |
|---|---|
| Perder um gatilho de roteamento ao compactar | A tabela de intenção cobre todos os workflows; evals de `routing_gate`/`routing_unit` na suíte |
| Molde rígido demais em TECHNICAL-ANALYSIS | `alternativas` com lista fechada de especialistas analíticos |
| Testes que procuram frases literais | Preservar a frase quando ela é contrato; atualizar o teste quando a regra foi substituída pelo MCP |

**Rollback:** `git checkout -- <allowed_files>` (alteração só em arquivos versionados, sem migração de dados).

## 6. Critérios de aceite

1. `assess_execution_profile` devolve `pipeline` não nulo para os 10 workflows.
2. Nenhum texto normativo manda o router compor o pipeline manualmente.
3. Router ≤ 20 KB com os contratos testados preservados.
4. Suítes verdes e sincronizações sem deriva.

## 7. Resultado da execução (2026-12-01)

| Item | Resultado |
|---|---|
| Moldes | 10/10 workflows (`version: 2`); `consultivo` em TECHNICAL-ANALYSIS e PROMPT-SYNTHESIS; `alternativas` em TECHNICAL-ANALYSIS (`parecer_tecnico`), FEATURE (`elicitacao_requisitos`), PROMPT-SYNTHESIS (`elicitacao`) e GOVERNANCE (`diagnostico_readonly` → `@repo-hygiene-auditor`) |
| MCP | `pipeline_error` (`workflow_sem_molde` + `workflows_com_molde` / `moldes_indisponiveis`); `alternativas` repassadas |
| Router | 64.030 B / 504 linhas → 19.668 B / ~200 linhas; sem `Quando Delegar`, `Diretrizes`, `Anti-padrões`, matriz R-006 nem árvore de 120 linhas; bloco `router-ordem-testes` removido (substituído por etapas condicionais no molde) |
| Testes | 1483 passed, 5 xfailed (`governance_audit`, `operational_flow`, `routing_gate`, `routing_unit`, `evals`, `context_insight_visualizer`, `model_profiles`) |
| Sincronizações | `sync_execution_protocol --check` e `governance_sync --check` sem deriva; `git diff --check` limpo |

Pendências: revisão pós-execução (`@agent-auditor`, § 10.9) e homologação ao vivo após reiniciar o MCP `governance-receipt`. **Desvio do plano:** a meta de tamanho do router foi revista de ≤ 16 KB para ≤ 20 KB, porque o protocolo sincronizado e o formato de saída são contratos testados.
