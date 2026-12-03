---
title: Capability-First Engineering Quality — execução direta e evidências
status: DRAFT
approved: false
author: '@codex'
plan_type: implementation
created_at: '2026-12-03'
date: '2026-12-03'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
related-planning-doc: docs/plans/governance/20261203-175226-governance-maintenance-capability-first-engineering-quality.md
plan_ref: docs/plans/implementation/20261203-183219-governance-maintenance-capability-first-engineering-quality.md
tier: full
reversibility: T2
progress: 0
rollback_plan: Reverter cada unidade de governança, contexto ou empacotamento com
  os testes e derivados correspondentes, preservando alterações anteriores do usuário.
parent_plan_ref: docs/plans/governance/20261203-175226-governance-maintenance-capability-first-engineering-quality.md
session_id: sess-01a23da7-884c-75f3-82c1-1d8463a99d40
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-20261203-175226-capability-first-engineering-quality
baseline_commit: 91173ec8710d6f92188db483c4252424b349b59b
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
allowed_files:
- .a2a/agentcards/arch-advisor.agentcard.json
- .a2a/agentcards/developer.agentcard.json
- .a2a/agentcards/test-engineer.agentcard.json
- .github/agents/arch-advisor.agent.md
- .github/agents/catalog.yaml
- .github/agents/developer.agent.md
- .github/agents/test-engineer.agent.md
- .github/instructions/README.md
- .github/instructions/angular-v21-frontend.instructions.md
- .github/instructions/react-frontend.instructions.md
- .github/instructions/spring-boot-backend.instructions.md
- .github/instructions/stack-contexts/angular.yaml
- .github/instructions/stack-contexts/ejb.yaml
- .github/instructions/stack-contexts/python.yaml
- .github/instructions/stack-contexts/react.yaml
- .github/instructions/stack-contexts/spring-boot.yaml
- .github/instructions/stack-contexts/spring-reactive.yaml
- .github/instructions/stack-contexts/struts.yaml
- .github/skills/.index.json
- .github/skills/README.md
- .github/skills/agent-safety-guardrails/SKILL.md
- .github/skills/architecture-engineering-patterns/SKILL.md
- .github/skills/ejb-backend-patterns/SKILL.md
- .github/skills/python-backend-patterns/SKILL.md
- .github/skills/software-engineering-patterns/SKILL.md
- .github/skills/specialist-hybrid-advisory-implementation-patterns/SKILL.md
- .github/skills/struts-backend-patterns/SKILL.md
- .github/skills/technical-context-resolution/SKILL.md
- .github/skills/test-engineering-patterns/SKILL.md
- docs/plans/implementation/20261203-183219-governance-maintenance-capability-first-engineering-quality.md
- tests/evals/agent_parity_cases.yaml
- tests/evals/capability_first_metrics.py
- tests/evals/test_capability_first_metrics.py
- tests/governance_audit/test_export_bundle.py
- tests/governance_audit/test_r064_arch_advisor_gate.py
- tools/export_bundle.py
- tools/headless-governance-runner/src/governance_runner/routing/stack_context.py
- tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
- tools/headless-governance-runner/tests/routing_unit/test_stack_context.py
- tools/hooks/receipt_mcp.js
- .github/agents/agent-router.agent.md
- .github/skills/architecture-engineering-patterns/references/decisoes-e-reversibilidade.md
- .github/skills/software-engineering-patterns/references/decisoes-e-verificacao.md
- .github/skills/technical-context-resolution/references/verificacao-por-stack.md
- .github/skills/test-engineering-patterns/references/desenho-e-sensibilidade.md
- deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
- deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
- docs/plans/governance/20261203-175226-governance-maintenance-capability-first-engineering-quality.md
- tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
- tests/operational_flow/test_stop_hook_receipt_validator.py
- tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py
- deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
- deploy/local-chat-gateway/src/local_chat_gateway/plan_attestation.py
- deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
- deploy/local-chat-gateway/tests/unit/test_plan_attestation.py
---

# Capability-First Engineering Quality — execução direta e evidências

## Contexto e aprovação

Derivado do [plano de governança](../governance/20261203-175226-governance-maintenance-capability-first-engineering-quality.md), com a mesma arquitetura, sequência T-01 a T-09 e 31 aceites. O usuário aprovou expressamente a implementação no chat e determinou execução direta, sem invocação de agentes ou subagentes. O registro permanece em DRAFT para revisão canônica. A verificação executada pelo Codex é revisão de autor. O Parecer Independente e a promoção formal não foram registrados.

## Checklist técnico e evidência

| Referência | Entrega e arquivos concretos | Evidência |
| --- | --- | --- |
| T-01 | Baseline em 91173ec8710d6f92188db483c4252424b349b59b; inventário dos perfis, manifests, integrações e exportação. | 91 testes da baseline focal aprovados antes das alterações. |
| T-02 | Migração do uso corrente para technical-context-resolution; alias histórico preserva os templates em seu caminho existente. Perfis, catálogo, cinco manifests consumidores, índice e fixtures de paridade sincronizados. | Validação dos templates e fixtures de paridade passou na rodada final focal. |
| T-03 | Resolvedor Python existente e MCP de projetos compartilham binding, módulo, runner, versão declarada/instalada quando demonstrável, skill de fase e adapter. Globs de frameworks que disputavam TS/JS/Java foram substituídos por seleção via manifest. | Casos positivos de manifesto, isolamento de módulo, conflito, resolução interativa por MCP e stack sintética. |
| T-04 | Novas skills técnica, de software, testes e arquitetura, mais Python/EJB/Struts. Mantidas as skills existentes de frontend, Spring e implementação de testes. | Regras de template, índice e referências exercitadas na suíte focal. |
| T-05 | Perfis e catálogo introduzem resolução por fase, skills críticas, limites de papel e parada dependente. Manifestos usam skill primária por fase de autoria ou parecer; ferramentas e skills complementares dependem de seleção explícita. | Catálogo, paridade, roles e sequência dos workflows na suíte focal. |
| T-06 | MCP e handoff SDK estendem a estrutura existente com contexto técnico de origem confiável. Leitura obrigatória por fase expõe conteúdo e hash com limite de bytes. Provas de aplicação são registradas após resultado observável. | MCP testado com e sem leitura requerida, recusa de caminho fora do contexto e validação de sintaxe Node. |
| T-07 | Copilot e Cursor mantêm os targets. Claude exporta frontmatter nativo e resolver reutilizável. Codex exporta TOML, AGENTS.md, skills nativas e resolver. Archives reproduzíveis. | Smoke determinístico de bundles, TOML, permissões representáveis e bytes de ZIP. |
| T-08 | Regressões por componente e métricas separadas para carga, bloqueio correto/indevido, conclusão válida, precisão e recall. | Duas rodadas finais focais com 111 testes aprovados (86 de governança/contexto/avaliações e 25 de SDK/MCP operacional). Execução ampla com teste operacional excedeu 205 s; sem conclusão atribuída a essa rodada. |
| T-09 | Revisão direta, checagem de diff, sintaxe JS, sync e relato de limites. | Diff check e sync sem drift. Revisão independente, avaliação comportamental real e promoção formal pendentes. |

## Escopo, ordem e rollback

A allowlist lista os caminhos concretos observados na execução, incluindo as três projeções A2A atualizadas pela sincronização existente, e este registro. Os novos caminhos observados são as sete skills, o agregador e seu teste. Nenhuma exclusão é autorizada. O DAG e o mecanismo de autorização do plano pai continuam aplicáveis. As verificações de produção, testes e governança executadas diretamente nesta conversa têm a autorização do usuário para esse modo de trabalho. Os controles operacionais de separação de funções dos agentes do projeto seguem definidos no workflow.

Para reverter, revisar o diff e reverter somente o conjunto desta execução, por unidade: catálogo/perfis/manifests/índice e projeções A2A; resolvedor/MCP/handoff; exportador e testes; métricas e fixtures. Preservar os planos e alterações anteriores do usuário. Em implantação futura, interromper promoção caso qualquer condição de escopo, compatibilidade ou segurança deixe de ser demonstrada.

## Validação e pendências de promoção

- [x] Baseline focal anterior à mudança (91 testes).
- [x] Testes focados no diff final (111 testes), incluindo MCP sem iniciar o runner, resolução, artefatos nativos, métricas, fluxo e SDK.
- [x] `git diff --check`, `node --check tools/hooks/receipt_mcp.js` e `python -m tools.governance_sync --check`.
- [ ] Repetir a suíte ampla e o teste operacional que ficaram sem conclusão no tempo disponível.
- [ ] Observar, por host, o agente destinatário aplicar as instructions da stack e concluir uma tarefa real autorizada, além de verificar a recusa correspondente. O teste determinístico cobre o MCP e a entrega do conteúdo em fixture, sem executar um agente real.
- [ ] Executar corpus A/B real nos três papéis, inclusive casos triviais, intermediários e complexos, e reportar ganho, custo, precisão/recall e taxas separadas. Nenhum resultado comportamental foi inferido de testes estruturais.
- [ ] Verificar controle de escopo por papel nos hosts interativos e assegurar fallback seguro quando uma capacidade não possa ser aplicada mecanicamente.
- [ ] Registrar revisão independente, conformidade pós-execução e decisão de promoção pelos gates formais.

## Parecer do Revisor Cético Pré-HITL (R-064)

Pendente. O preflight de forma é verificado separadamente, sem equivalência com parecer.

## Revisão técnica do PR #100

A solicitação de revisão autoriza os ajustes de implementação detalhados abaixo. A inclusão dos caminhos concretos deste lote na allowlist torna o delta auditável. O plano pai conserva os 31 aceites e a ordem T-01 a T-09. Ambos os planos continuam em DRAFT, com o gate independente pendente. Os dados de Graph-First observados nas fixtures provam o contrato exercitado, com evidência operacional por host ainda pendente.

| Achado | Causa raiz | Correção | Arquivos | Teste | Evidência | Status |
|---|---|---|---|---|---|---|
| 1. Despacho headless | O chamador de `criar_delegar_tool` só executa auditoria; o transporte de etapas Graph-First e o gateway eram os pontos de entrada de entrega. | Resolver por escopo vinculado antes do prompt do destinatário. Preservar modo somente leitura do SDK e autorização do gateway. | `sdk_adapter.py`, `stack_context.py`, `api/routes.py`, `governance_pipeline.py` | Cliente SDK por papel e suíte gateway. | Prompt inclui artefato e identidade; escrita negada no caminho read-only. | Validado com fixtures; SDK de produção sem um novo executor de mutação. |
| 2. Ativação e carga | O loader usava apenas L1. | Carregar L1, L2 selecionada e adapters aplicáveis em uma operação delimitada; separar descoberta de requisito. | Resolver, catálogo, manifests existentes | Modo test_strategy, React e dependência ausente | Conteúdo primário, adapter e recusa observados. | Validado localmente. |
| 3. Hosts interativos | O MCP retornava o registro sem correlacionar a entrega a uma etapa. | Router reutiliza projeto vinculado, modo e fase. MCP relaciona o contexto ao despacho e verifica o digest no recibo; suporte a leitura direta em fallback. | `receipt_mcp.js`, perfil router, instructions | MCP STDIO exportado e testes operacionais | Carga sem inicializar headless, identidade de módulo e recusa de traço não autorizado. | Transporte validado; aplicação por agentes reais em IDE/CLI pendente. |
| 4. Permissões | Projeção nativa distinguia só dois perfis e podia herdar ferramentas. | Limitar ferramentas Claude às declaradas/mapeadas, com delegação no router/raiz. Codex projeta sandbox padrão read-only. Declarar mutação nativa degradada sem controle territorial. | `export_bundle.py` | Asserções positivas de delegação e negativas de Edit/Write/Bash | Frontmatter/TOML e switches de capacidades inspecionados. | Projeção verificada; enforcement real por IDE pendente. |
| 5. Versão, linguagem e runner | Evidência declarada, instalada e de lockfile podia ser confundida. | Nomear fontes distintas e registrar conflito/ausência, com manifests/locks de workspace, build Maven/Gradle, Python e dialeto sem dados de conexão. | `stack_context.py` | Workspaces npm, Maven, Gradle, Python, JDBC, ausência/conflito | Fixture comprova declarar e resolver sem inventar instalação. | Parcial: arquivos/ambientes cuja versão efetiva não é observável continuam desconhecidos. |
| 6. Modos | Validador do MCP recusava namespace e resolução exigia chave explícita no catálogo. | Reusar validação canônica e default; fase verificada mesmo sem stack. | Resolver, MCP, catálogo | Default, business_rules:analyze, test_strategy e modo/fase inválidos | Dependências entregues pela fase correta. | Validado localmente. |
| 7. Bundles | Políticas e recursos citados permaneciam no namespace de origem. | Projetar links e aliases nativos, fechar referências normativas e incluir componentes do resolver e configuração Codex. | Exportador e testes | Exportação limpa e reprodução ZIP | Artefatos e referências do manifesto existem no destino. | Smoke de pacote aprovado; ativação dos hosts reais pendente. |
| 8. Profundidade | Perfis e skills não tinham referências procedurais suficientes. | Detalhar decisão, teste sensível ao defeito, arquitetura e matriz de verificação das oito stacks. | Quatro references e seus SKILL.md | Templates, referências e bundle | Links lidos a partir dos artefatos publicados. | Revisão semântica por avaliação A/B pendente. |
| 9. Ciclo e evidência | Hash e preparação podiam ser interpretados como consumo; faltava vínculo ao destinatário. | Separar conteúdos, hash, preparação e confirmação no recibo existente. Vincular trace, etapa, papel e módulo e recalcular após troca. | Resolver, gateway, MCP | Troca de fase/módulo, escopo do MCP, fixtures adversariais de dados | Digest muda com contexto; segredos de conexão não saem. | Correlação determinística validada; aplicação semântica e OTEL real pendentes. |
| 10. Testes e avaliação | As métricas de observação não registravam custo por perfil e complexidade. | Separar métricas de segurança e funcionalidade, custo e qualidade por papel/estrato/variante. | `tests/evals`, testes do runner, MCP, gateway, bundle | Suítes focadas e Actions | Observações ausentes não viram zeros nem prova de melhoria. | A/B real não executado sem invocar agentes adicionais. |
| 11. Governança | A allowlist histórica não cobria o delta do gateway e novas referências. | Registrar caminhos concretos e reconciliar a intenção de escopo; manter o veredito de revisão pendente. | Plano pai e executivo | Preflight R-064 e confronto com diff | Linhagem e hashes verificados separadamente. | Revisão independente e conformidade formal pendentes. |
| 12. Encerramento | Não havia evidência individual rastreável para todos os aceites. | Matriz abaixo liga o teste observado ou a lacuna a cada aceite original. | Este plano | Conferência documental e CI | Sem declaração de conclusão antes de fechar pendências. | PR em revisão. |

### Evidência por aceite original

| Aceite | Evidência ou pendência |
|---|---|
| 1 | Geradores e catálogo preservam 15 perfis. |
| 2 | O diff não adiciona agent por stack; fixture sintética usa manifesto. |
| 3 | Perfis e catálogo preservam limites e fases dos três papéis. Avaliação semântica A/B pendente. |
| 4 | SDK read-only recusa escrita; funções de produção/teste preservadas no gateway. Mutação nativa exportada é degradada. |
| 5 | L1 entregue por fase em fixture e falta de artefato bloqueada. |
| 6 | L2 depende da evidência de módulo e é incluída na entrega. |
| 7 | Teste MCP entrega conteúdo explícito; descoberta é opcional. |
| 8 | Skill híbrida virou alias histórico; fixtures de paridade e templates passam. |
| 9 | As duas ordens de teste são preservadas e testadas pelos workflows existentes. |
| 10 | Resolver exercitado por módulo, com vínculo e paths confinados. |
| 11 | Workspace e conflito de versão exercitados; stacks mistas não se fundem. |
| 12 | Globs concorrentes de Angular/React/Java permanecem removidos e os adapters são despachados por módulo. |
| 13 | Skills Python/EJB/Struts e referências transversais ligadas ao índice existente. |
| 14 | Resolução contextual limita ferramentas declaradas; verificação de disponibilidade real por host segue pendente. |
| 15 | Gate headless e projeções nativas read-only testados; política efetiva por host depende da instalação. |
| 16 | Graph-First preservado no transporte SDK/gateway e em suas fixtures. |
| 17 | Receipts legados permanecem aceitos; digest de contexto correlacionado em etapas preparadas. |
| 18 | Suites de roteamento e gateway; confirmação final no Actions deste commit. |
| 19 | Fechamento de referências normativas do bundle e links publicados; cenários externos/hosts ainda devem ser verificados. |
| 20 | Skills novas têm caminhos de ativação e referências, com check de índice/consumidores. |
| 21 | Políticas e fontes canônicas reutilizadas; assets projetados por runtime. |
| 22 | Copilot, Claude e Codex gerados em formatos nativos; smoke real por host pendente. |
| 23 | Restrições e capacidades degradadas separadas no manifesto e neste relato. |
| 24 | Suites determinísticas e checks estruturais registrados no PR. |
| 25 | Fixtures e métricas comportamentais disponíveis; execução com agentes reais pendente. |
| 26 | Baseline de teste registrada; comparação A/B real pendente. |
| 27 | Orçamento de carga e contagem estratificada disponíveis; observações de contexto reais pendentes. |
| 28 | Testes negativos de escopo, trace e exportação; revisão de segurança independente pendente. |
| 29 | Contrato de delegação plana preservado no SDK e roteador; delegação não ampliada. |
| 30 | Diff comparado com os caminhos concretos desta revisão, e intenção de escopo reconciliada. |
| 31 | Registros de fixtures e CI verificáveis; revisão independente e evidências operacionais por host pendentes. |

### Cobertura real e riscos residuais

Os testes de SDK usam cliente simulado e os de MCP executam o servidor stdio, sem iniciar um agente real. A equipe precisa observar entrega e aplicação em Copilot IntelliJ, VS Code, CLI/SDK, Codex e Claude Code antes de declarar paridade operacional. Para Codex e Claude, a projeção de escrita fica degradada até existir um executor nativo com controle territorial e de papel verificado. Valores não observáveis, incluindo versão de servidor de banco e instalações externas de Java/Python, permanecem desconhecidos. O corpus A/B previsto não foi executado porque a sessão tem instrução de não invocar outros agentes. Nenhum dado comportamental real foi substituído por avaliação textual.

## Correções residuais do PR #100

| Achado | Causa raiz | Correção | Teste | Evidência | Status |
| --- | --- | --- | --- | --- | --- |
| 1. Gate obrigatório | O recibo era validado só se o agente apresentasse um digest ou se já houvesse preparação. | A etapa governada declara papel, modo, projeto, alvos e fases. MCP exige preparação, módulo compatível e digest principal antes de avançar. | Integração MCP stdio com ausência, omissão, divergência, outra etapa, outro agente, outro módulo e entrega válida. | Recibos legados e tarefas documentais continuam aceitos. | Implementado. |
| 2. Transporte SDK | O prompt dependia da presença opcional de uma raiz de projeto. | Exigir raiz do binding registrado para etapa técnica. Resolver e preparar antes do envio. O SDK continua somente leitura. | Integração do transporte real com cliente SDK simulado por papel, raiz ausente ou incorreta e permissão de escrita negada. | Nenhum prompt técnico é enviado quando falta binding. A auditoria e a geração genérica preservam seus contratos. | Implementado. |
| 3. Fases de skills | O transporte preparava apenas parecer ou autoria. | Segurança antes da carga dependente, gate de plano em mutação, terminal nas operações previstas, lote pelo escopo múltiplo e resultado antes de avançar. Entrada e hidratação carregadas quando solicitadas pela operação. Recálculo do contexto e digest após mudança de escopo. | MCP fase a fase, testes de dependência obrigatória ausente e orçamento, SDK e compilação do gateway. | Ausência de skills exigidas ou fases preparadas bloqueia. O gateway limita o total ao orçamento existente. | Implementado com evidência de integração por fixture. |
| 4. Interoperabilidade | A autorização territorial por papel não está ligada a um executor nativo que possa ser comprovado no bundle. | Manter `scoped_mutation: degraded` com o sandbox Codex somente leitura e as ferramentas restritas de Claude. O executor territorial existente pertence ao gateway e continua separado da configuração nativa. | Estrutura de TOML/YAML e testes do bundle; inspeção do Codex CLI instalado. | Codex herda a política da sessão pai. No Claude, `plan` e a lista de ferramentas restringem a superfície, sem validar `allowed_files` do plano para cada papel no bundle publicado. [Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents) · [Claude Code](https://code.claude.com/docs/en/sub-agents) | Mutação nativa degradada. |
| 5. Validação e encerramento | As evidências do commit anterior não exercitavam a omissão simultânea ou a raiz ausente. | Novas regressões, atualização da matriz e validação dos gates canônicos. | Estrutural: preflight, sincronização, JS e bundle. Componente: regra de fases, resolver e orçamento. Integração: MCP real via stdio, SDK com cliente simulado e gateway. | Execução real por agente e A/B não foram executados. Codex CLI detectado, Claude ausente no PATH e invocação de outros agentes vedada pelo usuário. | Revisão independente e conformidade formal pendentes. |

**Delta na matriz dos 31 aceites.** Os aceites 5, 6 e 7 ganham evidências de vínculo de fase e bloqueio por omissão de contexto. Os aceites 10 e 11 ganham recusa de módulo divergente e preservação de tarefas sem stack. Os aceites 14, 15, 16, 17 e 18 ganham a classificação da operação pelo despacho, controle de fases, preservação de Graph-First e regressões de receipts legados. Os aceites 22 e 23 mantêm geração nativa e mutação degradada. O aceite 24 inclui as regressões dos gates. Os aceites 25 a 27 continuam com a execução comportamental real ou comparação A/B pendentes. Os aceites 28 a 31 incluem as provas negativas, escopo do diff, vínculos e limitação da revisão independente. Para os demais aceites, permanece a evidência individual da matriz anterior. Os 15 perfis e o estado DRAFT foram preservados. A regularização de escopo identifica o delta aprovado no pedido, sem promoção de veredito ou registro fictício de revisão.

## Correção pontual final do PR #100

| Achado | Causa raiz | Correção | Teste | Evidência | Status |
| --- | --- | --- | --- | --- | --- |
| Terminal em tarefas de engenharia | A fase dependia de modos e nomes de etapa. O gateway também só autorizava comandos Git de leitura no caminho escopado. | A fase deriva da operação e do catálogo, usando a classificação de execução compartilhada. O gateway só autoriza verificações npm suportadas quando o comando consta da microtarefa no plano atestado, a etapa está aprovada e o SDK comprova sandbox estrito e diretório do módulo. O test-engineer só pode executar os testes autorizados. | Integração da ponte de permissão, atestação e política em testes. Smoke de npm build, lint, type-check, testes e dependências em fixture local. | Comando divergente, cadeia de shell, fase ausente, sandbox permissivo, caminho externo e papel incompatível foram bloqueados. Context Mode executável continua sem autorização neste caminho quando falta prova de sandbox territorial. | Corrigido no gateway para verificações npm atestadas. |
| Templates e estilos de frontend | A detecção inicial de contexto ignorava estilos e HTML quando eram os únicos alvos. | Considerar tipo de operação, workflow e evidências do módulo no escopo. Preservar resolução da stack e isenção de tarefa documental. | Fixtures de HTML externo e CSS/SCSS/SASS/LESS em módulo Angular com entrega de adapter, e negativas documentais. | O despacho encaminha as instructions Angular apenas ao módulo resolvido. Documentos sem evidência de implementação não exigem carga técnica. | Corrigido. |

**Delta dos aceites.** Os aceites 5 a 7 e 10 a 12 recebem evidência de fase e contexto obrigatório em alterações visuais de frontend. Os aceites 14 a 18 e 24 recebem regressões de verificação atestada, papéis, gates e canais equivalentes. Os aceites 22, 23 e 25 a 27 mantêm as limitações documentadas de mutação nativa e avaliação com agentes reais. Os aceites 28 a 31 recebem as novas provas negativas e o escopo desta correção. A validação local focada passou, assim como os comandos npm na fixture. Na suíte ampla do gateway houve uma falha intermitente de concorrência em publicação de conhecimento, que passou na reexecução isolada. O plano continua em DRAFT. Revisão independente e avaliação A/B real permanecem pendentes.


## Compatibilidade da atestação de verificação no PR #100

O gateway lê as microtarefas Markdown do template canônico de implementação. Ele vincula o ID da microtarefa e o papel de proprietário ao comando literal do bloco bash e aos alvos declarados. Todos os alvos devem constar do escopo da etapa Graph-First ainda pendente, estar no módulo técnico resolvido e passar pela allowlist do plano aprovado cujo SHA-256 foi atestado pelo operador. IDs duplicados, proprietários ambíguos e blocos com múltiplas linhas não concedem permissão de execução. Planos legados em YAML continuam sujeitos às regras existentes de atestação de arquivos. Para atestar comandos, a microtarefa precisa seguir o template Markdown.

| Papel | Comandos de verificação cobertos no gateway | Condições |
| --- | --- | --- |
| Developer | `npm run build`, `npm run lint`, `npm run type-check`, `npm run typecheck`, `npm run test`, `npm test` e `npm ls`. | Comando exato atestado, etapa aprovada com fase terminal e SDK com sandbox estrito e caminho resolvido no módulo. |
| Test-engineer | `npm run test` e `npm test`. | Mesmas condições, com a microtarefa atribuída ao test-engineer. |

Comandos de verificação como `python -m pytest`, Maven, Gradle e `dotnet test` ficam fora da allowlist atual do gateway, mesmo quando declarados em um plano. Essa cobertura depende do SDK nativo que fornece as provas de sandbox e diretório. Context Mode executável continua condicionado a prova territorial equivalente. A verificação não concede permissões de alteração de arquivos.

A regressão usa uma seção extraída do template canônico para exercitar a ponte de autorização do SDK, o armazenamento de sessão e a leitura da autoridade do operador. Cobre build npm, as demais variantes cobertas e rejeições por falta ou divergência do comando, proprietário, alvos, etapa, módulo, hash e sandbox. A evidência é de integração com uma solicitação SDK simulada. Execução por agente real, avaliação A/B e revisão independente permanecem pendentes.
