---
title: "Correções pontuais finais de Capability-First Agents"
status: IN_PROGRESS
approved: true
author: "@codex"
plan_type: implementation
created_at: "2026-12-03"
date: "2026-12-03"
tier: full
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
session_id: sess-20261203-capability-first-correcoes-pontuais
workflow_trace_id: wf-20261203-capability-first-correcoes-pontuais
plan_ref: docs/plans/implementation/20261203-132601-governance-maintenance-correcoes-pontuais-capability-first.md
parent_plan_ref: "N/A — plano raiz"
related-planning-doc: docs/plans/implementation/20261203-124153-governance-maintenance-finalizacao-capability-first.md
baseline_commit: 124504047c4da440206212d5ada32e28513a91c0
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
rollback_plan: "Reverter por lote, preservando os contratos de histórico e o bloqueio de ambiguidades. Não regravar índices retidos nem descartar evidência."
allowed_files:
  - docs/plans/implementation/20261203-132601-governance-maintenance-correcoes-pontuais-capability-first.md
  - .github/agents/catalog.yaml
  - .github/agents/docs-engineer.agent.md
  - .github/agents/code-review.agent.md
  - .github/agents/workflows/pipeline-templates.json
  - .github/skills/agent-contracts/references/receipt-step-delta-schema.yaml
  - .github/skills/business-rules-governance/references/modo-business-rules.md
  - tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py
  - tools/headless-governance-runner/src/governance_runner/routing/state_machine.py
  - deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
  - tools/hooks/receipt_mcp.js
  - tools/hooks/validate_step_receipt.js
  - tools/bootstrap/graph_evidence.py
  - tests/governance_audit/test_pipeline_templates.py
  - tests/governance_audit/test_catalog_modes.py
  - tests/governance_audit/test_workflows_parity_and_gates.py
  - tests/operational_flow/test_stop_hook_receipt_validator.py
  - tests/bootstrap/test_graph_first.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
  - tools/headless-governance-runner/tests/routing_unit/test_graph_loader.py
  - .a2a/agentcards/*.json
---

# Correções pontuais finais de Capability-First Agents

## 1. Contexto e objetivo

Diagnóstico no head do [PR #99](https://github.com/jezreel8858/deep-agents-copilot/pull/99), `124504047c4da440206212d5ada32e28513a91c0`, ainda aberto para `develop`. A consulta remota confirmou `develop` em `9bdbe326ac022f313e465746f04149483ad2c06a`. Revalidar ambos antes de implementar. Se o PR já estiver incorporado, partir do `develop` atualizado.

| ID | Evidência reproduzida no head do PR | Causa observada |
| --- | --- | --- |
| E01 | O molde de refatoração tem `plan_materialization` com `@docs-engineer:author`, sem `materialized_plan`. Seis outras materializações já têm contrato. | Metadado foi aplicado às etapas chamadas `plano_materializacao`; faltou a etapa de nome distinto. |
| E02 | `validate_output_contract` rejeita `rule_results: []` mesmo com veredito aprovado. Aceita um resultado com `src/does-not-exist.py:9999`. | Regra de não vazio e validação sintática da referência. O validador não compara baseline, snapshot, cobertura nem a coerência entre vereditos. |
| E03 | Plano existente do tipo da pasta, em DRAFT, passa pela checagem mesmo quando a etapa nunca declarou esse tipo ou destino. | O contrato vigente é genérico e a etapa não comunica o tipo e a autoridade de materialização. |
| E04 | Inspeção dos 15 agents, 45 capacidades e 101 etapas. Os defaults de security-reviewer, plan-critic, debugger e test-engineer não resolvem, respectivamente, a rubrica de segurança, a de conformidade, o código de diagnóstico e a política de cobertura. `verification-before-completion` de plan-critic já está presente. | Parte das dependências obrigatórias estava somente em `related_skills`. A validação verifica que há nome e descrição, sem conferir identidade ou referências obrigatórias. |
| E05 | CodeGraph 3.17.0, reconstrução isolada do head. 3.040 nós, 4.238 arestas e 22 grupos de colisão, dos quais 21 em Python e um em JavaScript. `graph_sets` retorna `GRAPH_EXPORT_AMBIGUOUS_SYMBOL_IDENTITY`. | A perda acontece em mais de uma fronteira. O índice achata o escopo de símbolos aninhados nos casos auditados. O export JSON também não transmite qualificadores. A normalização usa uma chave que elimina a distinção de nós quando as três partes coincidem. |

## 2. Decisões técnicas

Usar a etapa compilada, com trace, modo, autoridade de escopo e referências de snapshot verificadas, como fonte para validar o receipt. Usar o mesmo `validate_output_contract` via `validate_step` e manter precedência dos bloqueios Graph-First. A saída de um agent pode fornecer dados para verificação. A autoridade de projeto, raízes, baseline, caminho ou fase vem do despacho e do runtime.

Representar ausência fundamentada de regras como caso explícito, com fontes verificadas, escopo inspecionado e baseline conhecida, quando houver. Resultado insuficiente bloqueia. Validar cobertura de IDs de regras e coerência entre estado individual, severidade e veredito pela política canônica, incluindo tratamento de regras alteradas. A verificação confirma referências, cobertura e consistência técnica. A interpretação semântica permanece responsabilidade do revisor.

Resolver skills no catálogo existente pela ordem transversal, base, modo e condição da etapa ou stack. Condições usam sinais autorizados já disponíveis. Preservar a biblioteca de referências em `related_skills`, sem carregamento integral. Reutilizar a validação de frontmatter, acrescentar identificação canônica e tratar separadamente os aliases que o inventário comprovar.

No grafo, buscar primeiro identidade estável que o CodeGraph já exponha. Quando o pacote perder escopo, testar qualificação estrutural com dados do índice ou da AST do mesmo snapshot, se inequívocos e com proveniência verificável. Usar ID interno somente para ligar nós e arestas dentro da exportação. Só usar posição para alinhar um nó à declaração do mesmo snapshot. A identidade entre snapshots precisa sobreviver à inclusão de linhas e à movimentação no mesmo escopo. Avaliar assinaturas estruturais para overloads e declarar bloqueio quando o parser ou export não der elementos confiáveis.

## 3. Alternativas descartadas

- Aceitar um caminho sintaticamente válido ou uma lista vazia como prova. Isso perde a ligação com o artefato, os IDs e o snapshot.
- Carregar todas as skills relacionadas em cada despacho. Isso amplia contexto e esconde quais dependências são necessárias.
- Desambiguar por linha, ordem no export, ID transitório, sufixo arbitrário ou hash isolado de conteúdo. Esses dados não mantêm identidade semântica entre snapshots.
- Ignorar nós ou arestas ambíguos, enfraquecer assertions, substituir deltas por diff textual ou evoluir um catálogo paralelo.

## 4. Escopo e inventário

Preservar os 15 agents, os dez templates e 101 etapas, modelos e valores de frontmatter, `model-profiles.yaml`, `model-allowlist.yaml`, políticas D6, integrações e gates. Nenhum novo agent, MCP, orquestrador, catálogo, resolvedor, banco ou chamada obrigatória a LLM. A validação comportamental no IntelliJ IDEA é do usuário. Alteração em dependência externa exige escopo próprio autorizado.

### Contratos de saída por workflow

| Workflow do template | Etapas | Saídas com guarda atual ou a auditar |
| --- | ---: | --- |
| BUG-FIX | 11 | Plano com contrato, evidência estrutural e RED/GREEN. Examinar referência a resultado executado e vínculo com critério. |
| REFACTORING | 13 | `plan_materialization` sem contrato, extração BR, caracterização, validação BR e delta. |
| TECHNICAL-ANALYSIS | 3 | Evidência estrutural, parecer consultivo e análise de segurança condicional. Parecer sem artefato verificável permanece declarativo. |
| FEATURE-DEVELOPMENT | 18 | Plano com contrato, testes, verificação de runtime e impacto estrutural. |
| GOVERNANCE-MAINTENANCE | 7 | Plano com contrato, verificações de governança e delta. |
| DEPENDENCY-VULNERABILITY-REMEDIATION | 11 | Plano com contrato, regressão e delta. |
| FRAMEWORK-MIGRATION | 18 | Plano com contrato, extração e validação BR, caracterização, paridade, validação incremental, runtime e evidência de migração. Examinar rollback documentado. |
| RELEASE-READINESS | 8 | Validações e delta de release. Distinguir verificação do efeito externo de veredito declarado. |
| PROMPT-SYNTHESIS | 4 | Grounding de código condicionado, elicitação e saída consultiva. |
| UI-LAYOUT | 8 | Plano com contrato, validação aplicável e delta. |

Usar o inventário da execução para classificar cada uma das 101 etapas em saída verificável, guarda estrutural existente, condição de verificação ou parecer declarativo. `ground_truth_validation` e `validacao_regras` recebem o contrato do catálogo. `ground_truth_rules_extraction` e `extracao_regras` exigem investigação do destino autorizado e da autoridade sobre o artefato. Resultados de testes, migrações de banco e rollback só ganham contrato onde o runtime conseguir confrontar o recibo com uma fonte segura concreta. Registrar explicitamente o motivo de qualquer caso que permaneça apenas declarativo.

### Auditoria inicial de skills

A tabela separa dependências de base já observadas, propostas para confirmar e grupos especializados existentes. As skills transversais já resolvidas se somam a essas entradas. A matriz final inclui cada modo e o conjunto efetivo.

| Agent | Modo padrão | Base atual ou proposta | Específicas e condicionais a conferir | Justificativa |
| --- | --- | --- | --- | --- |
| agent-router | default | Avaliar `confidence-fallback-policy` | Observabilidade como referência quando aplicável | Fallback determinístico e re-triagem. |
| agent-root | default | `agent-contracts`, `handoff-governance` via transversais | Nenhuma adição demonstrada | Handoff, receipt e gates. |
| deep-search | default | `tavily`, `confidence-fallback-policy` atuais | Referências de pesquisa conforme pedido | Contrato de busca e fallback. |
| agent-auditor | default | `governance-audit-patterns` atual | `repo_hygiene` | Rubrica de auditoria e modo especializado. |
| governance-maintainer | default | Conferir `yaml-governance` e `efficient-batch-code-modification` | `governance-factory-patterns` se exigida pelo modo | Governança declarativa e criação autorizada. |
| pr-gatekeeper | default | `git-governance` e verificação via transversais | Jira e runtime sob condição | Isolar dependências de Git/PR e de operação externa. |
| plan-critic | default | `plan-conformance-patterns` proposta. `verification-before-completion` já resolvida | Rubrica e checklist de fase | Admissão e preflight. |
| codegraph-engine | context_grounding | `codegraph-optave-usage` atual | Nove modos declarados. Conferir combinações de operações | Contratos do coletor. |
| code-review | geral | `code-review-patterns` e `plan-conformance-patterns` já resolvidas no modo geral | Sete modos declarados, inclusive BR | Rubrica de revisão e gates. |
| debugger | default | `code-tracing` proposta | `triage`; structured intake quando exigido | O procedimento canônico de diagnóstico referencia a skill. |
| docs-engineer | author | `documentation-writing-patterns` atual | Três modos declarados, inclusive BR; Mermaid conforme artefato | Escrita, curadoria e extração. |
| security-reviewer | default | `security-review-patterns` proposta | Rubricas de domínio conforme escopo | O agent exige checklists, triagem e severidade da skill. |
| arch-advisor | default | Conferir `specialist-hybrid-advisory-implementation-patterns` | Oito modos declarados; design, integração e referências conforme capacidade | A análise depende do escopo e do tipo de parecer. |
| developer | default | `efficient-batch-code-modification`, `plan-conformance-patterns` atuais | `database`; stack e plano quando aplicáveis | Edição governada e migração. |
| test-engineer | default | `test-coverage-governance` proposta. Verificação já resolvida | `test-implementation-backend` ou `test-implementation-frontend` pelo escopo; `runtime-readiness` apenas quando a etapa exige manifesto | Cobertura e implementação por stack. |

## 5. Lotes e tarefas

O diagnóstico E05 precede qualquer mutação que exija evidence Graph-First. Isolar cada lote, conferir as fronteiras dos arquivos antes do primeiro diff e atualizar a matriz de encerramento após os testes.

| Tarefa | Evidência e dependências | target_files dentro de allowed_files | verification_command e critério | Rollback |
| --- | --- | --- | --- | --- |
| T01 Contratos de saída | E01–E03. Depende do mapa completo das etapas e da confirmação das fronteiras existentes de autorização de projeto, snapshot e diretório. | `pipeline-templates.json`, `catalog.yaml`, referências e agents de saída afetados, `graph_policy.py`, consumidores runner/gateway/MCP somente se necessário para transportar contexto autenticado, testes de pipeline, receipt e gateway. | V1, V2 e V4. Fixar tipos, destinos e fase autorizados no despacho. Rejeitar plano ausente, frontmatter inválido, divergência de escopo/trace e escapes por symlink. Para BR, validar arquivos e linhas no snapshot aplicável, cobertura do conjunto esperado, ausência fundamentada e consistência de severidade/veredito. Rodar equivalência de comportamento entre consumidores. | Reverter metadata, transporte e validador juntos. Bloquear incompatibilidade de versão em sessões abertas. |
| T02 Skills obrigatórias | E04. Pode avançar em paralelo com a análise de T01. Depende do inventário de 15 agents e 45 capacidades e de fonte de stack já autorizada para condições. | `catalog.yaml`, `graph_policy.py`, testes de catálogo/pipeline, AgentCards derivados se houver drift. | V1 e V5. Verificar classificação por modo, ordem/deduplicação, identidade e referência obrigatória. Um arquivo indisponível, alias não reconhecido, falta de referência ou caminho fora do escopo bloqueiam despacho. Verificar stack simples e mista, guardrails, e separar o que foi resolvido, despachado e observado. | Reverter metadados e resolução como unidade, preservando bloqueio de ausência. |
| T03 Identidade estrutural | E05. Começa no diagnóstico, antes de mutação dependente de grafo. Depende do inventário de export, índice, AST e query. | `tools/bootstrap/graph_evidence.py`, `tests/bootstrap/test_graph_first.py`, consumo de fatos no helper existente em `graph_policy.py` se o versionamento exigir. O teste duplicado de paridade só pode ser consolidado se a equivalência de assertions permanecer comprovada. | V3 e V5. Investigar os 22 grupos individualmente. Provar estabilidade em deslocamento, alteração de corpo, overloads, renomeação, inclusão, remoção, arestas e comparação cross-repo. Verificar versão, integridade e rejeição de colisões sem solução. Reexecutar o delta real no mesmo escopo, reportando colisões antes/depois e a primeira fronteira de perda. | Retornar ao comparador compatível com os snapshots antigos, sem regravar pins, índices históricos nem evidências. Manter erro fechado para comparação incompatível. |

### Comandos de verificação

Executar via Context Mode com o worktree atualizado e registrar comandos, SHA e resultados.

- V1 — `python -m pytest -n 0 -q tests/governance_audit/test_catalog_modes.py tests/governance_audit/test_pipeline_templates.py tests/governance_audit/test_workflows_parity_and_gates.py`.
- V2 — `python -m pytest -n 0 -q tests/operational_flow/test_stop_hook_receipt_validator.py`.
- V3 — `python -m pytest -n 0 -q tests/bootstrap/test_graph_first.py`. Para execução real usar `python -m tools.bootstrap.graph_evidence collect --project deep-agents-copilot --allow-root "$raizAutorizada" --mode structural_delta --baseline 9bdbe326ac022f313e465746f04149483ad2c06a --comparison-scope release` no projeto provado e corretamente publicado. Se `develop` avançar, confirmar o baseline e registrar a referência escolhida. Para diagnóstico estrutural em escopo fixo, coletar `context_grounding` e `impact_analysis` com `--target-file` para cada fronteira alterada. Distinguir uma inspeção do export da conclusão de um delta.
- V4 — Em `deploy/local-chat-gateway`, `python -m pytest -n 0 -q tests/unit/test_governance_pipeline.py`. Em `tools/headless-governance-runner`, `python -m pytest -n 0 -q tests/routing_unit`. Incluir os testes de integração selecionados pelos quality gates.
- V5 — `python -m tools.governance_sync --check`, `python tools/agentcard_exporter/export_agentcards.py --check`, `git diff --check`, `git diff --exit-code 124504047c4da440206212d5ada32e28513a91c0 -- model-profiles.yaml model-allowlist.yaml`. Conferir agentes, modos, valores de modelo e IDs das etapas. Registrar o resultado dos checks obrigatórios no SHA entregue.

## 6. Identidade e risco estrutural

O CodeGraph 3.17.0 foi examinado no pacote local. A exportação por funções em `src/features/export.ts` projeta nós a partir das relações do índice, sem preservar `qualified_name` e `parent_id` no JSON observado. Na tabela `nodes` já existem exemplos em que `qualified_name` é simples, com `parent_id` e `scope` nulos. A normalização de `graph_sets` projeta `(arquivo, tipo, nome)`; `absent_symbols` e o tratamento de arestas/ciclos também dependem da representação atual. A investigação e a correção devem considerar a cadeia inteira.

| Arquivo do head | Grupos no export | Evidência de origem |
| --- | --- | --- |
| `deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py` | 2, `_bridge_permissao`, `_on_event` | AST de `stream_chat` e `stream_chat_ag_ui` distingue as declarações. No índice os respectivos IDs 608/622 e 610/627 têm nomes qualificados iguais dentro do par. Os pares têm 8 e 19 arestas incidentes. |
| `deploy/local-chat-gateway/tests/integration/test_governance_phase5.py` | 1, `_fake_completion` | Três funções pai distintas. |
| `deploy/local-chat-gateway/tests/unit/test_sdk_session.py` | 13, `AssistantIdleData`, `AssistantMessageData`, `PermissionRequestCustomTool`, `PermissionRequestWrite`, `SubagentCompletedData`, `SubagentStartedData`, `ToolExecutionCompleteData`, `ToolExecutionStartData`, `_Evento`, `_FakeSession`, `TestPermissionRequestShell._consumir`, `_FakeClient.create_session`, `_FakeSession.send` | Classes e funções aninhadas em setups/testes distintos. Os métodos em colisão têm ancestrais léxicos distintos; alguns corpos são iguais, portanto o hash de corpo também colidiria. |
| `tests/governance_audit/test_workflows_parity_and_gates.py` | 1, `test_routing_graph_every_workflow_state_declares_gate` | Mesmo escopo, mesma assinatura e AST idêntica. Duas declarações no módulo e a segunda sombreia a primeira na coleta de pytest. Tratar como duplicação de origem, preservando cobertura. |
| `tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py` | 4, `Idle`, `Session`, `Client.create_session`, `Session.send` | Declarações em testes distintos. `Client.create_session` tem três declarações e duas AST distintas; o ancestral separa as três. |
| `tools/mcp-otel-proxy/src/proxy.js` | 1, `event:line` | Handlers de `rlStdin` e `rlStdout` têm o mesmo nome sintético. Confirmar disponibilidade do receptor na AST/index antes de declarar identidade resolvida. |

Reconstrução isolada do head, sem alteração do snapshot histórico publicado de `64ef469ad2e67881ae2a34f464a17b94117c1b04`. A reconstrução reproduziu a falha real da normalização; a coleta oficial de um novo delta pós-correção é V3 e permanece pendente. Se houver substituição de identidade, registrar a versão em dados derivados, evitar comparação cruzada sem compatibilidade comprovada e, quando autorizada, reconstruir derivação a partir dos commits exatos, com âncora de integridade e proveniência. Preservar snapshots históricos e sua validação compatível. Se a omissão de identidade no parser/export impedir uma correção local defensável, manter falha fechada e registrar a menor correção upstream em escopo separado.

## 7. Critérios de aceite

- CA-01. Plano com conteúdo, caminho, tipo, fase e pertencimento ao despacho válidos. Receipt sem saída ou com destino falso não avança. Contrato de materialização presente em refatoração e nas equivalentes comprovadas.
- CA-02. Ausência fundamentada de BR é aceita. Ausência de evidência, referência inexistente, regra omitida e veredito contraditório bloqueiam. Os três consumidores governados aplicam os mesmos critérios.
- CA-03. Matriz por agent e modo publicada, com 15 agents e 45 capacidades, e evidência testável de skills inválidas, adicionais por stack e guardrails transversais.
- CA-04. Identidade estrutural estável e integridade das arestas sustentadas por testes nativos e fixtures. Colisões remanescentes documentadas e bloqueadas. Delta real reexecutado, com evidência, escopo e versão explicitados.
- CA-05. Suítes determinísticas e checks aplicáveis auditados, modelos e contratos anteriores preservados, e relatório de encerramento com `FIXED`, `ALREADY_FIXED`, `NOT_REPRODUCED` ou `BLOCKED` para cada achado. Reportar separadamente engenharia, validação determinística, evidência estrutural, paridade comportamental e qualificação operacional conforme o anexo.

## 8. Segurança e limites de execução

Caminhos e referências do receipt são dados de entrada. Validar raízes autorizadas, SHA/snapshot registrado, nome e escopo antes de leitura; validar linha existente e cruzar IDs na baseline. Tratar symlink, travessia de diretório, escopo externo, arquivo grande ou binário e metadado conflitante como falhas verificáveis. Preservar rastreabilidade de prova sem registrar conteúdo sensível adicional. Tratar as skills como contexto de execução, sem escalada de ferramentas ou permissões. Para snapshots, mudanças na forma de identificar nós precisam preservar proveniência e ligação de cada aresta com o nó certo, inclusive nas relações entre projetos.

Aprovado pelo usuário em 03/12/2026, com autorização para publicar o PR e verificar os Actions. O preflight determinístico valida a forma. Sem revisão independente registrada por instrução direta do usuário de não invocar router ou subagents neste chat. A aprovação anterior do PR #99 não cobre estas três correções adicionais.

## 9. Encerramento técnico

| Problema | Causa raiz | Entrega e evidência | Status |
| --- | --- | --- | --- |
| Materialização de refatoração | Metadado anterior só nas etapas de outro nome | Sétima etapa de plano coberta; tipo, workflow, trace, fase, projeto, baseline e paths são confrontados com o despacho. Testes de existência, escopo, tipo e fixture nativa de receipt. | FIXED |
| Regras de negócio e referências | Lista sempre não vazia e validação sintática | Dois gates de revisão BR usam resultado estruturado, arquivo e linha do snapshot autorizado, IDs das regras aplicáveis da baseline, veredito e severidade. Fixtures cobrem ausência com evidência, omissão, linha inválida e escopo externo. | FIXED |
| Outros resultados | Transporte de recibos não fornece autoridade uniforme sobre resultado de teste, rollback, operação externa ou artefato de extração BR em todos os clientes | Guardas Graph-First e de migração existentes preservadas. Escopo independente desses contratos exige resultado verificável e vínculo com a operação de origem. | BLOCKED |
| Skills faltantes e autoridade de seleção | Dependências de base misturadas à biblioteca e ausência de comprovação por stack | Bases comprovadas de security-reviewer, plan-critic, debugger e test-engineer; guarda de identidade e referências; backend/frontend sob extensão declarada dos alvos. | FIXED |
| Homônimos em escopos distintos | Hierarquia léxica ausente no índice/export, projeção perde distinção | Identidade léxica Python vinculada à mesma fonte de snapshot, IDs internos apenas para mapear arestas. Deslocamento e mudança de corpo preservam identidade, overload utiliza assinatura. | FIXED |
| Delta real ponta a ponta | Uma duplicação real no mesmo escopo e um callback JS sintético sem receptor no índice | Reexecução da função de delta no baseline de develop e head-base do PR. 20 grupos desambiguados; 2 grupos residuais exercitam fail-closed. Nenhum nó, relação ou snapshot foi descartado. | BLOCKED |

### Matriz de skills resolvidas

A coluna de base lista as transversais aplicáveis e as obrigatórias do agent. A específica lista os complementos após deduplicação. No test-engineer, `test-implementation-backend` e `test-implementation-frontend` entram conforme os alvos de stack associados à etapa. A resolução não demonstra carregamento ou aplicação pela IDE.

| Agent | Modo | Base/transversais | Específicas |
| --- | --- | --- | --- |
| agent-router | default | context-mode, agent-contracts, handoff-governance | — |
| agent-root | default | agent-contracts, handoff-governance | — |
| deep-search | default | context-mode, terminal-governance, agent-contracts, handoff-governance, tavily, confidence-fallback-policy | — |
| agent-auditor | default | agent-contracts, context-mode, handoff-governance, governance-audit-patterns | — |
| agent-auditor | repo_hygiene | agent-contracts, context-mode, handoff-governance, governance-audit-patterns | repository-hygiene-patterns |
| governance-maintainer | default | context-mode, agent-contracts, handoff-governance | — |
| governance-maintainer | create | context-mode, agent-contracts, handoff-governance | governance-factory-patterns |
| governance-maintainer | binding | context-mode, agent-contracts, handoff-governance | project-scanner |
| pr-gatekeeper | default | verification-before-completion, git-governance, agent-contracts, terminal-governance | — |
| pr-gatekeeper | jira_write | verification-before-completion, git-governance, agent-contracts, terminal-governance | jira-mcp, jira-writing-patterns |
| plan-critic | default | verification-before-completion, context-mode, agent-contracts, handoff-governance, plan-conformance-patterns | — |
| codegraph-engine | context_grounding | context-mode, terminal-governance, agent-contracts, handoff-governance, codegraph-optave-usage | — |
| codegraph-engine | impact_analysis | context-mode, terminal-governance, agent-contracts, handoff-governance, codegraph-optave-usage | — |
| codegraph-engine | call_chain | context-mode, terminal-governance, agent-contracts, handoff-governance, codegraph-optave-usage | — |
| codegraph-engine | dataflow | context-mode, terminal-governance, agent-contracts, handoff-governance, codegraph-optave-usage | — |
| codegraph-engine | architecture_analysis | context-mode, terminal-governance, agent-contracts, handoff-governance, codegraph-optave-usage | — |
| codegraph-engine | cross_repo | context-mode, terminal-governance, agent-contracts, handoff-governance, codegraph-optave-usage | — |
| codegraph-engine | structural_delta | context-mode, terminal-governance, agent-contracts, handoff-governance, codegraph-optave-usage | — |
| codegraph-engine | migration_validation | context-mode, terminal-governance, agent-contracts, handoff-governance, codegraph-optave-usage | — |
| codegraph-engine | index_health | context-mode, terminal-governance, agent-contracts, handoff-governance, codegraph-optave-usage | — |
| code-review | geral | agent-contracts, terminal-governance, context-mode | code-review-patterns, plan-conformance-patterns |
| code-review | business_rules:validate | agent-contracts, terminal-governance, context-mode | business-rules-governance |
| code-review | somente_estilo | agent-contracts, terminal-governance, context-mode | code-review-patterns |
| code-review | performance | agent-contracts, terminal-governance, context-mode | performance-engineering-patterns, code-review-patterns |
| code-review | compliance | agent-contracts, terminal-governance, context-mode | compliance-governance-patterns, code-review-patterns |
| code-review | devops | agent-contracts, terminal-governance, context-mode | devops-agent-patterns, code-review-patterns |
| code-review | adr | agent-contracts, terminal-governance, context-mode | code-review-patterns |
| debugger | default | terminal-governance, agent-contracts, context-mode, code-tracing | — |
| debugger | triage | terminal-governance, agent-contracts, context-mode, code-tracing | structured-intake-patterns |
| docs-engineer | author | agent-contracts, verification-before-completion, documentation-writing-patterns | — |
| docs-engineer | curate | agent-contracts, verification-before-completion, documentation-writing-patterns | — |
| docs-engineer | business_rules:extract | agent-contracts, verification-before-completion, documentation-writing-patterns | business-rules-governance |
| security-reviewer | default | agent-contracts, handoff-governance, terminal-governance, context-mode, security-review-patterns | — |
| arch-advisor | default | agent-contracts, context-mode | — |
| arch-advisor | business_rules:analyze | agent-contracts, context-mode | business-rules-governance |
| arch-advisor | requirements | agent-contracts, context-mode | requirements-engineering-patterns, structured-intake-patterns |
| arch-advisor | refactoring_planning | agent-contracts, context-mode | refactoring-planning-patterns, design-pattern-selection-patterns |
| arch-advisor | test_strategy | agent-contracts, context-mode | test-coverage-governance |
| arch-advisor | ddd | agent-contracts, context-mode | refactoring-planning-patterns |
| arch-advisor | solution | agent-contracts, context-mode | task-decomposition-patterns, design-pattern-selection-patterns |
| arch-advisor | feature_planning | agent-contracts, context-mode | task-decomposition-patterns |
| arch-advisor | prompt_synthesis | agent-contracts, context-mode | prompt-engineering-patterns |
| developer | default | verification-before-completion, agent-contracts, context-mode, efficient-batch-code-modification, plan-conformance-patterns | — |
| developer | database | verification-before-completion, agent-contracts, context-mode, efficient-batch-code-modification, plan-conformance-patterns | specialist-hybrid-advisory-implementation-patterns |
| test-engineer | default | verification-before-completion, agent-contracts, context-mode, test-coverage-governance | — |

A seleção de runtime-readiness segue declarada no workflow quando há manifesto aplicável. As skills de stack são condicionadas aos alvos conhecidos no despacho. Projetos sem identificação confiável de alvo ou clientes sem visibilidade de carregamento permanecem com esses atributos indisponíveis.

Status antes da validação de integração: `engineering_implementation: PARTIALLY_COMPLETED`, `deterministic_validation: PARTIAL`, `structural_evidence: BLOCKED`, `behavioral_parity: NOT_RUN`, `operational_qualification: PENDING_USER_VALIDATION`.
