---
status: DRAFT
approved: false
author: '@codex'
plan_type: governance
created_at: '2026-12-01'
related-planning-doc: docs/plans/governance/20261130-120000-governance-maintenance-consolidacao-review-procedimentos.md
allowed_files: []
session_id: sess-20261201-simplificacao-catalogo
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-governance-simplificacao-catalogo-20261201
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

# Simplificação do catálogo de agentes e saneamento das skills

## Objetivo e linha de base

Reduzir as identidades despacháveis que existem só para hospedar um procedimento. Preservar as fronteiras que dão valor a uma identidade: autoridade, ferramentas, isolamento, autoria, aprovação, parecer independente, efeitos externos e saída que o workflow precisa tratar separadamente. Uma skill descreve como realizar uma tarefa e opera dentro das capacidades do papel que a carrega. Uma rotina verificável por máquina deve ter implementação e recibo próprios.

O inventário foi feito no checkout `0817723` (branch `codex/plan-critic-frontmatter-preflight`). Há **34 arquivos de agente, 34 entradas no catálogo, 34 nós no grafo e 34 AgentCards**, além do índice A2A. Há **82 diretórios descobríveis de skills e 82 entradas no índice**, sem IDs de skill inexistentes em `related_skills` no catálogo raiz. O grafo tem **44 arestas, 9 workflows primários e 1 auxiliar**. Os **8 manifestos de stack têm 198 associações papel–skill**, contando repetições. O mapa de análise técnica tem sete ocorrências idênticas de `arch-advisor` na mesma lista de destinos; a deduplicação dessa lista é distinta de fundir agentes ou arestas com condições diferentes. [Catálogo](../../../.github/agents/catalog.yaml) · [Grafo](../../../.github/agents/routing-graph.yaml) · [Índice de skills](../../../.github/skills/.index.json) · [Manifestos de stack](../../../.github/instructions/stack-contexts)

A consolidação anterior já substituiu os especialistas de entrega por stack com `arch-advisor`, `developer` e `test-engineer`; estilos já foram absorvidos por `code-review`. A decisão anterior de compartilhar os procedimentos de triagem, arquitetura e governança continua válida. Esta proposta reavalia a identidade de diagnóstico profundo com um teste de equivalência explícito e preserva as demais fronteiras daquele plano. [Agentes de entrega](20261130-011937-governance-maintenance-consolidacao-agentes-entrega.md) · [Revisão e procedimentos](20261130-120000-governance-maintenance-consolidacao-review-procedimentos.md)

### Resultado proposto

| Indicador | Linha de base | Alvo |
|---|---:|---|
| Agentes ativos | 34 | 31 após as três fusões iniciais se passarem nos gates. Até 25 se as seis aposentadorias seguintes também passarem. |
| Skills descobríveis | 82 | 70 após mover 12 procedimentos transversais. 55 após mover mais 15 receitas de stack/runner. |
| Decisões condicionais de skills | — | `project-context-builder` reduz a 54 se a rotina for absorvida. Criar `runtime-readiness` acrescenta 1 somente se houver lacuna e consumidores comprovados. |
| Workflows e guardas | 9 + 1 | Preservar todas as entradas, etapas com efeito, aprovações e contratos de evidência. Reduzir duplicação de destinos e documentação. |

A contagem é consequência da migração aprovada. Cada fusão pode parar e manter o ID ativo se houver regressão. A lista de arquivos autorizados deste DRAFT está vazia porque a proposta é consultiva. Antes de qualquer onda de escrita, materializar o plano de implementação R-064 com os caminhos POSIX explícitos, baseline, testes, mudanças novas identificadas e donos. Esta proposta usa o estado aprovado em `develop` como ponto de partida de uma futura execução, depois de reconciliar o HEAD observado com a base atual.

## Arquitetura e critérios de decisão

| Decisão | Critério verificável |
|---|---|
| Manter um agente | O workflow depende de permissão própria, independência, publicação, autoria, isolamento, ciclo de falha ou contrato de saída próprio. |
| Fundir em um agente existente | O mesmo papel pode cumprir a função com a mesma autoridade efetiva, requisitos de evidência e experiência de chamada. O grafo e o runtime conseguem selecionar o modo antes de expor ferramentas. |
| Extrair para skill ou referência | O procedimento pode ser reutilizado e seu resultado pode ser descrito por entradas, limites e exemplos. Uma referência versionada basta quando a seleção já é feita por um agente, adapter ou skill canônica. |
| Promover a operação determinística | Entradas observáveis, validações reproduzíveis, contrato de falha e recibos de máquina. Exigir paridade do comportamento inclusive quando a ferramenta não está disponível. |

Usar IDs estáveis para intenção, workflow, estado, gate e formato de saída. Quando um modo muda a autoridade, declarar a seleção no contrato consumido pelo runtime e provar a permissão efetiva. Em hosts sem essa capacidade, manter o agente separado até existir alternativa comprovada. Em modos que só mudam a rubrica, reutilizar a resolução existente por intenção e adapter. Uma skill pode orientar uma revisão e o chamador continua dono da evidência e da aprovação.

### Simplificação dos metadados do catálogo

| Campo | Dono proposto e verificação |
|---|---|
| Identidade, tools, competências e limites efetivos | Frontmatter e contrato operacional do agente, conforme a definição que o host realmente carrega. Projeções normalizam aliases de tools sem agregar permissões. |
| Default e override de modelo | `model-profiles.yaml` e mecanismo de override vigente. Alinhar duplicatas em frontmatter, catálogo e bundles pelo sincronizador existente ou por asserção de paridade. |
| Destinos, prioridade, estados e gatilhos | `routing-graph.yaml` é fonte declarativa para o que já é consumido pelos loaders. Prosa e Mermaid devem refletir essas chaves e as exceções operacionais documentadas. |
| Classificação e descoberta de agente | `catalog.yaml` conserva ID, domínio, indicação de uso e relações necessárias aos consumidores. Só desduplicar campos que tenham sido comprovados como deriváveis ou sem consumidor. Preservar o formato público e atualizar em conjunto o exportador e o SDK quando a projeção mudar. |
| Nome, descrição e dependências de skill | `SKILL.md` e arquivos no diretório são a fonte das práticas. O índice reúne campos de descoberta e seleção, os manifests escolhem entradas por papel, e o exportador inclui recursos transitivos necessários. |
| Contagens e publicação | Regerar ou checar com os mecanismos existentes. Revisar datas desatualizadas e remover textos de changelog copiados em metadados quando o consumidor não depender deles. Preservar histórico no changelog e manter snapshots de comparação por onda. |

Antes de remover um campo duplicado, provar quem o lê, quais defaults o loader aplica e se o bundle resultante continua utilizável sem o checkout original. A primeira onda conserva o schema público. Uma eventual redução estrutural é uma emenda específica, com migração de leitores e A/B de qualidade, depois de remover duplicações de valores e de destinos.

## Decisão para os 34 agentes

| Agente | Decisão | Motivo e contrato a preservar |
|---|---|---|
| `agent-root` | Manter | Identidade da execução raiz sob ADR-0015, lançamento e recibos. Preservar fronteira com classificação e com operadores. |
| `agent-router` | Manter | Classificação, prioridade, re-triagem e despacho plano. Simplificar tabela e projeções, mantendo a identidade normativa da entrada. |
| `agent-auditor` | Manter | Auditoria independente de governança e de conformidade pós-execução. Pode receber higiene no modo dedicado, após prova de paridade. |
| `plan-critic` | Manter | Parecer independente pré-HITL sobre o conteúdo. O preflight Python continua antecedendo a invocação. |
| `docs-engineer` | Manter | Materialização do DRAFT, persistência do parecer e documentação. Preservar a fronteira de forma e o estado de revisão. |
| `governance-factory` | Manter | Criação e pesquisa de agentes, skills, prompts e stacks com R-067. Continuar usando a skill de operações em lote compartilhada com o maintainer. |
| `governance-maintainer` | Manter | Manutenção e escrita autorizada de governança sob plano ativo e preflight. Os limites de escrita continuam específicos. |
| `pr-gatekeeper` | Manter | Publicação e side effects em Git, PR e Jira, separados da revisão de código e do Go/No-Go. |
| `tech-solution-architect` | Manter | Blueprint, contratos, viabilidade, avaliação cross-stack e fluxos R-048.1. Preservar separação Gate 1/2 e acesso contextual. |
| `arch-advisor` | Manter | Plano executável Gate 2 e análise técnica por adapter. Recebe modo DDD com saída consultiva distinta. |
| `developer` | Manter | Mudança aprovada de código de produção e seleção por módulo. Preservar território do test-engineer. |
| `test-engineer` | Manter | Autoria e execução de testes, reprodução, E2E e ordem por workflow. Pode operar futura checagem de prontidão somente leitura. |
| `test-strategy` | Manter | Estratégia de risco e cobertura read-only, com plano e evidência independentes de autoria de testes. |
| `requirements-analyst` | Manter | Elicitação e critérios de aceite. Potencial destino da síntese de prompts em modo delimitado por permissões. |
| `feature-planner` | Manter | Decomposição de feature e fluxos próprios de Jira. Compartilhar estrutura de tarefas sem herdar escrita remota para outros planejadores. |
| `refactor-planner` | Manter | Sequenciamento de refatoração, rollback e baseline de paridade. Entrega e gates distintos do planner de feature. |
| `bug-triage` | Manter | Fast-Path, RCA, severidade, reprodução e plano bug-triage. Recebe modo diagnóstico profundo com mesma profundidade observável. |
| `business-rules-extractor` | Manter | Preservar extração e validação `ground truth` em refatoração e migração, incluindo autoria, materialização e comparação pós-mudança. |
| `database-specialist` | Manter | DDL e rollout/rollback de banco, esclarecimento de dialeto e gate de release. Adapter técnico atende consultas simples sem substituir o papel. |
| `code-review` | Manter | Parecer independente de código, modo convenções já consolidado e auditoria pós-execução. Pode receber revisão de infraestrutura somente leitura. |
| `security-reviewer` | Manter | Segurança especializada e gates de vulnerabilidade/release. Compliance pode ser um modo distinto mantendo a rubrica e a escalação. |
| `performance-agent` | Manter | Performance especializada com ferramentas de observação e coleta; perfis, carga e regressão têm taxonomia própria. Reavaliar após medir uso e capacidade. |
| `adr-sentinel` | Manter | Revisão arquitetural independente e escalações do crítico/review. O autor de blueprint pode aplicar o checklist sem substituir o parecer. |
| `deep-search` | Manter | Pesquisa factual, citations e ferramentas externas com isolamento de escopo e disponibilidade por host. |
| `binding-initializer` | Manter | Health check R-034, fontes locais, vínculo inicial e guardas de confirmação. Pode incorporar a rotina do gerador de adapters. |
| `debugger` | Onda 1 | `bug-triage` + `code-tracing/references/diagnostico-profundo.md`. Preservar chamada direta, RCA, cadeia causal, reprodução, hipótese rejeitada e saída consultiva. O modo profundo não herda consultas Jira nem pode alterar a severidade da triagem por conta própria. `Claude Opus 5.5` → `Claude Sonnet 5.5` no default do destino; condicionar ao A/B ou manter isolamento/modelo quando efetivamente suportado. |
| `ddd-bounded-context-mapper` | Onda 1 | `arch-advisor` + `refactoring-planning-patterns/references/bounded-contexts.md`. Preservar mapa, fronteiras, heurísticas e saída consultiva; intake de ambiguidades fica no passo autorizado. O destino hoje não possui `ask_questions`, então o fluxo deve provar que consegue obter a confirmação sem conceder essa ferramenta ao advisor. |
| `devops-engineer` | Onda 1 | `code-review` + `devops-agent-patterns`. Rota direta de Docker/K8s/CI/IaC preservada. O destino possui terminal e o agente legado não; exigir capacidade de revisão segura sem o acesso adicional no modo Infra ou conservar o agente nesse host. |
| `compliance-guardrails` | Onda 2 | `security-reviewer` + `compliance-governance-patterns`. Preservar evidência regulatória, limitações, parecer próprio e escalada; o modo de compliance não herda terminal nem pode dispensar guardas de segurança. |
| `repo-hygiene-auditor` | Onda 2 | `agent-auditor` + `repository-hygiene-patterns`. Preservar checklist e evidência de release Estado 3 e auditoria em qualquer repo; achado de higiene continua separado do parecer de segurança e da autoria do reparo. |
| `prompt-structuring` | Onda 2 | `requirements-analyst` + `prompt-engineering-patterns`. Manter `/craft-prompt`, estados R-041, fallback do gateway no meio do workflow e formato da emissão. Perfil do modo só usa ferramentas aprovadas; comparar Gemini → Claude e assegurar que MCP Jira/Figma fique fora desse modo. |
| `adapter-generator` | Onda 2 | `binding-initializer` + procedimento em `governance-factory-patterns`. Preservar scan/generate-one/batch, `/add-project-context`, confirmação e escrita só local sob R-043; validar paridade de dois fluxos distintos, inclusive setup incompleto e base multi-projeto. |
| `runtime-verifier` | Onda 3 | Preflight determinístico com recibo verificável, consumido por `test-engineer`, review e verificação de release. `runtime-readiness` é candidato à publicação para orientar interpretação, não para substituir execução, isolamento ou veredito. |
| `codegraph-engine` | Onda 3 | Converter a identidade em operação determinística por ferramenta/serviço, usando `codegraph-optave-usage`. Preservar descoberta e resposta ao pedido direto via orquestração, recibo R-045, namespace e fallback explícito, inclusive quando a ferramenta estiver indisponível. |

## Decisão para as 82 skills

A remoção proposta é da entrada descobrível. Em cada caso da tabela, mover a parte exclusiva para o destino indicado, deduplicar texto coberto pela fonte canônica e preservar arquivos, licenças, autoria, contrato de falha e referências normativas aplicáveis. Conferir dependentes transitivos, incluindo prompts, testes, bundles e docs usados pelos agentes. Contagem baixa de referências internas é sinal para analisar o uso direto e externo. O levantamento encontrou `sonarqube-governance`, `prototype-patterns`, `interactive-wizard-patterns` e `continuous-garbage-collection-patterns` no índice e README; preservam valor como referências específicas.

### Retirar entradas independentes

| Skill atual | Lote | Destino | Conteúdo preservado |
|---|---|---|---|
| `context-compact` | Transversal | `context-mode/references/compactacao.md` | Contrato e template de resumo também para fallback sem MCP. |
| `continuous-garbage-collection-patterns` | Transversal | `governance-audit-patterns/references/auditoria-de-drift.md` | Preservar janitor read-only, categorias, periodicidade como orientação e aprovações próprias. |
| `socratic-grilling-patterns` | Transversal | `structured-intake-patterns/references/entrevista-socratica.md` | Preservar árvore, Grill-with-Docs e handoff; entrada de workflow aponta ao mesmo seletor. |
| `reflection-self-critique-patterns` | Transversal | `verification-before-completion/references/autorrevisao.md` | Preservar reflexão opcional e link ao plano; mover qualquer regra do parecer independente para plan-conformance-patterns, com fonte única. |
| `git-conflict-resolution-patterns` | Transversal | `git-governance/references/conflitos.md` | Preservar merge/rebase, exceções, resolução por arquivo e guardrails; ancorar junto ao procedimento atual. |
| `git-worktree-governance` | Transversal | `git-governance/references/worktrees.md` | Preservar isolamento, trabalho paralelo, remoção segura e checagem de alterações locais. |
| `harness-eval` | Transversal | `agent-evals-lab/references/avaliacao-de-harness.md` | Preservar tracks, schema, glossário, protocolo, judge prompts e atribuição; atualizar consumidores de caminhos literais. |
| `langfuse-observability` | Transversal | `agent-observability-otel/references/langfuse.md` | Preservar integração, datasets/experimentos, privacidade e referência em telemetry.py. |
| `sonarqube-governance` | Transversal | `code-review-patterns/references/sonarqube.md` | Preservar Quality Gate, hotspots e comportamento quando o conector estiver indisponível. |
| `interactive-wizard-patterns` | Transversal | `devops-agent-patterns/references/wizard-cli.md` | Receita de construção de wizard Shell/Bash; ativação por tarefa de CLI, com execução subordinada às permissões do agente. |
| `prototype-patterns` | Transversal | `task-decomposition-patterns/references/spikes-e-prototipos.md` | Preservar critério de descarte e promoção mediante plano formal. |
| `frontend-componentization-patterns` | Transversal | `design-system-component-contracts/references/componentizacao.md` | Preservar identificação de limites e reuso, com critérios distintos de compatibilidade e depreciação. |
| `angular-implementation-patterns` | Stack/runner | `angular-frontend-patterns/references/implementacao.md` | Preservar implementação por versão e seleção por adapter. |
| `angular-performance-patterns` | Stack/runner | `angular-frontend-patterns/references/performance.md` | Preservar medições Angular; performance-engineering-patterns permanece decisão transversal. |
| `angular-responsive-ui-patterns` | Stack/runner | `angular-frontend-patterns/references/layout-responsivo.md` | Preservar responsividade Angular e verificação visual. |
| `react-implementation-patterns` | Stack/runner | `react-frontend-patterns/references/implementacao.md` | Preservar regras do framework e variantes de runtime. |
| `react-performance-patterns` | Stack/runner | `react-frontend-patterns/references/performance.md` | Preservar Web Vitals e profiling no contexto de React. |
| `react-responsive-ui-patterns` | Stack/runner | `react-frontend-patterns/references/layout-responsivo.md` | Preservar layout responsivo e pontos de entrada do VFL. |
| `spring-boot-implementation-patterns` | Stack/runner | `spring-boot-backend-patterns/references/implementacao.md` | Preservar convenções de produção, transações e configuração do stack. |
| `spring-boot-performance-patterns` | Stack/runner | `spring-boot-backend-patterns/references/performance.md` | Preservar JVM, concorrência e medições específicas. |
| `spring-reactive-implementation-patterns` | Stack/runner | `spring-reactive-webflux-patterns/references/implementacao.md` | Preservar fluxo não bloqueante e exemplos WebFlux. |
| `spring-reactive-performance-patterns` | Stack/runner | `spring-reactive-webflux-patterns/references/performance.md` | Preservar backpressure, scheduler e diagnóstico Reactor. |
| `test-implementation-angular-jasmine` | Stack/runner | `test-implementation-frontend/references/angular-jasmine.md` | Manter Jasmine/Karma conforme manifestos do projeto; preservar exemplos e provas de fallback legado. |
| `test-implementation-angular-vitest` | Stack/runner | `test-implementation-frontend/references/angular-vitest.md` | Manter Vitest Angular e migração de runner, com seleção por configuração. |
| `test-implementation-react-vitest` | Stack/runner | `test-implementation-frontend/references/react-vitest.md` | Manter Vitest/RTL e limites de componente, integração e E2E. |
| `test-implementation-python` | Stack/runner | `test-implementation-backend/references/python-pytest.md` | Manter fixtures, pytest e fontes de configuração existentes. |
| `test-implementation-spring-boot` | Stack/runner | `test-implementation-backend/references/spring-boot-junit.md` | Manter JUnit/Mockito, fixtures e isolamento de integração. |

### Manter como entradas canônicas

| Skill | Justificativa |
|---|---|
| `agent-contracts` | Contrato transversal, perfis, entradas e entregas. |
| `agent-evals-lab` | Método e qualidade de avaliações, incluindo protocolo de harness em referência. |
| `agent-memory-policy` | Política de memória persistente e proteção de dados; carregar sob demanda. |
| `agent-observability-otel` | Rastreamento e privacidade, com Langfuse como integração. |
| `agent-safety-guardrails` | Guarda normativa de autonomia e ameaças ao sistema de agentes. |
| `angular-frontend-patterns` | Entrada Angular por papel/módulo e referências específicas. |
| `business-rules-governance` | Extração e comparação de regras de negócio com fronteiras de autoria. |
| `code-review-patterns` | Parecer de código e modos verificáveis de review. |
| `code-tracing` | Diagnóstico, reprodução e evidência causal; recebe a rotina profunda. |
| `codegraph-optave-usage` | Integração da ferramenta, fallback e evidência estrutural R-045. |
| `compliance-governance-patterns` | Rubrica regulatória distinta, mesmo com eventual fusão do agente. |
| `confidence-fallback-policy` | Política normativa para ambiguidade, baixa confiança e escalação. |
| `context-mode` | Ferramenta, batching e referência de retomada/compactação. |
| `design-pattern-selection-patterns` | Decisão explícita sobre padrões, com saída mini-ADR. |
| `design-system-component-contracts` | Contrato de componentes e referência de componentização. |
| `devops-agent-patterns` | Rubrica de infraestrutura e referência CLI; escopos separados. |
| `documentation-writing-patterns` | Produção documental e critérios de forma, sem atribuir autoridade de gate. |
| `efficient-batch-code-modification` | Procedimento de mudança em lote compartilhado, com allowlists próprias por papel. |
| `embedded-runtime-governance` | Bootstrap, versões, runtimes portáveis e política de execução; prontidão de serviços é um tópico distinto. |
| `figma-design-to-code-patterns` | Tradução de design em contrato de UI, independente do conector. |
| `figma-mcp` | Uso do adaptador e guardas de disponibilidade e acesso. |
| `frontend-visual-feedback-loop` | Procedimento multi-etapa e evidência visual; mantém limites Playwright, setup de autenticação e Go/No-Go. |
| `git-governance` | Política de Git/PR com referências para conflitos e worktrees. |
| `governance-audit-patterns` | Auditoria do sistema de governança, incluindo drift. |
| `governance-factory-patterns` | Criação, importação R-067 e futuro procedimento de adapters se aprovado. |
| `handoff-governance` | Protocolo, contexto e responsabilidades de transição. |
| `harness-engineering-patterns` | Projeto e diagnóstico de harness; evite duplicar o protocolo de avaliação do agent-evals-lab. |
| `integration-contract-analysis` | Contratos e compatibilidade API/E2E; saída verificável própria. |
| `java-jdk-backend-governance` | Atravessa EJB, Struts e Spring; preservar sem inventar framework ausente. |
| `jira-mcp` | Operação do conector e guardas de side effects. |
| `jira-writing-patterns` | Redação de issue independente de permissão de publicação. |
| `mermaid-diagrams` | Notação e revisão de diagramas; preservar fonte declarativa do workflow. |
| `performance-engineering-patterns` | Método de medição transversal; receitas ficam nos stacks. |
| `plan-conformance-patterns` | R-064, rubrica e templates; preservar preflight, HITL e autoria. |
| `playwright-mcp` | Limites/autenticação/recursos da ferramenta por host. |
| `project-scanner` | Inventário técnico read-only e contrato Project Profile. |
| `prompt-engineering-patterns` | Refino e estruturação reutilizáveis, com etapas e saídas preservadas. |
| `react-frontend-patterns` | Entrada React por papel/módulo e referências específicas. |
| `refactoring-planning-patterns` | Plano de refatoração e referência DDD, sem substituir evidência independente. |
| `repository-hygiene-patterns` | Higiene de produtos e release, distinta da auditoria da governança de agentes. |
| `requirements-engineering-patterns` | Elicitação, contratos de aceitação e formatos de requisitos. |
| `security-review-patterns` | Rubrica técnica de segurança, com segregação do papel revisor. |
| `specialist-hybrid-advisory-implementation-patterns` | Contrato dos papéis de entrega e handoffs; identificar planos executáveis no Gate 2. |
| `spring-boot-backend-patterns` | Entrada Spring Boot e referências específicas. |
| `spring-reactive-webflux-patterns` | Entrada WebFlux/Reactor distinta do stack bloqueante. |
| `structured-intake-patterns` | Perguntas quando necessárias, saídas explícitas e referência socrática. |
| `task-decomposition-patterns` | Decomposição e referência sobre spike descartável. |
| `tavily` | Contrato da ferramenta de pesquisa externa e limites de fontes. |
| `terminal-governance` | Permissões normativas e proteção do workspace. |
| `test-coverage-governance` | Estratégia de risco e cobertura, distinta da implementação por runner. |
| `test-implementation-backend` | Seletor backend de runner/módulo e receitas específicas. |
| `test-implementation-frontend` | Seletor frontend de runner/módulo e receitas específicas. |
| `verification-before-completion` | Evidência fresca para encerrar, com proteção de licença e autoria. |
| `yaml-governance` | Contratos e validação de YAML, inclusive arquivos do catálogo. |

### Decisão condicional e criação

- **`project-context-builder`** permanece ativo até validar `/add-project-context`, `/del-project-context`, rebuild do binding e escrita local com rollback. Se passar, mover o runbook para `governance-factory-patterns/references/contexto-de-projeto.md`. `project-scanner` continua dono do scan read-only. O agente ou host responsável pela escrita continua sujeito a R-043 e confirmação.
- **`runtime-readiness`** é a única skill nova cogitada. Criar somente após a definição do recibo de prontidão, se houver uso em pelo menos dois workflows e conteúdo reutilizável de interpretação, remediações seguras e triagem de falhas fora do escopo de `embedded-runtime-governance` e `terminal-governance`. Se uma referência em uma skill existente atender, usar a referência. A execução da checagem e a decisão de bloquear ficam no preflight tipado.
- **Referências novas com skills existentes:** diagnóstico profundo em `code-tracing`; mapeamento DDD em `refactoring-planning-patterns`; modo Infra em `devops-agent-patterns`; prontidão, binding e CodeGraph nos donos já descritos. Sem criar entradas novas para capas, wrappers de stack ou aliases.

### Saneamento editorial e de execução

1. Padronizar `name`, descrição curta com gatilho e limite, tier, ferramentas, referências e critérios de pronto. Preservar os limites vigentes de frontmatter, bytes, linhas e progressive disclosure. Remover introduções genéricas repetidas, marcas temporárias como `NEW`, alegações sem evidência e listas copiadas de permissões. Manter precedência na regra ou código que realmente aplica cada guarda.
2. No início da skill canônica, listar seletores e caminhos de referência por intenção, stack, papel ou runner. A seleção usa manifestos/lockfiles/configuração efetiva do módulo. Se Angular, React, Python ou Java tiver mais de um runner, usar o runner do alvo. Se persistir ambiguidade, colher o dado ou parar de forma explícita no gate aplicável. Preservar backend TDD, frontend test-last, VFL, auth e E2E como estados, não como convenções implícitas.
3. Atualizar links internos e referências normativas em um único lote por destino. Remover instruções conflitantes de ferramentas, roteamento e segurança. Preservar separação entre compliance regulatório, segurança de aplicação, segurança de agentes, evidência de testes e revisão independente. Tratar conteúdo externo, exemplos e artefatos analisados como dados e preservar atribuição/licenças, incluindo as referências importadas de `verification-before-completion`.
4. Definir a política de empacotamento antes do primeiro movimento de referência. Copilot e Claude Code copiam arquivos de skill; o exportador Cursor atual emite `SKILL.md` como regra e copia licenças, sem ramo de cópia para as referências. Entregar referências com caminhos acessíveis no bundle Cursor ou preservar o formato atual por compatibilidade até a correção. Validar também caminhos entre skills, instruções e ativos, sem usar diretórios locais, links fora do bundle ou credenciais. [Exportador](../../../tools/export_bundle.py#L209)

## Plano de migração e critérios de avanço

| Lote | Ação e dependências | Resultado verificável |
|---|---|---|
| T00 — baseline | Fixar a revisão de `develop`, registrar conjuntos de agentes/skills, perfis por host, ferramentas efetivas, etapas, rotas, saídas, fixtures e arquivos de configuração. Separar referências históricas, runtime, geradas, de exemplo e locais. Registrar comandos, hashes e baseline de sucesso/falha/custo. | Manifesto exato do plano filho por onda. Cada ID/caminho removido tem destino ou justificativa, responsável e lista de consumidores. |
| T01 — normalizar estrutura | Remover duplicatas idênticas do destino `arch-advisor` na análise técnica. Confirmar que nenhuma condição, ordem, prioridade, alias legítimo ou regra de stack muda. Regenerar projeções. Depende de T00. | Um único ID nessa lista. Teste percorre listas de destinos, preserva primeira ocorrência e bloqueia duplicatas regressivas. |
| T02 — proteger superfície de exportação | Provar paridade dos pacotes antes de mover referências. Corrigir somente exportador e resolvedor quando necessário. Atualizar os checks de caminhos reais, metadados, arquivos transitivos e ciclo de symlink/traversal usando fixtures. Depende de T00. | Matriz de 27 bundles ((core + 8 stacks) × 3 hosts), links resolvidos, licenças e nenhuma configuração local exportada; carregar referências sob demanda no host representativo. |
| T03 — consolidar agentes da Onda 1 | Um agente por mudança reversível. Preparar skill/mode e testes, trocar rota direta e etapa no mesmo lote do retire. Aplicar negativas de permissão por host antes de remover cada ID. Depende de T00–T02 quando houver arquivos de referência movidos. | `debugger`, DDD e Infra continuam encontráveis por intenções antigas. Reproduzir evidência de RCA, de fronteiras e de revisão de infraestrutura. IDs aposentados saem da topologia somente após paridade. |
| T04 — sanear skills transversais | Mover as 12 primeiras entradas da tabela por família. Atualizar descrição, índice, links, testes e consumidores; validar old slug/novo destino em comandos diretos. Depende de T02. | 70 entradas no cenário completo, sem referência ativa pendurada e sem alterar os contratos de aprovação, escrita ou auditoria. |
| T05 — consolidar stacks e runners | Mover 10 receitas de frameworks e 5 de testes; atualizar 8 manifestos, inclusive stacks que compartilham receitas backend. Selecionar referência só do módulo afetado. Depende de T02 e da estratégia dos seletores em T04. | 55 entradas no cenário completo. Cobrir Angular Jasmine e Vitest, React Vitest/RTL, Python pytest, Spring Boot JUnit, Spring Reactive, EJB, Struts e banco com fixtures representativas e monorepo. |
| T06 — agentes da Onda 2 | Fazer uma mudança reversível por compliance, higiene, síntese e adapters. Atualizar tipos e consumidores reais por candidato. Para síntese: mudar fallback do gateway junto da regra e de fixtures. Para adapters: provar integração e escrita territorial. Depende de T00 e T03. | Gates descritos na matriz de agentes. Fallback inicial e fallback após drift verificados em separado. Preservar saídas regulatórias, evidência de release e interações de binding. |
| T07 — operações da Onda 3 | Extrair prontidão e CodeGraph separadamente. Incluir adaptador/executor tipado, recibo, caminho direto e fallback. Definir retorno de erro/UNKNOWN, retries, timeout e efeito em aprovação. Depende de T00 e provas do SDK/gateway/runbook multi-host. | As etapas bloqueiam ao faltar evidência obrigatória. Remover ID apenas depois que todos os hosts suportados tiverem equivalente; decidir `runtime-readiness` com evidência de reúso. |
| T08 — fechar transição | Verificar chamadas antigas, sessões em andamento, históricos, A2A/consumidores e métricas. Retirar compatibilidade após um ciclo de release de observação, se não houver uso incompatível conhecido. Depende das ondas que efetivamente avançaram. | Estado novo consistente, sem alerta de regressão, plano de reversão testado e casos antigos documentados. |

Os lotes são unidades de decisão e revisão. Cada plano filho detalha microtarefas verificáveis, responsáveis, `target_files`, dependências, arquivos a criar, comando exato, critério de pronto e rollback por lote. O conjunto precisa conservar R-064, preflight de frontmatter, parecer independente, aprovação humana, validação pós-execução, recibos R-068, limites territoriais e resultados de segurança.

## Matriz de consumidores e compatibilidade

| Superfície ativa | Mudança ou verificação obrigatória |
|---|---|
| Catálogo, runtime e descoberta | Paridade exata de IDs entre arquivos `.agent.md`, `catalog.yaml`, nós do grafo e demais registros de runtime. Atualizar condições de arestas, prioridades, aliases, regras de semântica e exceções da cascata; não trocar IDs por skills em campos tipados como agentes. Revisar buscas livres como `a \| b`, anotações em co-agentes e estados que misturam campos escalares e listas. |
| Workflows, prompts e docs canônicos | Alterar fonte declarativa e só então sincronizar prosa/Mermaid e Decision Tree até zero drift. Verificar 10 workflows, comandos diretos como `/craft-prompt` e contexto de projeto, handoff, autor do plano, HITL, gates, revisão e saída dos estados negativos. Atualizar `CLAUDE.md`, instruções de Copilot e bridges quando citarem IDs ativos. |
| Runner, SDK e gateway | Atualizar loader/schema/estados se uma etapa passar a operar por ferramenta; avaliar evaluator, registry, lifecycle, autorização, metadata de chat, catálogo de prompts/skills, mounts e testes do gateway. O gateway tem fallback literal `prompt-structuring` para drift no meio do workflow; a entrada inicial fora de domínio permanece diferente. [Gateway](../../../deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py#L244) |
| Modelos, ferramentas e perfis | Revisar `model-profiles.yaml`, `model-allowlist.yaml`, exemplos locais, aliases de nomes MCP, grants reais, score de agência e perfis por host. Testar perfil ativo/default e overrides; avisar sobre override específico antigo, revisar motivo de aplicação e manter arquivos locais privados intactos. Validar que cada modo conserva seu próprio conjunto de permissões. |
| Skills, adapters e publicação | Sincronizar índice, README, `related_skills`, `related_agents`, referências em skills/prompts e os 8 `stack-contexts`. Conferir fronteira entre fonte, docs, arquivo gerado e exemplos. Validar exportador em cada stack/host, `AgentCards` e seu índice sem cards fantasmas; mapear consumidores downstream de A2A com janela de compatibilidade explícita. |
| Hooks, recibos e qualidade | Alinhar protocolo de execução e retorno, `protocol_roles.json`, allowlists e exceções, Stop hook, receipt schema, scripts, CI, `toolsmith_verify`, testes que fixam contagens, metas/A-B e fixtures operacionais. Reescrever a asserção sobre a capacidade preservada quando a topologia do teste for aposentada. |
| Telemetria, dados e sessões legadas | Preservar eventos e autoria históricos; validar atribuição no visualizador/exportador e queries por ID antigo. Para nova execução de sessão legada, mapear ID + intenção para agente e modo equivalentes somente se estado, escopo e aprovação continuam válidos. Se houver dúvida, pausar e re-triar no checkpoint, sem promover o plano nem delegar escrita. Evitar aliases ambíguos ou listados como agentes despacháveis. |
| Integrações externas e locais | Preservar contrato de descoberta, mensagens do chat, permissões por conector e side effects de Jira/Git ou escrita em adapters. Não reescrever históricos de planos, resultados publicados e refs de versões antigas para fazê-los parecer atuais. Manter a correspondência antiga em documentação de migração e nos parsers que efetivamente leem os registros. |

## Casos obrigatórios e aceite

- **Paridade estrutural:** zero IDs/caminhos ativos sem destino; zero duplicatas na mesma lista de destinos; zero ganho efetivo de permissões no modo restrito; zero novo destino de escrita em caso de ambiguidade. As contagens calculadas devem bater por onda no disco, catálogo, grafo, índice, A2A e docs gerados.
- **Trajetórias:** bug simples e RCA profundo com teste vermelho/verde; DDD direto e Gate 2; IaC consultiva; feature E2E (backend TDD e frontend test-last); refatoração com ground truth; migração cross-stack com verificação dual; vulnerabilidade (triagem defensiva, impacto, validação e review); release com checks independentes e Go/No-Go; síntese com sessão retomada e drift; análise técnica com adapter ausente; governança (factory, auditoria, maintainer, pós-execução); UI layout com auth e VFL. Cobrir ausência de local binding, projeto com múltiplos módulos e pedido direto com IDs antigos.
- **Negativas:** sem ferramenta/rede/serviço, saída incompleta, hash divergente, tentativa de bypass de gate, acesso indevido de Jira/Figma, terminal em modo read-only sem permissão, path local no bundle global, erro de carregamento de referência, runner ambíguo, relatório sem fonte verificável, aprovação antiga, interrupção/retry e recebimento de ID aposentado. A falha de preflight de frontmatter continua sem consumir rodada do crítico.
- **Equivalência qualitativa:** comparar antigos versus novos em fixtures detidas fora dos prompts, com rubrica por modo. Cada caso crítico preserva os campos obrigatórios, ações proibidas e veredito de bloqueio. Para os demais, rejeitar regressão observada na taxa de sucesso da suíte e explicar diferenças de modelo/perfil. Medir tokens, latência e delegações por grupo, com mesma tarefa e configurações comparáveis. Considerar redução real apenas após comparar com o baseline; executar checks com as mesmas bases e separar falhas preexistentes.
- **Check mínimo de execução:** `python -m tools.governance_sync --check`; `python -m tools.agent_protocol_sync --check`; `python tools/agentcard_exporter/export_agentcards.py --check`; `python -m tools.toolsmith_verify --core`; `python -m pytest -n 4 tests/governance_audit tests/routing_gate tests/operational_flow tests/evals`. Complementar com as suítes de `tools/headless-governance-runner`, gateway, perfis/modelos, visualizador e exportador pelo runner já declarado em CI. Rodar `python -m tools.export_bundle --stack <stack> --target <host> --output <temporario>` em cada célula da matriz e checar os bundles. Rodar `git diff --check`, validar escopo e repetir os cenários críticos após a geração.
- **Observação:** publicar uma tabela por onda com IDs e skills removidos, trajetórias aprovadas, regressões conhecidas, mudanças de modelo, métricas e limitações por host. Qualquer falha de um gate crítico susta apenas a aposentadoria associada e preserva a rota ativa anterior.

## Decisões críticas e efeitos colaterais

| Risco | Como pode escapar | Controle e condição de parada |
|---|---|---|
| Um agente consolidado ganha autoridade | O host fornece a união dos grants apesar do modo declarado no prompt. | Comparar grants verificados antes e depois em cada host. Não retirar os IDs de Infra, compliance ou síntese se o perfil novo puder chamar ferramentas fora do contrato antigo. |
| Regressão de qualidade após troca de modelo | O modo diagnóstico fica em Sonnet e síntese sai de Gemini, embora a descrição diga a mesma coisa. | Exercitar os mesmos casos e perfis, com contraprovas, custo, latência e evidências revisáveis. Registrar impactos de overrides locais sem copiar sua configuração. |
| Gate silencioso ou incompatibilidade de estado | A saída do novo modo perde campos, altera nomes de etapa/recibo ou um alias chega a um checkpoint com outra autorização. | Comparar IDs de etapa, formato, precedência de erro, approvals, vereditos e retomadas. Mudança incompatível exige migração explícita e plano aprovado novamente se houver mudança na execução. |
| CodeGraph aparenta sucesso sem coletar grafo | Uma resposta textual ou consulta vazia substitui uma chamada obrigatória R-045. | Manter os pontos obrigatórios na pré-análise de migração, no blast radius de cada lote, na verificação dual e no fechamento. Recibo associa módulo/revisão, operação e estado de coleta. Em ausência/timeout sinalizar indisponibilidade; quando a coleta é obrigatória, interromper o avanço conforme o workflow. Para consulta direta, preservar a saída estrutural. Remover também a exceção `CUSTOM` do sincronizador só após trocar seu dono de contrato. |
| A checagem de runtime altera o ambiente | Instalações, limpeza de cache, boot de serviços ou remediação entram no mesmo comando que coleta a saúde. | Probe tipado, read-only por padrão, com versões, disponibilidade, bloqueios e sugestões em campos distintos; remediação autorizada segue seu próprio passo. Em bugfix, SCA e migração preservar quem consome prontidão e se a deficiência é impeditiva. |
| Tags/links legados preservam duas rotas vivas | Alias, AgentCard, entrada `SKILL.md` ou fixture antiga vira descoberta pública duplicada. | Medir chamadas novas e antigas por estado, mapear por intenção sem publicar aliases como identidades ativas e separar compatibilidade histórica de rotas atuais. Validar links de navegação, paths de arquivos e comandos após limpar cache e recompilar. |
| Remoção de top-level desativa seleção de uma receita | Host seleciona por nome/descrição e a nova referência não está no pacote ou não aparece em um seletor. | Um cenário por skill removida precisa carregar a referência a partir da intenção original. Preservar licença, versão, fontes e caminhos relativos. Manter a entrada antiga no host que não oferecer equivalente até a correção. |
| Simplificação altera o significado dos testes | Fixtures, métricas ou contagens são atualizadas junto com o código e passam sem exercer os contratos antigos. | Capturar a expectativa comportamental no baseline antes de editar, manter fixture legada relevante, registrar diferenças esperadas e executar em workspace limpo. |

## Reversão e decisões preservadas

Usar lotes que possam ser revertidos isoladamente por candidato ou família. Se houver regressão, restaurar de forma coordenada agente/entrada, rotas e schemas, perfil, prompts, projeções, AgentCard e referências das skills. Regerar os bundles, migrar views da topologia sem reescrever eventos, validar sessões pendentes e repetir negativos e rotas impactadas. Em caso de perda de capacidade, restabelecer a identidade anterior antes de voltar a despachar o caso. Preservar os recibos e planos ativos e reabrir aprovação se o conteúdo executável tiver mudado. Manter os dados locais e as alterações não relacionadas fora dessa reversão.

A fusão de `tech-solution-architect` e `arch-advisor` foi deixada fora desta proposta. O blueprint R-058, o plano executável R-064, as rotas de credenciais e os perfis de contexto têm contratos diferentes. Também ficam separados `developer` / `test-engineer`, `test-strategy` / `test-engineer`, `governance-factory` / `governance-maintainer`, `agent-auditor` / `plan-critic` e revisão/publicação. O maior ganho de curto prazo vem de eliminar identidades que hospedam uma rotina, de consolidar as receitas sob demanda e de retirar a repetição declarativa, mantendo o isolamento já estabelecido.


## Registro de execução autorizada em 2026-12-01

A autorização humana no chat abrangeu o plano e suas ondas. A base de execução foi `034e0d1` em `origin/develop`, após o merge do PR #76. O frontmatter continua com revisão pendente porque esta execução não emitiu parecer do crítico.

| Lote | Resultado |
|---|---|
| T00 e T01 | Baseline reconciliada. Removidas seis entradas duplicadas de `arch-advisor`, mantendo a primeira posição e os destinos distintos. Há teste de não repetição para as listas de destino. |
| T02 | Exportador inclui recursos transitivos e resolve links de skills realocados em Claude Code e Cursor. O formato de descoberta do Cursor continua usando regras `.mdc`; as referências ficam fora da lista de entradas ativas. |
| T04 e T05 | As 12 entradas transversais e 15 de stack/runner foram reduzidas a referências, preservando 55 entradas descobríveis. O gateway reconhece comandos antigos digitados e guia para a referência, e as IDEs usam o [mapa de migração](../../guides/migracao-skills-consolidadas.md). O seletor continua listando o nome atual. |
| T03 | Conteúdo reutilizável extraído ou reforçado para DDD, diagnóstico e Infra. As três identidades permanecem despacháveis conforme as condições abaixo. |
| T06 e T07 | Identidades e controles ativos preservados. A remoção de cada candidato depende do resultado das condições específicas abaixo. Os gates de publicação e verificação continuam nas etapas originais. |
| T08 | A transição de referências está documentada, com resolução de comandos legados no gateway. A janela de observação prevista começa após a entrega e condiciona a futura retirada dessa transição. |

### Gates de aposentadoria observados

- `debugger`: muda do perfil Opus para o perfil Sonnet de `bug-triage`, com ferramentas efetivas diferentes. Falta comparação equivalente em execução e autorização estrita por modo.
- `ddd-bounded-context-mapper`: o agente atual solicita esclarecimento e chama CodeGraph antes da análise. O `arch-advisor` tem perfil read-only sem `ask_questions` e `run_subagent`. A equivalência exige entregar as evidências por etapa anterior e demonstrar o fluxo de esclarecimento.
- `devops-engineer`: o agente atual opera sem terminal nativo, e o `code-review` o declara. A configuração do gateway extrai um conjunto de ferramentas por agente. Falta comprovar isolamento de ferramentas no modo Infra nos hosts suportados.
- `compliance-guardrails` e `repo-hygiene-auditor`: faltam as provas de equivalência de escopo, de evidência regulatória e da independência do gate de release. Os procedimentos permanecem disponíveis nas skills canônicas.
- `prompt-structuring` e `adapter-generator`: o primeiro é fallback explícito do gateway durante drift e tem modelo e ferramentas distintos. O segundo conserva fluxos de criação e escrita territorial que exigem validação de binding e confirmação antes da troca de identidade. `project-context-builder` permanece descobrível pelo mesmo motivo.
- `runtime-verifier` e `codegraph-engine`: faltam os recibos determinísticos equivalentes aceitos pelos consumidores do workflow e os cenários de indisponibilidade por host. A skill nova `runtime-readiness` continua condicionada a esse contrato.

A retirada de agentes e de compatibilidade deve usar os gates acima e os critérios de reversão desta proposta. A aprovação do plano autoriza executar as ondas com esses critérios.


## Continuação após o merge do PR #77

Base `b3307d5`. O onboarding conserva o health check R-034 e passa a usar `binding-initializer` também nos três modos explícitos de adapters. A geração confirmada usa escrita confinada ao diretório local, preserva adapters existentes por padrão e publica o arquivo completo de forma atômica. `project-context-builder` passa a ser referência de `governance-factory-patterns`; os comandos antigos continuam apontando para a referência. O catálogo ativo passa a 33 agentes, e o ID antigo de adapter continua reconhecido como intenção de roteamento, sem nó ativo.

A coleta de pré-requisitos locais agora tem recibo Python de arquivos, executáveis e portas TCP em loopback usado pelo `runtime-verifier` em bug fix, SCA e migração. A skill `runtime-readiness` explica o escopo da evidência e o bloqueio. O número de skills permanece 55, com uma migração e uma criação.

O veredito permissivo do recibo cobre somente os pré-requisitos declarados. Preservam-se o gate de runtime e a identidade atual até existir equivalência para os demais checks do verificador. Para CodeGraph, permanece pendente o contrato de execução e recibo por host. Para as demais fusões, continuam pendentes os gates de ferramentas e de comportamento por modo descritos acima. A janela de observação de sessões e comandos legados também continua aberta.
