# Evidências de governança documental

Relatório consolidado F01–F23 do [plano macro](../plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md). A revisão do PR #108 partiu de `9f553b93bcd9255e6187af29a4f68bba41d5b156`. As seções por rodada preservam o estado observado na data da revisão. A seção de encerramento reúne o estado atual e os SHAs que sustentam cada conclusão.

| Finding | Evidência inicial | Correção | Teste de regressão e evidência | Status |
|---|---|---|---|---|
| F01 | Remover ambos os marcadores antes desativava a projeção. | Região obrigatória, com erro antes da escrita quando os limites são ambíguos. | Casos de remoção, inversão, duplicação, ID alterado e drift. Testes preservam bytes externos e comparam projeções repetidas. | Implementado no escopo. |
| F02 | Repo Map misturava valores gerados e antigos, além de árvores manuais. | Inventário gerado e mapa orientado por responsabilidades. | Check, dry-run, dois applies idempotentes e regressão contra contagens antigas. | Implementado no escopo. |
| F03 | README e índices continham metadados e autoria desatualizados. | Fonte canônica para papéis, modos, escopo e R-064. | Regressão de CLI, autoria e estado `REVIEW_PENDING`. A avaliação de mercado fica identificada como histórica. | Saneamento parcial. |
| F04 | Relatório retornava somente candidatos. | Gate binário para violações mecânicas e coleta comparável de novos, agravados e resolvidos. | Teste de saída e severidade, cobertura `PARTIAL` e proteção sem tolerância no comando de CI. | Gate ativo no workflow; validação remota e escopo ampliado pendentes. |
| F05 | Detector cobria links Markdown simples. | Detecção adicional de referências de arquivo, destinos fora do checkout, links por referência, âncoras e entidades. | Fora de escopo e caminho do ambiente podem ser confirmados; suspeitas de âncora e referência textual continuam candidatas. | Parcial. |
| F06 | Vigência afetava somente a seleção básica de documentos. | Verificação de `source_of_truth`, com política de arquivos rastreados e proibição de fontes históricas explícitas. | Testes de bypass por metadata, arquivo e template; consulta histórica permanece possível. Ver [consumidores e limites](hosts-e-enforcement.md). | Parcial por host. |
| F07 | Catálogo e skill necessários estão fora da allowlist aprovada do plano macro. | Proposta territorial mínima registrada no Lote 9. | Entrega atômica e testes de paridade dependem de aprovação da extensão. | Pendente. |
| F08 | Lote 2 estava `COMPLETED` sem conformidade pós-execução registrada. | Estado corrigido para `REVIEW_PENDING`, com decisão humana preservada. | Regressão exige evidência de revisão para plano concluído desta missão. | Corrigido no Lote 2; revisão de outros lotes ainda em aberto. |

## Rodada sobre `ede4358`

| Finding | Evidência inicial | Correção e regressão | Estado |
|---|---|---|---|
| F09 | A confirmação de links dependia da vigência declarada. | As verificações objetivas de ambiente, escapes, destinos inseguros e âncoras de linha permanecem aplicáveis. Testes exercitam o exit code após mudança para draft, historical, deprecated e superseded, e após movimentação para archive, examples, templates e fixtures. Consultas históricas e exemplos em código continuam válidos. | Implementado no recorte. |
| F10 | A ausência da substring R-033 desarmava a confirmação de qualquer finding. | A fonte versionada e a declaração única de R-033 são verificadas separadamente. Ausência, mera menção e duplicação bloqueiam o gate sem ocultar a evidência das demais violações. | Implementado no recorte. |
| F11 | Links e entidades verificáveis permaneciam candidatos, inclusive metadados legados rastreados. | Índices canônicos promovem defeitos comprovados de links, destinos locais, âncoras simples e entidades físicas. Foram testados os dois formatos de modo e schemas semanticamente inválidos. O reprocessamento confirmou um modo antigo no guia e cinco arquivos legados, todos corrigidos. Candidatos textuais ambíguos continuam UNKNOWN. | Zero bloqueantes no recorte; cobertura ampliada segue PARTIAL. |
| F12 | Campo malformado ou sucessor inválido podia ser ignorado. | O scanner valida lista, entradas, caminhos, sucessores e destinos históricos quando declarados como fontes. Os testes verificam tipos errados, valores nulos, caminhos ausentes e preservação de consultas históricas. | Governance Sync verificado; efeito em outros consumidores não demonstrado. |
| F13 | A comparação tinha cobertura apenas sintética para piora e renomeação. | Teste de integração gera relatórios reais, renomeia via Git, resolve um achado, cria outro e eleva severidade. A comparação permanece informativa e é recusada pelo modo gate. | Implementado. |
| F14 | A integração atômica exige dois caminhos fora da allowlist aprovada. | A extensão literal foi submetida no plano macro e no Lote 9. O preflight do rascunho passou; a allowlist aprovada e os arquivos do Auditor foram preservados. | A extensão foi aprovada e a integração foi executada. O Lote 9 recebeu conformidade pós-execução PASS_WITH_WARNINGS. |

A suíte direcionada passou com 135 testes. O `--check` e o `--dry-run` ficaram sem drift, dois `--apply` foram idempotentes e `--report` preservou o checkout e o staging observados. Antes do saneamento foram confirmados seis bloqueios no recorte. A coleta posterior retornou zero confirmados e 66 candidatos em 301 documentos, com cobertura `PARTIAL`. Os cinco metadados legados foram retirados do índice e os bytes locais foram preservados no checkout isolado. Os critérios integrais seguem separados do resultado desse gate.

## Revisão de fechamento sobre `eeacd52`

| Finding | Evidência inicial | Correção e regressão | Estado |
|---|---|---|---|
| F15 | A primeira ocorrência por ID prevalecia mesmo quando faltava evidência confirmatória. | Consolidação determinística por confirmação, severidade, completude da evidência e desempate canônico. Testes cobrem ordens opostas, múltiplas evidências e exit code. | Implementado. |
| F16 | Palavras e ignore eram suficientes para suprimir a confirmação. | Exceção para overlay exige declaração normativa, template adjacente versionado e ignore comprovado. Exemplos em blocos de código permanecem ilustrativos. | Implementado no recorte. |
| F17 | O snapshot usava os IDs, sem todos os dados do finding e fontes. | A coleta inclui hashes dos insumos efetivamente lidos e os achados ordenados completos. Testes alteram catálogos, metadados, regras de ignore, schemas, definições e severidade preservando o ID. | Implementado. |
| F18 | A ausência de catálogo, grafo ou índice podia simplesmente retirar a categoria da verificação. | Fontes obrigatórias, estrutura e definições físicas são verificadas em leitura. Descoberta indisponível produz evidência de cobertura parcial e bloqueia o gate. | Implementado no recorte de agentes, modos, workflows e skills. |

A integração do Auditor continua aguardando o aditivo territorial. A triagem abaixo identifica divergências cujo saneamento requer alterar fontes normativas, prompts ou skills fora das allowlists atuais. O registro não encerra a conformidade dos lotes ou comprova uso da classificação por outros hosts.

## Execução do Lote 9 e aditivo territorial consolidado

A integração do modo repo_hygiene foi autorizada no macro e no Lote 9. O Auditor usa o relatório governado sem alterar Governance Sync ou Evidence Gate. O Tier 1 valida a coleta em memória e conserva seu snapshot. O Tier 2 se limita ao residual semântico. A comprovação desta mudança cobre o contrato declarativo e a execução do produtor e validador, sem simular a execução de um agente no IDE.

Da linha de base de 66 candidatos, dois foram corrigidos em documentação de arquitetura: as referências a roteadores de stack no blueprint e no guia de evals. O scanner ainda emite 64 candidatos UNKNOWN porque o recorte e o estado do produtor são conservados. As decisões de triagem abaixo são distintas do status bruto.

- Dois candidatos DISMISSED na hipótese de violação: overlay local com template versionado e exceção R-043 comprovada e placeholder de agente na tabela de exemplo.
- 4 referências de registros históricos preservadas. Os IDs de 5 cenários de eval continuam contextualizados como exemplos, sem promoção a defeito de roteamento em runtime.
- 8 destinos relativos literalmente inexistentes foram confirmados em leitura. A prova reproduzível é a resolução a partir da pasta de origem e a existência do destino canônico indicado no aditivo, sob R-033. Naquela rodada, a correção estava fora da allowlist. A coleta bruta mantém esses itens como candidatos por política de cobertura.
- Os demais candidatos permanecem UNKNOWN até contextualizar aplicabilidade, contraprova e handoff. A ausência no índice não prova que um exemplo ou alias seja uma violação operacional.

### Aditivo consolidado aprovado (linha de base)

A tabela delimita caminhos exatos. Cada linha remete à evidência individual da triagem abaixo. A mudança proposta é documental, com possível efeito nos handoffs dos fluxos vigentes. Conferir referência e role com o catálogo e o grafo, testar paridade onde o texto for gerado e reverter apenas os hunks do arquivo aprovado. Este registro preserva a proposta original. A autorização posterior e os caminhos aprovados constam no plano de encerramento.

| Arquivo e evidência | Impacto e justificativa do ajuste |
|---|---|
| [.github/agents/agent-router.agent.md](../../.github/agents/agent-router.agent.md#L92), linhas 92 | Leitura de regras de origem deve referir docs-engineer modo business_rules:extract; análise de consistência usa arch-advisor modo business_rules:analyze. |
| [.github/agents/codegraph-engine.agent.md](../../.github/agents/codegraph-engine.agent.md#L241), linhas 241 | Análise semântica fora do grafo é arch-advisor modo business_rules:analyze; extração documental é outro handoff. |
| [.github/agents/docs-engineer.agent.md](../../.github/agents/docs-engineer.agent.md#L141), linhas 141 | Gatilho de extração usa o próprio modo business_rules:extract. |
| [.github/agents/workflows/invariantes-e-protocolos.md](../../.github/agents/workflows/invariantes-e-protocolos.md#L417), linhas 417, 632, 635 | Comparação pós-implementação exige code-review modo business_rules:validate. Atualizar também papéis legados na matriz de pós-execução, preservando sua precedência. |
| [.github/agents/workflows/workflow-framework-migration.md](../../.github/agents/workflows/workflow-framework-migration.md#L68), linhas 68 | O mapeamento reverso da Dimensão 2 é extração no docs-engineer modo business_rules:extract. |
| [.github/agents/workflows/workflow-refactoring.md](../../.github/agents/workflows/workflow-refactoring.md#L86), linhas 86 | A comparação do Estado 5 com regras do Estado 1 é code-review modo business_rules:validate; preservar o handoff de extração no Estado 1. |
| [.github/prompts/eval-workflows.prompt.md](../../.github/prompts/eval-workflows.prompt.md#L34), linhas 34 | Reconciliar code-reviewer com catálogo ou grafo; confirmar se é menção operacional. Reconciliar security-auditor com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/prompts/plan-lessons-harvester.prompt.md](../../.github/prompts/plan-lessons-harvester.prompt.md#L61), linhas 61 | Reconciliar python-router com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/angular-frontend-patterns/references/implementacao.md](../../.github/skills/angular-frontend-patterns/references/implementacao.md#L63), linhas 63, 64 | Reconciliar angular-developer com catálogo ou grafo; confirmar se é menção operacional. Reconciliar angular-test-engineer com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/angular-frontend-patterns/references/performance.md](../../.github/skills/angular-frontend-patterns/references/performance.md#L7), linhas 7 | Reconciliar angular-engineer com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/business-rules-governance/SKILL.md](../../.github/skills/business-rules-governance/SKILL.md#L25), linhas 25 | A aplicabilidade de extração é docs-engineer modo business_rules:extract; a análise de consistência é arch-advisor modo business_rules:analyze. |
| [.github/skills/business-rules-governance/references/modo-business-rules.md](../../.github/skills/business-rules-governance/references/modo-business-rules.md#L68), linhas 68 | Corrigir destino ausente para .github/skills/structured-intake-patterns/SKILL.md; validar link a partir do Markdown de origem. |
| [.github/skills/code-tracing/references/modo-triage.md](../../.github/skills/code-tracing/references/modo-triage.md#L25), linhas 25, 29, 109 | Corrigir destino ausente para .github/skills/code-tracing/references/diagnostic-workflow.md; validar link a partir do Markdown de origem. Corrigir destino ausente para .github/skills/structured-intake-patterns/SKILL.md; validar link a partir do Markdown de origem. Corrigir destino ausente para .github/skills/terminal-governance/SKILL.md; validar link a partir do Markdown de origem. |
| [.github/skills/context-mode/references/compactacao.md](../../.github/skills/context-mode/references/compactacao.md#L93), linhas 93, 94 | Reconciliar context-mode com catálogo ou grafo; confirmar se é menção operacional. Reconciliar context-builder com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/governance-factory-patterns/references/workflow-invariants.md](../../.github/skills/governance-factory-patterns/references/workflow-invariants.md#L17), linhas 17, 28, 50 | Reconciliar python-test-engineer com catálogo ou grafo; confirmar se é menção operacional. Reconciliar python-arch-advisor com catálogo ou grafo; confirmar se é menção operacional. Reconciliar WORKFLOW-REQUIREMENTS-TO-CODE com catálogo ou grafo; confirmar se é menção operacional. Reconciliar python-router com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/handoff-governance/SKILL.md](../../.github/skills/handoff-governance/SKILL.md#L258), linhas 258 | Reconciliar spring-boot-engineer com catálogo ou grafo; confirmar se é menção operacional. Reconciliar spring-reactive-engineer com catálogo ou grafo; confirmar se é menção operacional. Reconciliar angular-engineer com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/jira-mcp/SKILL.md](../../.github/skills/jira-mcp/SKILL.md#L77), linhas 77 | A lista de leitores deve referir docs-engineer modo business_rules:extract, mantendo o contrato de escrita do Jira. |
| [.github/skills/plan-conformance-patterns/SKILL.md](../../.github/skills/plan-conformance-patterns/SKILL.md#L134), linhas 134, 137 | Reconciliar qa-automation com catálogo ou grafo; confirmar se é menção operacional. Reconciliar java-developer com catálogo ou grafo; confirmar se é menção operacional. Reconciliar java-test-engineer com catálogo ou grafo; confirmar se é menção operacional. Reconciliar python-test-engineer com catálogo ou grafo; confirmar se é menção operacional. Reconciliar python-developer com catálogo ou grafo; confirmar se é menção operacional. Reconciliar react-developer com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md](../../.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md#L11), linhas 11 | Reconciliar python-router com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/project-scanner/references/modo-binding.md](../../.github/skills/project-scanner/references/modo-binding.md#L11), linhas 11 | Corrigir destino ausente para .github/skills/governance-factory-patterns/references/adapters-locais.md; validar link a partir do Markdown de origem. |
| [.github/skills/react-frontend-patterns/references/implementacao.md](../../.github/skills/react-frontend-patterns/references/implementacao.md#L36), linhas 36 | Reconciliar react-test-engineer com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/refactoring-planning-patterns/SKILL.md](../../.github/skills/refactoring-planning-patterns/SKILL.md#L145), linhas 145 | Reconciliar angular-engineer com catálogo ou grafo; confirmar se é menção operacional. Reconciliar spring-boot-engineer com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/refactoring-planning-patterns/references/modo-ddd.md](../../.github/skills/refactoring-planning-patterns/references/modo-ddd.md#L11), linhas 11 | Corrigir destino ausente para .github/skills/refactoring-planning-patterns/references/bounded-contexts.md; validar link a partir do Markdown de origem. |
| [.github/skills/requirements-engineering-patterns/references/modo-requirements.md](../../.github/skills/requirements-engineering-patterns/references/modo-requirements.md#L22), linhas 22 | O limite de extração reversa referencia docs-engineer modo business_rules:extract. |
| [.github/skills/specialist-hybrid-advisory-implementation-patterns/references/modo-database.md](../../.github/skills/specialist-hybrid-advisory-implementation-patterns/references/modo-database.md#L21), linhas 21 | Corrigir destino ausente para .github/skills/terminal-governance/SKILL.md; validar link a partir do Markdown de origem. |
| [.github/skills/spring-boot-backend-patterns/references/implementacao.md](../../.github/skills/spring-boot-backend-patterns/references/implementacao.md#L20), linhas 20 | Reconciliar spring-reactive-engineer com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/spring-boot-backend-patterns/references/performance.md](../../.github/skills/spring-boot-backend-patterns/references/performance.md#L7), linhas 7 | Reconciliar spring-boot-engineer com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/spring-reactive-webflux-patterns/references/implementacao.md](../../.github/skills/spring-reactive-webflux-patterns/references/implementacao.md#L26), linhas 26, 78 | Reconciliar spring-boot com catálogo ou grafo; confirmar se é menção operacional. Reconciliar spring-reactive-engineer com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/spring-reactive-webflux-patterns/references/performance.md](../../.github/skills/spring-reactive-webflux-patterns/references/performance.md#L7), linhas 7 | Reconciliar spring-reactive-engineer com catálogo ou grafo; confirmar se é menção operacional. |
| [.github/skills/task-decomposition-patterns/references/modo-solution.md](../../.github/skills/task-decomposition-patterns/references/modo-solution.md#L67), linhas 67 | Corrigir destino ausente para .github/skills/specialist-hybrid-advisory-implementation-patterns/references/shared-architecture-rubric.md; validar link a partir do Markdown de origem. |
| [CLAUDE.md](../../CLAUDE.md#L68), linhas 68, 84 | A regra R-050 usa um identificador abreviado fora do grafo; R-065 aponta para a âncora truncada. Comparar com a definição vigente antes de editar a fonte normativa. |
| [docs/ai-copilot/mapeamento-regras-owasp-agentic-top10.md](../../docs/ai-copilot/mapeamento-regras-owasp-agentic-top10.md#L39), linhas 39 | Reconciliar WORKFLOW-FEATURE com catálogo ou grafo; confirmar se é menção operacional. |

Candidatos em documentos já autorizados que ainda exigem contexto: 0. Permanecem na matriz com evidência.

### Evidência de consumidores nesta rodada

A busca `git grep -l -E 'document_lifecycle|source_of_truth' -- tools apps deploy .github/agents` localizou a implementação de classificação no Governance Sync. Não foram identificadas chamadas nas aplicações, no Runner, no Gateway ou no router. O Agent Auditor passa a consumir a saída do Sync para governança interna, conforme seu contrato documental. Isso comprova a disponibilidade do produtor e do validador no checkout, mas não homologa a execução do agente em todos os hosts. As limitações permanecem na [matriz por host](hosts-e-enforcement.md).

No Lote 9, os 200 testes direcionados passaram, com um ignorado. O `--check`, `--dry-run`, dois `--apply` idempotentes e o `--report` preservaram o patch observado. O gate passou com zero violações bloqueantes no recorte atual. O produtor retornou `PARTIAL`, zero erros de descoberta e 64 candidatos. O aditivo de triagem não amplia a allowlist aprovada. Sem os pareceres formais aplicáveis, o encerramento macro e a política de segurança seguem pendentes.

### Conformidade pós-execução do Lote 9

O `@code-review` emitiu `PASS_WITH_WARNINGS` em 2026-12-04 para o diff `3d334d647e3ad0060727bd92abae30561f476abc..981b6ab5c61a72523cc4048ac7488f77e8d4587b`. N1 confirmou a allowlist dos quatro arquivos do lote, N2 confirmou as duas tarefas e os testes e N3 validou a evidência com snapshot `745b0719d5942afb381fd3ec8b8f9369bc18ffc0a3cb52090fe2634384c72339`. Os dois casos novos reexecutados pelo revisor passaram. O plano está `COMPLETED` com ressalva de cobertura comportamental no IDE e em projetos externos, sem encerrar os critérios macro pendentes.

## Estado após o aditivo residual sobre `ef450ef`

A autorização territorial e o preflight estão no [plano de encerramento](../plans/implementation/20261204-111146-governance-maintenance-documentation-governance-encerramento-pr108.md). As linhas da matriz histórica abaixo correspondem ao snapshot anterior à correção.

| Finding | Correção e evidência atual | Estado |
|---|---|---|
| F19 | A instrução geral do Auditor e o modo `repo_hygiene` permitem sensores comprovadamente read-only no checkout isolado. Verificações com efeitos exigem receipt do executor no mesmo snapshot. O teste de paridade preserva a lista de ferramentas. | Contrato atualizado; parecer pós-execução pendente. |
| F20 | Agente, catálogo e skill preservam maturidade por categoria, documentação, licença, versionamento, segredos, lockfile e CI/CD. O Tier 2 pode descobrir defeitos fora da cobertura com evidência e contraprova; conserva IDs e evidências do Tier 1. | Contrato atualizado; comportamento por host não homologado. |
| F21 | A fonte `revisores-r064` usa `developer` para implementação e `test-engineer` para estratégia de testes. O Governance Sync regenerou as projeções autorizadas. | Três referências obsoletas resolvidas. |
| F22 | O Routing Graph e as projeções separam extração, análise e validação. O workflow de migração registra contextos e evidências dual-stack. A refatoração preserva os agentes permitidos nas transições legadas do Headless SDK. O pipeline operacional e as projeções registram os modos de extração e validação vigentes. O planejador decide o escopo da reversão e o executor responsável reverte cada nó. | Gates e condições de paridade preservados. |
| Aditivo | Os 32 arquivos autorizados foram tratados e os oito links resolvem para destinos versionados. Extração permanece no docs-engineer, análise no arch-advisor e validação no code-review. | Executado no escopo autorizado. |

O aditivo anterior reduziu 64 candidatos a 14. O relatório residual registra 11 UNKNOWN e zero CONFIRMED, sem falhas de descoberta. A comparação por `finding_id` com `ef450ef` removeu apenas `java-developer`, `java-test-engineer` e `qa-automation`, todos derivados de `revisores-r064`. Os onze IDs e hashes de evidência remanescentes coincidem com o baseline. A tabela registra as decisões e contraprovas desses candidatos.

Verificação reproduzível a partir da raiz: `python -m tools.governance_sync` com `--check`, `--dry-run`, `--report` e `--gate`. O primeiro `--apply` atualizou três projeções em `.github/agents/workflows/` (`invariantes-e-protocolos.md`, `workflow-framework-migration.md` e `workflow-refactoring.md`). A segunda execução não produziu alterações. O gate retornou 0, com cobertura `PARTIAL`. A suíte local de governança, roteamento, workflows e linhagem passou em 481 testes. Os dois testes focados no contrato do Auditor e nos papéis de R-064 também passaram. A consulta de linhagem em modo estrito validou 14 planos sem erros.

O CI do Runner em `4d69ff2` identificou cinco regressões no fallback e na transição legada de refatoração. A correção preservou os agentes permitidos nessas transições e manteve as capacidades vigentes no pipeline. As regressões são reproduzíveis com `python -m pytest tests/routing_unit/test_TC05_state_machine_valid_transitions.py tests/routing_unit/test_workflow_fallback.py tests/routing_unit/test_workflow_spec_gatilhos.py` a partir de `tools/headless-governance-runner` com o pacote instalado.

| Evidência | Candidato | Decisão |
|---|---|---|
| [README.md:7](../../.github/instructions/README.md#L7) | .github/projects.local.yaml | Overlay local respaldado por R-043, ignore versionado e template. |
| [smells-catalog-detailed.md:367](../../.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md#L367) | nome-do-agent | Placeholder ilustrativo na tabela do smell. |
| [CHECKPOINT_RUNNER_HEADLESS_COPILOT_SDK.md:100](../../docs/architecture/CHECKPOINT_RUNNER_HEADLESS_COPILOT_SDK.md#L100) | python-developer | Registro anterior do desenvolvimento do Runner. Preservado sem convertê-lo em instrução vigente. |
| [CHECKPOINT_RUNNER_HEADLESS_COPILOT_SDK.md:100](../../docs/architecture/CHECKPOINT_RUNNER_HEADLESS_COPILOT_SDK.md#L100) | python-router | Registro anterior do desenvolvimento do Runner. Preservado sem convertê-lo em instrução vigente. |
| [PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md:154](../../docs/architecture/PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md#L154) | python-developer | Registro anterior do desenvolvimento do Runner. Preservado sem convertê-lo em instrução vigente. |
| [PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md:154](../../docs/architecture/PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md#L154) | python-router | Registro anterior do desenvolvimento do Runner. Preservado sem convertê-lo em instrução vigente. |
| [synth-routing-eval-copilot-sdk-guide.md:489](../../docs/guides/synth-routing-eval-copilot-sdk-guide.md#L489) | WORKFLOW-CODE-REVIEW | ID da tabela de avaliação sintética. A ausência no grafo de produção não demonstra falha operacional. |
| [synth-routing-eval-copilot-sdk-guide.md:490](../../docs/guides/synth-routing-eval-copilot-sdk-guide.md#L490) | WORKFLOW-TESTING | ID da tabela de avaliação sintética. A ausência no grafo de produção não demonstra falha operacional. |
| [synth-routing-eval-copilot-sdk-guide.md:491](../../docs/guides/synth-routing-eval-copilot-sdk-guide.md#L491) | WORKFLOW-SECURITY-AUDIT | ID da tabela de avaliação sintética. A ausência no grafo de produção não demonstra falha operacional. |
| [synth-routing-eval-copilot-sdk-guide.md:492](../../docs/guides/synth-routing-eval-copilot-sdk-guide.md#L492) | WORKFLOW-GOVERNANCE-EVOLUTION | ID da tabela de avaliação sintética. A ausência no grafo de produção não demonstra falha operacional. |
| [synth-routing-eval-copilot-sdk-guide.md:494](../../docs/guides/synth-routing-eval-copilot-sdk-guide.md#L494) | WORKFLOW-DIRECT-EXECUTION | ID da tabela de avaliação sintética. A ausência no grafo de produção não demonstra falha operacional. |

### Evidências do fechamento por SHA

| Finding | Baseline da rodada | Evidência versionada | Escopo |
|---|---|---|---|
| F01–F08 | `9f553b9` | [`ede4358`](https://github.com/jezreel8858/deep-agents-copilot/commit/ede4358156529aa455cb4d012f15c3f30a5b2594) | Implementação incremental e primeiro registro de revisão. F07 foi resolvido pela autorização e integração do Lote 9. |
| F09–F14 | `ede4358` | [`0ecb772`](https://github.com/jezreel8858/deep-agents-copilot/commit/0ecb772e3f695a2fe44bc550501bb0515a9bfdf6) | Correções de classificação, referências e contrato do gate. F14 foi executado no Lote 9. |
| F15–F18 | `eeacd52` | [`3d334d6`](https://github.com/jezreel8858/deep-agents-copilot/commit/3d334d647e3ad0060727bd92abae30561f476abc) | Deduplicação, evidências contextuais, snapshot e descoberta obrigatória. |
| F07 e F14 | `3d334d6` | [`981b6ab`](https://github.com/jezreel8858/deep-agents-copilot/commit/981b6ab5c61a72523cc4048ac7488f77e8d4587b) | Integração atômica de repo_hygiene. O parecer do Lote 9 foi registrado em `0d89226`. |
| F19–F20 | `0d89226` | [`ef450ef`](https://github.com/jezreel8858/deep-agents-copilot/commit/ef450ef80611d1ec3731330a1abdc5eaaf427d1b) | Aditivo de 32 caminhos, oito links corrigidos, contratos de sensores e receipts e preservação do Tier 2. |
| F19, F21–F22 | `ef450ef` | [`70d56d4`](https://github.com/jezreel8858/deep-agents-copilot/commit/70d56d43316a3f24c74b4d7967615f92a109d772) | Correções residuais e compatibilidade do Runner após o feedback do CI sobre `4d69ff2`. |

O SHA técnico `70d56d43316a3f24c74b4d7967615f92a109d772` passou nos 15 checks remotos, incluindo Windows e Linux. Passaram 188 testes locais de governança, paridade e Auditor e 44 do Runner. O Governance Sync retornou zero drift, zero bloqueantes e snapshot `c8120c03c56789828cbbea74015303badc9309ae891069749babf0455fea03bd`, com 11 UNKNOWN preservados e zero CONFIRMED. A linhagem estrita validou 14 planos sem erros. [CI de roteamento](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47359288069) · [CI de subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47359288084).

### Pareceres complementares anteriores a F23

Em 2026-12-04, o `@agent-auditor` (instância independente `/root/post_exec_auditor`) revisou `70d56d43316a3f24c74b4d7967615f92a109d772` sob R-064. O primeiro commit do PR agregou 22 alvos operacionais no diff `1513041..9f553b9`. O auditor confrontou hunks e recibos com os alvos literais de cada lote e verificou que a união das allowlists cobre os 22 alvos. Os pareceres existentes dos Lotes 1 e 9 permanecem vinculados às respectivas revisões.

| Plano | Parecer | Evidência ou lacuna |
|---|---|---|
| Lote 2 | `PENDENTE` | N1 compatível com o alvo literal e os recibos. N2 ficou sem comprovação integral: os recibos de `verify-lote-2.py` cobrem escopo, entidades e paridade dos workflows, mas as matrizes de L2-CA-01 e L2-CA-03 por referência, modo, ordem, handoff, gate e host não foram localizadas. N3 tem evidência estrutural e CI; o parecer continua pendente. |
| Lote 3 | `PASS` | N1 confirmou `tests/README.md` como único alvo. N2 comprovou a coleta reproduzível no checkout e a preservação do comando de execução. N3 confirmou a aderência ao plano e às verificações no SHA revisado. |
| Lote 4 | `FAIL` | N1 territorial e verificações de N3 foram conferidos. N2 falhou em L04-02: o baseline tem snapshot, contagens e cobertura, mas faltou um registro contemporâneo por finding com severidade, dono, prazo e lote. |
| Lote 5 | `PASS_WITH_WARNINGS` | N1 confirmou o escopo. N2 comprovou classificação, descoberta e controles no consumidor homologado. N3 registrou a falta de homologação da recuperação nos demais consumidores e o aceite explícito do solicitante para esse limite. |
| Lote 6 | `FAIL` | N1 territorial e verificações de N3 foram conferidos. N2 falhou em L06-01: `_repo_inventory` gera o inventário do Repo Map, mas a projeção não inclui o inventário de entrypoints exigido. |
| Lote 7 | `PASS` | N1 confirmou as 12 retiradas autorizadas. N2 comprovou sete em `9f553b9` e cinco em `0ecb772`, com evidência no índice, recibos de preservação dos bytes e diagnóstico de regeneração ou ausência de consumidores. N3 confirmou a aderência à disposição aprovada. |
| Lote 8 | `FAIL` | N1 territorial e verificações de N3 foram conferidos. N2 falhou em L08-01: portal, catálogos e matriz de cobertura foram entregues. A matriz de organização carece de dono, destino, raio, dependências, validação e rollback sistemáticos por caminho. |
| Lote 11 | `PASS` | N1 confirmou o guia como alvo. N2 comprovou mudanças de contexto e decisões de disposição. N3 confirmou que §5–§6.1 foram preservadas byte a byte entre `9f553b9` e `70d56d4`, com SHA-256 `2bdf0a9b00e648a2fbf08c4d8ff903cc1815be5954e49c26a315a29cbe990bb9`. |
| Encerramento | `PASS_WITH_WARNINGS` | N1 confirmou os 38 alvos literais no diff `0d89226..70d56d4`. Os dois registros de plano formalizam a extensão autorizada. N2 confirmou FIN-01 a FIN-06. N3 verificou CI, zero drift e zero violações bloqueantes e registrou a limitação de homologação por host aceita pelo solicitante. |

Na rodada anterior, o Lote 10 ficou `IN_PROGRESS`. O CI comprovou o acionamento dos workflows e o gate sem tolerância. L10-02 continua aberta quanto ao registro individual do baseline e à sua ligação às regressões do CI. Nessa rodada, o Lote 12 ficou `DRAFT`, com aprovação e execução próprias pendentes. O PR permanece Draft enquanto essas lacunas e os requisitos obrigatórios sem evidência impedirem o fechamento.

### Aceite explícito das limitações de recuperação

Em 2026-12-04, o solicitante declarou “Aceito explicitamente essas limitações”. A classificação foi comprovada no Governance Sync e no quality gate. A recuperação no Copilot IDE, Headless SDK e Local Chat Gateway, assim como em Context Mode, CodeGraph, MD Graph, bootstrap/adapters e Agent Router, pode selecionar fontes sem aplicar a classificação de vigência. O aceite foi restrito a esse impacto. [Hosts e enforcement](hosts-e-enforcement.md).

## Critérios de aceite

| Critério | Estado | Evidência ou lacuna |
|---|---|---|
| CA-01 | Evidência consolidada no escopo documental | Portal, guias, inventário e matrizes do Lote 2 vinculam os workflows do guia às fontes canônicas. A matriz do Lote 8 registra cobertura, proprietários sem comprovação e limites dos hosts. |
| CA-02 | Comprovado no recorte determinístico | Gate com zero violações bloqueantes em `70d56d4`. Onze UNKNOWN permanecem contextualizados. |
| CA-03 | Comprovado | Repo Map e regiões geradas derivam das fontes canônicas. Regressões de drift e checks em Windows e Linux passaram em `70d56d4`. |
| CA-04 | Comprovado | Check, dry-run e report preservaram o checkout. Apply idempotente e proteção de bytes fora das regiões confirmados em `70d56d4`. |
| CA-05 | Comprovado para as disposições executadas | Retiradas do índice e justificativas documentadas no [Repo Map](../repo-map.md). As correções do aditivo foram verificadas em `ef450ef` e `70d56d4`. |
| CA-06 | Comprovado | Os 15 checks remotos passaram em `70d56d4`, incluindo roteamento, governança, Runner, Gateway e Web em Windows e Linux. |
| CA-07 | Comprovado no contrato e na integração local | Auditor read-only, Tier 1 com evidência e Tier 2 residual. Parecer do Lote 9 no diff `3d334d6..981b6ab` e regressão contratual em `70d56d4`. |
| CA-08 | Comprovado | Este relatório associa F01–F22, a triagem, a decisão do solicitante e o CI aos SHAs correspondentes. |
| CA-09 | Evidência territorial do encerramento | Os 38 alvos do aditivo estão nas allowlists do plano de encerramento e do macro. A atribuição e a revisão por lote são registradas na seção de conformidade. |
| CA-10 | Comprovado no contrato e na integração local | Paridade declarativa, estados e saída estruturada testados. O parecer do Lote 9 tem o recorte e as ressalvas próprios. |
| CA-11 | Limitação aceita | Governance Sync e o quality gate comprovados. O solicitante aceitou explicitamente a falta de comprovação de enforcement de vigência na recuperação pelos demais hosts e consumidores citados. |
| CA-12 | Comprovado no escopo executado | Responsabilidades, consumidores, escolhas e disposições documentados no [Repo Map](../repo-map.md) e nos aditivos. |
| CA-13 | Evidência consolidada no recorte aprovado | Descoberta pelo índice Git, teste de documento novo, comparação por renomeação Git e inventário derivado de fontes físicas. Casos ambíguos de referência continuam candidatos. |
| CA-14 | Comprovado | Testes de seleção por adição, alteração, exclusão, renomeação e mudança de categoria. A mudança em fonte e projeções disparou os dois workflows no recorte `70d56d4`. |
| CA-15 | Evidência consolidada no recorte aprovado | Regressões existentes cobrem bypass por classificação, arquivo, exemplo e marcador, além de referências históricas legítimas. O gate permanece sem tolerância de baseline. |
| CA-16 | Em revisão final | Preflight, aprovação territorial e linhagem demonstrados. Lote 10 tem parecer canônico favorável. Lote 12 e macro aguardam os respectivos pareceres de encerramento. |

O [catálogo de contratos](contratos.md) identifica produtores e consumidores conhecidos. Campos de política de segurança que dependam de responsáveis, canais ou SLAs aprovados permanecem pendentes.

## F23 e fechamento de conformidade

A referência de frontmatter R-064 e a matriz `revisores-r064` reservam `@code-review` para o parecer de planos `implementation` e `@agent-auditor` para `governance`. O validador `validate_plan_v2_frontmatter` aceitou no baseline oito combinações incompatíveis. Os pareceres anteriores do Auditor foram preservados no corpo dos planos e no registro histórico. As promoções por parecer incompatível foram revertidas a `REVIEW_PENDING` até a revisão canônica.

Proposta pontual para o validador existente: validar `post_exec_reviewer` quando declarado, usando o revisor pós-execução da matriz canônica para o `plan_type`. Vincular o erro a `plan_type` e ao campo de reviewer. A regressão deve cobrir `implementation` e `governance` válidos, troca indevida em ambos e DRAFT sem parecer. Preservar o tratamento dos tipos que a matriz não mapeia e a leitura de planos históricos. O validador não comprova a execução do parecer; o registro continua dependendo de revisão real. Nenhum validador paralelo foi introduzido.

| Lote | Evidência de fechamento |
|---|---|
| 2 | Matrizes L2-CA-01 e L2-CA-03 registradas no plano, com destinos conferidos, conjuntos, etapas, modos, gates, handoff e limites por host. |
| 4 | Reconstrução posterior reproduz 14 candidatos em `9f553b9`. O recibo contemporâneo registrou 21. O solicitante aceitou explicitamente a lacuna histórica e os atributos sem prova permanecem identificados. |
| 6 | Governance Sync gera a projeção de entrypoints derivada de fontes versionadas no Repo Map. |
| 8 | Matriz de organização nos contratos. Proprietários sem atribuição comprovada foram registrados como tal. |
| 10 | Gate definitivo demonstrado no CI e nas regressões. A comparação de baseline continua informativa e a reconstrução posterior não introduz tolerância. |
| 12 | O Plan Critic aprovou a segunda rodada sobre o SHA-256 `46e0c847b50d6e893007a18d7bd76b7af14905c3febc91d9290faab81e9c3ad2`. O solicitante aprovou o Gate 2 para o relatório. |

O aceite de CA-11 foi preservado. Os onze candidatos contextualizados permaneceram na matriz. CA-16 depende da validação N1, N2 e N3 pelos revisores canônicos e dos recibos do HEAD final.

### Pareceres canônicos sobre `c4a42a4`

| Plano | Veredito | Evidência |
|---|---|---|
| Lote 2 | `PASS_WITH_WARNINGS` | N1: guia como único alvo operacional e matrizes no registro do plano. N2: 41 destinos relativos válidos, 27 referências e dez workflows conferidos, nove canônicos e um auxiliar. N3: vínculo documental de Copilot IDE e Headless, sem paridade do Gateway demonstrada. |
| Lote 3 | `PASS` | N1: alvo literal tests/README.md. N2: instrução collect-only e comando original preservado. N3: coleta e verificações aderentes ao plano. |
| Lote 4 | `PASS_WITH_WARNINGS` | N1: registro do próprio lote. N2: 14 achados reconstruídos, com recibo contemporâneo distinto de 21 candidatos. N3: aceite humano explícito da lacuna histórica, preservando o gate sem tolerância. |
| Lote 5 | `PASS_WITH_WARNINGS` | N1: escopo preservado. N2: vigência, descoberta e anti-bypass comprovados no Sync. N3: recortes sem homologação de recuperação aceitos em CA-11. |
| Lote 7 | `PASS` | N1/N2: 12 retiradas literais confirmadas, zero no índice e 12 matches de ignore, com recibos 7+5. N3: disposição autorizada e reversível. |
| Lote 8 | `PASS_WITH_WARNINGS` | N1: contratos.md autorizado. N2: oito unidades e campos da matriz, sem deslocamentos. N3: proprietário nominal sem comprovação explicitado. |
| Lote 10 | `PASS_WITH_WARNINGS` | N1: workflow preservado. N2: gate estrito em Windows/Linux e comparação informativa comprovados. N3: fase transitória não demonstrada, lacuna histórica aceita sem tolerância atual. |
| Lote 11 | `PASS` | N1: guia como único alvo. N2: disposição sustentada. N3: seções §5–§6.1 idênticas entre 9f553b9 e c4a42a4, SHA-256 2bdf0a9b00e648a2fbf08c4d8ff903cc1815be5954e49c26a315a29cbe990bb9. |
| Encerramento | `PASS_WITH_WARNINGS` | N1: 38/38 alvos do diff 0d89226..70d56d4 e formalização em dois registros autorizados. N2: FIN-01 a FIN-06 comprovados. N3: limite comportamental por host aceito. |
| Lote 6 | `FAIL` na rodada 1 | A revisão detectou que a continuação de HEALTHCHECK era registrada como entrypoint. A correção e a regressão seguem para a revisão da rodada 2. |
| Lote 12 | Pendente na rodada 1 | Parecer depende da conformidade dos lotes e da verificação do SHA corrigido. |

O CI do SHA técnico `c4a42a46b882f8547bd9117e4c8bee9e5048c9aa` concluiu 15 checks com sucesso. A revisão read-only confirmou 14 planos válidos, zero drift, zero violações bloqueantes e 11 UNKNOWN, com snapshot `3ee226ff1022dd6a35171dc9cc1dfdd7a2e23b40a2ec5c9a346084cdf78cd7b8`. [Roteamento](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47364127824) · [Subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47364127831).

### Continuação após o merge do PR 108

O GitHub registrou a integração de `c4a42a4` no merge `e5326fac35ed343c162f24cdb011b0fb176a06bb`. A correção da interpretação de instruções Docker e os pareceres canônicos ficaram fora desse merge. O solicitante autorizou um PR complementar em Draft para `develop`.

O parecer canônico da rodada 2 do Lote 6 foi `PASS` no SHA `45a549b98c69383a55d622fe4a5a1d40be24d377`. O teste passou a distinguir o comando da sonda continuada do comando de inicialização real. No SHA corrigido, passaram 197 testes locais; os cinco modos do Governance Sync preservaram os onze IDs e hashes de evidência, com zero drift, zero violações bloqueantes e snapshot `6bd03af3a323513ad5c06b82f51fffe646ecb8e5fe3757ce1f40c75995b36e81`. A linhagem estrita validou 14 planos. O CI aplicável do PR 109 passou em Windows e Linux no SHA `b3d86b64207edf7d07fed2043568abf72aab0ac8`. Cinco jobs foram dispensados pela seleção de escopo. O Governance Sync confirmou zero drift, zero bloqueios, os onze UNKNOWN preservados e snapshot `4fb9e82a7493e1848c5dfd8c9a9e3a3a416e624c44516d6116420a3843a94e3a`. O Lote 12 aguarda parecer canônico final. [CI de roteamento](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47365975663) · [CI de subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47365975729).

### Árvore e métricas comparáveis

As contagens da árvore foram reproduzidas com `git ls-tree -t -r <SHA>`. Elas usam arquivos e diretórios versionados do recorte completo, independentemente da classificação do Governance Sync.

| SHA do checkout | Blobs | Diretórios versionados | Caminhos Markdown |
|---|---:|---:|---:|
| `1513041` | 1144 | 261 | 482 |
| `9f553b9` | 1154 | 261 | 499 |
| `b3d86b6` | 1151 | 260 | 501 |

O diff `1513041..b3d86b6` contém 19 adições, 53 modificações e 12 retiradas. O diff complementar `e5326fac..b3d86b6` contém 14 modificações. O registro dos lotes e a matriz de organização explicam as disposições e reversões.

O relatório de `b3d86b6` manteve 301 documentos ativos verificados, 17 exemplos e 183 históricos, com 0 CONFIRMED e 11 UNKNOWN; o snapshot e CI correspondentes estão acima. A coleta inicial contemporânea com 306 documentos e 21 candidatos e a reconstrução posterior com 300 e 14 candidatos usam fontes ou versões diferentes. Os dois resultados ficam separados no Lote 4. Não há medição homogênea de duração ou taxa de falsos positivos na base anterior à entrega.

## Triagem reproduzível sobre o baseline `eeacd52`

Os 66 candidatos estão listados abaixo. A triagem separa evidência lexical e contextual do status formal do Evidence Gate. O status emitido permanece `UNKNOWN` para estes candidatos. Reproduza a coleta em `python -m tools.governance_sync --report` e compare arquivo, linha e candidato. A identidade antiga do overlay usava o tipo opcional. Na versão atual, a prova de opcionalidade fica na evidência da mesma identidade lógica que permite promoção de uma ocorrência requerida.

| Evidência | Candidato | Classificação da triagem | Evidência complementar ou próxima decisão |
|---|---|---|---|
| [agent-router.agent.md:92](../../.github/agents/agent-router.agent.md#L92) | docs-engineer:business_rules | Modo fora do catálogo | Catálogo declara docs-engineer:business_rules:extract. Revisar o papel de cada etapa, em especial as referências a Validate. |
| [codegraph-engine.agent.md:241](../../.github/agents/codegraph-engine.agent.md#L241) | docs-engineer:business_rules | Modo fora do catálogo | Catálogo declara docs-engineer:business_rules:extract. Revisar o papel de cada etapa, em especial as referências a Validate. |
| [docs-engineer.agent.md:141](../../.github/agents/docs-engineer.agent.md#L141) | docs-engineer:business_rules | Modo fora do catálogo | Catálogo declara docs-engineer:business_rules:extract. Revisar o papel de cada etapa, em especial as referências a Validate. |
| [invariantes-e-protocolos.md:417](../../.github/agents/workflows/invariantes-e-protocolos.md#L417) | docs-engineer:business_rules | Modo fora do catálogo | Catálogo declara docs-engineer:business_rules:extract. Revisar o papel de cada etapa, em especial as referências a Validate. |
| [invariantes-e-protocolos.md:632](../../.github/agents/workflows/invariantes-e-protocolos.md#L632) | java-developer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [invariantes-e-protocolos.md:635](../../.github/agents/workflows/invariantes-e-protocolos.md#L635) | java-test-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [invariantes-e-protocolos.md:635](../../.github/agents/workflows/invariantes-e-protocolos.md#L635) | qa-automation | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [workflow-framework-migration.md:68](../../.github/agents/workflows/workflow-framework-migration.md#L68) | docs-engineer:business_rules | Modo fora do catálogo | Catálogo declara docs-engineer:business_rules:extract. Revisar o papel de cada etapa, em especial as referências a Validate. |
| [workflow-refactoring.md:86](../../.github/agents/workflows/workflow-refactoring.md#L86) | docs-engineer:business_rules | Modo fora do catálogo | Catálogo declara docs-engineer:business_rules:extract. Revisar o papel de cada etapa, em especial as referências a Validate. |
| [README.md:7](../../.github/instructions/README.md#L7) | .github/projects.local.yaml | Overlay local respaldado | Regra R-043, ignore versionado e template .github/projects.local.yaml.example |
| [eval-workflows.prompt.md:34](../../.github/prompts/eval-workflows.prompt.md#L34) | code-reviewer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [eval-workflows.prompt.md:34](../../.github/prompts/eval-workflows.prompt.md#L34) | security-auditor | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [plan-lessons-harvester.prompt.md:61](../../.github/prompts/plan-lessons-harvester.prompt.md#L61) | python-router | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [implementacao.md:63](../../.github/skills/angular-frontend-patterns/references/implementacao.md#L63) | angular-developer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [implementacao.md:64](../../.github/skills/angular-frontend-patterns/references/implementacao.md#L64) | angular-test-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [performance.md:7](../../.github/skills/angular-frontend-patterns/references/performance.md#L7) | angular-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:25](../../.github/skills/business-rules-governance/SKILL.md#L25) | docs-engineer:business_rules | Modo fora do catálogo | Catálogo declara docs-engineer:business_rules:extract. Revisar o papel de cada etapa, em especial as referências a Validate. |
| [modo-business-rules.md:68](../../.github/skills/business-rules-governance/references/modo-business-rules.md#L68) | .github/skills/business-rules-governance/skills/structured-intake-patterns/SKILL.md | Link relativo divergente | O destino literal está ausente; o sufixo corresponde a .github/skills/structured-intake-patterns/SKILL.md. A alteração exige escopo do documento. |
| [modo-triage.md:109](../../.github/skills/code-tracing/references/modo-triage.md#L109) | .github/skills/code-tracing/skills/code-tracing/references/diagnostic-workflow.md | Link relativo divergente | O destino literal está ausente; o sufixo corresponde a .github/skills/code-tracing/references/diagnostic-workflow.md. A alteração exige escopo do documento. |
| [modo-triage.md:25](../../.github/skills/code-tracing/references/modo-triage.md#L25) | .github/skills/code-tracing/skills/terminal-governance/SKILL.md | Link relativo divergente | O destino literal está ausente; o sufixo corresponde a .github/skills/terminal-governance/SKILL.md. A alteração exige escopo do documento. |
| [modo-triage.md:29](../../.github/skills/code-tracing/references/modo-triage.md#L29) | .github/skills/code-tracing/skills/structured-intake-patterns/SKILL.md | Link relativo divergente | O destino literal está ausente; o sufixo corresponde a .github/skills/structured-intake-patterns/SKILL.md. A alteração exige escopo do documento. |
| [compactacao.md:93](../../.github/skills/context-mode/references/compactacao.md#L93) | context-builder | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [compactacao.md:94](../../.github/skills/context-mode/references/compactacao.md#L94) | context-mode | Papel de ferramenta ambíguo | O parágrafo fala de recuperar material indexado. Context Mode está documentado como ferramenta e não como agente no catálogo. |
| [smells-catalog-detailed.md:367](../../.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md#L367) | nome-do-agent | Placeholder explícito | A ocorrência é um nome ilustrativo na matriz de exemplo. |
| [workflow-invariants.md:17](../../.github/skills/governance-factory-patterns/references/workflow-invariants.md#L17) | WORKFLOW-REQUIREMENTS-TO-CODE | ID fora do grafo | O identificador não consta no Routing Graph. Verificar se é abreviação de workflow ou cenário de documentação antes de corrigir. |
| [workflow-invariants.md:28](../../.github/skills/governance-factory-patterns/references/workflow-invariants.md#L28) | python-arch-advisor | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [workflow-invariants.md:28](../../.github/skills/governance-factory-patterns/references/workflow-invariants.md#L28) | python-test-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [workflow-invariants.md:50](../../.github/skills/governance-factory-patterns/references/workflow-invariants.md#L50) | python-router | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:258](../../.github/skills/handoff-governance/SKILL.md#L258) | angular-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:258](../../.github/skills/handoff-governance/SKILL.md#L258) | spring-boot-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:258](../../.github/skills/handoff-governance/SKILL.md#L258) | spring-reactive-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:77](../../.github/skills/jira-mcp/SKILL.md#L77) | docs-engineer:business_rules | Modo fora do catálogo | Catálogo declara docs-engineer:business_rules:extract. Revisar o papel de cada etapa, em especial as referências a Validate. |
| [SKILL.md:134](../../.github/skills/plan-conformance-patterns/SKILL.md#L134) | java-developer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:134](../../.github/skills/plan-conformance-patterns/SKILL.md#L134) | python-developer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:134](../../.github/skills/plan-conformance-patterns/SKILL.md#L134) | react-developer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:137](../../.github/skills/plan-conformance-patterns/SKILL.md#L137) | java-test-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:137](../../.github/skills/plan-conformance-patterns/SKILL.md#L137) | python-test-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:137](../../.github/skills/plan-conformance-patterns/SKILL.md#L137) | qa-automation | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [planner-preflight-checklist.md:11](../../.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md#L11) | python-router | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [modo-binding.md:11](../../.github/skills/project-scanner/references/modo-binding.md#L11) | .github/skills/project-scanner/skills/governance-factory-patterns/references/adapters-locais.md | Link relativo divergente | O destino literal está ausente; o sufixo corresponde a .github/skills/governance-factory-patterns/references/adapters-locais.md. A alteração exige escopo do documento. |
| [implementacao.md:36](../../.github/skills/react-frontend-patterns/references/implementacao.md#L36) | react-test-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:145](../../.github/skills/refactoring-planning-patterns/SKILL.md#L145) | angular-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [SKILL.md:145](../../.github/skills/refactoring-planning-patterns/SKILL.md#L145) | spring-boot-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [modo-ddd.md:11](../../.github/skills/refactoring-planning-patterns/references/modo-ddd.md#L11) | .github/skills/refactoring-planning-patterns/skills/refactoring-planning-patterns/references/bounded-contexts.md | Link relativo divergente | O destino literal está ausente; o sufixo corresponde a .github/skills/refactoring-planning-patterns/references/bounded-contexts.md. A alteração exige escopo do documento. |
| [modo-requirements.md:22](../../.github/skills/requirements-engineering-patterns/references/modo-requirements.md#L22) | docs-engineer:business_rules | Modo fora do catálogo | Catálogo declara docs-engineer:business_rules:extract. Revisar o papel de cada etapa, em especial as referências a Validate. |
| [modo-database.md:21](../../.github/skills/specialist-hybrid-advisory-implementation-patterns/references/modo-database.md#L21) | .github/skills/specialist-hybrid-advisory-implementation-patterns/skills/terminal-governance/SKILL.md | Link relativo divergente | O destino literal está ausente; o sufixo corresponde a .github/skills/terminal-governance/SKILL.md. A alteração exige escopo do documento. |
| [implementacao.md:20](../../.github/skills/spring-boot-backend-patterns/references/implementacao.md#L20) | spring-reactive-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [performance.md:7](../../.github/skills/spring-boot-backend-patterns/references/performance.md#L7) | spring-boot-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [implementacao.md:26](../../.github/skills/spring-reactive-webflux-patterns/references/implementacao.md#L26) | spring-reactive-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [implementacao.md:78](../../.github/skills/spring-reactive-webflux-patterns/references/implementacao.md#L78) | spring-boot | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [performance.md:7](../../.github/skills/spring-reactive-webflux-patterns/references/performance.md#L7) | spring-reactive-engineer | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [modo-solution.md:67](../../.github/skills/task-decomposition-patterns/references/modo-solution.md#L67) | .github/skills/task-decomposition-patterns/skills/specialist-hybrid-advisory-implementation-patterns/references/shared-architecture-rubric.md | Link relativo divergente | O destino literal está ausente; o sufixo corresponde a .github/skills/specialist-hybrid-advisory-implementation-patterns/references/shared-architecture-rubric.md. A alteração exige escopo do documento. |
| [CLAUDE.md:68](../../CLAUDE.md#L68) | WORKFLOW-FEATURE | ID fora do grafo | O identificador não consta no Routing Graph. Verificar se é abreviação de workflow ou cenário de documentação antes de corrigir. |
| [CLAUDE.md:84](../../CLAUDE.md#L84) | .github/agents/workflows.md#15-loop-de-revisão-de-qualidade | Âncora ambígua | Destino existente. Conferir a âncora renderizada do título com acentos antes de alterar a regra. |
| [mapeamento-regras-owasp-agentic-top10.md:39](../../docs/ai-copilot/mapeamento-regras-owasp-agentic-top10.md#L39) | WORKFLOW-FEATURE | ID fora do grafo | O identificador não consta no Routing Graph. Verificar se é abreviação de workflow ou cenário de documentação antes de corrigir. |
| [BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md:633](../../docs/architecture/BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md#L633) | python-router | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [CHECKPOINT_RUNNER_HEADLESS_COPILOT_SDK.md:100](../../docs/architecture/CHECKPOINT_RUNNER_HEADLESS_COPILOT_SDK.md#L100) | python-developer | Registro de implementação anterior | Checkpoint ou plano técnico registra papéis de outra revisão; preservar contexto histórico. |
| [CHECKPOINT_RUNNER_HEADLESS_COPILOT_SDK.md:100](../../docs/architecture/CHECKPOINT_RUNNER_HEADLESS_COPILOT_SDK.md#L100) | python-router | Registro de implementação anterior | Checkpoint ou plano técnico registra papéis de outra revisão; preservar contexto histórico. |
| [EVALS_TEST_STRATEGY.md:33](../../docs/architecture/EVALS_TEST_STRATEGY.md#L33) | angular-router | Identidade fora do catálogo | O agente não consta no catálogo vigente. O contexto precisa distinguir atribuição operacional, exemplo e referência histórica. |
| [PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md:154](../../docs/architecture/PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md#L154) | python-developer | Registro de implementação anterior | Checkpoint ou plano técnico registra papéis de outra revisão; preservar contexto histórico. |
| [PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md:154](../../docs/architecture/PLANO_DECOMPOSICAO_COPILOT_SDK_HEADLESS_RUNNER.md#L154) | python-router | Registro de implementação anterior | Checkpoint ou plano técnico registra papéis de outra revisão; preservar contexto histórico. |
| [synth-routing-eval-copilot-sdk-guide.md:489](../../docs/guides/synth-routing-eval-copilot-sdk-guide.md#L489) | WORKFLOW-CODE-REVIEW | ID usado em cenário sintético | A ocorrência está na tabela de cenários do guia de evals. Confirmar o ID da fixture antes de renomear. |
| [synth-routing-eval-copilot-sdk-guide.md:490](../../docs/guides/synth-routing-eval-copilot-sdk-guide.md#L490) | WORKFLOW-TESTING | ID usado em cenário sintético | A ocorrência está na tabela de cenários do guia de evals. Confirmar o ID da fixture antes de renomear. |
| [synth-routing-eval-copilot-sdk-guide.md:491](../../docs/guides/synth-routing-eval-copilot-sdk-guide.md#L491) | WORKFLOW-SECURITY-AUDIT | ID usado em cenário sintético | A ocorrência está na tabela de cenários do guia de evals. Confirmar o ID da fixture antes de renomear. |
| [synth-routing-eval-copilot-sdk-guide.md:492](../../docs/guides/synth-routing-eval-copilot-sdk-guide.md#L492) | WORKFLOW-GOVERNANCE-EVOLUTION | ID usado em cenário sintético | A ocorrência está na tabela de cenários do guia de evals. Confirmar o ID da fixture antes de renomear. |
| [synth-routing-eval-copilot-sdk-guide.md:494](../../docs/guides/synth-routing-eval-copilot-sdk-guide.md#L494) | WORKFLOW-DIRECT-EXECUTION | ID usado em cenário sintético | A ocorrência está na tabela de cenários do guia de evals. Confirmar o ID da fixture antes de renomear. |
