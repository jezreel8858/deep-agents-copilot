---
title: Governança documental e higiene do repositório
status: COMPLETED
approved: true
author: '@codex'
plan_type: governance
created_at: '2026-12-04'
date: '2026-12-04'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
plan_ref: docs/plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md
parent_plan_ref: N/A — plano raiz
related-planning-doc: N/A — plano raiz (WORKFLOW-GOVERNANCE-MAINTENANCE)
session_id: sess-01a23ff7-e0f7-7a71-8748-512e001d8a13
workflow_trace_id: wf-20261204-043801-documentation-governance
baseline_commit: 91173ec8710d6f92188db483c4252424b349b59b
intencao_plano: evolutivo
review_verdict: PENDING
review_tier1: PENDING
review_rounds: 0
reviewer: null
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_reviewer: '@agent-auditor'
post_exec_reviewed_at: '2026-12-04'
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
  - '.github/agents/routing-graph.yaml'
  - '.github/agents/agent-router.agent.md'
  - '.github/agents/codegraph-engine.agent.md'
  - '.github/agents/docs-engineer.agent.md'
  - '.github/agents/workflows/invariantes-e-protocolos.md'
  - '.github/agents/workflows/workflow-framework-migration.md'
  - '.github/agents/workflows/workflow-refactoring.md'
  - '.github/prompts/eval-workflows.prompt.md'
  - '.github/prompts/plan-lessons-harvester.prompt.md'
  - '.github/skills/angular-frontend-patterns/references/implementacao.md'
  - '.github/skills/angular-frontend-patterns/references/performance.md'
  - '.github/skills/business-rules-governance/SKILL.md'
  - '.github/skills/business-rules-governance/references/modo-business-rules.md'
  - '.github/skills/code-tracing/references/modo-triage.md'
  - '.github/skills/context-mode/references/compactacao.md'
  - '.github/skills/governance-factory-patterns/references/workflow-invariants.md'
  - '.github/skills/handoff-governance/SKILL.md'
  - '.github/skills/jira-mcp/SKILL.md'
  - '.github/skills/plan-conformance-patterns/SKILL.md'
  - '.github/skills/plan-conformance-patterns/references/planner-preflight-checklist.md'
  - '.github/skills/project-scanner/references/modo-binding.md'
  - '.github/skills/react-frontend-patterns/references/implementacao.md'
  - '.github/skills/refactoring-planning-patterns/SKILL.md'
  - '.github/skills/refactoring-planning-patterns/references/modo-ddd.md'
  - '.github/skills/requirements-engineering-patterns/references/modo-requirements.md'
  - '.github/skills/specialist-hybrid-advisory-implementation-patterns/references/modo-database.md'
  - '.github/skills/spring-boot-backend-patterns/references/implementacao.md'
  - '.github/skills/spring-boot-backend-patterns/references/performance.md'
  - '.github/skills/spring-reactive-webflux-patterns/references/implementacao.md'
  - '.github/skills/spring-reactive-webflux-patterns/references/performance.md'
  - '.github/skills/task-decomposition-patterns/references/modo-solution.md'
  - 'CLAUDE.md'
  - 'docs/ai-copilot/mapeamento-regras-owasp-agentic-top10.md'
  - .github/agents/catalog.yaml
  - .github/skills/repository-hygiene-patterns/SKILL.md
  - 'README.md'
  - 'CONTRIBUTING.md'
  - 'SECURITY.md'
  - '.gitignore'
  - 'consolidar-agents-14*.md'
  - 'docs/README.md'
  - 'docs/repo-map.md'
  - 'docs/architecture/**'
  - 'docs/guides/**'
  - 'docs/tutorials/**'
  - 'docs/reference/**'
  - 'docs/runbooks/**'
  - 'docs/archive/**'
  - 'docs/adr/**'
  - 'docs/schemas/**'
  - 'docs/plans/README.md'
  - 'docs/plans/implementation/README.md'
  - 'tests/README.md'
  - 'tests/governance_audit/**'
  - 'tests/routing_gate/**'
  - 'tests/operational_flow/**'
  - '.github/agents/agent-auditor.agent.md'
  - '.github/agents/README.md'
  - '.github/skills/README.md'
  - '.github/prompts/README.md'
  - '.github/instructions/README.md'
  - '.github/workflows/routing-quality-gate.yml'
  - '.github/workflows/ci-subprojects.yml'
  - '.github/workflows/governance-agent-audit.yml'
  - 'tools/README.md'
  - 'tools/governance_sync/**'
  - 'tools/governance_audit_findings/**'
  - 'tools/ci/resolve_scope.py'
  - 'deploy/local-chat-gateway/.coverage'
  - 'deploy/local-chat-gateway/.gitignore'
  - 'deploy/local-chat-gateway/src/local_chat_gateway.egg-info/**'
  - 'tools/headless-governance-runner/.gitignore'
  - 'tools/headless-governance-runner/src/governance_runner.egg-info/**'
  - 'apps/web/codegraph-view.html'
  - 'deploy/local-chat-gateway/codegraph-view.html'
  - 'docs/plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md'
---

# Plano de governança documental e higiene do repositório

## 1. Contexto e objetivo

Restabelecer a confiabilidade da documentação vigente, derivar inventários de fontes canônicas e preservar o histórico e as capacidades existentes. O plano se baseia na missão **Documentation Governance & Repository Hygiene**, fornecida no chat. A execução começa pelo discovery, segue em ondas e depende da revisão pré-HITL e da aprovação aplicáveis ao workflow.

### Diagnóstico preliminar

| ID | Estado | Evidência | Implicação |
|---|---|---|---|
| D-01 | Confirmado | [Governance Sync](../../../tools/governance_sync/README.md) e [routing quality gate](../../../.github/workflows/routing-quality-gate.yml) | O processo já oferece três modos de execução e CI. Ampliar os contratos existentes. |
| D-02 | Confirmado | [Sincronizador de contagens](../../../tools/governance_sync/sync_docs_counts_and_mermaid.py#L45) | A exclusão por prefixo de `docs/plans/` exige classificação mais granular para auditar os READMEs vigentes e preservar os planos históricos. |
| D-03 | Presença confirmada no índice | `git ls-files` retornou um `.coverage` do Gateway e 11 arquivos em `.egg-info` do Gateway e do Headless Runner. | Verificar origem, regeneração e consumidores antes de ajustar o índice e as regras de ignore. |
| D-04 | Presença confirmada no índice | `apps/web/codegraph-view.html`, `deploy/local-chat-gateway/codegraph-view.html` e os dois `consolidar-agents-14*.md` da raiz. | Comparar origem, conteúdo e consumidores. Classificar os documentos e decidir a disposição de cada artefato. |
| D-05 | Pendente de confirmação | O briefing aponta contagens antigas, entidades e caminhos obsoletos, guias desatualizados, duplicação e conteúdo corrompido. | Confrontar cada alegação com as fontes canônicas e registrar a evidência antes de corrigir. |

O baseline do frontmatter referencia o HEAD observado ao materializar este plano. Registrar separadamente as alterações preexistentes no worktree antes de medir o estado inicial da execução.

## 2. Opções consideradas e decisão técnica

Adotar evolução incremental do Governance Sync conforme o [ADR 0012](../../adr/0012-governance-sync-toolkit.md). Usar catálogos, grafo, índices, workflows, schemas, manifests e contratos de runtime para definir entidades. Usar o filesystem e o índice Git como evidência independente para validar paridade. Preservar a análise semântica no Agent Auditor e utilizar seus findings Evidence-First para rastrear decisões.

| Informação | Fonte e confronto |
|---|---|
| Agentes, modos, capacidades e workflows | Catálogo, grafo e workflows canônicos, confrontados com os arquivos de definição e evidência de execução. |
| Skills, prompts e instructions | Índice de skills, catálogo de prompts, manifests e instruções, confrontados com a árvore física. |
| Componentes, ferramentas e contratos | Entrypoints, manifests, schemas e produtores/consumidores, confrontados com o índice Git e testes. |
| Topologia e ciclo de vida | Índice Git, convenções de diretório, metadados quando necessários e referências de substituição. |
| Suporte e enforcement por host | Implementação, testes unitários, integração, simulação e homologação real, com o nível de evidência indicado por célula. |

## 3. Alternativas rejeitadas

- Validador documental independente, novo MCP ou infraestrutura RAG paralela. Cada opção duplicaria responsabilidades da descoberta e da sincronização existentes.
- Reescrita ampla do histórico ou centralização física de contratos e templates. A migração aumentaria o impacto em lineage, consumidores e esquemas privados.
- Inventários em prosa mantidos manualmente e inferência de paridade por semelhança de configuração. Cada abordagem dificultaria detectar drift e comprovar suporte real.
- Mudança imediata do Gateway. A decisão depende de evidências de impacto, benefício, testes e reversão.

## 4. Escopo delimitado, arquivos impactados e não escopo

O frontmatter delimita áreas candidatas. Cada lote de implementação deve selecionar os caminhos exatos e justificar alterações fora das áreas inicialmente mapeadas antes de executar.

- **Documentação** — README, portal, Repo Map, CONTRIBUTING, SECURITY, guias, referências, ADRs, runbooks, READMEs de planos, testes, agentes, skills, prompts, instructions e ferramentas.
- **Determinismo e auditoria** — `tools/governance_sync/`, contrato de findings, configuração do Agent Auditor, testes e pontos de integração de CI existentes.
- **Estrutura e higiene** — regras de ignore, artefatos comprovadamente regeneráveis, documentos temporários e organização por responsabilidade. Manter templates específicos junto aos componentes quando houver proprietário e consumidor identificados. Adotar snake_case para pacotes Python, kebab-case para projetos independentes e novos documentos técnicos, além das convenções nativas da stack.
- **Gateway** — inventário e avaliação nesta etapa. Uma eventual migração terá arquivo de implementação próprio com os consumidores e filtros de caminho identificados.

Fora de escopo ficam alterações de políticas para obter testes verdes, expansão de Instruction Budget, reintrodução de `source_docs` nos frontmatters, movimentações cosméticas, reescrita em massa do histórico e criação de agentes, serviços ou dependências pesadas para as verificações determinísticas. A árvore proposta é uma referência de responsabilidades, com diretórios criados conforme o conteúdo exigir.

### 4.1. Escopo de discovery e allowlist (F01)

O frontmatter deste plano macro enumera áreas candidatas. O discovery deve verificar também `docs/agent-context/**`, `docs/context/**`, `docs/ai-copilot/**`, `.github/agents/catalog.yaml`, as skills `repository-hygiene-patterns`, `governance-audit-patterns` e `documentation-writing-patterns`, `tools/plan_lineage_query/**`, `templates/**`, READMEs e manifests de componentes, configurações e consumidores da descoberta. A presença nessa lista autoriza análise. A edição de qualquer entrada depende de necessidade demonstrada no lote. Conferir a correspondência entre escopo, `target_files`, `allowed_files`, dependências e critérios de aceite antes da aprovação.

### 4.2. Decisões de organização estrutural (F04)

No discovery, preencher uma matriz para diretórios e documentos relevantes, incluindo `docs/agent-context/`, `docs/context/`, `docs/ai-copilot/`, `docs/guides/`, `docs/architecture/`, `docs/schemas/`, `docs/adr/`, `templates/`, `tools/`, `apps/` e `deploy/`. Cada entrada registra caminho atual, responsabilidades atual e esperada, proprietário, consumidores, problema, decisão (`KEEP`, `MOVE`, `MERGE`, `ARCHIVE` ou `REMOVE`), destino quando aplicável, justificativa, blast radius, dependências, validação e rollback.

Entregar a estrutura observada e a recomendada após o discovery, o mapa de movimentações, os diretórios mantidos com justificativa, os impactos e consumidores e as migrações rejeitadas com seus motivos. Preservar os diretórios nativos do Copilot. Criar diretórios quando houver conteúdo e mover arquivos quando houver benefício comprovado. A avaliação do Gateway segue a condição de benefício e risco da seção 6.

## 5. Fases, dependências e microtarefas

O plano raiz mantém o planejamento macro. Antes de executar cada lote, materializar o plano de implementação vinculado, executar o preflight R-064 e registrar a aprovação exigida. Cada microtarefa deve registrar identificador, `finding_id` ou justificativa de oportunidade, responsável compatível com o perfil operacional, `target_files`, `allowed_files` correspondente, dependências, `verification_command`, DoD, evidência esperada e rollback proporcional ao risco. As verificações da tabela são os gates de saída das ondas.

| ID | Onda e responsável | Tarefas, na ordem do lote | Verificação e DoD |
|---|---|---|---|
| T-00 | Discovery · Governança | Registrar HEAD, estado do worktree e resultados iniciais. Usar Graph-First e auditoria existentes para inventariar fontes, documentos, contratos, agentes, skills, workflows, ferramentas, caminhos e consumidores. Revalidar D-01 a D-05. Preencher a matriz de findings. | `git status --short`, `git ls-files` e `python -m tools.governance_sync --check`. Evidências e métricas iniciais reproduzíveis. |
| T-01 | Saneamento · Documentação | Corrigir findings confirmados no portal, README, Repo Map, guias, READMEs de planos e catálogos. Atualizar Quick Start, pré-requisitos, comandos, suporte por host, limites, contribuição, segurança e licença. Descrever Capability-First, contexto técnico, Kernel, Graph-First, Evidence-First, receipts, handoffs, perfis e retomada conforme implementação. | `git diff --check` e `python -m tools.governance_sync --check`. Conteúdo crítico conferido com código, contratos ou testes. |
| T-02 | Engine · Governança e desenvolvimento | Derivar inventários de agentes, modos, capacidades, skills por tier, prompts, workflows, instructions, componentes, contratos e ferramentas. Gerar blocos marcados no portal e Repo Map compacto. Validar paridade inventário/arquivos, links, âncoras, caminhos, regras e entidades. Emitir findings estruturados e encaminhar referências ambíguas à revisão. | `python -m tools.governance_sync --check` e `python -m tools.governance_sync --dry-run`. Geração offline, estável e reproduzível. Validar o lote integral antes de escrever, com substituição atômica por arquivo e detecção de drift, marcadores duplicados e inválidos. |
| T-03 | Ciclo de vida · Governança e documentação | Definir convenções de diretório e metadados mínimos de tipo, dono, vigência, proveniência e sucessão. Usar `draft`, `active`, `deprecated`, `superseded` e `historical`. Distinguir execução do plano e vigência documental. Classificar READMEs normativos, histórico, migrações, exemplos, placeholders, fixtures e caminhos opcionais ou locais. Ajustar descoberta para priorizar conhecimento vigente. | `python -m tools.plan_lineage_query --strict` para lineage, acompanhado de testes de classificação e de recuperação nos consumidores suportados. Preservar aprovações, lineage, IDs, refs, checkpoints, pareceres e evidências. Reportar histórico estruturalmente inválido para revisão. |
| T-04 | Higiene · Manutenção dos componentes | Confirmar regeneração de artefatos e regras de ignore. Comparar as duas variantes de `codegraph-view.html` e localizar consumidores. Classificar `consolidar-agents-14*.md`, preservar decisões relevantes, arquivar quando apropriado e atualizar referências. | `git diff --cached --name-status` e `python -m tools.governance_sync --check`. Cada retirada tem evidência de regeneração e de ausência de consumidores dependentes. |
| T-05 | Cobertura e organização · Documentação e donos dos componentes | Consolidar guias de instalação, hosts, bootstrap, múltiplos repositórios, MCPs, arquitetura, workflows, modelos, telemetria, testes, recuperação, evolução e releases. Publicar matrizes por host e enforcement, catálogo de contratos e ferramentas, índice de ADRs e orientações de contribuição e segurança. Mapear templates e avaliar a estrutura e o Gateway. | `python -m tools.governance_sync --check` e inspeção das evidências das matrizes. Decisões arquiteturais rastreadas a ADRs existentes ou a novos ADRs fundamentados. |
| T-06 | Prevenção · Auditoria, testes e CI | Integrar o modo `repo_hygiene` ao contrato existente de findings, com Tier 1 determinístico e Tier 2 semântico. Atualizar filtros e escopo em `routing-quality-gate.yml`, `ci-subprojects.yml`, `governance-agent-audit.yml` e `tools/ci/resolve_scope.py` conforme aplicável. Medir custo antes de adotar hook local. | `python -m pytest -q tests/routing_gate tests/governance_audit tests/operational_flow` e execução dos jobs existentes. Mudanças de fontes canônicas acionam a validação dos documentos derivados. |

**Dependências.** T-00 precede T-01. T-02 e T-03 definem juntas as exceções de referência e as proteções do histórico. T-04 começa após estabilizar esses checks. T-05 aproveita o inventário de T-02. Cada onda entrega seu teste de regressão e T-06 conclui a integração no CI.

### 5.1. Contrato do modo repo_hygiene (F02)

Partir do [catálogo vigente](../../../.github/agents/catalog.yaml#L178), cujo modo se concentra em arquivos de raiz, manifests e CI. Entregar em lote atômico a extensão para auditoria documental e estrutural em `agent-auditor.agent.md`, `catalog.yaml`, `repository-hygiene-patterns/SKILL.md`, Governance Sync, contrato de findings e testes de conformidade e evals existentes. Incluir `governance-audit-patterns` e Evidence Gate quando o impacto for demonstrado. Manter cada critério na sua fonte canônica e referenciá-lo nos consumidores.

O Tier 1 consome a saída estruturada do Governance Sync. O Tier 2 avalia apenas questões semânticas fora da cobertura determinística. Preservar o auditor read-only, a skill genérica, a separação entre governança global e projetos externos, Evidence-First, `NO_FINDINGS`, `PARTIAL`, handoffs autorizados, Progressive Disclosure e Instruction Budget. Testar a paridade entre agente, modo, catálogo, skills e contrato de saída, incluindo os estados de resultado vazio e parcial.

### 5.2. Ciclo de vida, novos documentos e exceções (F03, F05, F07)

Resolver tipo e vigência como dados canônicos consumidos na descoberta, usando convenção de diretório quando suficiente e metadados quando necessários. Inventariar Context Mode, CodeGraph, MD Graph se disponível, bootstrap, resolução de contexto, Agent Router e demais consumidores reais. Para cada mecanismo e host, provar o filtro ou o encaminhamento por classe com teste de recuperação. Registrar como limitação qualquer ausência de enforcement técnico.

| Classe | Comportamento esperado na descoberta |
|---|---|
| Normativo vigente | Elegível como instrução, conforme precedência e escopo. |
| Técnico vigente | Elegível como contexto técnico, com autoridade conforme a classificação. |
| Draft | Disponível em consulta de planejamento ou explícita. Excluído do conjunto normativo vigente. |
| Superseded, deprecated, historical | Disponível para contexto e consulta histórica, com estado sinalizado. Apontar sucessor quando aplicável e excluir da recuperação normativa vigente. |
| Templates, fixtures e exemplos | Recuperar no contexto de autoria, teste ou ilustração correspondente. Excluir da seleção normativa. |
| Artefatos gerados | Expor apenas as saídas previstas para o consumidor e rastrear sua fonte. Excluir saídas efêmeras da recuperação normativa. |

Descobrir arquivos novos pelo índice Git, pelo diff e pelas convenções vigentes. Aplicar a novos documentos as regras de vigência, responsabilidade, portal ou índice, referências, fontes canônicas, seções geradas e proteção do histórico. Emitir finding acionável para documento vivo que exige classificação e permanece sem ela. Testar criação, alteração, renomeação e exclusão de documentos e o impacto de novos agentes, skills, prompts e componentes nos inventários.

Validar a classificação e a relação entre origem e destino das referências. Distinguir referências normativas das contextuais ou históricas. Detectar uso normativo de histórico ou obsoleto, ausência de sucessor obrigatório, alterações indevidas de classe, exceções amplas e allowlists que suprimem findings legítimos. Exigir exceções explícitas, proporcionais, rastreáveis e testáveis. Exercitar os negativos de bypass e os positivos de referências históricas legítimas.

### 5.3. CI orientado a dependências (F06)

Mapear, no mecanismo existente de `tools/ci/resolve_scope.py`, cada fonte às validações dos seus derivados. Cobrir catálogos, índices, grafo de roteamento, workflows, schemas, manifests, entrypoints, configurações e arquivos versionados usados no Repo Map. Considerar origens e destinos do diff em adições, alterações, exclusões, renomeações e mudanças de categoria, inclusive edições diretas nas saídas geradas. Reutilizar os jobs pertinentes e testar tanto o acionamento obrigatório quanto a ausência de disparo de jobs alheios. Uma alteração em fonte canônica que possa produzir drift deve acionar a validação dos documentos derivados.

### Contratos e matrizes da Onda 5

- **Capacidades por host.** IDE, Headless SDK, Gateway e demais hosts comprovados. Registrar `native`, `adapted`, `partial`, `unsupported`, `experimental` ou `unknown` para descoberta, skills, instruções, ferramentas, Kernel, Graph-First, receipts, handoffs, aprovações, checkpoints, segurança, permissões, observabilidade, workflows e retomada.
- **Enforcement.** Registrar fonte normativa, responsável, ponto de enforcement, hosts, testes, comportamento de falha e limitações. Distinguir controle determinístico, declarativo, semântico, humano e dependente do host.
- **Contratos.** Registrar identificador, caminho, responsável, versão, produtores, consumidores, compatibilidade, validação e ciclo de vida. Manter schemas privados próximos aos componentes.
- **Ferramentas e ADRs.** Registrar propósito, categoria, entrypoint, comandos, entradas, saídas, dependências, testes, consumidores e limites. Indexar ADRs propostos, aceitos, substituídos e depreciados.
- **Segurança e manutenção.** Documentar canais, procedimento, tratamento de dados sensíveis e controles existentes. Indicar lacunas de contatos, prazos ou versões suportadas quando não houver decisão registrada.

## 6. Riscos técnicos, blast radius e rollback

| Risco e superfície | Mitigação | Reversão |
|---|---|---|
| Referências históricas ou locais bloquearem o CI | Cobrir exceções em casos positivos e validar a classificação antes de tornar findings bloqueantes. | Reverter o lote do gate ou da regra afetada. |
| Geração sobrescrever prosa ou histórico | Validar o lote antes da escrita. Comparar bytes fora dos blocos gerados, testar falhas parciais e repetir `--apply`. | Reverter o lote de geração e os destinos afetados pelo diff correspondente. |
| Limpeza retirar dependência de build, bootstrap ou IDE | Confirmar consumidores, regeneração e impacto das regras de ignore por artefato. | Repor paths e regras de ignore do lote correspondente. |
| Migração de Gateway quebrar deploy ou descoberta | Mapear Dockerfiles, Compose, contextos de build, volumes, Actions, filtros, scripts, bootstrap, imports, entrypoints, IDE, testes e configurações locais em Windows e Linux. Aprovar a mudança apenas com benefício demonstrado, consumidores conhecidos, alteração atômica e testes. | Reverter o commit isolado da migração, restaurando caminhos e consumidores no mesmo lote. Registrar a justificativa se o Gateway permanecer em `deploy/local-chat-gateway/`. |

## 7. Critérios de aceitação e Definition of Done

| ID | Critério | Evidência |
|---|---|---|
| CA-01 | Documentos vigentes inventariados e portal com arquitetura, guias, matrizes e catálogos atualizados. | Inventário reproduzível, matriz de cobertura, links e evidências por host. |
| CA-02 | Zero referências obsoletas confirmadas, caminhos canônicos inválidos e links internos quebrados no escopo vigente. | Findings do `--check`, casos de âncoras e entidades e comparação com o baseline. |
| CA-03 | Repo Map e blocos gerados refletem fontes canônicas e árvore real, com ordenação estável e saída offline. | Comparação da saída em Windows e Linux, teste de catálogo versus filesystem, mutações de drift e marcadores. |
| CA-04 | `--check` e `--dry-run` preservam bytes, `--apply` é idempotente e protege texto manual e histórico. | Hashes antes/depois, segundo `--apply` sem diff e testes de falha e de histórico. |
| CA-05 | Artefatos indevidos removidos do índice com justificativa, temporários classificados e migrações aprovadas sem referências órfãs. | Índice Git, provas de regeneração e relatórios de consumidores. |
| CA-06 | Gates existentes e regressões aprovados, incluindo descoberta, workflows, bootstrap, runtime e segurança. | Testes existentes, novos positivos e negativos, integração e CI. Declarar separadamente qualquer homologação pendente. |
| CA-07 | Auditor read-only consome o Tier 1, direciona análise semântica ao Tier 2 e preserva Evidence Gate e estados do contrato. | Saída estruturada validada e trilha de confirmação, descarte ou incerteza. |
| CA-08 | Relatório final associa cada decisão, mudança e finding resolvido à evidência. | Comparação antes/depois e checklist dos critérios com estado explícito. |
| CA-09 | F01 · Cada lote comprova a correspondência entre escopo, arquivos-alvo, allowlist, dependências e critérios. | Matriz de impactos e preflight do lote, com justificativa para cada caminho autorizado. |
| CA-10 | F02 · Agente, modo, catálogo, skills e saída estruturada permanecem em paridade. | Testes de conformidade e evals, incluindo `NO_FINDINGS`, `PARTIAL` e handoffs. |
| CA-11 | F03 · Classificação afeta a recuperação nos mecanismos suportados e permite consultas históricas. | Casos por mecanismo e host, com limitação explícita onde faltar enforcement. |
| CA-12 | F04 · Decisões estruturais são justificadas, verificadas e reversíveis. | Matriz completa, estruturas observada, recomendada e implementada, mapa e justificativas de migrações aceitas e rejeitadas. |
| CA-13 | F05 · Novos documentos e entidades entram na descoberta e nas validações pertinentes. | Testes de mudanças de arquivos, novas entidades e findings de classificação ausente. |
| CA-14 | F06 · Mudanças em fontes e derivados acionam as validações corretas. | Testes do resolvedor de escopo com adição, alteração, exclusão, renomeação e mudança de categoria. |
| CA-15 | F07 · Classificação e exceções preservam os gates e aceitam referências históricas legítimas. | Testes negativos de bypass e positivos de histórico, com findings rastreáveis. |
| CA-16 | F08 · Cada lote tem plano de implementação, preflight e aprovação aplicáveis, e o fechamento prova o resultado. | Planos vinculados, resultados estruturais, contratuais e de CI, evidências reproduzíveis, regressões, limitações e pendências. |

Os negativos incluem agente ou skill inexistente, path inválido, link quebrado, contagem defasada, bloco adulterado, artefato indevido no índice e tentativa de escrita em histórico. Os positivos cobrem histórico, exemplos, placeholders, fixtures, caminhos opcionais e locais e migrações anteriores. O CI deve validar offline, dispensar chamadas de LLM nas verificações determinísticas e retornar falha apenas para violações bloqueantes.

## 8. Segurança e requisitos de execução

Restringir a validação determinística a arquivos do checkout e tratar links, marcadores e metadados como dados. Cobrir caminhos absolutos ou com escape de diretório, symlinks ou junctions que apontem para fora do checkout e valores sensíveis em logs, diffs e findings. Aplicar os controles existentes de identidade, sessão e autorização nos smoke tests de Gateway e Runner. Qualquer mudança em dependências, permissões ou escopo de acesso exige evidência de impacto no lote correspondente.

## 9. Métricas e relatório de encerramento

Repetir a mesma coleta no baseline e no fechamento. Medir arquivos e diretórios, documentos por vigência e sem classificação, referências obsoletas, links e caminhos inválidos, artefatos rastreados, inventários manuais e gerados, duplicações comprovadas, contratos catalogados, componentes documentados, cobertura, testes, duração dos validadores e falsos positivos. Registrar comando, ambiente, escopo e fonte das medições.

A matriz de findings deve registrar ID, categoria, severidade, evidência `arquivo:linha`, estado observado e esperado, fonte canônica, impacto, remediação, dependências, risco e estado Evidence-First. O relatório final registra findings confirmados e descartados, correções, documentos criados, atualizados ou arquivados, retiradas do índice, árvore antes/depois, decisões e fontes de verdade, blocos gerados, evolução do Governance Sync e do Auditor, testes, evidência de não regressão, métricas, limitações, pendências e critérios atendidos ou pendentes.

### 9.1. Evidências adicionais de fechamento (F08)

Comparar a estrutura efetivamente implementada com a matriz de decisões. Incluir evidência de paridade do auditor, testes do efeito da classificação por mecanismo e host, descoberta automática de documentos e entidades novas, acionamento do CI pela dependência correta, resistência a bypass e resultados de não regressão. Registrar comandos, entradas, saídas e pendências de modo reproduzível.

## Aditivo territorial aprovado — Lote 9

Para a entrega atômica de `repo_hygiene`, foram acrescentados exatamente `.github/agents/catalog.yaml` e `.github/skills/repository-hygiene-patterns/SKILL.md` às allowlists do macro e do [Lote 9](../implementation/20261204-051848-governance-maintenance-documentation-governance-lote-09-auditoria-repo-hygiene.md). O catálogo fixa a responsabilidade do modo; a skill orienta a descoberta reutilizável sem incorporar uma matriz específica deste repositório. O agente, Governance Sync, contrato de findings e testes usam caminhos já previstos no macro. O solicitante aprovou em 2026-12-04 exatamente os dois caminhos acima, na revisão do PR #108 sobre `3d334d6`. A lista deste plano incorpora somente essa extensão.

## Aditivo consolidado aprovado — PR #108

Sobre o baseline `0d89226a06b50c4cdf384d37be582e741142bee2`, o solicitante autorizou os 32 caminhos literais da matriz. A alteração está limitada às divergências comprovadas e aos ajustes contratuais F19/F20 já cobertos. O [plano de implementação](../implementation/20261204-111146-governance-maintenance-documentation-governance-encerramento-pr108.md) vincula revisão, evidências, testes e rollback. Preservar o histórico dos lotes anteriores.

## Parecer do Revisor Cético Pré-HITL (R-064)

O solicitante dispensou o `@plan-critic` nesta tramitação e aprovou formalmente o Gate 1 no chat em 2026-12-04. O preflight R-064 do rascunho passou com zero rodadas de parecer.

## Parecer de Conformidade Pós-Execução (R-064 / § 10.9)

Em 2026-12-04, `@agent-auditor` (instância independente `/root/post_exec_auditor`) emitiu `PASS_WITH_WARNINGS` sobre `5867e8d90ea7b629dbae514fb53c9cbb93b71953`. N1 confirmou Gate 1, linhagem, 71 caminhos no escopo e 13 registros de planos vinculados. N2 confirmou os Lotes 1–12 e o encerramento com `@code-review`, checklist, matriz e árvore. N3 verificou os recibos técnicos de Windows/Linux em `b3d86b6`, zero drift e zero bloqueantes no SHA documental, 11 UNKNOWN e 14 planos sem erros. Permanecem registradas as limitações de CA-11 e a lacuna histórica de L04-02 aceitas pelo solicitante. Snapshot revisto `a13a907e6cdf75dc7dd89181d6bc5519a01d8a949085c93d5a240edbf624cc40`.

## Checklist

- [x] Discovery preliminar e plano materializados.
- [x] Linha de base e matriz de findings consolidadas, com a lacuna histórica de L04-02 explicitamente aceita.
- [x] Gate 1 aprovado e dispensa do parecer pré-HITL registrada pelo solicitante.
- [x] Lotes executados com evidência e validação pós-execução canônica.
- [x] Relatório consolidado e aceites de CA-11 e L04-02 registrados.

## Aditivo residual do PR 108

O solicitante autorizou em 2026-12-04, sobre `ef450ef80611d1ec3731330a1abdc5eaaf427d1b`, o caminho literal `.github/agents/routing-graph.yaml` para F21/F22 e as projeções efetivamente afetadas. A descoberta foi read-only. A auditoria F19 e os contratos de migração e refatoração usam os caminhos autorizados na lista acima. O diff do Governance Sync delimita as projeções antes de `--apply`. O preflight da extensão em DRAFT obteve PASS sobre SHA-256 `18f6ff1323fa0f56fe25db86d30b66e88ddf61e1ad47227d2fb71a9cde9571e6`. Os pareceres e gates anteriores continuam vinculados aos seus próprios snapshots.
