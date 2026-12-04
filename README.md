# Deep Agents Copilot

**Governança multiagente para engenharia de software assistida por IA.**

Organize trabalho com agentes por capacidade, registre decisões com evidências e aplique gates nos pontos em que o runtime consegue verificá-los.

[![CI de roteamento em develop](https://github.com/jezreel8858/deep-agents-copilot/actions/workflows/routing-quality-gate.yml/badge.svg?branch=develop)](https://github.com/jezreel8858/deep-agents-copilot/actions/workflows/routing-quality-gate.yml?query=branch%3Adevelop) · [Licença MIT](LICENSE)

[Quick Start](#quick-start) · [Arquitetura](#arquitetura) · [Workflows](#workflows) · [Hosts](#hosts-e-integrações) · [Documentação](#documentação)

## Visão geral

O Deep Agents Copilot reúne definições de agentes, políticas de roteamento, workflows e ferramentas de validação. Equipes de desenvolvimento, arquitetura, qualidade e plataforma podem usá-lo para planejar, implementar e revisar mudanças com escopo explícito. A configuração atende ao GitHub Copilot em IDEs e tem componentes próprios para execução Headless e uso via Gateway.

| Princípio | O que muda na prática |
|---|---|
| **Capability-First** | O roteamento seleciona a capacidade necessária. Modo, skill e contexto técnico especializam o trabalho por projeto. |
| **Evidence-First** | O retorno de uma etapa registra o artefato e as evidências que sustentam a decisão de avançar. |
| **Graph-First** | Quando o fluxo requer análise estrutural e o grafo está disponível, dependências e alcance de impacto orientam o plano. |

## Quick Start

Use o fluxo abaixo para começar no **GitHub Copilot Chat**. Você precisa de Git, acesso ao Copilot e um host que descubra prompts e agentes do workspace. Para rodar as verificações locais, use Python 3.11 ou superior e as [dependências de testes](tests/README.md).

1. **Clone e abra o workspace.**

   ```sh
   git clone https://github.com/jezreel8858/deep-agents-copilot.git
   cd deep-agents-copilot
   ```

   Abra essa pasta na IDE e confirme que o Copilot Chat lista os [prompts do repositório](.github/prompts/README.md). Se o host exigir configuração manual, consulte o [guia de Context Mode](docs/agent-context/context-mode.md) e a [matriz de hosts](docs/reference/hosts-e-enforcement.md).

2. **Inicialize a governança.** No chat, execute [`/init-context`](.github/prompts/init-context.prompt.md) uma vez por sessão. Ele identifica o ambiente e orienta o provisionamento de servidores Model Context Protocol (MCP). Revise as pendências apontadas para sua IDE.

3. **Registre o projeto-alvo.** Para trabalhar com outro repositório, use [`/add-project-context`](.github/prompts/add-project-context.prompt.md) com o caminho do projeto a registrar. O [template versionado](.github/projects.local.yaml.example) e o [guia de binding](.github/instructions/README.md) mostram como separar o contexto desse projeto do restante do workspace.

4. **Verifique e faça a primeira solicitação.** Rode [`/health`](.github/prompts/health.prompt.md) e, se necessário, [`/ctx-doctor`](.github/prompts/ctx-doctor.prompt.md) no chat. Confirme que os MCPs exigidos pela tarefa estão disponíveis. Comece com: “Inspecione os pontos de entrada deste projeto, cite os arquivos consultados e mantenha o checkout em leitura.” O resultado esperado é um diagnóstico com fontes, que você possa conferir.

> [!TIP]
> [`/connect-integration-graphs`](.github/prompts/connect-integration-graphs.prompt.md) é uma etapa opcional para investigar integrações entre projetos já registrados. Para uso programático ou como serviço, siga o [guia do Runner](tools/headless-governance-runner/README.md) ou o [guia do Gateway](deploy/local-chat-gateway/README.md).

## Como funciona

O diagrama mostra o fluxo de trabalho governado. Cada workflow escolhe as etapas, os agentes e os controles adequados à tarefa.

```mermaid
flowchart TD
    request["Solicitação"] --> root["Agent Root"]
    root --> router["Agent Router classifica a intenção"]
    router -->|Devolve rota e ordem| pipeline["Raiz conduz o pipeline"]
    pipeline --> controls{"Gate aplicável"}
    controls -->|Liberação ou aprovação registrada| capability["Capacidade selecionada"]
    capability -->|Receipt e evidências retornam à raiz| validation["Validar a etapa"]
    validation -->|Há próxima etapa| pipeline
    validation -->|Concluído| result["Resultado consolidado"]
    controls -->|Bloqueado| pending["Pendência ou escalonamento"]
    validation -->|Falha| pending
```

No percurso com raiz declarada, o roteador decide a rota e a raiz coordena a delegação direta, com retorno de controle entre etapas. O pipeline separa planejamento e execução quando há requisito de plano. A aprovação humana, quando exigida, antecede a escrita. Alguns slash prompts têm caminhos próprios definidos nos [contratos de prompts](.github/prompts/README.md). Consulte as definições de [Agent Root](.github/agents/agent-root.agent.md) e [Agent Router](.github/agents/agent-router.agent.md).

## Arquitetura

| Camada | Fontes e componentes | Responsabilidade |
|---|---|---|
| Orquestração | [Routing Graph](.github/agents/routing-graph.yaml), [Pipeline Templates](.github/agents/workflows/pipeline-templates.json) | Declarar rotas, etapas, modos e guardas. |
| Capacidades e contexto | [Catálogo](.github/agents/catalog.yaml), [skills](.github/skills/README.md), [adapters](.github/instructions/README.md) | Associar responsabilidades ao contexto técnico da tarefa e carregar instruções conforme a necessidade. |
| Ferramentas e runtime | [Context Mode](docs/agent-context/context-mode.md), [CodeGraph](docs/agent-context/codegraph-guia-uso.md), [Runner](tools/headless-governance-runner/README.md), [Gateway](deploy/local-chat-gateway/README.md) | Recuperar contexto, inspecionar dependências ou operar fluxos nas superfícies suportadas. |
| Políticas e verificação | [Governance Kernel](docs/guides/governance-kernel.md), [contratos](docs/reference/contratos.md), [Governance Sync](tools/governance_sync/README.md) | Aplicar ou verificar os controles que cada ferramenta ou runtime integra. |

O [guia de arquitetura](docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md) detalha as fronteiras. As [ferramentas do repositório](tools/README.md) também incluem exportação de definições, perfis de modelos e instrumentação de observabilidade.

### Agentes e capacidades

| Papel | Agentes | Responsabilidade |
|---|---|---|
| Coordenação | `agent-root`, `agent-router` | Conduzir etapas, classificar intenção e selecionar rota. |
| Planejamento e investigação | `arch-advisor`, `deep-search`, `codegraph-engine`, `debugger` | Planejar, coletar fontes, mapear dependências e investigar causa raiz. |
| Implementação e testes | `developer`, `test-engineer` | Alterar código de produção dentro do escopo e construir ou executar a verificação por testes. |
| Revisão | `plan-critic`, `code-review`, `security-reviewer` | Revisar planos, código e riscos de segurança conforme o fluxo. |
| Governança e entrega | `docs-engineer`, `governance-maintainer`, `agent-auditor`, `pr-gatekeeper` | Materializar documentação, manter governança, auditar evidências e verificar prontidão para entrega. |

Os [agentes e seus modos](.github/agents/README.md) têm responsabilidades comuns entre stacks. Skills reaproveitáveis e adapters selecionados pelo contexto fornecem a especialização técnica.

### Contexto e múltiplos projetos

As [regras globais](CLAUDE.md) e as [instruções do Copilot](.github/copilot-instructions.md) definem a base comum. O binding acrescenta o contexto da stack e aplica o adapter local do projeto registrado. O overlay é ignorado pelo Git; o repositório versiona o [template](.github/projects.local.yaml.example). Confira o repositório-alvo e seu escopo autorizado antes de executar uma alteração, sobretudo em integrações entre projetos.

## Workflows

| Workflow | Finalidade | Quando usar |
|---|---|---|
| [Bug Fix](.github/agents/workflows/workflow-bug-fix.md) | Reproduzir, localizar a causa e validar a correção. | Regressões e falhas observáveis. |
| [Refactoring](.github/agents/workflows/workflow-refactoring.md) | Mudar a estrutura e proteger o comportamento. | Código legado, contratos sensíveis ou impacto amplo. |
| [Technical Analysis](.github/agents/workflows/workflow-technical-analysis.md) | Investigar em leitura e emitir diagnóstico. | Dependências, alcance de impacto e avaliação de alternativas. |
| [Feature Development](.github/agents/workflows/workflow-feature-development.md) | Refinar requisitos, planejar, implementar e testar. | Funcionalidade ou mudança de comportamento. |
| [Governance Maintenance](.github/agents/workflows/workflow-governance-maintenance.md) | Auditar e atualizar artefatos de governança dentro de um plano. | Mudanças em documentação, contratos e políticas do ecossistema. |
| [Dependency Vulnerability Remediation](.github/agents/workflows/workflow-dependency-vulnerability-remediation.md) | Investigar advisories e verificar compatibilidade e regressões. | Correção de vulnerabilidades em dependências. |
| [Framework Migration](.github/agents/workflows/workflow-framework-migration.md) | Planejar migração e verificar paridade entre origem e destino. | Mudança de framework ou stack. |
| [Release Readiness](.github/agents/workflows/workflow-release-readiness.md) | Consolidar sinais de qualidade e prontidão. | Antes de uma entrega ou rollout. |
| [Prompt Synthesis](.github/agents/workflows/workflow-prompt-synthesis.md) | Refinar a solicitação e fundamentá-la no contexto. | Preparação de uma tarefa para outra sessão. |

O [índice canônico](.github/agents/workflows.md) inclui controles e fluxos auxiliares, como [UI Layout](.github/agents/workflows/workflow-ui-layout.md).

**Solicitações ilustrativas**

- “Investigue a falha após a atualização e reproduza o caso em um teste.” Espere causa raiz, escopo do patch e evidência de regressão.
- “Analise o impacto de alterar este contrato sem editar arquivos.” Espere dependências identificadas, referências e lacunas de evidência.
- “Planeje a migração deste módulo mantendo as regras de negócio.” Espere mapeamento entre origem e destino, estratégia de paridade e decisão humana antes da execução aplicável.

## Hosts e integrações

| Superfície | Evidência disponível | Limite de adoção |
|---|---|---|
| **Copilot IDE** · VS Code e IntelliJ | Instruções, agentes, prompts, adapters e configuração de MCP documentados. | Descoberta de ferramentas, hooks e gates dependem da IDE e do modo de execução. |
| **Headless SDK** | [Runner](tools/headless-governance-runner/README.md) com adaptador, roteamento, handoffs e testes. | Conferir configuração do SDK, pré-requisitos e cobertura de cada fluxo. |
| **Local Chat Gateway e Web** | [Gateway](deploy/local-chat-gateway/README.md), implementação de checkpoint e [interface Web](apps/web/). | A paridade com os workflows e as skills do Runner ainda não foi demonstrada integralmente. |

Use a [matriz de hosts e enforcement](docs/reference/hosts-e-enforcement.md) para decisões de adoção. A disponibilidade de um contrato no repositório não comprova sua execução na IDE ou serviço de destino.

## Governança, segurança e limites

O modelo interpreta a tarefa e propõe decisões ou alterações. As definições versionadas descrevem papéis e regras; os componentes executáveis verificam os contratos que estão integrados no host ou no CI.

- **Planos e escopo.** [Preflight](tools/plan_lineage_query/preflight.py) verifica o plano antes da execução. Revisão semântica, allowlist de escrita e aprovação humana têm papéis distintos; a força de cada controle depende de onde ele é aplicado.
- **Retorno e evidência.** O [contrato de handoff](docs/reference/contratos.md) associa o `receipt` e o `step_delta` à etapa. O Evidence Gate e a auditoria distinguem o comprovado da evidência insuficiente. Quando um gate aplicável falha, a pendência precisa ficar explícita para revisão ou retorno.
- **Permissões e segredos.** Use agentes em leitura para diagnóstico e mantenha credenciais na configuração local do host. Verifique as permissões efetivas das ferramentas e do checkout antes de conceder escrita. Consulte o [guia de segurança](docs/architecture/APPLICATION_SECURITY_GUIDE.md).
- **Cobertura.** O Governance Sync verifica a documentação no escopo do coletor. A classificação de vigência na recuperação de contexto precisa de comprovação por consumidor. Um relatório `PARTIAL` ou candidato `UNKNOWN` sinaliza cobertura ou evidência incompleta. O [ADR de MD Graph](docs/adr/0013-md-graph-grafo-markdown-governanca.md) descreve uma proposta.

Os gates verificáveis reduzem ambiguidades de execução. As decisões do modelo continuam sujeitas a revisão, e os [limites por host](docs/reference/hosts-e-enforcement.md) fazem parte da adoção.

## Testes e qualidade

As suítes cobrem governança, contratos, workflows, roteamento e runtime; os evals inspecionam comportamento em cenários definidos. O [guia de testes](tests/README.md) lista pré-requisitos e suites. O [CI de qualidade](.github/workflows/routing-quality-gate.yml) documenta o que é executado. Para uma checagem documental em leitura:

```sh
python -m pip install -r tests/requirements.txt
python -m tools.governance_sync --check
python -m tools.governance_sync --dry-run
python -m tools.governance_sync --report
```

## Documentação

A estrutura física fica no [Repo Map](docs/repo-map.md). Em alto nível, `.github/` reúne configuração e contratos de agentes; `apps/` e `deploy/` contêm a interface e o Gateway; `tools/` reúne ferramentas e o Runner; `docs/`, `tests/` e `templates/` concentram documentação, verificação e modelos.

| Quero… | Onde começar |
|---|---|
| Encontrar guias, tutoriais e referências | [Portal da documentação](docs/README.md) |
| Entender o desenho e suas decisões | [Arquitetura](docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md) · [ADRs](docs/adr/README.md) |
| Configurar contexto e ferramentas | [Adapters](.github/instructions/README.md) · [Context Mode](docs/agent-context/context-mode.md) |
| Consultar capacidades e execução | [Agentes](.github/agents/README.md) · [Skills](.github/skills/README.md) · [Workflows](.github/agents/workflows.md) |
| Investigar um controle ou limite | [Contratos](docs/reference/contratos.md) · [Governance Kernel](docs/guides/governance-kernel.md) · [Hosts](docs/reference/hosts-e-enforcement.md) |

## Contribuição e licença

Siga o [guia de contribuição](CONTRIBUTING.md) para propor mudanças e rodar as verificações pertinentes. Abra uma [issue](https://github.com/jezreel8858/deep-agents-copilot/issues) com contexto, reprodução e evidência quando aplicável. O histórico de mudanças está no [changelog](CHANGELOG.md). O projeto usa a [licença MIT](LICENSE).

<!-- R-064/R-065: Cadeia pós-plano unificada: *-arch-advisor / planejador retorna motivo: "plano_materializacao_pendente" -> @docs-engineer (materializador único docs/plans/<tipo>/ DRAFT) -> @plan-critic (R-065) -> Gate HITL -> executor (Q&A consultivo isento). -->
