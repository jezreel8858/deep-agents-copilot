---
title: Governance Receipt — Onda única de desempenho e execução determinística
plan_type: implementation
status: APPROVED
approved: true
author: '@codex'
tier: full
created_at: '2026-12-05'
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
session_id: sess-governance-receipt-performance
workflow_trace_id: wf-20261205-receipt-performance
baseline_commit: 16ae39bafa96ea96b9707ed7dda66d3bab1926da
review_verdict: PENDING
review_tier1: PENDING
review_rounds: 0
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
parent_plan_ref: 'N/A — plano raiz'
related-planning-doc: 'N/A — plano raiz'
plan_ref: 'docs/plans/implementation/20261205-002120-governance-maintenance-governance-receipt-onda-unica.md'
rollback_plan: Suspender novas reservas, reconciliar tentativas, drenar o transporte novo e reverter os incrementos em ordem inversa após validar a compatibilidade do estado.
allowed_files:
  - tools/benchmarks/governance_receipt.py
  - tools/hooks/receipt_mcp.js
  - tools/hooks/receipt_runtime_worker.py
  - tools/headless-governance-runner/src/governance_runner/routing/graph_policy.py
  - tools/headless-governance-runner/src/governance_runner/execution_profile.py
  - tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py
  - deploy/local-chat-gateway/src/local_chat_gateway/session_store.py
  - deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
  - deploy/local-chat-gateway/tests/integration/test_session_store.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
  - .github/agents/agent-root.agent.md
  - .github/agents/agent-router.agent.md
  - .github/skills/agent-contracts/references/dispatch-envelope-schema.yaml
  - .github/skills/handoff-governance/references/perfis-execucao-ide.md
  - tests/operational_flow/test_governance_receipt_benchmark.py
  - tests/operational_flow/test_stop_hook_receipt_validator.py
  - docs/architecture/governance-receipt-baseline.md
  - docs/architecture/governance-receipt-runtime-adr.md
  - docs/architecture/governance-receipt-runbook.md
  - tools/headless-governance-runner/src/governance_runner/routing/stack_context.py
  - tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
  - tools/headless-governance-runner/tests/routing_unit/test_stack_context.py
  - tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
  - .github/agents/workflows/invariantes-e-protocolos.md
  - .github/skills/technical-context-resolution/references/verificacao-por-stack.md
  - tests/governance_audit/test_agent_root_contract.py
  - tests/governance_audit/test_router_agents.py
---

# Governance Receipt — Onda única

## Escopo e linhagem

Executar o WORKFLOW-GOVERNANCE-MAINTENANCE em uma onda, com medição antes de mudanças funcionais e verificações entre incrementos. Este rascunho consolida o planejamento macro e o plano de benchmark de 5 de dezembro de 2026. A referência inicial é `develop` em `16ae39bafa96ea96b9707ed7dda66d3bab1926da`.

O [plano de execução determinística de 4 de dezembro](../governance/20261204-232842-governance-maintenance-deterministic-execution-governance.md) e seu [plano técnico](20261204-232842-governance-maintenance-governance-receipt-onda-1.md) continuam como insumos históricos. Molde, identidade e progressão entram no ponto de controle 2. Gates e encerramento entram nos pontos 2 e 4. Os mecanismos atuais de execução são insumos de compatibilidade. Retenção e auditoria entram nos pontos 1, 2 e 4. Fingerprint, runtime e cache entram nos pontos 1 e 3. Os merges #102 (`ce894fd`), #103 (`a5928f9`) e #113 (`d6024e8`) já entregaram incrementos de enforcement, comunicação e Graph-First. Os commits `9d087c8`, `50fe1a9` e `16ae39b` já entregam molde/YAML consultável e proteção do tamanho do root. Verificar o diff antes de acrescentar controles nas mesmas fronteiras.

## Mapa do caminho atual

| Chamada ou evento | Caminho e motivo | Trabalho a medir |
| --- | --- | --- |
| `initialize`, `tools/list` | Fachada stdio Node. O fingerprint inicial já leu arquivos antes de responder. | Cold do processo até initialize; list no processo inicializado. |
| `assess_execution_profile` | Router solicita perfil. Classificador síncrono, compilação de pipeline e projeção no caminho com workflow. O caminho consultivo sem workflow é menor. A resposta inclui `profile_note` e pode conter `next_dispatch`. | Subprocessos e duração por ação; tamanho da resposta e auditoria. |
| `resolve_target_project` | Consulta registro e, quando há binding/trace, pode projetar etapa, conferir binding e preparar contexto. | Separar listagem, seleção, revalidação e Graph-First. Comparar acessos ao mesmo registro por operação lógica. |
| `validate_step_receipt(dispatch_query)` | Root consulta antes do despacho. A fachada revalida revisão, binding e fingerprint, projeta via Python e monta `receipt_template` e `receipt_yaml`. Retorna `can_invoke: false`. | Identificar consultas com mesma etapa e dependências. Deduplicar projeção somente com identidade e frescor verificáveis. |
| `validate_step_receipt(evidence_page)` | Projeção seletiva de evidência Graph-First para etapa/offset. | Separar paginação legítima e contagem ordinária; testar snapshot obsoleto. |
| `validate_step_receipt` completo | Verifica recibo e consulta política quando aplicável; sucesso e replay compatível podem reprojetar a etapa seguinte. Fim do pipeline e erros têm caminhos distintos. | Desagregar sucesso, erro, replay, replanejamento e última etapa. |
| `validate_advisory_receipt` | Validação consultiva com perfil registrado. | Caminho de referência para Q&A. |
| Reconferência FAST | O root reconfere FAST com evidência de mutação. Pode replanejar. | Contar à parte; retirar apenas com controle mecânico equivalente. |

Âncoras: [MCP](../../../tools/hooks/receipt_mcp.js#L325), [projeção](../../../tools/hooks/receipt_mcp.js#L725), [validação e replay](../../../tools/hooks/receipt_mcp.js#L929), [protocolo do root](../../../.github/agents/agent-root.agent.md#L19), [classificação pelo router](../../../.github/agents/agent-router.agent.md#L96).

A redundância de transporte é confirmada para o início do workflow e está estruturalmente presente entre etapas: o MCP projeta e o root volta a pedir a projeção com o molde. O protocolo ordinário prescreve duas chamadas root↔MCP por etapa (consulta e recibo), além da avaliação inicial do router e das exceções. A meta de redução de 50% deve ser calculada sobre os fluxos realmente fragmentados, com denominador explícito. Bloqueio do event loop por `spawnSync` é estrutural. A duração da chamada síncrona inclui criação, inicialização, imports, política e transporte; o ranking dessas parcelas e o impacto sob concorrência continuam em aberto. Os dois formatos de molde são duplicação de representação na interface; antes de compactar, medir bytes e preservar os clientes YAML. Fingerprint com leitura síncrona, binding recarregado e auditoria síncrona merecem medição. A busca no checkout não localizou harness específico de receipt. Reusar as fixtures stdio da [suíte existente](../../../tests/operational_flow/test_stop_hook_receipt_validator.py) e verificar novamente a existência de runner genérico antes de criar infraestrutura.

## Sondagem stdio na baseline

Windows `10.0.19045` x64, Node `24.15.0`, Python `3.12.4`, commit `16ae39b`. Cinco processos Node iniciados em sequência; cada um fez initialize, list, Q&A, avaliação de `WORKFLOW-PROMPT-SYNTHESIS` com escopo conceitual e duas consultas da mesma etapa. Mediu-se RTT monotônico até a linha de resposta e o tempo de `spawnSync` por um wrapper temporário, com trilha em diretório temporário. Cada consulta devolveu YAML, a etapa já projetada e `can_invoke: false`. Para amostras pares, a tabela usa a observação central superior. Bytes são da linha de resposta sem delimitador.

| Operação | n | RTT central (ms) | Subprocessos por chamada | Tempo síncrono central (ms) | Bytes centrais de resposta |
| --- | ---: | ---: | ---: | ---: | ---: |
| Spawn Node até initialize | 5 | 120,0 | 0 | 0 | 243 |
| tools/list | 5 | 0,9 | 0 | 0 | 8.606 |
| Assess Q&A | 5 | 300,1 | 1 | 295,1 | 587 |
| Assess com workflow | 5 | 1.099,3 | 3 | 1.080,6 | 2.753 |
| dispatch_query | 10 | 329,5 | 1 | 323,9 | 2.083 |

O tempo em subprocessos domina os três caminhos medidos. A sondagem não separa startup Python, imports e política, e roda em série com instrumentação. As primeiras chamadas de cada operação e as consultas repetidas estão misturadas. Serve para priorizar a decomposição da medição inicial, sem sustentar p95/p99, throughput, claims de ganho, fator por host ou decisão definitiva sobre worker.

## Arquitetura mínima e alternativas de runtime

O Node conserva stdio JSON-RPC e a compatibilidade com clientes legados. As responsabilidades conceituais são adapter, lifecycle de etapa, envelope, estado de execução, política compartilhada (risco, compilação, receipt, Graph-First, conformidade de plano e skills), entrega progressiva, adapter de runtime, cache, observabilidade e harness. Reusar as abstrações existentes conforme sua responsabilidade. O Python compartilhado conserva as decisões de política. Começar com um construtor de envelope candidato para avaliação, conclusão e consulta explícita, usando a mesma projeção normalizada. Evitar alterar a semântica dos recibos ou mover o gate ao consolidar a entrega do YAML. Normalizar dados comuns uma vez por operação e paginar evidência; hidratar skills progressivamente por agente, modo e fase, com requisitos resolvidos mecanicamente e prova de entrega observada pelo host. O consumo do envelope depende de identidade, revisão e evidência atual. Um envelope candidato pode orientar leitura e preparação. Preparação e reserva dependem do contexto atual; a execução do despacho segue os controles do host.

No ponto de controle 2, introduzir as operações internas `prepare_step` e `complete_step`, envelope e resultado versionados e uma autoridade de transição por trace. A transação governa a tentativa da etapa. O proprietário preserva estados concluídos, confirma CAS e coordena a retomada. As ferramentas continuam sob os controles vigentes dos hosts, incluindo o mecanismo de escrita do [Gateway](../../../deploy/local-chat-gateway/src/local_chat_gateway/session_store.py).

| Alternativa para decisão na ponto de controle 3 | Benefício | Limite e condição de decisão |
| --- | --- | --- |
| A. Chamadas atuais otimizadas | Menor mudança operacional; serve de controle. | Mantém inicializações e interrupções síncronas enquanto esse caminho existir. |
| B. Uma invocação Python por operação lógica | Reusa política e reduz inicializações com superfície operacional pequena. Execução assíncrona pode reduzir bloqueio Node. | Preserva custo de inicialização por operação; medir paridade e latência sob concorrência. |
| C. Um worker Python persistente e local | Amortiza imports e startup no caminho aquecido. | Exige framing versionado, IDs, stdout reservado, stderr diagnóstico, limites, backpressure, cancelamento, shutdown, reconciliação e prevenção de órfãos. Preservar `DAC_PYTHON`; nenhum replay automático após efeito incerto. |
| D. Integração direta Python em hosts que já o executam | Dispensa fronteira stdio onde runner/Gateway a dispensam. | Só vale se usar a mesma política e corpus diferencial. Uma troca global de adapter teria custo de migração maior. |

Decisão provisória: medir A e prototipar B antes de escolher C. Adotar C somente com ganho relevante sobre B, paridade observada e recuperação segura em falhas. A ADR definitiva registra os números, custos operacionais, critérios de restart e rollback. O cache fica para o ponto de controle 3: chave por versão de contrato/implementação e dependências efetivas (revisão, geração do grafo, binding, política/plano, catálogo, skill/capability e contexto técnico conforme aplicável), isolamento por workspace/trace quando cabível, limites, invalidação e comportamento fail-closed. Autorização deve ser verificada quando consumida.

## Estratégia de benchmark

Reusar o corpus stdio existente e pesquisar infraestrutura genérica antes de criar o harness. O runner proposto terá os parâmetros `--suite kernel|mcp|llm`, `--samples`, `--repetitions` e `--output` para reproduzir a coleta com a configuração publicada. Usar apenas biblioteca padrão e dependências atuais. Isolar os dados em temporários explícitos, comparar amostras instrumentadas e sem sondas, e registrar no relatório a versão do corpus e o comando exato. A mesma sequência de fixtures e as mesmas condições devem ser usadas para o benchmark final. Configurações ou resultados que o host não exporta são lacunas documentadas.

| Tarefa | Verificação e saída |
| --- | --- |
| 01. Congelar referência | Registrar commit, OS/hardware, versões Node/Python, host, configuração, fixture e seed, concorrência, condições ambientais e versões do corpus. Usar relógio monotônico e isolar cópia de fixtures, cache e audit em temporários. |
| 02. Kernel isolado | Medir Python vazio, imports representativos e política com fixtures; distinguir startup/imports de avaliação, projeção, resolução técnica, leitura/parsing, hashing, serialização e auditoria. Usar medição observada ou marcar parcela como indisponível. Não inferir a decomposição somando subtrações entre cenários diferentes. |
| 03. MCP stdio ponta a ponta | Medir spawn→initialize, tools/list, RTT por ação, fila e loop lag, invocações Python, bytes por direção, RSS Node e processos Python (quando suportado) e estado de cache quando aplicável. Correlacionar request/response e validar resposta e efeito esperado antes de aceitar a amostra. Registrar tempo, contagem, classe de operação, outcome e fonte da observação, sem payload bruto. |
| 04. Corpus | Q&A; Bug Fix FAST/STANDARD/STRICT; Feature Development; Governance Maintenance; Technical Analysis; binding registrado, multi-módulo, Angular, backend Python e Java; Graph-First e skills em várias fases; replanejamento, retomada, recibo inválido, duplicado e conflitante; concorrência entre traces e disputa no mesmo trace. Combinar dimensões em fixtures quando houver rastreabilidade. Usar somente dados sintéticos e separar tempos de serviço, validação e cenários deliberadamente recusados. |
| 05. Medições e relatório | Priorizar Windows; ensaiar portabilidade em Linux/macOS e marcar hosts indisponíveis. Por cenário e regime, começar com 5 repetições de pelo menos 100 observações válidas para warm e 100 processos novos no total para cold; para estimar p99 com confiança, aumentar a amostra ou declarar baixa precisão. Declarar aquecimento e registrar falhas, resets, concorrência, regra de quantis, variância entre repetições e intervalos. Reportar p50/p95/p99, throughput, RSS, fila, bytes, subprocessos e chamadas por etapa quando observáveis. |
| 06. Orquestração real separada | Congelar prompt/fixture, modelo, configuração e versão do host. Medir chamadas, tokens contabilizados pela plataforma e distribuição de outcomes em execuções equivalentes. Excluir tempos humanos das métricas de serviço e reportá-los separadamente quando relevantes. Se o host não expuser tokens ou eventos, registrar a lacuna. |

### Aceite da referência

Dois operadores conseguem reproduzir o comando e validar que cada amostra executa o cenário esperado. Teste determinístico verifica parsing do JSONL, ausência de payloads em logs, classificação de warm/cold, correlação, contagem observada e descarte explícito de falhas. Verificar variância e resultados de cenários positivos/negativos, e executar os testes stdio e os gates canônicos pertinentes. CI não usa limites temporais frágeis. Aprovar o corpus e a forma de comparação antes das mudanças funcionais; alterar fixtures ou ambiente obriga registrar a mudança e coletar controle comparável. Tratar budgets como metas até medir; declarar lacunas quanto a hosts, visibilidade de fases e custos de medição.

## Onda única e pontos de controle

A aprovação se aplica a este plano, com um único território. Os pontos de controle ordenam a execução e a coleta de evidência dentro da onda. Integrar os incrementos em diffs delimitados e verificáveis. Falha de gate, desvio de território ou mudança material na estratégia reabre a análise aplicável ao plano. A medição comparável da referência é condição para iniciar as mudanças funcionais. Os gates de workflow, as permissões existentes dos runtimes e a validação final continuam exigidos.

| Ponto de controle | Entrega | Condição de avanço | Recuperação |
| --- | --- | --- | --- |
| 1. Referência | Auditoria arquitetural, mapa observado, benchmark, corpus e ambiente fixados. | Cenários positivos e negativos identificados; dados comparáveis e lacunas explicitadas. | Retirar probes e repetir a coleta no ambiente controlado. |
| 2. Comunicação e lifecycle | Candidato com molde, compatibilidade legada, contratos versionados, preparação, conclusão, tentativa, CAS, replay e retomada. | Paridade de recibos, replanejamento, validações preventivas e transições concorrentes aprovadas. | Consumidor retorna à consulta explícita; drenar e reconciliar tentativas antes de recuar estado ou contrato. |
| 3. Runtime, cache e contexto | ADR experimental, ajuste de transporte escolhido, invalidação segura, contexto e skills progressivos. Worker condicionado à evidência. | Corpus diferencial, limites, crash/restart e stale cache abrangidos; custo medido por alternativa. | Desativar o cache, descartar o namespace e retornar ao transporte compatível após reconciliação. |
| 4. Compatibilidade e fechamento | Compatibilidade por runtime, testes dos guardrails existentes, normas, runbook e benchmark comparativo. | Gates canônicos, contrato stdio, migração/rollback, validação diferencial e auditoria de não regressão. | Suspender a progressão de tentativas incertas e restabelecer o caminho compatível. |

## Território e microtarefas R-068

No ponto de controle 2, a ordem obrigatória é **T-11a → T-05a/T-05b → T-06 → T-05c**. T-11a entrega a persistência, a revisão de estado e o CAS definitivos. T-05 e T-06 usam a mesma fundação para negociação, preparação, conclusão e compatibilidade. T-11b/c continuam verificações posteriores do mesmo plano.

Os caminhos abreviados abaixo são relativos à raiz e correspondem à allowlist. `P` = `tools/headless-governance-runner/src/governance_runner/`. `G` = `deploy/local-chat-gateway/src/local_chat_gateway/`. Cada linha identifica a menor alteração verificável da frente. Para linhas que dependam de testes novos, preparar primeiro o caso da mesma microtarefa no arquivo indicado, usando a transformação funcional descrita para fazê-lo passar. Agrupar as microtarefas em increments separados na ordem dos pontos de controle.

| ID | Alteração e evidência de saída | target_files | verification_command |
| --- | --- | --- | --- |
| T-01 | Validar inputs, esquema e sanitização de JSONL do harness. | `tools/benchmarks/governance_receipt.py`, `tests/operational_flow/test_governance_receipt_benchmark.py` | `python -m pytest -q tests/operational_flow/test_governance_receipt_benchmark.py -k test_benchmark_record` |
| T-02 | Produzir baselines isolada e agregada com manifesto reproduzível. Fixture comprova overhead de hooks, classe/concorrência, fila, regime de cache, total por etapa e evento ausente. | `tools/benchmarks/governance_receipt.py`, `tests/operational_flow/test_governance_receipt_benchmark.py`, `docs/architecture/governance-receipt-baseline.md` | `python -m pytest -q tests/operational_flow/test_governance_receipt_benchmark.py -k "test_benchmark_stdio or test_total_governance_attribution or test_benchmark_manifest"` |
| T-03 | Emitir candidato e molde a partir da mesma projeção inicial; testar paridade da consulta explícita. | `tools/hooks/receipt_mcp.js`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py -k test_candidate_matches_dispatch_query` |
| T-04 | Incluir candidato seguinte no resultado da conclusão; manter consulta para recuperação, erro e replanejamento. | `tools/hooks/receipt_mcp.js`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py -k test_mcp_dispatch_query_tracks_progress_without_revising_pipeline` |
| T-11a | Ponto de controle 2, antes de T-05/T-06. Implementar uma vez a persistência, revisão monotônica e CAS por trace, com o estado recuperável especificado. Provar disputa, retomada íntegra, ausência de conteúdo referenciado, escrita parcial e corrupção. | `tools/hooks/receipt_mcp.js`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "test_step_cas_across_mcp_processes or test_independent_traces or test_resume_preserves_completed_steps or test_resume_requires_recoverable_dependencies or test_partial_state_transaction or test_corrupt_state_blocks_progress"` |
| T-05a | Após T-11a: schema e opção de versão na criação do trace pela ferramenta existente. Verificar omissão legada, versão incompatível e preservação da revisão. | `.github/skills/agent-contracts/references/dispatch-envelope-schema.yaml`, `tools/hooks/receipt_mcp.js`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "test_lifecycle_negotiation or test_step_attempt_identity_contract or test_lifecycle_legacy_omission or test_lifecycle_requires_supported_sqlite"` |
| T-05b | Sobre o CAS de T-11a: decisão de preparo usa piso de risco, binding, gates e manifesto correntes. Aprovação vencida, promoção sem replanejamento e Graph-First obsoleto bloqueiam. | `P/routing/graph_policy.py`, `P/execution_profile.py`, `tools/hooks/receipt_mcp.js`, `tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py tools/headless-governance-runner/tests/routing_unit/test_execution_profile.py -k "test_prepare_rejects_stale_authority or test_prepare_preserves_profile_floor or test_prepare_requires_current_graph"` |
| T-06 | Após T-05a/b, usar o CAS e o estado recuperável de T-11a para conclusão idempotente. Separar resultado histórico da validação atual do próximo despacho. Se todas as precondições já valerem, preparar a seguinte na mesma transição; gate ou fato pendente mantém só candidato. Contratos da matriz BEFORE/AFTER preservam as etapas. | `P/routing/graph_policy.py`, `tools/hooks/receipt_mcp.js`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "test_capability_receipt_rejects_downgrade_and_conflicting_replay or test_atomic_next_prepare or test_next_prepare_does_not_cross_gate or test_unknown_effect_reconciliation or test_replay_preserves_completion_without_stale_next_dispatch or test_replay_revalidates_next_dispatch_dependencies"` |
| T-05c | Após T-06: verificar integração dos wrappers com a versão fixada em T-05a e as transições da fundação de T-11a. Legado, restart e rollback não ignoram tentativa, CAS, versão ou gates vigentes. | `tools/hooks/receipt_mcp.js`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "test_legacy_api_bypass or test_legacy_receipt_in_new_attempt or test_stale_envelope_after_replan or test_replay_after_rollback or test_restart_downgrade or test_mixed_revisions"` |
| T-07 | Integrar o estado de etapa ao pipeline/store do Gateway reusando o mecanismo atual de revisão de escrita. Testar separação entre etapa e efeito, uma tentativa ativa, retomada e preservação da autorização existente. | `G/session_store.py`, `G/governance_pipeline.py`, `deploy/local-chat-gateway/tests/integration/test_session_store.py`, `deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py` | `python -m pytest -q deploy/local-chat-gateway/tests/integration/test_session_store.py deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py deploy/local-chat-gateway/tests/unit/test_sdk_session.py deploy/local-chat-gateway/tests/unit/test_plan_attestation.py` |
| T-08a | Medir A/B com mesmos regimes. Contratos de resultado e `DAC_PYTHON` equivalentes; separar custo de fila e spawn. | `tools/hooks/receipt_mcp.js`, `tools/benchmarks/governance_receipt.py`, `tests/operational_flow/test_governance_receipt_benchmark.py` | `python -m pytest -q tests/operational_flow/test_governance_receipt_benchmark.py -k "test_runtime_parity or test_python_bootstrap_contract"` |
| T-08b | Prototipar C apenas se o perfil de B justificar o experimento e selecionar C segundo a ADR. Validar framing, correlação, saturação, tamanho, timeout, cancelamento, crash, shutdown e ausência de órfãos/replay. | `tools/hooks/receipt_mcp.js`, `tools/hooks/receipt_runtime_worker.py`, `tests/operational_flow/test_governance_receipt_benchmark.py` | `python -m pytest -q tests/operational_flow/test_governance_receipt_benchmark.py -k "test_worker_limits or test_worker_cancel or test_worker_restart or test_worker_shutdown or test_worker_crash_no_replay"` |
| T-08c | Publicar escolha e critérios congelados com evidência numérica, paridade e rollback. Checar rastreabilidade dos manifests/digests. | `docs/architecture/governance-receipt-runtime-adr.md`, `docs/architecture/governance-receipt-baseline.md`, `tests/operational_flow/test_governance_receipt_benchmark.py` | `python -m pytest -q tests/operational_flow/test_governance_receipt_benchmark.py -k "test_adr_evidence_manifest or test_benchmark_manifest"` |
| T-09 | Otimizar `runtimeFingerprint` e `currentProjectBinding` sem relaxar frescor. Evitar leituras/parsing duplicados por operação e reusar snapshots versionados com invalidação por dependência. Testar limites, troca de módulo/projeto, manifestos, lockfile e conteúdo alterado. | `tools/hooks/receipt_mcp.js`, `P/routing/graph_policy.py`, `P/routing/stack_context.py`, `tools/headless-governance-runner/tests/routing_unit/test_stack_context.py`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py tools/headless-governance-runner/tests/routing_unit/test_stack_context.py -k "test_versioned_cache_invalidation or test_context_dependency_manifest or test_multimodule_cache_isolation or test_runtime_fingerprint_freshness or test_current_project_binding_freshness"` |
| T-10 | Separar preparação/entrega no protocolo e SDK. Comprovar reidratação, fase, bytes e cobertura; simplificar protocolo mantendo capabilities e orçamento do root. Atualizar SSoT e referências. | `tools/hooks/receipt_mcp.js`, `P/routing/stack_context.py`, `P/runner/sdk_adapter.py`, `.github/agents/agent-root.agent.md`, `.github/agents/agent-router.agent.md`, `.github/agents/workflows/invariantes-e-protocolos.md`, `.github/skills/technical-context-resolution/references/verificacao-por-stack.md`, `.github/skills/handoff-governance/references/perfis-execucao-ide.md`, `tests/operational_flow/test_stop_hook_receipt_validator.py`, `tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py`, `tests/governance_audit/test_agent_root_contract.py`, `tests/governance_audit/test_router_agents.py` | `python -m pytest -q tests/governance_audit/test_agent_root_contract.py tests/governance_audit/test_router_agents.py` e `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py -k "test_dispatch_skill_delivery_provenance or test_phase_rehydration or test_sdk_skill_delivery_observed"` |
| T-11b | Verificar retenção, saturação e replay expirado; registrar o comparativo de durabilidade e crescimento. | `tools/hooks/receipt_mcp.js`, `tests/operational_flow/test_stop_hook_receipt_validator.py`, `docs/architecture/governance-receipt-baseline.md` | `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "test_active_trace_not_evicted or test_expired_receipt_cannot_reopen_trace or test_state_quota_blocks_admission"` |
| T-11c | Verificar superfície pública constante, variantes versionadas e compatibilidade dos controles existentes. Suítes de permissão e hooks são regressão e conservam as configurações atuais. | `tools/hooks/receipt_mcp.js`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py -k "test_lifecycle_tools_list_unchanged or test_legacy_tools_round_trip or test_versioned_lifecycle_modes"` |
| T-12 | Publicar resultados comparativos, matrizes e runbook; conferir os links normativos e a sincronização canônica. | `docs/architecture/governance-receipt-baseline.md`, `docs/architecture/governance-receipt-runbook.md` | `python -m tools.governance_sync --check` |

Antes de fechar, rodar as suítes completas de receipt, perfil, SDK e Gateway pertinentes, o gate canônico e a matriz de portabilidade. Verificar contratos stdio e compatibilidade dos controles atuais por runtime, conforme a matriz. Cada linha de guardrail associa runtime, prova, teste e limitação residual; ativar o contrato novo apenas nas combinações comprovadas.

## Rollback operacional

1. Marcar a revisão da implantação e o estado do trace; suspender novos despachos ou reservas do caminho em falha. Preservar a trilha de auditoria e reconciliar tentativas incertas com evidências do host antes de retomar.
2. Desativar o modo novo para sessões novas. Drenar o worker quando existente, conferir o encerramento dos filhos e invalidar cache. Preservar identificadores de tentativa, revisões, resultados idempotentes e o consumo de revisão de escrita que o Gateway já mantém.
3. Reverter os commits delimitados na ordem inversa após validar o schema e o snapshot. Se o binário anterior não puder respeitar o modo fixado na sessão, manter aquela sessão sem progressão até recuperar versão compatível. Ensaiar restauração após crash e provar que ela não reabre etapas concluídas nem reaplica efeitos.
4. Reexecutar o corpus negativo de gate, binding, revisão e replay, além do round-trip legado, antes de reabrir o tráfego. Registrar o estado da recuperação e as limitações no runbook.

Premortem: perda de resposta da transição exige consulta à revisão persistida; resultado de etapa desconhecido exige reconciliação; fingerprint ou binding obsoleto invalida o despacho; dois preparos concorrentes exigem um único vencedor do CAS; p95 pior após cutover exige rever a ADR e retornar ao adapter compatível.

## Território reconciliado — B01, M03

| Fronteira examinada | Decisão e motivo | Prova prevista |
| --- | --- | --- |
| `tools/hooks/receipt_mcp.js` e `P/routing/graph_policy.py` | Incluir contratos, transições, compatibilidade, instrumentação e decisão compartilhada. `P/execution_profile.py` só muda se necessário para conservar o piso de risco na transição de etapa. | T-03 a T-06, T-08, T-09. |
| `P/routing/stack_context.py` e `test_stack_context.py` | Incluir. `scoped_dispatch_context` e `resolve_stack_context` já resolvem módulo, versões e recursos. Emitir dependências efetivas e separar preparação de entrega nessa fronteira. | T-09, T-10, multi-módulo e invalidação seletiva. |
| `P/runner/sdk_adapter.py` e `test_sdk_adapter.py` | Incluir apenas para proveniência observada da entrega de skills. Preservar o permission handler read-only e os controles SDK vigentes. | T-10, fases entregues e regressões do SDK. |
| `G/project_overlay.py` | Manter fora. `load_overlay` valida configuração. A validação do binding usa o resultado e o contrato atuais. | T-07 e T-09, troca de binding invalidando a etapa. |
| Gateway `G/governance_pipeline.py` e `G/session_store.py` | Incluir somente a compatibilidade de etapa/revisão e retomada. `G/api/routes.py`, `G/sdk_session.py` e os respectivos testes de fronteira de escrita permanecem fora da allowlist. A autorização de escrita atual segue aplicável. | T-07; rodar suítes existentes da sessão SDK e da atestação sem edições. |
| `G/permission_policy.py` | Manter fora. A política atual de admissibilidade de ferramentas continua vigente. | Suíte existente de política de permissões no fechamento. |
| `.github/agents/catalog.yaml` e `.github/copilot-instructions.md` | Manter fora. Catálogo é entrada versionada para skills. Nenhum agente, capability publicada, topologia ou ponto de entrada muda. Instruções Copilot referenciam a governança comum. | T-10, auditoria do root/router e Governance Sync. |
| `.github/agents/workflows/invariantes-e-protocolos.md`, root/router e referência técnica de skills | Incluir a norma do protocolo em um único ponto canônico e ajustar consumidores/links. Incluir apenas `technical-context-resolution/references/verificacao-por-stack.md` para o contrato de evidência; preservar o `SKILL.md`. | T-10, testes de contrato do root/router e orçamento do root. |
| Configuração de hooks e validador atual do hook de receipts | Manter fora da allowlist. Os contratos e operações dos hooks vigentes serão verificados com suas suítes existentes. | T-11c e regressão stdio/receipt. |
| `.config/{vscode_mcp,idea_mcp,cline_mcp_settings}.json` e bootstrap de grafo | Manter fora. Preservar servidor stdio, `DAC_PYTHON`, bootstrap, publicações e geração; a superfície pública permanece. | T-02, T-08a, T-09 e T-11c. |
| Telemetria do Gateway/Runner, proxy OTEL e bootstrap | Manter módulos genéricos fora. Instrumentar as fronteiras da allowlist e capturar métricas do harness. Os sinks existentes continuam consumidores; contagem e fonte de evidência vêm dos adapters. | T-01/02 e T-12, auditoria e testes existentes de integridade; medir overhead. |

As alterações previsíveis estão mapeadas acima e nas microtarefas. Dependência descoberta durante a implementação que exija mudar um arquivo excluído é desvio territorial sujeito ao gate R-064. Para M03, os merges e commits da seção de linhagem foram confirmados como ancestrais de `16ae39b` no checkout local em `develop`. Os dois planos de 4 de dezembro estão presentes no workspace como rascunhos locais não rastreados. São contexto histórico, sem equivalência a aprovação, merge ou funcionalidade entregue. A comparação final deve repetir a checagem do HEAD, do commit controle e do diff de cada alvo.

## Decisão de escopo e compatibilidade por runtime — B01

A pedido do proprietário, este épico exclui definitivamente a criação de infraestrutura preventiva para ferramentas nativas nas IDEs. Preservar a configuração, os hooks, permissões e mecanismos de auditoria já em uso. Nenhuma tarefa, prova de viabilidade, métrica ou requisito de entrega depende do mecanismo excluído. O despacho e a reserva do MCP governam a progressão das etapas. Os efeitos das ferramentas permanecem sob os controles existentes de cada host.

| Runtime ou participante | Autoridade e fronteira | Evidência de compatibilidade e retomada |
| --- | --- | --- |
| MCP stdio usado por VS Code e IntelliJ | O MCP é autoridade das transições de trace que inicia. A transação de estado termina na preparação, reserva ou conclusão da tentativa. | Testar contrato stdio, receipt, versão e retomada no adapter compartilhado. As permissões, gates humanos e hooks atuais pertencem ao host. O MCP não tem capacidade de bloquear ferramentas nativas das IDEs. |
| Agent Root, router e consumidores | Consomem candidato, entregam fases, preservam gates e enviam recibos. O MCP verifica as evidências exigidas pelas integrações atuais, segundo sua procedência. | Estado declarado pelo consumidor não substitui confirmação do gate, evidência observada nem transição do MCP. Os testes de contrato mantêm frontmatter e orçamento. |
| Python compartilhado e worker opcional | Avaliam política. O Python pode devolver decisão e dependências; o proprietário do trace aplica CAS na revisão corrente. | Paridade diferencial em A/B/C, falha de transporte e recomputação somente de operações puras. Worker continua condicionado à ADR. |
| Headless Runner | Proprietário da própria sessão. Reusa o permission handler e o modo read-only vigentes; SDK pode evidenciar entrega de skills. | Testar contratos do runner, provas de entrega e negativos de permissões já existentes. Retomar somente a partir de estado e evidências válidos ou manter bloqueio de progressão. |
| Local Chat Gateway | Proprietário das próprias sessões. Reusa transações do `SessionStore`, checkpoint de plano e a revisão de escrita existentes. | Integrar identidade/revisão da etapa em pipeline/store conforme necessidade. As fronteiras atuais de autorização e execução continuam aplicáveis, com regressões cobertas pelas suas suítes existentes. Estado incerto reconcilia pelos mecanismos já disponíveis. |

Preservar separadamente gates humanos, Graph-First, Context Firewall, R-064, R-068, receipts, Plan Drift Guard, Allowed Files, capabilities, permissões do host, autorização do Gateway, bloqueio e reavaliação de perfil, entrega determinística de skills, auditoria e rastreabilidade.

## Persistência proporcional ao estado de etapas — H01

| Alternativa avaliada | Limite e decisão |
| --- | --- |
| Memória Node mais marcador existente de início do trace (`reserveTrace` com criação exclusiva) | Barata, mantém separação entre traces e barra abertura duplicada, mas perde tentativa, resultados idempotentes e etapas concluídas no restart. Preservar no fluxo legado onde já é suficiente. |
| Snapshot por trace, rename e exclusão mútua em arquivo | Evita banco, mas exige protocolo próprio de stale lock, restauração e durabilidade por plataforma para CAS entre processos. Considerar só se houver primitivas reutilizáveis que cubram integralmente esses riscos; nenhum lock global de workspace. |
| Estado transacional SQLite local | Escolha para a retomada do contrato novo. Reaproveitar o padrão de transação curta e revisão do `SessionStore` e verificar o SQLite já disponível no runtime Node suportado antes de ativar; nenhum pacote, processo ou serviço novo para persistência. Gateway permanece no seu próprio store; o armazenamento SQLite do sintetizador pertence a outro domínio. Se um host não tiver o recurso local compatível, conservar seu contrato atual e recusar iniciar ou rebaixar sessões do contrato novo até a compatibilidade ser decidida. |

Uma linha compacta por trace contém versão, revisões, etapa corrente, tentativa ativa e referências/digests mínimos. Registrar conclusões idempotentes e etapas concluídas em linhas limitadas por trace. O evento de reserva/conclusão compara `state_revision` e identidade da tentativa e confirma tudo em uma transação curta. Capturar a revisão antes da avaliação de política com Python e aplicar CAS depois. Negar disputa no mesmo trace; política, preparação e I/O pesado de traces distintos correm fora da transação. Processos MCP no mesmo workspace usam a mesma base canônica local, isolamento por sessão/trace e lock transacional do SQLite. Contenção de escrita é limitada ao commit e medida separadamente. Evitar rede filesystem para o contrato novo até existir prova de durabilidade e locking equivalentes.

Localização proposta: `.context/governance-receipt/state.sqlite3`, na raiz canônica do workspace, com permissões do usuário da sessão e arquivos auxiliares no mesmo diretório. Manter schema versionado e migração aditiva; validar compatibilidade ao abrir. Usar configuração durável compatível com a plataforma, transações e recuperação do próprio motor. Provar restart, corrida entre processos, crash, escrita parcial e limites no Windows/Linux e em macOS se disponível. Se a base estiver corrompida ou a migração falhar, suspender progressão e oferecer diagnóstico. Recuperação usa snapshot consistente validado, comparação com a última revisão reconhecida pelas evidências existentes e reconciliação de tentativas posteriores à cópia. Sem evidência suficiente para validar a atualidade do snapshot, não retomar automaticamente. Compactar pelo mecanismo do motor apenas em manutenção controlada e sem remover evidências ainda necessárias. Medir persistência por etapa, sync/commit, contenção e espera de lock, tempo de recuperação, crescimento em disco e variação de p95/p99 contra a referência. Ativação requer cumprir o orçamento ou justificar ajuste com dados, mantendo CAS e recuperação.

### Estado mínimo recuperável após restart

| Informação | Estado recuperável e validação |
| --- | --- |
| Pipeline compilada e revisões | Forma canônica da pipeline ou referência imutável recuperável. Persistir `pipeline_revision`, `state_revision`, `policy_revision`, versão do contrato e etapa corrente. A reconstrução precisa reproduzir a estrutura e o digest aceitos, sem recompilar silenciosamente sob política diferente. |
| Perfil e lock de risco | Último perfil validado, piso/lock e sua revisão ou evidência de origem. Mudança de risco aciona as regras atuais de reavaliação e replanejamento; restart nunca reduz o perfil. |
| Binding | Identidade canônica de workspace/projeto/módulo e versão/digest do binding aceito. Consultar o binding atual antes de novo despacho; divergência mantém o histórico e exige revalidar a próxima etapa. |
| Etapas concluídas e tentativa ativa | Identidades de etapa e despacho, revisões da transição, resultado registrado, `step_attempt_id` e estado da tentativa ativa. Recuperar sua identidade e evidências sem abrir outra tentativa nem repetir execução no host. |
| Resultados idempotentes | Identidade e digest do receipt aceito, veredito e resposta histórica da conclusão, incluindo a revisão confirmada. Recuperar o mínimo necessário para devolver o mesmo resultado histórico e detectar receipt conflitante. |
| Graph-First e contexto técnico | Geração e identidade do snapshot Graph-First, versões da política e do contexto técnico, binding/módulo, manifesto de dependências e referências para os artefatos necessários. Confirmar integridade das evidências recuperadas e revalidar frescor antes de avançar. |

Uma referência ou digest basta somente se o conteúdo associado permanecer acessível pelo mecanismo existente durante a retenção do trace e se sua integridade puder ser conferida. Quando não houver essa garantia, preservar a projeção canônica mínima recuperável, dentro dos limites de retenção e sem gravar corpo de prompt, código ou skills. Se ainda faltar conteúdo necessário ou houver incompatibilidade, conservar as conclusões verificáveis e suspender a progressão da etapa afetada até a revalidação prevista. Artefatos necessários à recuperação não podem depender exclusivamente de cache descartável.

## Lifecycle determinístico de etapas — H02

`Workflow → Step → Dispatch → Step Attempt → Receipt → State Transition`

| Identificador | Contrato |
| --- | --- |
| `workflow_trace_id` | Instância de workflow, isolada por workspace e sessão. |
| `step_id` | Etapa estável da definição do workflow, com handoff esperado. |
| `dispatch_id` | Identidade do envelope preparado para uma etapa e suas dependências na revisão do pipeline. Uma reprojeção consultiva pode apontar para o mesmo despacho válido. |
| `step_attempt_id` | Identidade única da tentativa reservada daquele despacho. No máximo uma ativa por etapa; nova tentativa exige nova identidade e revalidação do estado. |
| `pipeline_revision` | Revisão da topologia e do escopo compilados; muda em replanejamento. |
| `state_revision` | Contador monotônico submetido a CAS em cada transição durável do trace. Não muda para consultas/replay idempotente. |
| `policy_revision` | Diretrizes, versão de contrato e geração de dependências de política. Preservar o fingerprint determinístico e reapurar dependências antes de usar uma decisão. |

Candidato é uma projeção consultiva; preparação vincula revisões, etapa, agente/modo, gate, binding, plano e manifesto atual. A reserva torna exclusiva uma tentativa da etapa e pode vir no mesmo commit da preparação quando as precondições estiverem verificadas. Gate pendente, fato novo, replanejamento ou requisito de skill/evidência não observado impede liberar a etapa afetada. Execução pertence ao host: uma tentativa pode acionar múltiplas operações de edição, terminal, testes e ferramentas sob os controles de origem. Não há uma chamada MCP por operação.

A conclusão valida o receipt original, identidade e revisões, agente/modo, plano/escopo e deriva, contexto técnico, Graph-First, skills obrigatórias observadas conforme host, status/veredito e replanejamento. Receipt inválido, tentativa obsoleta ou conflito não avança o workflow. Receipt idêntico devolve o resultado histórico fixado da conclusão sem incrementar a revisão ou concluir novamente. O replay não reaplica a transição nem restaura a prontidão do despacho seguinte. Guardar as etapas concluídas mesmo quando uma etapa pendente volta a preparar. Só preparar/reservar a próxima etapa na mesma transição se as precondições já estiverem satisfeitas; devolver candidato quando faltarem dados.

No replay e após restart, calcular a possibilidade de avanço separadamente do resultado histórico. Revalidar o próximo despacho contra a etapa efetivamente pendente, as revisões do pipeline, estado e política, o binding, o gate e as dependências Graph-First, técnicas e de skills atuais. Só devolver `next_dispatch` como utilizável se continuar atual e suas precondições forem comprovadas. Se a revisão ou dependência tiver mudado, a etapa já tiver avançado ou faltar evidência, omitir o despacho obsoleto, indicar que o replay não permite avanço e usar a preparação ou consulta existente quando necessário. O veredito, a identidade e a revisão históricos da conclusão permanecem iguais.

Uma transição atômica de estado não torna atômicos efeitos do host. Em interrupção de tentativa ativa, suspender avanço/retry automático, consultar as evidências já disponíveis e reconciliar sob a revisão corrente. Confirmação suficiente permite concluir a tentativa antiga por receipt válido. Evidência de que é seguro retentar libera nova identidade; resultado desconhecido mantém a etapa suspensa e segue o fluxo de recuperação humano quando necessário. Reusar o mecanismo atual do Gateway para evidência de escrita; o protocolo de etapa não substitui esse mecanismo.

### Sequências de referência

#### Preparação, gate e reserva

```mermaid
sequenceDiagram
    Root->>MCP: preparar etapa e revisao
    MCP->>Politica: validar binding, gate, perfil, Graph-First e manifesto
    alt Gate ou precondicao pendente
    MCP-->>Root: candidato e pendencias
    Root->>Host: aplicar gate humano existente
    Host-->>Root: resultado pela integracao existente
    else Precondicoes verificadas
    MCP->>Estado: CAS de preparacao e tentativa ativa
    MCP-->>Root: envelope e tentativa reservada
    end
```

#### Execução da tentativa no host

```mermaid
sequenceDiagram
    Root->>Host: despachar tentativa e entregar fases exigidas
    Host->>Especialista: executar com permissoes e gates atuais
    Especialista->>Host: operacoes de edicao, terminal ou testes
    Host-->>Root: recibo e evidencias disponiveis
    Note over Host,MCP: O MCP acompanha estado de etapa; o host controla suas ferramentas
```

#### Conclusão e próxima etapa

```mermaid
sequenceDiagram
    Root->>MCP: concluir com recibo original e identidade
    MCP->>Politica: validar escopo, skills, evidencias e veredito
    MCP->>Estado: CAS da conclusao e resultado idempotente
    MCP-->>Root: resultado e candidato ou proxima etapa preparada
```

#### Interrupção e retomada

```mermaid
sequenceDiagram
    Root->>MCP: retomar trace e revisao
    MCP->>Estado: recuperar etapa e tentativa
    MCP-->>Root: tentativa em reconciliacao quando resultado incerto
    Root->>Host: obter evidencia pelos mecanismos atuais
    Host-->>Root: evidencia disponivel
    Root->>MCP: encaminhar resultado ou manter suspensao
    MCP->>Estado: CAS somente com evidencia suficiente
```

## Matriz BEFORE/AFTER e limites de chamadas

Formato por célula: A/R/C/H/P/X, com A = chamadas do router, R = root, C = consumidores de projeção/skills/evidência, H = subprocessos de hook, P = subprocessos Python disparados pelo MCP e X = chamadas de recuperação adicionais. C e X não são artificialmente debitados de R. H contabiliza apenas processos dos hooks existentes e seu custo de governança. Os valores BEFORE de controle são os caminhos estruturais do checkout, salvo onde marcados como medidos. As metas AFTER são limites incrementais na fase indicada. As linhas de Q&A e projeto registrado descrevem o início da sessão; as demais são por etapa ou evento, acrescidas da avaliação inicial quando aplicável. A onda única instrumenta em separado os custos fixos por sessão, cold e as exceções; reduzir processos ou RTT sem reduzir R é ganho interno.

| Cenário | BEFORE (A/R/C/H/P/X) | AFTER (A/R/C/H/P/X) e aceite |
| --- | --- | --- |
| Q&A | 1 / 1 recibo / 0 / hook do host / 1 na avaliação (sondagem) / 0 | ≤1 / ≤1 / 0 / mesmo hook obrigatório / medir / 0; nenhuma preparação técnica nem reserva. |
| Read-only | 0 / 2 / 0 / hook do host / ≥1 na consulta / 0 | 0 / 1 se etapa já preparada, senão 2 / 0 / mesmos hooks aplicáveis / medir / 0; sem nova consulta com dependências intactas. |
| Etapa técnica | 0 / 2 / entregas observadas / hooks aplicáveis / ≥1 na consulta / 0 | 0 / ≤2, sendo 1 se pré-preparação válida / somente fases necessárias / mesmos hooks aplicáveis / medir / 0; não regredir Graph-First. |
| Etapa mutativa | 0 / 2 + reconferência FAST aplicável / conforme host / hooks aplicáveis / ≥1 na consulta / 0 | 0 / 1 se etapa já preparada, senão ≤2, ressalvada a reconferência FAST vigente / fases exigidas / hooks existentes / medir / 0; controles e permissões atuais permanecem. |
| Múltiplas fases de skills | 0 / 2 / até uma hidratação por fase, corroborar no host / aplicável / medir / 0 | 0 / ≤2 / ≤1 ativação por fase distinta; materialização em lote por geração / aplicável / medir / 0; preparar lote não conta como entrega. |
| Projeto registrado | avaliação + resolução(ões) do registro / 2 por etapa / binding e evidência / aplicável / medir / 0 | ≤1 resolução por escolha e 1 avaliação, ambiguidade contabilizada / ≤2 / só dependência nova / aplicável / medir / 0; revalidar binding no proprietário. |
| Replanejamento | revisão pelo router / 2 do percurso retomado / evidências da nova revisão / aplicável / medir / consultas explícitas | ≤1 nova avaliação por revisão validada / ≤2 ao retomar / só dependências invalidadas / aplicável / medir / ≤1 consulta por revisão candidata quando necessária; nunca reaproveitar geração anterior. |
| Gate humano | 0 / 2 do percurso ordinário / interação de gate / aplicável / medir / conforme reentrada | 0 / ≤2, preservada a interação de gate / 1 decisão observada por versão / aplicável / medir / ≤1 consulta de retomada se necessária para a versão corrente. Tempo humano é separado. |
| Retomada | reavaliação quando exigida / 2 na reentrada / hidratação conforme host / aplicável / medir / consulta explícita | reavaliar só com revisão/fato novo / ≤2 na etapa corrente / fases faltantes / aplicável / medir / ≤1 leitura de estado por tentativa, investigação de resultado incerto à parte. |
| Paginação de evidência | 0 / 0 adicionais / 1 chamada por página / aplicável / 1 por página projetada no caminho atual / 0 | 0 / 0 adicionais / ≤1 por página nova / aplicável / medir / 0; deduplicar chave de geração/página sem aceitar evidência obsoleta. |
| Replay idempotente | 0 / 1 reentrega / 0 / nenhum efeito novo esperado / projeção possível / 0 | 0 / 1 reentrega / 0 / zero processo de efeito novo / medir revalidação separadamente / 0; receipt idêntico preserva a conclusão. Revalidar avanço atual, sem nova reserva no replay; conflito bloqueia progressão. |

Caminho comum mínimo do root: 1 conclusão por etapa já preparada. A preparação inicial pode ser incorporada na avaliação e as seguintes na conclusão anterior. Caso ordinário restante: 1 preparação + 1 conclusão. A operação interna `complete_step` prepara ou reserva a etapa seguinte em uma única transição somente quando revisões, gate, binding, perfil, contexto, skills e evidências já permitirem. Caso contrário devolve apenas candidato. Manter a contagem por origem, exceções legítimas e resultados observados. Preservar etapas e mecanismos de execução do host.

## Critérios da ADR, budgets e benchmark de workflow

Antes dos experimentos A/B/C, o primeiro ponto de controle ratifica faixas, fixtures, percentis e orçamento numérico, ou os ajusta mediante evidência da referência. Congelar o protocolo de comparação antes de observar o candidato. Usar repetições com a mesma configuração, throughput em regime estável, intervalos/variância e memória de pico somada por processo. Números abaixo são limites propostos para essa ratificação.

| Critério | Orçamento inicial e regra |
| --- | --- |
| Latência | p95 aquecido ≤50 ms para consulta simples e ≤250 ms para preparação comum. C só supera B na decisão se reduzir p95 em ≥30% nos caminhos comuns elegíveis e se houver justificativa operacional; percentuais contra a referência do épico continuam reportados separadamente. |
| Cold start, throughput e cauda | Comparado a A de referência, cold p95 até +10%, throughput pelo menos 95%, p99 até +10% por classe e regime equivalente. Exceção documentada com causa, efeito no tempo total e critério explícito no parecer; falha de segurança é eliminatória. |
| RSS | Pico da soma do RSS dos processos Node, worker, Python e hooks que coexistem em cada amostra. Limite inicial de +64 MiB e +25% no pico frente a A, ambos respeitados, sem crescimento monotônico em ensaio de 30 min. Discriminar processos que nunca coexistem. |
| Tempo total e transferência | Comparar do primeiro evento de governança até conclusão do workflow, descontando o tempo humano e tempo da tarefa de domínio com fronteiras definidas. Reportar fila, overhead de cada componente, bytes de entrada/saída por etapa e caminhos concorrentes. Rejeitar ganho aparente que apenas desloque custo para hook, cache, hidratação ou transporte sem ganho medido no objetivo correspondente. |
| Paridade e recuperação | O corpus diferencial preserva todas as invariantes e aceita apenas as diferenças registradas na matriz de equivalência; latência e IDs efêmeros são comparados por contrato. C exige zero inicializações por operação aquecida bem-sucedida, recuperação testada, memória limitada, fila limitada e nenhum processo órfão. |
| Manutenção | ADR lista arquivos e responsabilidades novas, falhas adicionais, observabilidade, runbook e rollback testado. Preferir B quando alcançar as metas e os guardrails com menor custo de manter; selecionar A quando B também não justificar a mudança. |

Capturar por relógio monotônico a árvore de processos MCP e dos hooks existentes, contenção, loop lag, custo da persistência, fila, head-of-line, concorrência entre traces e consultas leves durante Graph-First pesado. Repetir com cache frio, quente e invalidado, aferindo reconstrução de snapshots, bytes, parsing/leitura, tempo agregado e overhead de telemetria. Iniciar com um worker, se escolhido, e fila limitada sem pool. A referência ratifica capacidade (ponto de partida: 16 pendentes e 256 KiB por frame) e separa deadline, timeout de fila e transporte segundo a estratégia de H03.

Local dos dados brutos sanitizados: diretório externo ao checkout fornecido em `--output`, com `manifest.json` e `samples.jsonl`. Manifesto inclui versão de schema/corpus, commit controle/candidato, implementação A/B/C, fixture/seed, ambiente/versões, hardware, configuração, parâmetros completos, regime, classificação e número de repetições. Cada linha JSONL inclui ID de execução/fixture/operação pseudonimizado, categoria e origem, ordem/tempo relativo, desfecho, duração/espera por componente, bytes, contagens e RSS quando observáveis. Registrar erros, exclusões com motivo, ausência de métrica e método de quantil. Nunca registrar prompts, paths reais, conteúdo, tokens de acesso ou segredos. Publicar resumo, comandos de reprodução e digests em `docs/architecture/governance-receipt-baseline.md`; ADR referencia os mesmos digests e exige mesmos manifestos/corpus para comparação. Arquivos brutos ficam no output indicado.

## Lifecycle de skills e dependências

1. **Resolver** requisitos por agente/modo/fase a partir do catálogo, árvore de instruções, binding, módulo e capability. Reusar o contexto técnico do despacho enquanto o manifesto estiver válido. Para multi-módulo, manter entradas por módulo e dependência compartilhada, sem inferir stack/test runner de outro módulo.
2. **Materializar** os artefatos elegíveis em lote no adapter local, com chaves de conteúdo (hash + política/versão). Deduplicar bytes no armazenamento e no transporte por digest; preservar elegibilidade, ordenação, proveniência e entrega de cada fase mesmo quando ela referencia artefato já materializado.
3. **Ativar e entregar** em ordem de fase ao consumidor elegível. Identidade imutável: workspace, sessão, trace, etapa, tentativa, agente, modo, módulo, fase, digest do manifesto, hashes e versão do contrato. Registrar preparação separada do evento de entrega observado pelo adapter real. Hidratação antecipada não comprova ativação.
4. **Validar pré-condições da etapa** com evidência de entrega observada para a identidade e o contexto técnicos da fase exigida. Se faltar essa evidência, registrar o conteúdo como preparado e manter bloqueada no MCP a progressão que depende da fase. Os controles das ferramentas do host permanecem sob os mecanismos existentes.

Chave e invalidação: geração do catálogo e regras, binding/raiz/módulo, stack, versões/test runner, hashes de lockfiles e manifests, adapter, conteúdo/hash da skill e referências, revisão da tentativa, snapshot Graph-First e versão do contrato. Invalidar por dependências efetivas e rever as entradas descendentes antes de usar. Compactação dissolve contexto do consumidor; reidratar fase elegível pelo mesmo manifesto validado e exigir novo evento de entrega quando o host não garantir retenção. Após retomada ou replanejamento, conferir vinculação a tentativa corrente e carregar apenas as fases necessárias. Fallback é leitura/paginação explícita pelo adapter já previsto, com o mesmo gate e registro observado. Falta de artefato obrigatório ou de evidência de entrega mantém pendente a pré-condição da etapa e bloqueia a progressão correspondente no MCP.

Orçamento inicial, a ratificar na referência: até 32 KiB inline por fase e 64 KiB para todo o envelope (incluindo metadados), com artefatos maiores referenciados/paginados, Context Firewall e precedência de instruções preservados. Reportar leituras e parsing por tipo de dependência, bytes preparados/entregues totais, hits/misses, taxa de deduplicação, cobertura observada sobre entregas exigidas e taxa de reidratação. A progressão dependente da fase exige evidência para 100% das entregas obrigatórias. T-09/T-10 exercitam troca de lockfile, alteração de catálogo e conteúdo, multi-módulo, compactação e downgrade de evidência.

## Lifecycle versionado, migração e rollback

| Caso | Contrato e decisão |
| --- | --- |
| Negociação | Manter `initialize` e a versão de protocolo MCP atuais. `tools/list` divulga o argumento opcional `lifecycle_version` no schema de `assess_execution_profile`. O cliente solicita uma versão suportada nos `arguments` do `tools/call` que cria o trace de workflow, inclusive quando uma resolução de projeto já reservou seu identificador provisório. Omissão por cliente legado preserva o modo atual; versão explícita incompatível ou sem suporte do runtime retorna erro tipado, sem criar trace ou recuar para legado. Não há autenticação adicional do host nem negociação em extensões de `initialize`. |
| Ferramentas atuais e wrappers | Na criação efetiva, o proprietário vincula e persiste a versão do lifecycle com o trace; a resposta confirma o contrato aceito para o cliente que o solicitou. Chamadas seguintes e restart usam o contrato persistido. Repetir a criação só é compatível quando os argumentos que fixam a versão coincidem. Argumento conflitante, omissão em chamada legada incompatível ou opção de sessão divergente não reclassificam o trace. A tradução legada de conclusão exige identidade e semântica completas para a versão fixada; consultas legadas continuam observacionais. |
| Recibos e traces antigos | Sessões antigas continuam limitadas ao contrato fixado sem adquirir privilégios novos. Aceitar leitura de histórico, validação consultiva e percurso legado somente sob as restrições anteriores e capacidades existentes. Encerrar/reconciliar tentativa antiga antes de migrar; abrir tentativa e revisão novas e conferir plano, binding e evidências. Receipt legado em tentativa nova recebe erro sempre que não satisfizer o contrato da tentativa. |
| Cutover e restart | Antes de habilitar a versão nova, verificar `node:sqlite` no executável Node realmente usado por cada runtime stdio suportado, incluindo a linha Node 22 do gate, sem exigir flags adicionais do cliente. Exercitar criação local, transação/CAS, fechamento e reabertura com a revisão preservada. Registrar versão, plataforma e resultado. O Node 24.15.0 do checkout passou na sondagem local em memória; isso não certifica a matriz de cutover. Se o suporte local faltar, manter clientes e traces legados e recusar a criação ou a retomada mutante do contrato novo sem downgrade. Após restart, preservar versão e revisão e tratar tentativa ativa sem resultado como incerta. |
| Rollback | Desativar novas sessões no modo revisado, drenar/reconciliar as ativas e conservar versão, revisão, estado de etapa e digest de receipts concluídos. Restaurar binário antigo apenas se ele honrar a marca durável e o bloqueio de contratos mais novos, ou isolar essas sessões em leitura sem efeito. Não resetar identidade/revisão para «fazer o rollback funcionar». |

Testes adversariais de T-05c/T-06/T-07/T-11: bypass por ferramenta legada, receipt legado em tentativa nova, envelope antigo após replanejamento, replay após rollback, downgrade após restart, mistura de revisões incompatíveis e tentativa/agente/modo/escopo divergentes. Cada negativa confirma erro tipado, nenhuma progressão e nenhuma redução da revisão. Receipt original idêntico retorna a conclusão registrada; disponibilidade atual de próximo despacho é validada em separado.

## Deadlines por operação e comparação funcional — H03

Os valores do checkout em `tools/hooks/receipt_mcp.js` são o ponto de partida: 15 s para classificador, leitura de projetos e projeção com política; 30 s para compilação; 45 s para preflight Graph-First; 180 s para validação estrutural do receipt. Preservar os budgets na comparação A/B/C. O SLO de p95 (50 ms consulta simples, 250 ms preparação comum) mede desempenho esperado e não aborta operações. Tratar separadamente:

| Controle | Aplicação |
| --- | --- |
| Deadline de serviço | Budget da classe no trabalho efetivo. Proteger operações estruturais e Graph-First; alterar só com distribuição, taxa de sucesso e evidência de equivalência. |
| Timeout de transporte | Capacidade ponta a ponta do adapter/host, negociada ou configurada onde exista. Medir limite efetivo e preservar margem para fila, serviço e retorno. Host com limite menor é restrição de compatibilidade. |
| Timeout de fila | Limite próprio de espera, com tempo e resultado registrados. Começar com fila limitada; ratificar capacidade no baseline evitando que espera subtraia silenciosamente tempo de serviço de classe pesada. Saturação retorna erro tipado. |
| Cancelamento | Cancelar avaliação pura quando viável e liberar recurso. Se perder resposta após uma transição potencialmente aplicada, ler/reconciliar o estado por identidade e revisão antes de retry. Se a tentativa iniciou no host, manter resultado desconhecido até evidência. |

Registrar taxa de sucesso, timeouts por origem, cancelamentos, saturação, cauda incluindo operações pesadas legítimas, recuperação após timeout, head-of-line e consultas leves em paralelo. Reportar RTT de todos os desfechos por categoria e taxas por universo de operações tentadas; p95/p99 das bem-sucedidas ficam separados dos censurados pelo deadline, com o mesmo denominador funcional documentado. Manter contagem de casos pesados e distribuição original do corpus. Redução de latência obtida rejeitando trabalho válido é regressão.

## Equivalência diferencial — H04

| Classe | Regra e justificativa | Contrato/evidência/teste |
| --- | --- | --- |
| Invariantes | Mesmos workflows, gates, permissão, ordem válida, efeitos do host, receipt, binding, replanejamento e auditabilidade. | Contratos atuais e comparação reproduzível por host/fixture; suítes de receipt, Graph-First, root/router e Gateway. |
| Mudanças de contrato autorizadas | Envelope e identidade da tentativa com negociação, versão, CAS e resultado fixado. Preparação na mesma conclusão quando todas as precondições permitem. | Schema/envelope e migração; fixture de legado e novo com mesma decisão e etapa resultante; T-05 e T-06. |
| Novas rejeições autorizadas | Receipt conflitante, tentativa vencida, downgrade, mistura de revisões, dupla conclusão e progresso durante reconciliação passam a bloquear. Corrige o comportamento de estado que permitiria avanço indevido. | Reason codes e traço de estado antes/depois; negativas T-05c/T-06/T-11. |
| Redundâncias eliminadas | Consultas/projeções válidas repetidas e parsing/I/O sem mudança de dependência cedem a reuso versionado. | Mesma evidência e frescor em fixtures; contagem observada e T-03/T-04/T-09. |
| Mudanças observacionais | Métricas novas ou mudança de topologia de processos que mantém decisões, evidências e eventos canônicos. | Manifesto de benchmark e assert de invariantes de auditoria; T-02/T-08. |
| Proibido | Avançar indevidamente, enfraquecer qualquer controle, declarar observação de host sem prova, ocultar timeout ou introduzir mudança de contrato fora desta matriz. | Comparador registra divergência não declarada como falha e retém cenário, revisão, justificativa e teste necessário. |

A ADR exige equivalência para todo comportamento invariante e zero diferenças não declaradas. Cada exceção autorizada recebe registro por fixture, justificativa, contrato afetado, resultado antes/depois e teste rastreável. Falha preexistente explicitamente corrigida entra na classe correspondente, sem exigir reproduzi-la na alternativa otimizada.

## Superfície pública do MCP — M01

Manter as ferramentas MCP atuais. `prepare_step` e `complete_step` são nomes de operações internas, acessadas por variantes versionadas de `validate_step_receipt` ou anexadas à avaliação/conclusão existentes. `dispatch_query` conserva o modo de projeção explícita. Sessões antigas mantêm parâmetros, respostas e semântica compatíveis; negociação e estado persistido protegem o modo novo contra downgrade. Campos novos e reason codes ficam condicionados à versão. Não criar ferramenta genérica de execução nem chamada obrigatória adicional. Testar `tools/list`, schema por modo, frontmatter e allowlists do root/router; catálogo e configurações dos hosts conservam as ferramentas existentes. Reduzir a uma chamada ordinária por etapa elegível e manter até duas nos demais caminhos, excluídas exceções justificadas na matriz.

## Retenção, descarte e limites — M02

Valores iniciais para ratificação na referência. Preservar exigências de auditoria e permissões vigentes; novos dados persistidos se limitam aos necessários para o lifecycle. Os valores são limites operacionais, com erro tipado ou coleta interrompida quando esgotados, sem expulsar estado necessário para progredir com segurança.

| Dados | Limite e descarte |
| --- | --- |
| Cache em memória | Até 512 entradas e 32 MiB por processo, TTL inicial de 15 min, invalidação por versão/dependências e eviction de conteúdo frio. Descartável e reconstrutível. Preservar teto de 256 traces quentes, sem tratar eviction como encerramento. |
| Transporte, artefatos e envelopes | Até 32 KiB inline por fase e 64 KiB por envelope novo; 256 KiB por frame do worker se adotado. Paginar referências maiores e separar budgets de I/O/validação existentes. Descartar envelope quando dependência/revisão vencer, tentativa terminar ou o trace for replanejado. Persistir apenas identificador, revisão e digest se necessário. |
| Telemetria diagnóstica | Saída sanitizada, rotação simples por tamanho e idade (7 dias ou 32 MiB no total por workspace). Campos canônicos de auditoria seguem sua retenção vigente. |
| Resultados de benchmark | Manifesto e amostras externas definidos na seção de benchmark; amostras sanitizadas mantidas pelo período da comparação e até 30 dias após a decisão, com limpeza no output explícito. Relatório, versões, digests e comandos de reprodução ficam no repositório. |
| Estado de execução, receipts e tentativas | Até 1.024 traces duráveis e 64 MiB incluindo arquivos auxiliares. Limitar histórico ao necessário para etapa concluída, identidade ativa e replay. Declarações e conteúdo de receipt são validados na entrada; conservar digest e resultado mínimo, sem prompts, código ou skills. Retenção inicial de 30 dias para traces encerrados, conforme auditoria vigente. Traces ativos, bloqueados ou incertos não expiram automaticamente. Saturação bloqueia novas reservas ou admissão antes de perder estado e emite alerta operacional. |
| Proteção após descarte | Identificadores da versão nova são emitidos pela autoridade e nunca reabertos por uma chamada de preparo/receipt. Um trace encerrado removido fica somente como rejeição de referência inexistente/expirada; tentativa antiga não é reinterpretada em trace novo. Separar IDs legados e novos e conservar a regra monotônica de versão/geração da sessão. Marcadores legados e auditoria atual permanecem válidos. |

Medir taxa de eviction, entradas, RSS, disco e impacto de compactação/retomada. Exercitar saturação, purga e replay expirado; nenhuma exclusão de estado necessário por política de cache.

## Aceite final e preservação dos guardrails

Fechar a onda com referência e benchmark comparável, ADR fechada, lifecycle de etapas testado, equivalência diferencial, transparência de retenção, gates e guardrails preservados, matriz de compatibilidade e rollback ensaiado. Medir 1 chamada ordinária por etapa elegível e até 2 nos demais caminhos, excluídas exceções justificadas; zero consultas redundantes válidas; redução de 50% em chamadas dos caminhos fragmentados e no p95 redundante; 30% em tokens mensuráveis; p95 aquecido de 50 ms para consulta simples e 250 ms para preparação comum; zero startups por operação aquecida se houver worker e memória limitada. Reportar custo de persistência e efeitos sobre cold, throughput, cauda, taxa de sucesso e tempo total da governança. Nenhuma queda de taxa de sucesso justificada só por timeout ou descarte de operação pesada. Atualizar documentação canônica sem duplicar políticas.

## Resolução da revisão final

| Finding | Estado no plano | Justificativa |
| --- | --- | --- |
| B01 | Resolvido | Exclusão definitiva da nova infraestrutura preventiva para IDEs, com revisão de arquitetura, território, testes, métricas e compatibilidade. Hooks e permissões atuais permanecem. |
| H01 | Resolvido | Registro local mínimo de etapa, alternativas reconciliadas com os stores existentes, CAS entre processos e budgets de durabilidade, retenção e recuperação. Escolha depende da verificação de disponibilidade local e compatibilidade do runtime. |
| H02 | Resolvido | Identidades e revisões separadas, reserva por tentativa de etapa, conclusão idempotente e reconciliação de interrupção. Os efeitos permanecem sob as fronteiras vigentes. |
| H03 | Resolvido | Budgets estruturais preservados, camadas de deadline e timeout distinguidas e comparação funcional inclui os desfechos lentos. |
| H04 | Resolvido | Matriz diferencial autoriza mudanças justificadas e exige teste; divergência imprevista configura regressão. |
| M01 | Resolvido | Preparação e conclusão são operações internas de ferramentas existentes; compatibilidade, frontmatter e allowlists incluídos nos testes. |
| M02 | Resolvido | Retenção, limites e política de saturação definidos para cache, telemetria, benchmark, recibos, traces, tentativas e envelopes. |

### Ajustes ao parecer informado

O mantenedor informou `PASS_WITH_NITS` para a revisão anterior. Esta revisão incorpora M01 (ordem e fundação única), M02 (recuperação e separação do replay), M03 (progressão e controles do host na seção de skills) e M04 (negociação no esquema das ferramentas atuais e verificação de SQLite).

O mantenedor aprovou esta versão e determinou que somente seu parecer fosse considerado para iniciar a implementação. A decisão humana foi registrada diretamente na conversa, sem atribuir parecer a um revisor independente.
