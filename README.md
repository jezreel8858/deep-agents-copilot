# Deep Agents Copilot — Estrutura de Governança Genérica e Reutilizável

## Propósito

Este repositório estabelece uma **base de governança genérica e reutilizável** para uso de IA (Copilot, Claude, ChatGPT) em projetos técnicos.

Objetivo:
- ✅ Governança **desacoplada** de domínio e tecnologia específica
- ✅ Padrões operacionais **reutilizáveis** em qualquer ecossistema
- ✅ Separação clara entre regras globais e customizações por stack/projeto
- ✅ Binding hierárquico com carregamento automático de adapters

---

## Estrutura

### Nível 1: Governança Global (Genérica)

**Fonte de Verdade Operacional:**

- **[`CLAUDE.md`](CLAUDE.md)** — Regras normativas globais, princípios e fluxos genéricos
- **[Instruções do Copilot](.github/copilot-instructions.md)** — Roteamento rápido, autonomy rules e Context Mode

**Características:**
- Sem referência a projetos específicos
- Sem específicos de linguagem ou framework
- Aplicável a qualquer ecossistema

### Nível 2: Adapters (Stack/Domínio Específico)

**Local:** `.github/instructions/`

Exemplos:
- `spring-boot-backend.instructions.md` — Padrões exclusivos para Java/Spring Backend
- `angular-v21-frontend.instructions.md` — Padrões exclusivos para Angular Frontend

**Características:**
- Referências específicas de projeto/tecnologia **permitidas e esperadas**
- Nunca incluem regras globais (apenas referências)
- Declarados em `.github/instructions/README.md` com `applyTo` glob patterns

### Nível 3: Contexto de Binding e Artefatos de Governança

**Local:** `.github/instructions/` e `.github/agents/`

- **`instructions/README.md`** — Mapa de adapters registrados, `applyTo` patterns e carregamento hierárquico
- **`catalog.yaml`** — Catálogo central de agents com modelos recomendados e papéis
- **`routing-graph.yaml`** — ⭐ **Grafo de roteamento declarado** (nós = agents, arestas = condições, política de cascata) — fonte de verdade estrutural do `agent-router` (R-040)
- **`evals/casos-roteamento.yaml`** — Suíte de casos de teste de regressão de roteamento (canônicos, ambíguos, regressão, segurança)

### Nível 4: Portal Unificado de Documentação (Diátaxis & arc42)

**Local:** [`docs/README.md`](docs/README.md)

Centraliza todo o conhecimento técnico em quatro quadrantes Diátaxis:
- 🎓 **Tutoriais**: Primeiros passos, setup de ambiente e motor de grafo.
- 🛠️ **Guias Práticos (How-To)**: Execução dos 10 workflows determinísticos, scanner de projetos e context-mode.
- 📖 **Referência Técnica**: Catálogos de agentes/skills, regras normativas R-001..R-068 e Schemas JSON/YAML (`AgentCard`, `Semantic IR`, `receipt-step-delta-schema.yaml`).
- 💡 **Conceitos & Arquitetura**: [Guia de Arquitetura arc42](docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md) e [Guia de Documentação em Governança de IA](docs/architecture/AI_GOVERNANCE_DOCUMENTATION_GUIDE.md) (alinhado a NIST AI RMF, ISO 42001 e OWASP Agentic AI).

---

## Estrutura Física do Repositório

```
deep-agents-copilot/
├── CLAUDE.md                                    # Governança global (CLAUDE.md)
├── README.md                                    # Visão geral do repositório
├── .ignore / .rgignore                          # Whitelist para ripgrep indexar .github/
│
├── .github/
│   ├── copilot-instructions.md                  # Instruções operacionais Copilot (enxuto)
│   ├── projects.local.yaml                      # Overlay local de projetos (gitignored, R-043)
│   ├── projects.local.yaml.example              # Template rastreado do overlay local (R-043)
│   │
│   ├── agents/                                  # 64 Agents de IA (32 raiz + 32 em 8 stacks; 40 no catalog.yaml raiz)
│   │   ├── catalog.yaml                         # ⭐ Catálogo com modelos e metadados dos agents (ÚNICO)
│   │   ├── routing-graph.yaml                   # ⭐ Grafo estrutural de transições (40 nós)
│   │   ├── workflows.md                         # ⭐ Especificação dos 10 Workflows Canônicos e de Ciclo de Vida
│   │   ├── agent-root.agent.md                  # Orquestrador plano de workflow (R-068)
│   │   ├── agent-router.agent.md                # Entry point obrigatório (R-037/R-042)
│   │   ├── prompt-structuring.agent.md          # Refinamento de prompt (R-041)
│   │   ├── bug-triage.agent.md                  # Triagem de bugs
│   │   ├── pr-gatekeeper.agent.md               # Preparação de PR e commit
│   │   ├── ... (outros agents raiz)
│   │   │
│   │   ├── evals/                               # Suíte de regressão de roteamento
│   │   │   └── casos-roteamento.yaml            # Casos canônicos, ambíguos e regressões
│   │   │
│   │   ├── frontend/angular/                    # Domínio Frontend Angular (sub-catálogo + 8 especialistas)
│   │   └── backend/                             # Domínios Backend (Spring Boot, Reactive, EJB, Python, DB)
│   │
│   ├── skills/                                  # 81 Skills Especializadas
│   │   ├── .index.json                          # Índice estruturado JSON de skills
│   │   ├── README.md                            # Catálogo descritivo de skills
│   │   ├── agent-contracts/                     # Contratos de saída (references/receipt-step-delta-schema.yaml)
│   │   └── ... (skills especializadas)
│   │
│   ├── prompts/                                 # Prompts Canônicos de Workflow (/init-context, /add-project-context...)
│   │   └── README.md                            # Índice de prompts
│   │
│   └── instructions/                            # Adapters de Stack de Código
│       ├── README.md                            # ⭐ SSOT de Binding e Adapters
│       ├── angular-v21-frontend.instructions.md # Convenções Angular
│       ├── spring-boot-backend.instructions.md  # Convenções Spring Boot
│       ├── python-backend.instructions.md       # Convenções Python
│       ├── database.instructions.md             # Convenções Banco de Dados
│       ├── devops.instructions.md               # Convenções DevOps
│       └── local/                               # Adapters locais de projetos (gitignored, R-043)
│
├── docs/                                        # Documentação de Produto, Arquitetura e Planos
│   ├── README.md                                # Central unificada de documentação (Diátaxis)
│   ├── repo-map.md                              # ⭐ Mapa do repositório para navegação determinística
│   ├── plans/                                   # ⭐ Planos de Planejamento e Implementação por workflow (R-064)
│   ├── agent-context/                           # Guias de uso de ferramentas
│   ├── plan/                                    # Planos arquiteturais
│   │   └── 20260830-090000-agent-profiles-taxonomy.md           # Taxonomia consolidada de agents de mercado
│   ├── requirements/                            # Requisitos formais de sistema
│   └── schemas/                                 # Schemas JSON canônicos (IR de migração)
│
├── tools/                                       # Ferramentas Utilitárias, Sync e Telemetria
│   ├── agent_protocol_sync/                     # Sincronizador SSOT do <execution_protocol> (R-059/R-060/R-068)
│   ├── codegraph-visualizer/                    # Visualizador de grafos de código
│   ├── context-insight-visualizer/              # Visualizador de insights de contexto
│   └── otel-langfuse/                           # Coletor OpenTelemetry proxy para Langfuse Cloud (ver docs/context/setup-telemetry-copilot.md)
│
└── tests/                                       # Suíte de Testes Automatizados (pytest)
    ├── governance_audit/                        # Auditoria de regras, instruction budget e smells de governança
    ├── routing_gate/                            # Quality gate de roteamento
    └── operational_flow/                        # Testes de workflows operacionais
```

## Princípios Fundamentais

### 1. **Genericidade Obrigatória (R-038)**

Todo arquivo criado em `.github/` (agents, skills, prompts, copilot-instructions) **DEVE ser genérico**:

```
❌ PROIBIDO em .github/:
- "Use Spring Boot para..."
- "Em Angular, configure..."
- "Integração com [Jira-específica]"

✅ PERMITIDO em .github/instructions/adapters:
- "No backend Java/Spring..."
- "Para projetos Angular..."
- "Adapters registrados em catalog.yaml"
```

**Teste rápido:** Substitua mentalmente `[PROJETO]` e `[TECH]` — o texto continua válido?

### 2. **Sem Duplicação (R-003)**

- Regras globais **vivem apenas em `CLAUDE.md`**
- `.github/copilot-instructions.md` **referencia**, não copia
- Adapters **referem-se a `CLAUDE.md`** para governança global

### 3. **Hierarquia em Caso de Conflito**

```
System Instructions
     ↓
Developer Instructions (este repositório)
     ↓
User Request
     ↓
Arquivos Locais (CLAUDE.md → copilot-instructions.md → adapters)
```

---

## Como Usar

### Controle de Custo e Perfis de Modelos (model-profiles)
Permite alternar localmente os modelos de LLM dos agents e prompts (`default`, `economico`, `balanceado` ou customizado em `model-profiles.local.yaml`), reduzindo consumo de tokens:
- **Listar perfis:** `python -m tools.model_profiles list`
- **Aplicar perfil local:** `python -m tools.model_profiles apply economico` (depois recarregue a janela/chat da IDE)
- **Restaurar perfil default:** `python -m tools.model_profiles restore`
- **Verificar integridade:** `python -m tools.model_profiles doctor`
- Guia completo, limitações de IDE e fluxo Git seguro: [`docs/guides/model-profiles.md`](docs/guides/model-profiles.md).

### Para Desenvolvedores de IA (Copilot, Cursor, Claude Code)

1. Carregue **`CLAUDE.md`** como fonte de verdade global
2. Carregue **`.github/copilot-instructions.md`** para roteamento operacional
3. Identifique o projeto/stack alvo
4. Carregue o adapter correspondente via `.github/instructions/README.md`

**Fluxo operacional:**

```mermaid
flowchart TD
    U(["Solicitação do Usuário\n(Turno N)"]) --> BYPASS{"Slash Prompt explícito?\n(router_bypass — R-037/R-063)"}

    BYPASS -- "Sim (/init-context, /add-project-context,\n/commit, etc.)" --> SLASH["Execução Direta do .prompt.md\nbinding-initializer · adapter-generator · pr-gatekeeper"]
    BYPASS -- "Não (Chat livre / /agent-router)" --> ROOT["agent-root (Orquestrador Raiz — R-068)\nGerencia workflow_tracking + correlation_context"]

    ROOT -- "1ª ação obrigatória (R-037)\nrun_subagent" --> ROUTER["@agent-router (Triagem & Roteamento — R-054)\nHealth Check R-034 · Deriva R-042 · Fast-Path R-050"]

    ROUTER -- "Ambíguo / Aberto (R-041)" --> PS["@prompt-structuring\nRefinamento (loop máx. 5x)"]
    PS -- "Retorno para nova triagem" --> ROUTER

    ROUTER -- "Emite ordem_execucao\n(Fast-Path R-050 / Fast-Chaining R-050.1)" --> ROOT

    subgraph FLAT["Execução Plana por Etapa (Flat Delegation — R-068)"]
        direction TB
        S1["1️⃣ Planejamento & Arquitetura (Read-Only)\nrequirements-analyst · deep-search · feature-planner\ntech-solution-architect · business-rules-extractor\nrefactor-planner · ddd-bounded-context-mapper · adr-sentinel"]
        CG["🕸️ @codegraph-engine (R-045)\nSub-rotina determinística de AST, ciclos e blast radius"]
        S2["2️⃣ Gate Documental & Crítica Pré-HITL (R-064/R-065)\n@docs-engineer (DRAFT) → @plan-critic (≤2x) → ask_questions (APPROVED)"]
        S3["3️⃣ Implementação por Domínio (8 Routers → 24 Especialistas)\nangular · react · spring-boot · spring-reactive · ejb · struts · python · database\n↳ *-arch-advisor · *-developer · especialistas de testes · database-specialist"]
        S4["4️⃣ Qualidade, Segurança, Ops & Governança (R-065)\nbug-triage · debugger · test-strategy · code-review · code-style-enforcer\nsecurity-reviewer · performance-agent · devops-engineer · runtime-verifier\nrepo-hygiene-auditor · compliance-guardrails · governance-factory · governance-maintainer · agent-auditor"]

        S1 <-. "consulta estrutural" .-> CG
        S1 --> S2
        S2 -- "plan_ref aprovado" --> S3
        S3 --> S4
    end

    ROOT -- "Despacha etapa_atual + step_delta\n(1 subagent por vez)" --> S1
    S4 -- "Retorna receipt + step_delta\n(plan_conformance · overflow_ref ≤ 10 itens)" --> ROOT

    ROOT -- "plan_drift_detected (R-064)" --> ROUTER

    MCP[("context-mode MCP\nctx_index · ctx_search · ctx_execute\n(wf:<trace>:state & delta:step-<n>)")] <--> ROOT
    MCP <--> FLAT

    ROOT --> DONE(["Resposta Consolidada\n(Turno N)"])
    DONE -. "Turno N+1: avança pipeline ativo (R-068)\nou Fast-Chaining R-050.1 / Deriva R-042" .-> ROOT
```

> 40 agents no catálogo raiz (64 totais com especialistas de stack), agrupados em 6 perfis de mercado — ver [§ Cobertura de Mercado](#cobertura-de-mercado--perfis-de-agents) para o diagrama detalhado por agent e a análise de aderência às práticas consolidadas.

### Para Adicionar Novo Adapter

1. **Criar** `.github/instructions/<nome>.instructions.md`
   ```yaml
   ---
   applyTo: ["src/**/*.ext"]  # Glob patterns
   ---
   # Conteúdo específico do stack/domínio
   ```

2. **Registrar** em `.github/instructions/README.md`:
   ```yaml
   adapters:
     - name: seu-adapter
       applies_to: ["src/**/*.ext"]
       description: "Descrição breve"
   ```

3. **Documentação** via `.github/instructions/README.md`

---

## Cobertura de Mercado — Perfis de Agents

> Análise completa: [`docs/plans/architecture/20260830-090000-agent-profiles-taxonomy.md`](docs/plans/architecture/20260830-090000-agent-profiles-taxonomy.md) — consolidação de fontes de mercado (Anthropic, OpenAI, Microsoft, Google DeepMind, GitHub, SpecWeave, ArXiv) sobre quais perfis de agent devem existir em um flow multi-agent de desenvolvimento de software.

### O que o mercado recomenda (2026)

Frameworks de referência (Claude Code/Agent SDK da Anthropic, Microsoft Agent Framework, OpenAI Agents SDK, MetaGPT/ChatDev, SpecWeave — 11 agents) convergem para **22 perfis de agent** organizados em **6 categorias funcionais**: Planejamento/Análise, Arquitetura/Design, Implementação, Qualidade/Validação, Documentação/Aprendizado e Governança/Orquestração.

### Quanto este projeto cobre

| Categoria de Mercado | Perfis Esperados | Cobertos Neste Projeto | Cobertura |
|---|---|---|---|
| 🎯 Planning & Analysis | Planner, PM/Analyst, Researcher, Plan Critic | `requirements-analyst`, `deep-search`, `feature-planner`, `plan-critic` | ✅ 100% |
| 📐 Architecture & Design | Architect, Impact Analyzer, Rules Extractor, Refactor Planner, DDD, ADR | `tech-solution-architect`, `codegraph-engine`, `business-rules-extractor`, `refactor-planner`, `ddd-bounded-context-mapper`, `adr-sentinel` | ✅ 100% |
| 💻 Implementation | Coder por stack, Debugger, DB Specialist | `angular-router`, `react-router`, `spring-boot-router`, `spring-reactive-router`, `ejb-router`, `struts-router`, `python-router`, `database-router`, `database-specialist` | ✅ 100% |
| ✅ Quality & Validation | Test Strategy/Impl, Reviewer, Security, Performance, QA, Runtime | `bug-triage`, `debugger`, `test-strategy`, `code-review`, `code-style-enforcer`, `security-reviewer`, `performance-agent`, `devops-engineer`, `runtime-verifier`, `repo-hygiene-auditor` | ✅ 100% |
| 📚 Documentation & Learning | Docs Engineer, Context Builder | `docs-engineer` | ✅ 100% |
| 🔄 Governance & Orchestration | Router, Memory Manager, Guardrails, Factories, Gatekeeper, Maintainer | `agent-router`, `prompt-structuring`, `governance-factory`, `governance-maintainer`, `agent-auditor`, `binding-initializer`, `adapter-generator`, `compliance-guardrails`, `pr-gatekeeper` | ✅ 100% |

**Resultado**: **40 agents no catálogo raiz (64 totais)**, cobrindo **~95% dos 22 perfis consolidados de mercado** — nível de maturidade comparável ao modelo de referência SpecWeave (11 agents core, expandido aqui com granularidade enterprise adicional em segurança/performance/compliance/banco de dados).

### Mapa de Agents por Perfil (Mermaid)

```mermaid
flowchart TB
    subgraph COL_A
        direction TB
        subgraph CAT1["🎯 PLANNING & ANALYSIS"]
            direction TB
            A1[requirements-analyst] ~~~ A2[deep-search] ~~~ A3[feature-planner] ~~~ A4[plan-critic]
        end

        subgraph CAT2["📐 ARCHITECTURE & DESIGN"]
            direction TB
            B1[tech-solution-architect] ~~~ B2[codegraph-engine] ~~~ B3[business-rules-extractor]
            B4[refactor-planner] ~~~ B5["ddd-bounded-context-mapper 🗺️"] ~~~ B6["adr-sentinel 📜"]
        end

        subgraph CAT3["💻 IMPLEMENTATION — Domain Routers & Specialists"]
            direction TB
            C1[angular-router] ~~~ C2[spring-boot-router] ~~~ C3[spring-reactive-router] ~~~ C4[ejb-router]
            C5[python-router] ~~~ C6[database-router] ~~~ C7[database-specialist]
        end

        CAT1 ~~~ CAT2 ~~~ CAT3
    end

    subgraph COL_B
        direction TB
        subgraph CAT4["✅ QUALITY & VALIDATION"]
            direction TB
            D1[bug-triage] ~~~ D2[debugger] ~~~ D3[test-strategy] ~~~ D4[code-review] ~~~ D5[code-style-enforcer]
            D6["security-reviewer 🔒"] ~~~ D7["performance-agent ⚡"] ~~~ D8["devops-engineer 🐳"] ~~~ D9["runtime-verifier 🩺"] ~~~ D10["repo-hygiene-auditor 🧹"]
        end

        subgraph CAT5["📚 DOCUMENTATION & LEARNING"]
            direction TB
            E1[docs-engineer]
        end

        subgraph CAT6["🔄 GOVERNANCE & ORCHESTRATION"]
            direction TB
            F1["agent-router ⭐"] ~~~ F1a["agent-root"] ~~~ F2[prompt-structuring] ~~~ F3[governance-factory] ~~~ F4[agent-auditor] ~~~ F5[binding-initializer]
            F6[adapter-generator] ~~~ F8["compliance-guardrails 🛡️"] ~~~ F9["pr-gatekeeper 📦"] ~~~ F10["governance-maintainer 🛠️"]
        end

        CAT4 ~~~ CAT5 ~~~ CAT6
    end

    style COL_A fill:none,stroke:none
    style COL_B fill:none,stroke:none

    style CAT1 fill:#102a43,stroke:#334e68,stroke-width:2px
    style CAT2 fill:#2d1b4e,stroke:#6236ff,stroke-width:2px
    style CAT3 fill:#0b3823,stroke:#27ab83,stroke-width:2px
    style CAT4 fill:#3d2204,stroke:#f08c00,stroke-width:2px
    style CAT5 fill:#381228,stroke:#e03131,stroke-width:2px
    style CAT6 fill:#1f2933,stroke:#616e7c,stroke-width:2px
```


> 🔒⚡🧠 marcam os 9 agents adicionados na rodada de fechamento de gaps (2026-09-01), após pesquisa de mercado dedicada e validação contra o catálogo de perfis consolidados — ver changelog em `.github/agents/catalog.yaml`.

### Por que isso importa

- **Consolidação com práticas de mercado**: cada categoria acima tem correspondência direta com o que Anthropic, Microsoft e OpenAI documentam publicamente como arquitetura de referência para agentic software engineering em 2026.
- **Sem overengineering (R-011)**: perfis que o mercado às vezes trata como agent dedicado (ex.: "Reflection", "Fan-out") foram avaliados e implementados como **capacidade de agent existente** quando um único consumidor não justificava novo agent — evitando fragmentação excessiva do catálogo.
- **Rastreabilidade de gap-to-agent**: todo agent tem procedência documentada — perfil de mercado → gap identificado → skill pesquisada → agent criado → registrado em `catalog.yaml`/`routing-graph.yaml`/`casos-roteamento.yaml` (R-015/R-040).

---

## Regras de Ouro

| Regra | Aplica-se em | Razão |
|-------|------------|-------|
| **R-037: Agent Router First** | Toda solicitação | Triagem + governança |
| **R-042: Re-triagem por Turno (Anti Sticky-Session)** | Toda solicitação subsequente ao 1º turno | Evita agent downstream continuar sozinho após deriva de intenção |
| **R-040: Grafo de Roteamento** | Toda nova rota de agent | Dado estruturado > prosa; rastreabilidade + evals |
| **R-034: Health Check Binding** | Novo repositório | Descoberta de adapters |
| **R-038: Genericidade Obrigatória** | Tudo em `.github/` | Reutilização |
| **R-031: Plano Auto-Implementável** | Implementação | Zero-interrupção após aprovação |
| **R-033: Documentação Viva Auto-Sincronizada** | Governança | Atualização automática de `docs/` e READMEs afetados pela entrega; proibição de arquivos especulativos |

---

## Referências Rápidas

- **Governança Global:** [`CLAUDE.md`](CLAUDE.md)
- **Operacional:** [`.github/copilot-instructions.md`](.github/copilot-instructions.md)
- **Catalog de Adapters + Artefatos:** [`.github/instructions/README.md`](.github/instructions/README.md)
- **Workflows Operacionais Determinísticos (R-050):** [`.github/agents/workflows.md`](.github/agents/workflows.md)
- **Grafo de Roteamento (R-040):** [`.github/agents/routing-graph.yaml`](.github/agents/routing-graph.yaml)
- **Suíte de Evals:** [`.github/agents/evals/casos-roteamento.yaml`](.github/agents/evals/casos-roteamento.yaml)
- **Cobertura de Mercado — Perfis de Agents:** [`docs/plans/architecture/20260830-090000-agent-profiles-taxonomy.md`](docs/plans/architecture/20260830-090000-agent-profiles-taxonomy.md)
- **Plano de Melhorias Implementado:** [`docs/plans/implementation/20260830-090000-architecture-plano-implementacao-orquestracao.md`](docs/plans/implementation/20260830-090000-architecture-plano-implementacao-orquestracao.md)
- **Agents Disponíveis:** `.github/agents/README.md`
- **Skills Disponíveis:** `.github/skills/README.md`
- **Adapters Registrados:** `.github/instructions/README.md`

---

## Status Atual (2026-09-21 — Versão 2.29.0)

### Governança Global & Blindagem Sistêmica
- ✅ **Regras normativas consolidadas** (`CLAUDE.md` — Regras R-001 a R-068).
- ✅ **Alívio de Instruction Budget & Contratos Estruturados (R-068)**: Compactação do `<execution_protocol>`, `.github/copilot-instructions.md` e `agent-root.agent.md` com *Progressive Disclosure*, schema canônico `receipt-step-delta-schema.yaml` (`SSOT R-003`), propagação de `step_delta` + `overflow_ref` (claim-check > 10 itens), bloqueio automático de `plan_drift_detected` (`R-064`) e guarda de orçamento em `tests/governance_audit/test_instruction_budget.py`.
- ✅ **Governança Estrita de Routers (R-054 / Smell 2.23)**: Least privilege com baseline de 7 tools, Zero Pre-Routing Discovery e Flat Delegation universal para eliminar consumo inútil de créditos.
- ✅ **Portão de Reúso e Generalização Sistêmica (R-055 — Anti-Silo Fix)**: Avaliação compulsória de impacto em peers (Q1), templates canônicos (Q2) e testes determinísticos (Q3) em qualquer manutenção.
- ✅ **Precedência Mandatória e Blindagem Universal de Context Mode (R-008 e R-056 / Smell 2.24)**: Primazia absoluta de sandboxing para leitura, modificação e criação de arquivos (Think-in-Code) blindada em 100% dos 49 agentes mutadores de todas as stacks, templates canônicos e fábrica (`governance-factory`), com proibição estrita de ferramentas nativas de editor e terminal quando context-mode disponível (rebaixadas a fallback exclusivo de indisponibilidade).
- ✅ **Proibição Estrita de Terceirização de Edição Manual ao Usuário (R-057 / Smell 2.25 — Anti-Manual User Delegation)**: Erradicação de becos sem saída onde agentes analíticos e de triagem (read-only) instruíam o usuário a editar código por falta de tools; avanço determinístico de workflow e delegação plana obrigatória para executores downstream.
- ✅ **Single-Turn MCP Batching Compulsório (R-008, R-046, R-056 / Smell 2.26)**: Erradicação do MCP Tool Chaining sequencial no chat; exigência de consolidação em chamada única via `ctx_batch` ou script síncrono único em `ctx_execute` para análises multi-arquivo, diffs e comandos, com paridade de tooling em 100% dos agentes do catálogo.
- ✅ **Workflows Canônicos Determinísticos (R-050)**: 10 workflows operacionais com State Machines rígidas e banners visuais anti-cegueira.
- ✅ **Endurecimento Determinístico e Paridade de Governança em Bugfix e Refatoração (`WORKFLOW-BUG-FIX` e `WORKFLOW-REFACTORING`)**: Paridade estrita de rigor determinístico equivalente à migração de frameworks, erradicando intuições causais e efeitos colaterais silenciosos:
  - **`WORKFLOW-BUG-FIX`**: RCA estruturado (5 Whys / Fishbone) sob a regra inegociável *evidence before hypothesis* (mínimo de 2 fontes independentes de evidência técnica observável: stack trace, runtime log, payload de rede, APM ou teste isolado); classificação determinística compulsória entre falha `flaky` (instabilidade intermitente por concorrência/ambiente/poluição de estado) vs `regressao_real`; pré-requisito mandatório de declaração antecipada de `blast_radius_estimado` (callers e módulos afetados) e `rollback_plan` no `workflow_state` antes de emitir diff cirúrgico; **Mini Mutation-Check** proporcional ao risco no Estado 4 (injeção de 1 a 3 mutantes sintéticos eliminados pelo Red Test, erradicando falsos-verdes); e **Observação Pós-Fix / Canary Gate** no Estado 5 com métricas de telemetria e janela de observação definidas para defeitos críticos (P0/P1, segurança, autenticação e integridade de dados).
  - **`WORKFLOW-REFACTORING`**: **Contract Testing** formal (**Pact-style / consumer-driven** contract tests ou OpenAPI / JSON Schema Diff) no gate de contratos (Estado 2a) para proteção de APIs públicas e contratos entre múltiplos módulos; **Camada de Redundância Proporcional ao Blast Radius** no Estado 5 para blast radius moderado ou alto, composta por: (1) Auditoria Reversa de Símbolos (`reverse_symbol_audit` via grafo determinístico), (2) Mini Mutation Gate (`mini_mutation_gate` na Golden Master) e (3) Differential Replay Leve (`differential_replay_leve` comparando snapshots de entrada e saída pré/pós refatoração); e governança de Rollback fortalecida no Estado 5b com cálculo, registro e reporte quantitativo do **`blast_radius_revertido`** (nós Mikado revertidos, arquivos e callers restaurados) no `workflow_state`.
- ✅ **Migração Determinística com Tríplice Redundância Pós-Migração**: Elevação do `WORKFLOW-FRAMEWORK-MIGRATION` para 6 etapas canônicas com Symbol Exhaustion Gate, Anti-Omission AST Validator, Reverse Orphan Audit, Mutation Parity e Differential Shadow Replay.
- ✅ **Portal Unificado de Documentação & Framework Diátaxis**: Centralização em [`docs/README.md`](docs/README.md) e formalização do [`AI_GOVERNANCE_DOCUMENTATION_GUIDE.md`](docs/architecture/AI_GOVERNANCE_DOCUMENTATION_GUIDE.md) alinhado a NIST AI RMF, ISO 42001 e OWASP Agentic AI.
- ✅ **Suíte de Testes Automatizados**: **193 testes determinísticos 100% passando** no pytest.

### Adapters de Stack
- ✅ `spring-boot-backend.instructions.md` — Java/Spring Boot
- ✅ `angular-v21-frontend.instructions.md` — Angular 21
- ✅ `python-backend.instructions.md` — Python
- ✅ `database.instructions.md` — Banco de dados / Migrações
- ✅ `devops.instructions.md` — Docker, Kubernetes, CI/CD

### Agents (40 catalogados na raiz / 64 totais — ver [§ Cobertura de Mercado](#cobertura-de-mercado--perfis-de-agents) para o mapa completo)
- ✅ `agent-router` v1.5.0 — PASSO 0.3 de re-triagem por deriva de intenção (R-042), output com campo `Agente Ativo`, roteamento direto para todos os 37 agents downstream
- ✅ `prompt-structuring` — passo mandatório pós-Health Check (R-041), loop de auto-refinamento (máx. 5 iterações)
- ✅ 37 agents downstream especializados no catálogo raiz (mais 24 especialistas em 8 stacks), agrupados por função:
  - **Planejamento/Análise:** `requirements-analyst`, `deep-search`, `feature-planner`, `plan-critic`
  - **Arquitetura/Design:** `tech-solution-architect`, `codegraph-engine`, `business-rules-extractor`, `refactor-planner`, `ddd-bounded-context-mapper`, `adr-sentinel`
  - **Implementação (Domain Routers & Specialists):** `angular-router`, `react-router`, `spring-boot-router`, `spring-reactive-router`, `ejb-router`, `struts-router`, `python-router`, `database-router`, `database-specialist`
  - **Qualidade/Validação:** `bug-triage`, `debugger`, `test-strategy`, `code-review`, `code-style-enforcer`, `security-reviewer`, `performance-agent`, `devops-engineer`, `runtime-verifier`
  - **Documentação:** `docs-engineer` (modos `author`/`curate`)
  - **Governança de Agents/Skills/Prompts/Memória/Entrega:** `governance-factory`, `governance-maintainer`, `agent-auditor`, `binding-initializer`, `adapter-generator`, `compliance-guardrails`, `pr-gatekeeper`

### Skills (81 indexadas)
- ✅ Tier 1 (Core — 15 Tier 1): `context-mode`, `efficient-batch-code-modification`, `agent-contracts`, `handoff-governance`, `confidence-fallback-policy`, `agent-safety-guardrails`, `terminal-governance`, `code-tracing`, `business-rules-governance`, `java-jdk-backend-governance`, entre outras
- ✅ Tier 2 (Support — 65 Tier 2): 65 skills cobrindo testing (backend/frontend/Spring Boot/Angular/React/Python), observability, quality, tooling, research, frontend patterns, backend patterns, **documentation** (`documentation-writing-patterns`), **requisitos** (`requirements-engineering-patterns`), **segurança** (`security-review-patterns`), **performance** (`performance-engineering-patterns`), **compliance** (`compliance-governance-patterns`), **decomposição de tarefas** (`task-decomposition-patterns`), **conformidade de planos R-064** (`plan-conformance-patterns`) e **DevOps** (`devops-agent-patterns`)
- ✅ Tier 3 (Experimental — 1 Tier 3): `agent-memory-policy` — memória episódica/semântica/procedimental

### Consolidações e Gaps de Mercado Fechados (2026-09-02)
- ✅ Fusões canônicas para redução de redundância semântica: `test-strategy` (estratégia e matriz de risco), `docs-engineer` (unifica author/curate) e `governance-factory` (unifica agent/skill/prompt factory).
- ✅ Novos perfis especializados enterprise integrados: `runtime-verifier` (read-only pre-flight), `pr-gatekeeper` (preparação de PR pós quality gate blindado contra quebra de fences de markdown) e `database-specialist` (migrações de schema e integridade).
- ✅ Agents de maturidade enterprise e governança adicionados: `security-reviewer`, `performance-agent`, `compliance-guardrails`, `feature-planner`, `plan-critic`, `devops-engineer`, `debugger`, `code-style-enforcer`, `refactor-planner`.
- ✅ Governança sincronizada atomicamente (R-015/R-040): `catalog.yaml` (40 agents na raiz / 64 totais), `README.md` (raiz e agents), `routing-graph.yaml` (40 nós) e `casos-roteamento.yaml`.
- ✅ Cobertura de perfis de mercado: **~95% dos 22 perfis consolidados**.

### Artefatos Estruturais de Orquestração
- ✅ `.github/agents/routing-graph.yaml` — grafo de roteamento declarado (R-040): 40 nós, arestas condicionais e política de cascata rule-based→semantic→LLM; aresta reversa universal `*downstream → agent-router` (R-042)
- ✅ `.github/agents/evals/casos-roteamento.yaml` — suíte de testes de regressão de roteamento (canônicos, ambíguos, regressão, segurança + variantes)
- ✅ `.github/instructions/README.md` v1.2 — seção `governance_artefacts` com os artefatos estruturais
- ✅ `docs/plans/architecture/20260830-090000-agent-profiles-taxonomy.md` — análise consolidada de mercado + gaps + recomendações

### Anti Sticky-Session (R-042)
- ✅ Todo agent downstream/specialist declara seção "Retorno ao Router" com gatilho objetivo de deriva de intenção (mudança de verbo de ação, stack fora de competência, pedido de execução em agent read-only).
- ✅ Visibilidade obrigatória: toda resposta abre com `Agente Ativo: <name>` e sinalização de handoff quando aplicável.

### Supervisores de Domínio e Especialistas por Stack
- ✅ Supervisores hierárquicos (`angular-router`, `spring-boot-router`, `react-router`, `spring-reactive-router`, `ejb-router`, `struts-router`, `python-router` e `database-router`) orquestram seus especialistas dedicados em análise (Advisory) e implementação tática, testing-first e diffs cirúrgicos.

---

## Contribuindo

1. **Alteração em regra global?** → Edite `CLAUDE.md`, sincronize copilot-instructions.md
2. **Novo adapter?** → Crie em `.github/instructions/`, registre em `catalog.yaml`
3. **Nova documentação?** → Use `kebab-case`, valide genericidade (R-038)
4. **Docs vivas auto-sincronizadas** → Atualize `docs/` e READMEs afetados sem esperar pedido manual; nunca crie arquivos especulativos (R-033)

---

**Governança reutilizável. Multi-projeto. Zero-dependência.**

<!-- R-064/R-065: Cadeia pós-plano unificada: *-arch-advisor / planejador retorna motivo: "plano_materializacao_pendente" -> @docs-engineer (materializador único docs/plans/<tipo>/ DRAFT) -> @plan-critic (R-065) -> Gate HITL -> executor (Q&A consultivo isento). -->
