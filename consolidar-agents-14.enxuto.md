# MISSÃO — CONSOLIDAÇÃO DO CATÁLOGO DE AGENTS (ALVO: 33 → 14)

> Versão enxuta de `consolidar-agents-14.md`. Decisões humanas D1–D8 já tomadas (§3). Onda 0: `docs/plans/governance/20261202-010338-governance-maintenance-consolidacao-agents-onda-0.md`.
> Executar **uma onda por vez**, cada uma com plano R-064 próprio. Não executar este prompt inteiro numa sessão.

## 1. Objetivo

Reduzir agents que são apenas conhecimento especializado, modos de um mesmo perfil ou verificações determinísticas, **sem perder capacidade, gate de segurança ou least privilege**.

Princípio: *poucos agents, muitas competências, conhecimento modular, permissões isoladas, validação determinística.*

Um agent só se justifica por: responsabilidade operacional independente, isolamento de ferramentas, fronteira de segurança, independência de julgamento, modelo próprio necessário (ver D1) ou contrato incompatível com outro agent. Conhecimento, sozinho, não justifica um agent — vai para skill, reference ou adapter.

**14 é alvo, não critério de aceite.** Cada remoção é condicionada à paridade (D4). Terminar com 15 ou 16 agents por falta de paridade é resultado válido.

## 2. Alvo e mapa de migração

Permanecem (14): `agent-root`, `agent-router`, `arch-advisor`, `debugger`, `deep-search`, `codegraph-engine`, `developer`, `test-engineer`, `code-review`, `plan-critic`, `agent-auditor`, `governance-maintainer`, `docs-engineer`, `pr-gatekeeper`.

| Removido | Destino principal | Onda |
|---|---|---|
| performance-agent, compliance-guardrails, devops-engineer | code-review (modo) | 1 |
| adr-sentinel | plan-critic (blueprint) + code-review modo adr (diff) (D7) | 1 |
| repo-hygiene-auditor | agent-auditor (modo) | 1 |
| governance-factory | governance-maintainer (modo) | 1 |
| requirements-analyst, refactor-planner, test-strategy, ddd-bounded-context-mapper | arch-advisor (modo) | 2 |
| tech-solution-architect | arch-advisor — **condicionado a D1** | 2 |
| feature-planner | arch-advisor (leitura Jira); escrita Jira → pr-gatekeeper com gate (D5) | 3 |
| bug-triage | debugger | 3 |
| binding-initializer | governance-maintainer | 3 |
| database-specialist | developer (com gates de banco) | 3 |
| business-rules-extractor | docs-engineer | 3 |
| prompt-structuring | clarificação curta no router + arch-advisor modo prompt_synthesis (D3/D6) | 3 |
| runtime-verifier | skill `runtime-readiness` + ferramenta determinística + consumidor autorizado | 3 |
| security-reviewer | code-review modo security — **condicionado a D1** | 4 |

O mapa define o destino operacional principal; conhecimento pode ser distribuído entre agents e skills.

## 3. Decisões humanas (vinculantes)

- **D1 — Modelo:** no Copilot o modelo é fixo por agent; um modo não troca de modelo. `tech-solution-architect` (Opus) e `security-reviewer` (modelo distinto do code-review) **só são removidos se o protocolo de paridade (D4) passar no modelo do destino**. Sem paridade, o agent permanece e isso é reportado. Não alterar o modelo do destino para forçar a remoção.
- **D2 — Ferramentas:** o destino recebe **somente** ferramentas de leitura ou computação read-only estritamente necessárias aos modos absorvidos (ex.: leitura Jira/Figma). Ferramentas de escrita (Jira create/update/transition, mutação de repositório) **não** migram para agents read-only; a operação é delegada ao executor competente com gate. Proibido `tools = união(tools dos absorvidos)`. Toda ferramenta adicionada fica disponível em todos os modos do agent — justificar cada uma.
- **D3 — R-041:** reescrever R-041 no `CLAUDE.md` para o passo de normalização do fluxo de orquestração, preservando o teto de 5 voltas e a re-triagem R-042. Sincronizar `copilot-instructions.md`, `workflow-prompt-synthesis.md` e rotas. É mudança normativa: HITL próprio.
- **D4 — Paridade:** protocolo manual mínimo — **3 a 5 casos críticos por agent removido**, executados na IDE contra o agent original (baseline) e contra o destino+modo, com resultado registrado no plano da onda (caso, entrada, esperado, observado, veredito). Sem registro real, o agent não é removido. Testes determinísticos são necessários, não suficientes.
- **D5 — Escrita Jira:** `jira_create_issue`/`jira_update_issue` vão para o `pr-gatekeeper`, só com plano aprovado e confirmação humana.
- **D6 — Prompt-synthesis:** router faz só a clarificação curta (R-068); Estados 3–5 e `/craft-prompt` vão para o `arch-advisor` modo `prompt_synthesis`. Prevalece sobre a parte "no fluxo do router" de D3.
- **D7 — adr-sentinel:** blueprint contra ADRs → `plan-critic` (pré-HITL); diff contra ADRs → `code-review` modo `adr`.
- **D8 — Score 0:** `COMPUTE_READONLY` prevalece; corrigir a linha Score 0 de `agency-score-matrix.md` (Onda 1).

## 4. Discovery (Onda 0)

Levantar o estado real (commit + working tree). Validar caminhos antes de usar. Escopo mínimo:

- Normativo: `CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`, `workflows/invariantes-e-protocolos.md`.
- Agents e roteamento: `.github/agents/*.agent.md`, `catalog.yaml`, `routing-graph.yaml`, `workflows.md`, `workflows/*.md`, `workflows/pipeline-templates.json`, `templates/`, `evals/`.
- Skills e prompts: `.github/skills/`, `.github/skills/.index.json`, `.github/prompts/`.
- **Consumidores fora de `.github/` (obrigatório):** `tools/headless-governance-runner/`, `deploy/local-chat-gateway/`, `.a2a/agentcards/`, `model-profiles.yaml`, `model-allowlist.yaml`, `.model-profiles/`, `tools/agent_protocol_sync/`, `tools/governance_sync`, `README.md`, `docs/architecture/`, `docs/guides/`.
- Testes: `tests/governance_audit/`, `tests/operational_flow/`, `tests/routing_*`, `tests/evals/`, `tests/context_insight_visualizer/`.

Snapshot de referência: ~320 arquivos com ~3,9 mil ocorrências dos 19 nomes (excluídos planos, tmp e changelog). Recalcular.

## 5. Matriz de capacidades (pré-requisito de toda remoção)

No plano da onda (sem nova infraestrutura), para cada agent removido: responsabilidade, modos, ferramentas (frontmatter real), modelo, skills, entradas/saídas, gates, workflows e handoffs consumidores, testes, evals, e **destino de cada capacidade** (agent+modo, skill, reference, adapter, script, workflow, ou descontinuação justificada). Não remover enquanto houver capacidade obrigatória sem destino.

## 6. Modos operacionais

- Fonte canônica única dos modos: estender `catalog.yaml` (sem registry novo).
- Cada modo: objetivo, ativação, escopo/não-escopo, skills, contrato de entrada/saída, critério de conclusão.
- Router seleciona agent + modo + stack/adapter + execution profile + etapa, reutilizando o envelope existente (handoff, `correlation_context`, receipt, `step_delta`). Sem envelope novo.
- Modo incompatível com a etapa → não executar, devolver ao router.
- Revisões independentes (ex.: general + security) = invocações separadas com recibos e vereditos separados. Mesma identidade em sessões diferentes **não** é independência de modelo (ver D1).

## 7. Restrições

- Read-only continua read-only; não esconder capacidade mutativa atrás de descrição read-only. Resolver incoerências existentes de Agency Score (ex.: Score 0 com `run_in_terminal` ou `ctx_execute`) pela fonte canônica, sem ampliar permissões.
- Segurança: modo security permanece obrigatório onde workflows/risco exigirem; OWASP/ASVS/SCA/CVE/secret scanning preservados.
- Nomes antigos: alias de roteamento de entrada, nunca `.agent.md` residual. Sem substituição textual global; cada ocorrência vira agent+modo adequado.
- Histórico (planos concluídos, changelog, recibos) não é reescrito.
- Proibido: novo orquestrador, router por stack, segundo catálogo/state machine/receipt/matriz de risco, skill nova por agent removido, aumento de instruction budget, enfraquecer sensores ou gates, inventar resultados.
- Sem big bang; sem git commit/push/merge; respeitar alterações locais do usuário.

## 8. Ondas

| Onda | Conteúdo | Remove | Gate de saída |
|---|---|---|---|
| 0 | Discovery, inventário, matriz, baseline de evals (D4), plano | nada | matriz completa + baseline registrado |
| 1 | code-review, agent-auditor, governance-maintainer absorvem 6 | 6 | paridade D4 + Tier 1 verde |
| 2 | arch-advisor absorve 5 (tech-solution-architect sob D1) | 4–5 | idem + tipos de plano preservados |
| 3 | 7 operacionais; subdividir em Jira, banco, binding, runtime, R-041 | até 7 | idem + D3 aprovado |
| 4 | security-reviewer (sob D1) | 0–1 | paridade em cenários críticos de segurança |
| 5 | limpeza de referências, sync, budget, auditoria final | — | zero referência operacional órfã |

Ordem por agent: implementar no destino → validar contrato → migrar consumidores (incluindo §4 fora de `.github/`) → workflows → paridade D4 → remover → sync → checar órfãos. Rollback por onda sem git destrutivo.

## 9. Validação por onda

- `pytest tests/governance_audit tests/operational_flow tests/routing_unit tests/routing_gate tests/evals -q --tb=short`
- `python -m tools.governance_sync --check` e `sync_execution_protocol --check`
- Sensor de órfãos: nenhum dos nomes removidos em rota, handoff, workflow, catálogo, routing-graph, pipeline-templates, agentcards, model-profiles, gateway ou runner (exceto alias declarado e histórico).
- Instruction budget respeitado.
- Distinguir: executado/aprovado, executado/reprovado, não executado, indisponível. Não declarar sucesso não executado.

## 10. Relatório por onda

Baseline (commit) · agents removidos e mantidos (com motivo) · matriz de capacidades · ferramentas por agent antes/depois · resultados D4 reais · testes executados · referências migradas fora de `.github/` · riscos residuais · veredito. Sem lista especulativa de melhorias.

## Princípio final

Reduzir identidades, nunca capacidades nem controles. Sem paridade comprovada, o agent permanece.
