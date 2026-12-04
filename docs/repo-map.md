# Mapa do Repositório (Repo Map) — deep-agents-copilot

> **Fonte de verdade para navegação determinística de arquivos.**
> Este mapa documenta a localização exata de todos os componentes de governança, agents, skills, prompts, adapters e documentação deste repositório, eliminando buscas cegas e falhas de localização (`0 matches`).

---

## Metadados do Mapa
- **Última Atualização:** 2026-11-20
- **Versão:** v2.43.0
- **Alinhamento Normativo:** R-003 (SSOT), R-015 (Atualização Atômica de Catálogo), R-037/R-040 (Roteamento), R-043 (Overlay Local), R-064 (Duplo Gate Documental), Instruction Budget & Progressive Disclosure e R-068 (Orquestração Plana & `receipt` + `step_delta`)

---

## 1) Princípio de Localização Direta (Zero Blind Searches)

Agentes de IA devem sempre priorizar **caminhos canônicos diretos** (`ctx_execute` com `fs`/`path` ou `read_file` apenas como fallback) em vez de buscas exploratórias especulativas (`file_search` ou `grep_search`).

Quando for estritamente necessário buscar por padrão:
- Use glob com curinga inicial: `**/<nome-do-arquivo>` (essencial em workspaces multi-root).
- Os arquivos de busca `.ignore` e `.rgignore` na raiz liberam a indexação de `.github/` para ferramentas baseadas em ripgrep.

---

## 2) Desambiguação Crítica: Catálogos e Binding

| Arquivo | Localização Canônica | Propósito Exclusivo | O que contém |
|---|---|---|---|
| **Catálogo de Agents** | `.github/agents/catalog.yaml` | Metadados dos agentes e de seus modos | Modelos recomendados (Gemini, Claude), prioridades, domínios, related_skills |
| **Manifest de Binding e Adapters** | `.github/instructions/README.md` | Carregamento hierárquico e stacks de tecnologia | Lista de adapters canônicos por stack, convenções e regras de binding |
| **Overlay Local de Projetos** | `.github/projects.local.yaml` | Projetos locais conectados (gitignored, R-043) | Configurações locais privadas de repositórios do desenvolvedor |
| **Template de Overlay Local** | `.github/projects.local.yaml.example` | Modelo rastreado para novos workspaces | Estrutura de exemplo para configuração local sem vazamento |

> ⚠️ **ATENÇÃO AGENTES**: Ao buscar o modelo de um agent (`[Model] Delegando para @<agent>`), consulte EXCLUSIVAMENTE `.github/agents/catalog.yaml`. NUNCA procure agents em outros catálogos.

---

## 3) Guia Rápido de Localização (Quick File Finder)

| Se você precisa de... | Caminho Canônico no Repositório |
|---|---|
| **Regras Globais de Governança (Ground Truth)** | `CLAUDE.md` |
| **Instruções Operacionais e Roteamento** | `.github/copilot-instructions.md` |
| **Orquestrador Plano de Workflow (R-068)** | `.github/agents/agent-root.agent.md` |
| **Catálogo Completo de Agents (ÚNICO)** | `.github/agents/catalog.yaml` |
| **Grafo Estruturado de Roteamento (R-040)** | `.github/agents/routing-graph.yaml` |
| **Workflows Operacionais Canônicos** | `.github/agents/workflows.md` |
| **Invariantes, Pipeline & `workflow_tracking`** | `.github/agents/workflows/invariantes-e-protocolos.md` |
| **Schema Canônico `receipt` + `step_delta` (SSOT)** | `.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml` |
| **Suíte de Evals de Roteamento** | `.github/agents/evals/casos-roteamento.yaml` |
| **Manifest de Binding e Adapters** | `.github/instructions/README.md` |
| **Índice Estruturado de Skills** | `.github/skills/.index.json` |
| **Catálogo Textual de Skills** | `.github/skills/README.md` |
| **Índice Completo de Prompts** | `.github/prompts/README.md` |
| **Planos de Planejamento por Workflow (R-064)** | `docs/plans/` |
| **Planos de Implementação Técnica (R-064)** | `docs/plans/implementation/` |
| **Portal Unificado de Documentação (Diátaxis)** | `docs/README.md` |
| **Mapa Estrutural do Repositório** | `docs/repo-map.md` |

---

### Inventário gerado

A região `repo-inventory` é obrigatória. O Governance Sync valida seus limites e conteúdo.

<!-- governance-sync:begin repo-inventory -->

| Inventário | Total |
|---|---:|
| Agentes | 15 |
| Skills | 62 |
| Workflows canônicos | 10 |
| Instructions genéricas | 6 |
| Prompts | 24 |
| Schemas JSON | 10 |
| Manifestos de componentes | 5 |

Diretórios de primeiro nível no índice Git: `.a2a/`, `.aiassistant/`, `.clinerules/`, `.config/`, `.githooks/`, `.github/`, `apps/`, `deploy/`, `docs/`, `scripts/`, `templates/`, `tests/`, `tools/`.

A lista cobre caminhos versionados. Configurações locais, saídas de runtime e caminhos
opcionais devem ser identificados por sua documentação ou regras de ignore.

| Fonte versionada | Tipo de entrypoint | Comando ou destino |
|---|---|---|
| `apps/web/Dockerfile` | CMD | `["node", "server.js"]` |
| `apps/web/package.json` | script de início Node.js | `next start` |
| `deploy/local-chat-gateway/Dockerfile` | CMD | `["local_chat_gateway.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8080"]` |
| `deploy/local-chat-gateway/Dockerfile` | CMD | `python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=3)" &#124;&#124; exit 1` |
| `deploy/local-chat-gateway/Dockerfile` | ENTRYPOINT | `["python", "-m", "uvicorn"]` |
| `tools/bootstrap/__main__.py` | Módulo Python | `python -m tools.bootstrap` |
| `tools/governance_sync/__main__.py` | Módulo Python | `python -m tools.governance_sync` |
| `tools/headless-governance-runner/pyproject.toml` | scripts | `governance-runner → governance_runner.cli:main` |
| `tools/mcp-otel-proxy/package.json` | bin Node.js | `mcp-otel-proxy → ./bin/mcp-otel-proxy.js` |
| `tools/model_allowlist/__main__.py` | Módulo Python | `python -m tools.model_allowlist` |
| `tools/model_profiles/__main__.py` | Módulo Python | `python -m tools.model_profiles` |
| `tools/plan_lineage_query/__main__.py` | Módulo Python | `python -m tools.plan_lineage_query` |

<!-- governance-sync:end repo-inventory -->

## 4) Estrutura e responsabilidades

| Área | Responsabilidade |
|---|---|
| [Agentes e workflows](../.github/agents/) | Definições de agentes por capacidade, catálogo, grafo e execução. |
| [Instruções](../.github/instructions/README.md) | Binding e adapters que fornecem o contexto de stack. |
| [Skills](../.github/skills/README.md) e [prompts](../.github/prompts/README.md) | Capacidades reutilizáveis, índices e entradas documentadas. |
| [Planos](plans/README.md) e [implementação](plans/implementation/README.md) | Planejamento, allowlist, gates e registros de execução. |
| [Arquitetura](architecture/) e [ADRs](adr/README.md) | Visões do sistema e decisões com seus estados. |
| [Contexto de agentes](agent-context/), [setup](context/) e [guias de IA](ai-copilot/) | Integração de ferramentas, templates e instruções de operação. |
| [Referências](reference/) e [schemas](schemas/) | Contratos compartilhados e matrizes de capacidades e enforcement. |
| [Ferramentas](../tools/README.md) e [testes](../tests/README.md) | Entrypoints, validadores, integração e suites. |
| [Aplicação web](../apps/web/), [Gateway](../deploy/local-chat-gateway/) e [Runner](../tools/headless-governance-runner/) | Código, configuração e operação dos componentes. |

## 5) Disposição de caminhos e artefatos

| Caminho | Responsabilidade e consumidores | Decisão | Evidência e condição de mudança |
|---|---|---|---|
| `docs/agent-context/`, `docs/context/`, `docs/ai-copilot/` | Guias de ferramentas, setup e orientação de uso; portal e integrações de IDE. | Manter | Propósitos distintos. Validar links e consumidores antes de consolidar. |
| `docs/guides/`, `docs/architecture/`, `docs/schemas/`, `docs/adr/` | Operação, arquitetura, contratos e decisões; pessoas, agentes e validadores. | Manter | Os índices e catálogos ligam as áreas. |
| `templates/` e `tools/` | Templates e entrypoints; consumidores de autoria, auditoria e CI. | Manter | Uma mudança requer inventário de entrypoints e teste por consumidor. |
| `apps/` e `deploy/` | Aplicações e implantação; Docker, Compose e GitHub Actions. | Manter | A migração do Gateway depende de benefício, paridade, impacto em consumidores e rollback comprovados. |
| `consolidar-agents-14*.md` | Registros históricos da consolidação. A versão enxuta aponta para a versão integral. | Preservar como histórico | Qualquer arquivamento precisa preservar a referência entre os documentos e a evidência. |
| `apps/web/codegraph-view.html` e `deploy/local-chat-gateway/codegraph-view.html` | Visualizações com conteúdo distinto; guia e template CodeGraph são consumidores observados. | Manter | Hashes diferentes. A remoção exige prova de que o consumidor não depende da variante. |
| `deploy/local-chat-gateway/src/local_chat_gateway.egg-info/` | Metadados legados de packaging. O manifest atual gera `deep_agents_gateway.egg-info`. | Retirado do índice | Sem consumidor textual encontrado. O aditivo do Lote 7 registra a retirada e a reversão pelas entradas dos blobs anteriores. |

## 6) Histórico de Atualizações do Mapa

| Data | Versão | Modificações Principais |
|---|---|---|
| **2026-11-20** | **v2.43.0** | Registro do orquestrador raiz `agent-root.agent.md` (`R-068`), schema SSOT `receipt-step-delta-schema.yaml` (`R-003`), sincronizador `tools/agent_protocol_sync/` e guardrail `tests/governance_audit/test_instruction_budget.py`. |
| **2026-09-27** | **v2.42.0** | Inclusão das pastas `docs/plans/` e `docs/plans/implementation/` para fechamento de gap da regra **R-064** (Duplo Gate Documental de Planejamento e Implementação). Atualização da árvore física e do Quick File Finder. |
| **2026-09-11** | **v2.6.0** | Consolidação arquitetural em `.github/`, extinção de catálogos redundantes e unificação do catálogo de agents em `.github/agents/catalog.yaml`. |
| **2026-09-10** | **v2.5.0** | Publicação inicial do Repo Map como infraestrutura canônica de navegação determinística para agentes de IA (Zero Blind Searches). |
