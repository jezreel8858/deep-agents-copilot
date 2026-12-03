---
name: task-decomposition-patterns
description: "Define diretrizes e padrões para padrões consolidados de decomposição de tarefas complexas em subtasks — decomposição sequencial/hierárquica/paralela, granularidade ideal (2-3 níveis), rastreamento de dependências e validação antes de execução. Base para planejamento genérico de features (distinto de arch-advisor (modo refactoring_planning), que é específico para refatoração de código existente). Use quando atuar em decompor tarefa, quebrar em subtarefas, task decomposition. Não use para tarefas fora do escopo de task-decomposition-patterns ou implementação direta de código de negócio não relacionado."
tier: 2
category: process
triggers:
  - "decompor tarefa"
  - "quebrar em subtarefas"
  - "task decomposition"
  - "planejar feature"
  - "planejamento de implementação"
  - "granularidade de tarefa"
  - "dependência entre tarefas"
  - "plano de execução"
  - "gatilho de replanejamento"
  - "replanejamento tático"
  - "tier de reversibilidade do plano"
  - "grounding factual do plano"
tools: []
---

# Task Decomposition Patterns

> Base de conhecimento para agents que decompõem requisitos/features complexas em subtasks executáveis — distinto de `arch-advisor` (modo `refactoring_planning`) (específico para refatoração de código existente com foco em risco/rollback).

## Quando NÃO Usar

- Não usar para demandas fora do domínio de `task-decomposition-patterns` ou quando outra skill específica cobrir integralmente o escopo.

## Quando Usar

- Ao receber requisito de alto nível que precisa virar plano de execução.
- Ao decidir se uma feature deve ser dividida em múltiplas entregas paralelas ou sequenciais.
- Antes de delegar subtasks para agents especializados (coder, tester, docs writer).

## 1) Estratégias de Decomposição

| Estratégia | Quando Usar | Exemplo |
|---|---|---|
| **Sequencial** | Subtasks com dependência estrita (B precisa de A) | Migration → Service → Controller → Teste |
| **Hierárquica** | Tarefa complexa com múltiplos subníveis | Feature → Épico → Story → Task |
| **Paralela** | Subtasks genuinamente independentes | Frontend + Backend + Docs simultâneos |
| **Híbrida** | Combinação — grupos paralelos com barreira de sincronização | Implementação paralela → Convergência em Review |


> **Tracer Bullets (Vertical Slicing / Matt Pocock):**
> Em vez de decompor horizontalmente em camadas isoladas (construir todo o schema, depois toda a service, depois toda a controller, depois toda a UI — postergando a integração para o final), fatiar verticalmente de ponta a ponta. A primeira subtask implementa e testa um caminho feliz mínimo atravessando todas as camadas (UI → API → Banco) com um teste funcional executável. Valida contratos e arquitetura imediatamente, eliminando o risco de incompatibilidades tardias.

## 2) Granularidade Ideal

> Regra prática de mercado (2026): **2-3 níveis de decomposição** para a maioria das tarefas.

| Complexidade | Profundidade Recomendada |
|---|---|
| Tarefa simples | 1 nível (decomposição única) |
| Tarefa média | 2 níveis |
| Refactor complexo/feature grande | 3 níveis |

**Cuidado**: decomposição rasa demais deixa subtask complexa demais para um agent executar; decomposição profunda demais cria overhead de coordenação que supera o ganho.

## 3) Processo de Decomposição

```
1. Identificar objetivo de alto nível (o que o usuário quer)
2. Quebrar em subtasks atômicas (1 subtask = 1 responsabilidade clara)
3. Mapear dependências entre subtasks (o que bloqueia o quê)
4. Identificar subtasks paralelizáveis (sem dependência mútua)
5. Validar dependências antes de iniciar execução
6. Atribuir subtask a agent especializado por domínio
```


## 3.1) Padrão Tracer-Bullet + Blocking Edges + Expand-Migrate-Contract

> **Origem / Inspiração**: Metodologia de quebra de tarefas e tickets em fatias verticais inspirada em *The Pragmatic Programmer* e consolidada em `mattpocock/skills/to-tickets`.
> **Objetivo**: Garantir que as subtasks entreguem incrementos funcionais completos de ponta a ponta (*tracer-bullets*), mapeiem explicitamente suas dependências críticas (*blocking edges*) e estruturem refatorações amplas sem quebrar o build contínuo (*expand-migrate-contract*).

### Conceitos Centrais

1. **Tracer-Bullet (Vertical Slice)**: Uma fatia mínima, estreita mas COMPLETA, que atravessa todas as camadas do sistema (banco de dados/schema, regras de negócio/API, interface/consumidor e testes automatizados). Diferente de uma fatia horizontal (ex.: "criar todos os schemas hoje"), o tracer-bullet é executável, verificável e demonstrável de forma independente ao final da subtask.
2. **Blocking Edges (Arestas de Bloqueio)**: Declaração explícita no grafo de dependências de quais subtasks travam a execução de outras. Uma subtask com zero arestas de bloqueio está na "fronteira ativa" e pode ser executada imediatamente em paralelo.
3. **Expand-Migrate-Contract (Para Wide Refactors)**: Exceção deliberada ao fatiamento vertical. Aplica-se a mudanças mecânicas amplas (ex.: renomear campo central, alterar assinatura de método usado em 200 locais) cujo *blast radius* atinge o sistema todo. A estratégia desdobra-se em 3 fases estruturadas:

| Fase | Descrição | Quando Aplicar | Exemplo |
|---|---|---|---|
| **Expand** | Adiciona a nova estrutura, método ou campo ao lado do legado, sem remover o anterior. Zero quebras de consumidores. | Início de refatorações com alto blast radius; permite que o CI permaneça verde. | Criar novo método `findActiveUsers()` no repositório mantendo `getUsers(status=1)` funcionando. |
| **Migrate** | Migra os pontos de chamada em lotes atômicos e progressivos (por módulo, pasta ou serviço), cada lote como subtask isolada. | Após a conclusão do Expand, permitindo entregas parciais e reversíveis em PRs menores. | Atualizar primeiro os controladores de checkout para chamar o novo método, depois os de relatórios. |
| **Contract** | Remove a estrutura legada depreciada e limpa referências antigas após garantir que 100% dos consumidores migraram. | Última fase, bloqueada por todas as subtasks de Migrate concluídas com sucesso. | Deletar `getUsers(status=1)` e remover a coluna legada do banco de dados via migration final. |

### Regras para Criação de Subtasks Tracer-Bullet

- **Autossuficiência**: Cada subtask tracer-bullet deve caber confortavelmente em uma janela de contexto limpa e ter critérios de aceite executáveis (`[ ] Critério 1`).
- **Respeito à Fronteira**: Sempre priorizar o avanço das tarefas da fronteira ativa (aquelas com todas as arestas bloqueantes já resolvidas).
- **Sem Snippets Instáveis**: Evitar colar blocos grandes de código efêmero nas descrições de subtasks; focar no comportamento observável e decisões de design consolidadas.

## 3.2) Taxonomia de Gatilhos de Replanejamento (`replan_node`) e Replanejamento Tático Leve

Durante a execução de um plano já aprovado, o agente executor DEVE monitorar continuamente por sinais que invalidem premissas do plano original. Ao detectar qualquer gatilho abaixo, aplicar o **Protocolo de Replanejamento Tático Leve**: um nó localizado de recálculo de subtasks (`replan_node`) que ajusta apenas o trecho afetado do grafo de tarefas — **nunca** abortar ou reiniciar o workflow completo.

| Gatilho | Sintoma Observável | Ação do `replan_node` |
|---|---|---|
| **Contradição de Premissa** | Fato assumido no plano (API, schema, contrato) diverge do estado real do código | Recalcular apenas as subtasks dependentes da premissa invalidada |
| **Obsolescência** | Plano foi aprovado há mais de 1 sessão/ciclo e o código-base mudou de forma não prevista no blast radius original | Revalidar blast radius via `@codegraph-engine` antes de retomar a fronteira ativa |
| **Deriva de Escopo** | Subtask em execução exige arquivo/módulo fora da allowlist original sem decisão prévia | Isolar o desvio, registrar justificativa e, se o escopo crescer, re-submeter apenas o incremento via `ask_questions` |
| **Novo Caminho Crítico** | Dependência bloqueante não mapeada surge no meio da execução (nova aresta no grafo) | Reordenar a fronteira ativa priorizando o novo bloqueador, sem descartar subtasks já convergidas |

**Regras do Protocolo**:
- O `replan_node` opera com escopo mínimo: afeta somente as subtasks a jusante do gatilho detectado (nunca reabre subtasks já concluídas e validadas).
- Replanejamento tático é um **evento documentado**, não silencioso: registrar o gatilho, a subtask afetada e o ajuste aplicado no plano de implementação em execução.
- Replanejamento tático leve **não substitui** um novo Plano de Planejamento (R-064) quando a Deriva de Escopo ultrapassa o blast radius aprovado — nesse caso, escalar para `plan-conformance-patterns` (Nível 1/2) e `ask_questions`.

## 3.3) Grounding Factual via Knowledge Graph de Código (Anti-Alucinação de Planejamento)

Toda subtask gerada que referencie símbolos, dependências ou contratos de código existente DEVE ser fundamentada (*grounded*) em uma fonte factual verificável antes de ser incluída no plano — nunca inferida apenas pelo nome do arquivo ou por convenção assumida.

- **Fonte primária de verdade**: o grafo de conhecimento de código (`codegraph`/KG) exposto por `@codegraph-engine` (operações `diff-impact`/`fn-impact`/`symbol-lookup`). Toda alegação sobre dependência, fan-in/fan-out ou contrato de API referenciada em uma subtask deve ser verificável por essa fonte.
- **Proibido**: declarar dependência, assinatura de método ou efeito colateral de código existente sem consulta prévia ao KG — tratar como lacuna explícita (`.github/skills/documentation-writing-patterns/SKILL.md` § 5) quando a verificação não for possível.
- **Consolidação em lote**: toda consulta de grounding ao KG necessária para decompor um plano deve ser batelada em uma única chamada consolidada (`run_subagent` para `@codegraph-engine` ou `ctx_batch`), nunca em consultas unitárias sequenciais por subtask (R-046/R-060).

## 4) Validação de Dependências (Antes de Executar)

- [ ] Toda subtask tem entrada e saída claramente definidas.
- [ ] Dependências circulares foram descartadas (A depende de B que depende de A = erro de decomposição).
- [ ] Subtasks paralelas realmente não compartilham estado mutável.
- [ ] Critério de conclusão objetivo por subtask (não apenas "feito").

## 5) Template de Plano de Decomposição

```markdown
## Objetivo
<descrição do requisito de alto nível>

## Subtasks

### [P] Paralelo / [S] Sequencial — Subtask 1: <nome>
- Responsável: <agent/stack>
- Entrada: <o que precisa>
- Saída: <critério de conclusão>
- Depende de: <nenhuma | subtask X>

### [P] Paralelo / [S] Sequencial — Subtask 2: <nome>
- ...

## Convergência
- <ponto onde subtasks paralelas se juntam, se houver>

## Critério de Pronto (Definition of Done)
- <lista objetiva>
```

## 5.1) Contrato de Plano R-064 — `feature` e `architecture`

- **`plan_type: feature`** → `docs/plans/feature/` (decomposição de feature por `@arch-advisor` (modo `feature_planning`)).
- **`plan_type: architecture`** → `docs/plans/architecture/` (blueprint macro de `@arch-advisor` (modo `solution`) e `<stack>-arch-advisor`).
- Frontmatter YAML comum R-064 obrigatório (`status`, `approved`, `author`, `plan_type`, `created_at`, `related-planning-doc`, `allowed_files`).
- Planejador/advisor **100% Read-Only**: emite o plano no template; `@docs-engineer` materializa o `.md` no step de persistência.
- Template completo: `references/plan-template-feature.md`.

## 6) Anti-Padrões

- ❌ Decompor além de 3 níveis sem necessidade real (overhead de coordenação).
- ❌ Marcar subtasks como paralelas quando compartilham arquivo/estado mutável.
- ❌ Omitir critério de conclusão objetivo por subtask.
- ❌ Confundir decomposição de feature nova (este skill) com planejamento de refactor de código existente (`arch-advisor` (modo `refactoring_planning`), que tem foco em risco/rollback).
- ❌ Gerar plano sem validar dependências circulares.

## 7) Reversibility Tiers (T1/T2/T3) e Matriz de Rollback

Toda subtask e todo plano de decomposição DEVE classificar seu nível de reversibilidade antes da execução, para calibrar o rigor de confirmação exigido e o mecanismo de rollback aplicável. Esta é a taxonomia canônica reutilizada por `plan-conformance-patterns` e `refactoring-planning-patterns` (evitar redefinição divergente — R-055).

| Tier | Definição | Exemplos | Confirmação Exigida | Rollback |
|---|---|---|---|---|
| **T1 — In-Memory/Scratchpad** | Estado efêmero, não persistido fora da sessão/sandbox | Rascunho de plano, variável de contexto, arquivo temporário em sandbox `ctx_execute` | Nenhuma (reversível por descarte) | Descartar o estado em memória |
| **T2 — Local Git-Reversível** | Mutação de arquivo versionado no workspace local | `insert_edit_into_file`, `create_file`, commit local não publicado | Padrão (checklist de saída da subtask) | `git revert`/`git reset` local |
| **T3 — Mutação Externa/Banco/Deploy** | Efeito que atravessa a fronteira do workspace local (banco de dados, deploy, API externa, infraestrutura) | Migration de schema, deploy em ambiente compartilhado, chamada a serviço externo com efeito colateral | **Estrita** — confirmação humana explícita via `ask_questions` antes de executar | Estratégia de rollback dedicada por camada (ver matriz multicamada em `refactoring-planning-patterns/SKILL.md` §5) — nunca assumir `git revert` como suficiente |

**Regra de Anotação**: todo Plano de Implementação Técnica (R-064) DEVE declarar o metadado `[Reversibilidade: T1|T2|T3]` por subtask ou, no mínimo, o tier mais alto presente no documento (ver `documentation-writing-patterns/SKILL.md` § 2.1).

## Checklist de Saída

- [ ] Objetivo de alto nível declarado.
- [ ] Subtasks atômicas com entrada/saída claras.
- [ ] Dependências mapeadas e validadas (sem circularidade).
- [ ] Marcação `[P]`/`[S]` por subtask (paralelo/sequencial, conforme R-018).
- [ ] Critério de pronto objetivo por subtask e para o todo.
- [ ] Gatilhos de replanejamento monitorados durante a execução; Replanejamento Tático Leve (`replan_node`) aplicado sem abortar o workflow completo, quando detectado.
- [ ] Toda subtask com referência a código existente fundamentada via grafo de conhecimento de código (`@codegraph-engine`), sem inferência não verificada.
- [ ] Tier de reversibilidade (T1/T2/T3) classificado por subtask ou para o plano como um todo.

## Referências

- Padrões Planner-Worker e decomposição hierárquica (AgentOrchestra, 2026).
- Cockburn — níveis "sea/sub-functional" de decomposição de user stories.
- Prática de mercado: granularidade 2-3 níveis como regra geral para custo-benefício de coordenação.
- `references/plan-template-feature.md` — template de plano `feature`/`architecture` (R-064).

## Procedimentos sob demanda

- [Spikes e prototipos](references/spikes-e-prototipos.md) — Preservar critério de descarte e promoção mediante plano formal.

## Modos do arch-advisor

No modo `solution`, todo blueprint de feature separa o trabalho em `[BACKEND_TASKS]` e `[FRONTEND_TASKS]` (Context Firewall), cada tarefa com o especialista da stack; rota nova de frontend inclui tarefa de integração ao menu ou sidenav. Não gere código de domínio nem stubs.

- [modo-solution.md](references/modo-solution.md) — Contrato detalhado do modo `solution` do arch-advisor: estados de workflow, blueprint e matriz De-Para.
- [modo-feature-planning.md](references/modo-feature-planning.md) — Contrato detalhado do modo `feature_planning` do arch-advisor: micro-tarefas atômicas, DAG, checklist defensivo e formato de saída.
