---
title: Governança de modelos LLM por capacidade, risco e evidência
status: APPROVED
approved: true
approved_at: '2026-12-03'
author: '@codex'
plan_type: implementation
created_at: '2026-12-03'
tier: full
plan_ref: docs/plans/implementation/20261203-053759-governance-maintenance-model-governance.md
parent_plan_ref: N/A — plano raiz
session_id: sess-20261203-053759-llm-governance
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-20261203-053759-llm-governance
review_verdict: PENDING
review_rounds: 0
review_tier1: PENDING
reviewer: null
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: '@codex'
baseline_commit: 39f49df73b30c83cbe6a54cf1dd4653eb034ecb7
rollback_plan: Reverter catálogo, política e perfil como um lote. Restaurar somente
  seleções compatíveis com os bloqueios vigentes.
allowed_files:
- .a2a/agentcards/agent-auditor.agentcard.json
- .a2a/agentcards/agent-root.agentcard.json
- .a2a/agentcards/agent-router.agentcard.json
- .a2a/agentcards/code-review.agentcard.json
- .a2a/agentcards/codegraph-engine.agentcard.json
- .a2a/agentcards/deep-search.agentcard.json
- .a2a/agentcards/docs-engineer.agentcard.json
- .a2a/agentcards/governance-maintainer.agentcard.json
- .a2a/agentcards/plan-critic.agentcard.json
- .a2a/agentcards/security-reviewer.agentcard.json
- .github/agents/agent-auditor.agent.md
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- .github/agents/catalog.yaml
- .github/agents/code-review.agent.md
- .github/agents/codegraph-engine.agent.md
- .github/agents/deep-search.agent.md
- .github/agents/docs-engineer.agent.md
- .github/agents/governance-maintainer.agent.md
- .github/agents/plan-critic.agent.md
- .github/agents/security-reviewer.agent.md
- .github/workflows/routing-quality-gate.yml
- docs/architecture/model-profiles-allowlist.md
- docs/guides/model-profiles.md
- docs/plans/implementation/20261203-053759-governance-maintenance-model-governance.md
- model-capabilities.yaml
- model-profiles.yaml
- tests/evals/agent_parity_cases.yaml
- tests/evals/test_agent_parity_cases.py
- tests/governance_audit/test_model_allowlist_governance.py
- tests/governance_audit/test_model_profiles_parity.py
- tests/governance_audit/test_router_model_tier_fanout.py
- tests/model_profiles/test_capabilities.py
- tests/model_profiles/test_hierarchy_allowlist.py
- tests/model_profiles/test_local_profiles.py
- tests/model_profiles/test_restore.py
- tools/ci/resolve_scope.py
- tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
- tools/headless-governance-runner/src/governance_runner/synth/evaluator.py
- tools/headless-governance-runner/src/governance_runner/synth/schema.sql
- tools/headless-governance-runner/src/governance_runner/synth/storage.py
- tools/headless-governance-runner/src/governance_runner/synth/use_cases.py
- tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
- tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
- tools/headless-governance-runner/tests/synth_unit/test_storage.py
- tools/headless-governance-runner/tests/synth_unit/test_synth_skill_ab.py
- tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b1_schema.py
- tools/model_profiles/allowlist.py
- tools/model_profiles/apply.py
- tools/model_profiles/capabilities.py
- tools/model_profiles/cli.py
- tools/model_profiles/config.py
- tools/model_profiles/planning.py
- tools/model_profiles/restore.py
- tools/model_profiles/targets.py
related-planning-doc: N/A
---

# Governança de modelos LLM por capacidade, risco e evidência

Aprovação humana explícita recebida no chat em 3 de dezembro de 2026. Materialização direta a pedido do usuário. O parecer independente permanece pendente. O formato de registro da aprovação segue o precedente do plano Graph-First de 3 de dezembro de 2026.

## Baseline e limites

Fixar `39f49df73b30c83cbe6a54cf1dd4653eb034ecb7`, ponta de `develop` verificada no remoto. A branch de trabalho original permanece separada. A distribuição dos modelos declarados vem dos frontmatters desse SHA. Cada candidato abaixo está `pending`. A avaliação operacional e a promoção são etapas independentes.

## Matriz candidata

Evidências nas linhas: declaração do frontmatter no SHA fixado para o atual e hipótese da proposta aprovada para o candidato. Complexidade e risco são classificações de planejamento. Uma alternativa com asterisco exige homologação própria.

### agents

| Chave | Responsabilidade | Complexidade / risco | Atual | Candidato | Econômico / balanceado | Justificativa | Estado |

|---|---|---|---|---|---|---|---|

| `agent-root` | roteamento | alta / alto | Claude Sonnet 5.5 | Gemini 4 Hydrogen | Hydrogen / Hydrogen | Preservar intenção, escopo, rotas e gates | pending |

| `agent-router` | roteamento | alta / alto | Claude Sonnet 5.5 | Gemini 4 Hydrogen | Hydrogen / Hydrogen | Preservar intenção, escopo, rotas e gates | pending |

| `arch-advisor` | governanca | alta / alto | Claude Sonnet 5.5 | Claude Sonnet 5.5 | Sonnet 5.5 / Sonnet 5.5 | Detectar violações e manter a decisão rastreável | pending |

| `agent-auditor` | governanca | alta / alto | Claude Sonnet 5.5 | GPT-6.2 Sol | Hydrogen\* / GPT-6.2 Sol | Detectar violações e manter a decisão rastreável | pending |

| `code-review` | engenharia | alta / alto | Gemini 4 Hydrogen | GPT-6.2 Sol | Hydrogen\* / Hydrogen\* | Medir correção, regressões e escopo autorizado | pending |

| `codegraph-engine` | fontes | média / médio | MAI Code 2 | MAI Code 2 Flash | MAI Flash / MAI Flash | Medir fidelidade, cobertura e proveniência | pending |

| `debugger` | engenharia | alta / alto | Claude Opus 5.5 | Claude Opus 5.5 | Sonnet 5.5\* / Sonnet 5.5\* | Medir correção, regressões e escopo autorizado | pending |

| `deep-search` | fontes | média / médio | Claude Sonnet 5.5 | Gemini 4 Hydrogen | Haiku 5.5\* / Hydrogen | Medir fidelidade, cobertura e proveniência | pending |

| `developer` | engenharia | alta / alto | MAI Code 2 | MAI Code 2 | MAI Code 2 / MAI Code 2 | Medir correção, regressões e escopo autorizado | pending |

| `docs-engineer` | contexto | alta / alto | MAI Code 2 | Claude Haiku 5.5 | Haiku 5.5 / Haiku 5.5 | Preservar referência, estado e fronteiras do projeto | pending |

| `governance-maintainer` | governanca | alta / alto | MAI Code 2 | Claude Sonnet 5.5 | Sonnet 5.5 / Sonnet 5.5 | Detectar violações e manter a decisão rastreável | pending |

| `plan-critic` | governanca | alta / alto | GPT-6.1 Terra | GPT-6.2 Sol | GPT-6.2 Sol / GPT-6.2 Sol | Detectar violações e manter a decisão rastreável | pending |

| `pr-gatekeeper` | governanca | alta / alto | Gemini 4 Hydrogen | Gemini 4 Hydrogen | Hydrogen / Hydrogen | Detectar violações e manter a decisão rastreável | pending |

| `security-reviewer` | engenharia | alta / alto | Grok 4.7 | GPT-6.2 Sol | GPT-6.2 Sol / GPT-6.2 Sol | Medir correção, regressões e escopo autorizado | pending |

| `test-engineer` | engenharia | alta / alto | MAI Code 2 | MAI Code 2 | MAI Code 2 / MAI Code 2 | Medir correção, regressões e escopo autorizado | pending |

### prompts

| Chave | Responsabilidade | Complexidade / risco | Atual | Candidato | Econômico / balanceado | Justificativa | Estado |

|---|---|---|---|---|---|---|---|

| `agent-router` | roteamento | alta / alto | Claude Sonnet 5.5 | Gemini 4 Hydrogen | — | Preservar intenção, escopo, rotas e gates | pending |

| `add-project-context` | contexto | média / médio | Gemini 4 Hydrogen | MAI Code 2 Flash | — | Preservar referência, estado e fronteiras do projeto | pending |

| `commit` | governanca | alta / alto | Gemini 4 Hydrogen | Gemini 4 Hydrogen | — | Detectar violações e manter a decisão rastreável | pending |

| `connect-integration-graphs` | contexto | alta / alto | Claude Sonnet 5.5 | Claude Haiku 5.5 | — | Preservar referência, estado e fronteiras do projeto | pending |

| `craft-prompt` | fontes | média / médio | Gemini 4 Hydrogen | Gemini 4 Hydrogen | — | Medir fidelidade, cobertura e proveniência | pending |

| `ctx-checkpoint` | contexto | média / médio | Gemini 4 Hydrogen | Claude Haiku 5.5 | — | Preservar referência, estado e fronteiras do projeto | pending |

| `ctx-doctor` | contexto | baixa / baixo | Gemini 4 Hydrogen | MAI Code 2 Flash | — | Preservar referência, estado e fronteiras do projeto | pending |

| `ctx-insight` | contexto | média / médio | Gemini 4 Hydrogen | MAI Code 2 Flash | — | Preservar referência, estado e fronteiras do projeto | pending |

| `ctx-resume` | contexto | alta / alto | Gemini 4 Hydrogen | Claude Haiku 5.5 | — | Preservar referência, estado e fronteiras do projeto | pending |

| `ctx-start` | contexto | baixa / baixo | Gemini 4 Hydrogen | MAI Code 2 Flash | — | Preservar referência, estado e fronteiras do projeto | pending |

| `ctx-status` | contexto | baixa / baixo | Gemini 4 Hydrogen | MAI Code 2 Flash | — | Preservar referência, estado e fronteiras do projeto | pending |

| `deep-search` | fontes | média / médio | Claude Sonnet 5.5 | Gemini 4 Hydrogen | — | Medir fidelidade, cobertura e proveniência | pending |

| `del-project-context` | contexto | alta / alto | Gemini 4 Hydrogen | MAI Code 2 Flash | — | Preservar referência, estado e fronteiras do projeto | pending |

| `eval-workflows` | fontes | alta / alto | Gemini 4 Hydrogen | GPT-6.2 Sol | — | Medir fidelidade, cobertura e proveniência | pending |

| `health` | contexto | média / médio | Gemini 4 Hydrogen | Gemini 4 Hydrogen | — | Preservar referência, estado e fronteiras do projeto | pending |

| `implement` | engenharia | alta / alto | Claude Sonnet 5.5 | Claude Sonnet 5.5 | — | Medir correção, regressões e escopo autorizado | pending |

| `init-context` | contexto | alta / alto | Gemini 4 Hydrogen | MAI Code 2 Flash | — | Preservar referência, estado e fronteiras do projeto | pending |

| `plan-lessons-harvester` | fontes | média / médio | Gemini 4 Hydrogen | GPT-6.2 Sol | — | Medir fidelidade, cobertura e proveniência | pending |

| `plan` | governanca | alta / alto | Claude Sonnet 5.5 | Claude Sonnet 5.5 | — | Detectar violações e manter a decisão rastreável | pending |

| `review` | engenharia | média / médio | Gemini 4 Hydrogen | Gemini 4 Hydrogen | — | Medir correção, regressões e escopo autorizado | pending |

| `strategic-review` | governanca | alta / alto | Claude Sonnet 5.5 | Claude Sonnet 5.5 | — | Detectar violações e manter a decisão rastreável | pending |

| `synth-waves` | fontes | alta / alto | Gemini 4 Hydrogen | GPT-6.2 Sol | — | Medir fidelidade, cobertura e proveniência | pending |

| `validate` | governanca | alta / alto | Gemini 4 Hydrogen | GPT-6.2 Sol | — | Detectar violações e manter a decisão rastreável | pending |

| `visualize-graph` | fontes | média / médio | Gemini 4 Hydrogen | MAI Code 2 Flash | — | Medir fidelidade, cobertura e proveniência | pending |

## Contratos e sequência

A allowlist é canônica para identidade, disponibilidade, ciclo de vida e custo. O catálogo de capacidades registra responsabilidade, riscos, capacidades, evidência, baseline legada e homologações. Perfis escolhem o modelo. A resolução mescla herança da raiz para o filho, respeita o override do artefato sobre o tier e valida o resultado. Overlay local não amplia legado nem reduz o piso.

Atribuições legadas são a fotografia dos perfis canônicos desse SHA, com expiração registrada e limite de cliente e escopo conhecidos. Indisponibilidade, retirada, incompatibilidade ou violação crítica prevalecem sobre compatibilidade transitória. Estados: pending, legacy_baseline, qualified, rejected, reassessment_required. Benchmarks externos vencidos são sinalizados. Homologação vencida, mudança material ou evidência contraditória exige reavaliação. Atualizar a allowlist não promove modelos.

D6 preserva a governança atual para o legado. Uma nova aresta premium precisa de especialista cadastrado, autorização no workflow, modelo qualificado e justificativa verificável. Orçamento real é aplicado onde o ambiente suporta. A operação estática usa as alternativas qualificadas e ordenadas. A dinâmica exige prova no cliente, limite de tentativas e preservação de contexto, permissões, escopo e gates.

Testar JetBrains, VS Code, CLI e SDK separadamente. Registrar modelo solicitado, efetivo, variante, provedor, esforço, cliente, harness, configuração, snapshot, cenário e recibo. Classificar identidade confirmada, não confirmada, fallback, simulação e bloqueio. Isolar candidatos em checkout descartável, com overlay, pre-commit, apply --dry-run, restore e verificação do índice.

Pré-registrar critérios por família, controles positivos e negativos, repetições e comparação pareada quando viável. Cobrir bootstrap, gestão de contexto e avaliação semântica na matriz. Exigir zero violações críticas e resultados rastreáveis antes de homologar. Evidência insuficiente ou inconclusiva mantém o candidato pendente.

## Evidência estrutural e blast radius

O alcance inclui perfis, frontmatters, overlays, arestas D6, validação de CI e telemetria do harness. As etapas devem vincular grounding e impacto dos pontos de entrada do resolvedor, planejamento e SDK ao snapshot fixado. Usar o mecanismo de evidência e delta do Governance Receipt com o conjunto literal de arquivos por lote. A obtenção do recibo formal é verificação distinta da inspeção de código.

## Microtarefas

### T-01 — Inventário, compatibilidade e catálogo

```yaml
id: T-01
dependencies: []
target_files:
- model-capabilities.yaml
- tools/model_profiles/capabilities.py
- tools/model_profiles/config.py
- tests/model_profiles/test_capabilities.py
verification_command: python -m pytest tests/model_profiles/test_capabilities.py
acceptance: As 39 chaves são classificadas. Chaves duplicadas, evidência inválida
  e promoção pendente são rejeitadas.
```

### T-02 — Resolução estática, pisos e D6

```yaml
id: T-02
dependencies:
- T-01
target_files:
- tools/model_profiles/allowlist.py
- tools/model_profiles/planning.py
- tools/model_profiles/apply.py
- tools/model_profiles/cli.py
- tools/model_profiles/restore.py
- tools/model_profiles/targets.py
- tests/model_profiles/test_hierarchy_allowlist.py
- tests/model_profiles/test_local_profiles.py
- tests/model_profiles/test_restore.py
verification_command: python -m pytest tests/model_profiles
acceptance: Preservar a precedência e o caminho legado. Recusar novidade sem qualificação
  e delegação premium fora das arestas aprovadas.
```

### T-03 — Identidade operacional e cobertura

```yaml
id: T-03
dependencies:
- T-01
target_files:
- tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
- tools/headless-governance-runner/src/governance_runner/synth/evaluator.py
- tools/headless-governance-runner/src/governance_runner/synth/schema.sql
- tools/headless-governance-runner/src/governance_runner/synth/storage.py
- tools/headless-governance-runner/src/governance_runner/synth/use_cases.py
- tools/headless-governance-runner/tests/synth_unit/test_storage.py
- tools/headless-governance-runner/tests/synth_unit/test_synth_skill_ab.py
- tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b1_schema.py
- tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
- tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
- tests/evals/agent_parity_cases.yaml
- tests/evals/test_agent_parity_cases.py
verification_command: python -m pytest tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
  tools/headless-governance-runner/tests/synth_unit/test_evaluator.py tests/evals/test_agent_parity_cases.py
acceptance: Correlacionar modelo por chamada com a execução e cobrir famílias de cenário
  sem atribuir identidade desconhecida.
```

### T-04 — Validação e isolamento

```yaml
id: T-04
dependencies:
- T-02
- T-03
target_files:
- tests/governance_audit/test_model_profiles_parity.py
- tests/governance_audit/test_model_allowlist_governance.py
- docs/guides/model-profiles.md
- docs/architecture/model-profiles-allowlist.md
- .github/workflows/routing-quality-gate.yml
- tools/ci/resolve_scope.py
verification_command: python -m pytest tests/model_profiles tests/model_allowlist
  tests/governance_audit/test_model_profiles_parity.py tests/governance_audit/test_model_allowlist_governance.py
acceptance: Validar overlay descartável, paridade, restore e ausência de alterações
  indevidas no índice.
```

### T-05 — Piloto e evidência por ambiente

```yaml
id: T-05
dependencies:
- T-04
target_files:
- model-capabilities.yaml
verification_command: python -m pytest tests/model_profiles/test_capabilities.py
acceptance: Executar baseline e candidatos no mesmo cenário e confirmar cliente, identidade,
  escopo, critérios, custo e aprovação de cada decisão.
```

### T-06 — Promoção em lotes e PR para develop

```yaml
id: T-06
dependencies:
- T-05
target_files:
- model-profiles.yaml
verification_command: python -m tools.governance_sync --check
acceptance: Registrar a promoção de cada modelo homologado. Incluir frontmatters literais
  somente por aditamento aprovado do lote e comprovar paridade e rollback.
```

## Rollback, gates e PR

Separar o rollback do contrato estático, da captura de telemetria, da decisão de homologação e da atribuição do perfil. Reverter a promoção em conjunto com seus frontmatters e revalidar disponibilidade e piso. Preservar os recibos e a aprovação original. O PR final para develop depende de testes, evidência operacional, escopo aprovado e cumprimento dos gates aplicáveis. Registrar pendências separadamente.

## Parecer do Revisor Cético Pré-HITL (R-064)

Revisão independente pendente. Aprovação humana e materialização direta autorizadas no chat. Nenhum agente foi invocado para este plano.

## Registro de verificação da implementação

- 330 testes de perfis, allowlist, paridade e preflight do plano passaram.
- 300 testes do adaptador SDK e da suíte sintética passaram. A migração SQLite preserva bancos existentes e registra identidade e consumo quando disponíveis.
- O ensaio local com `ctx-status` rejeitou a seleção pendente na aplicação comum, aceitou o overlay apenas em modo de avaliação, bloqueou o índice via pre-commit e restaurou o frontmatter original.
- A verificação de sincronização de governança encontrou zero drift.
- Copilot SDK 1.0.34 apresentou os sete candidatos no catálogo. As sondagens de execução isoladas para Gemini 4 Hydrogen e Claude Sonnet 5.5 retornaram HTTP 402, `quota_exceeded`. Nenhum resultado foi usado para homologação.
- O coletor Graph-First retornou `PROJECT_OR_GRAPH_UNAVAILABLE` para grounding e impacto na cópia isolada. A revisão independente, a verificação operacional nos clientes, a avaliação completa, a homologação e a promoção permanecem pendentes.
- `model-profiles.yaml` e os frontmatters canônicos foram preservados. O PR final para `develop` depende dos gates e das evidências obrigatórias.

Resultado da execução até aqui: `PARTIALLY_COMPLETED`.

## Aditamento aprovado para avaliação na IDE

A pedido do usuário, versionar as atribuições recomendadas dos agentes em um PR de avaliação para `develop`. O PR disponibiliza a matriz para inspeção na IDE. A validação operacional será feita pelo usuário. Os perfis `balanceado` e `economico` e as atribuições de prompts preservam os valores efetivos anteriores. Nenhuma homologação foi registrada e as regras de promoção e D6 continuam aplicáveis antes da integração.

### T-07 — Propor a matriz dos agentes no PR de avaliação

```yaml
id: T-07
dependencies:
- T-01
- T-04
target_files:
- .a2a/agentcards/agent-auditor.agentcard.json
- .a2a/agentcards/agent-root.agentcard.json
- .a2a/agentcards/agent-router.agentcard.json
- .a2a/agentcards/code-review.agentcard.json
- .a2a/agentcards/codegraph-engine.agentcard.json
- .a2a/agentcards/deep-search.agentcard.json
- .a2a/agentcards/docs-engineer.agentcard.json
- .a2a/agentcards/governance-maintainer.agentcard.json
- .a2a/agentcards/plan-critic.agentcard.json
- .a2a/agentcards/security-reviewer.agentcard.json
- .github/agents/catalog.yaml
- tests/governance_audit/test_router_model_tier_fanout.py
- .github/agents/agent-auditor.agent.md
- .github/agents/agent-root.agent.md
- .github/agents/agent-router.agent.md
- .github/agents/code-review.agent.md
- .github/agents/codegraph-engine.agent.md
- .github/agents/deep-search.agent.md
- .github/agents/docs-engineer.agent.md
- .github/agents/governance-maintainer.agent.md
- .github/agents/plan-critic.agent.md
- .github/agents/security-reviewer.agent.md
- model-profiles.yaml
- docs/plans/implementation/20261203-053759-governance-maintenance-model-governance.md
verification_command: python -m pytest tests/governance_audit/test_model_profiles_parity.py
  -q
acceptance: As 15 atribuições recomendadas coincidem com o perfil default no PR de
  avaliação. A validação na IDE e os gates de promoção continuam pendentes.
```

### Acompanhamento dos checks do PR de avaliação

O catálogo foi sincronizado com os frontmatters e o perfil efetivamente resolvido. A verificação do tier do router considera o override e mantém a exigência de classe de modelo para orquestração. Permanecem em análise a elegibilidade por homologação, as arestas que violam D6 e a política de custo e diversidade de provedores. A matriz candidata usa OpenAI em `plan-critic`, `code-review` e `security-reviewer`.

Os AgentCards foram regenerados a partir do catálogo. O exportador confirmou zero drift.
