---
name: documentation-writing-patterns
description: "Define diretrizes e padrões para diretrizes agnósticas de domínio para estruturar e escrever documentação técnica em Markdown com qualidade de mercado (Diátaxis, ADR/MADR, README, front-matter, formatação chunking-friendly para consumo por IA). Use quando atuar em escrever documentação, criar documentação técnica, estruturar README. Não use para tarefas fora do escopo de documentation-writing-patterns ou implementação direta de código de negócio não relacionado."
tier: 2
category: documentation
triggers:
  - "escrever documentação"
  - "criar documentação técnica"
  - "estruturar README"
  - "criar ADR"
  - "documentar decisão técnica"
  - "gerar arquivo .md de documentação"
tools: []
---

# Documentation Writing Patterns

> Base de conhecimento agnóstica de assunto para qualquer agent cujo trabalho seja **produzir documentação técnica em Markdown** — independente do domínio (código, processo, arquitetura, API, decisão, incidente).

## Quando NÃO Usar

- Não usar para demandas fora do domínio de `documentation-writing-patterns` ou quando outra skill específica cobrir integralmente o escopo.

## Diretrizes e Padrões Canônicos

- Seguir estritamente as regras, invariantes e fluxos descritos nas seções abaixo.

## Quando Usar

- Antes de gerar qualquer arquivo `.md` novo de documentação técnica.
- Antes de decidir a estrutura de um README, ADR, runbook, postmortem, RFC ou PRD.
- Ao revisar documentação existente que não segue padrão de mercado.
- Ao avaliar se um documento será bem "chunkado" por pipelines de RAG/indexação de IA.

## 1) Framework de Categorização (Diátaxis)

Todo documento pertence a **exatamente um** dos 4 quadrantes — nunca misturar no mesmo arquivo:

| Tipo | Objetivo | Público | Regra |
|---|---|---|---|
| **Tutorial** | Aprendizado guiado, passo a passo | Iniciante no assunto | Foco em ação + aquisição de conhecimento |
| **How-to** | Resolver um objetivo específico | Já conhece o básico | Foco em ação + aplicação |
| **Reference** | Descrição técnica precisa | Consulta rápida | Foco em cognição + aplicação (sem narrativa) |
| **Explanation** | Contexto e racional de decisões | Entendimento profundo | Foco em cognição + aquisição |

## 2) Estrutura Mínima por Tipo de Artefato

| Artefato | Estrutura mínima obrigatória |
|---|---|
| **README** | Title → Description → Install → Usage (com exemplo) → API (se lib) → Contributing → Tests → License (padrão `standard-readme`) |
| **ADR (MADR)** | Front-matter (`status`, `date`, `decision-makers`) → Contexto/Problema → Opções consideradas → Decisão → Consequências |
| **Runbook** | Sintoma → Pré-requisitos → Passos numerados → Verificação → Rollback |
| **Postmortem** | Resumo do incidente → Timeline → Causa raiz → Impacto → Ações corretivas (owner + prazo) |
| **RFC** | Motivação → Especificação/Design → Alternativas rejeitadas → Impacto/Riscos |
| **PRD** | Problema → Objetivo/Métrica de sucesso → Escopo (in/out) → Requisitos → Riscos |

## 2.1) Documentos de Planejamento de Workflow (Plan/Blueprint/Spec/Implementation Plan)

Documentos produzidos pelos agentes de planejamento (`arch-advisor` (modo `solution`), `arch-advisor` (modo `refactoring_planning`), `arch-advisor` (modo `requirements`), `arch-advisor` (modo `feature_planning`), `docs-engineer` (modo `business_rules`), `<stack>-arch-advisor`) pertencem a **uma de duas categorias**, análogas ao fluxo `spec.md → plan.md → tasks.md` do GitHub Spec Kit. Nunca misturar as duas no mesmo arquivo.

### Categoria A — Documento de PLANEJAMENTO (prosa/escopo/decisão)

Exemplos: Blueprint, Plano de Planejamento, Requisitos (`arch-advisor` (modo `requirements`)), extração de regras de negócio. Foco em **decidir**, não em executar. **Sem checklist obrigatório.**

Front-matter YAML canônico:

```yaml
---
status: DRAFT | APPROVED
approved: false | true
author: "@<nome-do-agent-planejador>"
plan_type: "feature | refactor | architecture | implementation | test-strategy | bug-triage | requirements | governance"
created_at: "AAAA-MM-DD"
related-planning-doc: "docs/plans/<tipo>/<arquivo>.md | N/A"
allowed_files:
  - "caminho/ou/glob/**"
---
```

**Árvore unificada R-064**: planos residem em `docs/plans/<tipo>/` — `feature/`, `refactor/`, `architecture/`, `implementation/`, `test-strategy/`, `bug-triage/`, `requirements/`, `governance/` (`plan_type` = nome da subpasta). Agents planejadores permanecem **100% Read-Only** e emitem o plano estruturado; a **persistência física `.md`** é de `@docs-engineer` (ou `@governance-maintainer` para `governance`).

Estrutura mínima obrigatória: Front-matter → Contexto/Problema → Opções consideradas → Decisão → **Alternativas Rejeitadas (obrigatória)** → **🛡️ Modelagem de Ameaças & Requisitos de Segurança (Shift-Left) (obrigatória)** → Consequências/Riscos → DoD (1 critério único de "pronto" a nível de documento).

### Categoria B — Documento de IMPLEMENTAÇÃO (micro-tarefas atômicas executáveis — R-068)

Exemplos: Plano de Implementação (`<stack>-arch-advisor`), Plano de Refatoração (`arch-advisor` (modo `refactoring_planning`)), Subtasks (`arch-advisor` (modo `feature_planning`)). Foco em **executar** uma decisão já aprovada em **micro-tarefas atômicas de 2–5 minutos** (1 subagent limpo por micro-tarefa). **Checklist GFM obrigatório.**

Front-matter YAML canônico (superset da Categoria A):

```yaml
---
status: draft # draft | approved | superseded
date: YYYY-MM-DD
autor: <nome-do-agent-gerador>
workflow: <workflow-canonico-1-a-9>
related-planning-doc: <path-do-doc-de-planejamento-aprovado> # obrigatório, R-064
progress: 0 # percentual opcional, calculável a partir do checklist
reversibility: T1 | T2 | T3 # obrigatório, R-064 — tier predominante do documento, ver task-decomposition-patterns/SKILL.md §7
---
```

Checklist GFM obrigatório (formato único, GFM puro `[ ]`/`[x]` com micro-tarefas atômicas `T-01..T-NN` — substitui convenções customizadas como `[ ] Nó N` ou `[S]`/`[P]`):

```markdown
Progresso: 1/3 tarefas concluídas

- [x] `T-01` — <descrição atômica de 2–5 min> `{paralelizavel: false, responsavel: "<stack>-developer"}`
  - `target_files`: `["<caminho-1>"]`
  - `verification_command`: `<comando exato não-interativo>`
  - DoD: `<critério verificável da micro-tarefa>`
- [ ] `T-02` — <próxima micro-tarefa atômica de 2–5 min> `{paralelizavel: true, responsavel: "<stack>-developer"}`
  - `target_files`: `["<caminho-2>"]`
  - `verification_command`: `<comando exato não-interativo>`
  - DoD: `<critério verificável da micro-tarefa>`
```

Regras do checklist:
- Cada item é uma **micro-tarefa atômica de 2–5 minutos** (uma única unidade de trabalho executável por 1 subagent com contexto limpo, `R-068`) e carrega metadado inline `{paralelizavel: bool, responsavel: "<agent>"}`, além de `target_files` (subconjunto estrito de `allowed_files`) e `verification_command` (comando exato não-interativo).
- GFM define nativamente só 2 estados (`[ ]`/`[x]`); estados extras (in-progress/blocked) **não são padrão** — não inventar novas notações de caixa.
- Seção de progresso agregado ("Progresso: N/M tarefas concluídas") no topo do documento, antes do primeiro item.
- **Alternativas Rejeitadas não é obrigatória** (documento é prescritivo, não decisório) — referenciar o doc de planejamento aprovado via `related-planning-doc` para o racional da decisão.
- **Checklist Defensivo Pré-Code-Review é obrigatório** no encerramento do documento para garantir validações de segurança (sanitização de inputs, ausência de secrets/tokens hardcoded, tratamento seguro de erros e conformidade de autorização) antes da submissão a code-review.
- **`reversibility` é obrigatório** (R-064): declarar o tier T1/T2/T3 predominante do documento conforme `task-decomposition-patterns/SKILL.md` §7; mutações T3 exigem confirmação humana explícita e estratégia de rollback dedicada antes da execução.

### DoD vs Acceptance Criteria (não fundir)

| Conceito | Nível | Cardinalidade | Onde aparece |
|---|---|---|---|
| **DoD** (Definition of Done) | Documento | 1 único critério geral de "pronto" | Fim do doc de PLANEJAMENTO |
| **Acceptance Criteria** | Item de checklist | Opcional, por item ambíguo | Sub-bullet dentro do item de IMPLEMENTAÇÃO |

### Exemplo mínimo — doc de PLANEJAMENTO (<15 linhas)

```markdown
---
status: approved
date: 2026-01-10
autor: arch-advisor (modo solution)
workflow: 3-arquitetura
related-plan: docs/plans/refactor-auth-module-plan.md
---

# Blueprint: Migração do módulo de autenticação

## Contexto
...
## Decisão
...
## Alternativas Rejeitadas
- Opção X: rejeitada por Y.
## DoD
Módulo aprovado por @arch-advisor (modo solution) e plano de implementação vinculado existe.
```

### Exemplo mínimo — doc de IMPLEMENTAÇÃO (<20 linhas)

```markdown
---
status: draft
date: 2026-01-11
autor: arch-advisor (modo refactoring_planning)
workflow: 3-arquitetura
related-planning-doc: docs/plans/refactor-auth-module-blueprint.md
progress: 0
reversibility: T2
---

# Plano de Refatoração: Módulo de autenticação

Progresso: 0/2 tarefas concluídas

- [ ] `T-01` — Extrair `AuthService` para interface `{paralelizavel: false, responsavel: "spring-boot-developer"}`
  - `target_files`: `["src/main/java/com/projeto/auth/AuthService.java"]`
  - `verification_command`: `mvn test-compile`
- [ ] `T-02` — Atualizar testes unitários de autenticação `{paralelizavel: true, responsavel: "spring-boot-test-engineer"}`
  - `target_files`: `["src/test/java/com/projeto/auth/AuthServiceTest.java"]`
  - `verification_command`: `mvn test -Dtest=AuthServiceTest`

## 🔒 Checklist Defensivo Pré-Code-Review
- [ ] Sanitização e validação de inputs em todas as fronteiras de entrada
- [ ] Zero secrets, credenciais ou tokens em hardcode e logging seguro sem PII
- [ ] Controle de acesso e autorização preservados ou reforçados
- [ ] Testes defensivos de regressão e segurança 100% verdes
```

## 3) Convenções de Formatação Obrigatórias

- Headings hierárquicos sequenciais (`#` → `##` → `###`), **nunca pular nível** — essencial para chunking/RAG (splitters de LLM dividem exatamente nesses limites).
- Tabelas para dados comparativos/estruturados; bullets para listas curtas; parágrafos curtos (1 ideia por bloco, evitar paredes de texto).
- Code fences sempre com linguagem declarada (` ```ts `, ` ```bash `).
- Front-matter YAML com metadados (`status`, `date`, `autor`) quando o doc tiver ciclo de vida.
- Links relativos entre docs do mesmo repositório (portabilidade).
- Mermaid para diagramas de fluxo/arquitetura quando aplicável — ver [`../mermaid-diagrams/SKILL.md`](../mermaid-diagrams/SKILL.md).

## 4) Nomenclatura de Arquivo

- `kebab-case` obrigatório — sem espaços, acentos ou versão no nome (evitar `-v2`).
- Sufixo por tipo quando aplicável: `README.md`, `RUNBOOK.md`, `POSTMORTEM-YYYY-MM-DD.md`, `NNNN-titulo.md` (ADR).

## 5) Anti-Alucinação / Veracidade Técnica

- Nunca documentar comportamento sem verificar contra o código/fonte real.
- Declarar explicitamente lacunas quando não houver evidência suficiente — **nunca inferir**.
- Geração incremental: não reescrever o documento inteiro quando a mudança é pontual.
- Preferir fatos rastreáveis (paths, símbolos, comandos) a resumos genéricos.

## Como Usar

1. Identificar o tipo de documento (Diátaxis) antes de escrever qualquer linha.
2. Selecionar a estrutura mínima do artefato (tabela da seção 2).
3. Redigir seguindo as convenções de formatação (seção 3) e nomenatura (seção 4).
4. Verificar cada afirmação técnica contra o código/fonte real antes de publicar.
5. Rodar o checklist abaixo antes de entregar.

## Checklist

- [ ] Tipo de documento identificado (tutorial/how-to/reference/explanation) e não misturado.
- [ ] Estrutura mínima do tipo de artefato aplicada.
- [ ] Headings hierárquicos sem pular nível.
- [ ] Nome de arquivo em kebab-case.
- [ ] Conteúdo técnico verificado contra código/fonte real (sem alucinação).
- [ ] Lacunas declaradas explicitamente quando existirem.
- [ ] Saída é SOMENTE arquivo(s) `.md` (nunca outro formato).

## Referências

- Diátaxis Framework — https://diataxis.fr
- Google Developer Documentation Style Guide — https://developers.google.com/style
- MADR (Markdown ADR) — https://adr.github.io/madr
- standard-readme spec — https://github.com/richardlitt/standard-readme
- llms.txt proposal — https://llmstxt.org
- Anthropic, "Writing effective tools for AI agents" — https://www.anthropic.com/engineering/writing-tools-for-agents