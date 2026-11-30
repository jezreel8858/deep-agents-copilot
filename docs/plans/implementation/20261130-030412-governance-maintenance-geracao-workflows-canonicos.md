---
status: COMPLETED
approved: true
approved_by: "humano (usuário)"
approved_at: "2026-11-30"
author: "@arch-advisor"
plan_type: "implementation"
tier: "governance"
created_at: "2026-11-30"
workflow: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
related-planning-doc: "docs/plans/governance/20261130-030412-governance-maintenance-consolidacao-workflows-canonicos.md"
plan_ref: "docs/plans/governance/20261130-030412-governance-maintenance-consolidacao-workflows-canonicos.md"
parent_plan_ref: "docs/plans/governance/20261130-030412-governance-maintenance-consolidacao-workflows-canonicos.md"
rollback_plan: "Reverter os quatro arquivos existentes deste plano e os dezessete do pai no worktree isolado em relação a 07a47523dfaf786a6828ed8767d092a563ea4568, remover só os dois arquivos novos deste plano e repetir sync e baseline."
review_verdict: PASS
review_rounds: 2
reviewer: "@plan-critic"
review_tier1: PASS
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_reviewer: "@code-review"
post_exec_reviewed_at: "2026-11-30"
session_id: "sess-governance-consolidacao-workflows-20261130"
workflow_trace_id: "wf-governance-consolidacao-workflows-20261130"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: PASS
  author_ref: "@arch-advisor"
allowed_files:
  - "tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json"
  - "tools/governance_sync/workflow_rendering.py"
  - "tools/governance_sync/sync_docs_counts_and_mermaid.py"
  - "tools/governance_sync/README.md"
  - "tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py"
  - "tests/governance_audit/test_workflow_generation.py"
---

# Plano de implementação da geração determinística de workflows

## Destino e Papel Read-Only (R-064)

`@arch-advisor` estrutura o plano filho em modo somente leitura. `@docs-engineer` materializa em DRAFT, antes da revisão de `@plan-critic` e do HITL. O [plano pai](../governance/20261130-030412-governance-maintenance-consolidacao-workflows-canonicos.md) define o baseline, as decisões de projeção, os alvos declarativos, o RCA e os critérios de paridade. O início exige `APPROVED` e `approved: true` nos dois planos. Executores da rota R-055 recebem o plano aprovado e propagam a linhagem. `@developer` cobre implementação. `@test-engineer` cobre testes e execução de pytest.

## Escopo, contrato e impacto

A lista `allowed_files` tem seis alvos. Quatro existem em `develop` (schema, sync, README e teste atual do sync). Dois são criações (renderização e teste do gerador). O plano pai governa as mudanças declarativas. Preservar as APIs públicas de sync, os imports de consumidores, o schema Draft-07, o loader, a máquina de estados, enum, processo CI, módulos de síntese, manifests de dependência e todos os testes existentes de paridade.

O baseline incorpora os contratos do PR #70 para Technical Analysis e Release Readiness. O sensor real confirma a aresta de estilo para `code-review`, `modo_revisao: somente_estilo`, sinal R006, negativos de revisão geral e a expectativa de `canon-027`, além de `verificacoes` no estado 3 e `criterios_revisao` no estado 5 de Release. Conferir as representações correspondentes do router, Bug Fix, Refactoring, Release Readiness e invariantes contra o corpus e Markdown dessa revisão.

O grafo atual mantém a sua projeção headless, incluindo ordem executável, campos e tipos consumidos por loader e simulador. Extensões explícitas e tipadas podem expressar referências documentais de subestados, condições, dependências, gates, checkpoints, tentativas, circuit breakers, exceções, terminais e contratos. A seção `workflows_auxiliares` descreve UI-LAYOUT, fora da enumeração headless. Citar IDs e remissões a definições normativas, sem incorporar prosa complexa ao schema. Preservar a diferença entre `checkpoint_humano`, `checkpoint_final`, `gate` e o predicado do loader. A verificação dual de Migração mantém os limiares de baseline (golden master 100, de-para 100, regras 100, zero novas ocorrências de ciclos/dead code).

Usar o JSON Schema existente para validar tipos e regras locais com PyYAML/jsonschema existentes. Em seguida, validar chaves duplicadas, IDs, ordem legada, referências, estados terminais, subestados, exceções e ciclos. Ciclos intencionais exigem ramo explícito e limite herdado ou local verificável, preservando as exceções existentes. Dados ausentes/incompatíveis com consumidores renderizados causam erro antes de alterar qualquer arquivo. Identificar primeiro a mutação autorizada e seu proprietário. Manter a fronteira de compatibilidade do loader com os grafos antigos usados em fixtures e exercitar ambos os formatos.

O ponto de entrada continua `python -m tools.governance_sync`. O módulo de renderização recebe a representação validada e devolve Markdown determinístico. Usa ordem declarada quando semântica, precedência estável para coleções sem ordem semântica, escaping de Markdown/Mermaid e finais de linha coerentes com o arquivo. As regiões `workflow-sync:begin <id>` e `workflow-sync:end <id>` não podem se aninhar, cruzar nem coexistir com uma segunda região de mesmo ID. A falta de região esperada, referências inválidas, ambiguidade de destino ou formatos incompletos bloqueiam o apply. Preparar todos os conteúdos e diffs antes de gravar. Um erro de I/O após a preparação deve ganhar caminho e diagnóstico e permitir recuperação por execução posterior ou rollback do lote. A comparação preserva bytes fora das regiões de workflows, inclusive CRLF e BOM quando existentes. As regras preexistentes de sincronização de contagem mantêm o seu escopo.

`--check` faz a checagem sem escrita e falha em drift, `--dry-run` mantém o contrato de saída e mostra o diff sem escrita, `--apply` grava somente mudanças e falha em erro de validação. Distinguir drift de erro e reutilizar `SyncOptions`, `SyncReport`, os diffs e aliases públicos (`issues`, `checked_files`, `updated_files`, `ssot_counts`, `exit_code`). Derivar destinos e política do guard Mermaid de IDs e metadados já validados. Preservar a cobertura dos dez caminhos e a isenção de Prompt Synthesis. Evitar tabela portátil duplicada de destinos de produção e conservar a expectativa independente no teste. A checagem de sintaxe e as invariantes semânticas permanecem ativas.

## Diagnóstico Forense — RCA Upstream (R-055 Q0)

- Origem Upstream. O sync atual gera somente contagens e audita forma e tokens em Mermaid. Ele não materializa os fatos que se repetem.
- Análise de Escape. `--check` reporta drift zero com divergências conhecidas. Os testes existentes confrontam apenas subconjuntos dos fatos e misturam expectativas de execução e apresentação.
- Neutralização na Fonte. O gerador integrado substitui as cópias estruturais nos alvos do plano pai, e mantém o check e todos os sensores de segurança.

## Estratégia e ordem de testes

1. Após o gate, executar primeiro o baseline em `07a47523dfaf786a6828ed8767d092a563ea4568`, antes da primeira mutação e em processos separados para a suíte raiz e do runner. Registrar códigos de saída, resultados, skips e dependências. Para os testes cujo Git é necessário, usar a worktree com índice, incluindo ajustes de confiança por comando quando requeridos.
2. Comparar, sob o mesmo corpus, a projeção headless e a documentação detalhada pré-migração (workflow, etapa, agente, transição, condições, checkpoints, gates, precedência, exceções, limites, conclusão, contratos e handoff). Registrar divergências preexistentes e a projeção de cada uma. Comparar goldens e hashes semânticos. Hash do YAML bruto fica como proveniência e pode mudar por edição de estrutura documental.
3. Repetir a suíte raiz e do headless, e verificar drift em cópia de teste alterada. Cobrir: saída idêntica em ordens de dicionário equivalentes; bytes/mtimes idempotentes após segundo apply; precisão de diff; regiões pré-existentes; paths, IDs e marcadores inválidos; schema/refs inválidos; erro fail-closed multi-arquivo; preservação de bytes externos; inexistência de mudança no runner e nos testes existentes; avaliação de roteamento. O corpus local contém 109 casos (55 canônicos, seis ambíguos, 44 de regressão, quatro de segurança). Asserções de catálogo, paridade e gates já vigentes continuam a rodar. Cobrir explicitamente no teste novo a asserção de gate que está sombreada no módulo existente por nome repetido.
4. Reportar os evals determinísticos locais separadamente das sondas de SDK que dependem de credenciais ou serviços, com motivos de skip quando houver. A geração em si é local, sem rede ou LLM.

## Matriz de Micro-Tarefas Atômicas (`T-01` a `T-19`)

Cada incremento T-03 a T-16 usa o harness isolado da T-02 e segue o handoff `@developer` (código), seguido de `@test-engineer` (autoria e execução do caso). O caso e sua verificação fazem parte do próprio incremento e precisam passar antes de seguir para o seguinte. Os incrementos compartilham a fixture e ficam em sequência. A semeadura declarativa do pai pode avançar em paralelo à implementação após o schema da T-05, em alvos disjuntos. As verificações contra os documentos reais ocorrem somente após a regeneração do pai (T-17).

- [ ] T-01 Capturar baseline.
- [ ] T-02 Criar harness isolado.
- [ ] T-03 Definir tipos do grafo legado e auxiliar.
- [ ] T-04 Tipar projeções, gates e contratos.
- [ ] T-05 Tipar transições e limites.
- [ ] T-06 Validar identificação e destinos.
- [ ] T-07 Validar referências e terminais.
- [ ] T-08 Renderizar catálogo e listagens.
- [ ] T-09 Renderizar Mermaid.
- [ ] T-10 Renderizar sequências e pipelines.
- [ ] T-11 Renderizar fragmentos inline.
- [ ] T-12 Aplicar delimitadores em memória.
- [ ] T-13 Integrar planejamento e check.
- [ ] T-14 Integrar dry-run.
- [ ] T-15 Integrar apply.
- [ ] T-16 Derivar a política Mermaid e de contagem.
- [ ] T-17 Documentar a autoria estrutural.
- [ ] T-18 Comparar compatibilidade no repositório gerado.
- [ ] T-19 Fechar a verificação técnica.

### `T-01` — Capturar baseline (2–5 min para despacho e registro)

- **`owner_agent`** `@test-engineer`
- **`depends_on`** []
- **`parallelizable`** false
- **`target_files`** []
- **`action`** Em 07a47523dfaf786a6828ed8767d092a563ea4568, registrar loader, grafo normalizado, projeções Markdown, corpus de evals e resultados de testes em processos separados, antes da primeira mutação.
- **`verification_command`**

```powershell
python -m tools.governance_sync --check
python -m pytest -n 0 -m 'slow or not slow' tests/governance_audit tests/routing_gate tests/operational_flow tests/evals
python -m pytest -n 0 -m 'slow or not slow' tools/headless-governance-runner/tests
```

- **`done_criteria`** SHA, comandos e códigos de cada suíte registrados. Falhas preexistentes têm evidência própria.

### `T-02` — Criar harness isolado (2–5 min)

- **`owner_agent`** `@test-engineer`
- **`depends_on`** [T-01]
- **`parallelizable`** false
- **`target_files`**
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Criar fixture legada, fixture declarativa mínima e arquivos isolados por tmp_path. Adicionar test_fixture_harness.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k fixture_harness
```

- **`done_criteria`** O caso é coletado, confirma o isolamento e retorna código 0.

### `T-03` — Definir tipos do grafo legado e auxiliar (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-02]
- **`parallelizable`** false
- **`target_files`**
  - `tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Definir tipos reutilizáveis de workflows/estados no dialeto Draft-07, modelar auxiliares e provar que fixtures legadas continuam válidas.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k schema_compatibility
```

- **`done_criteria`** Caso test_schema_compatibility coletado distingue legado, extensão válida e tipo inválido.

### `T-04` — Tipar projeções, gates e contratos (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-03]
- **`parallelizable`** false
- **`target_files`**
  - `tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Adicionar tipos para subestados, destinos, gates, checkpoints e vínculos de contratos opcionais.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k schema_projection
```

- **`done_criteria`** Caso test_schema_projection coletado aceita estrutura válida e rejeita tipos incorretos.

### `T-05` — Tipar transições e limites (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-04]
- **`parallelizable`** false
- **`target_files`**
  - `tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Tipar transições, condições, limites e exceções do grafo com contexto de erro.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k schema_transitions
```

- **`done_criteria`** Caso test_schema_transitions coletado separa condições, limites e exceções aceitos/rejeitados.

### `T-06` — Validar identificação e destinos (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-05]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/workflow_rendering.py`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Ler o YAML estritamente, invocar schema e rejeitar chaves, IDs duplicados e destinos fora do escopo pelo caminho informado.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k validation_identity
```

- **`done_criteria`** Caso test_validation_identity coletado verifica rejeição explícita para cada ambiguidade.

### `T-07` — Validar referências e terminais (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-06]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/workflow_rendering.py`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Validar referências, terminais, ciclos limitados e compatibilidade da progressão legada.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k validation_references
```

- **`done_criteria`** Caso test_validation_references coletado cobre transições válidas e inválidas, loops limitados e caminho legado.

### `T-08` — Renderizar catálogo e listagens (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-07]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/workflow_rendering.py`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Gerar catálogo, tabela e lista de agentes/estados com ordem e escapes estáveis.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k projection_catalog
```

- **`done_criteria`** Caso test_projection_catalog coletado valida representação estável e ordem semântica.

### `T-09` — Renderizar Mermaid (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-08]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/workflow_rendering.py`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Gerar Mermaid e representar precedência de gates, transições, loops e rótulos escapados.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k projection_mermaid
```

- **`done_criteria`** Caso test_projection_mermaid coletado valida precedência, ramificações, ciclos e escapes.

### `T-10` — Renderizar sequências e pipelines (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-09]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/workflow_rendering.py`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Gerar sequências, pipelines visuais e referências a gates e contratos.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k projection_pipeline
```

- **`done_criteria`** Caso test_projection_pipeline coletado comprova ordem, handoffs e links.

### `T-11` — Renderizar fragmentos inline (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-10]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/workflow_rendering.py`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Gerar fragmentos do router e invariantes, preservando âncoras e rótulos públicos.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k projection_inline
```

- **`done_criteria`** Caso test_projection_inline coletado verifica os fragmentos e identificadores públicos.

### `T-12` — Aplicar delimitadores em memória (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-11]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/workflow_rendering.py`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Validar marcadores esperados, pareamento, unicidade e ausência de aninhamento. Substituir somente bytes do interior, preservando BOM/CRLF e texto externo.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k preservation_blocks
```

- **`done_criteria`** Caso test_preservation_blocks coletado cobre erro em marcador e preservação byte a byte.

### `T-13` — Integrar planejamento e check (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-12]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/sync_docs_counts_and_mermaid.py`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Calcular o lote completo em memória, reportar drift no --check, preservar aliases e manter o modo sem escrita.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k check_mode
```

- **`done_criteria`** Caso test_check_mode coletado valida código de saída, relatório e ausência de escrita.

### `T-14` — Integrar dry-run (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-13]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/sync_docs_counts_and_mermaid.py`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Exibir diffs previstos no --dry-run, mantendo arquivo e código de saída conforme contrato de modo.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k dry_run_mode
```

- **`done_criteria`** Caso test_dry_run_mode coletado valida diffs previsíveis e bytes de entrada intactos.

### `T-15` — Integrar apply (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-14]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/sync_docs_counts_and_mermaid.py`
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Validar o lote antes de gravar, aplicar só alterações, tratar falhas de I/O com caminho e garantir recuperação e idempotência.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k apply_mode
```

- **`done_criteria`** Caso test_apply_mode coletado comprova lote inválido sem escrita e segundo apply sem alteração.

### `T-16` — Derivar a política Mermaid e de contagem (2–5 min)

- **`owner_agent`** `@developer` → `@test-engineer`
- **`depends_on`** [T-15]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/sync_docs_counts_and_mermaid.py`
  - `tests/governance_audit/test_workflow_generation.py`
  - `tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py`
- **`action`** Derivar destinos e política de Mermaid/contagem do YAML. Manter as expectativas independentes dos dez alvos, a isenção Prompt Synthesis e os casos originais. Executar só o sensor sintético nesta etapa.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py -k mermaid_policy
```

- **`done_criteria`** Caso test_mermaid_policy coletado valida a política derivada. O sensor atual de repositório roda na T-18.

### `T-17` — Documentar a autoria estrutural (2–5 min)

- **`owner_agent`** `@developer`
- **`depends_on`** [T-16]
- **`parallelizable`** false
- **`target_files`**
  - `tools/governance_sync/README.md`
- **`action`** Documentar edição única, projeções, marcadores e exemplos dos três modos.
- **`verification_command`**

```powershell
rg -n 'routing-graph.yaml|--dry-run|workflow-sync:begin' tools/governance_sync/README.md
```

- **`done_criteria`** README descreve entradas, marcadores esperados e CLI.

### `T-18` — Comparar compatibilidade no repositório gerado (2–5 min)

- **`owner_agent`** `@test-engineer`
- **`depends_on`** [T-16, plano pai T-17]
- **`parallelizable`** false
- **`target_files`**
  - `tests/governance_audit/test_workflow_generation.py`
- **`action`** Adicionar sensor no repositório já regenerado. Comparar projeções, gates sensíveis, asserção sombreada, saída loader, goldens e contratos com o baseline, e rodar os dois sensores existentes. Incluir os fatos de Technical Analysis, Release Readiness e roteamento de estilo incorporados no PR #70.
- **`verification_command`**

```powershell
python -m pytest -n 0 tests/governance_audit/test_workflow_generation.py tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py tests/governance_audit/test_workflows_parity_and_gates.py
```

- **`done_criteria`** Sensor real e testes legados aprovados, incluindo obrigações de gate e contratos.

### `T-19` — Fechar a verificação técnica (2–5 min para despacho e registro)

- **`owner_agent`** `@test-engineer`
- **`depends_on`** [T-17, T-18]
- **`parallelizable`** false
- **`target_files`** []
- **`action`** Repetir as suítes sob o mesmo ambiente. Registrar dry-run com diff zero, equivalência de gates/checkpoints e compatibilidade de hashes/goldens. Encaminhar para conformidade pós-execução.
- **`verification_command`**

```powershell
python -m tools.governance_sync --dry-run
python -m tools.governance_sync --check
python -m pytest -n 0 -m 'slow or not slow' tests/governance_audit tests/routing_gate tests/operational_flow tests/evals
python -m pytest -n 0 -m 'slow or not slow' tools/headless-governance-runner/tests
```

- **`done_criteria`** Resultados antes e depois reconciliados, com skips e impedimentos explicados e enviados ao revisor.


## Rollback

Suspender o apply. No worktree isolado, reverter apenas deltas da união de allowlists dos dois planos em relação a `07a47523dfaf786a6828ed8767d092a563ea4568`. Os dois arquivos novos deste plano são os únicos previstos para remoção no rollback. Preservar os planos e alterações externas. Repetir `--check` e os dois processos pytest do baseline e verificar a projeção headless e os destinos anteriores. Quando um arquivo tiver edições de terceiros, recuperar só os hunks desta mudança.

## Parecer do Revisor Cético Pré-HITL (R-064)

- Rodada 1 de `@plan-critic`. Tier 1 `PASS` e Tier 2 `NEEDS_REVISION`.
- BLOCKER `T2-MICRO-TASKS` / `M7`, conteúdo com `@arch-advisor`. As tarefas de teste estavam depois das tarefas que consumiam os testes. A revisão cria o harness isolado em T-02, inclui cada caso e sua execução no próprio incremento, e separa os sensores de repositório real em T-18, depois do apply do plano pai.
- Rodada 2 de `@plan-critic`. Tier 1 `PASS` e Tier 2 `PASS`. Conferidos no baseline 07a47523dfaf786a6828ed8767d092a563ea4568 os contratos do PR #70, o rollback, a linhagem e a allowlist. A verificação estática confirmou 36 tarefas sem ciclos. A semeadura precede dry-run/apply/check, testes isolados cobrem cada incremento e o sensor real e as suítes ocorrem após a geração. As três pendências da rodada 1 foram resolvidas. Nenhum pytest foi executado nesta revisão.
- Nenhum achado na rodada 2.
- Revisão encerrada. Parecer liberado para o gate humano.

## Aprovação humana (R-064)

Em 2026-11-30, após receber os dois planos revisados no checkpoint explícito, o usuário respondeu `aprovado`. A aprovação autoriza a execução dos planos de governança e implementação nos respectivos escopos e mantém o baseline `07a47523dfaf786a6828ed8767d092a563ea4568`.

## Parecer de Conformidade Pós-Execução (R-064 / § 10.9)

Em 2026-11-30, `@code-review` concluiu a revisão com `PASS_WITH_WARNINGS`.

- N1 — Escopo e frontmatter. 17 de 17 alvos declarativos, seis de seis alvos técnicos e os dois registros R-064 conferidos. Nenhuma alteração fora das allowlists.
- N2 — Entregas e sensores. `governance_sync --check` auditou 21 artefatos com zero drift. Dry-run vazio, segundo apply sem alterações e as três remissões de W-01 alinhadas. O único arquivo alterado no runner é o schema.
- N3 — Equivalência. 76 regiões geradas em 13 destinos, 13 diagramas Mermaid e 337 transições documentadas. A projeção legada manteve nove workflows, 51 estados e 44 arestas, quatro valores `human_explicit` e dois checkpoints no loader. Dois subgrafos são reutilizados cinco e três vezes. O comparativo por IDs do JUnit confirmou 28 testes novos aprovados e as mesmas falhas e erros antes e depois.
- As duas rodadas corretivas da etapa 5b foram concluídas. A revisão foi encerrada na segunda rodada.

### Ressalvas

- As duas suítes pytest retornaram código 1 antes e depois. A suíte raiz manteve 180 falhas e seis erros. Headless manteve 32 falhas e dois erros de coleta. A comparação por IDs confirmou que os resultados correspondem às mesmas ocorrências. Nenhuma regressão foi medida.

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

- [x] Frontmatter, plano pai e materialização por `@docs-engineer` definidos.
- [x] Mapa de alvos, micro-tarefas, sensores, rollback e critérios definidos.
- [x] Parecer cético e aprovação humana do plano filho e do plano pai.
- [x] Baseline executado, entrega, verificação e conformidade documentados.
