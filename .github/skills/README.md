# Skills — governança genérica

Skills são pacotes de conhecimento reutilizável para apoiar execução de tasks.

> Regras globais: `../../CLAUDE.md`
> Regras operacionais: `../copilot-instructions.md`

## 1) Front-matter Obrigatório (skill)

Toda skill deve declarar no topo:

- `name`
- `description`
- `triggers` (PT-BR, quando aplicável)
- `tools` (quando aplicável)

## 2) Tiers (uso recomendado)

- **Tier 1 (Core — 15 skills):** uso frequente e transversal.
- **Tier 2 (Support — 39 skills):** uso condicionado por cenário.
- **Tier 3 (Experimental — 1 skill):** uso restrito e validado caso a caso (total: 55 skills indexadas em `.index.json`).

## 3) Skills Atuais (estado verificado)

Os procedimentos consolidados aparecem como referências nas skills canônicas. Consulte o [mapa de migração](../../docs/guides/migracao-skills-consolidadas.md) para localizar uma entrada anterior.

| Skill | Tier sugerido | Quando usar |
|---|---|---|
| [runtime-readiness](runtime-readiness/SKILL.md) | Tier 2 | Registrar pré-requisitos locais para bug fix, SCA e migração. |
| [verification-before-completion](verification-before-completion/SKILL.md) | Tier 2 | Sustentar conclusões com verificações atuais e evidência por módulo. [Compatibilidade com Superpowers](verification-before-completion/references/superpowers-compatibility.md) |
| **`prompt-engineering-patterns`** | 🧠 **Tier 2** | Técnicas consolidadas (APE/OPRO/DSPy/Anthropic/OpenAI) para estruturar prompts em seções canônicas Markdown (## Tarefa, ## Contexto, ## Restrições e Não-Escopo, ## Formato de Saída Esperado), detectar ambiguidade objetivamente e aplicar self-critique — base do agent `arch-advisor` (modo `prompt_synthesis`) |
| `harness-engineering-patterns` | Tier 1 | Fornece diretrizes e heurísticas de Harness Engineering: diagnóstico harness vs modelo, heurística da zona inteligente (~100k tokens), poda anti-bloat e execução autônoma Ralph Loop |
| `context-mode` | Tier 1 | Roteamento ctx-first, coleta em batch, busca indexada e processamento em sandbox com economia de tokens/créditos |
| `tavily` | Tier 2 | Pesquisar documentação externa, changelog, versões e referências de terceiros |
| `mermaid-diagrams` | Tier 2 | Criar diagramas Mermaid legíveis para documentação, ADRs e análises técnicas |
| `design-pattern-selection-patterns` | Tier 2 | Decision Tree objetiva para selecionar/descartar design patterns (GoF, funcionais, arquiteturais, resiliência) em planejamento, com guardrails anti-overengineering e mini-ADR no Plano R-064 — usada pelo `arch-advisor` com o contexto da stack |
| `agent-contracts` | Tier 1 | Padronizar contrato de entrada, saída e não-escopo de agents |
| `handoff-governance` | Tier 1 | Definir critérios e payload mínimo de handoff entre agents |
| `confidence-fallback-policy` | Tier 1 | Definir score de confiança e regras de fallback/escalonamento |
| `agent-safety-guardrails` | Tier 1 | Aplicar guardrails de segurança e compliance em respostas de agents |
| `agent-observability-otel` | Tier 2 | Padronizar telemetria e rastreabilidade de execução de agents |
| `agent-evals-lab` | Tier 2 | Definir suíte de avaliação contínua e regressão de agents |
| `yaml-governance` | Tier 2 | Manipular, validar e governar arquivos YAML/YML com segurança, tipagem e schema |
| **`test-implementation-backend`** | ⭐ **Tier 2** | Padrões **genéricos** de testes backend (agnóstico de framework — pirâmide, AAA, mocks) |
| **`test-implementation-frontend`** | ⭐ **Tier 2** | Padrões **genéricos** de testes frontend (agnóstico de framework — componentes, E2E) |
| **`jira-mcp`** | 🛠️ **Tier 2** | Integração segura com Jira via servidor MCP `sooperset/mcp-atlassian` (`uvx`) — Least-Tools por perfil, JQL enxuta, `context-mode` e guardrails contra prompt injection (ASI01) |
| **`jira-writing-patterns`** | 📝 **Tier 2** | Estrutura, redação e formatação de issues Jira (Epic/Story/Task/Subtask/Bug) — templates por tipo, Gherkin, INVEST, DoR/DoD e formatação Cloud (ADF) vs Server/DC; complementa `jira-mcp` |
| **`playwright-mcp`** | 🧠 **Tier 1** | Automação de navegador real via Accessibility Tree (`browser_snapshot`) para o servidor MCP `microsoft/playwright-mcp` — seletores semânticos, ciclo de vida de abas, inspeção de rede/console e guardrails de segurança (RCE, prompt injection) |
| **`test-coverage-governance`** | 🧪 **Tier 2** | Estratégia agnóstica de cobertura por risco, seams pré-acordados (testing-first + refactor fora do loop) e relatórios consolidados |
| `project-scanner` | Tier 2 | Scanner automático de projetos para detecção de stack e convenções |
| `git-governance` | Tier 2 | SSOT modular de git workflow: branch naming, commits A/B, PR com matriz de risco e rollback, guardrail de segredos em camadas e Keep a Changelog — `references/` com 5 módulos |
| **`terminal-governance`** | 🔧 **Tier 1** | Boas práticas obrigatórias para uso de `run_in_terminal` — prevenção de poluição de contexto, truncamento de saída, não-interativo, lote, padrões proibidos e watchdog obrigatório (`timeout -k` / `Start-Job`+`Wait-Job`) para comando potencialmente bloqueante |
| **`code-tracing`** | 🔧 **Tier 1** | Rastrear código do sintoma à causa raiz — grep vs semântico, stack trace parsing, call graph, rastreio de API/método, coleta mínima de evidências |
| **`business-rules-governance`** | 📋 **Tier 1** | Taxonomia, templates, extração/validação de regras em markdown e documentação de Bounded Contexts (`CONTEXT-MAP.md`) |
| **`integration-contract-analysis`** | 🔗 **Tier 2** | Análise de contratos de integração (OpenAPI, AsyncAPI, gRPC, GraphQL): detecção de **breaking changes**, classificação BREAKING/COMPATIBLE/DEPRECIAÇÃO, consumidores afetados |
| **`agent-memory-policy`** | 🧠 **Tier 3** | Política de memória long-term para agents: tipos episódico, semântico e procedimental, incluindo checkpoint automático pré-risco (`ctx_index` antes de comando de risco). Foco em memória procedimental (agents auto-adaptativos) com guardrails e aprovação humana obrigatória |
| **`angular-frontend-patterns`** | 🅰️ **Tier 2** | Boas práticas/patterns de codificação Angular (standalone, template/binding, Signals+RxJS, segurança e consistência) |
| **`react-frontend-patterns`** | ⚛️ **Tier 2** | Boas práticas/patterns de codificação React moderno (Server/Client Components, hooks, segurança e consistência arquitetural) |
| **`frontend-visual-feedback-loop`** | 👁️ **Tier 2** | Visual Feedback Loop (VFL) agnóstico (Angular, React, Vue, Svelte): renderização isolada (Storybook/dev-server), inspeção multimodal (viewports 375/768/1440px), Árvore de Acessibilidade (AOM) e asserções visuais Playwright |
| **`design-system-component-contracts`** | 🧱 **Tier 2** | Governança de contratos de componente para design system: tokens, variantes/estados, Inputs/Outputs, semver, depreciação, breaking change e acessibilidade |
| **`spring-boot-backend-patterns`** | ☕ **Tier 2** | Baseline enterprise para análise/recomendação Spring Boot (arquitetura, observabilidade, segurança, performance e migração) |
| **`spring-reactive-webflux-patterns`** | ⚛️ **Tier 2** | Baseline enterprise para análise/recomendação WebFlux/Reactor (adequação reativa, backpressure, resiliência e operação) |
| **`java-jdk-backend-governance`** | ☕ **Tier 1** | Governança de versões Java/JDK backend (LTS, compatibilidade, segurança, performance e trilha de migração) |
| **`documentation-writing-patterns`** | 📝 **Tier 2** | Diretrizes agnósticas de domínio para escrever documentação técnica em `.md` (Diátaxis, ADR/MADR, README, formatação chunking-friendly para IA) — base do agent `docs-engineer` |
| **`code-review-patterns`** | 🔎 **Tier 2** | Diretrizes de mercado para revisão de código por IA — severidade (bloqueador/alta/sugestão), dimensões (correção/segurança/convenções/impacto/testes/performance), critérios de bloqueio de merge, Convergence Contract, Noise Budget e heurística anti-AI Slop (assimilado de `the-judge`, Tech Leads Club, CC-BY-4.0) — base do agent `code-review` |
| **`requirements-engineering-patterns`** | 🧾 **Tier 2** | Engenharia de Requisitos (ISO/IEC/IEEE 29148, EARS, INVEST, Gherkin/BDD, FURPS+) para elicitar e estruturar requisitos a partir de pedido ambíguo, com detecção de *solution-jumping* (Five Whys) — base do agent `arch-advisor` (modo `requirements`) |
| **`structured-intake-patterns`** | 📥 **Tier 2** | Padrão canônico de coleta estruturada via `ask_questions` (P1..PN), critério de "mínimo necessário para prosseguir" e template de consolidação — base de `bug-triage`, `arch-advisor` (modo `test_strategy`), `docs-engineer` (modo `business_rules`), `arch-advisor` (modo `requirements`) |
| **`governance-factory-patterns`** | 🏭 **Tier 1** | Fluxo canônico Factory Pattern (criar/revisar/auditar), checklist de qualidade estrutural e formato de saída ✅/❌ parametrizável — base do agent `governance-maintainer` (modo `create`) |
| **`specialist-hybrid-advisory-implementation-patterns`** | 🧑‍🔧 **Tier 1** | Template canônico do perfil híbrido (Advisory + Implementação) para specialists de stack — base dos especialistas de domínio em frontend e backend |
| **`governance-audit-patterns`** | 🕵️ **Tier 1** | Catálogo dos 16 agent/governance smells (anti-padrão estrutural, gap de perfil, desalinhamento contratual perfil ↔ tools ↔ skills ↔ catálogo, R-046, R-044, R-051 e drift normativo R-0XX) com sintoma, detecção estática Tier 1, severidade e remediação — base do agent `agent-auditor` |
| **`repository-hygiene-patterns`** | 🧹 **Tier 2** | Diretrizes e matriz canônica para auditoria e garantia de higiene de repositório, documentação essencial (README, CONTRIBUTING, LICENSE), segurança de versionamento (.gitignore) e práticas de CI/CD — base do agent `agent-auditor` (modo `repo_hygiene`) |
| **`security-review-patterns`** | 🔒 **Tier 2** | OWASP Top 10:2025, ASVS 5.0, OWASP LLM/Agentic AI, SCA (CVE/CVSS), detecção de secrets e rubrica de triagem — base do agent `security-reviewer` |
| **`performance-engineering-patterns`** | ⚡ **Tier 2** | Core Web Vitals (LCP/INP/CLS), N+1 queries, profiling de latência e otimização de query — base do agent `code-review` (modo `performance`) |
| **`compliance-governance-patterns`** | 🛡️ **Tier 2** | SOC 2/GDPR/LGPD/HIPAA/ISO 27001, audit trails, least privilege e retenção de dado pessoal — base do agent `code-review` (modo `compliance`) |
| **`task-decomposition-patterns`** | 📋 **Tier 2** | Decomposição sequencial/hierárquica/paralela, granularidade 2-3 níveis, validação de dependências, Reversibility Tiers (T1/T2/T3), protocolo `replan_node` e grounding factual via Knowledge Graph — base do agent `arch-advisor` (modo `feature_planning`) |
| **`refactoring-planning-patterns`** | 🏗️ **Tier 2** | Planejamento de refatoração estrutural (Mikado Method, Strangler Fig, Branch by Abstraction, Characterization Tests, DAG de etapas e rollback multicamada) — base do agent `arch-advisor` (modo `refactoring_planning`) |
| **`plan-conformance-patterns`** | 🛡️ **Tier 2** | Protocolo determinístico em níveis (Allowlist, Blast Radius via @codegraph-engine, Verificação de Reversibilidade Nível 2.1 e Checagem Semântica) para verificar conformidade de escopo do diff contra o Plano de Implementação aprovado (R-064) — base dos agents `code-review` e `pr-gatekeeper` |
| **`devops-agent-patterns`** | 🐳 **Tier 2** | Checklists de revisão Dockerfile/Kubernetes/CI-CD/IaC e estratégias de deployment — base do agent `code-review` (modo `devops`) |
| **`codegraph-optave-usage`** | 🕸️ **Tier 2** | Uso da lib externa `@optave/codegraph` (CLI local e MCP Server enxuto, zero API keys) como motor único de build/consulta de grafo de código — query, blast radius, ciclos, dead code, dataflow e CI gate. Base do agent `codegraph-engine` |
| **`efficient-batch-code-modification`** | ⚡ **Tier 1** | Edição em lote otimizada para economia de tokens e créditos Copilot — análise prévia (dry-run), tool calls agrupadas na mesma rodada, minimal diffs cirúrgicos e proteção anti-corrupção em arquivo único grande/estruturado via padrão verificado (R-051) |

> 💡 **Cross-Reference & Guias Especializados**:
> - Veja também: `prototype-patterns` para prototipagem rápida e validação de viabilidade de UI/estado.
> - Veja também: `interactive-wizard-patterns` para setup interativo e assistentes passo a passo (HITL).

## 4) Instructions associadas

| Documento | Escopo |
|---|---|
| `*.instructions.md` | Adapters específicos por projeto/stack (carregar sob demanda) |

## 5) Triggers em PT-BR

- Prefira termos acionáveis e objetivos.
- Evite frases ambíguas ou genéricas.
- Atualize triggers quando houver falso negativo recorrente.

## 6) Source Docs Mínimos

- `CLAUDE.md`
- `.github/copilot-instructions.md`
- Documentos específicos da própria skill

## 7) Regras de Manutenção

- Não inventariar skills inexistentes.
- Ao criar/alterar skill, atualizar este catálogo na mesma entrega.
- Manter instruções curtas e rastreáveis.

## Skills de engenharia por capacidade

- [technical-context-resolution](technical-context-resolution/SKILL.md) — Resolver contexto por módulo, aplicar skills por fase e reidratar evidências em runtimes interativos e headless.
- [software-engineering-patterns](software-engineering-patterns/SKILL.md) — Implementar alterações de produção simples, compatíveis e verificáveis, preservando contratos e regras de negócio.
- [test-engineering-patterns](test-engineering-patterns/SKILL.md) — Projetar testes comportamentais determinísticos, proporcionais ao risco e capazes de detectar regressões reais.
- [architecture-engineering-patterns](architecture-engineering-patterns/SKILL.md) — Fundamentar decisões de arquitetura read-only e produzir planos proporcionais, verificáveis e reversíveis.
- [python-backend-patterns](python-backend-patterns/SKILL.md) — Aplicar padrões Python por módulo, versão e framework comprovados.
- [ejb-backend-patterns](ejb-backend-patterns/SKILL.md) — Evoluir módulos EJB respeitando container, transações, concorrência e compatibilidade Java EE/Jakarta EE.
- [struts-backend-patterns](struts-backend-patterns/SKILL.md) — Evoluir módulos Struts com fronteiras MVC e compatibilidade de versão verificadas.

## 8) Índice Estruturado

- Fonte estruturada: `.github/skills/.index.json`.
- Em conflito entre texto e JSON, corrigir os dois na mesma entrega.