---
status: COMPLETED
approved: true
approved_by: usuário
approved_at: "2026-11-30"
completed_at: "2026-11-30"
implementation_verification: passed_with_warnings
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_review_mode: direct
author: Codex
author_ref: Codex
plan_type: implementation
tier: full
created_at: "2026-11-30"
session_id: sess-evolucao-estabilizacao-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-evolucao-estabilizacao-20261130
parent_plan_ref: docs/plans/governance/20261130-110000-governance-maintenance-avaliacao-fase-f.md
related-planning-doc: docs/plans/governance/20261130-110000-governance-maintenance-avaliacao-fase-f.md
plan_ref: docs/plans/implementation/20261130-110000-governance-maintenance-avaliacao-fase-f.md
reviewer: null
reviewed_directly_by: Codex
review_mode: direct_review_approved_by_user
review_tier1: PASS
review_rounds: 1
review_verdict: PASS_WITH_NITS
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: Codex
rollback_plan: "Registrar o estado anterior, reverter os arquivos do lote e repetir as verificações focadas. Manter as suítes canônicas e os recibos anteriores. Repetir a avaliação com o corpus congelado."
allowed_files:
  - docs/plans/implementation/20261130-110000-governance-maintenance-avaliacao-fase-f.md
  - docs/plans/governance/20261130-110000-governance-maintenance-avaliacao-fase-f.md
  - .github/agents/evals/evolucao-pares.yaml
  - tests/evals/evolution_pair_eval.py
  - tests/evals/test_evolution_pair_eval.py
  - deploy/local-chat-gateway/tests/unit/test_telemetry.py
  - tests/context_insight_visualizer/test_agent_invocations.py
  - apps/web/copilot/interactions.ts
  - apps/web/copilot/interactions.test.ts
  - apps/web/copilot/respondedRequests.ts
  - apps/web/copilot/AskUserBridge.tsx
  - apps/web/copilot/ElicitationBridge.tsx
  - apps/web/copilot/FileEditBridge.tsx
  - apps/web/app/api/copilotkit/[[...path]]/route.ts
  - apps/web/app/api/copilotkit/[[...path]]/route.test.ts
  - apps/web/lib/session.ts
  - apps/web/lib/session.test.ts
  - .github/workflows/ci-subprojects.yml
  - .github/workflows/routing-quality-gate.yml
  - tests/governance_audit/test_ci_subprojects_coverage.py
  - .gitignore
  - CHANGELOG.md
create_files:
  - tests/evals/evolution_pair_eval.py
  - .github/agents/evals/evolucao-pares.yaml
  - tests/evals/test_evolution_pair_eval.py
  - apps/web/copilot/interactions.ts
  - apps/web/copilot/interactions.test.ts
  - apps/web/app/api/copilotkit/[[...path]]/route.test.ts
  - apps/web/lib/session.test.ts
  - tests/governance_audit/test_ci_subprojects_coverage.py
---

# Fase F — plano técnico de avaliação, CI e frontend

O [Gate 1](../governance/20261130-110000-governance-maintenance-avaliacao-fase-f.md) aprovou a preparação das melhorias 14 e 15. O [recibo da Fase E](20261130-100000-governance-maintenance-conhecimento-fase-e.md) registra a intermitência de telemetria e as provas de recuperação de conhecimento.

## Diagnóstico e linha de base

- A referência Git é `8b332c6e3ae060f5b7b09f7a6e7ee58d7ce22d68`. O candidato é o checkout da branch `codex/evolucao-estabilizacao-deep-agents`, com mudanças locais. A comparação também registrará hashes do corpus e dos arquivos relevantes do candidato.
- Os 12 testes existentes em `tests/evals` passaram. Eles cobrem corpus e integridade estrutural. O runner já fornece grafo, avaliador sintético e rubricas. A avaliação autenticada de `synth-eval` exige token e orçamento. O pareamento obrigatório desta fase usa apenas entradas determinísticas.
- O workflow de subprojetos roda gateway e frontend em Ubuntu. O frontend tem scripts de lint, tipagem, Vitest e build, com lint e build presentes no workflow. No Windows local, a tipagem passou e o Vitest encontrou zero arquivos. O runner tem suítes de roteamento e sintéticas que precisam de cobertura explícita no CI.
- O teste intermitente de telemetria exige dois despachos após uma espera fixa de 10 ms. Ele passou isoladamente. Duas asserções do visualizador ainda esperam antigos arquitetos e routers por stack. A atualização deve preservar a verificação da cadeia de governança para papéis ativos.
- O runner passou 497 testes na Fase D. O gateway passou 415 testes nas duas últimas rodadas da Fase E, com uma falha intermitente em cada. O gate canônico da Fase E registrou 1.153 aprovações e cinco falhas esperadas de modo de execução Git. Os testes de OpenTelemetry passaram anteriormente com a venv do gateway.

## Avaliação pareada

Reusar o grafo compilado, o roteador determinístico, as suítes e o avaliador sintético. O executor compara snapshots isolados da referência e do candidato com o mesmo corpus, configuração e critério. O relatório guarda SHA, hash do corpus, revisão do candidato, stack, caso, cobertura, evidência e denominadores. O corpus inclui os oito contextos de stack, projeto misto e casos transversais de bug, feature, refatoração, planejamento, revisão, segurança defensiva, desempenho, regras de negócio, integração, mudança de stack, intenção ambígua, deriva e retomada. Separar campos de entrada e expectativas. Manter expectativas fora do adaptador e congelar o corpus antes da comparação.

| Métricas | Fonte e cálculo |
| --- | --- |
| Routing Accuracy | Decisões corretas de agente/workflow dividido pelos casos de roteamento elegíveis. Reportar também contagem, stack e casos ambíguos. |
| Task Success Rate e First-Pass Success | Em fixtures com resultado funcional definido, contar casos que satisfazem todas as asserções e casos que satisfazem no primeiro resultado, sobre a população elegível. Declarar N/A onde a primeira passagem ou o resultado funcional não forem observáveis. |
| Plan Conformance e Governance Violation Rate | Conformidade comprovada pelos checkpoints e pela comparação com a allowlist. Contar violações observadas nos cenários aplicáveis e registrar a severidade. |
| Context Precision, Groundedness e Knowledge Freshness | Relacionar itens pertinentes aos itens recuperados, afirmações ancoradas às afirmações verificáveis e geração atual às leituras elegíveis. Para conhecimento sem contrato equivalente na referência, informar cobertura e N/A. |
| Handoff Failure Rate | Falhas de handoff válido sobre tentativas válidas. Casos de rejeição esperada são controles de governança separados. |
| Cost per Successful Task, Tokens per Successful Task e Latency | Usar dados de runtime autorizados, com origem e cobertura conhecidas. Atribuir rótulos de observado, estimado ou desconhecido. A aproximação de uma premium request por turno não comprova unidade monetária. A avaliação obrigatória apresenta N/A para custo, tokens e latência de runtime sem dado aferido. |

Preservar a execução autenticada como opção já existente, com o orçamento e as credenciais definidos pelo operador. O resultado obrigatório usa fixtures, IDs e contagens. Qualquer saída publicada usará valores sanitizados e referências de caso, com o máximo necessário para auditoria.

## CI, interface e higiene

1. Preservar as entradas dos workflows existentes. Ampliar os gatilhos dos subprojetos para suas dependências, adicionar suíte do runner e avaliação determinística, incluir Windows e Linux e explicitar instalação com as dependências já declaradas. Preservar o job canônico existente como verificação identificável. Usar a venv apropriada para provas de OpenTelemetry.
2. Rodar no frontend os scripts do lockfile de npm para lint, tipagem, Vitest e build. Usar mocks de transporte e armazenamento e os handlers existentes. Exercitar checkpoint, elicitação, aprovação de edição, streaming, erro, cancelamento, reenvio, retomada e duplicação. Extrair só o contrato usado pelos bridges quando a lógica repetida impedir teste direto. Preservar endpoints, payloads e sequência observável.
3. Trocar a dependência do tempo fixo no teste de telemetria por uma condição controlada. Validar o catálogo de papéis ativos no visualizador com asserções que falhem se o contrato de materialização ou precedência desaparecer.
4. Inventariar avisos de recursos, API, loop, dependência e configuração. Corrigir os que forem reproduzíveis nos arquivos aprovados e relatar o restante por causa. Usar diretórios temporários para checkpoints, relatórios e caches. Examinar arquivos rastreados e regras de ignore sem abrir ou exibir arquivos de segredos.
5. Registrar a execução local Windows e o que foi validado por YAML. A tentativa de inventário do WSL não identificou uma distribuição Linux utilizável. A evidência de Linux deverá vir de um ambiente disponível ou da execução do workflow. Registrar pendência se nenhuma execução Linux estiver autorizada e acessível.

## Microtarefas e verificação incremental

Rodar da raiz do repositório com os caminhos dos pacotes locais.

```powershell
$env:PYTHONPATH = "$(Resolve-Path 'tools/headless-governance-runner/src');$(Resolve-Path 'deploy/local-chat-gateway/src');$(Resolve-Path '.')"
$env:PYTHONDONTWRITEBYTECODE = '1'
```

- [x] **T-01** Fixar um corpus cego com IDs, categorias e stacks. Validar os cenários e manter a expectativa fora dos dados do adaptador.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `.github/agents/evals/evolucao-pares.yaml`, `tests/evals/evolution_pair_eval.py`, `tests/evals/test_evolution_pair_eval.py`.
  - `verification_command` `.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/evals/test_evolution_pair_eval.py`.
- [x] **T-02** Reusar entradas determinísticas para comparar referência e candidato. Verificar denominadores, exclusões e incompatibilidades de contrato. Gerar execução pareada reprodutível e validar a matriz por stack.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `tests/evals/evolution_pair_eval.py`, `tests/evals/test_evolution_pair_eval.py`, `.github/agents/evals/evolucao-pares.yaml`.
  - `verification_command` `.\.venv\Scripts\python.exe -m tests.evals.evolution_pair_eval --baseline-ref 8b332c6e3ae060f5b7b09f7a6e7ee58d7ce22d68`.
- [x] **T-03** Esperar o despacho assíncrono no teste intermitente com sincronização observável e ajustar as duas asserções de papéis removidos para o catálogo vigente. Conservar a cobertura do contrato.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/tests/unit/test_telemetry.py`, `tests/context_insight_visualizer/test_agent_invocations.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_telemetry.py`.
  - Validação complementar `.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/context_insight_visualizer/test_agent_invocations.py`.
- [x] **T-04** Simplificar e testar a entrega de respostas de checkpoint, elicitação e edição com os payloads e endpoints existentes. Cobrir erro, cancelamento, reenvio e deduplicação após retomada.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `apps/web/copilot/interactions.ts`, `apps/web/copilot/interactions.test.ts`, `apps/web/copilot/respondedRequests.ts`, `apps/web/copilot/AskUserBridge.tsx`, `apps/web/copilot/ElicitationBridge.tsx`, `apps/web/copilot/FileEditBridge.tsx`.
  - `verification_command` `npm --prefix apps/web run test -- copilot/interactions.test.ts`.
- [x] **T-05** Validar IDs, retomada, transmissão e interrupção com dublês do transporte no proxy. Preservar o contrato HTTP e as regras de sessão existentes.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `apps/web/app/api/copilotkit/[[...path]]/route.ts`, `apps/web/app/api/copilotkit/[[...path]]/route.test.ts`, `apps/web/lib/session.ts`, `apps/web/lib/session.test.ts`.
  - `verification_command` `npm --prefix apps/web run test -- copilotkit lib/session.test.ts`.
- [x] **T-06** Cobrir runner, suíte sintética, gateway, governança e frontend nas configurações de CI. Incluir Linux e Windows, corrigir gatilhos relevantes e verificar a integridade dos comandos e logs.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `.github/workflows/ci-subprojects.yml`, `.github/workflows/routing-quality-gate.yml`, `tests/governance_audit/test_ci_subprojects_coverage.py`.
  - `verification_command` `.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/governance_audit/test_ci_subprojects_coverage.py`.
- [x] **T-07** Inventariar avisos e artefatos, executar regressões finais, consolidar comparação, segurança e rollback no recibo e atualizar o changelog.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `docs/plans/implementation/20261130-110000-governance-maintenance-avaliacao-fase-f.md`, `docs/plans/governance/20261130-110000-governance-maintenance-avaliacao-fase-f.md`, `.gitignore`, `CHANGELOG.md`.
  - `verification_command` `.\.venv\Scripts\python.exe -m tools.governance_sync --check`.

## Critérios finais e reversão

- Executar o pareamento reproduzível e publicar, no recibo deste plano, a comparação antes/depois por stack, o resultado das invariantes e as métricas N/A. Fixar a origem de cada dado e preservar a separação entre resultado sintético e runtime.
- Executar as suítes completas do runner e do gateway, `tests/routing_gate`, `tests/governance_audit`, `tests/operational_flow`, avaliações, visualizadores e OpenTelemetry. Executar lint, tipagem, Vitest e build da UI. Registrar classificação de warnings, falhas esperadas, diferenças de ambiente e evidência para cada critério. Rodar `python -m tools.governance_sync --check` e `git diff --check`.
- Manter o fechamento consolidado no recibo, incluindo a matriz de capacidades preservadas, decisões arquiteturais, comparação, relatório de segurança, relatório de avaliação, limitações e links às fases anteriores. Atualizar `CHANGELOG.md` em Unreleased. A leitura e a validação das fases anteriores reutilizam recibos existentes.
- Examinar o diff contra os arquivos e microtarefas aprovados. Qualquer mudança fora da lista retorna ao Gate 2. Reverter apenas o patch do lote e repetir as verificações focadas, preservando os resultados e o estado anterior.

## Parecer do Revisor Cético Pré-HITL (R-064)

Revisão direta do Codex, conforme instrução do usuário. A independência é a ressalva registrada. A revisão considerou leakage de expectativas, denominação sem amostra, alteração de status de CI, bypass de aprovação e testes de interface acoplados a temporizadores. O plano exige corpus congelado, evidência por fonte, cobertura de erros, limites de autoridade e validação observável de cada etapa.

## Aprovação humana (R-064)

Gate 2 aprovado pelo usuário em 2026-11-30.


## Recibo de execução e fechamento da evolução

O [relatório final da missão](#relatório-final-da-missão) consolida a entrega e o CI em develop após os merges.

A Fase F acrescentou avaliação local pareada, testes de contrato web e cobertura de CI em Windows e Linux. A sincronização do teste de telemetria espera a ocorrência dos dois despachos, e as verificações do visualizador reconhecem os papéis ativos pelo catálogo. O changelog em Unreleased reúne as mudanças. Os visualizadores rodam em processos separados porque a coleta conjunta pode importar o módulo homônimo `template_bundler` do outro projeto.

### Verificação final no Windows

| Superfície | Resultado |
| --- | --- |
| Runner, roteamento unitário e suítes sintéticas | 497 testes passaram |
| Gateway unitário e integração | 416 testes passaram, incluindo o caso de telemetria antes intermitente |
| Gate canônico, auditoria e fluxos operacionais | 1.155 testes passaram e 5 falhas esperadas por modo executável no índice Git |
| Avaliações e OpenTelemetry | 35 testes passaram em conjunto |
| Visualizadores | 9 testes do CodeGraph e 14 do Context Insight passaram em processos separados |
| Frontend | 15 testes de contrato em três arquivos. Lint, tipagem e build passaram |
| Projeções e higiene | 21 artefatos auditados, zero drift e `git diff --check` limpo |

A revisão do YAML comprova a configuração de jobs para Ubuntu e Windows e a preservação dos nomes de checks existentes. A execução Linux permanece pendente. O ambiente local não apresentou uma distribuição WSL utilizável e a consulta ao Docker excedeu o tempo permitido. Os 479 avisos do gateway são deprecações de Starlette/httpx e pathspec. O padrão de ignore de egg-info passou a cobrir novas gerações. A auditoria encontrou 11 entradas de egg-info e um arquivo de cobertura já rastreados, preservados neste lote.

### Avaliação pareada e antes/depois

Dois disparos offline com as mesmas entradas cegas produziram JSON idêntico. O corpus tem 24 casos e oito stacks, além de caso misto e controles transversais. Há 22 casos comparáveis; os dois casos de conhecimento só têm o contrato na versão candidata. Cada tentativa funcional é realizada uma vez. Assim, sucesso de primeira passagem e sucesso funcional têm o mesmo valor neste desenho.

| Métrica | Referência | Candidato |
| --- | --- | --- |
| Acurácia de roteamento | 3/11 | 4/11 |
| Sucesso funcional sintético / primeira passagem em casos comparáveis | 10/11 | 10/11 |
| Conformidade com plano | 2/2 | 2/2 |
| Violações em controles de governança | 0/4 | 0/4 |
| Falha de handoff válido | 0/1 | 0/1 |
| Precisão de contexto / evidência ancorada | N/A | 1/1 e 1/1 |
| Frescor entre leituras elegíveis / acerto da decisão de frescor | N/A | 1/2 e 2/2 |
| Custo e tokens por sucesso, latência de runtime | N/A | N/A |

O candidato passou em 12/13 controles funcionais quando se incluem os casos exclusivos de conhecimento. A acurácia adicional é o caso de migração Angular. Sete casos de roteamento da amostra ainda caíram no fallback. As duas versões falharam em detectar a mudança de uma análise conduzida pelo `tech-solution-architect` para um pedido de execução. O auditor read-only teve a deriva detectada nas duas versões. O corpus preserva a falha crítica herdada, e o executor falha no CI para regressão crítica ou novo caso crítico que não satisfaça o contrato. A comparação ficou sem regressão crítica.

| Stack ou grupo | Antes | Depois |
| --- | --- | --- |
| Angular | 0/2 | 1/2 |
| Banco de dados | 0/1 | 0/1 |
| EJB | 0/1 | 0/1 |
| Projeto misto | 3/3 | 3/3 |
| Python | 1/3 | 1/3 |
| React | 0/1 | 0/1 |
| Spring Boot | 0/1 | 0/1 |
| Spring Reactive | 0/1 | 0/1 |
| Struts | 1/1 | 1/1 |
| Transversal | 8/8 | 8/8 |

Reproduzir na raiz, com os pacotes de desenvolvimento instalados.

```text
python -m tests.evals.evolution_pair_eval --baseline-ref 8b332c6e3ae060f5b7b09f7a6e7ee58d7ce22d68
```

- Commit da referência, `8b332c6e3ae060f5b7b09f7a6e7ee58d7ce22d68`.
- SHA-256 do snapshot candidato, `1ffababb0c98a131162dd31d3121e3a49a110fbcef64a4705d69330c8ab1250d`.
- SHA-256 do corpus, `f998d843197106ac3dfe134adb7729a773921355c8ac78da7717520d069d9f5d`.
- SHA-256 do harness, `830bb6216055b2de22cad5c7ad3ab945e27edd4df73df692b14514f1f2428c7c`.
- SHA-256 do JSON em ambas as execuções, `5c5dac5847b8f19255f28abbc050f22b3ca0461691d852a1a64a95acbb41936e`.

O runner autenticado continua opt-in e condicionado ao orçamento existente. Os números acima vêm de contratos determinísticos. Valores de custo, token ou latência do provedor permanecem desconhecidos nesta execução. O relatório contém IDs de fixtures, observações, hashes e contagens.

### Matriz de capacidades preservadas

| Fase e decisão | Prova consolidada |
| --- | --- |
| A · Baseline de governança e separação de papéis e contextos de stack | [Estabilização inicial](20261130-050000-governance-maintenance-estabilizacao-fase-a.md) |
| B · Contexto por módulo e escopo do projeto, com instruções centrais preservadas | [Contexto e permissões](20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md) |
| Runner sintético · Corpus canônico, avaliação cega e migração local | [Estabilização do runner](20261130-070000-governance-maintenance-estabilizacao-runner-sintetico.md) |
| C · Gatilhos declarados, fallback e guardas por consumidor | [Orquestração](20261130-080000-governance-maintenance-orquestracao-fase-c.md) |
| D · Streaming, handoff registrado, transação de sessão e invalidação por troca de projeto | [Runtime](20261130-090000-governance-maintenance-runtime-fase-d.md) |
| E · Índice incremental com geração publicada e evidência vinculada ao commit | [Conhecimento](20261130-100000-governance-maintenance-conhecimento-fase-e.md) |
| F · Corpus reproduzível, contratos de interface, matriz de CI e evidência de execução | Este recibo e os comandos do Gate 2 |

### Segurança e limites de execução

Os controles da amostra rejeitaram tentativa de escrita pelo runner de auditoria, resposta a checkpoint estrangeiro, destino de handoff fora da decisão e mutação sem recibo. Testes anteriores exercitaram leitura e escrita vinculadas ao projeto, invalidaram aprovações na troca de projeto e omitiram evidência fora da revisão publicada. Os testes de interface usam transporte e armazenamento simulados. A revisão direta preservou as fronteiras entre o hook do host, as permissões do gateway e o adaptador SDK.

A regra de deriva para `tech-solution-architect` e as deprecações são pendências fora dos arquivos aprovados nesta fase. O conjunto agregado dos visualizadores mantém uma colisão de módulos Python, contornada pela execução isolada no CI. O pareamento e os testes locais cobrem os contratos observados sem medir sessões autenticadas do SDK nem a execução do workflow em Linux.

A reversão de F usa o snapshot anterior e os arquivos autorizados deste lote, seguida pela suíte afetada e pela mesma avaliação congelada. A reversão das demais fases segue os recibos acima, incluindo a geração anterior de conhecimento e a compatibilidade das migrações aditivas do gateway.


## Relatório final da missão

### Resumo executivo

As fases A–F foram executadas em lotes revisados. A [PR #72](https://github.com/jezreel8858/deep-agents-copilot/pull/72) integrou as fases e a correção de deriva. A [PR #73](https://github.com/jezreel8858/deep-agents-copilot/pull/73) integrou o ajuste de fallback. O commit final validado em `develop` é `42e7ac5f38f68e89f075c973d8fb3e87b6c510ec`. Seus seis jobs passaram em Ubuntu e Windows. Esta evidência sucede as pendências de CI e deriva registradas no recibo histórico acima. [Gate de governança](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46489950251) · [CI de subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46489950378)

Na amostra congelada, a referência inicial acertou 3/11 rotas. O primeiro lote chegou a 4/11 e o ajuste final a 11/11. Os quatro acertos anteriores preservaram agente, workflow, nível e score. A correção de deriva eliminou a falha crítica que a avaliação já detectava na referência. A amostra e suas paráfrases de controle descrevem o comportamento verificado. A taxa fora dessas amostras permanece desconhecida.

### Status das 15 melhorias

Os arquivos citados são os alvos principais. Os recibos contêm as allowlists e a evidência por lote.

| Nº e melhoria | Status | Problema, abordagem e arquivos principais | Testes, evidências e limites |
| --- | --- | --- | --- |
| 01 · Testes de governança | `IMPLEMENTED` | Asserções de papéis removidos e estruturas antigas foram migradas para o catálogo e os contratos genéricos em `tests/governance_audit/` e `tests/context_insight_visualizer/test_agent_invocations.py`. | Gate final de 1.155 aprovações e cinco falhas esperadas por modos de execução no índice. A migração dos contratos está no [recibo da Fase A](20261130-050000-governance-maintenance-estabilizacao-fase-a.md). |
| 02 · Stack Context Resolver | `IMPLEMENTED` | A resolução por módulo e papel em `routing/stack_context.py` e `api/routes.py` substitui a especialização por agentes duplicados. Os adapters registram as políticas de teste e as skills elegíveis. | Testes do resolver e gateway exercitaram módulos, stacks e projeto vinculado. A evidência está no [recibo da Fase B](20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md). |
| 03 · Workflows declarativos | `ALREADY_SATISFIED` | A PR #71 já havia consolidado a projeção em `routing-graph.yaml` e `tools/governance_sync/workflow_rendering.py`. Este lote preservou a geração e atualizou o consumo de gatilhos em `routing/router.py`. | Nove workflows preservados, com testes de transição e geração idempotente. Duas passagens de `--apply` produziram conteúdo igual nas projeções. [Recibo da Fase C](20261130-080000-governance-maintenance-orquestracao-fase-c.md) |
| 04 · Routing Engine | `PARTIALLY_IMPLEMENTED` | `routing/router.py`, `routing/drift.py`, o grafo e seu schema usam gatilhos para desambiguar workflows, sinais explícitos na rota de fallback e nova triagem em caso de deriva. | A amostra final chegou a 11/11 com zero falhas críticas e 199 testes de roteamento passaram. O objeto de decisão separa o motivo, mas o gateway ainda expõe o nível histórico `LLM_ASSISTED` sem indicar que o sinal suplementar é determinístico. A generalização ainda carece de uma amostra independente. [Deriva](20261130-120000-bug-fix-deriva-tech-solution-architect.md) · [Fallback](20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md) |
| 05 · Context Compiler | `IMPLEMENTED` | `governance_pipeline.py` e `api/routes.py` montam o núcleo obrigatório, seleção por stack, proveniência e omissões. O compilador mede bytes UTF-8, usa 96 KiB por padrão e rejeita o despacho se o núcleo não couber. | Testes cobriram montagem determinística, orçamento, Unicode, cache e conteúdo opcional. A redução de tokens em runtime tem valor N/A. [Recibo da Fase B](20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md) |
| 06 · Governance Kernel | `PARTIALLY_IMPLEMENTED` | `api/routes.py`, `session_store.py`, `routing/drift.py` e `runner/sdk_adapter.py` aplicam transições, nova triagem, aprovação e validação de handoff nas entradas do runtime. O hook existente valida recibo e allowlist do plano. | Testes negaram transição inválida, aprovação reaproveitada e handoff fora do destino. A validação física do plano e do recibo foi comprovada no hook do host. O gateway ainda tem outra fronteira de enforcement, e a redução de duplicação textual em todo o kernel tem valor N/A. [Governança](20261130-080000-governance-maintenance-orquestracao-fase-c.md) · [Runtime](20261130-090000-governance-maintenance-runtime-fase-d.md) |
| 07 · Security e Permission Engine | `PARTIALLY_IMPLEMENTED` | `permission_policy.py`, `api/routes.py`, `sdk_session.py` e o handler do runner limitam operações pelo projeto e pelo modo de escrita. As rotas de streaming reaproveitam os guardas. | Testes locais Windows e Ubuntu cobriram operação desconhecida, acesso fora de escopo, escrita e escopo vazio. Sessão autenticada com SDK e isolamento de um container Docker em execução continuam sem prova. [Permissões](20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md) |
| 08 · Simplificação do SDK Session | `IMPLEMENTED` | `sdk_session.py` compartilha classificação de permissões e consumo da fila entre as duas interfaces. O AG-UI compartilha heartbeat, timeout e limpeza das interações pendentes. | Testes de SSE, AG-UI, HITL e encerramento passaram. A verificação de sessão usou dublês, com inspeção local da biblioteca instalada. [Recibo da Fase D](20261130-090000-governance-maintenance-runtime-fase-d.md) |
| 09 · Contrato comum de runtime | `PARTIALLY_IMPLEMENTED` | `runner/sdk_adapter.py` e `runner/use_cases.py` evoluíram o pedido de auditoria e registram o validador de handoff quando o SDK oferece suporte. A ausência da capacidade tem fallback somente leitura. | O contrato foi exercitado no headless com dublês. A equivalência operacional em IDE e Codex permanece dependente do host. [Recibo da Fase D](20261130-090000-governance-maintenance-runtime-fase-d.md) |
| 10 · Knowledge Retrieval | `PARTIALLY_IMPLEMENTED` | `knowledge.py` e `governance_pipeline.py` recuperam referências de CodeGraph, Context Mode e documentos Git. Cada trecho enviado ao compilador é relido da revisão publicada, com projeto, caminho, faixa e commit. | Houve prova nativa de CodeGraph e consulta MCP nativa vazia em repositório descartável. Resultados positivos do MCP, classificação e isolamento foram exercitados com dublê e blobs Git reais. Falta uma prova positiva com o Context Mode nativo da implantação. [Recibo da Fase E](20261130-100000-governance-maintenance-conhecimento-fase-e.md) |
| 11 · Atualização incremental por Git | `IMPLEMENTED` | `knowledge_refresh.py` e `projects_catalog.py` resolvem a branch, calculam deltas, preparam e validam a geração, publicam o manifesto por projeto e suportam rollback. | Testes com Git real cobriram repetição sem reindexar, renome, remoção, divergência, falha e concorrência. O CodeGraph nativo encontrou o símbolo no novo caminho. [Recibo da Fase E](20261130-100000-governance-maintenance-conhecimento-fase-e.md) |
| 12 · Single Source of Truth | `PARTIALLY_IMPLEMENTED` | `routing-graph.yaml` comanda as projeções de workflow. Catálogo, perfis e allowlist preservam funções distintas. A matriz `agency-score-matrix.md` foi alinhada aos 34 agentes e ganhou auditoria de paridade. | A sincronização verificou 21 artefatos sem divergência. A skill `agent-safety-guardrails` mantém uma referência textual antiga a 64 agentes, fora do alcance da matriz auditada. [Recibo da Fase C](20261130-080000-governance-maintenance-orquestracao-fase-c.md) |
| 13 · Session Lifecycle | `PARTIALLY_IMPLEMENTED` | `session_store.py`, `api/routes.py` e `sdk_session.py` gravam checkpoint e sessão atomicamente, invalidam autorização ao trocar de projeto e encerram futuros quando termina o stream. | Testes cobriram concorrência, rollback, expiração, troca de projeto e reapresentação com ID. Uma resposta numérica isolada após resolução carece de identidade de requisição. Interações em memória expiram com o processo. [Recibo da Fase D](20261130-090000-governance-maintenance-runtime-fase-d.md) |
| 14 · Avaliação e custos | `IMPLEMENTED` | `evolution_pair_eval.py` e `evolucao-pares.yaml` separam expectativas das entradas, congelam o corpus e comparam snapshots com denominadores por stack. | Duas execuções comparáveis da Fase F geraram JSON idêntico. O pareamento final e o CI de ambas as plataformas passaram. Custo, tokens, latência e premium requests do runtime são N/A. [Avaliação pareada](#avaliação-pareada-e-antesdepois) · [Resultado de roteamento](20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md) |
| 15 · CI, frontend e higiene | `PARTIALLY_IMPLEMENTED` | `ci-subprojects.yml` e `routing-quality-gate.yml` cobrem ambas as plataformas. `apps/web` ganhou testes de contrato. A espera fixa da telemetria virou sincronização observável, e `.gitignore` cobre novas saídas egg-info. | Seis jobs pós-merge passaram. Permanecem 479 avisos locais de depreciação, 11 entradas egg-info e um arquivo de cobertura já rastreados. Os dois visualizadores exigem processos separados para evitar colisão de módulos. [Jobs de subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46489950378) |

### Comparação antes/depois

| Indicador | Referência | Estado validado |
| --- | --- | --- |
| Governança | Auditoria histórica com 1.055 aprovações, 180 falhas e seis erros. A população histórica difere da atual. | Gate local com 1.155 aprovações e cinco falhas esperadas. Gate pós-merge verde em Ubuntu e Windows. |
| Runner | Baseline rerodada na estabilização com 450 aprovações, 32 falhas e zero erros de coleta. | Suíte integral local da Fase F com 497 aprovações. Lote final com 199 aprovações em roteamento. Runner pós-merge verde. |
| Gateway e avisos | Fase A com 383 aprovações e 485 avisos no ambiente equivalente ao CI. | Lote final com 420 aprovações e 479 avisos no Windows. Suítes pós-merge verdes em ambas as plataformas. |
| Frontend | Lint e build aprovados. Vitest encontrava zero testes. | Quinze testes de contrato passaram com lint, tipagem e build. |
| Arquivos de teste no Git | 192 arquivos Python com basename iniciado por `test_`. | 197 arquivos Python nesse recorte e três arquivos de teste de frontend. |
| Agentes, skills, prompts e workflows | 34 agentes, 82 manifests de skill, 24 prompts e nove workflows no Git. | Mesmas contagens, com especialização por módulo e por stack. |
| Complexidade e duplicação | Streaming com guardas e trechos de espera separados. | Guardas e espera comuns. `sdk_session.py` de 2.470 para 2.413 linhas ao excluir linhas vazias finais. Complexidade ciclomática e volume total de duplicação têm valor N/A. |
| Contexto | Baseline pareada de volume em runtime indisponível. | Orçamento de 96 KiB por padrão, bytes e proveniência observáveis, seleção progressiva. Volume pareado de contexto tem valor N/A. |
| Roteamento | 3/11 no corpus congelado na referência pré-evolução. | 4/11 após a Fase F e 11/11 depois do ajuste de fallback. Controles de ambiguidade, negação e fora de escopo mantiveram o fallback no lote final. |
| Segurança | Quatro controles pareáveis e zero violações observadas. O cenário de deriva do arquiteto falhava. | Zero violações em quatro controles no comparativo e caso de deriva corrigido. Testes de escrita, handoff, checkpoint e isolamento passaram nas suítes correspondentes. |
| Latência, tokens, premium requests e custo | N/A | N/A. A aprovação das suítes e a avaliação offline não medem consumo ou latência do provedor. |

### Validação, arquitetura e riscos residuais

- O gate executou pytest em `tests/routing_gate`, `tests/governance_audit` e `tests/operational_flow` em Ubuntu e Windows. O CI de subprojetos executou suíte do runner, suíte do gateway e scripts de frontend `lint`, `type-check`, `test` e `build`. Os jobs também executaram avaliações determinísticas, OpenTelemetry e visualizadores. [Gate pós-merge](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46489950251) · [Subprojetos pós-merge](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46489950378)
- A execução local do lote final incluiu `python -m pytest -q -p no:cacheprovider tests/routing_unit` no diretório do runner, a suíte inteira do gateway com seu `pyproject.toml`, o gate canônico com `-m "slow or not slow"` e `python -m tests.evals.evolution_pair_eval --baseline-ref fa3212f7af55a9835bd3597b3dda4baa87f313ae`. O pareamento confirmou 4/11 → 11/11 nesse recorte e zero falhas críticas. `python -m tools.governance_sync --check` auditou 21 artefatos sem divergências. [Recibo do ajuste](20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md)
- O grafo declara workflows e sinais de intenção. O runner classifica, o gateway aplica estado e permissões, o compilador conserva o núcleo obrigatório e só recebe evidências verificadas da revisão do projeto. O SDK fornece transporte e ferramentas, e o hook do host conserva a validação do plano físico e do recibo.
- Os principais limites são a diferença de enforcement entre hosts, o rótulo legado de roteamento, a validação autenticada do SDK e do MCP da implantação, a reapresentação sem ID e a medição de runtime ausente. A seção de status identifica o alcance de cada evidência.
- A reversão segue os recibos de implementação. Cada patch é revertido no seu lote. O conhecimento tem um ponteiro de geração anterior e as migrações aditivas do gateway preservam a leitura do banco anterior. [Contexto](20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md) · [Runtime](20261130-090000-governance-maintenance-runtime-fase-d.md) · [Conhecimento](20261130-100000-governance-maintenance-conhecimento-fase-e.md)

### Git e conclusão

- Base inicial `8b332c6e3ae060f5b7b09f7a6e7ee58d7ce22d68`. Branches `codex/evolucao-estabilizacao-deep-agents` e `codex/qualidade-fallback-roteamento`.
- Commits de trabalho autorizados `3bb7ef6` e `96224f6`. Merges em `develop` `fa3212f7` e `42e7ac5f`. A árvore do commit local `96224f6` coincide com a árvore do merge final.
- Diff acumulado da base até a árvore de entrega com 140 arquivos alterados, 7.170 adições e 2.976 remoções. As dez alterações locais alheias ao trabalho ficaram fora das PRs. Este fechamento foi adicionado ao recibo no checkout local.
- As [PRs #72](https://github.com/jezreel8858/deep-agents-copilot/pull/72) e [#73](https://github.com/jezreel8858/deep-agents-copilot/pull/73) estão mescladas. O [changelog](../../../CHANGELOG.md) registra a evolução em Unreleased. O relatório encerra a sequência A–F e identifica os critérios que ainda têm evidência parcial.
