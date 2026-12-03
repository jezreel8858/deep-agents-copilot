# Relatório de implementação do Ecosystem Bootstrap Engine

Base de referência: `develop` em `cfdea44`. A implementação está no worktree isolado `ecosystem-bootstrap`. O usuário aprovou neste chat a preparação e a verificação direta do plano, seguidas de aprovação humana explícita das seis ondas. A implementação usou repositórios sintéticos e ferramentas já instaladas.

## 1. Resumo executivo

**Parcialmente implementado.** Um comando centraliza preflight, binding, reconciliação, grafos e consultas federadas. O ciclo sintético completo foi executado com CodeGraph 3.17.0. A prontidão da IDE ativa, o provisionamento integral dos MCPs e a indexação automática no Context Mode continuam pendentes.

## 2. Problemas confirmados

- IntelliJ IDEA e Cline desativavam a verificação de certificados TLS nas configurações MCP. Os bypasses foram removidos e os pacotes selecionados receberam versões explícitas.
- O correlacionador anterior cruzava a rota normalizada sem o método HTTP, escolhia o primeiro projeto para um contrato sem dono e usava prefixos genéricos como evidência de compatibilidade.
- O Receipt usava um parser YAML parcial. O leitor compartilhado agora valida campos, conflitos entre aliases e IDs duplicados. O Gateway preserva a tolerância a entradas incompletas individuais.
- Os três prompts principais somavam 880 linhas, com preparação e validação distribuídas nas instruções.

## 3. Arquitetura anterior

Os prompts instruíam o modelo a preparar o ambiente e orquestrar o binding. O Gateway e o visualizador consumiam artefatos e catálogos próprios. O refresh do Gateway já mantinha gerações e publicações identificadas pelo commit. O Receipt já servia as ferramentas de governança.

## 4. Arquitetura implementada

A CLI Node.js chama um núcleo Python, escolhido para reaproveitar o refresh, o parser e o validador existentes. O núcleo verifica governança, consulta MCPs locais, restringe o acesso às raízes aprovadas e atualiza um estado versionado local. Cada publicação vincula projetos, commits, bases de grafos e catálogo de integração.

## 5. Estrutura efetiva

| Caminho | Responsabilidade |
| --- | --- |
| `tools/bootstrap/cli.js`, `__main__.py` | Entrada e orquestração |
| `tools/bootstrap/{storage,projects,integrations,mcp,provision}.py` | Publicação, lifecycle de grafos, reconciliação e sondas |
| `.github/schemas/{bootstrap-result,projects-local,integration-catalog}.schema.json` | Contratos versionados |
| `deploy/local-chat-gateway/src/local_chat_gateway/project_overlay.py` | Leitor compartilhado com Gateway, Receipt e bootstrap |
| `tests/bootstrap/test_ecosystem.py` | Fixtures Git e regressões de estado e descoberta |
| `.context/bootstrap/state.json`, `graphs/` | Artefatos locais de runtime, ignorados pelo Git |

## 6. Componentes reutilizados

`runtime_readiness`, `receipt_mcp.js`, templates CodeGraph, o lifecycle de `knowledge_refresh`, os parsers do visualizador e o `@optave/codegraph` existente. O materializador de adapters continua disponível para sua operação dedicada.

## 7. Consolidação

O Receipt abandonou o parser YAML baseado em linhas. Os prompts retiraram a orquestração mecânica. O visualizador usa a publicação canônica no fluxo padrão e mantém as entradas explicitamente legadas. O refresh continua servindo o Gateway.

## 8. Fluxo dos prompts

- `/init-context` carrega a governança e usa `reconcile`, `status`, `dry-run`, `full` ou `repair`.
- `/add-project-context` propõe o binding, recebe aprovação e aplica o token vinculado ao overlay antes de publicar o projeto.
- `/connect-integration-graphs` reconcilia e consulta relações por revisão. Uma aprovação é individual e depende de uma relação confirmada.
- `/del-project-context` usa proposta e confirmação, atualiza o registro e invalida relações retiradas.

## 9. Configuração e validação dos MCPs

O Receipt respondeu a inicialização, listagem e chamada funcional. CodeGraph e Context Mode completaram inicialização e listagem de ferramentas em processo local durante `full`. Os estados na IDE ficaram `NOT_VERIFIED`. Tavily sinalizou `AUTH_REQUIRED`; Playwright, Figma e Atlassian foram inspecionados pela configuração. O modo setup-mcp exige aprovação do escopo, instala em prefixo local e prepara um perfil isolado. Esse caminho foi validado com npm simulado. Os perfis compartilhados fixam as versões de Tavily e Context Mode e, onde presente, de Atlassian. [Tavily no npm](https://www.npmjs.com/package/tavily-mcp?activeTab=versions) · [Atlassian no PyPI](https://pypi.org/project/mcp-atlassian/0.24.8/).

## 10. Lifecycle CodeGraph

O bootstrap resolve o commit, materializa somente os arquivos selecionados em snapshot e aplica filtros e aliases. Usa a geração transacional do Gateway, DB por projeto e versão de runtime, e reconciliação incremental para commits descendentes. O warm start reaproveita uma geração existente quando a identidade, a revisão e o runtime permanecem válidos. Os grafos ficam sob a governança. As configurações persistentes dos repositórios externos ficam fora deste rollout.

## 11. Schema de projetos

`projetos[]` usa `id` único, caminho absoluto, nome e metadados opcionais. `origins` e `http_rewrites` descrevem destinos e reescritas explícitas. O leitor aceita `path`, `description` e `adapter` como aliases legados. A validação de acesso compara o caminho efetivo com as raízes autorizadas.

## 12. Schema de integrações

Cada relação HTTP inclui identidade, método, rota, projeto consumidor, projeto provedor, estado observado, estado de aprovação e duas evidências vinculadas ao commit. Relações estáticas de origem e rota verificáveis são confirmadas. Candidatos e ambiguidades ficam explícitos. Aprovação se vincula à identidade daquela evidência.

## 13. Visão federada

`query` valida os commits, filtra por projeto e pode consultar símbolos do grafo daquele projeto. O Codegraph Engine e o visualizador consomem a publicação. A correlação reutiliza observações por projeto e rescanneia o projeto alterado. Relações obsoletas saem da publicação corrente.

## 14. Testes

O cenário sintético usa três repositórios Git, o CodeGraph local e a renderização HTML. A matriz de testes também cobre rejeição de IDs duplicados, confidencialidade básica de snapshot, reparo de estado, ambiguidade, rewrite declarado e exclusão de rotas com método divergente. A bateria combinada retornou 1.295 aprovados, 1 ignorado, 5 falhas esperadas e 12 avisos. A execução isolada de tests/bootstrap aprovou 5 testes. A sincronização de governança e do protocolo retornou zero drift. A verificação de sintaxe JavaScript e git diff --check passaram. A suíte unitária completa do Gateway aprovou 402 testes na repetição. A primeira execução completa apresentou uma falha no teste de concorrência da publicação de grafos. O teste passou isoladamente e na repetição completa. A causa da intermitência permanece indeterminada.

## 15. Métricas

| Medida | Antes | Implementado |
| --- | ---: | ---: |
| Linhas dos três prompts principais | 880 | 156 (−82,3%) |
| Cold start vazio na fixture Windows | s/medição | 610 ms |
| Warm start com três projetos na fixture Windows | s/medição | 693 ms |
| Instalações em warm start na fixture | s/medição | 0 |
| Rebuilds em warm start na fixture | s/medição | 0 |
| Mudanças de arquivos em warm start na fixture | s/medição | 0 |
| Grafos refeitos após um commit na fixture | s/medição | 1 de 3 |
| Projetos reescaneados após um commit na fixture | s/medição | 1 de 3 |
| Falsos positivos para o método divergente na fixture | s/medição | 0 |

## 16. Demonstração de cold start

A fixture invoca `reconcile` em uma raiz nova de governança, recebe `COLD`, verifica o Receipt e publica o estado vazio. O relatório de prontidão diferencia processo local de cliente ativo.

## 17. Demonstração de warm start

A fixture volta a executar após três onboardings. O resultado indica `WARM`, três grafos disponíveis, zero rebuilds e zero mudanças de arquivos. Os tempos individuais refletem uma execução sintética em Windows, com a seleção de testes especificada e sem serviços externos.

## 18. Demonstração de onboarding

A fixture adiciona Angular, backend Spring Boot e serviço adicional. Cada proposta fica em leitura até a confirmação pelo token. A aplicação cria um grafo por projeto e preserva os checkouts sintéticos.

## 19. Demonstração cross-repo

A fixture confirma duas relações GET, descarta uma falsa PUT, registra aprovação explícita e renderiza as pontes no visualizador. Após um commit no serviço, a consulta invalida o catálogo anterior e o rebuild afeta um projeto. A remoção do backend elimina suas relações e seu registro federado.

## 20. Limitações e riscos residuais

| Escopo | Estado |
| --- | --- |
| Provisionamento npm e perfil isolado | Implementado e validado com npm simulado. Instalação real e carregamento na IDE pendentes. |
| Provisionamento de ferramentas Python | Não implementado |
| Prontidão dentro dos clientes, Linux e macOS | Não validado nesta execução |
| Bindings, ciclo de grafos com snapshots e consultas | Implementado e validado no cenário sintético |
| Adapter automático, configuração externa persistente e cadastro nativo multi-repo na IDE | Parcial. Há templates, materializador dedicado e registro isolado para o perfil MCP gerado. |
| REST estático, rewrite configurado e evidências por revisão | Implementado e validado |
| Descoberta dinâmica, mensageria/RPC e classificação abrangente de breaking changes | Não implementado |
| Indexação automática pelo Context Mode e disparo por hooks e telemetria | Não implementado no bootstrap |
| Credenciais | Arquivos conhecidos e padrões comuns são filtrados. A heurística não garante detectar todos os segredos embutidos. |
| Limpeza de bases de projetos removidos | O registro publicado é atualizado. Os artefatos derivados locais permanecem disponíveis para recuperação. |

Consulte o [guia operacional](ecosystem-bootstrap.md) para comandos e detalhes do escopo.
