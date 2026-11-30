---
status: APPROVED
approved: true
approved_by: usuário
approved_at: "2026-11-30"
author: Codex
author_ref: Codex
plan_type: governance
created_at: "2026-11-30"
session_id: sess-evolucao-estabilizacao-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-evolucao-estabilizacao-20261130
parent_plan_ref: "N/A — plano raiz"
reviewer: null
reviewed_directly_by: Codex
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: Codex
review_rounds: 1
review_verdict: PASS_WITH_NITS
review_mode: direct_review_approved_by_user
intencao_plano: hibrido
allowed_files:
  - docs/plans/governance/20261130-050000-governance-maintenance-evolucao-estabilizacao.md
  - docs/plans/implementation/20261130-050000-governance-maintenance-estabilizacao-fase-a.md
---

# Evolução e estabilização do Deep Agents Copilot

## Escopo e destino

Este é o plano de planejamento do Gate 1 R-064. A lista autoriza a preparação documental deste gate e do plano técnico da Fase A. O Gate 2 enumerará os arquivos de código, de testes e de governança que poderão ser alterados. A Fase A é condição para avançar para as demais. Cada fase posterior terá escopo técnico próprio.

Base verificada em 30/11/2026: `develop`, `origin/develop` e a referência consultada com `git ls-remote origin refs/heads/develop` apontam para `8b332c6e3ae060f5b7b09f7a6e7ee58d7ce22d68`. O commit auditado coincide com o HEAD remoto. A branch de trabalho é `codex/evolucao-estabilizacao-deep-agents`. Quatro arquivos locais preexistentes estão fora da allowlist.

## Fase Zero e baseline

| Medida | Evidência no commit base |
| --- | --- |
| Inventário | 34 agentes, 82 skills, 24 prompts, 9 entradas em `routing-graph.yaml:workflows`, 10 páginas individuais de workflow e 4 workflows de CI |
| Arquivos de teste | 192 arquivos Python rastreados que seguem o padrão `test_*.py` |
| Markdown de governança | 235 arquivos e 2.683.516 bytes, medidos no checkout Windows em `.github/{agents,skills,instructions,prompts}` |
| Módulos e artefatos | `sdk_session.py` 2.470 linhas, `api/routes.py` 1.450, `session_store.py` 747, `governance_pipeline.py` 694, `permission_policy.py` 663, `workflow_rendering.py` 564, `routing-graph.yaml` 4.722 e `catalog.yaml` 1.606 |
| Dependências declaradas | pytest ≥8, pytest-xdist ≥3, PyYAML ≥6, FastAPI ≥0.110, Pydantic ≥2.5, Copilot SDK opcional ≥1.0.15, Next.js 16.3.8 e CopilotKit 1.76.0 |
| Governance Quality Gate, Linux | 1.055 passed, 180 failed, 6 errors, 2 skipped, 5 xfailed e 8 warnings em 18,32 s. Os erros foram reportados como erros de teste; a origem de cada um precisa ser confirmada durante a triagem. |
| Gateway, Linux | 383 passed e 485 warnings em 7,28 s. Os logs incluem DeprecationWarning, PytestDeprecationWarning, StarletteDeprecationWarning e RuntimeWarning. O número de ocorrências por categoria ainda precisa ser extraído. |
| Frontend, Linux | `npm run lint` e `npm run build` aprovados no mesmo CI do gateway. |
| Windows | O lint local passou. O gate local excedeu 210 s. O ambiente Python raiz não tinha FastAPI. A tentativa com o Python do sistema excedeu 40 s no gateway. O build local não produziu resultado verificável nesta coleta. |
| Contexto, latência de runtime, tokens, custo e premium requests | N/A até confirmar dados comparáveis no harness e na telemetria. Duração de pytest mede apenas a execução da suíte. |

Evidências no mesmo SHA: [gate de governança](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46372815184), [CI do gateway e frontend](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46372815191). Comandos de coleta: `git ls-remote origin refs/heads/develop`, `gh run list --branch develop --limit 8`, `gh run view 46372815184 --log-failed` e `gh run view 46372815191 --log`. A reprodução usa o workflow `.github/workflows/routing-quality-gate.yml` e a matriz de subprojetos em `.github/workflows/ci-subprojects.yml`.

## Diagnóstico forense — RCA Upstream (R-055 Q0)

- **Origem Upstream.** O PR #69 consolidou as definições especializadas em três papéis genéricos e contextos de stack. A evidência do CI demonstra que parte da suíte ainda busca arquivos como `spring-boot-developer.agent.md` e `python-router.agent.md`. Falhas em materialização universal, preflight, guardrails e paridade de workflows exigem inspeção individual antes de atribuir a mesma causa.
- **Análise de Escape.** Os gates de governança falharam nas execuções da `develop` relativas aos PRs #69, #70 e #71. Isso demonstra que as alterações chegaram à branch com o check falhando na execução de push. A configuração de proteção de branch e a situação de cada check no momento dos merges permanecem por verificar.
- **Neutralização na Fonte.** Mapear cada expectativa legada ao consumidor atual e migrar o teste para o comportamento e a fonte que o governam. Para uma perda comprovada, corrigir o consumidor ou a fonte canônica e manter teste de regressão. Verificar o gerador quando as projeções divergirem. Documentar a configuração de CI observável e incluir a validação completa na evidência de cada lote.

| Classe | Evidência inicial e decisão exigida |
| --- | --- |
| A · regressão funcional | Aberta. Reproduzir com a entrada normal antes de migrar asserções de capacidades. |
| B · teste obsoleto | Confirmado para referências a arquivos removidos em casos parametrizados de Maven. A cobertura de runtimes Java e Python deve ser rastreada individualmente. |
| C · referência desatualizada | Há casos com nomes antigos. A existência de referências em documentação operacional será determinada separadamente. |
| D · divergência entre fontes | Falhas em paridade e sincronização foram observadas. Inspecionar a fonte do contrato e a projeção afetada antes de decidir a correção. |
| E · infraestrutura | Ambiente local raiz sem FastAPI e execuções locais com timeout. Os checks Linux fornecem os resultados reproduzíveis do CI para o SHA. |
| F · segurança | Casos de guardrails falharam ou tiveram erro. Verificar as proteções em execução e avaliar o impacto antes de classificar como regressão. |
| G · simplificação | A sessão SDK tem 2.470 linhas no baseline. A divisão de responsabilidades depende de caracterização do ciclo de vida e dos eventos. |

## Fases, dependências e critérios de aceite

| Fase | Melhorias | Evidência para avançar |
| --- | --- | --- |
| A · estabilização | 01 testes de governança e parte de 15 CI, baseline defensiva e caracterização | Reconciliar as 180 falhas e os 6 erros por caso, executar Toolsmith, gate de governança, gateway e lint/build do frontend. Preservar cobertura de capacidades e controles críticos sem novos skips de conveniência. |
| B · contexto e segurança | 02 Stack Context Resolver, 05 Context Compiler, 07 permissões | Resolução determinística das oito stacks, precedência e proveniência explícitas, regras críticas preservadas e testes de decisão de permissão. Reusar contextos e política existentes. |
| C · orquestração | 03 workflows, 04 routing, 06 invariantes e 12 fontes canônicas | Reusar as projeções do PR #71 e o runner. Demonstrar paridade dos workflows, precedência de roteamento e enforcement de invariantes críticas nos pontos de execução. |
| D · runtime | 08 SDK session, 09 contrato comum e 13 ciclo de vida | Preservar streaming, permissões, telemetria, limpeza, cancelamento e recuperação. Validar compatibilidade entre adaptadores e sessões existentes. |
| E · conhecimento | 10 recuperação e 11 atualização incremental | Reusar os índices disponíveis. Mostrar fonte, revisão e evidência de recuperação, com atualização incremental retomável e tratamento de renomes e remoções. |
| F · validação final | 14 avaliação e custos, restante de 15 CI/frontend/higiene | Executar avaliações determinísticas e comparar dados pareados. Registrar N/A quando latência de runtime, tokens e premium requests carecerem de medição confiável. Verificar a matriz Windows/Linux. |

## Matriz de capacidades a preservar

| Capacidade | Fonte ou entrada a verificar | Prova requerida |
| --- | --- | --- |
| Papéis e especialização | `arch-advisor`, `developer`, `test-engineer` e oito `stack-contexts` | Testes que demonstrem a política da stack no papel e no consumidor corretos |
| Workflows, roteamento e gates | Catálogo, grafo, gerador existente e runner | Paridade das projeções, precedência, guardas e contratos de handoff |
| Contexto e vinculação | Context Mode, CodeGraph, bindings e adapters | Precedência, proveniência e isolamento de configuração local |
| Runtime e interface | Gateway, Copilot SDK, Next.js e CopilotKit | Streaming, permissões, aprovações e retomada via pontos de entrada normais |
| Dados de avaliação | A2A, OpenTelemetry, Langfuse e avaliações sintéticas | Contratos e medições auditáveis sem dados sensíveis |

## Execução proposta para a Fase A

1. Correlacionar os node IDs, deduplicados por resultado, com os diffs dos PRs #69–#71. Registrar classe A–G, fonte do contrato, risco e prova de paridade. Começar pelas famílias Maven, Playwright, fanout de modelos, materialização e preflight.
2. Preparar no Gate 2 a allowlist absoluta em escopo de repositório, as microtarefas por arquivo e os comandos focados. Aplicar correções em lotes pequenos, com regressão para capacidades perdidas e preservação das asserções efetivas para capacidades migradas.
3. Executar `python -m tools.toolsmith_verify` e `python -m pytest tests/routing_gate/ tests/governance_audit/ tests/operational_flow/ -m "slow or not slow"` na raiz. Executar `python -m pytest -q` no gateway e `npm run lint` e `npm run build` em `apps/web`. Validar a linha de base defensiva com fixtures nos controles presentes e registrar integrações externas indisponíveis.
4. Comparar o diff à allowlist aprovada e registrar evidências, limitação, matriz de capacidades e débitos. O relatório final incluirá as 15 melhorias, decisões arquiteturais, revisão de segurança, avaliações, comparação, rollback e CHANGELOG.

## Reúso e rollback

Reusar `tools.governance_sync`, `tools.toolsmith_verify`, o runner e as fixtures existentes. Alterar somente as fontes responsáveis e regenerar as projeções pelo mecanismo atual. Para rollback, reverter exclusivamente o lote e seus arquivos aprovados depois de confirmar a autoria do diff. Arquivos locais preexistentes não participam da operação.

## Parecer do Revisor Cético Pré-HITL (R-064)

O preflight estrutural do Gate 1 passou. O Codex aplicou diretamente a rubrica e registrou a ressalva de independência. O usuário aprovou o uso dessa revisão direta em substituição ao parecer de um subagente. O Gate 2 detalha os alvos e permanece sujeito à sua própria aprovação.

## Aprovação humana (R-064)

Aprovado pelo usuário em 30/11/2026 para o escopo de planejamento do Gate 1 e para a adoção da revisão direta pelas limitações de execução desta tarefa. O Gate 2 exige aprovação separada.
