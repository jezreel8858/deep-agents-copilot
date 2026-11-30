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
parent_plan_ref: docs/plans/governance/20261130-090000-governance-maintenance-runtime-fase-d.md
related-planning-doc: docs/plans/governance/20261130-090000-governance-maintenance-runtime-fase-d.md
plan_ref: docs/plans/implementation/20261130-090000-governance-maintenance-runtime-fase-d.md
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
rollback_plan: "Registrar hashes e cópias originais de cada alvo antes do lote. Reverter apenas o patch do lote, manter o SQLite preexistente legível e repetir as verificações focadas da interface afetada."
allowed_files:
  - docs/plans/implementation/20261130-090000-governance-maintenance-runtime-fase-d.md
  - docs/plans/governance/20261130-090000-governance-maintenance-runtime-fase-d.md
  - deploy/local-chat-gateway/tests/unit/test_sdk_session.py
  - deploy/local-chat-gateway/tests/integration/test_routes_models.py
  - deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
  - deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
  - deploy/local-chat-gateway/tests/unit/test_permission_policy.py
  - deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
  - tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
  - tools/headless-governance-runner/src/governance_runner/runner/use_cases.py
  - tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
  - tools/headless-governance-runner/tests/runner_unit/test_TC12_handoff_contract.py
  - tools/headless-governance-runner/tests/runner_unit/test_runner_agent_audit.py
  - deploy/local-chat-gateway/src/local_chat_gateway/session_store.py
  - deploy/local-chat-gateway/tests/integration/test_session_store.py
  - deploy/local-chat-gateway/src/local_chat_gateway/checkpoint_engine.py
  - deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
  - deploy/local-chat-gateway/tests/unit/test_checkpoint_engine.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
  - deploy/local-chat-gateway/tests/integration/test_governance_phase4.py
  - deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
  - deploy/local-chat-gateway/src/local_chat_gateway/turn_recorder.py
  - deploy/local-chat-gateway/src/local_chat_gateway/telemetry.py
  - deploy/local-chat-gateway/tests/unit/test_telemetry.py
---

# Fase D — plano técnico de SDK, runtime e ciclo de vida

O [Gate 1](../governance/20261130-090000-governance-maintenance-runtime-fase-d.md) aprovou o planejamento das melhorias 08, 09 e 13. O [recibo da Fase C](20261130-080000-governance-maintenance-orquestracao-fase-c.md) registra a diferença entre o validador de handoff testado e o callback registrado no runtime atual.

## Diagnóstico e linha de base

- `sdk_session.py` tem 2.477 linhas. `stream_chat` e `stream_chat_ag_ui` abrem a sessão, instalam callbacks e aguardam eventos. As duas entradas repetem guardas de identificação de ferramentas e validação de caminhos. O AG-UI também mantém futures em memória para elicitação, perguntas e edição.
- `api/routes.py` chama `resolve_checkpoint` e `atualizar_estado_governanca` separadamente. O `SessionStore` abre uma transação para cada escrita. A atomicidade do par e o tratamento de dois pedidos em corrida precisam de cobertura pelo ponto de entrada.
- `executar_agent_audit` descarta o retorno de `criar_delegar_tool`. A implementação real abre a sessão com `on_permission_request`, mas a factory do handoff fica fora do pedido ao SDK. A instalação local `github-copilot-sdk` 1.0.16 expõe `define_tool` e o argumento `tools` em `create_session`. A disponibilidade foi verificada por introspecção, sem criar sessão.
- A linha de base focada passou em 126 testes do gateway, com sete avisos, e 49 testes do runner. A rodada anterior da Fase C registrou 393 e 495 aprovações nas respectivas suítes e 1.153 no gate de CI, com cinco falhas esperadas.

## Contratos e decisões de implementação

1. **Streaming.** Caracterizar e preservar os dois formatos de saída, ordem dos eventos, mensagens terminais, heartbeat, motivos de erro e política de fallback. Extrair helpers internos da preparação de sessão e dos guardas repetidos ao comprovar equivalência. Manter os formatadores de OpenAI-compatible e AG-UI nos adaptadores atuais. Medir duplicação removida pelo diff e pelas responsabilidades compartilhadas.
2. **Runtime.** Evoluir o `SDKRequest` e o protocolo existentes com o menor contrato testável para pedido, permissões, handlers de ferramentas e resultado. O contrato de handoff continua sendo o validador da Fase C. Registrar `delegar` como ferramenta explícita no SDK quando a capacidade estiver presente, sob o mesmo permission handler. O callback valida o destino e o payload e devolve o resultado da validação. O despacho seguinte continua a cargo do mecanismo vigente. Quando a capacidade estiver ausente, registrar a indisponibilidade e preservar a auditoria em modo somente leitura, sem promover o despacho.
3. **Estado.** Juntar consumo de checkpoint e atualização de governança numa transação SQLite. Verificar sessão, checkpoint pendente e estado esperado na operação de escrita para impedir que uma tentativa atrasada consuma aprovação antiga ou sobrescreva transição posterior. Guardar somente o estado necessário e migrar de modo aditivo caso a caracterização prove essa necessidade. Testar que chamadas simultâneas, expiração e reapresentação do mesmo pedido não repetem o efeito de uma resposta. Uma vez que a sessão foi trocada de projeto, revalidar o contexto de autorização antes do despacho.
4. **HITL e encerramento.** Preservar o destino da resposta e a tarefa que possui cada future. Remover entradas pendentes após resposta, expiração, cancelamento ou erro, e recusar uma resposta tardia ou repetida sem reaproveitar aprovação. Checkpoints que já residem no SQLite são recuperáveis após reinício. Interações que dependem de um future em memória expiram com o processo e voltam a ser solicitadas quando necessário. Preservar isolamento de sessão e de projeto e a autorização pela política vigente.

### Capacidades por ambiente

| Ambiente | Evidência e responsabilidade |
| --- | --- |
| Gateway headless | Exercitar streaming, contexto, tools, perguntas humanas e persistência nas rotas, com clientes do SDK simulados. A resolução de agente, modelo e skills usa as configurações já montadas pelo gateway. |
| Runner headless | Verificar o contrato da sessão e a ferramenta registrada capturando `create_session`. Exercitar handoff válido e inválido no callback efetivamente entregue ao adaptador, além do caminho sem suporte. A trilha e os limites permanecem no caso de uso. |
| IDE e Codex | Inventariar capacidades e limitações a partir dos bindings e instruções do repositório. Declarar como dependentes do host a delegação, as tools, o modelo, os recibos e seus hooks quando a execução não for exercitada. |

## Microtarefas e verificação incremental

Rodar da raiz do repositório após definir em PowerShell os caminhos locais dos dois pacotes no processo do teste.

```powershell
$env:PYTHONPATH = "$(Resolve-Path 'tools/headless-governance-runner/src');$(Resolve-Path 'deploy/local-chat-gateway/src')"
$env:PYTHONDONTWRITEBYTECODE = '1'
```

- [x] **T-01** Fixar a sequência observável de cada stream e o encerramento em sucesso, erro, timeout e cancelamento.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/tests/unit/test_sdk_session.py`, `deploy/local-chat-gateway/tests/integration/test_routes_models.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_sdk_session.py deploy/local-chat-gateway/tests/integration/test_routes_models.py`.
- [x] **T-02** Comparar e consolidar a preparação da sessão, os guardas nativos duplicados e o consumo da fila quando a política e a ordem de eventos forem equivalentes.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py`, `deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py`, `deploy/local-chat-gateway/tests/unit/test_sdk_session.py`, `deploy/local-chat-gateway/tests/unit/test_permission_policy.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_sdk_session.py deploy/local-chat-gateway/tests/unit/test_permission_policy.py`.
- [x] **T-03** Reusar o gerenciamento de interações pendentes no SDK e verificar liberação única, resposta idempotente e limites de sessão ou projeto onde exista identidade verificável.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py`, `deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py`, `deploy/local-chat-gateway/tests/unit/test_sdk_session.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_sdk_session.py`.
- [x] **T-04** Fixar a interface do pedido de auditoria e levar o callback construído pelo caso de uso até o adaptador. Testar opções capturadas na criação da sessão e o callback registrado com payloads válidos e inválidos.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py`, `tools/headless-governance-runner/src/governance_runner/runner/use_cases.py`, `tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py`, `tools/headless-governance-runner/tests/runner_unit/test_TC12_handoff_contract.py`, `tools/headless-governance-runner/tests/runner_unit/test_runner_agent_audit.py`.
  - `verification_command` `.\.venv\Scripts\python.exe -m pytest -c tools/headless-governance-runner/pyproject.toml -q tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py tools/headless-governance-runner/tests/runner_unit/test_TC12_handoff_contract.py tools/headless-governance-runner/tests/runner_unit/test_runner_agent_audit.py`.
- [x] **T-05** Caracterizar efeitos de duplicatas e implementar atualização transacional do checkpoint e da sessão com comparação do estado vigente. Testar concorrência com SQLite em arquivo e rollback diante de falha entre as atualizações.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/session_store.py`, `deploy/local-chat-gateway/tests/integration/test_session_store.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/integration/test_session_store.py`.
- [x] **T-06** Usar a operação transacional na entrada HTTP e verificar retomada, versões anteriores do estado, deriva, troca de projeto e expiração. Confirmar que uma resposta repetida ou obsoleta não redispara o SDK.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py`, `deploy/local-chat-gateway/src/local_chat_gateway/checkpoint_engine.py`, `deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py`, `deploy/local-chat-gateway/tests/unit/test_checkpoint_engine.py`, `deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py`, `deploy/local-chat-gateway/tests/integration/test_governance_phase4.py`, `deploy/local-chat-gateway/tests/integration/test_governance_phase5.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_checkpoint_engine.py deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py deploy/local-chat-gateway/tests/integration/test_governance_phase4.py deploy/local-chat-gateway/tests/integration/test_governance_phase5.py`.
- [x] **T-07** Preservar correlação, histórico e contadores diante de fechamento repetido ou tardio, exercitando o registro de turno e a telemetria com fixtures existentes.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py`, `deploy/local-chat-gateway/src/local_chat_gateway/turn_recorder.py`, `deploy/local-chat-gateway/src/local_chat_gateway/telemetry.py`, `deploy/local-chat-gateway/tests/unit/test_sdk_session.py`, `deploy/local-chat-gateway/tests/unit/test_telemetry.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_sdk_session.py deploy/local-chat-gateway/tests/unit/test_telemetry.py`.
- [x] **T-08** Anexar resultados, matriz de capacidade por host, lista de arquivos do patch e parecer pós-execução ao plano.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `docs/plans/governance/20261130-090000-governance-maintenance-runtime-fase-d.md`, `docs/plans/implementation/20261130-090000-governance-maintenance-runtime-fase-d.md`.
  - `verification_command` `.\.venv\Scripts\python.exe -m tools.governance_sync --check`.

## Critérios de aceitação e regressão

- Cada stream mantém o contrato de eventos aceito por seus consumidores nos caminhos de sucesso, falha, cancelamento, encerramento antecipado e timeout. A UI é verificada com os testes de transporte e com os scripts de lint/build disponíveis em `apps/web`.
- Simular um erro durante a atualização transacional e provar que o checkpoint fica pendente. Cobrir sessão reaberta, checkpoint vencido, turnos duplicados e eventos deslocados ou tardios. Confirmar negação de autorização fora do projeto e comportamento de sessão histórica com dados incompletos.
- Provar que a criação da sessão de auditoria recebe o handler, que o SDK simulado chama o objeto registrado e que argumentos inválidos ou destino fora da decisão são rejeitados. Confirmar ausência de ampliação de permissões ou de despacho aninhado automático.
- Executar o gateway a partir da raiz com o arquivo de configuração do pacote. Executar as suítes completas do runner em seu diretório e o gate de CI `tests/routing_gate`, `tests/governance_audit` e `tests/operational_flow`. Rodar `python -m tools.governance_sync --check`. Anexar totais e indicar quando SDK, recuperação após reinício ou UI foram verificados com dublês ou por testes de integração.
- Registrar o estado local antes de cada lote. Confrontar cada patch com seus `target_files` e a allowlist. Só retomar alterações fora desse escopo após revisão do Gate 2.

## Blast radius e reversão

O patch pode afetar o ciclo da sessão Copilot, os dois protocolos de streaming e as transações do SQLite do gateway. Capturar snapshots e hashes dos alvos antes de editar. Em caso de regressão, desfazer somente as mudanças do lote em causa. Se houver migração aditiva, conferir que o código anterior ainda leia o estado que existia antes do lote e manter o arquivo SQLite. Reexecutar as verificações focadas após a reversão.

## Parecer do Revisor Cético Pré-HITL (R-064)

Revisão direta do Codex, conforme autorização para trabalhar sem subagentes. A independência é a ressalva registrada. A revisão considerou três falhas concretas. Cancelamento pode deixar um future pendente, dois consumidores podem reutilizar a mesma aprovação e um teste isolado de handoff pode passar enquanto o SDK deixa de registrar a ferramenta. As provas exigidas cobrem os respectivos caminhos de execução. Os comandos das microtarefas usam arquivos existentes e o escopo mantém os contratos públicos e as permissões vigentes.

## Aprovação humana (R-064)

Gate 2 aprovado pelo usuário em 2026-11-30.


## Recibo de execução da Fase D

- **Streaming e HITL.** A classificação de permissões nativas e o consumo da fila passaram a ser compartilhados pelos streams OpenAI-compatible e AG-UI. O AG-UI usa o mesmo ciclo de heartbeat, timeout e cleanup para elicitação, pergunta e edição. O fechamento cancela interações pendentes e grava o turno uma vez. A configuração de eventos e o formato de saída de cada stream seguem seus adaptadores.
- **Handoff no runner.** O caso de uso inclui o callback em `SDKRequest`. O adaptador usa a capacidade de ferramentas do cliente para registrar `delegar`, aplica o permission handler e valida o destino declarado e o payload. O SDK sem suporte segue pelo caminho somente leitura, com a ferramenta nativa `task` excluída para a auditoria. As decisões de permissão usam os tipos nativos quando o SDK os oferece.
- **SQLite.** O consumo de um checkpoint e as mudanças da sessão são gravados em uma transação, após comparar o estado esperado. A concorrência no teto diário usa a mesma reserva atômica em cada entrada HTTP. A migração adiciona `projeto_escopo` sem invalidar linhas históricas. A troca de vínculo encerra fluxo, checkpoints e aprovações do projeto anterior antes do despacho seguinte.

### Evidências e limites

| Caminho | Verificação |
| --- | --- |
| Gateway, HTTP e SQLite | Concorrência da reserva e do checkpoint, rollback injetado após o consumo, reinício expirado, reapresentação com ID e troca de projeto com despacho bloqueado. |
| Streaming e interações | Testes de transporte e permissão para os adaptadores atuais. Cancelamento e timeout limpam o future e encerram o heartbeat. Fechamento antecipado do AG-UI persiste uma vez. |
| Runner SDK | Um dublê captura `create_session` e chama a ferramenta registrada com payload e destino válidos e inválidos. O contrato da wheel instalada foi conferido localmente, sem iniciar sessão autenticada. |
| IDE e Codex | Os controles específicos de ferramentas, sessão, armazenamento e hooks seguem os contratos dos hosts. A execução desta fase verificou os adaptadores headless. |

A proteção de reapresentação HTTP distingue uma resposta que carrega o ID do checkpoint e a corrida entre requisições que já observaram a pendência. Um número isolado depois de resolvido pode ser uma nova mensagem. O contrato atual não fornece identidade de requisição para distingui-lo. Checkpoints no SQLite sobrevivem ao reinício dentro do TTL. Interações em memória dependem do processo ativo.

### Verificação final

- Runner, **497 testes aprovados**. Gateway, **402 aprovados**. Gate canônico de CI, **1.153 aprovados e 5 falhas esperadas**. Verificação de sincronização, **21 artefatos e zero divergências**.
- Lint e build de `apps/web` passaram. O Vitest informou ausência de arquivos de teste na aplicação. As evidências de streaming vieram das suítes do gateway.
- O diff deste lote foi conferido contra os hashes da allowlist e passou no `git diff --check`. A revisão pós-execução foi direta, conforme autorização.
