# Evidências estruturais no pipeline

O CodeGraph Engine consulta as gerações publicadas pelo bootstrap. O workflow usa o resultado para decidir se pode avançar. RCA, decisão arquitetural, revisão de segurança e aprovação humana continuam nas etapas correspondentes.

## Seleção e contingência

O compilador em Python mantém os dez templates existentes como fonte das etapas. A avaliação recebe o perfil de risco e o campo `structural`; o router declara apenas fatos conhecidos do pedido. O orquestrador transporta `graph_requirement` no despacho, respeita a ordem retornada e mantém referências de evidência no contexto do trace. O recibo rejeita etapa sem a evidência exigida ou sem um pré-requisito estrutural. No headless, `GraphDispatch` vincula o pipeline compilado à sessão e `GraphCompletion` avança os mesmos recibos em ordem, preservando o mapa canônico de fases.

| Workflow | Grounding | Validação estrutural |
| --- | --- | --- |
| Bug Fix | Símbolo conhecido antes do debugger. Alvos desconhecidos, ambiente e intermitência preservam debugger-first. | Delta antes da revisão de mudanças estruturais. |
| Feature Development | Antes do blueprint em trabalho de código. | Delta antes da revisão estrutural. |
| Technical Analysis | Antes do parecer sobre estrutura. Análise conceitual dispensa grounding. | Conforme escopo da consulta. |
| Refactoring | Blast radius antes do plano. | Delta antes da revisão. |
| Governance Maintenance | Grounding para código executável. | Delta estrutural antes do quality gate. |
| Dependency Vulnerability | Triagem de vulnerabilidade primeiro. | Delta pós-upgrade antes da revisão. |
| Framework Migration | Inventário antes do blueprint. | Comparação com a geração anterior antes de validar regras e runtime. |
| Release Readiness | Baseline e candidato para escopo estrutural. | Delta antes dos pareceres de release. |
| Prompt Synthesis | Grounding para prompts dependentes de código. | Evidência segue na síntese. |
| UI Layout | Grounding para alterações estruturais compartilhadas. | Delta antes da revisão. VFL permanece no fluxo. |

A falta de alvo no Bug Fix impede o grounding antecipado. Consultas locais de perfil FAST podem ser opcionais. Uma dispensa precisa trazer `graph_skip_reason` permitido pelo recibo, e apenas etapas opcionais aceitam dispensa. Para workflows que ainda usam despacho legado, a avaliação sem `structural` preserva o pipeline anterior. Os clientes atualizados devem enviar o campo em cada assessment de workflow.

## Coleta e consentimento

```sh
python -m tools.bootstrap.graph_evidence collect --project api --allow-root "/repos" --mode context_grounding --mode impact_analysis --symbol getOrder
python -m tools.bootstrap.graph_evidence collect --project api --allow-root "/repos" --mode structural_delta --baseline SHA_GIT_COMPLETO --allowed-file "src/**"
```

| Modo | Entrada adicional | Fatos e limites |
| --- | --- | --- |
| `context_grounding` | Símbolos | Ocorrências publicadas e chamadas relacionadas via `query`. |
| `impact_analysis` | Símbolos | Blast radius do `fn-impact` no limite de profundidade usado. |
| `call_chain` | Símbolos | Relacionamentos de chamadas retornados por `query`. |
| `dataflow` | Símbolos | Informações que `dataflow` consegue produzir para a geração. |
| `architecture_analysis` | Projeto | Resumo limitado da estrutura retornada por `map`. |
| `cross_repo` | Projeto e raízes autorizadas dos participantes | Integrações publicadas com revisão compatível, estado e aprovação separados. |
| `structural_delta` | SHA anterior e allowlist do plano | Comparação de dependências e símbolos conectados, ciclo introduzido e arquivo fora do plano. |
| `migration_validation` | SHA anterior e allowlist do plano | Mesmo delta estrutural da publicação, complementado pelos testes de paridade existentes. |
| `index_health` | Projeto | Publicação, saúde e contagens do índice existente. |

A consulta é de leitura. Use `step_delta.graph_evidence` para transportar um objeto no recibo quando couber. `--persist` é opt-in e exige consentimento R-009 anterior para o escopo. Com consentimento, prefira `step_delta.graph_evidence_ref` e reaproveite o mecanismo existente de overflow. A persistência no Context Mode também exige consentimento explícito. O cache só lê evidência compatível com identidade do projeto, commit, estado limpo dos arquivos indexáveis, geração, runtime, configuração, escopo e revisões federadas. O limite é 128 arquivos de evidência. A coleta continua em leitura quando o cache está cheio. Um SHA no recibo permite verificar integridade e vincular o snapshot. Ele não autentica o autor.

## Structural Impact Gate

O delta compara duas gerações já publicadas sem reconstruí-las. O recibo exige baseline, par de gerações atual, cobertura de ciclos e allowlist. Mudanças fora da allowlist, ciclos novos e remoção de um símbolo com consumidor ainda presente exigem replanejamento. A presença de um ciclo anterior por si só não bloqueia. Evidência indisponível, stale ou parcial resulta em bloqueio quando a etapa é obrigatória.

A comparação exige commit limpo e usa a geração anterior retida no índice. Antes de commit ou reconciliação, uma working tree com alterações indexáveis fica `stale`. Símbolos isolados, assinaturas completas, boundaries, candidatos a código morto e paridade comportamental exigem suas verificações próprias. O export do CodeGraph não oferece cobertura para provar esses fatos no delta atual. O gate nunca substitui testes, revisão independente ou aprovação humana.

## Baseline e validação

A referência inicial foi `develop` em `5722b89`. Cinco dos dez moldes já incluíam CodeGraph e onze testes de transição do headless passaram antes da implementação. As operações disponíveis foram inspecionadas no CodeGraph 3.17.0. O `branch-compare` fica fora do caminho de leitura porque cria worktrees e constrói índices. Consulte a saída de teste de `test_graph_first.py` para tempos da consulta nativa e do reúso local.

| Verificação | Resultado |
| --- | --- |
| Governança | 1.187 testes aprovados, 1 ignorado, 5 falhas esperadas. |
| Bootstrap, recibos e transições headless | 332 testes aprovados na bateria sem a fixture nativa adicional. |
| Evidência nativa | 15 testes aprovados na suíte Graph-First, com CodeGraph 3.17.0. A fixture detectou working tree stale, reuso, uma dependência alterada e um ciclo novo. |
| Escopo aprovado | Preflight e conferência do diff aprovados. |
| Paridade | MCP local e headless foram testados. Teste na IDE ativa pendente. |

Na amostra nativa que inclui a comparação de ciclos, produzir e guardar uma consulta levou 6.905 ms, e a leitura da evidência válida levou 410 ms. A reutilização dispensou a chamada ao motor. O teste ocorreu durante outras validações. São valores de uma execução, sem extrapolação para repos maiores. Tokens e latência na IDE não foram medidos.

O veredito é parcial para o escopo integral do pedido. Os dez moldes, o contrato, o gate e a revalidação foram implementados. Continua pendente a verificação na IDE ativa, a cobertura ampla de dataflow e todos os checks estruturais que não estão presentes no export consumido.
