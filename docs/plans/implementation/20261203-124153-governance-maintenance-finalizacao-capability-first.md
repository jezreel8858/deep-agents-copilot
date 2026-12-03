---
title: "Finalização de Capability-First Agents após o PR #98"
status: IN_PROGRESS
approved: true
author: "@codex"
plan_type: implementation
created_at: "2026-12-03"
date: "2026-12-03"
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
session_id: "sess-20261203-capability-first-finalizacao"
workflow_trace_id: "wf-20261203-capability-first-finalizacao"
plan_ref: docs/plans/implementation/20261203-124153-governance-maintenance-finalizacao-capability-first.md
parent_plan_ref: "N/A — plano raiz"
tier: full
related-planning-doc: "docs/plans/architecture/20261203-104529-capability-first-agents.md"
baseline_commit: 9bdbe326ac022f313e465746f04149483ad2c06a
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
  author_ref: "@codex"
rollback_plan: "Reverter o commit do lote e seus artefatos derivados em conjunto. Bloquear sessões incompatíveis e reconciliar efeitos inconclusivos."
allowed_files:
  - docs/plans/implementation/20261203-124153-governance-maintenance-finalizacao-capability-first.md
  - .github/agents/*.agent.md
  - .github/agents/catalog.yaml
  - .github/agents/routing-graph.yaml
  - .github/agents/workflows.md
  - .github/agents/workflows/pipeline-templates.json
  - .github/prompts/*.prompt.md
  - .github/skills/*/SKILL.md
  - .github/skills/*/references/*.md
  - .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
  - .a2a/agentcards/*.json
  - model-capabilities.yaml
  - tools/model_profiles/capabilities.py
  - tools/model_profiles/resolver.py
  - tools/bootstrap/graph_evidence.py
  - tools/headless-governance-runner/src/governance_runner/routing/*
  - tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
  - tools/headless-governance-runner/src/governance_runner/runner/telemetry/otel.py
  - tools/hooks/receipt_mcp.js
  - tools/hooks/validate_step_receipt.js
  - tools/context-insight-visualizer/template/scripts/*.js
  - deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
  - deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
  - deploy/local-chat-gateway/src/local_chat_gateway/session_store.py
  - deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
  - deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
  - deploy/local-chat-gateway/src/local_chat_gateway/telemetry.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
  - deploy/local-chat-gateway/tests/unit/test_permission_policy.py
  - deploy/local-chat-gateway/tests/unit/test_sdk_session.py
  - deploy/local-chat-gateway/tests/unit/test_telemetry.py
  - deploy/local-chat-gateway/tests/integration/test_session_store.py
  - tools/headless-governance-runner/tests/routing_unit/test_graph_loader.py
  - tools/headless-governance-runner/tests/routing_unit/test_graph_consistency_cross_ref.py
  - tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
  - tests/governance_audit/test_catalog_modes.py
  - tests/governance_audit/test_pipeline_templates.py
  - tests/governance_audit/test_model_profiles_parity.py
  - tests/operational_flow/test_stop_hook_receipt_validator.py
  - tests/model_profiles/test_capabilities.py
  - tests/bootstrap/test_graph_first.py
---

# Finalização de Capability-First Agents após o PR #98

## 1. Contexto e objetivo

Referência de arquitetura no [plano Capability-First](../architecture/20261203-104529-capability-first-agents.md) e histórico de execução no [plano do PR #98](20261203-110938-governance-maintenance-capability-first-agents.md). A consulta remota `git ls-remote origin refs/heads/develop` confirmou o merge `9bdbe326ac022f313e465746f04149483ad2c06a` em 03/12/2026. O ref local `origin/develop` ainda apontava para `21f5566`. O diagnóstico e a branch isolada usam o SHA verificado no remoto. Revalidar o remoto antes da primeira mutação.

| ID | Evidência de partida | Estado nesta entrega |
| --- | --- | --- |
| A01 | `stage_modes` e `compile_pipeline` projetam modo por template. Entrada de teste com modo solicitado `performance` manteve `@code-review:geral`. O compilador não recebe uma decisão de modo vinculada à etapa. | Confirmado |
| A02 | `resolve_capability` devolveu `docs-engineer:business_rules:extract` para `business_rules` sem submodo. O template contém validação independente e nenhuma etapa explícita `business_rules:analyze`. Ativações indiretas requerem inventário. | Confirmado em parte |
| A03 | `mode_skills` usa a interseção de `related_skills` com o conjunto transversal, mais skills específicas. Defaults de `developer` e `deep-search` retornaram três e quatro skills, respectivamente. Conferir dependências obrigatórias pelos contratos antes de mudar a lista. | Resolução observada |
| A04 | `receipt_matches_dispatch` retornou verdadeiro com modo, versão, trace e etapa corretos, sem veredito ou resultado. Auditar validações posteriores antes de classificar suposto avanço de etapa como reproduzido. | Validação parcial confirmada |
| A05 | O MCP usa `assessments = new Map()`. A recepção já compara digest para replay na instância atual. Verificar recriação no mesmo trace, checkpoints do gateway e fontes reais de recuperação. | Estado volátil confirmado |
| A06 | `mode_responsibilities` já entra no conjunto de responsabilidades para seleção estática. Cobertura de mapeamentos órfãos, defaults, overlays, apply e restore exige comparação dirigida. | Integração existente |
| A07 | Colisão de identidade estrutural reproduzida tanto com a publicação histórica quanto com uma reconstrução offline do merge. Detalhes na seção 6. | Confirmado |
| A08 | Headless, políticas do gateway e callback SDK referenciam a proteção de escrita Jira. Cobertura por caminho e precedência ainda requerem teste. | Controles identificados |
| A09 | Telemetria, binding e consumidores legados requerem inventário de cada caminho real. | Em diagnóstico |
| A10 | `python -m pytest -n 0 -q --tb=short tests/governance_audit/test_catalog_modes.py` no merge, 31 testes aprovados. Os templates passaram em 15 testes. O teste existente de downgrade e replay conflitante passou com 61 casos desmarcados pelo filtro. | Baseline parcial, 47 casos aprovados |

## 2. Decisão técnica

O router entrega a seleção solicitada. A etapa fixa determina uma capacidade obrigatória e a consultiva delimita um conjunto fechado e um default explícito quando permitido. O compilador valida a decisão vinculada à etapa e grava a identidade autorizada e as skills e contratos necessários. O despacho usa esse registro e o receipt comprova identidade, saída e evidência conforme o contrato registrado. Gateway, runner e IDE consomem essa projeção pelos mecanismos já existentes. Retriações autorizadas revalidam o restante do pipeline e preservam o histórico concluído.

A ordem é despacho governado, normalização inequívoca de compatibilidade na entrada, default autorizado e inferência por intenção exclusivamente em invocações não governadas. Um conflito bloqueia ou retorna à decisão autorizada. As capacidades do catálogo e a política de modelos continuam vinculadas ao resolvedor atual.

## 3. Alternativas consideradas

| Abordagem | Decisão |
| --- | --- |
| Usar a escolha do router indiscriminadamente | Descartada pelo risco de substituir etapas obrigatórias e ampliar permissões. |
| Criar um framework separado de modos ou schemas extensos para todos os resultados | Descartada por duplicar autoridade e aumentar o custo de sincronização. |
| Restaurar autorizações com base no chat ou reaplicar todo o pipeline após restart | Descartada porque o chat não comprova autoridade nem o estado de efeitos externos. |
| Ignorar colisões ou usar diff textual como resultado do Graph-First | Descartada por comprometer a integridade do delta. |

## 4. Escopo e fronteiras

Preservar os 15 agents, dez workflows, modelos e perfis dos PRs #97 e #98, allowlist, política D6, Graph-First, Evidence-First, Agent-First, Flat Delegation, Context Firewall, Context Mode, Least-Tools, HITL e Governance Receipt. Congelar `model-profiles.yaml`, `model-allowlist.yaml` e valores de modelos nos agents, catálogo e AgentCards. Qualquer revisão de frontmatter ou artefato exportado compara esses valores com a baseline. Sem novo agent, MCP, resolvedor de modelos, banco, workflow, orquestrador, máquina de estados ou dashboard. Handoffs e chamadas LLM obrigatórios permanecem na baseline. Binding e Jira só recebem alterações justificadas por uma lacuna confirmada. A homologação operacional ocorre posteriormente no IntelliJ IDEA, pelo usuário.

## 5. Lotes e tarefas de execução

Cada linha identifica `target_files` dentro de `allowed_files`, dependência, evidência de partida, comando, critério de aceite e rollback. Os grupos de testes abaixo são executados a partir da raiz, exceto os dois subprojetos. Separar fixtures, mudanças e regressão dirigida em commits atômicos por fronteira de contrato, mantendo geração e fonte juntas.

| Tarefa e dependência | target_files | Evidência, verificação e DoD | Rollback |
| --- | --- | --- | --- |
| T01 Baseline e consumidores. Antes de qualquer lote de código. | Plano | A01–A10. V1, V3 e V8. Fixar SHA de `develop`, inventariar produtores/consumidores e registrar verificação Graph-First. Suspender mutações sem evidência estrutural obrigatória. | Repetir a coleta no novo SHA se `develop` avançar. |
| T02 Precedência e migração nas instruções. T01. | `.github/agents/*.agent.md`, `.github/prompts/*.prompt.md`, `.github/skills/*/references/*.md`, `.github/agents/workflows.md`, catálogo, testes de catálogo | A01 e A02. V1. Auditar Root, Router, arch-advisor, code-review, codegraph-engine, agent-auditor, governance-maintainer, debugger, docs-engineer, developer e pr-gatekeeper. Cobrir exemplos, prompts, referências e handoffs. Conflitos legados identificados têm normalização única ou rejeição. | Reverter instruções e teste do lote, mantendo a precedência e regras da versão implantada. |
| T03 Modo fixo e consultivo. T01–T02. | `pipeline-templates.json`, `routing-graph.yaml`, `routing/{graph_policy,graph_loader,model,state_machine,handoff}.py`, schema, `governance_pipeline.py`, `api/routes.py`, tests de template, loader e gateway | A01. V1, V4, V5. Provar preservação de performance, compliance, devops, adr e somente_estilo em etapa autorizada, alternativas por agent e FAST/STANDARD/STRICT. Gate geral rejeita modo restrito, re-triagem não herda seleção indevida e etapa sem modo segue seu contrato. Conferir projeção IDE, runner e gateway e rejeitar receipt geral para modo especializado. | Reverter projeção, templates e adapters juntos. Sessão versionada incompatível é bloqueada. |
| T04 Skills obrigatórias. T03. | `catalog.yaml`, `graph_policy.py`, `.github/skills/*/SKILL.md`, testes de catálogo e templates | A03. V1. Resolver skills transversais aplicáveis, base obrigatória e específicas. Só considerar condições com mecanismo existente. Validar caminho e disponibilidade antes do despacho, aplicar carregamento progressivo e preservar guardrails. Cobrir defaults de developer, deep-search, codegraph-engine, agent-auditor e docs-engineer e o restante dos modos ativos. | Reverter metadados e carregamento como unidade. |
| T05 Saídas verificáveis. T03–T04. | Catálogo, `graph_policy.py`, `receipt_mcp.js`, `validate_step_receipt.js`, `governance_pipeline.py`, `state_machine.py`, testes de receipt, runner e gateway | A04. V1, V2, V4, V5. Arnês demonstra bloqueio de saída ausente, destino/artefato ou tipo de plano inválido, veredito ausente, evidência insuficiente e rollback requerido. Validar BR-NNN, resultados de teste, migração e retorno externo quando exigidos pela etapa. Há aceite positivo com artefato real de fixture e contrato válido. Validar caminhos sem escapes e usar autoridade do despacho. | Reverter consumidor e schema juntos. Preservar rejeição de versões incompatíveis e registros já concluídos. |
| T06 Regras de negócio. T03–T05. | `catalog.yaml`, `pipeline-templates.json`, `graph_policy.py`, `docs-engineer.agent.md`, `arch-advisor.agent.md`, `code-review.agent.md`, skill `business-rules-governance`, testes de templates e receipt | A02. V1, V2. Alias de extração e submodo inequívoco funcionam. Validação permanece independente e depende de etapa autorizada. Ambiguidade bloqueia; análise semântica complexa possui ativação autorizada e condicional. Test-engineer conserva a verificação quando requerida. | Reverter alterações de compatibilidade sem reabilitar despacho ambíguo em sessões novas. |
| T07 Continuidade, versão e replay. T05. | `receipt_mcp.js`, `validate_step_receipt.js`, `governance_pipeline.py`, `session_store.py`, `state_machine.py`, testes de hook e sessão | A05. V2, V4, V5. Identidade inclui trace, etapa, modo, versão, sequência e escopo. Preservar aprovações, evidências, digests, concluídos e inconclusivos onde houver autoridade confiável. Testar restart, trace desconhecido, reabertura de trace, ausência de estado, replay igual e divergente e downgrade. Estado incerto bloqueia retomada, com nova decisão autorizada quando aplicável. | Reverter formato de persistência por fronteira com leitura segura. Isolar registros incompatíveis e reconciliar efeitos externos antes de retomar. |
| T08 Jira e clientes. T03, T07. | `sdk_adapter.py`, `permission_policy.py`, `sdk_session.py`, agents e referências Jira relevantes, testes de SDK e permissões | A08. V2, V4, V5. Matriz IDEA, VS Code, gateway, headless e clientes suportados com ponto de decisão pré-efeito. Cobrir escrita disfarçada de leitura, confirmação de PR, autorização com origem/destino/campos diferentes, prompt injection, transição e resultado inconclusivo. Confirmar com mocks. Documentar enforcement que os clientes não expõem e o caminho governado comprovado. | Manter bloqueio de escrita na primeira fronteira confiável quando uma autorização válida não puder ser recuperada. |
| T09 Consistência de modelos. T03–T04. | `model-capabilities.yaml`, `tools/model_profiles/capabilities.py`, resolvedor existente, testes de capacidades e paridade | A06. V6, V8. Validar modos, defaults, política inválida, órfãos e mapeamentos cruzados. Provar avaliação estática de todas as responsabilidades autorizadas, política equivalente justificada, D6, overlays, apply e restore. Manter diagnósticos conhecidos `MODEL_NOT_QUALIFIED` e `COST_HIERARCHY` visíveis quando aplicáveis e sinalizar qualquer diferença nova. | Reverter extensão de política e testes juntos, preservando matriz, elegibilidade e dados de restore. |
| T10 Identidade do exporter. Diagnóstico em T01; correção antes de mutação dependente de delta. | `tools/bootstrap/graph_evidence.py`, `tests/bootstrap/test_graph_first.py` | A07. V3. Comparar IDs, qualificadores, arestas, digests, publicação e snapshots reais. Corrigir chave na fronteira interna se o export fornecer identidade estável defensável e o teste provar estabilidade em mudança de linha. Registrar fronteira externa e manter falha fechada se insuficiente. Verificar cobertura, scope, provenance, evidências cross-repo e operações múltiplas no mesmo despacho. | Reverter alteração do adaptador, mantendo bloqueio de identidade ambígua e snapshots preservados. |
| T11 Telemetria. T03, T05 e T07. | `validate_step_receipt.js`, `receipt_mcp.js`, telemetria existente de runner/gateway, scripts existentes do visualizador, testes de telemetria e receipt | A09. V2, V4, V5. Correlacionar solicitação, decisão autorizada, despacho e relato por trace, etapa, sequência, agent e versão. Confirmar como o cliente projeta Task. Usar sinais estruturados existentes. Distinguir declarado, validado, observado, confirmado e indisponível. Validar campos de modelo, skill e evidência com proveniência quando disponíveis e evitar payloads sensíveis. | Retirar os campos aditivos e preservar compatibilidade das trilhas existentes. |
| T12 Binding. T01. | `project-scanner.agent.md`, skill `project-scanner` e referências de binding, plano | A09. V3 e V7. Mapear descoberta, scan, stack, registro, adapters, backfill, reconciliação, configuração local/MCP, contexto, CodeGraph, cross-project, paths e recuperação. Classificar equivalência, reusar operações determinísticas já testadas e preservar caminhos ainda necessários. R-034, R-043, HITL, idempotência e backfill sem sobrescrita cobertos. | Reverter apenas o redirecionamento demonstrado, preservando registros e mecanismos existentes. |
| T13 Encerramento. T01–T12. | Plano, fontes alinhadas e AgentCards derivados | V1–V8 e checks obrigatórios no mesmo SHA. Comparar baseline de agents/workflows/modelos/handoffs/LLM, verificar drift e descrever ganhos medidos, limitações e relatório final A–F. Registrar procedimento voluntário de feedback IDE com trace, capacidade e resultado, sem código ou credenciais. | Reverter o lote afetado e regenerar somente os derivados da fonte revertida. |

### Comandos de verificação

Executar via Context Mode. Selecionar os casos adicionados em cada lote antes da suíte completa.

- V1 — `python -m pytest -n 0 -q tests/governance_audit/test_catalog_modes.py tests/governance_audit/test_pipeline_templates.py`
- V2 — `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py`
- V3 — `python -m pytest -n 0 -q tests/bootstrap/test_graph_first.py` e coleta `python -m tools.bootstrap.graph_evidence collect --project deep-agents-copilot --allow-root <raiz-autorizada> --mode context_grounding --mode impact_analysis --target-file <alvo-do-lote>`. Usar o projeto registrado e as raízes aprovadas. Validar ampliação de fronteira antes de expandir alvos. Fixar a referência estrutural antes de alteração aplicável e coletar `structural_delta` com o baseline, escopo e arquivos permitidos.
- V4 — No diretório `tools/headless-governance-runner`, `python -m pytest -n 0 -q tests/routing_unit tests/runner_unit`.
- V5 — No diretório `deploy/local-chat-gateway`, `python -m pytest -n 0 -q tests/unit tests/integration`.
- V6 — `python -m pytest -n 0 -q tests/model_profiles tests/model_allowlist tests/governance_audit/test_model_profiles_parity.py`.
- V7 — `python -m pytest -n 0 -q tests/bootstrap` e `python -m tools.bootstrap dry-run`.
- V8 — `python -m tools.governance_sync --check`, `git diff --check`, `git diff --exit-code 9bdbe326ac022f313e465746f04149483ad2c06a -- model-profiles.yaml model-allowlist.yaml`. Comparar campos de modelo dos agentes e artefatos derivados, contagem e identidade dos agents/workflows e validar as suítes, workflows e checks requeridos pelo repositório no commit entregue.

## 6. Evidência estrutural, riscos e rollback

CodeGraph 3.17.0. Projeto `deep-agents-copilot`, commit histórico `64ef469ad2e67881ae2a34f464a17b94117c1b04`, publicação `56382529a2a44a83a4166c8dab4c7ad6`, baseline fixada `7bb70fe10e3166dc487affb983fde259c057ecddb22bec55fadc9eb83df0fbaa`. Export com 3.012 nós e 22 grupos de chaves repetidas. As funções `_bridge_permissao` (IDs 608 e 622, linhas 624 e 1604, 8 arestas incidentes no conjunto) e `_on_event` (610 e 627, linhas 710 e 1816, 19 arestas) são exemplos no mesmo arquivo `sdk_session.py`.

Reconstrução offline do snapshot Git de `9bdbe32`, sem promover uma publicação, produziu 3.034 nós, 4.226 arestas e 22 grupos. As mesmas funções aparecem nos IDs 608/622 e 610/627, nas linhas 628/1608 e 714/1820. O export observado nesses nós não incluiu qualificador. `graph_sets` recebe os IDs e projeta nós e arestas em `arquivo, tipo, nome`, onde ocorre a colisão. A inspeção somente leitura da tabela nodes do índice histórico mostrou os mesmos qualified_name, sem parent_id ou scope, para as funções em colisão. Os IDs iguais nesses dois exports não demonstram estabilidade em outras revisões. A validação de identidade retorna `GRAPH_EXPORT_AMBIGUOUS_SYMBOL_IDENTITY` em ambos. Delta permanece inconclusivo. A tarefa T10 precisa verificar se o contexto qualificado pode ser obtido e mantido com semântica estável, ou registrar a fronteira de dados do exporter.

A reconstrução ligou `graph_policy.py` a `graph_loader.py`, `model.py`, `state_machine.py` e `sdk_adapter.py`, e `governance_pipeline.py` a `api/routes.py` e `app.py`. O export localizou 45 símbolos de `receipt_mcp.js` sem vizinhos entre arquivos nessa exportação. Isso delimita a cobertura do grafo. Para a fronteira JS/Python, complementar o diagnóstico da interface com contrato e integração offline e manter a exigência de evidência estrutural aplicável. Reverter por lote apenas depois de identificar efeitos externos pendentes. Proibir restauração de autoridade por inferência.

## 7. Critérios de aceite e relatório

- CA-01 — Identidade solicitada, autorizada, despachada e reportada rastreável. Divergência bloqueada ou devolvida à re-triagem autorizada. Compatibilidade explícita para aliases e legado.
- CA-02 — Skills obrigatórias válidas e contratos verificáveis por etapa. Resultado ou evidência faltante bloqueia avanço, incluindo regra de negócio e materialização.
- CA-03 — Replay, restart, versão, efeito inconclusivo e Jira avaliados por cliente. Autorizações, escopo e checks independentes preservados.
- CA-04 — Política de modelos consistente, paridade da matriz configurada e diagnósticos preservados. Evidência Graph-First com cobertura e proveniência explícitas. Se delta seguir bloqueado, documentar fronteira exata e manter bloqueio.
- CA-05 — Validação determinística e integração completas, derivados sincronizados, CI verificado e ausência de drift. Quaisquer itens técnicos bloqueados mantêm engenharia em estado parcial ou bloqueado.
- CA-06 — Relatório final inclui síntese, matriz individual com problema, causa, arquivos, solução, teste, evidência e status, arquitetura, comandos e resultados, CI, delta real de componentes/agents/MCPs/workflows/handoffs/LLMs/arquivos e limites por cliente. Estados por achado: FIXED, ALREADY_FIXED, NOT_REPRODUCED, CONDITIONAL, BLOCKED, DEFERRED_USER_VALIDATION. Declarar os seis estados do anexo separadamente. Paridade comportamental fica NOT_RUN e qualificação operacional PENDING_USER_VALIDATION.

## 8. Segurança e evidência

| Ameaça | Controle e evidência esperada |
| --- | --- |
| Falsificação de despacho, downgrade, repetição | Fonte de autoridade registrada, versão explícita, digest por evento e política de retomada. Testes negativos com sessões desconhecidas, estado faltante, alteração concorrente e replays conflitantes. |
| Documento ou retorno externo muda intenção, escopo ou destino | Vincular aprovação à identidade do evento, operação, alvo, campos, trace e etapa. Tratar texto e receipts como dados. Validar transições e bloquear efeitos sem autoridade na fronteira do cliente. |
| Artefato fabricado ou caminho fora de escopo | Validar tipo, destino e existência pela fronteira de execução, incluindo caminhos relativos, links e fontes de evidência. Cobrir escopo e artefato divergente. |
| Vazamento em telemetria | Registrar identificadores, classificação de proveniência e digests quando aplicáveis. Minimizar PII e não persistir conteúdo de prompts, credenciais ou repositórios através da nova telemetria. Usar auditoria de dependências e configurações vigentes. |

Aprovação humana registrada em 03/12/2026 para implementar e solicitar PR para develop. Revisão independente registrada com zero rodadas conforme a instrução direta de não invocar router ou subagents neste chat. A validação de schema do plano é uma conferência determinística. A aprovação anterior do PR #98 refere-se à execução anterior.


## Evidências do primeiro lote de implementação

| Achado | Resultado observado | Status |
| --- | --- | --- |
| A01 Seleção consultiva | Mesmo resolvedor de capacidades compila a decisão vinculada à etapa, preserva a seleção no pipeline e restringe o despacho à responsabilidade escolhida. Modos fixos incompatíveis são rejeitados. | FIXED |
| A02 Compatibilidade BR | Alias de extração preservado. Legado ambíguo rejeitado e validação exige submodo explícito e etapa autorizada. A rota consultiva tem opção autorizada para análise complexa. | FIXED |
| A03 Skills | Base obrigatória explícita para dependências confirmadas de developer, deep-search, agent-auditor, codegraph-engine e docs-engineer. Guardrails e referências continuam no catálogo existente. | FIXED |
| A04 Contrato de saída | Validação central no pipeline para materialização de plano e validação de regras de negócio. Contratos adicionais de migração/testes/efeitos dependem do artefato e da autoridade que cada cliente expõe. | CONDITIONAL |
| A05 Sessão | Registro atômico do início do trace versionado no diretório de auditoria existente. Receipt repetido e histórico confiável seguem o comportamento existente. Se o processo local perder a autoridade ou a expulsar da memória, novo assessment para o mesmo trace é rejeitado. | FIXED |
| A06 Modelos | Checagem de cobertura e órfãos para responsabilidades de modo. Nenhuma alteração em perfil, matriz ou allowlist. | FIXED |
| A07 Graph-First | Export, publicação e índice real foram consultados. Nome qualificado e parent_id no índice não separam os exemplos. Preservado o bloqueio do delta em vez de usar posição de linha ou número de entrada como identidade. | BLOCKED |
| A08 Jira | Gateway e headless mantêm bloqueio pré-efeito nos adapters existentes. O set atual de ferramentas de escrita cobre criação, atualização, comentário e transição. A validação do gateway inclui a exigência de autorização específica. Ensaio real e isolamento IDE ficam fora da verificação de engenharia disponível. | CONDITIONAL |
| A09 Binding | Bootstrap mantém status, proposta, registro, reconciliação, configuração MCP, integração e consulta. Scan e adapters continuam com o project-scanner e o runbook. Identificação semântica de stack, backfill e recuperação exigem o fluxo de origem quando o bootstrap só comprova parte da operação. | CONDITIONAL |
| A09 Telemetria | Receipt MCP audita modo solicitado, autorizado, despachado e validado. Gateway e runner conservam a identidade na estrutura de sessão; a observabilidade de execução comportamental permanece indisponível. | CONDITIONAL |

O caminho seguro comprovável para Jira neste ciclo é usar os controles pré-efeito do gateway e do headless. No IntelliJ IDEA, VS Code e outros clientes que não exponham esse interceptor, as instruções de agent fornecem guardrails declarados. A capacidade de isolamento nesses clientes permanece sem comprovação. Auditoria de trace do MCP retém um hash, sem payload, para impedir recadastro após restart. A indisponibilidade do journal bloqueia o início de um trace versionado.

Resultados registrados antes do PR: 138 testes direcionados aprovados no gateway. Check de documentação com 21 artefatos e zero drift. Check de AgentCards com 15 mapeados e zero drift. As suítes locais amplas de receipt, Graph-First, modelos e headless excederam o limite por invocação e devem ser verificadas na integração. Ensaios reais de cliente, benchmarks e SDK permanecem fora da homologação determinística.

`engineering_implementation: PARTIALLY_COMPLETED`, `deterministic_validation: PARTIAL`, `structural_evidence: INCONCLUSIVE`, `client_enforcement: PARTIAL`, `behavioral_parity: NOT_RUN`, `operational_qualification: PENDING_USER_VALIDATION`. Atualizar após a integração e nova avaliação dos itens condicionais.
