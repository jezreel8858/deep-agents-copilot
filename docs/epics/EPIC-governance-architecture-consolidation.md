---
title: "Governance Architecture Consolidation & Complexity Reduction"
status: DRAFT
approved: false
document_type: epic-proposal
created_at: '2026-12-05'
baseline_branch: develop
baseline_commit: cd819e96739bcb3e1c0dde58a47e6d08a19641be
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
implementation_authorized: false
---

# Épico — Governance Architecture Consolidation & Complexity Reduction

> **Proposta para evolução futura.** Este documento registra o diagnóstico, a visão arquitetural e a estratégia de implementação. Não é um plano de execução aprovado, não autoriza alterações e não substitui os gates de governança vigentes. Os nomes de diretórios, APIs, metas e ondas são propostas a validar contra o estado do repositório quando o épico for retomado.

## 1. Resumo executivo

O Deep Agents Copilot evoluiu de um conjunto de definições de agentes, prompts e skills para um ecossistema de engenharia de software assistida por IA com roteamento, governança, evidências e controles verificáveis. A próxima etapa de evolução deve consolidar essa arquitetura sem ampliar desnecessariamente a superfície de manutenção.

A causa estrutural a investigar é a multiplicidade de representações, pontos de composição e caminhos de execução necessários para manter uma mesma decisão de governança coerente. A proposta é reduzir fontes editáveis concorrentes, convergir o ciclo de execução entre hosts, preservar as fronteiras de segurança e tornar mudanças de workflows, skills, políticas e SDKs localizadas, previsíveis e testáveis.

**Direção estratégica:** uma definição autoritativa por fato, uma implementação autoritativa por decisão de domínio, um lifecycle comum onde as capacidades dos hosts permitirem, projeções derivadas e adapters mínimos. Não se pretende criar outro framework dentro do projeto.

| Dimensão | Avaliação qualitativa inicial | Meta aspiracional |
|---|---:|---:|
| Simplicidade arquitetural | 7,2/10 | 9,7/10 |
| Manutenibilidade | 8,3/10 | 9,8/10 |
| Governança determinística | 9,3/10 | 9,8/10 |
| Extensibilidade | 8,7/10 | 9,7/10 |
| Independência de SDK | 7,8/10 | 9,8/10 |
| Testabilidade | 9,2/10 | 9,8/10 |
| Experiência do desenvolvedor | 7,2/10 | 9,5/10 |

As notas são avaliações qualitativas, não resultados de uma auditoria formal ou de benchmark. A aceitação do épico será baseada nas evidências e critérios objetivos deste documento, e não nas notas.

## 2. Contexto e baseline

**Snapshot de referência:** branch `develop`, commit [`cd819e96739bcb3e1c0dde58a47e6d08a19641be`](https://github.com/jezreel8858/deep-agents-copilot/commit/cd819e96739bcb3e1c0dde58a47e6d08a19641be), após o merge do [PR #115](https://github.com/jezreel8858/deep-agents-copilot/pull/115), em 05/12/2026.

| Indicador observado | Valor |
|---|---:|
| Arquivos versionados | 1.160 |
| Agentes (`*.agent.md` no diretório de agentes) | 15 |
| Skills (`SKILL.md` nos diretórios de skills) | 62 |
| Arquivos de teste, por convenções de nome Python/JS/TS | 221 |
| Arquivos em `docs/plans/` | 186 |
| Conteúdo em `.github/agents/` | 1.523.496 bytes |
| Conteúdo em `.github/skills/` | 1.386.614 bytes |
| Conteúdo em `docs/plans/` | 4.131.659 bytes |

Os números representam o snapshot, não limites arquiteturais. A contagem de linhas abaixo utiliza separação por newline (pode incluir a linha vazia final).

| Componente | Linhas | Sinal a investigar |
|---|---:|---|
| `.github/agents/routing-graph.yaml` | 4.744 | Topologia, regras de roteamento e projeções documentais |
| `deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py` | 2.496 | Streaming, sessões, permissões, eventos e efeitos de escrita |
| `tools/hooks/receipt_mcp.js` | 1.917 | Transporte, estado, SQLite, cache, contexto e lifecycle |
| `tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py` | 1.541 | Compilação, escopo, capabilities, Graph-First e validação |
| `tools/governance_sync/sync_docs_counts_and_mermaid.py` | 1.361 | Contagens, inventário, Mermaid, auditoria e sincronização |
| `.github/agents/catalog.yaml` | 1.111 | Metadados de capacidades, modos, ferramentas e skills |
| `deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py` | 1.041 | Composição de execução, contexto, evidências e integração |
| `.github/agents/workflows/pipeline-templates.json` | 751 | Moldes de pipeline, etapas condicionais e gates |

O tamanho de um arquivo não prova baixa coesão ou duplicação. A identificação de módulos candidatos baseia-se também nos símbolos e responsabilidades observados. Antes de refatorar, medir dependências, duplicação semântica e custo de mudança.

### 2.1. Evidências concretas e limites

- Em `routing-graph.yaml`, a seção `documentacao_workflows` começa na linha 1.583: cerca de dois terços do arquivo são ocupados por essa seção, incluindo projeções de apresentação. Isso justifica avaliar a separação entre execução e renderização documental, sem presumir que todo esse conteúdo seja redundante.
- `graph_policy.py` já contém política compartilhada de compilação e validação; `state_machine.py` a consome. O Gateway possui uma fachada em `governance.py` que reutiliza `governance_runner`. Não há justificativa para criar um kernel paralelo.
- `receipt_mcp.js` contém caminhos legado e lifecycle v1, estado, persistência CAS, resolução de contexto e integração Python. A convergência exige preservar as garantias de execução já existentes.
- Há responsabilidades similares entre `receiptDispatchModeReason` / `receipt_dispatch_mode_reason`, `receiptPlanConformanceReason` / `receipt_plan_conformance_reason`, `matchesCapabilityReceipt` / `receipt_matches_dispatch`. A equivalência deve ser verificada por corpus de casos, incluindo diferenças intencionais nas fronteiras de confiança.
- `.github/skills/.index.json` contém 62 skills e `summary.total_skills: 62`, mas metadados históricos indicam 55 skills e 33 agentes. O README de skills registra 55; o README de `tools/agent_router_return_sync` menciona 85 agentes, frente aos 15 observados. São exemplos verificáveis de informação desatualizada.
- `AGENTS.md` descreve entrada pelo Router, enquanto `agent-root.agent.md` define a raiz como identidade do turno e invoca o Router. A distinção pode ser intencional; torná-la inequívoca, sem alterar o roteamento ou os bypasses válidos.
- A matriz de hosts documenta lacunas de homologação, paridade e enforcement. Não equiparar uma instrução Markdown, um teste sintético e uma garantia aplicada antes de um efeito real.
- A baseline do Governance Receipt registra ganhos em recortes do harness e regressões de cauda em outros. Não há autorização para cutover ou troca de runtime baseada somente em resultados parciais.
- Os CIs de [roteamento](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47533449609) e [subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47533449624) constavam como aprovados no snapshot; isso não comprova paridade real de todos os hosts.

**Limitação da análise:** inspeção da árvore, documentação e módulos selecionados. Não foram executados testes independentes, análise automatizada de duplicação, métricas ciclomáticas ou experimentos de desempenho para este épico. A baseline deve ser atualizada na retomada.

## 3. Objetivos e não escopo

### 3.1. Objetivos

1. Uma definição editável autoritativa por atributo de workflow, capacidade, contrato ou política.
2. Um núcleo de governança independente de SDK, com lifecycle compartilhado e fronteiras explícitas.
3. Projeções determinísticas de documentação, metadados e artefatos específicos de host.
4. Reduzir esforço de manutenção e carga cognitiva sem reduzir capacidades úteis.
5. Reduzir contexto redundante e chamadas evitáveis sem comprometer segurança ou rastreabilidade.
6. Facilitar onboarding, diagnóstico, contribuição e integração com novos SDKs.
7. Comprovar preservação dos comportamentos e ganhos por testes de conformidade e benchmarks.

### 3.2. Não escopo e guardrails

- Não fundir agentes de revisão, planejamento, execução e auditoria somente para reduzir quantidade.
- Não remover `agent-root`, `agent-router`, Graph-First, Evidence-First, Flat Delegation, Capability-First, Governance Receipt, HITL, perfis de risco, isolamento de projetos ou carregamento determinístico de skills.
- Não reescrever integralmente o projeto, criar microserviços ou uma plataforma de plugins sem necessidade demonstrada.
- Não migrar tudo para Python ou TypeScript por preferência; escolher fronteiras e runtimes com evidência.
- Não trocar validações executáveis por instruções semânticas nem prometer enforcement em hosts que não o suportam.
- Não apagar histórico, reescrever Git, alterar planos aprovados retroativamente ou invalidar rastreabilidade.
- Não impor redução arbitrária de agentes, skills, linhas, arquivos, testes ou gates.
- Não implementar worker persistente, novo banco, novo grafo documental ou DSL sofisticada como pré-requisito sem justificar o ganho incremental.
- Não modificar capacidades, permissões efetivas ou semântica de contratos em uma refatoração silenciosamente.

## 4. Arquitetura-alvo

A arquitetura é lógica e incremental. Os nomes e caminhos são ilustrativos; preferir aproveitar módulos existentes e eliminar componentes antigos a manter duas arquiteturas simultaneamente.

```mermaid
flowchart TB
    H[IDE / Headless / Gateway / CLI] --> A[Application and runtime adapters]
    A --> C[Governance Core]
    C --> R[Routing and workflow compilation]
    C --> L[Execution lifecycle]
    C --> P[Risk and authorization]
    C --> E[Contracts and evidence]
    C --> K[Capability and context resolution]
    D[Canonical definitions] --> R
    D --> P
    D --> K
    D --> G[Deterministic projections]
    G --> V[Host artifacts and documentation]
    C --> I[Persistence and evidence ports]
    I --> S[SQLite / CodeGraph / Context Mode / OTel]
    T[Conformance / Evals / Benchmarks / CI] -. verifies .-> C
    T -. verifies .-> A
    T -. verifies .-> G
```

| Camada | Responsabilidade | Limite |
|---|---|---|
| Definições canônicas | Workflows, capabilities, políticas declarativas, schemas | Não executa efeitos nem resolve estado real do host |
| Governance Core | Decisões, compilação, lifecycle, autorização, validação | Não depende de SDK, IDE, transporte ou UI concretos |
| Application/adapters | Conectar comandos, capacidades, execução e observações do host | Não redefine decisões de domínio |
| Infraestrutura | Persistência, evidências físicas, integrações, telemetria | Não concede autorização por conta própria |
| Projeções | Gerar artefatos derivados para consumo e documentação | Não introduz regras normativas novas |
| Verificação | Conformidade, regressão, testes reais e benchmarks | Não promove resultado sintético a prova de enforcement real |

### 4.1. Estrutura física de referência

```text
packages/
  governance-core/
    policies/
    workflows/
    lifecycle/
    contracts/
    evidence/
    ports/
  runtime-adapters/
    copilot/
    codex/                 # somente quando houver integração concreta
    mcp/
apps/
  headless-runner/
  gateway/
  web/
governance/
  workflows/
  capabilities/
  policies/
  schemas/
```

Não criar diretórios vazios, interfaces para abstrações sem consumidores ou camadas apenas para reproduzir esse desenho. É aceitável extrair o Core dentro do pacote existente e preservar caminhos públicos, se isso gerar menos custo e acoplamento.

## 5. Frentes de simplificação

| ID | Frente | Prioridade | Resultado desejado |
|---|---|---|---|
| S01 | Definições canônicas de workflows | P0 | Uma edição por alteração de regra ou etapa |
| S02 | Lifecycle compartilhado no Governance Core | P0 | Uma autoridade de transições e decisões |
| S03 | Eliminação de redundância normativa | P0 | Regras executáveis, semânticas e referenciais separadas |
| S04 | Independência de SDK | P0 | Core testável sem Copilot e extensível por adapter |
| S05 | Simplificação do Governance Receipt | P1 | MCP fino, lifecycle coeso, legado controlado |
| S06 | Metadados e catálogos canônicos | P1 | Um autor por atributo e projeções consistentes |
| S07 | Skills por capacidade e necessidade | P1 | Menos sobreposição e contexto carregado |
| S08 | Governança documental e CLI | P1 | Operação uniforme e módulos coesos |
| S09 | Testes de conformidade compartilhados | P2 | Menos duplicação de cenários sem perder cobertura |
| S10 | Vigência documental no contexto | P2 | Histórico preservado, mas não autoritativo |

A prioridade indica impacto arquitetural; não é autorização para iniciar todas as frentes em paralelo. S02 e S04 são partes de uma mesma consolidação, e S05 deve consumir o núcleo resultante, não criar outro.

### S01 — Unificar definições de workflows

**Problema:** as representações estruturais e de apresentação distribuem-se entre `routing-graph.yaml`, `pipeline-templates.json`, catálogo, invariantes, documentos de workflows, Router, `graph_policy.py` e `state_machine.py`. Já existem geradores e contratos compartilhados; a proposta é eliminar a edição duplicada remanescente.

**Proposta:** adotar uma definição declarativa única por fato de workflow, aproveitando o schema existente. Separar sinais de classificação de intenção, topologia, regras de composição e conteúdo narrativo conforme suas responsabilidades. Reutilizar etapas transversais (quando realmente equivalentes) por referências tipadas. Compilar o mesmo modelo intermediário para execução e renderização de documentação. Evitar criar uma linguagem de programação própria.

```text
governance/workflows/
  schema.json
  common-stages.yaml
  bug-fix.yaml
  feature-development.yaml
  refactoring.yaml
  technical-analysis.yaml
  governance-maintenance.yaml
  framework-migration.yaml
  dependency-remediation.yaml
  release-readiness.yaml
  prompt-synthesis.yaml
```

O fluxo auxiliar UI Layout e demais bypasses devem ser preservados conforme sua natureza, sem forçar conversão em workflow executável caso não o sejam hoje.

Exemplo ilustrativo (não é um contrato já aprovado e não representa todas as etapas ou condições atuais de Bug Fix):

```yaml
id: WORKFLOW-BUG-FIX
stages:
  - use: graph-grounding
  - id: root-cause-analysis
    capability: debugger.triage
  - use: approved-implementation-plan
  - id: characterization-test
    capability: test-engineer
    mutates: true
  - id: implementation
    capability: developer
    mutates: true
  - use: verification
  - use: code-review
  - use: delivery-gate
```

**Entregáveis:** inventário fato → fonte → consumidores; schema e modelo intermediário; compilador existente evoluído; projeções compatíveis do grafo, pipelines, matrizes, documentação e Mermaid; migração incremental por workflow.

**Aceite:** paridade de etapas, modos, gates, perfis, alternativas, condições estruturais, impactos, exceções e transições legais/ilegais; determinismo de compilação; uma alteração semântica requer apenas uma edição autoritativa; CI detecta drift de projeções; documentação gerada não reintroduz autoridade paralela. Não substituir o grafo legado antes de todos os consumidores relevantes migrarem.

### S02 — Consolidar o lifecycle no Governance Core

**Problema:** há política compartilhada, mas composição, persistência, preparação, validação, retomada e regras de avanço são distribuídas entre MCP, Runner, Gateway e instruções do Root.

**Proposta:** evoluir o `governance_runner` existente para uma autoridade de domínio comum, definindo comandos e resultados tipados. Centralizar compilação, transições, resolução de capacidade, risco, autorização, validação de receipts, evidências e determinação da próxima ação elegível. Definir persistência e coleta de evidências por portas apenas onde há variação real.

A execução no host continua fora do domínio. O host é responsável por identidade, autorização nativa, observação confiável e realização de efeitos. O Core não deve confiar em um campo declarado pelo LLM como se fosse observação verificada.

**Entregáveis:** modelo de estado comum; API de aplicação; contratos de comandos e resultados; matriz de capacidades de host; mapa de autoridade por decisão; integração por adapters e persistência explícita.

**Aceite:** mesma entrada confiável e mesma política produzem a mesma decisão; comportamento equivalente demonstrado pelo corpus de conformidade; nenhuma transição indevida, aprovação forjada, escalada de permissão, execução duplicada ou avanço sem receipt aplicável; retomada e reconciliação preservam invariantes. Hosts sem capacidade devem declarar a limitação e bloquear operações dependentes quando necessário.

### S03 — Eliminar duplicação normativa

**Problema:** `CLAUDE.md`, `AGENTS.md`, instruções Copilot, agentes, prompts, skills e invariantes carregam regras comuns, referências e detalhes específicos de host. Há sinais de ambiguidade e metadados desatualizados.

**Proposta:** classificar cada regra por natureza e proprietário:

| Categoria | Fonte | Aplicação |
|---|---|---|
| Executável | Política ou contrato versionado | Runtime, preflight, CI, gate ou validação aplicável |
| Semântica | Instrução de agente/skill canônica | Julgamento, análise, qualidade, decisão sob ambiguidade |
| Referencial | Documentação e exemplos | Explicação e aprendizado, não autorização |

Usar projeções ou referências para regras universais que precisam aparecer em múltiplos hosts. Remover prosa redundante somente depois de comprovar cobertura equivalente. Manter as instruções defensivas necessárias para hosts sem interceptação de efeitos e preservar a comunicação clara das limitações.

**Entregáveis:** registro de regras R-xxx e respectivas autoridades, pontos de enforcement e testes; deduplicação incremental; correção de contagens divergentes; contratos de precedência e bootstrap de instruções por host.

**Aceite:** cada regra ativa possui proprietário e fonte; exceções e distinção Root/Router/bypass são inequívocas; nenhuma perda de instrução necessária para descoberta nativa; redução medida de tokens no contexto efetivo (não somente bytes do repositório).

### S04 — Desacoplar governança do SDK Copilot

**Problema:** o pacote sob `tools/headless-governance-runner` contém política de domínio consumida por outros hosts. A identidade do pacote e seus limites não refletem integralmente essa reutilização.

**Proposta:** separar conceitualmente Core, application services, adapters SDK e transportes. Aplicar arquitetura hexagonal somente em fronteiras variáveis: SDK, persistência, evidência, permissões e eventos, quando pertinente. Não criar interfaces ou pacotes por formalismo.

**Entregáveis:** mapa de dependências e importações; API pública estável de domínio; adapters Copilot e MCP/Gateway existentes; teste de integração por adapter de referência. Adapter Codex real fica condicionado à maturidade e escopo do épico de SDKs, não a um stub que simule suporte.

**Aceite:** Core importável e testável sem SDK instalado ou credencial; dependências apontam para o domínio; adapter equivalente adicionado sem alterar políticas de domínio; diferenças de capacidades declaradas e verificadas; compatibilidade dos imports e entrypoints durante a transição.

### S05 — Simplificar Governance Receipt

**Problema:** `receipt_mcp.js` agrega transporte JSON-RPC, estado, cache, persistência, resolução de projeto, Graph-First, subprocessos e operações legado/v1. Há responsabilidades similares nos validadores JS e Python.

**Proposta:** transformar o MCP em adapter fino e organizar operações internas em torno de um lifecycle comum. A fronteira de execução local deve validar dados de entrada e preservar defesa em profundidade. A escolha de linguagem, subprocesso, worker ou integração embutida deve ser sustentada por benchmarks.

```text
start_workflow       # avaliação e criação do trace; preparação inicial se elegível
prepare_step         # reserva autorizada de tentativa
complete_step        # valida receipt e conclui; próxima reserva se elegível
get_state            # leitura sem autorização implícita de despacho
reconcile_step       # tratamento explícito de efeito/tentativa incerta
```

Esses nomes são APIs internas conceituais. Preservar as tools MCP atuais como fachadas compatíveis até eventual migração aprovada. Avaliação consultiva, reavaliação, Graph-First e resolução técnica devem continuar disponíveis nos caminhos pertinentes.

**Entregáveis:** decomposição por responsabilidades; schemas e reason codes canônicos; corpus de conformidade JS/Python; migração condicionada de consumidores legado; benchmark por operação e regime de cache.

**Aceite:** CAS, idempotência, revisão de estado, exclusão concorrente, replay seguro, integridade de evidência, lock monotônico de risco, reconciliação e observações físicas preservados. Consulta não autoriza execução; replay não emite novo despacho. Traces antigos continuam legíveis ou migráveis de modo explícito e seguro. Cutover do v1 somente após homologação e budgets aprovados; não remover Stop Hook nem validações defensivas por economia de código.

### S06 — Unificar catálogos e metadados

**Problema:** `catalog.yaml`, frontmatters, grafo, `.index.json`, catálogo de prompts e Agent Cards podem representar atributos relacionados. Nem todos são redundantes; alguns são exigidos nativamente pelo host.

**Proposta:** definir proprietário por atributo (ID, descrição, modo, skill phase, ferramenta, perfil de modelo, contrato, etc.) e derivar os artefatos compatíveis. Manter os arquivos exigidos pelo host versionados ou materializados conforme a descoberta nativa. Não impor ferramentas dinâmicas onde o host exige frontmatter estático.

```yaml
# Exemplo conceitual, sem alterar o contrato vigente de developer.
id: developer
description: Implementação de código
permissions: [read, scoped_write]
modes:
  default:
    required_skills: [verification-before-completion]
  database:
    required_skills: [database-governance]
model_profile: coding
output_contract: implementation-receipt
```

IDs e aliases do exemplo devem ser reconciliados com o catálogo real. Permissões de domínio não equivalem automaticamente às permissões nativas de ferramentas.

**Entregáveis:** matriz de propriedade de atributos; geradores reutilizando exportadores atuais; validação de schema e referências; política de compatibilidade de IDs/aliases.

**Aceite:** uma edição autoritativa por atributo; projeções reproduzíveis, idempotentes e verificadas no CI; IDs e contratos públicos mantidos; discrepâncias de contagem eliminadas; nenhum widening de ferramentas ou permissões.

### S07 — Simplificar skills sem perder especialização

**Problema:** 62 skills com diferentes propósitos e potenciais sobreposições; listas de obrigatoriedade podem aparecer em catálogo, agentes e workflows. Não há auditoria semântica suficiente para determinar fusões definitivas.

**Proposta:** organizar conhecimento em skills core, skills por capacidade e referências sob demanda. Uma skill independente se justifica por gatilho, finalidade, procedimento, permissão ou ciclo de manutenção próprios. Resolver fases e skills obrigatórias a partir da fonte canônica de capacidades e aproveitar o carregamento determinístico existente.

| Grupo | Candidatos à investigação (não fusões aprovadas) |
|---|---|
| Comunicação | `agent-contracts`, `handoff-governance` |
| Segurança operacional | `agent-safety-guardrails`, `confidence-fallback-policy` |
| Testes | `test-engineering-patterns`, `test-coverage-governance`, `test-implementation-backend`, `test-implementation-frontend` |
| Governança | `governance-factory-patterns`, `governance-audit-patterns`, `yaml-governance` |

**Entregáveis:** matriz propósito/gatilho/consumidor/fase; análise de sobreposição com trechos de evidência; mapa de migração e aliases se houver consolidação; resolução lazy de referências e stacks.

**Aceite:** nenhuma skill obrigatória desaparece da etapa dependente; prova de entrega ao consumidor quando aplicável; referências de Angular, Spring Boot, React, Python e banco preservadas; fallback canônico e bloqueio da operação dependente em caso de indisponibilidade; redução de contexto irrelevante medida. Não reintroduzir agentes por stack.

### S08 — Consolidar governança documental e tooling

**Problema:** múltiplos entrypoints independentes e concentração de responsabilidades no sincronizador documental.

**Proposta:** oferecer uma CLI consistente sobre ferramentas existentes, sem duplicar suas implementações. Compartilhar infraestrutura de descoberta, saída, códigos de erro, configuração e execução somente onde houver reutilização comprovada. Separar inventário, projeções, auditoria e sincronização em módulos coesos.

```bash
# Interface desejada; comandos ilustrativos, não disponíveis necessariamente hoje.
dac doctor
dac bootstrap
dac project register
dac governance check
dac governance audit
dac governance sync
dac workflow validate
dac workflow inspect
dac test
dac benchmark
```

Candidatos: `tools/governance_sync/`, `tools/agent_router_return_sync/`, `tools/agentcard_exporter/`, `tools/governance_audit_findings/`, `tools/plan_lineage_query/`, `tools/project_adapter_materialization.py`, `tools/runtime_readiness.py` e bootstrap. Operações mutativas exigem modo explícito e autorizações aplicáveis. Preservar `--check`, `--dry-run`, `--report`, `--gate`, `--apply` conforme contratos existentes; não tornar uma auditoria em sincronização silenciosa.

**Entregáveis:** mapa de comandos e ownership; fachada CLI; documentação de onboarding e diagnóstico; composição dos validadores; wrappers de compatibilidade com depreciação documentada.

**Aceite:** CLI preserva códigos de saída, cobertura `PARTIAL`, findings `UNKNOWN/CONFIRMED`, diferenças planejadas e segurança de escrita; operações read-only não alteram workspace; geração reproduzível; usuário consegue bootstrap, health e verificações sem conhecer a topologia física de tools.

### S09 — Simplificar testes por conformidade compartilhada

**Problema:** testar múltiplas representações e diferentes runtimes pode criar expectativas duplicadas ou divergentes. A suíte existente é um ativo e deve ser preservada até que a substituição demonstre sensibilidade equivalente.

**Proposta:** separar testes unitários de políticas, conformidade de contratos, integração por host, E2E, evals semânticos e benchmarks. Construir fixtures de domínio compartilhadas com resultados esperados e capacidades de host explícitas.

```text
tests/
  unit/{policies,workflows,lifecycle,evidence}/
  conformance/{receipts,authorization,transitions,skills}/
  integration/{mcp,copilot,codex,gateway}/
  e2e/workflows/
  evals/
  benchmarks/
```

A estrutura é ilustrativa: não mover testes saudáveis sem benefício concreto. Um caso de gate de aprovação, por exemplo, deve usar a mesma expectativa de domínio no Core, MCP, Runner e Gateway, distinguindo host incapaz, enforcement preventivo, detecção posterior e teste sintético.

**Entregáveis:** catálogo de invariantes críticos e fixtures; matriz de cobertura por host; harness de conformidade; estratégia de caracterização e migração de testes redundantes; integração com benchmark genérico de SDKs.

**Aceite:** casos positivos, negativos, adversariais, concorrência, restart, replay e reconciliação; nenhum teste removido sem cobertura equivalente e demonstração de detecção de regressões; testes de comportamento independentes de formatação onde possível; validação de projeções nativas mantida onde for necessária.

### S10 — Isolar documentação histórica do contexto operacional

**Problema:** `docs/plans/` contém volume significativo de histórico e decisões antigas. A auditoria documental já classifica vigência, mas a matriz de hosts registra lacunas de consumo dessa classificação em ferramentas de recuperação.

**Proposta:** classificar conteúdo em normativo vigente, operacional atual, planos ativos e histórico. Usar metadados e filtros já disponíveis antes de criar infraestrutura nova. Excluir ou sinalizar histórico na recuperação autoritativa por padrão, mantendo consulta explícita para auditoria e rastreabilidade.

**Entregáveis:** catálogo de vigência e autoridade; integração ou adapter dos consumidores relevantes (Context Mode, CodeGraph quando aplicável, bootstrap e Router); testes de recuperação com fonte histórica conflitante; documentação de limitações por host.

**Aceite:** regra antiga não sobrepõe regra vigente; estados desconhecidos não são promovidos a autoridade; planos ativos aprovados continuam acessíveis; histórico, referências e links preservados; não mover arquivos em massa sem necessidade. MD Graph, novo índice ou repositório separado não são pré-condições deste épico.

## 6. Refatorações transversais de componentes

| Componente atual | Limites de responsabilidade a investigar | Resultado desejado |
|---|---|---|
| `tools/hooks/receipt_mcp.js` | Protocolo, comandos de lifecycle, armazenamento, cache, contexto, integração Python | Transporte fino e política centralizada |
| `tools/hooks/validate_step_receipt.js` | Parsing, observação Git, validação de contratos, escopo, Stop Hook | Validação consistente e evidências coletadas na fronteira correta |
| `governance_runner/routing/graph_policy.py` | Compilação, capabilities, escopo, Graph-First, validação de receipts | Funções de domínio coesas e API pública clara |
| `local_chat_gateway/sdk_session.py` | Sessão, streaming, eventos, permissões, interações e efeitos | Fluxo comum onde a semântica é equivalente, adapters específicos de protocolo |
| `local_chat_gateway/governance_pipeline.py` | Orquestração, contexto, evidências, persistência de sessão | Composição sobre a API de domínio sem política concorrente |
| `local_chat_gateway/api/routes.py` | Rotas e casos de uso | Separação por responsabilidades reais de aplicação |
| `tools/governance_sync/sync_docs_counts_and_mermaid.py` | Inventário, projeções, vigência, auditoria e aplicação de atualizações | Módulos coesos e operações explícitas |

### 6.1. Regras de decomposição

- Medir acoplamento, dependências, razões de mudança, funções de alta complexidade e responsabilidades antes de decidir fronteiras.
- Manter validações de entrada no transporte e validações de domínio no Core; dupla verificação defensiva em diferentes fronteiras de confiança não é automaticamente duplicação a eliminar.
- Preservar APIs públicas ou disponibilizar uma transição de compatibilidade testada.
- Evitar serviços, repositórios genéricos, factories e interfaces sem uma necessidade real de variação.
- Uma extração deve reduzir custo de mudança ou risco demonstrável. Não aceitar apenas a redistribuição de linhas entre mais arquivos.
- Nos caminhos convencional e AG-UI do Gateway, compartilhar somente mecanismos cuja equivalência seja comprovada; permissões, eventos e semântica de interação específicas do protocolo devem ser respeitadas.

## 7. Roadmap de implementação

O épico deve ser retomado em ondas pequenas, revisáveis e com rollback. Cada onda possui seu próprio plano e deve atender ao workflow e aos gates vigentes na data de implementação. Uma onda não fica aprovada pelo simples registro deste documento.

```mermaid
flowchart TD
    B[Baseline e inventário] --> W1[Onda 1 - Definições canônicas]
    W1 --> W2[Onda 2 - Consolidação do Core]
    W2 --> W3[Onda 3 - Receipt e runtime]
    W1 --> W4[Onda 4 - Agents, skills e instruções]
    W2 --> W4
    W4 --> W5[Onda 5 - Tooling e contexto documental]
    W3 --> W6[Onda 6 - Validação e fechamento]
    W5 --> W6
    B -. conformidade e benchmark contínuos .-> W6
```

### Preparação obrigatória — Baseline e delimitação do épico

**Objetivo:** confirmar o diagnóstico contra o HEAD de `develop` na data de retomada e evitar duplicar evoluções já realizadas.

- Inspecionar o estado real dos épicos de Governance Receipt, resolução/carregamento determinístico de skills, Graph-First, governança documental e benchmarks genéricos de SDKs.
- Mapear as dez frentes em `IMPLEMENTED`, `PARTIAL`, `PENDING` ou `NOT_APPLICABLE`, com evidência por item. Não reimplementar um controle já comprovado.
- Inventariar fatos normativos, fontes editáveis, consumidores, contratos e pontos de enforcement. Registrar duplicações confirmadas versus hipóteses.
- Medir esforço de mudanças representativas, tokens de instrução por perfil e host, métricas de complexidade, performance MCP e cobertura de conformidade disponível.
- Definir budgets e método de medição antes de iniciar a primeira onda. Usar os benchmarks existentes, sem criar uma segunda plataforma de benchmark.
- Definir o mapa de riscos, dependências, escopo de escrita, contratos imutáveis e critérios de rollback.

**Gate de saída:** baseline reproduzível, diagnóstico atualizado, backlog priorizado e plano de implementação revisado e aprovado conforme a governança vigente.

### Onda 1 — Canonical Governance Definitions

**Escopo:** S01 e fundamentos de S03/S06.

**Objetivo:** reduzir fontes editáveis concorrentes de workflows, contratos e metadados.

**Trabalho:** inventariar fatos e consumidores, decidir autoridade por atributo, evoluir schema e compilador, migrar um workflow piloto, comparar projeções e expandir somente após paridade. Reutilizar o Governance Sync e exportadores existentes. Corrigir metadados históricos incorretos sem alterar histórico legítimo.

**Entregáveis:** modelo canônico, mapa de fontes, pipeline piloto, projeções compatíveis, testes de paridade, documentação de autoria de workflows.

**Gate de saída:** piloto e workflows migrados demonstram equivalência de semântica, compilação determinística, gates preservados e menor quantidade de edições manuais por alteração representativa. Nenhum consumidor relevante depende de fonte removida.

**Rollback:** preservar schema/artefatos compatíveis enquanto houver consumidores legados; reverter a projeção ou migração específica sem alterar planos ou receipts históricos.

### Onda 2 — Governance Core Consolidation

**Escopo:** S02 e S04.

**Objetivo:** tornar o núcleo compartilhado independente de SDK e separar domínio de execução do host.

**Trabalho:** mapear dependências, delimitar API e comandos de lifecycle, extrair política e transições incrementais, centralizar reason codes e contratos, adaptar consumidores. Usar testes de caracterização para divergências existentes. Introduzir abstrações apenas para fronteiras com variação comprovada.

**Entregáveis:** Core testável sem SDK, API de aplicação, adapters existentes conectados, matriz de capacidades por host, corpus inicial de conformidade.

**Gate de saída:** uma decisão de domínio tem um ponto autoritativo; paridade dos consumidores migrados; Core sem dependência concreta de SDK; nenhum bypass de segurança; testes positivos e negativos de transições e autorização.

**Rollback:** manter fachadas de compatibilidade temporárias, permitindo retorno controlado do adapter; impedir duas autoridades de execução sobre o mesmo trace.

### Onda 3 — Receipt & Runtime Simplification

**Escopo:** S05 e refatorações críticas de runtime.

**Objetivo:** tornar o MCP fino e convergir o lifecycle sem regressões.

**Trabalho:** separar transporte, armazenamento, contexto, cache, comandos e validação; comparar implementações JS/Python por corpus; integrar API de domínio; reduzir caminhos legado somente quando a homologação permitir. Avaliar subprocessos, cache e opções de runtime com dados, não por preferência de tecnologia.

**Entregáveis:** MCP modular, lifecycle integrado, suíte de conformidade, relatório de latência e recursos, estratégia de depreciação/migração de traces.

**Gate de saída:** segurança e concorrência preservadas; idempotência, replay, restart e reconciliação verificados; budgets aprovados atendidos nos regimes aplicáveis; decisão explícita de cutover ou manutenção temporária do legado.

**Rollback:** manter contrato versionado, permitir leitura de estados históricos, garantir exclusividade de autoridade por trace e não voltar automaticamente a um caminho que possa duplicar efeitos.

### Onda 4 — Agents, Skills & Instructions

**Escopo:** S03, S06 e S07.

**Objetivo:** reduzir repetição de regras e metadados e melhorar o progressive disclosure de skills.

**Trabalho:** completar ownership normativo, consolidar fontes de metadados, gerar frontmatters e catálogos onde aplicável, avaliar sobreposição semântica de skills, remover instruções redundantes apenas após prova de enforcement ou entrega equivalente. Manter a separação de agentes por capacidade.

**Entregáveis:** regras classificadas, catálogos consistentes, mapa de skills, referências sob demanda, testes de descoberta/carregamento e medição de contexto.

**Gate de saída:** nenhuma habilidade obrigatória ausente; mesmos limites de autorização; hosts descobrem os artefatos necessários; redução de duplicação e de contexto efetivo comprovada; nenhum incremento artificial da quantidade de agentes ou skills.

**Rollback:** reter aliases e projeções necessárias; reintroduzir a instrução defensiva ou skill anterior se a entrega/enforcement não for comprovada.

### Onda 5 — Developer Experience & Tooling

**Escopo:** S08 e S10.

**Objetivo:** reduzir o custo de operação do projeto e evitar contaminação do contexto por documentação histórica.

**Trabalho:** consolidar CLI, bootstrap e health checks; decompor sincronizador por responsabilidade; aplicar filtros de vigência nos consumidores suportados; documentar limitações; simplificar onboarding e rotinas de manutenção.

**Entregáveis:** CLI e wrappers compatíveis, documentação operacional, classificação documental consumida, testes de recuperação e segurança de escrita.

**Gate de saída:** fluxo de instalação/diagnóstico reproduzível; comandos read-only sem efeitos; histórico acessível sob demanda, mas não autoritativo; relatórios e códigos de saída preservados; menos passos manuais na operação.

**Rollback:** manter comandos anteriores como fachadas até migração; desativar novo filtro se excluir fonte vigente necessária, mantendo a sinalização de autoridade e a auditoria.

### Onda 6 — Conformance & Benchmark Validation

**Escopo:** S09 e fechamento das frentes anteriores. A criação do corpus e a coleta de evidências começam na preparação e seguem em todas as ondas; não devem ser adiadas para o final.

**Objetivo:** demonstrar ganhos objetivos e ausência de regressões relevantes.

**Trabalho:** consolidar suites compartilhadas, executar matriz de hosts e cenários, comparar baseline/candidato, validar homologação real nos hosts disponíveis, eliminar somente compatibilidade cuja retirada esteja autorizada e comprovada.

**Entregáveis:** relatório final de conformidade, benchmarks reproduzíveis, matriz de enforcement, inventário antes/depois, documentação atualizada, registro de limitações remanescentes.

**Gate de saída:** critérios da seção 9 satisfeitos ou exceções formalmente justificadas e aprovadas; ausência de regressões críticas; riscos residuais e cobertura `PARTIAL` explícitos; nenhuma alegação de paridade integral sem evidência.

## 8. Estratégia de validação e benchmarks

### 8.1. Corpus mínimo de conformidade

| Domínio | Casos obrigatórios a adaptar aos contratos vigentes |
|---|---|
| Roteamento | Intenção inequívoca e ambígua, bypass explícito, deriva, capability inválida |
| Workflows | Todos os workflows aplicáveis, etapas condicionais, perfis, alternativas, transições proibidas |
| Gate humano | Aprovação válida, ausente, expirada/incompatível quando aplicável, tentativa de bypass |
| Escopo | Projeto incorreto, arquivos fora da allowlist, mudança de alvo, caminhos adversariais |
| Graph-First | Grounding requerido, evidência ausente, baseline/delta, múltiplos módulos, evidência obsoleta |
| Skills | Fase obrigatória, referência contextual, indisponibilidade, fallback, prova de entrega |
| Receipts | Identidade de despacho, contrato inválido, modo divergente, revision mismatch, evidência insuficiente |
| Lifecycle | CAS concorrente, idempotência, replay conflitante, restart, tentativa incerta, reconciliação |
| Segurança | Host incapaz, permissão insuficiente, escalada indevida, efeitos duplicados, validação defensiva |
| Documentação | Drift, schema inválido, fonte histórica conflitante, links, renderização determinística |

Cada fixture deve identificar o contrato, entradas, precondições, resultado esperado, invariantes, adapters aplicáveis e diferenças de capacidade. Um `SKIPPED` por ausência de SDK, credencial ou mecanismo de host deve ser reportado como limitação, não convertido em sucesso.

### 8.2. Matriz de comprovação por host

Distinguir, para cada controle e superfície, pelo menos: `DOCUMENTED`, `SYNTHETIC_TESTED`, `DETECTIVE`, `PREVENTIVE`, `UNAVAILABLE`, `NOT_APPLICABLE` (nomes conceituais a alinhar ao contrato existente). As categorias podem representar dimensões diferentes; não tratar documentação ou teste sintético como enforcement preventivo.

| Superfície | Evidência requerida |
|---|---|
| Core | Testes determinísticos de decisões e contratos, sem SDK |
| MCP / Stop Hook | Protocolos, estado local, efeitos observados, concorrência, falhas fechadas |
| Headless Runner | Fluxos reais aplicáveis, adapters e controles de permissão |
| Copilot IDE | Descoberta nativa, skills, handoffs, gates e limitações reais em VS Code/IntelliJ quando disponíveis |
| Gateway / Web | Protocolos suportados, eventos, checkpoints, permissões, persistência e retomada |
| Outros SDKs | Apenas após integração concreta, com o mesmo corpus aplicável |

### 8.3. Medição de performance

Reutilizar `tools/benchmarks/governance_receipt.py`, a baseline de Governance Receipt e o épico de benchmarks genéricos para SDKs. Não confundir tempo de uma chamada MCP com latência total de uma tarefa de engenharia.

Registrar revisões imutáveis, ambiente, versões de runtimes/SDK, modelo, flags, fixtures, amostras, repetição e regimes de cache. Comparar p50/p95/p99, throughput, RSS agregado incluindo subprocessos, tempo de inicialização, quantidade de chamadas MCP, subprocessos, tamanho de payload e falhas/timeouts.

Para tarefas reais, comparar também sucesso, regressões, aderência ao escopo, violações de governança, intervenção humana, retrabalho, tokens e custo por tarefa. Quando comparar SDK nativo e SDK com Deep Agents Copilot, manter modelo, tarefa, ambiente e orçamento equivalentes dentro de cada par.

A baseline de Receipt consultada contém budgets específicos de consulta, preparação, cold start, throughput e RSS; confirmar a revisão vigente desses budgets antes de adotá-los. Resultados parciais, poucos ensaios ou regressões de cauda não autorizam mudança de arquitetura ou cutover automaticamente.

### 8.4. Medição de simplicidade e manutenibilidade

Usar tarefas representativas executadas em revisões comparáveis: adicionar uma etapa, alterar um gate, registrar uma capability, adicionar uma skill por stack, mudar um contrato e integrar um adapter equivalente. Medir quantidade de fontes editáveis alteradas, tempo/esforço, arquivos gerados, número de implementações autoritativas envolvidas e regressões detectadas. Distinguir edição humana de diff gerado automaticamente.

Avaliar complexidade ciclomática e cognitiva, acoplamento/importações, dependências circulares, duplicação de implementação e duplicação normativa por inventário revisado. Não otimizar uma métrica isolada; fragmentar uma função ou mover complexidade para YAML sem reduzir o custo real não é sucesso.

## 9. Critérios globais de aceite e indicadores

| ID | Indicador | Meta proposta | Como verificar |
|---|---|---|---|
| AC01 | Fontes editáveis por fato normativo | 1 | Inventário de ownership e consumidores |
| AC02 | Implementações autoritativas por decisão de domínio | 1 | Mapa de autoridade e conformidade |
| AC03 | Duplicações manuais de contratos no escopo migrado | 0 | Auditoria e comparação de schemas |
| AC04 | Drift em artefatos gerados no escopo | 0 | Geração determinística e CI |
| AC05 | Regressões críticas de governança observadas | 0 | Casos negativos, E2E e homologação |
| AC06 | Mudança em políticas para adicionar adapter equivalente | 0 | Exercício de extensão com adapter real ou de referência claramente identificado |
| AC07 | Invariantes críticos compartilhados | 100% dos casos aplicáveis aos hosts declarados como cobertos | Matriz e evidência por caso/host |
| AC08 | Contratos de workflows existentes preservados | 100% no escopo, salvo mudança explícita aprovada | Testes de paridade e compatibilidade |
| AC09 | Tokens de instruções carregados | Redução inicial de 30% | Mesmo modelo/tokenizador, host, tarefa e perfil comparáveis |
| AC10 | Artefatos manuais alterados por evolução de workflow | Redução inicial de 60% | Cenários representativos antes/depois |
| AC11 | Regras normativas duplicadas confirmadas | Redução inicial de 80% | Inventário revisado antes/depois |
| AC12 | Performance MCP/runtime | Dentro dos budgets aprovados | Benchmark reproduzível por regime |
| AC13 | Histórico documental | Preservado e com autoridade explícita | Testes de vigência, links e rastreabilidade |
| AC14 | Fronteiras de segurança | Nenhuma ampliação não autorizada | Testes de escopo, ferramentas, permissões e efeitos |
| AC15 | Complexidade e manutenção | Melhoria mensurável nos cenários selecionados | Métricas estruturais e custo de mudança |

As metas de 30%, 60% e 80% são iniciais e devem ser calibradas após a baseline. Percentuais de redução devem usar denominadores explícitos e comparáveis; se a baseline for zero, usar contagem absoluta. Nenhum indicador autoriza a remoção de controles exigidos. A impossibilidade de homologar um host deve ser reportada, com escopo e risco residuais, não ocultada sob uma média global.

## 10. Riscos e mitigação

| Risco | Impacto | Mitigação e condição de bloqueio |
|---|---|---|
| Criar uma segunda arquitetura paralela | Alto | Evoluir Core atual; fachadas temporárias; critério de retirada e proprietário |
| DSL virar linguagem proprietária complexa | Alto | Schema simples, referências tipadas, reutilização do compilador atual; rejeitar abstrações sem ganho |
| Alterar semântica de workflows | Crítico | Caracterização, comparação de pipelines, gates, alternativas, casos negativos e revisão humana |
| Reduzir defesa em profundidade ao deduplicar | Crítico | Mapear fronteiras de confiança; preservar controles preventivos e detectivos necessários |
| Perder estado ou duplicar efeitos no cutover | Crítico | Versão por trace, CAS, reconciliação, testes de migração, retomada e rollback seguro |
| Regressão de latência ou overhead | Alto | Baseline por onda; budgets; não impor worker ou runtime novo sem ganho medido |
| Instruções ou skills não descobertas por IDE | Alto | Preservar formatos nativos e homologar descoberta; fallback seguro |
| Excluir documento vigente do contexto | Alto | Testar vigência e fonte de autoridade; histórico sob demanda; estado desconhecido explícito |
| Apagar cobertura ao consolidar testes | Alto | Prova de sensibilidade e equivalência antes de excluir testes |
| Refatoração de grande escala bloquear evoluções | Alto | Ondas pequenas, escopos independentes, evitar movimentações massivas, coordenar PRs concorrentes |
| Excesso de abstrações e código gerado | Alto | Medir custo de manutenção dos geradores; preferir funções e schemas existentes; evitar geração desnecessária |

### 10.1. Estratégia de compatibilidade e rollback

Toda migração deve declarar contratos externos afetados, versões suportadas, consumidores e condições de retirada. Manter uma única autoridade de execução por trace mesmo durante a compatibilidade. Quando for necessário comparar implementações, usar execução em sombra somente para decisões puras, sem repetir efeitos ou autorizações reais.

Rollback deve preservar o estado e o histórico existentes. Não reverter indiscriminadamente dados, atestações, planos aprovados ou receipts. Se uma tentativa puder ter produzido efeito, exigir reconciliação antes de reexecutar. Alterações que enfraqueçam controles são bloqueadoras mesmo se a suíte estática passar.

## 11. Dependências e coordenação com evoluções existentes

| Evolução relacionada | Integração com este épico |
|---|---|
| Governance Receipt — PRs #114 e #115 e ondas subsequentes | Preservar contratos, medições e decisões de lifecycle; convergir somente após homologação |
| Carregamento determinístico de skills | Reutilizar resolução de fases e provas de entrega; não criar segundo resolver |
| Graph-First e propagação de evidências | Manter precondições, grounding, baseline, delta e vínculo de evidência |
| Governance Kernel e perfis de risco | Evoluir a implementação compartilhada existente; não criar política paralela |
| Governance Sync e governança documental | Reutilizar classificação, findings, projeções e geração determinística |
| Benchmark genérico para SDKs | Compartilhar corpus, métricas e adapters; não assumir que o épico já está concluído |
| Bootstrap e registro de contexto | Integrar CLI e descoberta sem introduzir nova fonte de binding |

O status de cada iniciativa precisa ser reconfirmado quando o épico for retomado. Esta proposta não substitui planos ativos nem exige implementar funcionalidades que tenham sido explicitamente excluídas de outras demandas. Se houver conflito, preservar a decisão aprovada vigente e registrar a proposta de mudança em plano próprio.

## 12. Definition of Done do épico

- [ ] Diagnóstico revalidado contra a revisão efetivamente implementada.
- [ ] Todas as dez frentes concluídas, justificadas como não aplicáveis ou deferidas explicitamente com evidência e risco residual.
- [ ] Uma fonte editável por fato canônico no escopo migrado e ownership documentado.
- [ ] Lifecycle comum e fronteiras de host comprovadas, sem dupla autoridade de execução.
- [ ] Core independente de SDK no nível de domínio, com dependências verificadas.
- [ ] Contratos, gates, isolamento, Graph-First, Evidence-First, receipts, skills e aprovações preservados.
- [ ] MCP, Gateway e ferramentas refatorados onde houver ganho comprovado de coesão, manutenção ou desempenho.
- [ ] Metadados, catálogos e projeções consistentes e reproduzíveis.
- [ ] Histórico preservado e distinguível de contexto vigente nos consumidores aplicáveis.
- [ ] Corpus de conformidade e matriz por host atualizados; resultados reais diferenciados de testes sintéticos.
- [ ] Benchmarks antes/depois reproduzíveis, budgets atendidos ou exceções formalmente decididas.
- [ ] Métricas de simplicidade e manutenção melhoradas em cenários representativos.
- [ ] CLI, onboarding, diagnóstico e documentação de autoria atualizados.
- [ ] Compatibilidade temporária tem proprietário, critério de retirada e prazo/revisão a definir no plano aprovado.
- [ ] CI aplicável aprovado; limitações e riscos residuais registrados.
- [ ] Evidências e decisões de todas as ondas rastreáveis; revisão e aprovação final conforme os workflows vigentes.

## 13. Orientações para a futura retomada pelo Codex

Quando este épico for retomado, utilizar o documento como entrada de planejamento, não como uma autorização para modificar código. Solicitação sugerida:

```text
Analise este épico de consolidação arquitetural do Deep Agents Copilot.

1. Revalide o diagnóstico na branch develop atual, identificando a revisão
   analisada e evidências físicas de cada problema.
2. Consulte os planos, ADRs, regras, workflows e contratos vigentes. Classifique
   S01–S10 como implementados, parciais, pendentes ou não aplicáveis; não
   reimplemente melhorias já comprovadas.
3. Mapeie fontes editáveis concorrentes, responsabilidades duplicadas,
   consumidores e fronteiras de confiança. Diferencie duplicação confirmada
   de hipótese e de defesa em profundidade intencional.
4. Defina baseline, métricas, corpus de conformidade, dependências, riscos e
   estratégia de migração/rollback. Reutilize as ferramentas existentes.
5. Elabore um plano macro do épico e proponha ondas incrementais conforme
   os contratos de governança vigentes. Justifique alterações em relação à
   sequência deste documento e identifique oportunidades de eliminar etapas
   ou artefatos desnecessários.
6. Preserve os diferenciais arquiteturais e todos os controles de segurança.
   Não crie um segundo kernel, uma DSL complexa, microserviços ou abstrações
   sem benefício comprovável. Não reduza agentes/skills por quantidade.
7. Apresente estrutura-alvo, entregáveis, critérios de aceite mensuráveis,
   compatibilidade e evidências esperadas por onda. Não declare suporte de
   host ou SDK sem prova correspondente.
8. Submeta o plano à revisão e ao gate humano aplicável. Não implemente
   enquanto não houver autorização explícita e plano aprovado.
```

## 14. Referências primárias do snapshot

Todos os links de código abaixo estão fixados à revisão analisada, para que a evidência histórica continue identificável mesmo após mudanças em `develop`.

- [README e arquitetura geral](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/README.md)
- [Routing Graph](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/.github/agents/routing-graph.yaml)
- [Pipeline Templates](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/.github/agents/workflows/pipeline-templates.json)
- [Catálogo de agentes](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/.github/agents/catalog.yaml)
- [Invariantes e protocolos](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/.github/agents/workflows/invariantes-e-protocolos.md)
- [Agent Root](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/.github/agents/agent-root.agent.md) e [Agent Router](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/.github/agents/agent-router.agent.md)
- [AGENTS.md](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/AGENTS.md), [CLAUDE.md](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/CLAUDE.md) e [Copilot Instructions](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/.github/copilot-instructions.md)
- [Skills — índice](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/.github/skills/.index.json) e [README](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/.github/skills/README.md)
- [Governance Kernel](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/docs/guides/governance-kernel.md)
- [Matriz de hosts e enforcement](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/docs/reference/hosts-e-enforcement.md)
- [Graph Policy](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py)
- [State Machine](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/tools/headless-governance-runner/src/governance_runner/routing/state_machine.py)
- [Receipt MCP](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/tools/hooks/receipt_mcp.js) e [validador de receipt](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/tools/hooks/validate_step_receipt.js)
- [Governance Receipt — baseline](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/docs/architecture/governance-receipt-baseline.md) e [harness](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/tools/benchmarks/governance_receipt.py)
- [Gateway — SDK Session](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py) e [Governance Pipeline](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py)
- [Governance Sync](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/tools/governance_sync/README.md) e [Router Return Sync](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/tools/agent_router_return_sync/README.md)
- [Estratégia de testes](https://github.com/jezreel8858/deep-agents-copilot/blob/cd819e96739bcb3e1c0dde58a47e6d08a19641be/tests/README.md)
- [PR #114](https://github.com/jezreel8858/deep-agents-copilot/pull/114) e [PR #115](https://github.com/jezreel8858/deep-agents-copilot/pull/115)

## 15. Conclusão

O sucesso deste épico não será medido pela quantidade de código removido. Será medido pela capacidade de realizar mudanças localizadas, previsíveis e testáveis, com menos fontes de verdade, menos decisões duplicadas, menos contexto redundante e a mesma ou maior força de governança.

**Prioridades fundamentais:** definição canônica de workflows; núcleo compartilhado de decisões e lifecycle; uma fonte editável por regra, contrato e metadado. As outras frentes devem reforçar esses objetivos, evitando transferir complexidade para novos mecanismos sem benefício mensurável.

O Deep Agents Copilot deve continuar especializado em governança de engenharia de software, não se transformar em um framework genérico de orquestração por acúmulo de abstrações. A simplificação deve torná-lo mais fácil de manter, operar e evoluir, preservando sua identidade e a confiabilidade conquistada.
