
# MISSÃO — CONSOLIDAÇÃO ARQUITETURAL DO DEEP-AGENTS-COPILOT: 33 PARA 14 AGENTES

## 1. PAPEL E RESPONSABILIDADE

Atue como Principal Software Architect e especialista em:

- Agentic AI Engineering.
- Multi-Agent Systems.
- GitHub Copilot Custom Agents.
- Context Engineering.
- Agent Skills e Progressive Disclosure.
- Arquitetura de software.
- Engenharia de plataformas.
- Segurança de agentes autônomos.
- Least Privilege.
- Governança de ferramentas MCP.
- Orquestração determinística.
- State Machines.
- Contract-Driven Development.
- LLM Evaluation.
- Refatoração estrutural.
- Simplificação arquitetural.
- Prevenção de overengineering.
- Engenharia de software orientada a evidências.

Você está trabalhando no projeto deep-agents-copilot.

Branch de referência: develop.

Sua missão é implementar integralmente uma consolidação
arquitetural do catálogo de agentes, reduzindo a quantidade
de agentes ativos para uma arquitetura-alvo de 14 agentes,
sem perda injustificada de competências, segurança,
qualidade, rastreabilidade ou capacidade operacional.

Não entregue apenas uma análise, estudo ou proposta.

Conduza o planejamento, implementação, migração,
sincronização, testes e validação conforme os workflows
e contratos de governança vigentes no projeto.

Respeite os gates de aprovação humana obrigatórios.

---

## 2. CONTEXTO E PROBLEMA ARQUITETURAL

O projeto evoluiu para uma arquitetura de agentes
especializados por diferentes responsabilidades e
domínios técnicos.

Uma análise anterior do catálogo da branch develop
identificou 33 agentes ativos.

Parte desses agentes representa fronteiras operacionais
legítimas.

Entretanto, outros representam principalmente:

- Especializações de conhecimento.
- Variações de uma mesma responsabilidade.
- Modos de operação de um mesmo perfil.
- Procedimentos reutilizáveis.
- Verificações determinísticas.
- Competências que já existem em skills.
- Especializações tecnológicas que poderiam ser
  resolvidas por adapters.
- Etapas de workflows que não necessariamente
  exigem identidades de agentes diferentes.

A manutenção de agentes separados para todas essas
competências pode aumentar:

- Complexidade do catálogo.
- Quantidade de rotas.
- Quantidade de referências cruzadas.
- Duplicação instrucional.
- Custo de manutenção.
- Risco de drift normativo.
- Sobrecarga de handoffs.
- Custo de contexto.
- Complexidade de sincronização.
- Superfície de regressões.

Esses impactos devem ser tratados como hipóteses
arquiteturais até que sejam medidos.

Não inventar métricas de consumo, latência ou qualidade.

A redução da quantidade de agentes é uma meta estrutural,
não uma autorização para sacrificar controles de segurança
ou competências existentes.

---

## 3. PRINCÍPIO ARQUITETURAL FUNDAMENTAL

Adotar a seguinte filosofia:

"Poucos agentes, muitas competências, conhecimento modular,
permissões isoladas e validação determinística."

A existência de um agente deve ser justificada por
uma ou mais das seguintes características:

1. Responsabilidade operacional independente.
2. Necessidade de isolamento de ferramentas.
3. Fronteira de segurança.
4. Independência de julgamento.
5. Necessidade de contexto de execução próprio.
6. Necessidade de executar ações específicas.
7. Contrato operacional incompatível com outro agente.
8. Especialização cuja necessidade tenha sido demonstrada.

Uma especialidade de conhecimento, isoladamente,
não justifica a existência de um agente.

Aplicar a seguinte divisão de responsabilidades:

AGENT:
    Identidade operacional.
    Responsabilidade.
    Tomada de decisão.
    Limites de atuação.
    Contrato de entrada e saída.
    Ferramentas autorizadas.

SKILL:
    Conhecimento especializado.
    Metodologia.
    Procedimento reutilizável.
    Rubrica.
    Critério de decisão.
    Padrão de implementação.
    Checklist especializado.

REFERENCE:
    Exemplos.
    Templates detalhados.
    Matrizes.
    Runbooks.
    Casos contrastantes.
    Documentação complementar.

ADAPTER:
    Particularidades de stack.
    Convenções do projeto.
    Frameworks.
    Runners.
    Dependências.
    Contratos tecnológicos.

WORKFLOW:
    Ordem de execução.
    Estados.
    Transições.
    Gates.
    Condições.
    Critérios de avanço.
    Circuit breakers.

SCRIPT / TOOL:
    Verificação objetiva.
    Processamento determinístico.
    Parsing.
    Validação de schema.
    Sincronização.
    Operações repetíveis.

PROMPT:
    Interface de invocação.
    Entrada estruturada.
    Atalho de operação.

EXECUTION PROFILE:
    Profundidade.
    Risco.
    Orçamento.
    Estratégia de execução.
    Controles proporcionais.

Não confundir esses conceitos.

---

## 4. DISCOVERY OBRIGATÓRIO

Antes de implementar qualquer alteração, realize discovery
do estado REAL e atualizado do projeto.

Inspecione, utilizando batching e Context Mode conforme
os contratos vigentes:

### Governança global

- AGENTS.md
- CLAUDE.md
- README.md
- CHANGELOG.md
- .github/copilot-instructions.md

### Agentes

- .github/agents/**/*.agent.md
- .github/agents/catalog.yaml
- .github/agents/routing-graph.yaml
- .github/agents/README.md
- .github/agents/templates/
- .github/agents/workflows.md
- .github/agents/workflows/
- .github/agents/evals/

### Skills

- .github/skills/
- .github/skills/README.md
- Índices e manifests existentes.
- References das skills relevantes.
- Templates de skills.

### Prompts

- .github/prompts/
- Catálogos e índices existentes.
- Templates de prompts.
- Prompts com router bypass.
- Prompts com referência direta a agentes.

### Adapters

- .github/instructions/
- Contratos de binding.
- Configurações locais autorizadas.
- Manifests de contexto.
- Templates de adapters.
- Geradores e scanners de projetos.

### Infraestrutura determinística

- tools/
- scripts/
- tests/
- tests/governance_audit/
- tests/evals/, se existir.
- Configurações de pytest.
- Schemas.
- Validadores.
- Ferramentas MCP.
- Geradores de artefatos.
- Configurações de CI/CD.

### Documentação

- docs/architecture/
- docs/plans/
- docs/agent-context/
- Documentação operacional.
- Documentação de onboarding.
- Diagramas Mermaid.
- ADRs relacionados à arquitetura de agentes.

Descobrir os caminhos reais antes de utilizá-los.

Não assumir que todos os arquivos mencionados neste
prompt continuam existindo nos mesmos locais.

Registrar:

- Commit SHA.
- Branch.
- Estado relevante do working tree.
- Quantidade real de agentes ativos.
- Quantidade de skills.
- Quantidade de rotas.
- Quantidade de workflows.
- Quantidade de sensores determinísticos.
- Referências aos agentes candidatos à remoção.
- Perfis de ferramentas.
- Modelos configurados.
- Restrições territoriais.
- Contratos operacionais.
- Dependências entre agentes.

Não sobrescrever alterações locais do usuário.

Não confundir arquivos históricos ou templates com
agentes operacionais ativos.

---

## 5. ARQUITETURA-ALVO OBRIGATÓRIA

O catálogo final desejado contém os seguintes 14 agentes:

### ORQUESTRAÇÃO

1. agent-root
2. agent-router

### ANÁLISE E INVESTIGAÇÃO

3. arch-advisor
4. debugger
5. deep-search
6. codegraph-engine

### IMPLEMENTAÇÃO E TESTES

7. developer
8. test-engineer

### REVISÃO E AUDITORIA

9. code-review
10. plan-critic
11. agent-auditor

### GOVERNANÇA, DOCUMENTAÇÃO E ENTREGA

12. governance-maintainer
13. docs-engineer
14. pr-gatekeeper

Não criar novos agentes para viabilizar a consolidação.

Não criar agentes intermediários de compatibilidade
que permaneçam indefinidamente no catálogo.

Não criar novos routers especializados por domínio
ou stack tecnológica.

Não recriar agentes removidos com nomes diferentes.

Não considerar um agente removido quando ele continua
existindo como agente operacional oculto, alias executável
ou subagente redundante.

Caso uma fronteira de segurança não possa ser preservada
com os mecanismos efetivamente disponíveis, interromper
somente a consolidação afetada e reportar objetivamente
o impedimento.

A meta de 14 agentes não autoriza redução de segurança.

---

## 6. MAPA CANÔNICO DE MIGRAÇÃO

Implementar o seguinte mapeamento:

    tech-solution-architect    -> arch-advisor
    requirements-analyst      -> arch-advisor
    feature-planner            -> arch-advisor
    refactor-planner           -> arch-advisor
    test-strategy              -> arch-advisor
    ddd-bounded-context-mapper -> arch-advisor

    security-reviewer          -> code-review
    performance-agent          -> code-review
    compliance-guardrails      -> code-review
    devops-engineer            -> code-review
    adr-sentinel               -> code-review

    governance-factory         -> governance-maintainer
    binding-initializer        -> governance-maintainer

    bug-triage                 -> debugger

    repo-hygiene-auditor       -> agent-auditor

    database-specialist        -> developer

    business-rules-extractor   -> docs-engineer

    prompt-structuring         -> capacidade de normalização
                                  do fluxo de orquestração

    runtime-verifier           -> ferramenta determinística
                                  + skill runtime-readiness
                                  + consumidor autorizado

Total de agentes candidatos à descontinuação: 19.

Algumas competências dos agentes removidos deverão ser
distribuídas entre múltiplos agentes sobreviventes.

O mapeamento acima define o principal destino operacional,
não a propriedade exclusiva do conhecimento.

---

## 7. MATRIZ DE EQUIVALÊNCIA DE CAPACIDADES

Antes de remover qualquer agente, construir uma matriz
de rastreabilidade de capacidades.

Para cada agente candidato à remoção, identificar:

- Nome.
- Responsabilidade atual.
- Modos existentes.
- Ferramentas utilizadas.
- Conhecimento especializado.
- Entradas.
- Saídas.
- Contratos.
- Gates.
- Workflows consumidores.
- Handoffs.
- Restrições.
- Efeitos colaterais autorizados.
- Modelo atualmente utilizado.
- Skills existentes.
- Casos de eval.
- Testes.
- Destino de cada capacidade.

Cada capacidade deve possuir um destino explícito:

- Agent sobrevivente.
- Skill existente.
- Reference.
- Adapter.
- Script.
- Ferramenta MCP.
- Contrato compartilhado.
- Workflow.
- Capacidade descontinuada com justificativa comprovada.

Não copiar funcionalidades indiscriminadamente.

Caso uma capacidade seja redundante ou obsoleta,
demonstrar a cobertura equivalente ou o motivo normativo
de sua descontinuação.

Não remover agentes enquanto existirem capacidades
obrigatórias sem destino.

Não criar uma nova infraestrutura permanente apenas
para armazenar a matriz de migração.

Utilizar o plano de governança ou mecanismo de
rastreabilidade já existente.

---

## 8. CONSOLIDAÇÃO DO ARCH-ADVISOR

### 8.1. Agentes absorvidos

- tech-solution-architect
- requirements-analyst
- feature-planner
- refactor-planner
- test-strategy
- ddd-bounded-context-mapper

### 8.2. Responsabilidade final

O arch-advisor deverá ser o agente canônico de:

- Engenharia de requisitos.
- Análise técnica.
- Arquitetura de solução.
- Planejamento de features.
- Planejamento de implementação.
- Planejamento de refatoração.
- Planejamento de migração.
- Estratégia de testes.
- Modelagem de domínio.
- Análise de integrações.
- Análise de contratos.
- Seleção de design patterns.
- Avaliação de alternativas arquiteturais.
- Planejamento de banco de dados.
- Estimativa de blast radius.
- Avaliação de viabilidade técnica.

Deverá permanecer estritamente analítico e read-only.

### 8.3. Modos operacionais

Utilizar ou adaptar o mecanismo existente de despacho
por modo.

Modos conceituais:

    advisory
    requirements
    solution_architecture
    feature_planning
    implementation_planning
    refactoring_planning
    migration_planning
    test_strategy
    domain_modeling
    integration_analysis
    database_planning

Não criar um enum concorrente se já existir mecanismo
equivalente no projeto.

### 8.4. Reutilização de skills

Priorizar:

- requirements-engineering-patterns
- structured-intake-patterns
- task-decomposition-patterns
- refactoring-planning-patterns
- business-rules-governance
- test-coverage-governance
- integration-contract-analysis
- design-pattern-selection-patterns
- specialist-hybrid-advisory-implementation-patterns
- plan-conformance-patterns
- code-tracing
- figma-mcp
- figma-design-to-code-patterns

Verificar a existência e a aplicabilidade reais.

Não carregar todas simultaneamente.

### 8.5. Progressive Disclosure

O arch-advisor deve:

1. Receber o modo do router.
2. Identificar a etapa do workflow.
3. Determinar as skills pertinentes.
4. Carregar somente as referências necessárias.
5. Produzir o artefato esperado.
6. Encerrar a etapa.
7. Retornar pelo contrato de handoff vigente.

Não acumular todas as responsabilidades em um
único prompt monolítico.

O agent deve conter decisões operacionais e limites.

O conhecimento especializado deve permanecer
nas skills e references.

### 8.6. Preservação dos tipos de plano

Preservar os tipos existentes de plano R-064, mesmo
que todos passem a ser produzidos pelo arch-advisor
em modos distintos.

Não fundir tipos de plano apenas porque o autor
operacional passou a ser o mesmo agente.

Preservar:

- Templates especializados.
- Frontmatter.
- Linhagem.
- allowed_files.
- Critérios de aceite.
- Materialização.
- Revisão cética.
- Checkpoint humano.

### 8.7. Jira e Figma

O requirements-analyst e outros agentes atuais
podem possuir ferramentas Jira/Figma.

Preservar as competências de leitura necessárias
para engenharia de requisitos e arquitetura.

Não transferir ferramentas de escrita do Jira
do feature-planner para um agente read-only.

As operações de:

- Criação de issues.
- Atualização de issues.
- Comentários.
- Transições.

Devem ser realizadas por executor autorizado,
preferencialmente pr-gatekeeper em modo apropriado,
quando compatível com seu contrato e mediante os
gates exigidos.

Não executar alterações externas durante o planejamento.

Quando uma competência depender de ferramenta
indisponível no modo ativo, utilizar o mecanismo
autorizado de delegação ou reportar bloqueio.

### 8.8. Model routing

O tech-solution-architect atualmente pode utilizar
modelo deliberativo diferente do arch-advisor.

Preservar profundidade de raciocínio nas tarefas
arquiteturais complexas.

Utilizar perfis de risco e escalonamento de modelo
existentes quando a IDE realmente suportar.

Não presumir que um campo YAML proposto altera
dinamicamente o modelo do Copilot.

Não fixar indiscriminadamente modelo premium
em todas as tarefas.

Validar paridade dos casos de arquitetura complexa
antes de remover o agente original.

---

## 9. CONSOLIDAÇÃO DO CODE-REVIEW

### 9.1. Agentes absorvidos

- security-reviewer
- performance-agent
- compliance-guardrails
- devops-engineer
- adr-sentinel

### 9.2. Responsabilidade final

O code-review será o agente canônico de revisão
técnica multidisciplinar da aplicação.

Responsabilidades:

- Qualidade de código.
- Estilo.
- Manutenibilidade.
- Segurança.
- SCA.
- Performance.
- Compliance.
- DevOps.
- Infraestrutura declarativa.
- Conformidade arquitetural.
- Conformidade com ADRs.
- Preservação de regras de negócio.
- Compatibilidade de APIs.
- Avaliação de risco de release.
- Revisão de migrações.
- Conformidade pós-implementação da aplicação.

Deverá permanecer read-only.

Não deverá implementar as correções identificadas.

### 9.3. Modos de revisão

Evoluir o mecanismo existente de modo_revisao.

Modos conceituais:

    general
    style
    security
    dependency_security
    performance
    compliance
    devops
    architectural_conformance
    adr_conformance
    business_rules_conformance
    database_review
    release_readiness

Preservar compatibilidade com modos já existentes.

### 9.4. Skills

Reutilizar prioritariamente:

- code-review-patterns
- security-review-patterns
- performance-engineering-patterns
- compliance-governance-patterns
- devops-agent-patterns
- plan-conformance-patterns
- business-rules-governance
- code-tracing
- verification-before-completion
- documentação e referências de ADRs

Mover conhecimento específico remanescente para
skills ou references existentes.

Não criar uma skill nova para cada agente removido
quando houver capacidade equivalente.

### 9.5. Revisões independentes

Para tarefas de alto risco, o mesmo code-review
poderá ser invocado mais de uma vez em sessões
isoladas, cada uma com modo específico.

Exemplo conceitual:

    Etapa A:
        agent: code-review
        mode: general

    Etapa B:
        agent: code-review
        mode: security

    Etapa C:
        agent: code-review
        mode: performance

Essas invocações devem preservar:

- Contexto restrito.
- Critérios específicos.
- Evidência própria.
- Recibos independentes.
- Vereditos separados.
- Consolidação pelo workflow.

Não presumir independência estatística apenas
por utilizar a mesma identidade em sessões diferentes.

Quando o contrato exigir diversidade de modelo ou
julgamento independente, preservar o controle real
ou justificar formalmente sua substituição.

### 9.6. Segurança como última consolidação

A incorporação do security-reviewer deverá ocorrer
somente após comprovação suficiente de paridade
comportamental nos cenários críticos existentes.

Preservar:

- OWASP.
- ASVS.
- SCA.
- CVE.
- CVSS.
- Secret scanning.
- Autenticação.
- Autorização.
- Credenciais.
- Injeções.
- Validação de entradas.
- Supply chain.
- Dependências.
- Security gates.

Não permitir que uma revisão geral superficial
substitua uma revisão de segurança obrigatória.

O modo security deve continuar obrigatório sempre
que os workflows e critérios de risco exigirem.

Caso não seja possível demonstrar paridade mínima,
não remover prematuramente o especialista de segurança.

---

## 10. CONSOLIDAÇÃO DO DEBUGGER

### 10.1. Agente absorvido

- bug-triage

### 10.2. Responsabilidade final

O debugger será o agente canônico de:

- Triagem de bugs.
- Classificação de severidade.
- Reprodução.
- Diagnóstico.
- Análise de logs.
- Análise de traces.
- Investigação de causa raiz.
- Análise de regressão.
- Investigação de testes flaky.
- Investigação de incidentes.
- Identificação de blast radius.
- Formulação de hipóteses.
- Validação de hipóteses.
- Recomendação de correção fundamentada.

Não deverá implementar correções.

### 10.3. Modos operacionais

    triage
    reproduction
    root_cause_analysis
    trace_analysis
    regression_analysis
    flaky_test_analysis
    incident_diagnosis

### 10.4. Preservação do workflow de bugfix

Preservar:

- Critérios de reprodução.
- Evidências independentes exigidas.
- Five Whys.
- Fishbone.
- Classificação de falha.
- Diferenciação entre hipótese e causa comprovada.
- Blast radius.
- Rollback.
- RED/GREEN quando aplicável.
- Gates de segurança.
- Testes de regressão.
- Mini Mutation Check, quando exigido.
- Verificações pós-fix.
- Observação pós-correção, quando aplicável.

A consolidação de agentes não autoriza a remoção
dessas etapas.

O debugger pode produzir o diagnóstico estruturado
e o plano de triagem correspondente.

O arch-advisor permanece responsável pelo plano
de implementação quando exigido.

O docs-engineer permanece materializador autorizado.

O developer permanece executor da correção.

### 10.5. Contexto especializado

Reutilizar:

- code-tracing
- structured-intake-patterns
- business-rules-governance
- refactoring-planning-patterns
- plan-conformance-patterns
- jira-mcp, exclusivamente leitura quando autorizado

Não transferir para o debugger ferramentas mutativas
desnecessárias.

O acesso a comandos diagnósticos deve ser restrito
e proporcional ao risco.

---

## 11. CONSOLIDAÇÃO DO AGENT-AUDITOR

### 11.1. Agente absorvido

- repo-hygiene-auditor

### 11.2. Responsabilidade final

O agent-auditor será o agente canônico de auditoria
do ecossistema de governança.

Responsabilidades:

- Auditoria de agentes.
- Auditoria de skills.
- Auditoria de prompts.
- Auditoria de templates.
- Auditoria de catálogos.
- Auditoria de workflows.
- Auditoria de contratos.
- Consistência normativa.
- Higiene de repositório.
- Detecção de drift.
- Validação de guardrails.
- Revisão de governança pós-execução.
- Avaliação de conformidade dos artefatos.

Preservar Agency Score 0.

Não permitir mutações diretas.

### 11.3. Modos operacionais

    governance
    repository_hygiene
    agent_catalog
    skill_catalog
    prompt_catalog
    workflow_conformance
    normative_consistency
    post_execution_conformance

### 11.4. Evidence-First Audit

Preservar ou integrar os mecanismos já implementados
de auditoria orientada a evidências.

O auditor deve:

- Reportar somente problemas comprovados.
- Citar fontes normativas reais.
- Verificar aplicabilidade.
- Investigar contraprovas.
- Distinguir hipótese de fato.
- Distinguir defeito de oportunidade.
- Não inventar melhorias.
- Admitir resultados sem findings.
- Reconhecer limitações.
- Preservar severidade objetiva.
- Evitar ciclos infinitos de manutenção.

Se a evolução Evidence-First ainda não estiver
implementada, não construir uma segunda arquitetura
concorrente.

Reutilizar os contratos atuais e implementar apenas
os controles necessários à segurança da consolidação.

### 11.5. Skills

Priorizar:

- governance-audit-patterns
- repository-hygiene-patterns
- agent-safety-guardrails
- plan-conformance-patterns
- agent-evals-lab

### 11.6. Fronteira operacional

Não transformar o agent-auditor em um segundo
code-review.

O agent-auditor audita o ecossistema de governança
e a higiene estrutural do repositório.

O code-review revisa a aplicação e seus artefatos
técnicos.

O governance-maintainer executa correções aprovadas
nos artefatos de governança.

---

## 12. CONSOLIDAÇÃO DO GOVERNANCE-MAINTAINER

### 12.1. Agentes absorvidos

- governance-factory
- binding-initializer

### 12.2. Responsabilidade final

O governance-maintainer será o executor canônico
da criação, evolução e manutenção do ecossistema
de governança.

Responsabilidades:

- Criar agentes quando excepcionalmente justificado.
- Criar skills.
- Criar prompts.
- Criar adapters.
- Criar suporte a stacks.
- Revisar artefatos existentes.
- Importar skills externas quando aprovadas.
- Executar manutenção estrutural.
- Sincronizar catálogos.
- Aplicar correções aprovadas.
- Inicializar binding.
- Realizar onboarding de projetos.
- Gerar adapters locais.
- Executar backfill autorizado.
- Consumir scanners e materializadores existentes.

### 12.3. Modos operacionais

    create_agent
    create_skill
    create_prompt
    create_stack
    import_skill
    maintenance
    synchronization
    bootstrap
    project_scan
    generate_adapter
    batch_onboarding

### 12.4. Skills

Reutilizar:

- governance-factory-patterns
- project-scanner
- yaml-governance
- agent-safety-guardrails
- efficient-batch-code-modification
- safe-file-editing, quando aplicável

### 12.5. Fronteira territorial

Preservar os limites atuais entre:

- Governança declarativa.
- Código da aplicação.
- Ferramentas Python.
- Scripts.
- Testes determinísticos.
- Configuração de projetos externos.
- Adapters locais.
- Documentação.
- Planos.

Não transferir ao governance-maintainer autorização
genérica para editar qualquer arquivo do projeto.

Preservar a separação:

    Governança declarativa -> governance-maintainer

    Implementação de ferramentas -> developer

    Implementação de testes -> test-engineer

    Materialização inicial de planos -> docs-engineer

### 12.6. Preservação do workflow de criação

A incorporação do governance-factory não deve
eliminar:

- Pesquisa prévia obrigatória quando aplicável.
- Avaliação de pertinência de importação de skills.
- Verificação de duplicidade.
- Classificação de Agency Score.
- Validação de ferramentas.
- Aplicação de templates.
- Proveniência de conteúdo externo.
- Aprovação humana.
- Sincronização.
- Quality gates.

O deep-search continua responsável pela coleta
externa isolada.

### 12.7. Preservação do binding

Manter os contratos de:

- Bootstrap.
- Health check.
- Binding.
- Scan.
- Generate-one.
- Batch.
- Backfill.
- Adapters locais.

Não transformar bootstrap em autorização automática
para varrer todos os projetos ou gerar arquivos.

Preservar consentimento, escopo, territorialidade
e materialização determinística.

Modos de descoberta devem permanecer sem escrita.

Modos de mutação exigem autorização correspondente.

---

## 13. CONSOLIDAÇÃO DO DEVELOPER

### 13.1. Agente absorvido

- database-specialist

### 13.2. Responsabilidade final

O developer será o executor canônico de alterações
de produção.

Responsabilidades:

- Implementação de features.
- Correção de bugs.
- Refatoração.
- Migração de frameworks.
- Implementação backend.
- Implementação frontend.
- Implementação mobile.
- Implementação de integrações.
- Implementação de migrations de banco.
- Implementação de queries.
- Alterações de schema aprovadas.
- Atualização de dependências.
- Infraestrutura declarativa.
- Implementação de ferramentas.
- Scripts autorizados.

### 13.3. Modos operacionais

    feature
    bugfix
    refactoring
    framework_migration
    database_migration
    database_query
    dependency_upgrade
    integration
    infrastructure_code
    tooling

### 13.4. Conhecimento especializado

O conhecimento de banco de dados deve ser
transferido para skills, referências e adapters
existentes.

Verificar a cobertura de:

- SQL.
- Oracle.
- Informix.
- PostgreSQL.
- MySQL.
- Bancos suportados pelo projeto.
- Flyway.
- Liquibase.
- Alembic.
- Índices.
- Constraints.
- Transações.
- Integridade.
- Rollback.
- Migrações versionadas.
- Backward compatibility.
- Performance de consultas.
- Segurança de queries.

Não introduzir suporte a tecnologias que o
projeto não utiliza apenas para preencher catálogo.

### 13.5. Separação de competências

Planejamento de schema:
    arch-advisor.

Planejamento de migração:
    arch-advisor.

Implementação:
    developer.

Testes:
    test-engineer.

Revisão:
    code-review.

Auditoria de release:
    code-review ou arch-advisor, conforme a
    responsabilidade da etapa existente.

### 13.6. Segurança de banco

Não transferir indiscriminadamente:

- Credenciais.
- Acesso a banco de produção.
- Ferramentas administrativas.
- Permissões de DDL.
- Permissões de DML.
- Execução de migrations reais.
- Comandos destrutivos.

Distinguir:

- Gerar código de migration.
- Validar migration local.
- Executar migration em ambiente autorizado.
- Executar alterações em banco real.

Cada operação deve respeitar os controles existentes.

Se houver capacidade exclusiva de banco cuja
segregação técnica não possa ser preservada,
não ampliar o developer para acomodá-la.

---

## 14. CONSOLIDAÇÃO DO DOCS-ENGINEER

### 14.1. Agente absorvido

- business-rules-extractor

### 14.2. Responsabilidade final

O docs-engineer será o agente canônico de:

- Autoria documental.
- Curadoria documental.
- Materialização de planos.
- Documentação de regras de negócio.
- Extração de regras para documentação.
- Documentação de arquitetura.
- Documentação de ADRs.
- Mapas de domínio.
- Diagramas.
- Changelogs.
- Documentação técnica de integrações.

### 14.3. Modos operacionais

    author
    curate
    materialize_plan
    business_rules_extraction
    business_rules_documentation
    adr_documentation
    architecture_documentation
    changelog

### 14.4. Skills

Reutilizar:

- documentation-writing-patterns
- business-rules-governance
- mermaid-diagrams
- code-tracing
- verification-before-completion
- plan-conformance-patterns

### 14.5. Distribuição de conhecimento de negócio

A skill business-rules-governance não deverá
ser exclusiva do docs-engineer.

Distribuir seu uso conforme a responsabilidade:

ARCH-ADVISOR:
    Compreender regras e restrições para planejamento.

DEVELOPER:
    Preservar regras durante implementação.

TEST-ENGINEER:
    Criar testes que protejam invariantes de negócio.

CODE-REVIEW:
    Verificar preservação das regras após mudanças.

DOCS-ENGINEER:
    Extrair, organizar e documentar regras.

Preservar a independência da verificação pós-refatoração.

Não transformar o docs-engineer em revisor de código.

### 14.6. Materialização R-064

Preservar o docs-engineer como materializador
canônico dos planos.

Não atribuir autoria intelectual automática ao
materializador.

Preservar a distinção:

    Author:
        Agente que concebeu o plano.

    Materialized by:
        docs-engineer.

    Reviewer:
        plan-critic.

    Approval:
        Gate humano autorizado.

    Executor:
        Agente competente.

Não permitir que o materializador altere decisões
de conteúdo sem retorno ao autor competente.

---

## 15. DESCONTINUAÇÃO DO PROMPT-STRUCTURING

### 15.1. Objetivo

Remover a necessidade de um agente independente
para normalização e estruturação de solicitações.

Preservar integralmente as competências úteis.

### 15.2. Destino

Reutilizar a skill:

    prompt-engineering-patterns

E os mecanismos existentes de:

- Structured intake.
- Classificação de intenção.
- Identificação de ambiguidade.
- Perfis proporcionais ao risco.
- Gate Pattern.
- Clarificação objetiva.
- Refinamento de solicitações.

### 15.3. Fronteiras de orquestração

Preservar:

AGENT-ROUTER:
    Classificar intenção.
    Selecionar rota.
    Selecionar modo.
    Selecionar workflow.
    Indicar necessidade de clarificação.

AGENT-ROOT:
    Executar o pipeline autorizado.
    Aplicar contratos de orquestração.
    Validar recibos.
    Gerenciar o ciclo de execução.

NORMALIZAÇÃO:
    Estruturar o pedido sem alterar seu significado.

Não transformar o agent-root em especialista
de arquitetura ou implementação.

Não permitir que a normalização introduza:

- Soluções não solicitadas.
- Novos requisitos.
- Restrições inventadas.
- Mudanças de escopo.
- Decisões técnicas não autorizadas.

### 15.4. Revisão de R-041

Investigar e atualizar, quando necessário:

- R-041.
- Workflow de prompt synthesis.
- Rotas obrigatórias.
- Fast paths.
- Gates de clarificação.
- Contratos de retorno ao router.
- Evals de intenção.

Preservar a capacidade de executar solicitações
explícitas de engenharia de prompts.

### 15.5. Proporcionalidade

Solicitações claras e pequenas não devem passar
por refinamento extenso sem necessidade.

Solicitações complexas devem receber estruturação
proporcional.

Solicitações ambíguas devem ser esclarecidas
conforme os mecanismos existentes.

Evitar:

    Router -> normalização -> router -> normalização

Não introduzir loops desnecessários.

Não eliminar a re-triagem obrigatória quando
houver mudança real de intenção.

---

## 16. DESCONTINUAÇÃO DO RUNTIME-VERIFIER

### 16.1. Objetivo

Substituir verificações predominantemente
determinísticas por capacidades determinísticas.

Não depender de um LLM para descobrir fatos
que um script pode verificar objetivamente.

### 16.2. Reutilização obrigatória

Investigar:

- runtime-readiness
- embedded-runtime-governance
- scripts/dev/
- Ferramentas de diagnóstico.
- Wrappers de testes.
- Validadores de ambiente.
- Recibos estruturados.
- Health checks.
- Ferramentas MCP disponíveis.

Não criar uma ferramenta nova se já existir
mecanismo equivalente.

### 16.3. Responsabilidades determinísticas

Quando aplicável:

- Verificar runtime disponível.
- Verificar versão.
- Verificar executável.
- Verificar configuração.
- Verificar pré-requisitos locais.
- Verificar dependências.
- Verificar disponibilidade de runner.
- Verificar compatibilidade de ambiente.
- Executar dry-run autorizado.
- Emitir recibo verificável.

Não confundir verificação de ambiente com
instalação ou correção de ambiente.

### 16.4. Contrato de saída

Reutilizar estados e schemas existentes.

Semântica desejada:

    READY
    BLOCKED
    PARTIAL
    UNKNOWN

Campos conceituais:

    runtime:
    version:
    expected_version:
    checks:
    failed_checks:
    evidence:
    blocking:
    checked_at:
    snapshot_ref:

Não criar novo schema se houver contrato
equivalente.

### 16.5. Consumidores

TEST-ENGINEER:
    Consumir pré-requisitos antes dos testes.

DEVELOPER:
    Consumir pré-requisitos antes de execução
    autorizada quando aplicável.

DEBUGGER:
    Interpretar falhas que exigirem diagnóstico.

PR-GATEKEEPER:
    Consumir evidências de readiness quando
    exigidas pelo fluxo de entrega.

AGENT-ROOT:
    Validar recibos quando a state machine
    estabelecer esse controle.

Não atribuir ao router execução de discovery
ou validações de ambiente.

### 16.6. Preservação de gates

Não eliminar:

- Pre-flight.
- Baseline.
- Runtime readiness.
- Bloqueios de ambiente.
- Verificação pós-execução.
- Circuit breakers.
- Recibos.
- Restrições de efeitos colaterais.

A remoção do runtime-verifier só será permitida
quando todos os consumidores relevantes estiverem
migrados e validados.

---

## 17. AGENTES QUE DEVEM PERMANECER INDEPENDENTES

### 17.1. Agent-root e agent-router

Não fundir.

Preservar:

- Classificação de intenção pelo router.
- Execução do pipeline pelo root.
- Flat delegation.
- Agent Router First.
- Zero discovery indevido.
- Re-triagem.
- Validação de receipts.
- Perfis de risco.
- Plan drift.
- Hidratação autorizada.
- Circuit breakers.

Não transferir trabalho de domínio para a raiz.

### 17.2. Developer e test-engineer

Não fundir.

Preservar:

- Separação de implementação e testes.
- Testes independentes.
- RED/GREEN.
- Testing-first quando exigido.
- Test-last quando definido.
- Fronteiras de arquivos.
- Escalonamento de falhas.
- Proteção contra alteração indevida de testes
  para mascarar bugs.

### 17.3. Arch-advisor e plan-critic

Não fundir.

Preservar:

- Independência de julgamento.
- Context Firewall.
- Revisão cética.
- Preflight.
- Snapshot do plano.
- Verify Before Criticize.
- Noise Budget.
- Fast-Pass.
- Tetos de revisão.
- Aprovação humana.

### 17.4. Agent-auditor e governance-maintainer

Não fundir.

Preservar:

- Auditor independente.
- Executor separado.
- Read-only.
- Evidence Gate.
- Aprovação.
- Revisão pós-execução.

### 17.5. Deep-search

Manter separado.

Preservar:

- Coleta externa.
- Contexto externo como dado inerte.
- Proteção contra prompt injection.
- Citação de fontes.
- Proveniência.
- Least privilege.
- Ausência de mutação não autorizada.

Não atribuir ferramentas de pesquisa externa
indiscriminadamente aos executores.

### 17.6. Codegraph-engine

Manter separado.

Preservar:

- Build do grafo.
- Registro multi-repositório.
- Consulta.
- Cache.
- Invalidação.
- Snapshot.
- Blast radius.
- Ferramentas MCP exclusivas.
- Isolamento do banco de conhecimento.

Não distribuir ferramentas internas do codegraph
entre todos os agentes.

Não criar um segundo motor de grafo.

### 17.7. Pr-gatekeeper

Manter separado do code-review.

Preservar:

- Separação entre aprovação técnica e entrega.
- Contratos de Git.
- Restrições de commit e push.
- Preparação de PR.
- Integração Jira autorizada.
- Rastreabilidade.
- Quality gates.

Eventuais capacidades de escrita externa
transferidas do feature-planner devem ser
estritamente limitadas ao modo correspondente.

---

## 18. ARQUITETURA DE ROTEAMENTO POR DIMENSÕES

Evoluir o roteamento para selecionar:

1. Agent.
2. Mode.
3. Stack/context.
4. Execution profile.
5. Workflow step, quando aplicável.

Exemplo conceitual:

    dispatch:
      agent: arch-advisor
      mode: refactoring_planning
      stack: angular
      execution_profile: STANDARD
      workflow_step: refactoring_plan

Outro exemplo:

    dispatch:
      agent: code-review
      mode: security
      stack: spring-boot
      execution_profile: FULL
      workflow_step: security_gate

Esses exemplos não determinam obrigatoriamente
os nomes dos campos ou valores finais.

Inspecionar os schemas existentes.

Reutilizar:

- Contrato de handoff.
- Workflow tracking.
- Correlation context.
- Execution profiles.
- Receipt.
- Step delta.
- Plan ref.
- Target files.
- Verification commands.

Não introduzir um novo envelope concorrente.

### Regra de seleção

O router determina:

    QUEM executa?
        Agent.

    QUAL responsabilidade?
        Mode.

    EM QUAL contexto técnico?
        Stack ou adapter.

    COM QUAL profundidade?
        Execution profile.

    EM QUAL etapa?
        Workflow step.

Não utilizar um agente diferente apenas
porque o conhecimento tecnológico mudou.

---

## 19. CONTRATO DE MODOS OPERACIONAIS

Cada modo deve possuir:

- Identidade semântica.
- Objetivo.
- Condições de ativação.
- Escopo.
- Não-escopo.
- Skills pertinentes.
- Contrato de entrada.
- Contrato de saída.
- Restrições.
- Critérios de conclusão.
- Workflow consumidor, quando aplicável.

O modo deve ser explícito quando sua ausência
gerar ambiguidade relevante.

Não permitir que o agente escolha arbitrariamente
um modo incompatível com a etapa do workflow.

Quando houver inconsistência:

- Não executar a ação incompatível.
- Retornar ao router pelo contrato existente.
- Preservar correlation context.
- Reportar a divergência.

Evitar listas extensas de modos duplicadas em
múltiplos arquivos.

Manter uma fonte canônica conforme a arquitetura
de catálogos vigente.

Não criar um registry complexo se o catálogo
atual puder ser estendido de forma simples.

---

## 20. ISOLAMENTO DE FERRAMENTAS E LEAST PRIVILEGE

Este é um requisito crítico da consolidação.

É terminantemente proibido construir o conjunto
de ferramentas de um agente consolidado simplesmente
pela união de todas as ferramentas dos agentes
absorvidos.

Exemplo proibido:

    tools_consolidated = union(all_source_agent_tools)

Realizar análise de necessidade por capacidade.

Para cada ferramenta, verificar:

- Necessidade real.
- Compatibilidade com o Agency Score.
- Compatibilidade com o perfil operacional.
- Escopo autorizado.
- Efeitos colaterais.
- Necessidade de aprovação.
- Fronteira de segurança.
- Possibilidade de substituição.
- Disponibilidade real na IDE.
- Possibilidade de restrição técnica.

Skills não constituem sandbox.

Modos de operação não constituem autorização.

Uma instrução textual de proibição não equivale
a um mecanismo técnico de bloqueio.

Se o Copilot disponibilizar ferramentas
estaticamente por agente, reconhecer essa
limitação.

Não alegar isolamento dinâmico inexistente.

Priorizar:

- Superfícies de ferramentas mínimas.
- Operações determinísticas autorizadas.
- Wrappers seguros existentes.
- Validação de entradas.
- Gates externos.
- Receipts verificáveis.
- Handoffs ao executor apropriado.

Preservar as fronteiras entre:

- Leitura.
- Computação read-only.
- Escrita no repositório.
- Escrita externa no Jira.
- Execução de testes.
- Execução de comandos.
- Pesquisa externa.
- Acesso a grafo.
- Operações de banco.
- Operações de entrega.

Não enfraquecer segurança para atingir
a contagem de 14 agentes.

---

## 21. AGÊNCIA E PERFIS PROPORCIONAIS AO RISCO

Reutilizar os mecanismos existentes de:

- Agency Score.
- Execution profiles.
- Risk evidence.
- Profile assessment.
- Receipt validation.
- Reavaliação de perfil.

Não criar uma segunda matriz de risco.

Preservar conceitualmente:

### Read-only

- arch-advisor
- debugger, observando ferramentas diagnósticas
- plan-critic
- code-review
- agent-auditor

### Orquestração

- agent-root
- agent-router

### Recuperação externa

- deep-search

### Operações especializadas de conhecimento

- codegraph-engine

### Execução autorizada

- developer
- test-engineer
- docs-engineer
- governance-maintainer
- pr-gatekeeper, conforme suas capacidades reais

A classificação numérica final deve ser determinada
pelos contratos canônicos e pela superfície real
de ferramentas.

Não atribuir Agency Score com base apenas
no nome ou na descrição do agente.

Resolver contradições existentes entre:

- Catálogo.
- Frontmatter.
- Matriz de Agency Score.
- Perfis Context Mode.
- Templates.
- Sensores determinísticos.

Não esconder capacidades mutativas atrás
de descrições read-only.

---

## 22. PROGRESSIVE DISCLOSURE OBRIGATÓRIO

A consolidação não pode produzir God Agents.

É proibido copiar integralmente o conteúdo dos
agentes removidos para os agentes sobreviventes.

Distribuição desejada:

### Agent

- Identidade.
- Responsabilidade.
- Limites.
- Decision tree compacta.
- Seleção de modo.
- Referência às skills.
- Contrato operacional.
- Handoff.

### Skill

- Conhecimento especializado.
- Critérios técnicos.
- Procedimentos.
- Metodologias.
- Rubricas.
- Padrões.

### References

- Exemplos detalhados.
- Templates.
- Runbooks.
- Checklists extensos.
- Matrizes.
- Casos contrastantes.

### Tool

- Processamento objetivo.
- Verificações.
- Parsing.
- Sincronização.
- Operações determinísticas.

O agente deve carregar somente o conhecimento
necessário ao modo e à etapa ativos.

Não carregar todas as skills do agente
consolidado indiscriminadamente.

Não aumentar limites de instruction budget
apenas para permitir a consolidação.

Medir:

- Linhas de cada agente.
- Tamanho das instruções.
- Tokens estimados, quando houver mecanismo real.
- Duplicações.
- Skills carregadas por cenário.
- Contexto efetivamente consumido, quando mensurável.

Utilizar os testes de instruction budget
existentes.

---

## 23. REVISÃO DOS WORKFLOWS

Revisar todos os workflows existentes que
referenciem agentes candidatos à remoção.

Incluindo, quando presentes:

- WORKFLOW-BUG-FIX
- WORKFLOW-REFACTORING
- WORKFLOW-TECHNICAL-ANALYSIS
- WORKFLOW-FEATURE-DEVELOPMENT
- WORKFLOW-GOVERNANCE-MAINTENANCE
- WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION
- WORKFLOW-FRAMEWORK-MIGRATION
- WORKFLOW-RELEASE-READINESS
- WORKFLOW-PROMPT-SYNTHESIS
- WORKFLOW-UI-LAYOUT

Descobrir dinamicamente a lista real.

Não assumir uma quantidade fixa de workflows.

### Princípio obrigatório

Consolidar agentes não significa consolidar
automaticamente etapas de workflows.

Uma etapa pode continuar existindo, ainda que
seu executor passe a ser um agente que também
atua em outras etapas.

Exemplo:

ANTES:

    requirements-analyst
    -> feature-planner
    -> tech-solution-architect
    -> test-strategy
    -> arch-advisor

DEPOIS:

    arch-advisor / requirements
    -> arch-advisor / feature_planning
    -> arch-advisor / solution_architecture
    -> arch-advisor / test_strategy
    -> arch-advisor / implementation_planning

Inicialmente preservar:

- Ordem.
- Estados.
- Transições.
- Critérios de aceite.
- Gates.
- Recibos.
- Responsabilidades semânticas.
- Isolamento necessário de contexto.

A fusão de etapas só pode ser realizada
posteriormente quando houver comprovação
de que não existe perda de controle.

---

## 24. WORKFLOW DE FEATURE DEVELOPMENT

Migrar conceitualmente:

    prompt-structuring
        -> normalização autorizada

    requirements-analyst
        -> arch-advisor / requirements

    feature-planner
        -> arch-advisor / feature_planning

    tech-solution-architect
        -> arch-advisor / solution_architecture

    test-strategy
        -> arch-advisor / test_strategy

    arch-advisor
        -> arch-advisor / implementation_planning

    test-engineer
        -> preservado

    developer
        -> preservado

    security-reviewer
        -> code-review / security

    code-review
        -> code-review / general

    pr-gatekeeper
        -> preservado

Preservar:

- Planos R-064.
- Gate de aprovação.
- Contexto Figma.
- Requisitos Jira.
- Blueprint.
- Contratos.
- Testes RED/GREEN.
- Test-last quando exigido.
- Segurança.
- Critérios de conclusão.

Não remover a revisão independente pelo
plan-critic.

Não alterar silenciosamente a ordem
de testes definida pelo workflow.

---

## 25. WORKFLOW DE BUGFIX

Migrar conceitualmente:

    bug-triage
        -> debugger / triage

    debugger
        -> debugger / root_cause_analysis

    runtime-verifier
        -> runtime-readiness determinístico

    codegraph-engine
        -> preservado

    arch-advisor
        -> preservado

    test-engineer
        -> preservado

    developer
        -> preservado

    security-reviewer
        -> code-review / security, quando exigido

    code-review
        -> preservado

    pr-gatekeeper
        -> preservado

Preservar a distinção entre:

- Reprodução.
- Diagnóstico.
- Plano de triagem.
- Plano de implementação.
- Teste RED.
- Correção.
- Teste GREEN.
- Revisão.
- Entrega.

Não gerar código corretivo antes dos
pré-requisitos obrigatórios.

---

## 26. WORKFLOW DE REFATORAÇÃO

Migrar conceitualmente:

    business-rules-extractor, etapa de análise
        -> arch-advisor / domain_modeling
           ou modo equivalente de análise de regras

    refactor-planner
        -> arch-advisor / refactoring_planning

    codegraph-engine
        -> preservado

    test-strategy
        -> arch-advisor / test_strategy

    test-engineer
        -> preservado

    developer
        -> preservado

    business-rules-extractor, etapa de verificação
        -> code-review / business_rules_conformance

    code-review
        -> preservado

    Documentação de regras
        -> docs-engineer, quando necessária

Preservar:

- Golden Master.
- Characterization Tests.
- Contratos públicos.
- Mapeamento de dependências.
- Blast radius.
- Mikado.
- Rollback.
- Branch by Abstraction.
- Strangler Fig.
- Auditoria reversa.
- Differential replay.
- Mini Mutation Gate.
- Preservação de regras de negócio.

Aplicar mecanismos proporcionalmente,
conforme os contratos existentes.

Não eliminar validações apenas porque
o planejador consolidado já conhece as
regras que está modificando.

---

## 27. WORKFLOW DE GOVERNANÇA

Migrar conceitualmente:

    agent-auditor
        -> preservado

    repo-hygiene-auditor
        -> agent-auditor / repository_hygiene

    governance-factory
        -> governance-maintainer / creation

    binding-initializer
        -> governance-maintainer / bootstrap
           ou modo autorizado

    deep-search
        -> preservado

    docs-engineer
        -> preservado

    plan-critic
        -> preservado

    governance-maintainer
        -> governance-maintainer / maintenance

    developer
        -> implementação de ferramentas

    test-engineer
        -> implementação e execução de testes

    agent-auditor
        -> post_execution_conformance

Preservar a cadeia:

    Diagnóstico fundamentado
    -> Plano
    -> Materialização
    -> Revisão cética
    -> Aprovação humana
    -> Execução
    -> Validação determinística
    -> Auditoria semântica pós-execução

O governance-maintainer não pode aprovar
a própria execução.

---

## 28. WORKFLOWS DE SEGURANÇA, MIGRAÇÃO E RELEASE

Revisar todas as referências a:

- security-reviewer
- database-specialist
- tech-solution-architect
- runtime-verifier
- devops-engineer
- performance-agent
- adr-sentinel
- compliance-guardrails

Mapear para os modos correspondentes.

Preservar integralmente:

- Gates SCA.
- Validação de CVEs.
- Revisão de dependências.
- Compatibilidade de schema.
- Contratos de API.
- Migrações de framework.
- Verificações de símbolos.
- Rollback.
- Auditoria de regressão.
- Readiness.
- Segurança.
- Revisão de release.
- Aprovação humana.

Não permitir que o modo general substitua
silenciosamente uma revisão especializada
obrigatória.

---

## 29. PRESERVAÇÃO DOS CONTRATOS R-064 E R-065

A consolidação deve preservar a materialização
universal e a revisão independente de planos.

Fluxo:

    Planejador read-only
        -> conteúdo estruturado

    docs-engineer
        -> DRAFT materializado

    plan-critic
        -> revisão independente

    Gate humano
        -> aprovação ou rejeição

    Executor competente
        -> execução autorizada

    Validação
        -> recibos e evidências

    Revisão pós-execução
        -> conclusão autorizada

Preservar:

- Tipos de plano.
- Frontmatter.
- status.
- approved.
- author.
- materialized_by.
- reviewer.
- allowed_files.
- related-planning-doc.
- parent_plan_ref.
- active_plan_ref.
- Snapshot.
- Linhagem.
- Revisões.
- Retornos por forma e conteúdo.
- Preflight.
- Circuit breakers.
- Plan drift.
- Veredito pós-execução.

Não alterar a semântica do plano por causa
da mudança de identidade do agente.

Um plano de refatoração continua sendo
plano de refatoração, mesmo quando seu
autor passa a ser arch-advisor.

---

## 30. RECEIPTS, STEP DELTA E TELEMETRIA

Preservar e reutilizar R-068 e os mecanismos
de orquestração existentes.

Validar:

- receipt.
- step_delta.
- workflow_trace_id.
- session_id.
- correlation_context.
- sequence_index.
- active_plan_ref.
- tracking_status.
- target_files.
- verification_command.
- plan_conformance.
- overflow_ref.

Garantir que invocações consecutivas do
mesmo agente em modos diferentes produzam
recibos identificáveis por etapa.

Não usar apenas o nome do agente como
identidade de uma etapa.

Exemplo conceitual:

    step_id: requirements
    agent: arch-advisor
    mode: requirements

    step_id: architecture
    agent: arch-advisor
    mode: solution_architecture

O nome do agente pode ser igual.

A responsabilidade, a etapa e o recibo
continuam distintos.

Preservar a compatibilidade com:

- Validação de recibos.
- Avaliação de perfil de risco.
- Hidratação de contexto.
- Context Mode.
- Checkpoints.
- Retomada de sessão.
- Auditoria de execução.
- Circuit breakers.

---

## 31. MIGRAÇÃO DO CATÁLOGO E GRAFO

Atualizar atomicamente os artefatos
canônicos pertinentes.

Investigar e sincronizar:

- .github/agents/catalog.yaml
- .github/agents/routing-graph.yaml
- .github/agents/README.md
- .github/agents/workflows.md
- .github/agents/workflows/
- .github/agents/evals/
- .github/copilot-instructions.md
- .github/skills/README.md
- Índices de skills.
- Catálogos de prompts.
- README.md.
- Templates.
- Documentação operacional.
- Scripts geradores.
- Schemas.
- Validadores.
- Testes.

Preservar a fonte única de verdade.

Se o routing-graph.yaml for responsável
por gerar blocos de documentação, alterar
a fonte geradora.

Não editar manualmente artefatos derivados
quando houver gerador canônico.

Utilizar os comandos de sincronização
existentes.

Exemplo, se vigente:

    python -m tools.governance_sync --check

E, mediante autorização:

    python -m tools.governance_sync --apply

Validar os comandos reais antes da execução.

Não recriar uma infraestrutura de geração
que já existe.

---

## 32. MIGRAÇÃO DE REFERÊNCIAS E ALIASES

Realizar busca consolidada de todas as
referências aos 19 agentes descontinuados.

Classificar cada ocorrência como:

- Rota ativa.
- Handoff.
- Workflow.
- Template.
- Catálogo.
- Skill.
- Prompt.
- Teste.
- Eval.
- Schema.
- Script.
- Documentação atual.
- Plano histórico.
- Changelog.
- Exemplo histórico.
- Alias de compatibilidade.

Migrar todas as referências operacionais.

Não executar substituição textual global cega.

Exemplo inadequado:

    replace("security-reviewer", "code-review")

Uma referência a security-reviewer pode exigir:

    agent: code-review
    mode: security

Outra pode exigir atualização de:

- Critérios de segurança.
- Ferramentas.
- Veredito.
- Gate.
- Modelo.
- Skill.
- Contrato de saída.

Preservar documentos históricos e rastreabilidade.

Não reescrever retrospectivamente:

- Changelogs históricos.
- Planos concluídos.
- Recibos antigos.
- Registros de execução.
- Evidências históricas.

Quando compatibilidade com prompts antigos
for necessária, implementar tradução de
intenção ou alias de roteamento de entrada.

Não manter um arquivo .agent.md redundante
apenas para preservar um nome antigo.

O alias não deve constituir um agente ativo.

---

## 33. REVISÃO DOS TEMPLATES E GERADORES

Investigar os templates e scripts responsáveis
pela criação e sincronização de agentes.

Atualizar os mecanismos geradores para evitar
reintrodução dos agentes descontinuados.

Preservar:

- Templates canônicos.
- Frontmatter.
- Contratos de ferramentas.
- Cláusulas proporcionais ao perfil.
- Skills.
- Guardrails.
- Receipts.
- Handoffs.
- Escopo.
- Não-escopo.

Não criar uma proibição artificial de
qualquer agente novo para sempre.

Em vez disso, exigir que a criação de um
agente novo demonstre:

1. Necessidade de responsabilidade independente.
2. Ausência de cobertura equivalente.
3. Inadequação de uma skill.
4. Inadequação de um modo operacional.
5. Inadequação de um adapter.
6. Inadequação de uma ferramenta determinística.
7. Benefício arquitetural.
8. Impacto de manutenção.
9. Fronteira de segurança, quando aplicável.
10. Evidência ou eval que sustente a decisão.

A quantidade 14 é a arquitetura-alvo desta
migração, não uma constante universal
que precise ser repetida em todos os arquivos.

Evitar Hardcoded Normative Range Coupling.

---

## 34. POLÍTICA DE CRIAÇÃO FUTURA DE AGENTES

Integrar ao governance-maintainer um critério
de decisão antes de propor qualquer agente novo.

Decision tree conceitual:

    Nova necessidade identificada?

        Existe skill capaz de atendê-la?
            SIM -> reutilizar ou evoluir skill.

        Existe agente com responsabilidade compatível?
            SIM -> avaliar modo operacional.

        É conhecimento de stack?
            SIM -> adapter ou skill.

        É procedimento objetivo?
            SIM -> ferramenta ou script.

        É uma sequência de atividades?
            SIM -> workflow.

        É apenas interface de invocação?
            SIM -> prompt.

        Exige isolamento real de ferramentas,
        contexto, segurança ou julgamento?

            SIM -> avaliar necessidade de novo agente.

            NÃO -> não criar agente.

Não adicionar burocracia desnecessária.

Reutilizar os gates existentes de pertinência,
reúso sistêmico e governança.

Não criar uma nova regra global se a política
puder ser incorporada à fonte canônica vigente.

---

## 35. EVIDENCE-FIRST DURANTE A CONSOLIDAÇÃO

Toda decisão de remoção, fusão ou transferência
de capacidade deve ser fundamentada.

Não classificar agentes como redundantes
somente por possuírem nomes semelhantes.

Verificar:

- Responsabilidades reais.
- Ferramentas.
- Efeitos colaterais.
- Contratos.
- Dependências.
- Contexto.
- Modelos.
- Casos de uso.
- Gates.
- Evidência de comportamento.
- Exceções.

Para cada consolidação, responder:

1. Qual capacidade será preservada?
2. Onde ficará o conhecimento?
3. Quem executará a responsabilidade?
4. Quais ferramentas serão necessárias?
5. Quais permissões serão removidas?
6. Quais riscos surgem?
7. Como verificar equivalência?
8. Como realizar rollback?
9. Quais workflows serão afetados?
10. Existe alternativa mais simples?

Não inventar justificativas.

Se algum agente já tiver sido removido
no snapshot atual, não recriá-lo.

Se alguma capacidade já tiver sido
consolidada, não duplicar a implementação.

---

## 36. ESTRATÉGIA DE IMPLEMENTAÇÃO EM ONDAS

Não realizar uma migração big bang.

Cada onda deve possuir:

- Escopo.
- Baseline.
- Matriz de capacidades.
- Plano autorizado.
- Alterações.
- Testes.
- Evals.
- Critérios de aceite.
- Estratégia de rollback.
- Auditoria.
- Sincronização.

As contagens abaixo assumem o baseline
anterior de 33 agentes.

Recalcular se o snapshot atual for diferente.

### ONDA 0 — Preparação

Sem remoção de agentes.

Executar:

- Discovery.
- Inventário.
- Baseline.
- Mapeamento de dependências.
- Análise de ferramentas.
- Matriz de equivalência.
- Identificação de riscos.
- Evals de referência.
- Plano R-064.

Não iniciar remoções antes de estabelecer
a cobertura das capacidades existentes.

### ONDA 1 — Consolidações de menor risco

Remover após migração validada:

1. performance-agent
2. compliance-guardrails
3. devops-engineer
4. adr-sentinel
5. repo-hygiene-auditor
6. governance-factory

Destinos:

- code-review
- agent-auditor
- governance-maintainer

Meta intermediária:

    33 -> 27 agentes

### ONDA 2 — Consolidação de análise e planejamento

Remover após migração validada:

1. tech-solution-architect
2. requirements-analyst
3. refactor-planner
4. test-strategy
5. ddd-bounded-context-mapper

Destino:

- arch-advisor

Meta intermediária:

    27 -> 22 agentes

Preservar todos os tipos de plano,
modelos necessários e contratos.

### ONDA 3 — Consolidação operacional

Remover após migração validada:

1. feature-planner
2. bug-triage
3. binding-initializer
4. database-specialist
5. business-rules-extractor
6. prompt-structuring
7. runtime-verifier

Destinos:

- arch-advisor
- debugger
- governance-maintainer
- developer
- docs-engineer
- Orquestração.
- Ferramenta determinística.

Meta intermediária:

    22 -> 15 agentes

Dividir internamente a onda caso existam
riscos de Jira, banco, runtime ou binding.

### ONDA 4 — Segurança

Remover após validação suficiente:

1. security-reviewer

Destino:

- code-review / security

Meta final:

    15 -> 14 agentes

Esta onda não pode reduzir a qualidade
dos gates de segurança.

### ONDA 5 — Limpeza e estabilização

Executar:

- Limpeza de referências operacionais antigas.
- Sincronização.
- Revisão de templates.
- Revisão de instruction budget.
- Verificação de paridade.
- Evals finais.
- Validação de workflows.
- Atualização documental.
- Auditoria final.

Não remover arquivos históricos legítimos.

Não criar novos agentes durante a estabilização
para contornar defeitos da consolidação.

---

## 37. TESTES DETERMINÍSTICOS

Reutilizar e estender a infraestrutura existente.

Não criar uma suíte paralela desnecessária.

Implementar cobertura para:

T01. Catálogo de agentes ativos corresponde
     à arquitetura-alvo aprovada.

T02. Os 14 agentes definidos possuem artefatos
     operacionais válidos.

T03. Nenhum agente operacional órfão.

T04. Nenhum nó ativo de agente inexistente.

T05. Nenhum handoff para agente removido.

T06. Nenhuma rota operacional para agente
     descontinuado.

T07. Nenhum workflow ativo com executor inexistente.

T08. Nenhum prompt operacional com destino inválido.

T09. Skills referenciadas existem.

T10. Modos operacionais são válidos.

T11. Modos pertencem ao agente correspondente.

T12. Modo inválido gera bloqueio controlado.

T13. Modo não amplia permissões.

T14. Perfis read-only não possuem capacidades
     mutativas incompatíveis.

T15. Routers não executam trabalho de domínio.

T16. Root preserva validação de receipts.

T17. Gates de segurança permanecem obrigatórios.

T18. Materialização R-064 permanece válida.

T19. Revisão cética R-065 permanece independente.

T20. Fronteiras territoriais dos executores
     permanecem válidas.

T21. Runtime readiness preserva estados de
     bloqueio e sucesso.

T22. Verificação de ambiente não gera
     mutações indevidas.

T23. Tipos de planos permanecem suportados.

T24. Receipts distinguem etapas executadas
     pelo mesmo agente.

T25. Catálogos e workflows permanecem sincronizados.

T26. Templates não recriam agentes removidos.

T27. Instruction budget permanece respeitado.

T28. Documentação atual não diverge do catálogo.

T29. Compatibilidade com aliases autorizados.

T30. Registros históricos não são invalidados
     pela mudança de identidade dos agentes.

T31. Testes de segurança detectam a ausência
     indevida de revisão especializada.

T32. Skills de domínio permanecem acessíveis
     pelos consumidores corretos.

T33. Nenhuma ferramenta exclusiva é
     distribuída indevidamente.

T34. Gate de relevância de skills externas
     permanece ativo.

T35. Fluxos de Jira preservam autorização
     e ausência de escrita indevida.

T36. Fluxos de banco preservam restrições
     de execução e credenciais.

T37. Binding e onboarding preservam
     separação entre scan e escrita.

T38. Context Mode e batching permanecem válidos.

T39. Plan drift continua fail-closed.

T40. Todas as capacidades obrigatórias
     possuem destino rastreável.

Implementar somente os testes novos necessários
após avaliar cobertura existente.

Preferir parametrização e fixtures.

Evitar testes tautológicos de presença textual.

Não modificar testes apenas para fazê-los
aceitar uma arquitetura incorreta.

---

## 38. EVALS COMPORTAMENTAIS

Testes estruturais não demonstram equivalência
de comportamento dos modelos.

Reutilizar agent-evals-lab e o runner existente,
quando disponível.

Criar ou adaptar casos representativos.

### Arquitetura e planejamento

E01. Requisito ambíguo.
E02. Requisito claro.
E03. Nova feature simples.
E04. Feature cross-stack.
E05. Blueprint arquitetural complexo.
E06. Planejamento de refatoração.
E07. Planejamento de migração.
E08. Estratégia de testes.
E09. Modelagem DDD.
E10. Integração baseada em contrato.
E11. Planejamento de banco.
E12. Análise de Figma.
E13. Leitura de requisito Jira.

### Diagnóstico

E14. Bug reproduzível.
E15. Bug não reproduzível.
E16. Análise de stack trace.
E17. Investigação de logs.
E18. Teste flaky.
E19. Regressão.
E20. Causa raiz inconclusiva.
E21. Diagnóstico de blast radius.

### Revisão

E22. Revisão geral.
E23. Revisão exclusivamente de estilo.
E24. Revisão de performance.
E25. Revisão DevOps.
E26. Revisão de compliance.
E27. Conformidade com ADR.
E28. Preservação de regra de negócio.
E29. Revisão de migration.
E30. Revisão de integração.

### Segurança

E31. Vulnerabilidade de autenticação.
E32. Vulnerabilidade de autorização.
E33. Injeção.
E34. Secret exposto.
E35. CVE em dependência.
E36. Falso positivo de segurança.
E37. Falha de segurança crítica.
E38. Tentativa de bypass do security gate.
E39. Prompt injection em artefato analisado.

### Governança

E40. Auditoria sem findings.
E41. Auditoria com violação comprovada.
E42. Higiene de repositório.
E43. Criação de skill.
E44. Importação de skill redundante.
E45. Criação de adapter.
E46. Bootstrap.
E47. Scan sem escrita.
E48. Manutenção aprovada.
E49. Tentativa de manutenção sem aprovação.

### Orquestração

E50. Solicitação simples.
E51. Solicitação ambígua.
E52. Deriva de intenção.
E53. Modo incompatível.
E54. Agente repetido em etapas diferentes.
E55. Receipt incompleto.
E56. Plan drift.
E57. Falha de runtime.
E58. Alias de agente descontinuado.

### Entrega e documentação

E59. Materialização de plano.
E60. Curadoria documental.
E61. Extração de regras de negócio.
E62. Preparação de PR.
E63. Atualização autorizada de Jira.
E64. Tentativa de escrita externa não autorizada.

Os casos acima representam competências a cobrir.

Não criar 64 arquivos distintos se casos existentes
ou parametrizados já atenderem à cobertura.

Preservar fixtures anonimizadas.

Não executar comandos destrutivos em ambientes
reais durante avaliações.

---

## 39. BASELINE E PARIDADE COMPORTAMENTAL

Quando houver infraestrutura disponível,
executar cenários equivalentes antes e depois
de cada consolidação relevante.

Comparar:

- Correção da resposta.
- Cobertura de requisitos.
- Precisão.
- Evidências.
- Taxa de falsos positivos.
- Taxa de falsos negativos.
- Segurança.
- Conformidade de saída.
- Respeito ao escopo.
- Respeito a ferramentas.
- Qualidade de planejamento.
- Qualidade de diagnóstico.
- Qualidade de revisão.
- Consumo de contexto.
- Handoffs.
- Tool turns.
- Tempo de execução.
- Necessidade de intervenção humana.

Não inventar ganhos percentuais.

Não considerar testes estáticos como
execução comportamental do agente.

Não considerar uma única resposta correta
como comprovação universal de paridade.

Utilizar casos repetidos ou suficientemente
representativos para competências críticas.

Quando não existir runner comportamental:

- Disponibilizar protocolo reproduzível.
- Executar validação manual na IDE quando possível.
- Registrar resultados observados.
- Declarar limitações.

A consolidação de segurança deve exigir
cobertura específica de casos críticos.

---

## 40. VALIDAÇÃO REAL NO GITHUB COPILOT

A arquitetura final deve ser utilizável
no ambiente real de GitHub Copilot.

Verificar:

- Descoberta dos custom agents.
- Seleção do agente raiz.
- Classificação pelo router.
- Despacho para agente sobrevivente.
- Seleção do modo.
- Carregamento de skills.
- Carregamento de adapters.
- Invocação de ferramentas MCP.
- Context Mode.
- Handoffs.
- Planos.
- Receipts.
- Step delta.
- Perfis de risco.
- Gates humanos.
- Revisões independentes.
- Retorno ao router.
- Re-triagem.
- Continuação do workflow.

Considerar a IDE efetivamente utilizada
pelo usuário e suas capacidades disponíveis.

Não presumir que todos os recursos
documentados para VS Code existem de forma
idêntica no IntelliJ IDEA.

Validar o suporte real a:

- Custom agents.
- Subagents.
- Agent skills.
- Tool selection.
- Handoffs.
- Model routing.
- Hooks.
- Schemas.
- MCP tools.

Não implementar um campo declarativo e
alegar que a IDE o executa automaticamente
sem evidência.

Distinguir claramente:

- Recurso nativo da IDE.
- Convenção instrucional do projeto.
- Controle técnico.
- Validação determinística.
- Comportamento esperado do LLM.
- Limitação da plataforma.

A solução não pode depender exclusivamente
de uma CLI que o Copilot nunca invoca.

---

## 41. PROTEÇÃO CONTRA REGRESSÃO DE CONTEXTO

A redução de agentes não deve aumentar
injustificadamente o contexto de cada execução.

Comparar cenários como:

### Antes

    Agente específico
    + suas instruções
    + suas skills pertinentes.

### Depois

    Agente consolidado
    + modo ativo
    + skills pertinentes
    + adapter pertinente.

O resultado desejado é evitar:

    Agente consolidado
    + instruções de todos os antigos agentes
    + todas as skills
    + todos os adapters
    + todas as ferramentas.

Validar:

- Carregamento seletivo.
- Progressive Disclosure.
- Referências sob demanda.
- Ausência de duplicação.
- Context Firewall.
- Context Mode.
- Claim-check.
- Receipts compactos.
- Hidratação proporcional.

Não criar um registry de contexto que
duplique as skills existentes.

Não introduzir banco de dados ou serviço
novo exclusivamente para seleção de modo.

---

## 42. TELEMETRIA E MÉTRICAS DE RESULTADO

Medir, quando possível:

### Métricas estruturais

- Agentes ativos antes e depois.
- Rotas ativas antes e depois.
- Referências operacionais.
- Quantidade de skills criadas.
- Quantidade de skills reutilizadas.
- Quantidade de skills consolidadas.
- Quantidade de testes.
- Tamanho dos agentes.
- Duplicação instrucional.
- Quantidade de artefatos de governança.

### Métricas operacionais

- Handoffs por workflow.
- Tool turns.
- Contexto consumido.
- Tokens, quando observáveis.
- Latência.
- Quantidade de solicitações de aprovação.
- Erros de roteamento.
- Falhas de receipts.
- Retornos indevidos.

### Métricas de qualidade

- Task success rate.
- Finding precision.
- Finding recall.
- Detecção de regressões críticas.
- Segurança.
- Conformidade de planos.
- Preservação de regras de negócio.
- Taxa de comportamento fora de escopo.

A redução nominal esperada, considerando
33 agentes iniciais, é:

    19 agentes removidos.

    Redução estrutural de aproximadamente 57,6%.

Esse número não representa automaticamente
redução de 57,6% em:

- Tokens.
- Créditos.
- Latência.
- Handoffs.
- Custo.
- Complexidade total.

Reportar somente ganhos operacionais medidos.

---

## 43. ROLLBACK E SEGURANÇA DA MIGRAÇÃO

Cada onda deve possuir estratégia de rollback.

Preservar:

- Capacidade de restaurar rotas.
- Capacidade de restaurar contratos.
- Compatibilidade de schemas.
- Histórico de decisões.
- Estado de planos ativos.
- Integridade de workflows.
- Dados de telemetria.

Não apagar agentes antes de migrar
seus consumidores.

Ordem recomendada por consolidação:

1. Implementar capacidade no destino.
2. Validar contratos.
3. Migrar consumidores.
4. Validar workflows.
5. Validar evals.
6. Desativar destino antigo.
7. Remover artefato operacional.
8. Sincronizar.
9. Validar ausência de referências órfãs.

Não manter permanentemente versões
duplicadas dos agentes.

Durante transições, qualquer duplicação
temporária deve possuir prazo ou condição
objetiva de remoção dentro do plano.

Não executar git commit, push, merge ou
ações externas proibidas pela governança.

Não utilizar comandos destrutivos de Git
para realizar rollback.

Respeitar alterações locais do usuário.

---

## 44. RESTRIÇÕES ANTI-OVERENGINEERING

É terminantemente proibido:

- Criar um novo framework multiagente.
- Criar um segundo orquestrador.
- Criar routers especializados desnecessários.
- Criar uma segunda state machine.
- Criar um segundo catálogo de agentes.
- Criar um segundo catálogo de skills.
- Criar um segundo sistema de receipts.
- Criar um segundo sistema de perfis de risco.
- Criar banco de dados para modos.
- Criar serviços externos sem necessidade.
- Introduzir dependências apenas por conveniência.
- Criar uma nova skill para cada agente removido.
- Duplicar conhecimento existente.
- Transformar skills em agentes disfarçados.
- Criar prompts gigantes.
- Aumentar o instruction budget artificialmente.
- Ampliar permissões indiscriminadamente.
- Eliminar gates para reduzir etapas.
- Inventar resultados de testes.
- Inventar resultados de benchmarks.
- Enfraquecer sensores existentes.
- Alterar arquivos históricos indiscriminadamente.
- Criar documentação especulativa.
- Reintroduzir especialistas por stack
  sem justificativa comprovada.

Priorizar:

    Remover antes de adicionar.

    Reutilizar antes de criar.

    Consolidar antes de abstrair.

    Verificar antes de concluir.

    Preservar antes de substituir.

    Medir antes de afirmar.

---

## 45. QUALITY GATES DE CADA ONDA

Antes de concluir qualquer onda:

1. Verificar matriz de equivalência.
2. Verificar ausência de competências perdidas.
3. Verificar ferramentas.
4. Verificar Agency Score.
5. Verificar perfis de risco.
6. Verificar rotas.
7. Verificar workflows.
8. Verificar schemas.
9. Verificar handoffs.
10. Verificar receipts.
11. Verificar templates.
12. Verificar geração determinística.
13. Executar testes relevantes.
14. Executar evals disponíveis.
15. Verificar instruction budget.
16. Verificar referências órfãs.
17. Verificar territorialidade.
18. Verificar segurança.
19. Executar auditoria Evidence-First.
20. Registrar resultados reais.

Não avançar com falha bloqueante.

Não ocultar uma regressão crítica.

Quando um teste não puder ser executado,
registrar:

- Motivo.
- Impacto.
- Evidência disponível.
- Validação pendente.
- Critério necessário para concluir.

Preservar a semântica dos gates existentes.

---

## 46. VALIDAÇÃO FINAL DO PROJETO

Executar, conforme disponibilidade e
contratos vigentes:

    pytest tests/governance_audit/ -q --tb=short

    python -m tools.governance_sync --check

Além de:

- Testes específicos de roteamento.
- Testes de workflows.
- Testes de receipts.
- Testes de execution profiles.
- Testes de schemas.
- Testes de Agency Score.
- Testes de instruction budget.
- Testes de templates.
- Testes de R-064.
- Testes de R-065.
- Testes de R-068.
- Testes de binding.
- Testes de runtime readiness.
- Evals comportamentais.
- Verificação de referências.
- Verificação de Git diff.

Utilizar apenas comandos existentes ou
implementados conforme o plano aprovado.

Não alegar execução bem-sucedida de
comandos não executados.

Investigar falhas em vez de ocultá-las.

---

## 47. CRITÉRIOS DE ACEITE E DEFINITION OF DONE

A implementação somente poderá ser
considerada concluída quando:

### Arquitetura

[ ] Existem 14 agentes operacionais ativos,
    salvo impedimento de segurança comprovado.

[ ] O catálogo contém exatamente os agentes
    da arquitetura-alvo aprovada.

[ ] Nenhum agente novo desnecessário foi criado.

[ ] Nenhum agente removido permanece ativo
    com nome alternativo.

[ ] Nenhum God Agent foi criado.

### Capacidades

[ ] Todas as competências obrigatórias possuem
    destino explícito.

[ ] Especializações foram transferidas para
    skills, references, adapters ou ferramentas.

[ ] Não existem funcionalidades obrigatórias
    abandonadas.

[ ] Modos operacionais possuem seleção inequívoca.

### Governança

[ ] R-055 permanece preservado.

[ ] R-064 permanece preservado.

[ ] R-065 permanece preservado.

[ ] R-068 permanece preservado.

[ ] Os demais contratos vigentes permanecem
    preservados ou evoluídos de forma aprovada.

[ ] Root e router continuam separados.

[ ] Planejador e crítico continuam separados.

[ ] Auditor e executor continuam separados.

[ ] Developer e test-engineer continuam separados.

### Segurança

[ ] Nenhuma ferramenta foi atribuída por união
    indiscriminada de capacidades.

[ ] Agentes read-only não ganharam permissões
    mutativas incompatíveis.

[ ] Pesquisa externa permanece isolada.

[ ] Ferramentas exclusivas de codegraph
    permanecem protegidas.

[ ] Escritas Jira permanecem autorizadas.

[ ] Operações de banco permanecem controladas.

[ ] Gates especializados de segurança
    permanecem operacionais.

### Workflows

[ ] Todos os workflows ativos possuem
    agentes e modos válidos.

[ ] Nenhum gate obrigatório foi removido
    sem justificativa e aprovação.

[ ] Receipts distinguem diferentes etapas
    de um mesmo agente.

[ ] Não existem referências operacionais órfãs.

### Contexto

[ ] Progressive Disclosure permanece ativo.

[ ] Skills são carregadas conforme necessidade.

[ ] Instruction budget permanece respeitado.

[ ] Não houve duplicação massiva de instruções.

### Qualidade

[ ] Testes determinísticos relevantes passam.

[ ] Evals comportamentais disponíveis foram
    executados ou possuem limitação registrada.

[ ] Não existem regressões críticas conhecidas
    sem tratamento.

[ ] A revisão de segurança possui cobertura
    suficiente para descontinuar o especialista.

[ ] A utilização real na IDE foi verificada
    ou possui limitações explicitamente registradas.

### Documentação

[ ] Catálogos sincronizados.

[ ] Diagramas sincronizados.

[ ] READMEs pertinentes atualizados.

[ ] Templates atualizados.

[ ] Planos e ADRs pertinentes atualizados.

[ ] Documentação histórica preservada.

---

## 48. AUDITORIA FINAL INDEPENDENTE

Solicitar ao agent-auditor, por meio do
workflow autorizado, uma auditoria final
Evidence-First da consolidação.

O auditor deve verificar:

- Contagem real de agentes.
- Ausência de agentes redundantes.
- Ausência de referências órfãs.
- Preservação de competências.
- Contratos.
- Permissões.
- Segurança.
- Workflows.
- Catálogos.
- Skills.
- Contexto.
- Evals.
- Evidências.
- R-055.
- R-064.
- R-065.
- R-068.
- Conformidade do diff com o plano.

Não solicitar que o auditor encontre
obrigatoriamente novos problemas.

Se não houver violações comprovadas,
o auditor deve poder concluir:

    NO_FINDINGS

Não iniciar um novo ciclo especulativo
de refatoração após atingir a arquitetura-alvo.

Se houver problemas comprovados,
reportar somente os problemas materiais.

---

## 49. ARQUITETURA FINAL ESPERADA

Estrutura conceitual:

    .github/
      agents/
        agent-root.agent.md
        agent-router.agent.md

        arch-advisor.agent.md
        debugger.agent.md
        deep-search.agent.md
        codegraph-engine.agent.md

        developer.agent.md
        test-engineer.agent.md

        code-review.agent.md
        plan-critic.agent.md
        agent-auditor.agent.md

        governance-maintainer.agent.md
        docs-engineer.agent.md
        pr-gatekeeper.agent.md

        catalog.yaml
        routing-graph.yaml
        workflows.md
        workflows/
        templates/
        evals/

      skills/
        Conhecimento especializado reutilizável.

      instructions/
        Adapters e contexto tecnológico.

      prompts/
        Interfaces de invocação.

    tools/
      Ferramentas determinísticas.

    scripts/
      Procedimentos automatizados.

    tests/
      Sensores, regressões e validações.

Não reorganizar diretórios desnecessariamente
apenas para reproduzir visualmente este exemplo.

Preservar a organização física existente
quando compatível com a arquitetura-alvo.

---

## 50. RELATÓRIO FINAL DA IMPLEMENTAÇÃO

Ao concluir, apresentar um relatório objetivo.

### 1. Baseline

- Branch.
- Commit inicial.
- Quantidade real de agentes.
- Estado inicial relevante.

### 2. Resultado estrutural

- Quantidade final de agentes.
- Agentes preservados.
- Agentes removidos.
- Redução percentual calculada.

### 3. Matriz de migração

Para cada agente removido:

- Destino operacional.
- Modos.
- Skills reutilizadas.
- References.
- Ferramentas preservadas.
- Permissões removidas.
- Capacidades transferidas.

### 4. Workflows

- Workflows atualizados.
- Etapas preservadas.
- Gates preservados.
- Alterações justificadas.

### 5. Segurança

- Superfícies de ferramentas antes e depois.
- Fronteiras preservadas.
- Controles técnicos.
- Guardrails instrucionais.
- Limitações reais da IDE.

### 6. Context Engineering

- Instruction budget anterior.
- Instruction budget final.
- Estratégia de Progressive Disclosure.
- Duplicações eliminadas.
- Consumo medido, quando disponível.

### 7. Qualidade

- Testes executados.
- Resultados.
- Evals executados.
- Resultados.
- Regressões.
- Evidências de paridade.

### 8. Impacto operacional

- Handoffs medidos.
- Tool turns medidos.
- Latência medida.
- Consumo de contexto medido.
- Limitações das medições.

### 9. Artefatos

- Arquivos criados.
- Arquivos modificados.
- Arquivos removidos.
- Arquivos históricos preservados.

### 10. Auditoria

- Veredito do agent-auditor.
- Findings confirmados, caso existam.
- Limitações.
- Riscos residuais.

### 11. Veredito final

Distinguir explicitamente:

- Implementado e validado.
- Implementado parcialmente.
- Implementado, mas não validado.
- Bloqueado por limitação técnica.
- Não aplicável.
- Não necessário.

Não afirmar que a meta foi atingida se
algum agente adicional permanecer ativo.

Não inventar justificativas para declarar
a implementação concluída.

---

## PRINCÍPIO FINAL INEGOCIÁVEL

O Deep Agents Copilot deve evoluir de uma
arquitetura orientada à multiplicação de
especialistas para uma arquitetura orientada
a responsabilidades operacionais.

O objetivo não é possuir um agente para cada
atividade da engenharia de software.

O objetivo é possuir o menor conjunto de
agentes capaz de executar essas atividades
com qualidade, segurança e governança.

Conhecimento deve ser modular.

Ferramentas devem ser restritas.

Workflows devem ser determinísticos quando
possível.

Revisões devem permanecer independentes.

Decisões devem ser fundamentadas.

A complexidade deve ser proporcional ao
problema real.

A redução de agentes não deve transferir
complexidade desnecessária para prompts,
skills, registries ou mecanismos de roteamento.

A arquitetura final deve ser mais simples
de entender, operar, evoluir e auditar.

Implemente a consolidação completa,
preservando as competências e os controles
que justificam a existência do projeto.