---
title: Capability-First Agents — identidade e contratos por modo
status: APPROVED
approved: true
author: '@codex'
plan_type: architecture
created_at: '2026-12-03'
plan_ref: docs/plans/architecture/20261203-104529-capability-first-agents.md
parent_plan_ref: N/A — plano raiz
session_id: sess-20261203-104529-capability-first
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-20261203-104529-capability-first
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
baseline_commit: 64ef469ad2e67881ae2a34f464a17b94117c1b04
rollback_plan: Reverter por fronteira de contrato e regenerar derivados, preservando traces e políticas.
allowed_files:
- .a2a/agentcards/agent-auditor.agentcard.json
- .a2a/agentcards/agent-root.agentcard.json
- .a2a/agentcards/agent-router.agentcard.json
- .a2a/agentcards/agentcards.index.json
- .a2a/agentcards/arch-advisor.agentcard.json
- .a2a/agentcards/code-review.agentcard.json
- .a2a/agentcards/codegraph-engine.agentcard.json
- .a2a/agentcards/debugger.agentcard.json
- .a2a/agentcards/deep-search.agentcard.json
- .a2a/agentcards/developer.agentcard.json
- .a2a/agentcards/docs-engineer.agentcard.json
- .a2a/agentcards/governance-maintainer.agentcard.json
- .a2a/agentcards/plan-critic.agentcard.json
- .a2a/agentcards/pr-gatekeeper.agentcard.json
- .a2a/agentcards/security-reviewer.agentcard.json
- .a2a/agentcards/test-engineer.agentcard.json
- .githooks/pre-push
- .github/agents/README.md
- .github/agents/agent-auditor.agent.md
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- .github/agents/arch-advisor.agent.md
- .github/agents/catalog.yaml
- .github/agents/code-review.agent.md
- .github/agents/codegraph-engine.agent.md
- .github/agents/debugger.agent.md
- .github/agents/deep-search.agent.md
- .github/agents/developer.agent.md
- .github/agents/docs-engineer.agent.md
- .github/agents/governance-maintainer.agent.md
- .github/agents/plan-critic.agent.md
- .github/agents/pr-gatekeeper.agent.md
- .github/agents/routing-graph.yaml
- .github/agents/security-reviewer.agent.md
- .github/agents/test-engineer.agent.md
- .github/agents/workflows.md
- .github/agents/workflows/invariantes-e-protocolos.md
- .github/agents/workflows/pipeline-templates.json
- .github/prompts/agent-router.prompt.md
- .github/prompts/craft-prompt.prompt.md
- .github/prompts/implement.prompt.md
- .github/prompts/plan-lessons-harvester.prompt.md
- .github/prompts/plan.prompt.md
- .github/skills/agent-contracts/SKILL.md
- .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
- .github/skills/business-rules-governance/SKILL.md
- .github/skills/business-rules-governance/references/detailed-patterns-and-examples.md
- .github/skills/business-rules-governance/references/modo-business-rules.md
- .github/skills/handoff-governance/SKILL.md
- .github/skills/handoff-governance/references/detailed-patterns-and-examples.md
- .github/skills/handoff-governance/references/perfis-execucao-ide.md
- .github/skills/jira-writing-patterns/SKILL.md
- .github/skills/project-scanner/references/modo-binding.md
- deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
- deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
- deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
- deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
- deploy/local-chat-gateway/src/local_chat_gateway/telemetry.py
- deploy/local-chat-gateway/src/local_chat_gateway/turn_recorder.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
- deploy/local-chat-gateway/tests/unit/test_permission_policy.py
- docs/agent-context/ecosystem-bootstrap.md
- docs/agent-context/graph-first-evidence.md
- docs/architecture/model-profiles-allowlist.md
- docs/guides/synth-routing-eval-copilot-sdk-guide.md
- docs/plans/architecture/20261203-104529-capability-first-agents.md
- model-capabilities.yaml
- model-profiles.yaml
- tests/bootstrap/test_ecosystem.py
- tests/bootstrap/test_graph_first.py
- tests/bootstrap/test_protocol_extensions.py
- tests/context_insight_visualizer/test_agent_invocations.py
- tests/evals/agent_parity_cases.yaml
- tests/evals/evolution_pair_eval.py
- tests/evals/test_agent_parity_cases.py
- tests/governance_audit/test_catalog_modes.py
- tests/governance_audit/test_consolidacao_orfaos.py
- tests/governance_audit/test_model_allowlist_governance.py
- tests/governance_audit/test_otel_handoff_hydration_governance.py
- tests/governance_audit/test_pipeline_templates.py
- tests/governance_audit/test_sync_execution_protocol_invariants.py
- tests/model_profiles/test_capabilities.py
- tests/model_profiles/test_hierarchy_allowlist.py
- tests/model_profiles/test_local_profiles.py
- tests/model_profiles/test_restore.py
- tests/model_profiles/test_safety_and_resolver_reuse.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- tests/otel_langfuse/test_models.py
- tools/agent_protocol_sync/sync_execution_protocol.py
- tools/agent_router_return_sync/sync_router_return.py
- tools/agentcard_exporter/export_agentcards.py
- tools/bootstrap/__main__.py
- tools/bootstrap/cli.js
- tools/context-insight-visualizer/generator/extractor.py
- tools/context-insight-visualizer/hooks/record-subagent.js
- tools/context-insight-visualizer/schemas/insight-data.schema.json
- tools/export_bundle.py
- tools/headless-governance-runner/src/governance_runner/execution_profile.py
- tools/headless-governance-runner/src/governance_runner/routing/graph_loader.py
- tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py
- tools/headless-governance-runner/src/governance_runner/routing/handoff.py
- tools/headless-governance-runner/src/governance_runner/routing/model.py
- tools/headless-governance-runner/src/governance_runner/routing/router.py
- tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json
- tools/headless-governance-runner/src/governance_runner/routing/state_machine.py
- tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
- tools/headless-governance-runner/src/governance_runner/synth/agent_parity.py
- tools/headless-governance-runner/src/governance_runner/synth/evaluator.py
- tools/headless-governance-runner/src/governance_runner/synth/use_cases.py
- tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py
- tools/headless-governance-runner/tests/routing_unit/test_TC06_state_machine_illegal_transition.py
- tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py
- tools/headless-governance-runner/tests/routing_unit/test_graph_loader.py
- tools/headless-governance-runner/tests/routing_unit/test_handoff.py
- tools/headless-governance-runner/tests/routing_unit/test_smoke_end_to_end.py
- tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
- tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
- tools/hooks/receipt_mcp.js
- tools/hooks/validate_step_receipt.js
- tools/model_profiles/apply.py
- tools/model_profiles/capabilities.py
- tools/model_profiles/hierarchy.py
- tools/model_profiles/planning.py
- tools/model_profiles/resolver.py
- tools/model_profiles/restore.py
related-planning-doc: N/A
human_approval_decision:
  received: true
  date: '2026-12-03'
  scope: Arquitetura e autorização de implementação na conversa; gate independente não concluído
approved_at: '2026-12-03'
approved_by: Usuário — autorização expressa nesta conversa
independent_review_disposition: Dispensada expressamente pelo usuário nesta conversa, após explicação do gate
  pendente. Nenhum parecer emitido.
---

# Capability-First Agents

## Decisão solicitada

Aprovar ou rejeitar a arquitetura, os limites de acesso e a sequência incremental aqui propostos. Após aprovação, detalhar os lotes executáveis em plano de implementação vinculado e passar pelas etapas R-064/R-065. O escopo aprovado pelo usuário preserva os 15 agentes, os modelos atuais e a independência de security-reviewer, plan-critic, developer e test-engineer.

## Correções incorporadas na revisão

A revisão consolida o complemento no plano de arquitetura existente. Fixa o percurso do modo e a versão autoritativa, explicita a recuperação Graph-First, detalha a matriz por capacidade, fecha a fronteira de Jira e atribui a validação independente de regras ao code-review. Adiciona marcos e microtarefas, testes, rastreabilidade e rollback com preservação dos históricos. Mantém o inventário, a revisão, a aprovação e a execução como estados distintos.

## Estado verificado

Baseline de planejamento: ponta remota de develop, `64ef469ad2e67881ae2a34f464a17b94117c1b04`. O catálogo de 15 agentes e nove famílias com modos explícitos, o grafo, os templates, os frontmatters e os testes foram inspecionados nessa revisão. O grafo usa `modo` e `modo_revisao`; `advisory_read_only` é política de acesso, enquanto `solution`, `prompt_synthesis` e `performance` identificam capacidades. `Aresta`, `DecisaoRota` e `EtapaSpec` ainda não declaram `agent_mode`. O validator já reserva `step_delta.mode` para `mutation` e `readonly_analysis`.

No SHA fixado foram executados `test_catalog_modes.py`, `test_default_execution_cost_and_cross_provider_review` e `test_active_catalog_is_used_by_profile_plan` por pytest offline. Resultado: 31 passaram e dois falharam. As falhas preexistentes são custo/diversidade e elegibilidade do perfil canônico. Reproduzir a baseline no início, classificar o delta e exigir zero falhas novas. O plano preserva os modelos e as políticas da baseline. Caso os checks obrigatórios continuem vermelhos, a integração depende de regularização ou decisão formal em escopo próprio.

A tentativa read-only de Graph-First para grounding e impacto de `tools/hooks/receipt_mcp.js` retornou `PROJECT_OR_GRAPH_UNAVAILABLE` no checkout isolado. O mapa estático abaixo indica o alcance previsto. A evidência exigida precisa ser obtida no snapshot autorizado antes da mutação correspondente.

## Identidade, contratos e migração

- Usar `agent` e `agent_mode` como identidade canônica. `agent:modo` é a representação de leitura. Armazenar os dois campos separadamente para comportar `business_rules:extract` e `business_rules:validate`.
- Usar o catálogo atual como fonte de defaults, aliases e política por modo. Preservar objetivo, ativação, escopo, não escopo, skills, entrada, saída e conclusão. Completar com responsabilidade cognitiva, precondições, acesso, referência ao risco e à política de modelos, contrato de saída, evidências exigidas e transições. Defaults e submodos ambíguos bloqueiam a configuração. A T-01 recenseia acesso, ferramentas, entradas, saídas, handoffs e possíveis duplicações por modo.
- Resolver alias de entrada e seu modo canônico, consultar o workflow/etapa, validar o modo e preencher default somente quando a etapa permitir. Conflito entre alias, modo explícito e etapa é erro. A seleção é determinística e o downstream recebe o modo autorizado. Troca só via transição permitida ou retorno ao router. Propagar o par em grafo, pipeline, decisão, handoff, runner, despacho, receipt, derivados e telemetria.
- Aceitar `modo` ou `modo_revisao` legados em locais inventariados, mediante tradução inequívoca. `step_delta.mode`, `graph_requirement.mode`, `graph_mode`, perfil FAST/STANDARD/STRICT, perfil de modelos, estado e política de acesso permanecem independentes. Contratos de legado só aceitam omissão onde houver default determinístico permitido.
- Vincular consulta de receipt a agent, agent_mode, etapa, workflow, trace, handoff_seq, saída, perfil, escopo e evidências do despacho. Rejeitar receipt diferente, modo ausente obrigatório, mudança silenciosa, escopo ou saída incompatíveis e evidência insuficiente. Um modo restrito não substitui um gate mais amplo.
- Preservar Agent-First, Flat Delegation, Context Firewall, Context Mode, Least-Tools, Graph-First, Evidence-First, HITL e a classificação de risco existente. Carregar guardrails comuns e apenas as skills do modo. Autorizações efetivas derivam de ferramentas, escopo, etapa, risco e runtime. Um campo de modo ou de receipt não autoriza efeito externo.

## Contrato de migração sem downgrade

1. O catálogo é canônico para identidade, defaults, aliases, responsabilidade e skills. O grafo e os templates são canônicos para a capacidade autorizada por etapa e obrigatoriedade de modo. A decisão registrada pelo runtime é canônica para a ocorrência concreta, com `workflow_trace_id`, etapa, `handoff_seq`, agente, `agent_mode`, perfil, escopo, versão/política de despacho e referência à evidência estrutural. A versão é a do contrato/projeção existente evoluído, vinculada ao trace no início; o LLM jamais a seleciona.
2. Normalizar aliases antes da composição; registrar origem e chave canônica; rejeitar conflito, mudança de responsabilidade, escalada de ferramentas e alias para operação externa sem gate próprio. Defaults somente no par etapa e contrato que os declara. A composição em `execution_profile.py` preserva o modo e sua obrigatoriedade mesmo quando reduz ou amplia etapas; re-triagem só reusa a identidade se uma nova decisão autoritativa a confirmar.
3. O receipt e os Stop Hooks consultam o registro do despacho para verificar o par, o trace, a etapa, a sequência, escopo, evidência e saída. Reject de receipt legado sem modo em despacho novo, de versão omitida para forçar compatibilidade, de modo divergente e de receipt entre traces. Reenvio idêntico, aferido por conteúdo canônico no identificador da ocorrência, retorna o resultado já registrado sem novo efeito. Reenvio conflitante bloqueia. Mudança de modo requer transição autorizada com novo despacho e identidade registrada.
4. Publicar T-03/T-04/T-05 em um lote atômico ou em dois estados explicitamente testados: leitores novos capazes de ler traces legados e produtores ainda legados; depois, produtores novos com leitores novos obrigatórios. Compatibilidade só para traces identificados como legados, sem modo obrigatório no contrato original, com encerramento definido no corte. Encerrar a janela após drenar ou converter com validação os traces antigos. Leitor antigo diante de despacho novo falha explicitamente; rollback de produtor nunca rebaixa traces novos em curso. `agent_mode` permanece independente de `step_delta.mode`, operação de grafo, perfil, estado e acesso.

### Percurso, alcance e fonte canônica

| Fronteira | Produtores e consumidores | Invariante |
|---|---|---|
| Entrada e normalização | Prompts agent-router, plan, implement, craft-prompt e plan-lessons-harvester; Agent Router; catálogo; entradas CLI/IDE/gateway | Prompts que acionam capacidades passam a intenção explícita ao ponto existente de resolução. A T-01 confirma referências reais e distingue menção de despacho. |
| Rota e composição | routing-graph.yaml, workflows.md, invariantes-e-protocolos.md, pipeline-templates.json, execution_profile.py e perfil de execução IDE | Preservar modo sob inserção, remoção e reordenação permitida de etapas, incluindo fallback e branches condicionais. |
| Estado e despacho | Modelos e schema do runner, loader, router, máquina de estados, handoff, Agent Root, `next_dispatch`, runtime gateway | Autorização registrada uma vez por ocorrência. Normalização preserva agente, modo, restrições e proveniência. |
| Validação | Schemas de despacho e receipt, Governance Receipt, `validate_step_receipt.js`, Stop Hooks, gateway e sessões do runner | Somente o registro do despacho governa o aceite. Leitores e validadores preservam replay, evidência e limites de mutação. |
| Derivação e observação | Sincronizadores de protocolo e retorno, exportador de AgentCards, testes, telemetria e Context Insight | Derivados vêm dos contratos existentes. Campo não observável é explícito; observação nunca substitui autoridade. |

A T-01 busca produtores, transformações e leitores do JSON/estado por símbolos e chaves, incluindo caminhos indiretos nos geradores e nos prompts. Se a evidência encontrar outro consumidor material, registrar o caminho e atualizar o plano antes de escrever. Um caminho auditado entra no conjunto de escrita somente se houver necessidade comprovada.

## Matriz final proposta

Os modelos e modos explícitos abaixo vêm do catálogo da baseline. O comportamento implícito será formalizado sem ampliar permissões. Os defaults propostos precisam ser confirmados no inventário de workflows.

| Agente | Modelo atual | Modos explícitos | Comportamento principal proposto |
|---|---|---|---|
| `agent-router` | Gemini 4 Hydrogen | implícito | triagem e roteamento |
| `agent-root` | Gemini 4 Hydrogen | implícito | orquestração e despacho |
| `deep-search` | Gemini 4 Hydrogen | implícito | pesquisa com fontes |
| `agent-auditor` | GPT-6.2 Sol | repo_hygiene | auditoria sem remediação |
| `governance-maintainer` | Claude Sonnet 5.5 | create, binding | manutenção governada |
| `pr-gatekeeper` | Gemini 4 Hydrogen | jira_write | gates de PR |
| `plan-critic` | GPT-6.2 Sol | implícito | revisão cética independente |
| `codegraph-engine` | MAI Code 2 Flash | context_grounding, impact_analysis, call_chain, dataflow, architecture_analysis, cross_repo, structural_delta, migration_validation, index_health | modo explícito nas operações exigidas |
| `code-review` | GPT-6.2 Sol | geral, somente_estilo, performance, compliance, devops, adr | geral, read-only |
| `debugger` | Claude Opus 5.5 | triage | diagnóstico profundo read-only |
| `docs-engineer` | Claude Haiku 5.5 | business_rules | author, materialização documental |
| `security-reviewer` | GPT-6.2 Sol | implícito | revisão defensiva independente |
| `arch-advisor` | Claude Sonnet 5.5 | requirements, refactoring_planning, test_strategy, ddd, solution, feature_planning, prompt_synthesis | advisory read-only, modo de fase quando exigido |
| `developer` | MAI Code 2 | database | implementação aprovada |
| `test-engineer` | MAI Code 2 | implícito | verificação comportamental independente |

### Aliases e skills existentes por modo

- **agent-auditor** — `repo_hygiene` → repository-hygiene-patterns. Aliases: `repo-hygiene-auditor` → `agent-auditor:repo_hygiene`.
- **governance-maintainer** — `create` → governance-factory-patterns; `binding` → project-scanner. Aliases: `governance-factory` → `governance-maintainer:create`, `binding-initializer` → `governance-maintainer:binding`.
- **pr-gatekeeper** — `jira_write` → jira-mcp, jira-writing-patterns.
- **codegraph-engine** — `context_grounding` → codegraph-optave-usage; `impact_analysis` → codegraph-optave-usage; `call_chain` → codegraph-optave-usage; `dataflow` → codegraph-optave-usage; `architecture_analysis` → codegraph-optave-usage; `cross_repo` → codegraph-optave-usage; `structural_delta` → codegraph-optave-usage; `migration_validation` → codegraph-optave-usage; `index_health` → codegraph-optave-usage.
- **code-review** — `geral` → code-review-patterns, plan-conformance-patterns; `somente_estilo` → code-review-patterns; `performance` → performance-engineering-patterns, code-review-patterns; `compliance` → compliance-governance-patterns, code-review-patterns; `devops` → devops-agent-patterns, code-review-patterns; `adr` → code-review-patterns. Aliases: `performance-agent` → `code-review:performance`, `compliance-guardrails` → `code-review:compliance`, `devops-engineer` → `code-review:devops`, `adr-sentinel` → `code-review:adr`.
- **debugger** — `triage` → code-tracing, structured-intake-patterns. Aliases: `bug-triage` → `debugger:triage`.
- **docs-engineer** — `business_rules` → business-rules-governance. Aliases: `business-rules-extractor` → `docs-engineer:business_rules`.
- **arch-advisor** — `requirements` → requirements-engineering-patterns, structured-intake-patterns; `refactoring_planning` → refactoring-planning-patterns, design-pattern-selection-patterns; `test_strategy` → test-coverage-governance; `ddd` → refactoring-planning-patterns; `solution` → task-decomposition-patterns, design-pattern-selection-patterns; `feature_planning` → task-decomposition-patterns; `prompt_synthesis` → prompt-engineering-patterns. Aliases: `requirements-analyst` → `arch-advisor:requirements`, `refactor-planner` → `arch-advisor:refactoring_planning`, `test-strategy` → `arch-advisor:test_strategy`, `ddd-bounded-context-mapper` → `arch-advisor:ddd`, `tech-solution-architect` → `arch-advisor:solution`, `feature-planner` → `arch-advisor:feature_planning`, `prompt-structuring` → `arch-advisor:prompt_synthesis`.
- **developer** — `database` → specialist-hybrid-advisory-implementation-patterns. Aliases: `database-specialist` → `developer:database`.

### Chaves finais e contratos por capacidade

A tabela anterior vincula cada chave ao arquivo físico `.github/agents/<agent>.agent.md`, ao modelo de baseline e à execução por perfil. Para as responsabilidades únicas agent-root, agent-router, deep-search, plan-critic, security-reviewer e test-engineer, a projeção utiliza o identificador reservado `default` para o comportamento existente, sem criar modos ou skills novos. Os demais defaults usam a tabela abaixo. O perfil de modelos continua estático por agente; os pisos e os limites de enforcement são definidos neste plano.

| Identidade padrão | Natureza e acesso | Preconditions, entrada e saída mínimas |
|---|---|---|
| agent-root:default | Orquestração, sem delegação extra | Fluxo e despacho autorizados → handoff/receipt; contexto e permissões do trace. |
| agent-router:default | Classificação, sem mutação de aplicação | intenção e contexto permitidos → decisão registrada; re-triagem com nova autoridade. |
| deep-search:default | Pesquisa read-only | Pergunta, escopo e fontes permitidos → resposta rastreável e limitações. |
| plan-critic:default | Crítica independente read-only | Plano e snapshot aprovados para revisão → parecer com veredito e evidências. |
| security-reviewer:default | Revisão defensiva read-only | Diff, escopo e evidências → achados ou ausência fundamentada. |
| test-engineer:default | Testes, com escrita apenas quando autorizada | Plano/escopo e rubrica → estratégia ou resultados verificáveis por etapa. |
| agent-auditor:default | Auditoria sem remediação | Alvo permitido e evidência → diagnóstico verificável ou zero achados. |
| governance-maintainer:default | Manutenção com autorização de etapa | Diagnóstico de governança e destinos aprovados → proposta ou deltas autorizados. |
| pr-gatekeeper:default | Gates de PR, com ações autorizadas nesse recurso | PR e verificações → decisão ou operação autorizada de PR; sem herdar autorização Jira. |
| codegraph-engine:context_grounding | Operação determinística, somente se etapa permite default | Projeto, snapshot e alvos autorizados → evidência com proveniência; etapa especializada exige operação explícita. |
| code-review:geral | Revisão read-only | Diff, escopo e critérios → veredito, severidades e evidência arquivo:linha. |
| debugger:default | Diagnóstico profundo read-only | Problema e escopo → hipóteses concorrentes, causa, evidências e próxima verificação. |
| docs-engineer:author | Materialização documental confinada | Entrada, destino e gate aplicável → documento e evidência de conformidade. |
| arch-advisor:default | Análise consultiva read-only | Objetivo e contexto → aconselhamento delimitado; etapas de fase especializada exigem modo explícito. |
| developer:default | Implementação autorizada | Plano, allowlist e etapa → delta, evidências e testes; sem extensão silenciosa de escopo. |

**Classificação.** Modos cognitivos: arquitetura, documentação e auditoria. Profundidade: debugger triage versus default. Lentes: code-review geral/estilo/performance/compliance/devops/ADR. Especialização tecnológica: developer database. Operações determinísticas: CodeGraph e operações equivalentes de binding. Efeito externo: jira_write com discriminante de operação. Uma variação interna continua parâmetro quando não altera contrato ou política.

**Como ler a matriz detalhada.** As ferramentas por agente são o teto observado no catálogo, não uma permissão por modo. Na execução, usar apenas o subconjunto necessário que também esteja autorizado pela etapa e pelo cliente. Skills comuns efetivas são as transversais obrigatórias do protocolo/agent; `related_skills` é biblioteca de referências, nunca ordem de carga. Nos modos especializados, a coluna de skills do catálogo vincula as referências requeridas. Preconditions cumulativas são etapa e capacidade válidas, ferramentas permitidas, risco e evidências obrigatórias do workflow, e autorização de efeito quando houver. Transições elegíveis são conclusão da etapa prevista ou retorno/re-triagem autorizada; mudanças específicas de fase são descritas nas fronteiras abaixo. As evidências por capacidade são o artefato de saída, sua proveniência e o receipt ligado ao trace, além de prova estrutural ou confirmação conforme a etapa. IDs de workflow na matriz são referências diretas observadas no grafo/templates; o inventário revisa consumidores indiretos antes de ativar.

### Skills, ferramentas e consumidores existentes

| Agente físico | Biblioteca de skills catalogada | Ferramentas catalogadas (teto declarativo) | Workflows com referência direta encontrada |
|---|---|---|---|
| `agent-router.agent.md` | context-mode, agent-contracts, handoff-governance, confidence-fallback-policy, agent-observability-otel | read_file, file_search, grep_search, list_dir, ask_questions, run_subagent, context-mode/ctx_search | Despacho indireto/consultivo a confirmar na T-01 |
| `agent-root.agent.md` | agent-contracts, handoff-governance | ask_questions, run_subagent, context-mode/ctx_index, context-mode/ctx_search, context-mode/ctx_resume | Despacho indireto/consultivo a confirmar na T-01 |
| `deep-search.agent.md` | context-mode, terminal-governance, tavily, prompt-engineering-patterns, agent-contracts, handoff-governance, confidence-fallback-policy | grep_search, file_search, list_dir, run_subagent, run_in_terminal, tavily/tavily_search, tavily/tavily_extract, tavily/tavily_crawl, tavily/tavily_map, tavily/tavily_research, context-mode/ctx_execute, context-mode/ctx_index, context-mode/ctx_search, context-mode/ctx_batch | WORKFLOW-TECHNICAL-ANALYSIS, WORKFLOW-GOVERNANCE-MAINTENANCE, WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION, WORKFLOW-FRAMEWORK-MIGRATION, WORKFLOW-PROMPT-SYNTHESIS |
| `agent-auditor.agent.md` | governance-audit-patterns, agent-contracts, code-review-patterns, agent-safety-guardrails, context-mode, handoff-governance | grep_search, file_search, list_dir, run_subagent, context-mode/ctx_search, context-mode/ctx_batch, context-mode/ctx_execute, context-mode/ctx_index | WORKFLOW-GOVERNANCE-MAINTENANCE, WORKFLOW-RELEASE-READINESS |
| `governance-maintainer.agent.md` | efficient-batch-code-modification, context-mode, governance-factory-patterns, agent-contracts, handoff-governance, yaml-governance | grep_search, file_search, list_dir, get_errors, ask_questions, run_subagent, context-mode/ctx_batch, context-mode/ctx_execute, context-mode/ctx_search, context-mode/ctx_index | WORKFLOW-GOVERNANCE-MAINTENANCE |
| `pr-gatekeeper.agent.md` | verification-before-completion, git-governance, agent-contracts, terminal-governance, embedded-runtime-governance, jira-mcp, jira-writing-patterns | grep_search, file_search, list_dir, run_in_terminal, context-mode/ctx_batch, ask_questions, run_subagent, context-mode/ctx_search, context-mode/ctx_index, mcp-atlassian/jira_get_issue, mcp-atlassian/jira_search, mcp-atlassian/jira_get_transitions, mcp-atlassian/jira_add_comment, mcp-atlassian/jira_transition_issue, mcp-atlassian/jira_create_issue, mcp-atlassian/jira_update_issue | WORKFLOW-RELEASE-READINESS, WORKFLOW-FEATURE-DEVELOPMENT |
| `plan-critic.agent.md` | plan-conformance-patterns, verification-before-completion, context-mode, agent-contracts, handoff-governance, agent-safety-guardrails, security-review-patterns, code-review-patterns, confidence-fallback-policy, governance-audit-patterns | grep_search, file_search, list_dir, ask_questions, run_subagent, context-mode/ctx_search, context-mode/ctx_batch, context-mode/ctx_index | WORKFLOW-BUG-FIX, WORKFLOW-REFACTORING, WORKFLOW-FEATURE-DEVELOPMENT, WORKFLOW-GOVERNANCE-MAINTENANCE, WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION, WORKFLOW-FRAMEWORK-MIGRATION, WORKFLOW-UI-LAYOUT |
| `codegraph-engine.agent.md` | codegraph-optave-usage, context-mode, terminal-governance, agent-contracts, handoff-governance | run_in_terminal, context-mode/ctx_execute, context-mode/ctx_batch, context-mode/ctx_index, context-mode/ctx_search, codegraph/query, codegraph/module_map, codegraph/fn_impact, codegraph/find_cycles, codegraph/context | WORKFLOW-BUG-FIX, WORKFLOW-REFACTORING, WORKFLOW-TECHNICAL-ANALYSIS, WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION, WORKFLOW-RELEASE-READINESS, WORKFLOW-PROMPT-SYNTHESIS, WORKFLOW-FEATURE-DEVELOPMENT, WORKFLOW-GOVERNANCE-MAINTENANCE, WORKFLOW-FRAMEWORK-MIGRATION, WORKFLOW-UI-LAYOUT |
| `code-review.agent.md` | code-review-patterns, code-tracing, agent-contracts, terminal-governance, context-mode | list_dir, grep_search, file_search, run_in_terminal, context-mode/ctx_batch, context-mode/ctx_execute, context-mode/ctx_search, context-mode/ctx_index | WORKFLOW-REFACTORING, WORKFLOW-TECHNICAL-ANALYSIS, WORKFLOW-RELEASE-READINESS, WORKFLOW-BUG-FIX, WORKFLOW-FEATURE-DEVELOPMENT, WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION, WORKFLOW-FRAMEWORK-MIGRATION, WORKFLOW-UI-LAYOUT |
| `debugger.agent.md` | code-tracing, structured-intake-patterns, jira-mcp, terminal-governance, agent-contracts, context-mode | list_dir, grep_search, file_search, run_in_terminal, context-mode/ctx_batch, context-mode/ctx_execute, run_subagent, context-mode/ctx_search, context-mode/ctx_index, get_errors, ask_questions, mcp-atlassian/jira_get_issue, mcp-atlassian/jira_search | WORKFLOW-BUG-FIX |
| `docs-engineer.agent.md` | documentation-writing-patterns, mermaid-diagrams, agent-contracts, verification-before-completion | grep_search, file_search, list_dir, ask_questions, get_errors, run_subagent, context-mode/ctx_execute, context-mode/ctx_search, context-mode/ctx_batch, context-mode/ctx_index, mcp-atlassian/jira_get_issue, mcp-atlassian/jira_search | WORKFLOW-REFACTORING, WORKFLOW-GOVERNANCE-MAINTENANCE, WORKFLOW-FRAMEWORK-MIGRATION, WORKFLOW-BUG-FIX, WORKFLOW-FEATURE-DEVELOPMENT, WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION, WORKFLOW-RELEASE-READINESS, WORKFLOW-UI-LAYOUT |
| `security-reviewer.agent.md` | security-review-patterns, code-review-patterns, agent-contracts, handoff-governance, confidence-fallback-policy, terminal-governance, context-mode | list_dir, grep_search, file_search, run_in_terminal, context-mode/ctx_batch, context-mode/ctx_execute, run_subagent, context-mode/ctx_search, context-mode/ctx_index | WORKFLOW-TECHNICAL-ANALYSIS, WORKFLOW-FEATURE-DEVELOPMENT, WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION, WORKFLOW-RELEASE-READINESS, WORKFLOW-BUG-FIX, WORKFLOW-REFACTORING, WORKFLOW-FRAMEWORK-MIGRATION |
| `arch-advisor.agent.md` | agent-contracts, context-mode, specialist-hybrid-advisory-implementation-patterns, design-pattern-selection-patterns, integration-contract-analysis, requirements-engineering-patterns, refactoring-planning-patterns, test-coverage-governance, task-decomposition-patterns, structured-intake-patterns, figma-mcp, jira-mcp | file_search, grep_search, list_dir, ask_questions, figma/get_file_nodes, figma/get_styles, figma/get_component_sets, mcp-atlassian/jira_get_issue, mcp-atlassian/jira_search, context-mode/ctx_search, context-mode/ctx_batch, context-mode/ctx_index, context-mode/ctx_resume | WORKFLOW-BUG-FIX, WORKFLOW-REFACTORING, WORKFLOW-TECHNICAL-ANALYSIS, WORKFLOW-FEATURE-DEVELOPMENT, WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION, WORKFLOW-FRAMEWORK-MIGRATION, WORKFLOW-RELEASE-READINESS, WORKFLOW-PROMPT-SYNTHESIS, WORKFLOW-UI-LAYOUT |
| `developer.agent.md` | verification-before-completion, agent-contracts, context-mode, specialist-hybrid-advisory-implementation-patterns, efficient-batch-code-modification, code-tracing, plan-conformance-patterns | file_search, grep_search, list_dir, context-mode/ctx_search, context-mode/ctx_batch, context-mode/ctx_index, context-mode/ctx_resume, get_errors, run_in_terminal, context-mode/ctx_execute | WORKFLOW-BUG-FIX, WORKFLOW-REFACTORING, WORKFLOW-FEATURE-DEVELOPMENT, WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION, WORKFLOW-FRAMEWORK-MIGRATION, WORKFLOW-UI-LAYOUT |
| `test-engineer.agent.md` | verification-before-completion, agent-contracts, context-mode, specialist-hybrid-advisory-implementation-patterns, test-coverage-governance, test-implementation-backend, test-implementation-frontend, runtime-readiness | file_search, grep_search, list_dir, context-mode/ctx_search, context-mode/ctx_batch, context-mode/ctx_index, context-mode/ctx_resume, get_errors, run_in_terminal, context-mode/ctx_execute | WORKFLOW-BUG-FIX, WORKFLOW-FEATURE-DEVELOPMENT, WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION, WORKFLOW-FRAMEWORK-MIGRATION, WORKFLOW-REFACTORING, WORKFLOW-UI-LAYOUT |

### Contratos de capacidades especializadas

A tabela incorpora os contratos vigentes como base. As quatro linhas de regras de negócio abaixo são o contrato alvo que substitui a ambiguidade anterior. A conclusão de cada linha está sujeita aos controles cumulativos da seção precedente.

| Identidade operacional | Responsabilidade | Skills específicas | Preconditions do modo | Entrada e saída | Evidência e conclusão |
|---|---|---|---|---|---|
| `agent-auditor:repo_hygiene` | Auditar higiene do repositório (documentação essencial, versionamento seguro, automação de engenharia). | repository-hygiene-patterns | Pedido de auditoria de README, LICENSE, CONTRIBUTING, .gitignore, lockfile, CI ou higiene de repo. | Repositório ou caminho alvo. → Diagnóstico de maturidade por categoria, tabela de gaps com severidade e handoffs priorizados. | Relatório emitido; remediação vai a docs-engineer ou code-review modo devops. |
| `governance-maintainer:create` | Criar ou revisar agent, skill, prompt ou stack pelo fluxo Factory Pattern. | governance-factory-patterns | Pedido de criar ou revisar artefato de governança (agent, skill, prompt, stack). | Tipo, nome, domínio e síntese da etapa deep-search anterior (obrigatória para materializar). → Artefato materializado, catálogos atualizados e bloco de validações. | Validações verdes; sem pesquisa prévia entrega só o plano de criação ou retorna blocked (pesquisa_previa_ausente) se pedida a materialização. |
| `governance-maintainer:binding` | Inicializar o binding R-034: escanear projetos (read-only) e gerar ou completar adapters locais e o catálogo de projetos. | project-scanner | Pedido de inicializar binding, escanear projeto, gerar ou completar adapters locais ou projects.local.yaml. | Caminho do projeto, stack detectada e modo de execução (scan, generate-one ou batch); projetos já registrados. → Relatório de scan, adapters criados ou completados em local/, catálogo de projetos atualizado e pendências. | Gate de aprovação cumprido antes de gravar; gravação fora de local/ bloqueada com orientação; backfill nunca sobrescreve arquivo existente. |
| `pr-gatekeeper:jira_write` | Executar escrita externa autorizada no Jira. | jira-mcp, jira-writing-patterns | Pedido explícito de criar, atualizar, comentar ou transicionar issue Jira. | Operação e alvo explícitos; para criar ou atualizar, active_plan_ref aprovado e aderente ao escopo. → Resultado da operação confirmada ou estado blocked com o motivo. | Confirmação explícita via ask_questions na mesma etapa; transição validada por leitura antes de escrever. |
| `codegraph-engine:context_grounding` | Localiza simbolos e relacoes iniciais e usa o modo de arquitetura para alvos sem simbolo | codegraph-optave-usage | graph_requirement aplicado pelo pipeline. | Projeto e escopo definidos no despacho. → graph_evidence com snapshot, cobertura e proveniencia. | Evidencia validada ou limitacao registrada. |
| `codegraph-engine:impact_analysis` | Consulta consumidores e blast radius | codegraph-optave-usage | graph_requirement aplicado pelo pipeline. | Projeto e escopo definidos no despacho. → graph_evidence com snapshot, cobertura e proveniencia. | Evidencia validada ou limitacao registrada. |
| `codegraph-engine:call_chain` | Consulta cadeia de chamadas | codegraph-optave-usage | graph_requirement aplicado pelo pipeline. | Projeto e escopo definidos no despacho. → graph_evidence com snapshot, cobertura e proveniencia. | Evidencia validada ou limitacao registrada. |
| `codegraph-engine:dataflow` | Consulta fluxo de dados quando indexado | codegraph-optave-usage | graph_requirement aplicado pelo pipeline. | Projeto e escopo definidos no despacho. → graph_evidence com snapshot, cobertura e proveniencia. | Evidencia validada ou limitacao registrada. |
| `codegraph-engine:architecture_analysis` | Resume a estrutura publicada | codegraph-optave-usage | graph_requirement aplicado pelo pipeline. | Projeto e escopo definidos no despacho. → graph_evidence com snapshot, cobertura e proveniencia. | Evidencia validada ou limitacao registrada. |
| `codegraph-engine:cross_repo` | Consulta integracoes federadas | codegraph-optave-usage | graph_requirement aplicado pelo pipeline. | Projeto e escopo definidos no despacho. → graph_evidence com snapshot, cobertura e proveniencia. | Evidencia validada ou limitacao registrada. |
| `codegraph-engine:structural_delta` | Compara geracoes publicadas | codegraph-optave-usage | graph_requirement aplicado pelo pipeline. | Projeto e escopo definidos no despacho. → graph_evidence com snapshot, cobertura e proveniencia. | Evidencia validada ou limitacao registrada. |
| `codegraph-engine:migration_validation` | Compara a cobertura estrutural observada | codegraph-optave-usage | graph_requirement aplicado pelo pipeline. | Projeto e escopo definidos no despacho. → graph_evidence com snapshot, cobertura e proveniencia. | Evidencia validada ou limitacao registrada. |
| `codegraph-engine:index_health` | Verifica a geracao e a atualidade | codegraph-optave-usage | graph_requirement aplicado pelo pipeline. | Projeto e escopo definidos no despacho. → graph_evidence com snapshot, cobertura e proveniencia. | Evidencia validada ou limitacao registrada. |
| `code-review:geral` | Revisar o diff em todas as dimensões (correção, segurança, convenções, impacto, testes, performance, escopo). | code-review-patterns, plan-conformance-patterns | Padrão nos gates de workflow e em chamadas sem modo_revisao. | Diff, PR ou caminho do arquivo e stack. → Parecer por severidade (bloqueador, alta, sugestão, aprovação) com arquivo:linha e veredito. | Parecer emitido com veredito e handoffs sugeridos. |
| `code-review:somente_estilo` | Verificar apenas convenções documentadas de nomenclatura, formatação e estilo. | code-review-patterns | modo_revisao somente_estilo ou pedido restrito a estilo e convenções. | Diff ou arquivo e stack. → Achados com adapter, regra, evidência e arquivo:linha; cosméticos como sugestão. | Parecer de estilo emitido ou lacuna de convenção declarada. |
| `code-review:performance` | Revisar degradação de performance com evidência (Core Web Vitals, N+1, latência, plano de query). | performance-engineering-patterns, code-review-patterns | modo_revisao performance ou pedido restrito a performance. | Diff, PR ou arquivos e camada (frontend, backend ou banco). → Parecer por severidade com padrão, arquivo:linha, métrica e veredito. | Veredito APROVADO, APROVADO COM RESSALVAS ou BLOQUEADO. |
| `code-review:compliance` | Apontar gaps técnicos de controle (trilha de auditoria, RBAC, retenção, dado pessoal) na aplicação. | compliance-governance-patterns, code-review-patterns | modo_revisao compliance ou pedido de avaliação SOC 2, GDPR/LGPD, HIPAA ou ISO 27001. | Diff, PR ou arquivos e framework regulatório aplicável. → Gaps por severidade com controle ausente, arquivo:linha e veredito. | Veredito CONFORME, GAPS IDENTIFICADOS ou NÃO CONFORME; vulnerabilidade explorável vai a security-reviewer. |
| `code-review:devops` | Revisar Dockerfile, manifests Kubernetes, pipelines de CI/CD e IaC. | devops-agent-patterns, code-review-patterns | modo_revisao devops ou pedido de revisão de artefato de infraestrutura. | Caminho do artefato ou diff e tipo (Dockerfile, Kubernetes, CI/CD, IaC). → Parecer por severidade com categoria, arquivo:linha e veredito. | Veredito emitido; segredo ou imagem vulnerável vai a security-reviewer. |
| `code-review:adr` | Verificar se o diff respeita ADRs vigentes e se mudança de alto impacto tem ADR. | code-review-patterns | modo_revisao adr ou pedido de conformidade arquitetural de código ou de blueprint/design informado sem plano materializado. | Diff, PR ou blueprint inline e repositório de ADRs. → Violação, ADR obsoleto ou ADR ausente com ADR citado, arquivo:linha e veredito. | Parecer emitido; sem docs/adr declara a lacuna; redação de ADR vai a docs-engineer. |
| `debugger:triage` | Triar bugs e regressões com reprodução, hipótese de causa raiz, blast radius proativo e plano mínimo de correção, sem implementar a solução. | code-tracing, structured-intake-patterns | Pedido de triagem, classificação de severidade, reprodução ou análise de impacto de bug, regressão ou correção proposta. | Stack trace, log, relato ou issue (Jira somente leitura), e blast radius da etapa codegraph-engine quando houver. → Triagem com hipótese de causa raiz, evidência arquivo:linha, blast radius, plano de correção mínimo e testes recomendados. | Plano submetido à validação do dev; bug não reproduzível declara a limitação e a evidência faltante; materialização do plano pelo docs-engineer. |
| `arch-advisor:requirements` | Elicitar e estruturar requisitos de negócio (EARS, Gherkin, FURPS+) antes de qualquer decisão técnica. | requirements-engineering-patterns, structured-intake-patterns | Pedido de negócio ambíguo, incompleto ou com solução técnica prematura; pedido explícito de especificar requisitos. | Pedido do stakeholder (citação literal) e contexto do projeto; Figma e Jira somente leitura. → Requisitos REQ-NNN com Gherkin, FURPS+, ameaças e lacunas, em plano de requisitos para materialização. | Ambiguidade resolvida via ask_questions; handoff para os modos solution ou test_strategy; materialização pelo docs-engineer. |
| `arch-advisor:refactoring_planning` | Planejar refatoração estrutural em DAG de etapas atômicas, reversíveis e com safety net. | refactoring-planning-patterns, design-pattern-selection-patterns | Pedido de refatorar, desacoplar, pagar dívida técnica ou migrar estrutura sem mudar comportamento. | Alvo da refatoração e resultado da etapa codegraph-engine (blast radius, ciclos, fan-in e fan-out). → Plano em fases com DAG, safety net, mini-ADR do seam, checklist defensivo e matriz de risco. | Plano submetido à aprovação humana; sem blast radius no despacho retorna blocked com motivo blast_radius_ausente. |
| `arch-advisor:test_strategy` | Definir estratégia de testes por risco, escopo e cobertura sem implementar testes. | test-coverage-governance | Pedido de estratégia, matriz de riscos, cenários ou critérios de aceite de testes antes da autoria. | Escopo do código ou da feature e fluxo de uso (gateway cross-cutting ou consulta de domínio). → Resumo da estratégia, matrizes de cenários com prioridade e risco, critérios de aceite e guardrails. | Despacho aos test-engineers da stack; plano plan_type test-strategy materializado pelo docs-engineer quando solicitado. |
| `arch-advisor:ddd` | Mapear bounded contexts candidatos por nomenclatura de domínio e revelar God Classes e invasões de fronteira. | refactoring-planning-patterns | Pedido de bounded contexts, DDD reverso, candidatos a segregação de módulo ou microsserviço. | Resultado da etapa codegraph-engine (module_map, imports, ciclos); sem ele declare a lacuna. → Tabela de contextos candidatos com evidência de nomenclatura, mapa de calor de acoplamento e achados críticos. | Handoff para os modos refactoring_planning ou solution; ask_questions se o escopo for ambíguo. |
| `arch-advisor:solution` | Avaliar viabilidade e produzir blueprint técnico, contratos de integração e divisão de tarefas por stack. | task-decomposition-patterns, design-pattern-selection-patterns | Pedido de blueprint, contrato OpenAPI, AsyncAPI ou gRPC, modelo de dados, análise técnica, migração de stack ou gate de contrato e segurança. | Estado de workflow, requisitos aprovados e resultado da etapa codegraph-engine; Figma e Jira somente leitura. → Parecer compacto, blueprint com BACKEND_TASKS e FRONTEND_TASKS ou matriz De-Para, conforme o estado ativo. | Handoff formal ao domain router ou ask_questions; plano plan_type architecture materializado pelo docs-engineer, exceto no bug-fix. |
| `arch-advisor:feature_planning` | Decompor requisitos claros de feature nova em micro-tarefas atômicas (2 a 5 min) com dependências, paralelização e critério de pronto verificável. | task-decomposition-patterns | Pedido de planejar ou decompor feature nova, ou issue Jira de feature com requisitos já claros. | Requisitos aprovados ou issue Jira (somente leitura) e allowed_files do plano. → Plano de decomposição com micro-tarefas, checklist defensivo e DoD geral, em plano de feature para materialização. | Retorno ao router com plano_materializacao_pendente; materialização pelo docs-engineer; nunca escreve no Jira. |
| `arch-advisor:prompt_synthesis` | Refinar a solicitacao ambigua ou aberta em prompt estruturado no Problem Space, em loop controlado de ate 5 iteracoes (R-041). | prompt-engineering-patterns | Pedido ambiguo, feature aberta ou nao estruturada apos o Health Check; sintese e refino de prompt (WORKFLOW-PROMPT-SYNTHESIS, /craft-prompt). | Solicitacao do usuario recebida do router e contexto do projeto. → Prompt estruturado com Tier operacional, loop_count e status (refinado, gate_confirmado ou limite_atingido). | Retorno obrigatorio ao agent-router para reavaliar a intencao com o prompt refinado. |
| `developer:database` | Implementar migrações de schema, otimização de queries e integridade referencial com gates destrutivos. | specialist-hybrid-advisory-implementation-patterns | Pedido de migração Flyway, Liquibase ou Alembic, DDL, índice, plano de execução ou implementação e otimização de consulta SQL. | Plano de implementação aprovado (R-064), documentação de schema do projeto e SGBD alvo. → Script de migração com rollback, consulta implementada com bind parameters e evidência de validação. | Operação destrutiva bloqueada com exigência de deprecação; migração só concluída com rollback documentado e validação executada. |
| `docs-engineer:curate` | Curadoria documental | documentation-writing-patterns | Destino e contrato de documentação autorizados | Documentos e fontes → versão curada | Diff e referências; sem mutação de aplicação |
| `docs-engineer:business_rules:extract` | Extração simples e materialização documental | business-rules-governance | Fonte autorizada; análise do advisor apenas se complexa | Módulo e eventual análise → documento BR-NNN | Evidência arquivo:linha e confirmação antes de escrita quando exigida |
| `arch-advisor:business_rules:analyze` | Análise semântica complexa read-only | business-rules-governance | Complexidade constatada no workflow | Fontes e dúvidas → análise verificável para docs-engineer | Referências e lacunas; sem materialização ou validação independente |
| `code-review:business_rules:validate` | Validação independente read-only | business-rules-governance | Gate de preservação e baseline de regras disponíveis | Documento BR-NNN e diff → veredito por regra | Categoria, severidade, arquivo:linha e comparação com baseline |
| `test-engineer:default` com escopo business_rules | Verificação comportamental | Skills de teste já autorizadas na etapa | Workflow exige evidência de comportamento | BR-NNN e rubrica → verificação executada ou restrição registrada | Resultado vinculado à regra e ao trace |

## Fronteiras dos modos consolidados

| Família | Mudança e critério de saída |
|---|---|
| CodeGraph | Nove operações existentes permanecem parametrizadas sobre CodeGraph e `tools.bootstrap.graph_evidence`. Preservar snapshot, cobertura e proveniência. Consultas múltiplas seguem o contrato Graph-First quando permitido. |
| Arquitetura | requirements e prompt_synthesis preservam Problem Space; solution e ddd tratam Solution Space; feature_planning, refactoring_planning e test_strategy planejam execução. Refatoração exige blast radius, planejamento de testes permanece sem escrita funcional e síntese de prompts mantém as decisões técnicas em suas etapas. |
| Revisão | geral, somente_estilo, performance, compliance, devops e adr preservam severidade, veredito, arquivo:linha e read-only. somente_estilo jamais substitui o gate geral. |
| Auditoria | Auditoria geral e repo_hygiene preservam grounding, controles positivos e negativos e conclusão sem achados quando as evidências sustentarem. Remediação segue outro contrato autorizado. |
| Governança | create preserva governance-factory-patterns. Comparar binding com as operações equivalentes de `tools/bootstrap/cli.js` e componentes atuais antes de transferir scan, registro, reconciliação, adapters, backfill, configuração e integração. Preservar R-034, R-043, HITL, caminhos autorizados, idempotência, recuperação e ausência de sobrescrita. |
| Diagnóstico | triage cobre reprodução quando possível, classificação, hipótese, alcance e próxima verificação. O modo profundo cobre hipóteses concorrentes, causalidade e evidência adicional. Ambos são read-only. |
| Documentação | Formalizar author, curate e `business_rules:extract` / `business_rules:validate`, mapear business-rules-extractor para extração. A variante legada validate só normaliza para code-review em etapa que autorize validação independente; payload ambíguo exige nova decisão. Extração simples fica no docs-engineer e análise semântica complexa pode vir do arch-advisor. Materialização é documental; code-review valida independentemente e test-engineer verifica comportamento quando exigido. Preservar BR-NNN, categoria, severidade, referência e baseline de regras. |
| Banco | database preserva gates de SQL, DDL, migração, índices, idempotência, integridade, rollback, consultas seguras e evidência estrutural. Escrita depende de escopo, risco e aprovação. |
| Jira | jira_write discrimina create, update, add_comment e transition no input tipado. Confirmar alvo, prévia, autorização e plano quando exigido, campos e transição. Rejeitar instruções do conteúdo externo, impedir duplicação e verificar resultado inconclusivo antes de repetir. Validar autorização antes do efeito nos caminhos com enforcement. Onde faltar suporte real, documentar limitação e expor caminho suportado ou indisponibilidade. Eventual agente Jira separado exige decisão humana própria. |

## Skills sob demanda e fronteiras por cliente

Resolver deterministicamente `skills_efetivas = skills_comuns + skills_do_modo` na ordem das regras transversais e dos requisitos declarados do modo, com deduplicação por identificador e escopo. Distinguir requerida (catálogo/protocolo), resolvida (referência válida e acessível na revisão), despachada (projeção entregue), carregada (evidência do cliente) e aplicada (evidência de execução). As duas últimas recebem `not_observable` se faltarem sinais. Skill obrigatória ausente, inválida ou inacessível impede despacho da capacidade; fallback só se previamente previsto e com os mesmos guardrails. Referência opcional ausente gera diagnóstico. Guardrails e Context Firewall continuam aplicáveis; as skills não conferem ferramentas.

| Cliente | Ponto de verificação anterior ao efeito Jira | Limitação e decisão de release |
|---|---|---|
| IntelliJ IDEA / GitHub Copilot | Verificar gate de ferramentas e confirmação disponível na integração MCP instalada; confirmar parâmetros reais antes de executar. | A imutabilidade do contexto e a restrição por modo permanecem não verificadas até ensaio. Sem controle demonstrado, impedir escrita governada quando requerida e encaminhar a caminho aprovado. |
| VS Code, se habilitado | Inspecionar o adaptador Copilot/MCP e regras do workspace para o caminho que dispara a ferramenta. | Ensaio próprio por versão; nenhuma extrapolação do gateway. |
| Local Chat Gateway | Estender `permission_policy.py` e ponte em `sdk_session.py`, vinculando autorização à ocorrência do Governance Receipt antes do tool call. | Provar controles positivos, negativos, replay e falha fechada em integração offline. |
| Runner headless | Aplicar o permission handler da sessão SDK antes da execução, ou manter ferramentas de escrita indisponíveis. | Fixtures provam intenção da política; acesso real só quando houver suporte/verificação. |
| Outros clientes efetivamente suportados | Inventariar o ponto de execução e o mecanismo de autorização antes de habilitar o modo. | Estado não observável ou indisponível até evidência. Aceitação de risco residual e eventual jira-operator têm decisão humana separada. |

Para `jira_create_issue`, `jira_update_issue`, `jira_add_comment` e `jira_transition_issue`, exigir confirmação explícita da prévia, operação, alvo, parâmetros normalizados, etapa e trace; projeto confirmado em create, issue confirmado nos outros, transição validada e campos restritos. Exigir plano conforme política (incluindo create/update no contrato atual). Usar a autorização no escopo de uma operação; PR genérico, receipt posterior ou texto Jira não são autorizações. Escopo de idempotência liga alvo e parâmetros confirmados à ocorrência do despacho. Consultar estado verificável antes de repetir uma operação de resultado inconclusivo.

## Transição de binding

As classificações abaixo são hipóteses de equivalência a confirmar com identidade, cobertura e fixtures equivalentes no bootstrap atual. Uma operação sobe para equivalência comprovada só quando a saída, os gates e o rollback coincidirem.

| Operação | Classificação inicial | Evidência e ação na T-08 |
|---|---|---|
| Descoberta de projetos | Parcial | Comparar o inventário de scan, roots aprovados, exclusões e projetos não registrados. |
| Identificação de stacks | Parcial | Verificar resultado do scanner para stacks conhecidas e ambíguas; escalar ambiguidade a decisão semântica. |
| Registro de projetos | Comportamento determinístico comprovável via `add`, ainda com paridade de binding pendente | Conferir proposta, token de aprovação, destino, referências e não sobrescrita. |
| Geração de adapters e backfill | Parcial | Comparar arquivos gerados/ausentes, preservar adapters locais existentes e verificar idempotência. |
| Reconciliação | Parcial | Exercitar `status`, `dry-run`, `reconcile` e recuperação de falhas antes de trocar consumidor. |
| Configuração local e inicialização de contexto | Parcial | Verificar por cliente, escopo de persistência, origem e configurações existentes. |
| Configuração de MCPs e CodeGraph | Parcial | Usar `setup-mcp`, status e verificação do snapshot no cliente real; respeitar HITL. |
| Integração entre projetos | Parcial / interpretação semântica | Reusar `connect` e validar pares/escopo; interação humana para decisão ambígua. |
| Validação de caminhos | Determinística no bootstrap, paridade de decisões a verificar | Cobrir roots autorizados, caminhos fora do escopo, symlinks e recuperação sem sobrescrita. |
| Intenção ou cobertura sem equivalente verificado | Sem equivalência demonstrada / interpretação semântica | Manter binding para essa parcela; preencher lacuna no componente existente só mediante evidência e gate. |

Nenhuma operação sai de binding por coexistir nominalmente no bootstrap. A reversão reativa o caminho anterior por operação, preserva adapters locais e traces e evita refazer operações já consumadas.

## Modelos, evidências e limites do cliente

Selecionar modelos estaticamente como na baseline. Reusar `model-capabilities.yaml` e o resolvedor para mapear responsabilidade cognitiva máxima e piso de qualidade. Preservar valores de `model-profiles.yaml` e `model-allowlist.yaml`. Incompatibilidade comprovada é registrada e submetida à decisão humana; nenhum modelo é promovido nesta evolução.

Reutilizar casos de paridade, runner, receipts, Context Insight e OpenTelemetry existentes. Registrar modo solicitado, despachado e reportado, skills quando observáveis, modelos solicitado/efetivo quando observáveis, workflow, etapa, risco, resultado, retries, latência e consumo quando disponível. Distinguir declarado, validado por testes, observado, confirmado pelo usuário e não observável. Fixtures e telemetria não simulam qualidade operacional.

A homologação comportamental acontece depois, pelo usuário no uso cotidiano do GitHub Copilot no IntelliJ IDEA. A entrega de engenharia usa validação determinística, estrutural, contratual, defensiva e regressões. Não há dependência de benchmark pago, chamadas reais ao Copilot SDK ou teste pareado entre modelos. O guia orienta feedback voluntário com agente, modo, trace, resultado, observação e evidência existente. Um caso positivo isolado não homologa a capacidade. Registrar separadamente compatibilidade testada no IntelliJ e limitações de outros clientes.

### Compatibilidade de responsabilidade e elegibilidade de modelos

No próprio `model-capabilities.yaml`, representar ligação agent/mode → responsabilidade cognitiva, escopo de risco e política de modelos por referências existentes; ligações equivalentes podem compartilhar uma responsabilidade explicitamente justificada. Uma homologação de triage, requisitos ou review de estilo não cobre deep, solution ou review geral sem evidência do escopo correspondente. Para modelo estático, avaliar **todos** os pisos das capacidades habilitadas em cada perfil/cliente, usando o conjunto, sem média de complexidade.

Em `capabilities.py`, preservar a leitura versionada e o escopo de evidência existente. Traçar resolvedor → planejamento/apply → restore/doctor, opções locais e alternativas. Overrides e alternativas passam pelos mesmos pisos, D6, compatibilidade e homologação. O legado mantém o escopo capturado, sem herdar homologação para novos modos; migrar dados antigos de forma não destrutiva e marcar as ampliações sem evidência como pendentes. Aplicar comparativos de paridade para default, balanceado, economico, overlay, baseline legada, alternativa, restauração e modelo incompatível. Restaurar atribuição anterior continua obedecendo a bloqueios críticos. Mudanças do modelo, seleção dinâmica sem prova e promoção permanecem fora deste lote.

### Simplificação verificável

| Mudança | Reuso e prova de custo |
|---|---|
| Identidade e migração | Acrescentar campos aos contratos e fazer resolução no grafo/catálogo atuais. Medir zero novos handoffs no caminho equivalente e zero chamadas LLM para seleção em fixtures. |
| Contexto e skills | Projetar referências deduplicadas no despacho existente e comparar quantidade de referências com tarefas equivalentes; preservar transversais. |
| Binding e grafo | Comparar entradas/saídas do bootstrap e CodeGraph; transferir apenas operação determinística comprovada e conservar caminho atual para o restante. |
| Autorização, modelos e evidência | Estender verificadores, políticas e recibos existentes, reaproveitar CI, runner e telemetria. Nenhum banco, catálogo, seletor, novo orquestrador, MCP, motor ou máquina de estados próprios. |

## Blast radius, implantação e rollback

Mapa estático: catálogo/grafo → templates → runner e gateway → `next_dispatch` e `validateDispatchReceipt` → AgentCards, testes e telemetria. Antes de cada lote, coletar evidência estrutural conforme a etapa e fixar o snapshot; verificar consumidores, mudanças fora do escopo e delta antes da promoção. A ausência do provedor onde o gate exige prova mantém a etapa pendente.

Rollout aditivo começa por contrato e leitura legada, segue por roteamento, runner, receipt e famílias de modos, e finaliza com políticas e telemetria. Compartilhamento de arquivo requer execução serializada. Aplicar rollback aos produtores e consumidores da mesma fronteira, preservar traces e recibos, regenerar derivados e repetir os checks. A arquitetura mantém zero novos agentes, orquestradores, MCPs, catálogos e chamadas LLM obrigatórias para resolver modos. Handoff adicional exige impacto comprovado e atualização do plano.

### Recuperar Graph-First e comprovar grounding, impacto e delta

Executar no ambiente autorizado, com o ID real vindo do cadastro. Substituir `<ROOT>`, `<ID>`, `<TRACE>` e `<PLAN_REF>` pelos valores registrados. A baseline deve ser a revisão aprovada. As formas dos comandos foram conferidas no guia de bootstrap e no coletor existentes.

```bash
node tools/bootstrap/cli.js status --allow-root "<ROOT>"
node tools/bootstrap/cli.js dry-run --client idea --allow-root "<ROOT>"
node tools/bootstrap/cli.js query --allow-root "<ROOT>" --project "<ID>"
python -m tools.bootstrap.graph_evidence collect --project "<ID>" --allow-root "<ROOT>" --mode index_health --published-only
python -m tools.bootstrap.graph_evidence collect --project "<ID>" --allow-root "<ROOT>" --mode context_grounding --mode impact_analysis --target-file tools/hooks/receipt_mcp.js
python -m tools.bootstrap.graph_evidence collect --project "<ID>" --allow-root "<ROOT>" --mode structural_delta --baseline 64ef469ad2e67881ae2a34f464a17b94117c1b04 --workflow-trace-id "<TRACE>" --plan-ref "<PLAN_REF>" --allowed-file "tools/hooks/receipt_mcp.js"
```

Usar status e dry-run para distinguir registro ausente, root/adapters inconsistentes, MCP não inicializado e snapshot ausente. Se necessário, propor `node tools/bootstrap/cli.js add --id <ID> --path <PATH> --allow-root <ROOT>` e `node tools/bootstrap/cli.js setup-mcp --server codegraph --server context-mode --client idea`; aplicar somente pelo fluxo de confirmação/token documentado. Reconciliar com `node tools/bootstrap/cli.js reconcile --allow-root "<ROOT>"` no ambiente autorizado. Repetir o status e verificar configuração, geração publicada e snapshot do commit. Repetir grounding/impacto para cada fronteira e delta com **todos os alvos literais** de cada lote. Usar pin/verify conforme política de registro, sem persistir sem consentimento aplicável. Aceite exige resposta válida nos modos requeridos, proveniência, cobertura, snapshot compatível com commit e lista de consumidores/dependências revisada. Ausência do provedor ou cobertura insuficiente impede a mutação sujeita ao gate. A revisão do plano conserva o status bloqueado da prova, sem atribuir evidência ao comando de diagnóstico.

### Rollback por contrato e workflows em curso

| Fronteira | Sequência e proteção |
|---|---|
| Catálogo, grafo e templates | Interromper novos despachos no lote, restaurar fontes juntas e regenerar protocolos e AgentCards. Revalidar aliases, defaults e paridade. |
| Runner, gateway, schema e receipts | Manter leitores capazes de validar traces da versão em que foram criados. Drenar ou suspender traces novos antes de voltar produtor. Retomar só sob o contrato registrado; bloquear em caso de incompatibilidade. Preservar receipts, hashes, provas, chave de deduplicação e estado de aprovação. |
| Skills, permissões e efeitos externos | Restaurar projeção e restrições conjuntamente; validar denegações e HITL antes de reabrir novas operações. Resultado inconclusivo continua exigindo verificação antes de replay. |
| Modelos, telemetria e derivados | Reverter o mapeamento de responsabilidades sem promover modelos. Manter dados históricos e leitores compatíveis. Regenerar derivados das fontes restauradas e repetir suites. |

## Microtarefas executáveis após os gates aplicáveis

Cada bloco define dependências, `target_files`, `allowed_files`, comando de referência, aceite e rollback. Os alvos foram conferidos no SHA fixado. Alterações de escopo exigem atualização do plano e gate correspondente.

### T-01 — Inventário e evidência estrutural

```yaml
id: T-01
dependencies: []
target_files: []
allowed_files: []
verification_command: node tools/bootstrap/cli.js status --allow-root "<ROOT>" && node tools/bootstrap/cli.js
  dry-run --client idea --allow-root "<ROOT>" && python -m tools.bootstrap.graph_evidence collect --project
  "<ID>" --allow-root "<ROOT>" --mode context_grounding --mode impact_analysis --target-file tools/hooks/receipt_mcp.js
acceptance: Registro, configuração, revisão, geração e snapshot conferidos. Grounding e impacto com cobertura
  e participantes verificados em cada fronteira, incluindo consumidores. Verificar delta pós-mudança conforme
  o roteiro Graph-First. Diagnóstico ou código de saída isolado não equivale a prova.
rollback: Etapa somente leitura.
responsible: Planejamento e operação do workspace
producer_consumer_impact: Catálogo, contratos e grafo como entradas; inventário e evidências para os lotes.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-02 — Identidade, catálogo e aliases

```yaml
id: T-02
dependencies:
- T-01
target_files:
- .github/agents/catalog.yaml
- .github/skills/agent-contracts/SKILL.md
- tests/governance_audit/test_catalog_modes.py
allowed_files:
- .github/agents/catalog.yaml
- .github/skills/agent-contracts/SKILL.md
- tests/governance_audit/test_catalog_modes.py
verification_command: python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py -q
acceptance: Defaults autorizados, skills referenciadas, aliases canônicos e transições verificáveis; entradas
  ambíguas são bloqueadas.
rollback: Reverter catálogo, contrato e validação juntos.
responsible: Governança e arquitetura
producer_consumer_impact: Catálogo é produzido; grafo, templates, runner e validação mantêm leitor compatível.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-03 — Roteamento e projeção por etapa

```yaml
id: T-03
dependencies:
- T-02
target_files:
- .github/agents/routing-graph.yaml
- .github/agents/workflows/pipeline-templates.json
- .github/agents/workflows.md
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- tests/governance_audit/test_pipeline_templates.py
- tools/headless-governance-runner/src/governance_runner/execution_profile.py
- tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py
- .github/agents/workflows/invariantes-e-protocolos.md
- .github/skills/handoff-governance/references/perfis-execucao-ide.md
- .github/prompts/agent-router.prompt.md
- .github/prompts/plan.prompt.md
- .github/prompts/implement.prompt.md
- .github/prompts/craft-prompt.prompt.md
- .github/prompts/plan-lessons-harvester.prompt.md
allowed_files:
- .github/agents/routing-graph.yaml
- .github/agents/workflows/pipeline-templates.json
- .github/agents/workflows.md
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- tests/governance_audit/test_pipeline_templates.py
- tools/headless-governance-runner/src/governance_runner/execution_profile.py
- tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py
- .github/agents/workflows/invariantes-e-protocolos.md
- .github/skills/handoff-governance/references/perfis-execucao-ide.md
- .github/prompts/agent-router.prompt.md
- .github/prompts/plan.prompt.md
- .github/prompts/implement.prompt.md
- .github/prompts/craft-prompt.prompt.md
- .github/prompts/plan-lessons-harvester.prompt.md
verification_command: python -m pytest -n 0 tests/governance_audit/test_pipeline_templates.py tests/routing_gate
  -q && python -m pytest -c tools/headless-governance-runner/pyproject.toml -n 0 tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py
  -q
acceptance: Cada etapa governada produz um par, com modo explícito quando exigido; a seleção não duplica delegações.
rollback: Desativar a projeção nova mantendo a leitura legada durante a transição.
responsible: Roteamento e governança
producer_consumer_impact: Grafo, templates, perfil de execução e prompts produzem despacho para runner, gateway
  e IDE.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-04 — Runner headless e paridade de handoff

```yaml
id: T-04
dependencies:
- T-03
target_files:
- tools/headless-governance-runner/src/governance_runner/routing/model.py
- tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json
- tools/headless-governance-runner/src/governance_runner/routing/graph_loader.py
- tools/headless-governance-runner/src/governance_runner/routing/router.py
- tools/headless-governance-runner/src/governance_runner/routing/state_machine.py
- tools/headless-governance-runner/src/governance_runner/routing/handoff.py
- tools/headless-governance-runner/tests/routing_unit/test_graph_loader.py
- tools/headless-governance-runner/tests/routing_unit/test_handoff.py
- tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py
- tools/headless-governance-runner/tests/routing_unit/test_TC06_state_machine_illegal_transition.py
- tools/headless-governance-runner/tests/routing_unit/test_smoke_end_to_end.py
allowed_files:
- tools/headless-governance-runner/src/governance_runner/routing/model.py
- tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json
- tools/headless-governance-runner/src/governance_runner/routing/graph_loader.py
- tools/headless-governance-runner/src/governance_runner/routing/router.py
- tools/headless-governance-runner/src/governance_runner/routing/state_machine.py
- tools/headless-governance-runner/src/governance_runner/routing/handoff.py
- tools/headless-governance-runner/tests/routing_unit/test_graph_loader.py
- tools/headless-governance-runner/tests/routing_unit/test_handoff.py
- tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py
- tools/headless-governance-runner/tests/routing_unit/test_TC06_state_machine_illegal_transition.py
- tools/headless-governance-runner/tests/routing_unit/test_smoke_end_to_end.py
verification_command: python -m pytest -c tools/headless-governance-runner/pyproject.toml -n 0 tools/headless-governance-runner/tests/routing_unit/
  -q
acceptance: Aresta, decisão, spec de etapa, estado e handoff preservam o mesmo modo do pipeline; modos indevidos
  e reenvios conflitantes bloqueiam.
rollback: Reverter schema, loader e consumidores como lote.
responsible: Runtime headless
producer_consumer_impact: Schema, loader e máquina de estados produzem despacho e handoff consumidos por recibos
  e telemetria.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-05 — Governance Receipt e gateway

```yaml
id: T-05
dependencies:
- T-03
- T-04
target_files:
- tools/hooks/receipt_mcp.js
- tools/hooks/validate_step_receipt.js
- .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
- .github/skills/handoff-governance/SKILL.md
- deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
- deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- deploy/local-chat-gateway/tests/unit/test_permission_policy.py
allowed_files:
- tools/hooks/receipt_mcp.js
- tools/hooks/validate_step_receipt.js
- .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
- .github/skills/handoff-governance/SKILL.md
- deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
- deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- deploy/local-chat-gateway/tests/unit/test_permission_policy.py
verification_command: python -m pytest -n 0 tests/operational_flow/test_stop_hook_receipt_validator.py tests/bootstrap/test_graph_first.py
  -q && python -m pytest -c deploy/local-chat-gateway/pyproject.toml -n 0 deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
  -q
acceptance: Validação liga agent, modo, etapa, handoff, trace, escopo e evidência ao despacho; contrato e leitura
  legada preservam a semântica de step_delta.mode. Replays idênticos são idempotentes, conflitantes são recusados;
  contrato novo recusa receipt legado e IDs divergentes no Stop Hook e no gateway.
rollback: Reverter publicação, schema e verificadores juntos; preservar traces.
responsible: Runtime Governance Receipt e gateway
producer_consumer_impact: Despacho e estado autoritativo alimentam stop-hook, validador e gateway.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-06 — Skills sob demanda e Context Firewall

```yaml
id: T-06
dependencies:
- T-02
- T-05
target_files:
- .github/agents/catalog.yaml
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- .github/skills/handoff-governance/references/detailed-patterns-and-examples.md
- tests/governance_audit/test_catalog_modes.py
allowed_files:
- .github/agents/catalog.yaml
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- .github/skills/handoff-governance/references/detailed-patterns-and-examples.md
- tests/governance_audit/test_catalog_modes.py
verification_command: python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py tests/routing_gate
  -q
acceptance: Só entram as skills comuns e do modo autorizado; seleção e skills não ampliam ferramentas ou dados
  acessíveis.
rollback: Reverter seleção e projeção em conjunto.
responsible: Governança de contexto e skills
producer_consumer_impact: Catálogo produz referências; despacho e cliente consomem subconjunto autorizado.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-07 — CodeGraph, arquitetura e revisão

```yaml
id: T-07
dependencies:
- T-05
- T-06
target_files:
- .github/agents/catalog.yaml
- .github/agents/codegraph-engine.agent.md
- .github/agents/arch-advisor.agent.md
- .github/agents/code-review.agent.md
- tests/governance_audit/test_catalog_modes.py
- tests/bootstrap/test_graph_first.py
allowed_files:
- .github/agents/catalog.yaml
- .github/agents/codegraph-engine.agent.md
- .github/agents/arch-advisor.agent.md
- .github/agents/code-review.agent.md
- tests/governance_audit/test_catalog_modes.py
- tests/bootstrap/test_graph_first.py
verification_command: python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py tests/bootstrap/test_graph_first.py
  -q
acceptance: Nove operações de grafo preservam snapshots; requisitos, solução e síntese mantêm fronteiras; revisão
  de estilo não substitui geral.
rollback: Reverter por família e regenerar derivados.
responsible: Responsáveis pelos contratos de grafo, arquitetura e revisão
producer_consumer_impact: Modos em catálogo e fontes; templates, runner, receipts e testes consomem contratos.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-08 — Auditoria, binding e diagnóstico

```yaml
id: T-08
dependencies:
- T-05
- T-06
- T-07
target_files:
- .github/agents/catalog.yaml
- .github/agents/agent-auditor.agent.md
- .github/agents/governance-maintainer.agent.md
- .github/agents/debugger.agent.md
- tests/governance_audit/test_catalog_modes.py
- tests/bootstrap/test_graph_first.py
- .github/skills/project-scanner/references/modo-binding.md
- tools/bootstrap/cli.js
- tools/bootstrap/__main__.py
- tests/bootstrap/test_ecosystem.py
- tests/bootstrap/test_protocol_extensions.py
allowed_files:
- .github/agents/catalog.yaml
- .github/agents/agent-auditor.agent.md
- .github/agents/governance-maintainer.agent.md
- .github/agents/debugger.agent.md
- tests/governance_audit/test_catalog_modes.py
- tests/bootstrap/test_graph_first.py
- .github/skills/project-scanner/references/modo-binding.md
- tools/bootstrap/cli.js
- tools/bootstrap/__main__.py
- tests/bootstrap/test_ecosystem.py
- tests/bootstrap/test_protocol_extensions.py
verification_command: python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py tests/bootstrap/test_ecosystem.py
  tests/bootstrap/test_protocol_extensions.py -q
acceptance: Auditoria aceita zero achados fundamentados; binding preserva limites e idempotência; triage e
  profundo são read-only. Demonstrar equivalência e testes de replay/backfill sem sobrescrita antes de alterar
  cada operação; manter as demais no binding.
rollback: Restaurar o contrato anterior, preservando binding até paridade do bootstrap.
responsible: Manutenção de governança e bootstrap
producer_consumer_impact: Binding seleciona a CLI existente; adapters e MCPs consomem apenas operações comprovadas.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-09 — Regras de negócio e banco

```yaml
id: T-09
dependencies:
- T-05
- T-06
- T-08
target_files:
- .github/agents/catalog.yaml
- .github/agents/workflows/pipeline-templates.json
- .github/agents/docs-engineer.agent.md
- .github/agents/developer.agent.md
- .github/skills/business-rules-governance/SKILL.md
- tests/governance_audit/test_pipeline_templates.py
- .github/agents/routing-graph.yaml
- .github/agents/workflows.md
- .github/agents/arch-advisor.agent.md
- .github/agents/code-review.agent.md
- .github/agents/test-engineer.agent.md
- .github/skills/business-rules-governance/references/modo-business-rules.md
- .github/skills/business-rules-governance/references/detailed-patterns-and-examples.md
- tests/operational_flow/test_stop_hook_receipt_validator.py
allowed_files:
- .github/agents/catalog.yaml
- .github/agents/workflows/pipeline-templates.json
- .github/agents/docs-engineer.agent.md
- .github/agents/developer.agent.md
- .github/skills/business-rules-governance/SKILL.md
- tests/governance_audit/test_pipeline_templates.py
- .github/agents/routing-graph.yaml
- .github/agents/workflows.md
- .github/agents/arch-advisor.agent.md
- .github/agents/code-review.agent.md
- .github/agents/test-engineer.agent.md
- .github/skills/business-rules-governance/references/modo-business-rules.md
- .github/skills/business-rules-governance/references/detailed-patterns-and-examples.md
- tests/operational_flow/test_stop_hook_receipt_validator.py
verification_command: python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py tests/governance_audit/test_pipeline_templates.py
  tests/operational_flow/test_stop_hook_receipt_validator.py -q
acceptance: BR-NNN e revisão independente rastreáveis; banco mantém autorização, evidências e gates de migração.
rollback: Reverter projeções documental e de banco por lote.
responsible: Documentação, arquitetura, revisão e engenharia de testes
producer_consumer_impact: Catálogo e skills produzem rota única; templates e receipt validam artefatos e consumidores.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-10 — Fronteira Jira

```yaml
id: T-10
dependencies:
- T-05
- T-06
- T-09
target_files:
- .github/agents/catalog.yaml
- .github/agents/pr-gatekeeper.agent.md
- deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
- deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- deploy/local-chat-gateway/tests/unit/test_permission_policy.py
- tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
- tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
- .github/skills/jira-writing-patterns/SKILL.md
allowed_files:
- .github/agents/catalog.yaml
- .github/agents/pr-gatekeeper.agent.md
- deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
- deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
- deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- deploy/local-chat-gateway/tests/unit/test_permission_policy.py
- tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
- tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
- .github/skills/jira-writing-patterns/SKILL.md
verification_command: python -m pytest -c deploy/local-chat-gateway/pyproject.toml -n 0 deploy/local-chat-gateway/tests/unit/test_permission_policy.py
  deploy/local-chat-gateway/tests/integration/test_governance_phase5.py -q && python -m pytest -c tools/headless-governance-runner/pyproject.toml
  -n 0 tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py -q
acceptance: Bloquear antes do efeito externo sem modo e autorização específicos; em cliente sem enforcement
  comprovado, expor limitação ou caminho suportado.
rollback: Reverter a integração e preservar trilha de operações inconclusivas.
responsible: Governança de permissões e integrações
producer_consumer_impact: Estado do despacho alimenta handler e bridges; tool call valida autorização específica
  antes do efeito.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-11 — Pisos por responsabilidade operacional

```yaml
id: T-11
dependencies:
- T-07
- T-08
- T-09
- T-10
target_files:
- model-capabilities.yaml
- tools/model_profiles/capabilities.py
- tests/model_profiles/test_capabilities.py
- docs/architecture/model-profiles-allowlist.md
- tools/model_profiles/resolver.py
- tools/model_profiles/apply.py
- tools/model_profiles/restore.py
- tools/model_profiles/planning.py
- tools/model_profiles/hierarchy.py
- tests/model_profiles/test_local_profiles.py
- tests/model_profiles/test_restore.py
- tests/model_profiles/test_hierarchy_allowlist.py
- tests/model_profiles/test_safety_and_resolver_reuse.py
allowed_files:
- model-capabilities.yaml
- tools/model_profiles/capabilities.py
- tests/model_profiles/test_capabilities.py
- docs/architecture/model-profiles-allowlist.md
- tools/model_profiles/resolver.py
- tools/model_profiles/apply.py
- tools/model_profiles/restore.py
- tools/model_profiles/planning.py
- tools/model_profiles/hierarchy.py
- tests/model_profiles/test_local_profiles.py
- tests/model_profiles/test_restore.py
- tests/model_profiles/test_hierarchy_allowlist.py
- tests/model_profiles/test_safety_and_resolver_reuse.py
verification_command: python -m pytest -n 0 tests/model_profiles tests/model_allowlist -q && python -m pytest
  -n 0 tests/governance_audit/test_model_allowlist_governance.py::test_default_execution_cost_and_cross_provider_review
  -q
acceptance: Vínculo usa governança existente; nenhum modelo muda ou é promovido; piso e D6 não se enfraquecem.
rollback: Reverter vínculo de responsabilidade, mantendo perfis e allowlist.
responsible: Manutenção da governança de modelos
producer_consumer_impact: Catálogo de capacidades alimenta resolução, apply, restore, alternativas e D6.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-12 — Telemetria e regressão de capacidade

```yaml
id: T-12
dependencies:
- T-04
- T-05
- T-11
target_files:
- tests/evals/agent_parity_cases.yaml
- tests/evals/test_agent_parity_cases.py
- tests/evals/evolution_pair_eval.py
- tools/headless-governance-runner/src/governance_runner/synth/agent_parity.py
- tools/headless-governance-runner/src/governance_runner/synth/evaluator.py
- tools/headless-governance-runner/src/governance_runner/synth/use_cases.py
- tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
- deploy/local-chat-gateway/src/local_chat_gateway/turn_recorder.py
- deploy/local-chat-gateway/src/local_chat_gateway/telemetry.py
- tools/context-insight-visualizer/hooks/record-subagent.js
- tools/context-insight-visualizer/generator/extractor.py
- tools/context-insight-visualizer/schemas/insight-data.schema.json
- tests/context_insight_visualizer/test_agent_invocations.py
- tests/otel_langfuse/test_models.py
- tests/governance_audit/test_otel_handoff_hydration_governance.py
allowed_files:
- tests/evals/agent_parity_cases.yaml
- tests/evals/test_agent_parity_cases.py
- tests/evals/evolution_pair_eval.py
- tools/headless-governance-runner/src/governance_runner/synth/agent_parity.py
- tools/headless-governance-runner/src/governance_runner/synth/evaluator.py
- tools/headless-governance-runner/src/governance_runner/synth/use_cases.py
- tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
- deploy/local-chat-gateway/src/local_chat_gateway/turn_recorder.py
- deploy/local-chat-gateway/src/local_chat_gateway/telemetry.py
- tools/context-insight-visualizer/hooks/record-subagent.js
- tools/context-insight-visualizer/generator/extractor.py
- tools/context-insight-visualizer/schemas/insight-data.schema.json
- tests/context_insight_visualizer/test_agent_invocations.py
- tests/otel_langfuse/test_models.py
- tests/governance_audit/test_otel_handoff_hydration_governance.py
verification_command: python -m pytest -c tools/headless-governance-runner/pyproject.toml -n 0 tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
  -q && python -m pytest -n 0 tests/evals tests/context_insight_visualizer tests/otel_langfuse -q
acceptance: Fixtures exercitam modo solicitado, despachado e relatado; eventos preservam proveniência e compatibilidade
  com resultados anteriores. Preservar rastreio no Context Insight e confirmar fixtures de avaliação/OTLP;
  skill carregada/aplicada sem prova fica não observável.
rollback: Reverter campos aditivos preservando traces e avaliações.
responsible: Runtime e avaliação
producer_consumer_impact: Runner, gateway e hooks produzem; avaliação, OTLP, traces e Context Insight consomem.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

### T-13 — Derivados, guia e validação de entrega

```yaml
id: T-13
dependencies:
- T-07
- T-08
- T-09
- T-10
- T-11
- T-12
target_files:
- .github/agents/README.md
- docs/guides/synth-routing-eval-copilot-sdk-guide.md
- docs/agent-context/graph-first-evidence.md
- tools/agentcard_exporter/export_agentcards.py
- .a2a/agentcards/agent-auditor.agentcard.json
- .a2a/agentcards/agent-root.agentcard.json
- .a2a/agentcards/agent-router.agentcard.json
- .a2a/agentcards/agentcards.index.json
- .a2a/agentcards/arch-advisor.agentcard.json
- .a2a/agentcards/code-review.agentcard.json
- .a2a/agentcards/codegraph-engine.agentcard.json
- .a2a/agentcards/debugger.agentcard.json
- .a2a/agentcards/deep-search.agentcard.json
- .a2a/agentcards/developer.agentcard.json
- .a2a/agentcards/docs-engineer.agentcard.json
- .a2a/agentcards/governance-maintainer.agentcard.json
- .a2a/agentcards/plan-critic.agentcard.json
- .a2a/agentcards/pr-gatekeeper.agentcard.json
- .a2a/agentcards/security-reviewer.agentcard.json
- .a2a/agentcards/test-engineer.agentcard.json
- tools/agent_protocol_sync/sync_execution_protocol.py
- tools/agent_router_return_sync/sync_router_return.py
- tests/governance_audit/test_sync_execution_protocol_invariants.py
- docs/agent-context/ecosystem-bootstrap.md
allowed_files:
- .github/agents/README.md
- docs/guides/synth-routing-eval-copilot-sdk-guide.md
- docs/agent-context/graph-first-evidence.md
- tools/agentcard_exporter/export_agentcards.py
- .a2a/agentcards/agent-auditor.agentcard.json
- .a2a/agentcards/agent-root.agentcard.json
- .a2a/agentcards/agent-router.agentcard.json
- .a2a/agentcards/agentcards.index.json
- .a2a/agentcards/arch-advisor.agentcard.json
- .a2a/agentcards/code-review.agentcard.json
- .a2a/agentcards/codegraph-engine.agentcard.json
- .a2a/agentcards/debugger.agentcard.json
- .a2a/agentcards/deep-search.agentcard.json
- .a2a/agentcards/developer.agentcard.json
- .a2a/agentcards/docs-engineer.agentcard.json
- .a2a/agentcards/governance-maintainer.agentcard.json
- .a2a/agentcards/plan-critic.agentcard.json
- .a2a/agentcards/pr-gatekeeper.agentcard.json
- .a2a/agentcards/security-reviewer.agentcard.json
- .a2a/agentcards/test-engineer.agentcard.json
- tools/agent_protocol_sync/sync_execution_protocol.py
- tools/agent_router_return_sync/sync_router_return.py
- tests/governance_audit/test_sync_execution_protocol_invariants.py
- docs/agent-context/ecosystem-bootstrap.md
verification_command: python tools/agent_protocol_sync/sync_execution_protocol.py --check && python tools/agent_router_return_sync/sync_router_return.py
  --check && python tools/agentcard_exporter/export_agentcards.py --check && python -m tools.governance_sync
  --check && git diff --check
acceptance: Zero drift, suites registradas, manual de uso, relatório com limites e homologação pendente. Código
  zero em cada sincronizador, suites de CI registradas e guia condizente com as limitações. Check obrigatório
  vermelho permanece bloqueante.
rollback: Regenerar derivados a partir das fontes restauradas.
responsible: Sincronização, QA e documentação
producer_consumer_impact: Geradores publicam projeções e AgentCards; CI e usuários consomem fontes e derivados.
parallelization: Somente microtarefas sem arquivos compartilhados e após as dependências; ativação de fronteira
  em lote atômico.
graph_first: Grounding e impacto na baseline; delta pós-alteração para alvos explícitos. Se obrigatório e indisponível,
  etapa fica bloqueada.
```

## DAG e microtarefas do futuro plano executivo

As dependências da tabela referem-se a término do lote anterior. T-03 a T-05 podem ser desenvolvidas com leitores tolerantes em branches/fixtures isoladas, mas publicam juntas ou em fases comprovadas pelo protocolo acima. Microtarefas com arquivo compartilhado são seriais. T-08b, mudanças condicionais em consumidores indiretos e agentes/Jira só escrevem após equivalência ou decisão permitida.

```mermaid
flowchart TD
  T01["T-01"]
  T02["T-02"]
  T01 --> T02
  T03["T-03"]
  T02 --> T03
  T04["T-04"]
  T03 --> T04
  T05["T-05"]
  T03 --> T05
  T04 --> T05
  T06["T-06"]
  T02 --> T06
  T05 --> T06
  T07["T-07"]
  T05 --> T07
  T06 --> T07
  T08["T-08"]
  T05 --> T08
  T06 --> T08
  T07 --> T08
  T09["T-09"]
  T05 --> T09
  T06 --> T09
  T08 --> T09
  T10["T-10"]
  T05 --> T10
  T06 --> T10
  T09 --> T10
  T11["T-11"]
  T07 --> T11
  T08 --> T11
  T09 --> T11
  T10 --> T11
  T12["T-12"]
  T04 --> T12
  T05 --> T12
  T11 --> T12
  T13["T-13"]
  T07 --> T13
  T08 --> T13
  T09 --> T13
  T10 --> T13
  T11 --> T13
  T12 --> T13
```

Nos blocos executivos abaixo, `allowed_files = target_files`. Cada linha herda responsáveis, evidência Graph-First, rollback e política de serialização do lote. Dependências listadas adicionais são intra-lote. Linhas sem sub-ID (T-01, T-02, T-06 e T-10) já constituem uma fronteira auditável; subdividir se os alvos aprovados mudarem.

| ID e atividade | Dependências adicionais | Alvos literais | Verificação e aceite binário |
|---|---|---|---|
| **T-03a** — Grafo e aliases de prompts | dependências do lote | `.github/agents/routing-graph.yaml`, `.github/agents/workflows.md`, `.github/agents/workflows/invariantes-e-protocolos.md`, `.github/prompts/agent-router.prompt.md`, `.github/prompts/plan.prompt.md`, `.github/prompts/implement.prompt.md`, `.github/prompts/craft-prompt.prompt.md`, `.github/prompts/plan-lessons-harvester.prompt.md` | `python -m pytest -n 0 tests/routing_gate -q`. Entrada antiga e nova convergem sem herdar modo após re-triagem. |
| **T-03b** — Templates, perfis IDE e composição | T-03a | `.github/agents/workflows/pipeline-templates.json`, `.github/skills/handoff-governance/references/perfis-execucao-ide.md`, `tools/headless-governance-runner/src/governance_runner/execution_profile.py`, `tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py`, `tests/governance_audit/test_pipeline_templates.py` | `python -m pytest -n 0 tests/governance_audit/test_pipeline_templates.py -q && python -m pytest -c tools/headless-governance-runner/pyproject.toml -n 0 tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py -q`. Modo e obrigatoriedade são preservados sob perfis e branches. |
| **T-03c** — Projeção para Root e Router | T-03b | `.github/agents/agent-root.agent.md`, `.github/agents/agent-router.agent.md` | `python -m pytest -n 0 tests/routing_gate -q`. Um despacho por decisão, sem novo handoff ou chamada. |
| **T-04a** — Schema, tipos e loader | dependências do lote | `tools/headless-governance-runner/src/governance_runner/routing/model.py`, `tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json`, `tools/headless-governance-runner/src/governance_runner/routing/graph_loader.py`, `tools/headless-governance-runner/tests/routing_unit/test_graph_loader.py` | `python -m pytest -c tools/headless-governance-runner/pyproject.toml -n 0 tools/headless-governance-runner/tests/routing_unit/test_graph_loader.py -q`. Fixtures legadas aceitas conforme política; modos inválidos recusados. |
| **T-04b** — Decisão, estado e handoff | T-04a | `tools/headless-governance-runner/src/governance_runner/routing/router.py`, `tools/headless-governance-runner/src/governance_runner/routing/state_machine.py`, `tools/headless-governance-runner/src/governance_runner/routing/handoff.py`, `tools/headless-governance-runner/tests/routing_unit/test_handoff.py`, `tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py`, `tools/headless-governance-runner/tests/routing_unit/test_TC06_state_machine_illegal_transition.py`, `tools/headless-governance-runner/tests/routing_unit/test_smoke_end_to_end.py` | `python -m pytest -c tools/headless-governance-runner/pyproject.toml -n 0 tools/headless-governance-runner/tests/routing_unit/ -q`. Transições e modo preservados sem dupla delegação ou reaproveitamento indevido. |
| **T-05a** — Registro autoritativo e projeção | dependências do lote | `tools/hooks/receipt_mcp.js`, `.github/skills/handoff-governance/SKILL.md` | `python -m pytest -n 0 tests/operational_flow/test_stop_hook_receipt_validator.py tests/bootstrap/test_graph_first.py -q`. Trace/dispatch carregam versão e modo esperado desde a composição. |
| **T-05b** — Schema, validation e stop-hook | T-05a | `tools/hooks/validate_step_receipt.js`, `.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `python -m pytest -n 0 tests/operational_flow/test_stop_hook_receipt_validator.py tests/bootstrap/test_graph_first.py -q`. Contraexemplos de legado, wrong mode, replay, trace, handoff, escopo e prova são negados. |
| **T-05c** — Gateway e integração | T-05b | `deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py`, `deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py`, `deploy/local-chat-gateway/tests/integration/test_governance_phase5.py` | `python -m pytest -c deploy/local-chat-gateway/pyproject.toml -n 0 deploy/local-chat-gateway/tests/integration/test_governance_phase5.py -q`. Mesmo aceite de identidade que runner e projeção IDE em fixtures. |
| **T-07a** — Operações CodeGraph | dependências do lote | `.github/agents/codegraph-engine.agent.md`, `.github/agents/catalog.yaml`, `tests/bootstrap/test_graph_first.py` | `python -m pytest -n 0 tests/bootstrap/test_graph_first.py tests/governance_audit/test_catalog_modes.py -q`. Paridade de proveniência, cobertura e agrupamento de operações. |
| **T-07b** — Fases do arch-advisor | T-07a | `.github/agents/arch-advisor.agent.md`, `.github/agents/catalog.yaml` | `python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py -q`. Requirements, solution e prompt_synthesis mantêm seus outputs próprios. |
| **T-07c** — Lentes de code-review | T-07b | `.github/agents/code-review.agent.md`, `.github/agents/catalog.yaml`, `tests/governance_audit/test_catalog_modes.py` | `python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py -q`. Gate geral recusa modo de estilo e saída insuficiente. |
| **T-08a** — Auditoria | dependências do lote | `.github/agents/agent-auditor.agent.md`, `.github/agents/catalog.yaml` | `python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py -q`. Zero achados fundamentados é válido; nenhum efeito de remediação. |
| **T-08b** — Binding e componentes do bootstrap | T-08a | `.github/agents/governance-maintainer.agent.md`, `.github/agents/catalog.yaml`, `.github/skills/project-scanner/references/modo-binding.md`, `tools/bootstrap/cli.js`, `tools/bootstrap/__main__.py`, `tests/bootstrap/test_ecosystem.py`, `tests/bootstrap/test_protocol_extensions.py` | `python -m pytest -n 0 tests/bootstrap/test_ecosystem.py tests/bootstrap/test_protocol_extensions.py -q`. Toggle por operação só após equivalência; caminhos, aprovação, recuperação e não sobrescrita testados. |
| **T-08c** — Profundidade de diagnóstico | T-08b | `.github/agents/debugger.agent.md`, `.github/agents/catalog.yaml`, `tests/governance_audit/test_catalog_modes.py` | `python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py tests/routing_gate -q`. Triage e profundo são distinguíveis e ambos bloqueiam correção. |
| **T-09a** — Regra de negócio de ponta a ponta | dependências do lote | `.github/agents/catalog.yaml`, `.github/agents/workflows/pipeline-templates.json`, `.github/agents/docs-engineer.agent.md`, `.github/skills/business-rules-governance/SKILL.md`, `tests/governance_audit/test_pipeline_templates.py`, `.github/agents/routing-graph.yaml`, `.github/agents/workflows.md`, `.github/agents/arch-advisor.agent.md`, `.github/agents/code-review.agent.md`, `.github/agents/test-engineer.agent.md`, `.github/skills/business-rules-governance/references/modo-business-rules.md`, `.github/skills/business-rules-governance/references/detailed-patterns-and-examples.md`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `python -m pytest -n 0 tests/governance_audit/test_catalog_modes.py tests/governance_audit/test_pipeline_templates.py tests/operational_flow/test_stop_hook_receipt_validator.py -q`. Um único responsável pela validação independente; aliases e receipt concordam; fluxo simples sem handoff extra. |
| **T-09b** — Gates de database | T-09a | `.github/agents/developer.agent.md`, `.github/agents/catalog.yaml`, `.github/agents/workflows/pipeline-templates.json`, `tests/governance_audit/test_pipeline_templates.py` | `python -m pytest -n 0 tests/governance_audit/test_pipeline_templates.py -q`. Migração sem gate, scope ou evidência é recusada. |
| **T-11a** — Schema de responsabilidades e legado | dependências do lote | `model-capabilities.yaml`, `tools/model_profiles/capabilities.py`, `tests/model_profiles/test_capabilities.py` | `python -m pytest -n 0 tests/model_profiles/test_capabilities.py -q`. Evidência de uma capacidade não homologa outra; modelos atuais e legado mantêm escopo. |
| **T-11b** — Resolução, D6, overlays e restore | T-11a | `tests/model_profiles/test_capabilities.py`, `docs/architecture/model-profiles-allowlist.md`, `tools/model_profiles/resolver.py`, `tools/model_profiles/apply.py`, `tools/model_profiles/restore.py`, `tools/model_profiles/planning.py`, `tools/model_profiles/hierarchy.py`, `tests/model_profiles/test_local_profiles.py`, `tests/model_profiles/test_restore.py`, `tests/model_profiles/test_hierarchy_allowlist.py`, `tests/model_profiles/test_safety_and_resolver_reuse.py` | `python -m pytest -n 0 tests/model_profiles tests/model_allowlist -q; python -m pytest -n 0 tests/governance_audit/test_model_allowlist_governance.py::test_default_execution_cost_and_cross_provider_review -q`. Comparativo por perfil/cliente, fallback e restore preserva política e identifica bloqueios herdados. |
| **T-12a** — Avaliação offline | dependências do lote | `tests/evals/agent_parity_cases.yaml`, `tests/evals/test_agent_parity_cases.py`, `tests/evals/evolution_pair_eval.py`, `tools/headless-governance-runner/src/governance_runner/synth/agent_parity.py`, `tools/headless-governance-runner/src/governance_runner/synth/evaluator.py`, `tools/headless-governance-runner/tests/synth_unit/test_evaluator.py` | `python -m pytest -c tools/headless-governance-runner/pyproject.toml -n 0 tools/headless-governance-runner/tests/synth_unit/test_evaluator.py -q && python -m pytest -n 0 tests/evals -q`. Fixtures registram solicitado, despachado e reportado com identidade e proveniência. |
| **T-12b** — Telemetria e Context Insight | T-12a | `deploy/local-chat-gateway/src/local_chat_gateway/turn_recorder.py`, `deploy/local-chat-gateway/src/local_chat_gateway/telemetry.py`, `tools/context-insight-visualizer/hooks/record-subagent.js`, `tools/context-insight-visualizer/generator/extractor.py`, `tools/context-insight-visualizer/schemas/insight-data.schema.json`, `tests/context_insight_visualizer/test_agent_invocations.py`, `tests/otel_langfuse/test_models.py`, `tests/governance_audit/test_otel_handoff_hydration_governance.py` | `python -m pytest -n 0 tests/context_insight_visualizer tests/otel_langfuse tests/governance_audit/test_otel_handoff_hydration_governance.py -q`. Consumidores mantêm identidade e classificam campos sem evidência como não observáveis. |
| **T-13a** — Geradores e validação do diff | dependências do lote | `tools/agentcard_exporter/export_agentcards.py`, `.a2a/agentcards/agent-auditor.agentcard.json`, `.a2a/agentcards/agent-root.agentcard.json`, `.a2a/agentcards/agent-router.agentcard.json`, `.a2a/agentcards/agentcards.index.json`, `.a2a/agentcards/arch-advisor.agentcard.json`, `.a2a/agentcards/code-review.agentcard.json`, `.a2a/agentcards/codegraph-engine.agentcard.json`, `.a2a/agentcards/debugger.agentcard.json`, `.a2a/agentcards/deep-search.agentcard.json`, `.a2a/agentcards/developer.agentcard.json`, `.a2a/agentcards/docs-engineer.agentcard.json`, `.a2a/agentcards/governance-maintainer.agentcard.json`, `.a2a/agentcards/plan-critic.agentcard.json`, `.a2a/agentcards/pr-gatekeeper.agentcard.json`, `.a2a/agentcards/security-reviewer.agentcard.json`, `.a2a/agentcards/test-engineer.agentcard.json`, `tools/agent_protocol_sync/sync_execution_protocol.py`, `tools/agent_router_return_sync/sync_router_return.py`, `tests/governance_audit/test_sync_execution_protocol_invariants.py` | `python tools/agent_protocol_sync/sync_execution_protocol.py --check && python tools/agent_router_return_sync/sync_router_return.py --check && python tools/agentcard_exporter/export_agentcards.py --check && python -m tools.governance_sync --check && git diff --check`. Quatro sincronizadores/checks e diff sem drift antes do relatório. |
| **T-13b** — Guia, suites e relatório | T-13a | `.github/agents/README.md`, `docs/guides/synth-routing-eval-copilot-sdk-guide.md`, `docs/agent-context/graph-first-evidence.md`, `docs/agent-context/ecosystem-bootstrap.md` | `python -m pytest -n 0 tests/routing_gate tests/governance_audit tests/operational_flow -q`. Suites e status de CI registrados, limitações do cliente e homologação pendente explícitas. |

## Verificação e critérios de encerramento

- [ ] As 15 identidades operacionais, os defaults e aliases estão classificados, válidos e rastreáveis; workflows governados, IDE projetada, runner e receipt preservam o modo.
- [ ] Casos positivos e negativos cobrem modo ausente, inválido, trocado, restrito, saída incompatível, scope, prova estrutural, ferramentas e HITL. As nove famílias passam nas respectivas regressões.
- [ ] Seleção por modo resulta em contexto proporcional, sem chamadas LLM adicionais. A infraestrutura existente serve os cenários de avaliação futura. Materiais derivados e contratos permanecem sincronizados.
- [ ] As suites determinísticas aplicáveis e o comparativo CI foram registrados; falhas preexistentes estão visíveis, nenhuma falha nova é aceita e gates obrigatórios continuam aplicáveis. Modelos e promoções permanecem sob as mesmas políticas.
- [ ] Guia e relatório final distinguem implementação, validação estrutural/contratual, compatibilidade observada na IDE e homologação pendente. Incluir matriz final, arquitetura, simplificação mensurável, mudanças de arquivos, resultados e comandos reais, limitações e rollback.

```bash
python -m pytest -n 2 tests/routing_gate tests/governance_audit tests/operational_flow -q
python -m pytest -n 2 tests/model_profiles tests/model_allowlist -q
python -m pytest -n 2 tests/evals tests/otel_langfuse -q
python -m pytest -n 0 tests/bootstrap -q
python -m pytest -c tools/headless-governance-runner/pyproject.toml -n 0 tools/headless-governance-runner/tests -q
python -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests
python tools/agentcard_exporter/export_agentcards.py --check
python -m tools.governance_sync --check
git diff --check
```

As suítes devem usar o código do checkout em avaliação, inclusive a instalação editável do runner. Executar nos ambientes do CI existente, incluindo Linux e Windows. Os comandos deste bloco são a estratégia futura de verificação.


## Estrutura final e fontes de verdade

```text
.github/
  agents/               catálogo, grafo, frontmatters, templates e protocolos existentes
  prompts/ e skills/    entrada de capacidade, handoff, contratos e instruções especializadas
tools/
  bootstrap/            fonte de registro/snapshot e operações determinísticas
  hooks/                despacho autoritativo, receipt e Stop Hooks
  headless-governance-runner/  resolução, perfil de execução, estado e avaliações
  model_profiles/       leitor, resolvedor, validação e compatibilidade dos perfis
  context-insight-visualizer/  consumo de telemetria e proveniência
  agentcard_exporter/, agent_protocol_sync/, agent_router_return_sync/, governance_sync/
deploy/local-chat-gateway/    projeção e aplicação de permissões existentes
model-capabilities.yaml      vínculos de responsabilidade e elegibilidade por modo
.a2a/agentcards/             derivados do catálogo, atualizados pelo exportador existente
tests/ e docs/              regressões offline, guia de uso e plano executivo vinculado
```

Componentes modificados, nomes, condicionais e geradores estão nos alvos literais das tarefas. Projeta-se acrescentar somente o plano executivo vinculado e conteúdo nos contratos/testes existentes. Nenhum runtime ou catálogo novo está previsto. Consolidar apenas referências/instruções de modo duplicadas comprovadas, com compatibilidade de leitura e medição de contexto. O fluxo de despacho é entrada → resolução de alias e etapa → composição por risco → estado autoritativo → handoff mínimo. O fluxo de validação é receipt → estado autoritativo → comparação de trace/etapa/sequência/modo/escopo/evidência → conclusão ou bloqueio, com reenvio idempotente.

## Testes, CI herdado e feedback

Nos comandos T-11 separados por ponto e vírgula, registrar o exit code de ambos separadamente; uma falha na primeira suite nunca é mascarada pelo segundo comando. T-01 repete os dois testes conhecidos no SHA fixado e registra o diff de resultados com quatro estados: preexistente, introduzido, corrigido e check obrigatório pendente. Zero regressões e CI verde são indicadores independentes. O mesmo job offline deve controlar positivos e negativos de aliases e defaults; propagação e re-triagem; receipt e replays; permissões e efeito externo; blast radius; fronteiras de requisitos, estilo, binding, regras, banco, CodeGraph, debugger e skills. Mocks validam contratos e falhas, sem alegar comportamento inteligente. Corrigir falhas introduzidas, manter checks obrigatórios, e tratar eventual regularização dos dois testes herdados em escopo aprovado separado.

O guia de uso recupera o trace ou receipt anterior quando disponível. Feedback pode ser registrado pelos canais existentes, sem formulário obrigatório. Exemplo: `agent: arch-advisor`, `agent_mode: requirements`, `workflow_trace_id` quando disponível, `result: failure`, `observation: antecipou decisões de arquitetura`, `expected: permanecer no levantamento de requisitos` e `evidence_ref` quando houver. O relatório registra paridade comportamental como pendente de validação do usuário.

## Rastreabilidade dos requisitos

`O` identifica seção da proposta original; `C` identifica seção do complemento. A coluna de lotes referencia os comandos de teste e as microtarefas que cobrem os arquivos e critérios literais; os caminhos exibidos são pontos de entrada representativos e a lista completa é a do lote. Evidência de aceite é o resultado associado ao teste e o artefato/receipt exigido, nunca uma declaração em prosa. `IMPLEMENTED` nesta revisão se refere apenas ao documento. Planejamento materializado, cobertura funcional futura e comportamento observado têm estados independentes. `NOT_APPLICABLE` é reservado a requisito que se prove inaplicável, com justificativa e decisão anotadas; nenhum requisito foi descartado nesta revisão.

| ID | Decisão e requisito | Lote e testes de referência | Arquivos de entrada | Critério e evidência | Status e limitação |
|---|---|---|---|---|---|
| O-01 | Identidade e meta Capability-First | `T-02`, `T-03`, `T-04`, `T-05` | `.github/agents/catalog.yaml`, `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/model.py` | Par canônico ausente/inválido, correto e preservado no receipt | `PLANNED` — Compatibilidade por cliente depende de prova |
| O-02 | 15 agentes, restrições, ferramentas atuais e guardrails | `T-01`, `T-06`, `T-13` | `tools/bootstrap/graph_evidence.py`, `.github/agents/catalog.yaml`, `.github/agents/README.md` | Contagem 15, delta de chamadas/handoffs e permissões em fixture | `PLANNED` — Expansão exige gate próprio |
| O-03 | Homologação no IntelliJ fora do caminho crítico | `T-12`, `T-13` | `tests/evals/agent_parity_cases.yaml`, `.github/agents/README.md` | Relatório separa engenharia e observação comportamental, com trace quando houver | `DEFERRED_USER_VALIDATION` — Cláusula deliberada do usuário |
| O-04 | Baseline, inventário e pontos de perda | `T-01`, `T-02` | `tools/bootstrap/graph_evidence.py`, `.github/agents/catalog.yaml` | SHA e 15 chaves, modos, submodos, aliases e consumidores verificados | `PLANNED` — Grafo estrutural em recuperação |
| O-05 | Identidade agent + modo por ocorrência | `T-02`, `T-03`, `T-04`, `T-05` | `.github/agents/catalog.yaml`, `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/model.py` | Um par e versão autoritativa do início ao receipt | `PLANNED` — Leitura legada delimitada |
| O-06 | Nomenclatura preserva campos independentes | `T-02`, `T-03`, `T-05` | `.github/agents/catalog.yaml`, `.github/agents/routing-graph.yaml`, `tools/hooks/receipt_mcp.js` | Fixture mantém semânticas de mode, grafo, perfis e estado | `PLANNED` — Normalizar apenas origens com equivalência comprovada |
| O-07 | Catálogo existente e contratos de modo | `T-02`, `T-06` | `.github/agents/catalog.yaml` | Defaults, aliases, espécies, skills, entrada, saída e transição válidos | `PLANNED` — Escopo efetivo exige etapa e runtime |
| O-08 | Roteamento determinístico | `T-03`, `T-04` | `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/model.py` | Alias/default válidos resolvem; re-triagem e modo indevido não avançam | `PLANNED` — Nenhuma chamada LLM adicional |
| O-09 | Runner headless integrado | `T-04`, `T-05` | `tools/headless-governance-runner/src/governance_runner/routing/model.py`, `tools/hooks/receipt_mcp.js` | Paridade runner/IDE projetada/gateway com as mesmas fixtures | `PLANNED` — Projeção não é observação na IDE |
| O-10 | Governance Receipt com modo e anti-downgrade | `T-05` | `tools/hooks/receipt_mcp.js` | IDs e scope conferidos no estado; replay idempotente/conflitante distinguido | `PLANNED` — Traces anteriores são tratados pela versão original |
| O-11 | Skills sob demanda e isolamento de contexto | `T-06`, `T-12` | `.github/agents/catalog.yaml`, `tests/evals/agent_parity_cases.yaml` | Lista mínima, falta obrigatória bloqueada e proveniência conservada | `PLANNED` — Carga/aplicação podem ser não observáveis |
| O-12 | Nove famílias consolidadas | `T-07`, `T-08`, `T-09`, `T-10` | `.github/agents/catalog.yaml` | Casos por família e ownership em regras, binding e Jira | `PLANNED` — Equivalência e enforcement condicionais nos lotes específicos |
| O-13 | Governança e modelos preservados | `T-11` | `model-capabilities.yaml` | Todos os pisos aplicáveis, perfis e D6 preservados | `PLANNED` — Há falhas herdadas de política |
| O-14 | Avaliação e telemetria por capacidade | `T-12` | `tests/evals/agent_parity_cases.yaml` | Modelo e modo com proveniência, receipts e registro offline | `PLANNED` — Telemetria depende do que é observável |
| O-15 | Feedback e homologação progressiva | `T-12`, `T-13` | `tests/evals/agent_parity_cases.yaml`, `.github/agents/README.md` | Feedback voluntário ligado ao trace preserva qualificação pendente | `DEFERRED_USER_VALIDATION` — Guia e suporte técnico são escopo de engenharia; uso real é posterior |
| O-16 | Validações determinísticas obrigatórias | `T-02`, `T-03`, `T-04`, `T-05`, `T-06`, `T-07`, `T-08`, `T-09`, `T-10`, `T-11`, `T-12` | `.github/agents/catalog.yaml`, `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/model.py` | Toda regressão do checklist tem fixture e resultado de suite | `PLANNED` — Testes simulados não homologam |
| O-17 | Reuso e simplicidade | `T-03`, `T-06`, `T-08`, `T-13` | `.github/agents/routing-graph.yaml`, `.github/agents/catalog.yaml`, `.github/agents/README.md` | Contagem de componentes, handoffs e referências comparada | `PLANNED` — Novo componente não está no escopo |
| O-18 | Estrutura final e artefatos derivados | `T-13` | `.github/agents/README.md` | Árvore, alvos e geradores listados; drift zero | `PLANNED` — Arquivos de runtime adicionais exigem aprovação |
| O-19 | Fluxo operacional despacho/execução/validação | `T-03`, `T-04`, `T-05`, `T-06` | `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/model.py`, `tools/hooks/receipt_mcp.js` | Do pedido ao receipt em teste integrado offline | `PLANNED` — IDE real é confirmação separada |
| O-20 | Sequência incremental e gates | `T-01`, `T-03`, `T-04`, `T-05`, `T-13` | `tools/bootstrap/graph_evidence.py`, `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/model.py` | DAG respeitado; fronteira incompatível publica atomicamente | `PLANNED` — Aprovação humana antecede execução |
| O-21 | Aceite final e acompanhamento de regressão | `T-13` | `.github/agents/README.md` | Checklist, baseline e gates registrados separadamente | `PLANNED` — Gates herdados em vermelho bloqueiam integração |
| O-22 | Relatório, matriz, evidência e guia | `T-12`, `T-13` | `tests/evals/agent_parity_cases.yaml`, `.github/agents/README.md` | Relatório com fontes, comandos, resultados, limitações e rollback | `PLANNED` — Somente resultados efetivamente produzidos |
| O-23 | Princípio arquitetural agent + capacidade | `T-02`, `T-03`, `T-06` | `.github/agents/catalog.yaml`, `.github/agents/routing-graph.yaml` | Seleção declarativa, contexto mínimo e nenhuma nova camada | `PLANNED` — Consolidação só com prova de redução |
| C-01 | Propagação em todos os produtores e consumidores | `T-01`, `T-03`, `T-04`, `T-05`, `T-12`, `T-13` | `tools/bootstrap/graph_evidence.py`, `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/model.py` | Teste de ida e volta inclui profile, prompts, Gateway, derivados e Context Insight | `PLANNED` — Outros consumidores entram mediante evidência e aditamento |
| C-02 | Anti-downgrade, estado e corte de compatibilidade | `T-03`, `T-04`, `T-05` | `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/model.py`, `tools/hooks/receipt_mcp.js` | Receipt legado de despacho novo, trace/seq trocados e replay conflitante bloqueiam | `PLANNED` — Compatibilidade limitada aos traces identificados como legados |
| C-03 | Graph-First: diagnóstico e recuperação | `T-01`, `T-05`, `T-07`, `T-13` | `tools/bootstrap/graph_evidence.py`, `tools/hooks/receipt_mcp.js`, `.github/agents/catalog.yaml` | Registro e snapshot válidos, grounding, impacto e delta aferidos no commit | `PLANNED` — snapshot inicial recuperado; prova e delta por lote ainda exigidos |
| C-04 | Matriz 15 agentes/capacidades e seis classes | `T-01`, `T-02`, `T-07`, `T-08`, `T-09`, `T-10`, `T-11` | `tools/bootstrap/graph_evidence.py`, `.github/agents/catalog.yaml`, `model-capabilities.yaml` | Identidades físicas/operacionais, defaults, política, I/O, skills e consumidores rastreáveis | `PLANNED` — Consumidores indiretos e enforcement a confirmar na execução |
| C-05 | Estados de skill e progressive disclosure | `T-06`, `T-12` | `.github/agents/catalog.yaml`, `tests/evals/agent_parity_cases.yaml` | Requerida, resolvida, despachada, carregada/aplicada ou não observável | `PLANNED` — Cliente pode não emitir evidência de carregamento/aplicação |
| C-06 | Jira por cliente e autorização pré-efeito | `T-05`, `T-10` | `tools/hooks/receipt_mcp.js`, `.github/agents/catalog.yaml` | Operação/alvo/parâmetros/trace confirmados; negação e replay em testes | `CONDITIONAL` — Sem enforcement comprovado, escrita bloqueada conforme política e risco residual exige decisão |
| C-07 | Regras de negócio sem dupla validação | `T-03`, `T-05`, `T-09` | `.github/agents/routing-graph.yaml`, `tools/hooks/receipt_mcp.js`, `.github/agents/catalog.yaml` | Extract/Analyze/Validate distintos; preservação BR-NNN e gate independente | `PLANNED` — Teste comportamental apenas quando workflow exigir |
| C-08 | Migração gradual de binding por equivalência | `T-08` | `.github/agents/catalog.yaml` | Fixtures por operação cobrem idempotência, roots, backfill e rollback | `CONDITIONAL` — Sem equivalência demonstrada conserva binding; decisão semântica continua humana/LLM onde necessária |
| C-09 | Qualificação e pisos por modo/escopo | `T-11` | `model-capabilities.yaml` | Todos os pisos por perfil, D6, legado, apply/restore e overlays verificados | `PLANNED` — Sem promoção e sem seleção dinâmica neste lote |
| C-10 | Simplicidade e zero resolvedores novos | `T-03`, `T-06`, `T-08`, `T-11`, `T-13` | `.github/agents/routing-graph.yaml`, `.github/agents/catalog.yaml`, `model-capabilities.yaml` | Contagem de agentes, handoffs, LLM, componentes e skills comparada | `PLANNED` — Mudança adicional exige justificativa e aprovação |
| C-11 | Microtarefas, DAG, atomicidade e responsáveis | `T-01`, `T-03`, `T-04`, `T-05`, `T-07`, `T-08`, `T-09`, `T-11`, `T-12`, `T-13` | `tools/bootstrap/graph_evidence.py`, `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/model.py` | 22 unidades delimitadas, dependências e escrita serializada | `PLANNED` — Plano executivo vinculado só após aprovação |
| C-12 | Testes determinísticos e regressões reforçados | `T-01`, `T-05`, `T-07`, `T-08`, `T-09`, `T-10`, `T-11`, `T-12`, `T-13` | `tools/bootstrap/graph_evidence.py`, `tools/hooks/receipt_mcp.js`, `.github/agents/catalog.yaml` | Comando por unidade e negativo correspondente nos contratos | `PLANNED` — Mocks limitados a contrato, sem alegar paridade |
| C-13 | Falhas conhecidas e gates CI | `T-01`, `T-11`, `T-13` | `tools/bootstrap/graph_evidence.py`, `model-capabilities.yaml`, `.github/agents/README.md` | Classificar herdada, introduzida, corrigida e pendente por job | `BLOCKED` — Dois checks herdados; regularização fora do escopo se necessário para integração |
| C-14 | Homologação cotidiana na IDE | `T-12`, `T-13` | `tests/evals/agent_parity_cases.yaml`, `.github/agents/README.md` | Guia e formato de regressão voluntária, com evidência existente | `DEFERRED_USER_VALIDATION` — Usuário faz o ensaio quando usar a IDE; sem requisito pago |
| C-15 | Rollback por fronteira com histórico intacto | `T-03`, `T-04`, `T-05`, `T-08`, `T-10`, `T-11`, `T-12`, `T-13` | `.github/agents/routing-graph.yaml`, `tools/headless-governance-runner/src/governance_runner/routing/model.py`, `tools/hooks/receipt_mcp.js` | Fixture de traces em curso e retorno sem reabrir permissões | `PLANNED` — Preservar recepção segura de traces novos e antigos |
| C-16 | Árvore, fontes, derivados e fluxos completos | `T-13` | `.github/agents/README.md` | Mapa de estrutura, saída de sincronização e alvos conferidos | `PLANNED` — Nenhum runtime paralelo |
| C-17 | Rastreabilidade com status e limitação | `T-01`, `T-13` | `tools/bootstrap/graph_evidence.py`, `.github/agents/README.md` | Matriz liga todas as seções a arquivos/testes com evidência requerida | `IMPLEMENTED` — Somente a documentação de rastreabilidade foi materializada |
| C-18 | Aceite completo e ausência de regressões novas | `T-13` | `.github/agents/README.md` | Checklist e relatório discriminam implementação, CI e observação | `PLANNED` — Gate vermelho e prova estrutural ausente preservam bloqueio |
| C-19 | Revisão consolidada mantendo DRAFT | `T-01`, `T-13` | `tools/bootstrap/graph_evidence.py`, `.github/agents/README.md` | Artefato único, preflight R-064 e parecer/aprovação pendentes | `IMPLEMENTED` — Somente materialização documental; R-065 é da execução |

## Riscos residuais

- Qualquer indisponibilidade por lote do Graph-First bloqueia mutações sujeitas à coleta. A T-01, o roteiro de recuperação e o estado de bloqueio tratam esse risco sem supor geração publicada.
- A publicação fora de ordem pode permitir perda de modo. Publicar a fronteira em lote compatível, com teste cruzado de versões e drenagem de traces. Preservar reversão sem contrair o contrato ativo.
- IDEs podem expor ferramentas sem granularidade por modo ou omitir prova de skill carregada. Restringir efeitos aos caminhos comprovados e preservar como não observável onde aplicável. Uma confirmação do usuário não demonstra enforcement do cliente.
- Reinterpretação de aliases legados, de responsabilidade multidisciplinar ou de qualificações pode ampliar escopo. Usar negações no estado autoritativo, matriz por modo e compatibilidade delimitada.
- As falhas herdadas de modelos e diversidade podem impedir integração mesmo com o diff sem novas falhas. Manter os checks e registrar dependência de regularização.
- A estratégia preserva os 15 agentes sem nova infraestrutura. Funções adicionais nos clientes, disposição de ferramentas Jira e remoção de binding só avançam após evidência e decisão aplicáveis.

## Parecer do Revisor Cético Pré-HITL (R-064)

A revisão independente foi dispensada expressamente pelo usuário, sem emissão de parecer. O usuário aprovou expressamente esta arquitetura em 3 de dezembro de 2026. O usuário dispensou expressamente a revisão independente e autorizou a execução direta. O registro de sua decisão não preenche os metadados do parecer independente, nem libera etapas cujo gate estrutural esteja bloqueado. O plano executivo vinculado registra a preparação da execução.

Plano executivo: [20261203-110938-governance-maintenance-capability-first-agents.md](../implementation/20261203-110938-governance-maintenance-capability-first-agents.md).

A autorização de execução direta foi registrada após a explicitação do parecer pendente. O arquivo `tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py` é alvo de composição e projeção do despacho em T-03/T-05.

Verificação de publicação: o pre-push limpa as variáveis Git locais herdadas antes de rodar fixtures em repositórios temporários. Os checks continuam obrigatórios; escopo técnico desta correção: `.githooks/pre-push`.

Verificação do PR #98: corrigir compatibilidade do bundle Copilot e cenários de integração do gateway e do catálogo. Alvos: `tests/governance_audit/test_consolidacao_orfaos.py`, `deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py`, `tools/export_bundle.py`. A exportação usa o catálogo e as skills necessárias ao pipeline vigente.

### Ajuste da CI com preservação do perfil anterior

Por decisão posterior do usuário, a matriz do PR #97 volta ao `default`. O perfil, os frontmatters, o catálogo e os AgentCards retornam byte a byte aos valores anteriores à tentativa de regularização por rollback. A CI passa a verificar a conformidade da matriz legada com custo e diversidade e a comparar a matriz candidata com os bloqueios esperados. Uma atribuição ou aresta nova sem autorização falha na CI. O resolvedor e seus diagnósticos de homologação e D6 permanecem em vigor e a matriz atual segue inelegível para aplicação canônica sob essa política. CI verde documenta conformidade dos testes com o estado conhecido, sem homologar modelos.
