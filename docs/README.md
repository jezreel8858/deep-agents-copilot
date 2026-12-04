# Portal de Documentação — Deep Agents Copilot

> **Bem-vindo à Central Unificada de Documentação do Ecossistema Multi-Agente.**  
> Esta documentação é estruturada seguindo o framework internacional **[Diátaxis](https://diataxis.fr/)**, dividindo o conhecimento técnico em quatro quadrantes orientados às necessidades do leitor: **Tutoriais** (aprendizado prático), **Guias Práticos** (como resolver tarefas), **Referência Técnica** (especificações e schemas) e **Conceitos & Arquitetura** (entendimento profundo).

---

## 🗺️ Mapa da Documentação (Matriz Diátaxis)

```
                          PRÁTICA (Ação)
                                ▲
                                │
          1. 🎓 TUTORIAIS       │       2. 🛠️ GUIAS PRÁTICOS (HOW-TO)
     Passo a passo para novos   │    Soluções para objetivos específicos
      desenvolvedores e IAs     │     e procedimentos operacionais
                                │
APRENDIZADO ────────────────────┼──────────────────── TRABALHO
(Iniciação)                     │                    (Execução)
                                │
        4. 💡 CONCEITOS         │       3. 📖 REFERÊNCIA TÉCNICA
   Arquitetura, arc42, NIST     │    Catálogos, Schemas JSON,
   AI RMF, decisões e porquês   │    regras normativas (R-xxx)
                                │
                                ▼
                         TEORIA (Cognição)
```

---

## 1. 🎓 Tutoriais (Learning-Oriented)
*Documentos guiados voltados ao aprendizado prático passo a passo para desenvolvedores humanos e agentes autônomos que estão começando no repositório.*

- [**Guia de Primeiros Passos & Setup**](context/setup-context-mode-intellij.md): Configuração do ambiente integrado com JetBrains IntelliJ IDEA / PyCharm e ativação do `context-mode` MCP.
- [**Guia Operacional do Motor de Grafo**](agent-context/codegraph-guia-uso.md): Tutorial prático de inicialização e consulta ao `@optave/codegraph` para análise estrutural de código sem IA.
- [**Guia Rápido de Git Commits**](ai-copilot/global-git-commit-instructions.md): Referência rápida de Conventional Commits para desenvolvedores, alinhada à skill canônica git-governance.

---

## 2. 🛠️ Guias Práticos / How-To (Goal-Oriented)
*Procedimentos operacionais focados em objetivos concretos e problemas específicos do dia a dia de engenharia.*

- **Como Rodar Workflows Canônicos**:
  - [Workflows Operacionais Determinísticos](../.github/agents/workflows.md): Especificação dos 10 workflows canônicos (incluindo Gate Cético Pré-HITL via `@plan-critic` / R-064), com endurecimento determinístico e paridade de rigor entre Migração (6 etapas, Symbol Exhaustion e Tríplice Redundância), Bug-Fix (RCA estruturado 5 Whys/Fishbone com dupla evidência observável, classificação flaky vs regressão real, pré-declaração de blast radius e rollback plan, mini mutation-check anti falso-verde e observação pós-fix/canary) e Refatoração (Contract Testing Pact-style / consumer-driven, camada de redundância proporcional com auditoria reversa de símbolos, mini mutation gate e differential replay leve, e rollback com registro de blast_radius_revertido).
- **Como Elaborar Planos de Workflow (R-064 — Taxonomia Unificada `docs/plans/<tipo>/`)**:
  - [Planos de Planejamento e Taxonomia `docs/plans/<tipo>/`](plans/README.md): Convenção das 8 subpastas canônicas (`feature/`, `refactor/`, `architecture/`, `implementation/`, `test-strategy/`, `bug-triage/`, `requirements/`, `governance/`), frontmatter R-064 e delegação de escrita.
  - [Planos de Implementação Técnica](plans/implementation/README.md): Convenção e template do Plano de Implementação técnica (`docs/plans/implementation/`).
- **Como Adicionar Contexto de Novo Projeto**:
  - [Project Context Builder](../.github/skills/governance-factory-patterns/references/contexto-de-projeto.md): Como executar `/add-project-context` para gerar adapters em `local/` sem vazar dados para o repositório público (R-043/R-044).
- **Como Operar em Modo Context Mode**:
  - [Context Mode MCP Guide](agent-context/context-mode.md): Boas práticas de execução no sandbox, Think-in-Code e prevenção de saturação da janela de contexto (R-056).
- **Como Auditar e Corrigir Smells de Agentes**:
  - [Catálogo de Smells de Governança](../.github/skills/governance-audit-patterns/SKILL.md): Como identificar e sanar os 35 smells canônicos de governança (2.1 a 2.34, incluindo 2.7.1).

---

## 3. 📖 Referência Técnica (Information-Oriented)
*Especificações formais, catálogos estruturados, schemas de validação e regras normativas para consulta rápida e auditoria automatizada.*

- **Regras Normativas de Governança (Ground Truth)**:
  - [CLAUDE.md](../CLAUDE.md): Fonte de verdade operacional global (Regras R-001 a R-064).
  - [Instruções Copilot](../.github/copilot-instructions.md): Diretrizes operacionais e fast-paths do GitHub Copilot.
  - [Mapa do Repositório (Repo Map)](repo-map.md): Fonte de verdade para navegação determinística de arquivos (Zero Blind Searches).
- **Catálogos Estruturados de Agentes e Skills**:
  - [Catálogo Central de Agents](../.github/agents/catalog.yaml): Metadados, modelos, ferramentas e restrições dos 40 agents no catálogo raiz (64 totais).
  - [Grafo de Roteamento Estrutural](../.github/agents/routing-graph.yaml): Grafo declarativo de nós, arestas e regras de transição (R-040).
  - [Índice Geral de Skills](../.github/skills/.index.json): Mapeamento de 82 skills (15 Tier 1, 66 Tier 2, 1 Tier 3) por tier e categoria.
  - [Catálogo de Prompts Workflow](../.github/prompts/README.md): Prompts padronizados de orquestração.
- **Schemas Canônicos de Validação (JSON Schema)**:
  - [`agentcard.schema.json`](schemas/agentcard.schema.json): Schema de especificação de identidade e capacidades de agentes (A2A Protocol / IETF Draft).
  - [`migration-ir.schema.json`](schemas/migration-ir.schema.json): Schema canônico da Representação Intermediária (Semantic IR) para migrações agnósticas de framework.
- **Requisitos de Sistema (EARS / INVEST)**:
  - [`20260830-090000-migration-engine.md`](plans/requirements/20260830-090000-migration-engine.md): Requisitos do motor agnóstico de migração (REQ-001 a REQ-009) em `docs/plans/requirements/`.
- **Histórico e Versionamento**:
  - [CHANGELOG.md](../CHANGELOG.md): Histórico completo de versões SemVer e entregas do ecossistema.

---

## 4. 💡 Conceitos & Arquitetura (Understanding-Oriented)
*Explicações conceituais, decisões de design arquitetural, enquadramento em padrões internacionais e o racional por trás das regras.*

- [**Guia Canônico de Arquitetura e Governança (arc42)**](architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md): Documento mestre em 12 seções arc42 cobrindo metas, restrições, contexto, building blocks, runtime view e conceitos transversais.
- [**Blueprint: Runner Headless de Governança (Copilot SDK)**](architecture/BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md): Arquitetura do runner determinístico CI/CD para compilação do routing-graph e auditoria headless.
- [**Blueprint: Observabilidade de Agents (OTel + Langfuse)**](architecture/BLUEPRINT_AGENT_OBSERVABILITY.md): Arquitetura de telemetria passiva em 3 camadas, proxy stdio MCP e OTel Collector.
- [**Guia de Boas Práticas de Documentação em Governança de IA**](architecture/AI_GOVERNANCE_DOCUMENTATION_GUIDE.md): Alinhamento com NIST AI RMF, ISO/IEC 42001, OWASP Agentic AI, Diátaxis e living documentation.
- [**Guia Canônico de Segurança de Aplicação e Vulnerabilidades (AppSec)**](architecture/APPLICATION_SECURITY_GUIDE.md): Matriz dos 6 pilares de AppSec (SAST, SCA + Reachability, DAST, IAST, Secrets e ASPM), OWASP Top 10, ASVS 5.0 e SLAs de remediação CVSS.
- **Planos e Decisões de Arquitetura (ADR / Blueprints)**:
  - [Plano do Motor Agnóstico de Migração](plans/architecture/20260830-090300-plano-motor-migracao-agnostica.md): Blueprint técnico do motor IR-based em `docs/plans/architecture/`.
  - [Taxonomia de Perfis de Agentes](plans/architecture/20260830-090000-agent-profiles-taxonomy.md): Categorização de agentes segundo benchmarks de mercado em `docs/plans/architecture/`.

---

## Catálogos de governança

- [Ferramentas e entrypoints](../tools/README.md)
- [Contratos compartilhados](reference/contratos.md)
- [Capacidades por host e enforcement](reference/hosts-e-enforcement.md)
- [Decisões arquiteturais](adr/README.md)

## 📋 Diretrizes para Contribuição e Manutenção de Docs

Ao adicionar ou editar documentação neste repositório:
1. **Classificação Diátaxis Obrigatória**: Antes de escrever, defina o quadrante do documento (Tutorial, How-to, Referência ou Conceito).
2. **Genericidade Absoluta (R-038)**: Nunca vincule nomes de projetos privados, classes de negócio ou dados proprietários em documentos compartilhados.
3. **Headings Hierárquicos**: Mantenha sequência estrita de títulos (`#` → `##` → `###`) para garantir chunking limpo por ferramentas de IA e RAG.
4. **Living Documentation (R-033)**: Toda alteração arquitetural, de regra ou de workflow exige atualização sincronizada dos documentos correlatos na mesma entrega.
- **Como Operar o Pipeline Sintético de Roteamento (`synth-*`) com Copilot SDK**:
  - [Guia do Pipeline Sintético de Roteamento (`synth-*`) e GitHub Copilot SDK](guides/synth-routing-eval-copilot-sdk-guide.md): Passo a passo completo de autenticação (`COPILOT_SDK_AUTH_TOKEN`), uso de `synth-generate`, `synth-eval`, `synth-export`, `synth-promote`, inspeção SQLite e troubleshooting.

<!-- R-064/R-065: Cadeia pós-plano unificada: *-arch-advisor / planejador retorna motivo: "plano_materializacao_pendente" -> @docs-engineer (materializador único docs/plans/<tipo>/ DRAFT) -> @plan-critic (R-065) -> Gate HITL -> executor (Q&A consultivo isento). -->
