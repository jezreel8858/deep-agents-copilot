---
status: COMPLETED
approved: true
approved_by: "humano (usuário)"
approved_at: "2026-11-30"
author: "@agent-auditor"
plan_type: "governance"
created_at: "2026-11-30"
review_verdict: PASS_WITH_NITS
review_rounds: 2
reviewer: "@plan-critic"
review_tier1: PASS
session_id: "sess-governance-consolidacao-workflows-20261130"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-governance-consolidacao-workflows-20261130"
critic_rubric_gaps: ["T2-TRACE"]
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: "@agent-auditor"
related-planning-doc: "N/A"
parent_plan_ref: "N/A — plano raiz"
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: "2026-11-30"
intencao_plano: hibrido
allowed_files:
  - ".github/agents/routing-graph.yaml"
  - ".github/agents/workflows.md"
  - ".github/agents/workflows/workflow-bug-fix.md"
  - ".github/agents/workflows/workflow-dependency-vulnerability-remediation.md"
  - ".github/agents/workflows/workflow-feature-development.md"
  - ".github/agents/workflows/workflow-framework-migration.md"
  - ".github/agents/workflows/workflow-governance-maintenance.md"
  - ".github/agents/workflows/workflow-prompt-synthesis.md"
  - ".github/agents/workflows/workflow-refactoring.md"
  - ".github/agents/workflows/workflow-release-readiness.md"
  - ".github/agents/workflows/workflow-technical-analysis.md"
  - ".github/agents/workflows/workflow-ui-layout.md"
  - ".github/agents/workflows/invariantes-e-protocolos.md"
  - ".github/agents/agent-router.agent.md"
  - ".github/skills/governance-factory-patterns/references/workflow-invariants.md"
  - ".github/skills/governance-factory-patterns/SKILL.md"
  - ".github/skills/governance-audit-patterns/SKILL.md"
---

# Plano de governança para consolidar os workflows canônicos

## Destino e Papel Read-Only (R-064)

`@agent-auditor` estrutura o plano, `@docs-engineer` materializa o DRAFT e `@plan-critic` revisa antes do HITL. A autorização dos dois planos precede a execução. As mudanças declarativas ficam com `@governance-maintainer`. Python, schema de execução, testes e comandos pytest seguem a rota R-055 e o [plano filho de implementação](../implementation/20261130-030412-governance-maintenance-geracao-workflows-canonicos.md).

## Escopo da manutenção e baseline

O baseline de execução e rollback é `develop` / `origin/develop` em `07a47523dfaf786a6828ed8767d092a563ea4568`, após o merge do PR #70. O worktree isolado usa esse commit para as comparações pré e pós-mudança. Na inspeção inicial, `develop` apontava para `ac2ef32b1b418060738ee06ae5585d4cfcdf427a` e a árvore principal estava em `codex/consolidacao-review-agentes` com sete itens não rastreados. Na verificação após o merge, a árvore principal está em `develop` alinhada a `origin/develop` e os mesmos sete itens continuam não rastreados.

| Workflow | Estados numerados no YAML | Fast-Path divergente observado | Gates explícitos relevantes |
|---|---:|---|---|
| BUG-FIX | 6 | — | R-064 no 4 |
| REFACTORING | 6 | — | R-064 no 5 |
| TECHNICAL-ANALYSIS | 3 | — | Gates por estado |
| FEATURE-DEVELOPMENT | 9 | — | `human_explicit` no 3, R-064 no 7 |
| GOVERNANCE-MAINTENANCE | 5 | — | `human_explicit` no 3, R-064 no 4 |
| DEPENDENCY-VULNERABILITY-REMEDIATION | 6 | — | R-064 no 4 e no 5 |
| FRAMEWORK-MIGRATION | 6 | Índice ativo, grafo desativado | `human_explicit` no 2, R-064 no 4 |
| RELEASE-READINESS | 5 | — | `human_explicit` no 5 |
| PROMPT-SYNTHESIS | 5 | — | Gates por estado |
| UI-LAYOUT | Auxiliar documental | — | Checkpoints e gates descritos na página |

Há 51 estados declarados com gate, quatro valores `human_explicit`, 46 valores `none`, um gate de verificação dual de Framework Migration e sete valores `requires_plan: true`. O loader atual sinaliza `requer_aprovacao=True` em dois estados (Feature 3 e Migração 2). Governança 3 e Release 5 têm representações de checkpoint distintas. A paridade verifica separadamente o enforcement do loader, os checkpoints do Copilot e os tipos de gate descritos no grafo. A documentação tem 10 páginas de workflow, 10 Mermaid individuais, nove pipelines de protocolo e 45 entradas numeradas de prosa nas nove páginas principais mais a tabela auxiliar de quatro etapas. Inventariar três diagramas transversais antes de classificar o que expressa topologia reutilizável.

`python -m tools.governance_sync --check` no baseline `07a47523dfaf786a6828ed8767d092a563ea4568` retornou código 0 com 18 artefatos e 0 drifts reportados. A comparação do PR manteve as contagens de workflows, estados e gates acima. A checagem atual cobre contagens, sintaxe e presença de tokens Mermaid e, por isso, esse número coexiste com as divergências observadas abaixo. Resultados de pytest, headless e evals aguardam o gate e o baseline pela rota R-055.

### Contratos incorporados pelo PR #70

- Em Technical Analysis, a primeira etapa usa `code-review` para convenções documentadas. A aresta do router preserva `modo_revisao: somente_estilo`, o sinal R006 e a condição que separa solicitações de estilo de revisão geral, inclusive pedidos de revisão geral que mencionam estilo. O router mantém o payload `modo_revisao`, a modalidade `geral` para revisão geral e gates e a re-triagem de retomadas que ainda mencionam o ID aposentado.
- Em Release Readiness, o estado 3 mantém `verificacoes` de segredos, CVEs, licenças e higiene do repositório, e o estado 5 mantém `criterios_revisao` do parecer único, com estilo cosmético como sugestão. Preservar também as edições de revisão correspondentes no router, Bug Fix, Refactoring, Release Readiness e invariantes.
- O corpus mantém 109 casos e `canon-027` espera `code-review` com `modo_revisao: somente_estilo`. As asserções positivas de estilo e negativas de revisão geral fazem parte da comparação. O PR não alterou o sync nem o schema. Os dois DRAFTs permaneceram no worktree isolado após a atualização do baseline.

## Diagnóstico Forense — RCA Upstream (R-055 Q0)

| Dimensão Q0 | Análise |
|---|---|
| Origem Upstream (Fonte Geradora) | A orientação de sincronia quádrupla induz a reconstrução manual de topologia e gates em YAML, Mermaid, sequências e pipelines; o sincronizador atual só gera contagens. |
| Análise de Escape (Falha de Contenção) | O check verifica presença e forma do Mermaid. Testes de paridade cobrem contratos pontuais, e uma função homônima no módulo de paridade encobre uma das asserções. O Fast-Path e as etapas divergentes no índice passam com drift zero. |
| Neutralização na Fonte | Migrar fatos estáveis para o grafo, validar referências antes de renderizar, gerar as regiões do conjunto a partir da origem única e fazer o check existente detectar divergência de conteúdo. |

## Matriz de duplicações e decisões de migração

| Fato | Edições manuais hoje | Projeção e verificação |
|---|---|---|
| IDs, gatilhos de entrada, Fast-Path | YAML, índice, páginas, router | Derivar cadastro, tabela, links e trechos de rota. Preservar a condição de roteamento executada e a distinção documental auxiliar. |
| Etapas, agentes, dependências, sequências e transições | YAML, resumo, Mermaid e prosa de cada página, pipelines em § 6.2 | Derivar diagramas, listagens, sequência numerada e pipelines. Preservar IDs, labels públicos, âncoras e ordem por projeção. |
| Gates R-064/R-065, checkpoints, ordem de revisão e aprovação | YAML, páginas, índice, invariantes § 10.2/10.7/10.9, router | Gerar referências e posição dos gates. Prosa normativa e orientações de avaliação ficam nas seções em que são explicadas. |
| Fallbacks, circuit breakers, retries, conclusão e exceções | YAML quando representados, páginas, invariantes e router | Promover apenas fatos verificáveis, com tipos e referências. Revisar as exceções válidas e os caminhos de escalonamento com testemunhos do baseline. |
| Payload, entradas/saídas e handoff | Contratos referenciados por YAML, páginas e router | Gerar vínculos e tokens estáveis. Manter definições normativas e campos públicos nas fontes de contrato já existentes. |

Migração registra seis estados no grafo e sete no índice/pipeline. O índice também a marca como Fast-Path, enquanto o grafo desativa o sinal. Governança tem HITL 3 e execução 4 no índice, ao passo que a visão detalhada mostra revisão 3, HITL 4 e execução 5. A autorização deste plano cobre a reconciliação dos rótulos derivados com a respectiva projeção do baseline: grafo para runtime e página detalhada para a sequência Copilot, com evidência por item. Qualquer divergência que exija escolher comportamento técnico, mudar ordem semântica ou alterar enforcement é encaminhada ao gate como decisão separada. UI-LAYOUT preserva o contrato documental sem inclusão no enum do runner. O mesmo princípio vale para anotações de domínio, como Red/Green, quando rótulos e identificadores divergem.

## Arquitetura antes e depois

Hoje o YAML alimenta o runner e diversas verificações. Índice, páginas individuais, invariantes e router reproduzem fatos do mesmo domínio, com comparação manual e sensores parciais. Após a mudança, YAML e o schema já consumido pelo runner validam estados, referências, condições, gates, estratégia de fallback, contratos e projeções explícitas. A mesma origem alimenta o modelo legado do runner e o gerador determinístico já integrado ao `governance_sync`, que prepara o Markdown antes do uso pelo Copilot.

```mermaid
flowchart LR
  Graph["routing-graph.yaml"]
  Schema["Schema existente e validação referencial"]
  Runner["Projeção executável preservada"]
  Sync["governance_sync"]
  Markdown["Índice, páginas, invariantes e router"]
  Graph --> Schema
  Schema --> Runner
  Schema --> Sync
  Sync --> Markdown
```

A projeção do runner preserva o contrato atual de etapas, progressão, agentes e aprovação. A projeção documental explicita subestados, checkpoints e rotas que existem nos documentos. Ambas derivam da mesma origem. As regiões geradas preservam os links, âncoras e porções manuais necessárias ao Copilot.

## Consumidores e impacto

- Diretos em execução e diagnósticos. CLI, loader, schema, modelos e máquina de estados do headless runner, `synth/routing_graph.py` e hash de workflow, use cases e exportador de diagnósticos. O simulador em `tests/operational_flow/workflow_eval_simulator.py` também lê o YAML.
- Diretos em validação. `governance_sync`, evals em `tests/evals`, suites de roteamento e operação, helpers e verificações de catálogo/paridade de governança. Capturar igualdade das projeções e corpus de síntese, além do hash bruto de proveniência, que pode mudar com os bytes do YAML.
- Indiretos. CI `routing-quality-gate.yml`, `governance-agent-audit.yml` e `ci-subprojects.yml`, além de agentes, prompts e skills que usam Markdown e âncoras. `agent_router_return_sync` e `model_profiles` são proprietários de outras regiões do router.
- Referências cruzadas. Checar W-01..W-09 em `.github/skills/governance-factory-patterns/references/workflow-invariants.md` e os sensores R-064/R-065. As regras globais R-003 e R-040 continuam em `CLAUDE.md`. Atualizar em lote W-01 e suas remissões para descrever paridade gerada. O corpus de routing em `develop` contém 109 casos, sendo 55 canônicos, seis ambíguos, 44 de regressão e quatro de segurança.

## Alternativas Rejeitadas

Uma segunda origem YAML exigiria resolver precedência e drift entre dois grafos. Promover a prosa Markdown a fonte executável exigiria parser novo, acoplaria redação à máquina de estados e mudaria o contrato do headless. Adotar um motor novo de workflow duplicaria schema e runner. A extensão aditiva do grafo atual mantém o mecanismo de execução e aproveita o sincronizador existente.

## Reúso sistêmico (R-055)

- Q1. Reutilizar as interfaces e diffs de `governance_sync`, os padrões de marcadores de `agent_protocol_sync` e `agent_router_return_sync`, e o schema de roteamento do runner.
- Q2. Preservar anchors, sequência visual e contratos dos templates já consumidos. Aplicar a mesma delimitação nas quatro famílias derivadas e atualizar W-01 com a checagem gerada.
- Q3. Cobrir com `test_workflows_parity_and_gates.py`, `test_markdown_ssot_counts_and_mermaid_sync.py`, `test_governance_sync_core.py`, `test_catalog_agents_referenced_in_canonical_workflows.py` e `test_pre_hitl_skeptical_plan_gate.py`. As lacunas são idempotência, determinismo, drift estrutural, escrita fail-closed, igualdade de projeções e preservação das regiões manuais. O plano filho cobre testes novos e execução via especialistas.

## Artefatos afetados e plano de correção em lote

A lista `allowed_files` contém 17 alvos declarativos existentes. O plano filho contém os alvos de código, schema, documentação técnica e testes. Nenhuma remoção planejada. Aplicar o protocolo R-046/R-059 e verificar o conjunto antes de encerrar a etapa.

## Matriz de Micro-Tarefas Atômicas (`T-01` a `T-17`)

A ordem de execução é T-01 a T-15, T-17 e T-16. T-17 foi acrescentada na rodada cética sem renumerar as etapas existentes. T-03 a T-14 instalam delimitadores ao redor da estrutura legada; o primeiro apply ocorre somente na T-17.

### `T-01` — Conferir o baseline aprovado (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** []
- **`target_files`**
  - Nenhum. Verificação em modo somente leitura.
- **`action`** Registrar a revisão isolada, o inventário de cada representação e as divergências conhecidas. Solicitar o baseline comportamental ao `@test-engineer` pela cadeia R-055 antes da primeira mutação.
- **`verification_command`**

```powershell
git rev-parse --verify HEAD
python -m tools.governance_sync --check
```

- **`done_criteria`** SHA base 07a47523dfaf786a6828ed8767d092a563ea4568 conferido. Resultados reais das suítes antes da migração anexados à entrega.

### `T-02` — Registrar o contrato declarativo (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-01; plano filho T-03 a T-05]
- **`target_files`**
  - `.github/agents/routing-graph.yaml`
- **`action`** Acrescentar no mesmo YAML os dados declarativos e as projeções documentais e de runner. Migrar apenas fatos estruturais rastreados. Dividir a entrada por workflow em lotes curtos, com verificação por ID.
- **`verification_command`**

```powershell
rg -n '^workflows_auxiliares:' .github/agents/routing-graph.yaml
rg -n '^  - id: WORKFLOW-' .github/agents/routing-graph.yaml
```

- **`done_criteria`** Comparar os IDs e as estruturas YAML com o baseline e conferir os recibos dos testes de schema/compatibilidade das T-03 a T-05 e T-07 do filho, executados por `@test-engineer`. A projeção conserva os nove workflows executáveis e identifica o décimo como auxiliar.

### `T-03` — Semear delimitadores na página bug-fix (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-02; plano filho T-05]
- **`target_files`**
  - `.github/agents/workflows/workflow-bug-fix.md`
- **`action`** Instalar manualmente os pares begin/end ao redor do Mermaid e das entradas estruturais legadas, mantendo bytes, texto manual e âncoras. Conferir transições e gates contra o baseline da página antes da regeneração em lote.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/workflows/workflow-bug-fix.md
```

- **`done_criteria`** Pares e IDs conferidos após o rg quanto a ordem, unicidade e ausência de aninhamento. Conteúdo legado e externo preservados para a validação conjunta em T-17.

### `T-04` — Semear delimitadores na página dependency-vulnerability-remediation (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-02; plano filho T-05]
- **`target_files`**
  - `.github/agents/workflows/workflow-dependency-vulnerability-remediation.md`
- **`action`** Instalar manualmente os pares begin/end ao redor do Mermaid e das entradas estruturais legadas, mantendo bytes, texto manual e âncoras. Conferir transições e gates contra o baseline da página antes da regeneração em lote.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/workflows/workflow-dependency-vulnerability-remediation.md
```

- **`done_criteria`** Pares e IDs conferidos após o rg quanto a ordem, unicidade e ausência de aninhamento. Conteúdo legado e externo preservados para a validação conjunta em T-17.

### `T-05` — Semear delimitadores na página feature-development (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-02; plano filho T-05]
- **`target_files`**
  - `.github/agents/workflows/workflow-feature-development.md`
- **`action`** Instalar manualmente os pares begin/end ao redor do Mermaid e das entradas estruturais legadas, mantendo bytes, texto manual e âncoras. Conferir transições e gates contra o baseline da página antes da regeneração em lote.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/workflows/workflow-feature-development.md
```

- **`done_criteria`** Pares e IDs conferidos após o rg quanto a ordem, unicidade e ausência de aninhamento. Conteúdo legado e externo preservados para a validação conjunta em T-17.

### `T-06` — Semear delimitadores na página framework-migration (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-02; plano filho T-05]
- **`target_files`**
  - `.github/agents/workflows/workflow-framework-migration.md`
- **`action`** Instalar manualmente os pares begin/end ao redor do Mermaid e das entradas estruturais legadas, mantendo bytes, texto manual e âncoras. Conferir transições e gates contra o baseline da página antes da regeneração em lote.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/workflows/workflow-framework-migration.md
```

- **`done_criteria`** Pares e IDs conferidos após o rg quanto a ordem, unicidade e ausência de aninhamento. Conteúdo legado e externo preservados para a validação conjunta em T-17.

### `T-07` — Semear delimitadores na página governance-maintenance (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-02; plano filho T-05]
- **`target_files`**
  - `.github/agents/workflows/workflow-governance-maintenance.md`
- **`action`** Instalar manualmente os pares begin/end ao redor do Mermaid e das entradas estruturais legadas, mantendo bytes, texto manual e âncoras. Conferir transições e gates contra o baseline da página antes da regeneração em lote.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/workflows/workflow-governance-maintenance.md
```

- **`done_criteria`** Pares e IDs conferidos após o rg quanto a ordem, unicidade e ausência de aninhamento. Conteúdo legado e externo preservados para a validação conjunta em T-17.

### `T-08` — Semear delimitadores na página prompt-synthesis (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-02; plano filho T-05]
- **`target_files`**
  - `.github/agents/workflows/workflow-prompt-synthesis.md`
- **`action`** Instalar manualmente os pares begin/end ao redor do Mermaid e das entradas estruturais legadas, mantendo bytes, texto manual e âncoras. Conferir transições e gates contra o baseline da página antes da regeneração em lote.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/workflows/workflow-prompt-synthesis.md
```

- **`done_criteria`** Pares e IDs conferidos após o rg quanto a ordem, unicidade e ausência de aninhamento. Conteúdo legado e externo preservados para a validação conjunta em T-17.

### `T-09` — Semear delimitadores na página refactoring (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-02; plano filho T-05]
- **`target_files`**
  - `.github/agents/workflows/workflow-refactoring.md`
- **`action`** Instalar manualmente os pares begin/end ao redor do Mermaid e das entradas estruturais legadas, mantendo bytes, texto manual e âncoras. Conferir transições e gates contra o baseline da página antes da regeneração em lote.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/workflows/workflow-refactoring.md
```

- **`done_criteria`** Pares e IDs conferidos após o rg quanto a ordem, unicidade e ausência de aninhamento. Conteúdo legado e externo preservados para a validação conjunta em T-17.

### `T-10` — Semear delimitadores na página release-readiness (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-02; plano filho T-05]
- **`target_files`**
  - `.github/agents/workflows/workflow-release-readiness.md`
- **`action`** Instalar manualmente os pares begin/end ao redor do Mermaid e das entradas estruturais legadas, mantendo bytes, texto manual e âncoras. Conferir transições e gates contra o baseline da página antes da regeneração em lote.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/workflows/workflow-release-readiness.md
```

- **`done_criteria`** Pares e IDs conferidos após o rg quanto a ordem, unicidade e ausência de aninhamento. Conteúdo legado e externo preservados para a validação conjunta em T-17.

### `T-11` — Semear delimitadores na página technical-analysis (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-02; plano filho T-05]
- **`target_files`**
  - `.github/agents/workflows/workflow-technical-analysis.md`
- **`action`** Instalar manualmente os pares begin/end ao redor do Mermaid e das entradas estruturais legadas, mantendo bytes, texto manual e âncoras. Conferir transições e gates contra o baseline da página antes da regeneração em lote.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/workflows/workflow-technical-analysis.md
```

- **`done_criteria`** Pares e IDs conferidos após o rg quanto a ordem, unicidade e ausência de aninhamento. Conteúdo legado e externo preservados para a validação conjunta em T-17.

### `T-12` — Semear delimitadores na página ui-layout (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-02; plano filho T-05]
- **`target_files`**
  - `.github/agents/workflows/workflow-ui-layout.md`
- **`action`** Instalar manualmente os pares begin/end ao redor do Mermaid e das entradas estruturais legadas, mantendo bytes, texto manual e âncoras. Conferir transições e gates contra o baseline da página antes da regeneração em lote.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/workflows/workflow-ui-layout.md
```

- **`done_criteria`** Pares e IDs conferidos após o rg quanto a ordem, unicidade e ausência de aninhamento. Conteúdo legado e externo preservados para a validação conjunta em T-17.

### `T-13` — Semear delimitadores no índice e em protocolos estruturais (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-03 a T-12]
- **`target_files`**
  - `.github/agents/workflows.md`
  - `.github/agents/workflows/invariantes-e-protocolos.md`
- **`action`** Instalar manualmente pares begin/end ao redor da matriz, dos diagramas transversais que expressam estrutura e dos nove pipelines visuais existentes, mantendo seu conteúdo até T-17. Preservar a prosa normativa, as referências existentes e os diagramas conceituais identificados como manuais.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/workflows.md .github/agents/workflows/invariantes-e-protocolos.md
```

- **`done_criteria`** IDs de cada par conferidos quanto a unicidade, ordem e aninhamento. Os blocos legados e o texto externo preservam seus bytes, e a conferência global fica na T-17.

### `T-14` — Semear delimitadores nos fragmentos estruturais do router (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-13]
- **`target_files`**
  - `.github/agents/agent-router.agent.md`
- **`action`** Instalar manualmente pares begin/end ao redor de rotas, pipelines e referências estruturais aos gates, preservando o conteúdo existente até T-17. Preservar frontmatter, perfis e seção de retorno sincronizada.
- **`verification_command`**

```powershell
rg -n 'workflow-sync:(begin|end)' .github/agents/agent-router.agent.md
```

- **`done_criteria`** IDs de cada par conferidos quanto a unicidade, ordem e aninhamento. O router mantém âncoras, contratos e regiões de outros sincronizadores.

### `T-15` — Alinhar W-01 e remissões de auditoria (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-14]
- **`target_files`**
  - `.github/skills/governance-factory-patterns/references/workflow-invariants.md`
  - `.github/skills/governance-factory-patterns/SKILL.md`
  - `.github/skills/governance-audit-patterns/SKILL.md`
- **`action`** Descrever a paridade por geração determinística em W-01 e nas remissões existentes. Preservar os gates W-02 a W-09 e as suas exigências.
- **`verification_command`**

```powershell
rg -n 'governance_sync --check' .github/skills/governance-factory-patterns/references/workflow-invariants.md .github/skills/governance-factory-patterns/SKILL.md .github/skills/governance-audit-patterns/SKILL.md
```

- **`done_criteria`** Todas as remissões indicam o check e mantêm as invariantes vigentes.

### `T-17` — Regenerar as projeções em lote (2–5 min para despacho e registro)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-03 a T-15; plano filho T-16]
- **`parallelizable`** false
- **`target_files`**
  - `.github/agents/workflows/workflow-bug-fix.md`
  - `.github/agents/workflows/workflow-dependency-vulnerability-remediation.md`
  - `.github/agents/workflows/workflow-feature-development.md`
  - `.github/agents/workflows/workflow-framework-migration.md`
  - `.github/agents/workflows/workflow-governance-maintenance.md`
  - `.github/agents/workflows/workflow-prompt-synthesis.md`
  - `.github/agents/workflows/workflow-refactoring.md`
  - `.github/agents/workflows/workflow-release-readiness.md`
  - `.github/agents/workflows/workflow-technical-analysis.md`
  - `.github/agents/workflows/workflow-ui-layout.md`
  - `.github/agents/workflows.md`
  - `.github/agents/workflows/invariantes-e-protocolos.md`
  - `.github/agents/agent-router.agent.md`
- **`action`** Rodar dry-run com todas as regiões instaladas e revisar os diffs de substituição esperados, preservando texto manual, âncoras e fronteiras dos alvos autorizados. Erro estrutural, de schema ou delimitador, ou alteração fora destes 13 alvos impede qualquer apply. Após conferir o diff, executar um apply no conjunto completo e então o check.
- **`verification_command`**

```powershell
python -m tools.governance_sync --dry-run
```

Com o diff conferido e sem erros de validação:

```powershell
python -m tools.governance_sync --apply
python -m tools.governance_sync --check
```

- **`done_criteria`** O primeiro apply recebe todas as regiões válidas, as 13 projeções ficam sincronizadas, os blocos externos preservados e o check retorna zero drift.

### `T-16` — Conferir o conjunto e encaminhar auditoria (2–5 min)

- **`owner_agent`** `@governance-maintainer`
- **`depends_on`** [T-17; plano filho T-19]
- **`target_files`**
  - Nenhum. Verificação em modo somente leitura.
- **`action`** Reexecutar o check após todas as substituições. Conferir escopo, métrica de manutenção e resultados das suítes do plano filho. Encaminhar a conformidade posterior para revisão.
- **`verification_command`**

```powershell
python -m tools.governance_sync --check
```

- **`done_criteria`** Sem drift ou erros. Tarefas reconciliadas com escopo e evidência das suítes.

## Critérios de pronto, métricas e rollback

- Contabilizar cada fato migrado e suas origens editáveis antes e depois. Para as cinco famílias listadas, a meta é uma fonte de edição estrutural por fato e zero cópias estruturais de manutenção manual nas quatro projeções. Reportar os totais observados por bloco, incluindo os dez Mermaid e nove templates visuais, as divergências reconciliadas e o texto intencionalmente manual.
- Registrar comandos, códigos de saída, aprovados/falhos/ignorados e motivos antes/depois. Dedicar evidência separada a workflows, transições, agentes, checkpoints, gates, exceções, fallbacks, contratos e evals.
- Riscos residuais. A prosa pode explicar incorretamente um bloco mesmo sem drift no bloco gerado. O SDK Copilot pode introduzir variação de roteamento no ambiente externo. Hash bruto pode mudar com o conteúdo declarativo novo. Contenção por âncoras, revisão semântica e goldens comparados sob o mesmo corpus.
- Rollback. Se o baseline divergir sem explicação ou o check falhar, interromper o lote. Reverter conjuntamente apenas os deltas autorizados de YAML, schema, gerador, testes e Markdown em relação a `07a47523dfaf786a6828ed8767d092a563ea4568`, preservando os planos e qualquer trabalho de terceiros. Conferir o diff limitado à união das allowlists, repetir sync e suítes baseline, e registrar o resultado antes de retomar.

## Parecer do Revisor Cético Pré-HITL (R-064)

- Rodada 1 de `@plan-critic`. Tier 1 `PASS` e Tier 2 `NEEDS_REVISION`.
- HIGH `T2-TEST` / `M7`, conteúdo com `@agent-auditor`. As regiões precisam estar completas antes do primeiro apply. A revisão especifica semeadura por arquivo (T-03 a T-14) e uma regeneração em lote após a inspeção de diffs (T-17).
- NIT `T2-TRACE` / `M9`, conteúdo com `@agent-auditor`. O pytest de schema/compatibilidade cabe a `@test-engineer`. T-02 local verifica o YAML e confere os recibos de execução do plano filho.
- Rodada 2 de `@plan-critic`. Tier 1 `PASS` e Tier 2 `PASS_WITH_NITS`. Conferidos no baseline 07a47523dfaf786a6828ed8767d092a563ea4568 os contratos do PR #70, o rollback, a linhagem e a allowlist. A verificação estática confirmou 36 tarefas sem ciclos. A semeadura precede dry-run/apply/check, testes isolados cobrem cada incremento e o sensor real e as suítes ocorrem após a geração. As três pendências da rodada 1 foram resolvidas. Nenhum pytest foi executado nesta revisão.
- NIT `T2-TRACE`, ajuste de forma por `@docs-engineer`. A seção do PR #70 distingue o escopo do PR da permanência dos DRAFTs após a atualização do baseline. Ajuste conferido e aplicado.
- Revisão encerrada. Parecer liberado para o gate humano.

## Aprovação humana (R-064)

Em 2026-11-30, após receber os dois planos revisados no checkpoint explícito, o usuário respondeu `aprovado`. A aprovação autoriza a execução dos planos de governança e implementação nos respectivos escopos e mantém o baseline `07a47523dfaf786a6828ed8767d092a563ea4568`.

## Parecer de Conformidade Pós-Execução (R-064 / § 10.9)

Em 2026-11-30, `@agent-auditor` concluiu a revisão com `PASS_WITH_WARNINGS`.

- N1 — Escopo e frontmatter. 17 de 17 alvos declarativos, seis de seis alvos técnicos e os dois registros R-064 conferidos. Nenhuma alteração fora das allowlists.
- N2 — Entregas e sensores. `governance_sync --check` auditou 21 artefatos com zero drift. Dry-run vazio, segundo apply sem alterações e as três remissões de W-01 alinhadas. O único arquivo alterado no runner é o schema.
- N3 — Equivalência. 76 regiões geradas em 13 destinos, 13 diagramas Mermaid e 337 transições documentadas. A projeção legada manteve nove workflows, 51 estados e 44 arestas, quatro valores `human_explicit` e dois checkpoints no loader. Dois subgrafos são reutilizados cinco e três vezes. O comparativo por IDs do JUnit confirmou 28 testes novos aprovados e as mesmas falhas e erros antes e depois.
- As duas rodadas corretivas da etapa 5b foram concluídas. A revisão foi encerrada na segunda rodada.

### Ressalvas

- Listas HTML podem separar itens numerados em blocos. Os atributos `start`, a ordem e os subitens permanecem preservados.
- As suítes completas já falhavam no baseline. O enforcement de checkpoints em Governança e Release difere entre as projeções desde o baseline.
- Edições narrativas continuam no Markdown e os rótulos têm variações por projeção.

### Recibo da validação técnica (5a / T-19)

Baseline `07a47523dfaf786a6828ed8767d092a563ea4568` comparado com a árvore após a geração. A Etapa 5a terminou e o parecer de conformidade está pendente.

| Verificação | Baseline | Após a execução |
|---|---:|---:|
| Suíte raiz, aprovados | 1.039 | 1.067 |
| Suíte raiz, falhas / erros / skips / xfails | 180 / 6 / 2 / 5 | 180 / 6 / 2 / 5 |
| Headless runner, aprovados / falhas / erros de coleta | 369 / 32 / 2 | 369 / 32 / 2 |
| Routing Gate | 7/7 | 7/7 |
| Operational Flow | 54/54 | 54/54 |
| Evals | 12/12 | 12/12 |

As duas suítes pytest terminaram com código 1 no baseline e na execução final. A comparação dos JUnit por IDs e resultados retornou código 0: as falhas, erros, skips e xfails permaneceram idênticos. Houve 28 novos testes aprovados e nenhum teste removido.

```powershell
python -m pytest -n 0 -m 'slow or not slow' tests/governance_audit tests/routing_gate tests/operational_flow tests/evals
python -m pytest -n 0 -m 'slow or not slow' tools/headless-governance-runner/tests
python -m tools.governance_sync --check
python -m tools.governance_sync --dry-run
python -m tools.governance_sync --apply
```

O `--check` retornou código 0, 21 artefatos auditados e zero drift. O `--dry-run` produziu diff vazio e a segunda aplicação terminou sem alterações. A execução registrou 76 regiões geradas, com 13 diagramas e 337 transições documentadas. A projeção legada preservou seus 9 workflows, 51 estados e 44 arestas.

Os relatórios JUnit comparados foram `pytest-raiz.xml` e `final-raiz.xml` para a suíte raiz, e `pytest-headless.xml` e `final-headless.xml` para o runner.

## Checklist

- [x] Referência Git e diagnóstico estrutural registrados.
- [x] Frontmatter R-064 e segregação R-055 registrados.
- [x] Parecer cético e aprovação humana dos dois planos.
- [x] Baseline pytest, migração, replay comportamental e conformidade posterior.
