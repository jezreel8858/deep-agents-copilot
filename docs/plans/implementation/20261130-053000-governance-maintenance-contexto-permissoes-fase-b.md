---
status: COMPLETED
approved: true
approved_by: usuário
approved_at: "2026-11-30"
author: Codex
author_ref: Codex
plan_type: implementation
tier: full
created_at: "2026-11-30"
session_id: sess-evolucao-estabilizacao-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-evolucao-estabilizacao-20261130
parent_plan_ref: docs/plans/governance/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md
related-planning-doc: docs/plans/governance/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md
plan_ref: docs/plans/governance/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md
reviewer: null
reviewed_directly_by: Codex
review_mode: direct_review_approved_by_user
implementation_verification: passed_with_warnings
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_review_mode: direct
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
allowed_files:
  - tools/headless-governance-runner/src/governance_runner/routing/stack_context.py
  - tools/headless-governance-runner/tests/routing_unit/test_stack_context.py
  - deploy/local-chat-gateway/src/local_chat_gateway/projects_catalog.py
  - deploy/local-chat-gateway/tests/unit/test_projects_catalog.py
  - deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
  - deploy/local-chat-gateway/src/local_chat_gateway/config.py
  - deploy/local-chat-gateway/tests/unit/test_config.py
  - deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
  - deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
  - deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
  - deploy/local-chat-gateway/tests/unit/test_permission_policy.py
  - deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
  - deploy/local-chat-gateway/tests/unit/test_sdk_session.py
  - tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
  - tools/headless-governance-runner/src/governance_runner/runner/use_cases.py
  - tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
  - deploy/local-chat-gateway/docker-compose.yml
  - deploy/local-chat-gateway/README.md
  - CHANGELOG.md
  - docs/plans/implementation/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md
  - tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
  - tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b2_extraction.py
rollback_plan:
  estrategia: reverter_o_patch_aprovado_e_restaurar_os_defaults_do_lote
  arquivos_afetados:
    - tools/headless-governance-runner/src/governance_runner/routing/stack_context.py
    - tools/headless-governance-runner/tests/routing_unit/test_stack_context.py
    - deploy/local-chat-gateway/src/local_chat_gateway/projects_catalog.py
    - deploy/local-chat-gateway/tests/unit/test_projects_catalog.py
    - deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
    - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
    - deploy/local-chat-gateway/src/local_chat_gateway/config.py
    - deploy/local-chat-gateway/tests/unit/test_config.py
    - deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
    - deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
    - deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
    - deploy/local-chat-gateway/tests/unit/test_permission_policy.py
    - deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
    - deploy/local-chat-gateway/tests/unit/test_sdk_session.py
    - tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
    - tools/headless-governance-runner/src/governance_runner/runner/use_cases.py
    - tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
    - deploy/local-chat-gateway/docker-compose.yml
    - deploy/local-chat-gateway/README.md
    - CHANGELOG.md
    - tools/headless-governance-runner/tests/synth_unit/test_evaluator.py
    - tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b2_extraction.py
---

# Plano técnico da Fase B — contexto e permissões

## Escopo e baseline

Implementar as melhorias 02, 05 e 07 aprovadas no [Gate 1](../governance/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md) sobre a Fase A validada, na branch `codex/evolucao-estabilizacao-deep-agents`. A Fase A registrou 1.153 aprovações no gate em Windows, 383 no gateway e 78 na política de permissões. A allowlist inclui 21 tarefas e arquivos do lote inicial e dois arquivos de teste aprovados na extensão. O roteamento geral, a interface e as aplicações externas vinculadas ficam fora deste lote.

Constatações na auditoria do código:

- `routes._preparar_turno_de_governanca` monta a mensagem sem um vínculo de módulo e persiste a transição antes da montagem. O loader de projetos já traduz raízes registradas para o caminho do container.
- `governance_pipeline.montar_contexto` concatena persona e instruções globais e corta o resultado em 32 KiB UTF-8. Em leitura com LF normalizado, 19 dos 34 pares de persona e núcleo ultrapassaram 32 KiB antes do banner. O maior par, do router, mediu 79.763 bytes. Trata-se de tamanho de arquivo, sem equivalência afirmada em tokens.
- O gateway seleciona dois handlers no preparo de turno, e o SDK também tem callbacks de autorização. O runner headless possui uma opção de escopo estrito e seu chamador de auditoria usa o default legado. O compose protege o filesystem raiz e monta o diretório de projetos com escrita.

## Decisões técnicas

### Resolução de stack

Colocar o resolver no pacote de governança que o gateway já usa. Reutilizar `.github/instructions/stack-contexts/*.yaml`, as skills, os adapters e o catálogo de projetos. Definir precedência explícita entre vínculo registrado, evidência do módulo sob a raiz autorizada e regras compatíveis do adaptador atual. Tratar stack desconhecida e módulo ambíguo com diagnóstico estável. Usar somente a parte comum para sessões sem vínculo quando essa operação não depende de stack. As operações que exigem stack confirmada devem devolver a pendência.

A saída identifica projeto, módulo, stack, papel, ordem de testes, artefatos selecionados e origem. Validar as referências sob a raiz confiável, distinguir ferramentas indisponíveis de referências inválidas e detectar conflitos ou ciclos quando existir navegação entre artefatos. Testar módulos mistos com fixtures, sem acesso aos projetos reais.

### Compilação de contexto

Manter as entradas existentes para chamadores legados e produzir a mensagem com o mesmo banner e o contrato headless. Separar núcleo obrigatório de material opcional antes da montagem. Preservar persona, instruções centrais e regras de autorização em blocos completos. Manter schemas inteiros. Deduplicar por conteúdo ou identidade verificável. Adaptadores e referências selecionados entram completos dentro do saldo. Registrar omissões, fontes e consumo sem incluir conteúdo sensível na telemetria.

Manter orçamento explícito em bytes UTF-8 onde o compilador não tenha contador confiável do modelo. Propor 96 KiB como default inicial, pois preserva o par obrigatório atual de 79.763 bytes com margem para o contrato do gateway. Validar todos os 34 pares antes de aceitar o novo default. Se o núcleo ultrapassar o limite, encerrar o turno com diagnóstico antes de enviar ao SDK ou persistir avanço. Reutilizar os mecanismos de cache disponíveis e vincular invalidação à origem e revisão dos artefatos.

### Fronteira de autorização

Usar a política do gateway como fonte para decisões de permissão em ambos os caminhos da API e nos callbacks SDK. Revisar por capacidade e efeito observável. Exigir escopo de projeto registrado e aprovação explícita quando a operação for mutativa. Escopo vazio ou desconhecido não autoriza escrita nem leitura de projeto. Leituras de governança só ocorrem por entradas autorizadas. Preservar Context Mode e CodeGraph nas capacidades que já têm escopo e necessidade demonstrada. Contratos de compatibilidade devem ser comprovados por fixtures positivas e negativas. Evitar material de teste que dependa de credenciais e executar testes locais com dados sintéticos.

A flag de governança continua a controlar integração com aprovação de etapas. Aplicar as restrições básicas também ao caminho conservador. O adaptador headless usa explicitamente escopo estrito em auditoria. No compose, propor montagem de projetos `ro` como padrão e opt-in explícito de `rw` para uma instalação que precise de escrita, com os modos e condições de aprovação documentados. Preservar `read_only`, tmpfs e capacidades mínimas existentes.

## Microtarefas e comandos

Cada linha tem um alvo primário. Comandos prefixados por **gateway** usam `deploy/local-chat-gateway` como cwd. Comandos prefixados por **runner** usam `tools/headless-governance-runner`. Os demais partem da raiz.

| Tarefa | target_files | Entrega | verification_command |
| --- | --- | --- | --- |
| T-01 · Resolver de stack | `tools/headless-governance-runner/src/governance_runner/routing/stack_context.py` | Resolve o módulo e o papel por fontes registradas, com diagnósticos e proveniência. | `runner · python -m pytest -q tests/routing_unit/test_stack_context.py` |
| T-02 · Casos de stack | `tools/headless-governance-runner/tests/routing_unit/test_stack_context.py` | Cobre oito stacks, módulos mistos, ferramentas indisponíveis, conflitos e referências inválidas. | `runner · python -m pytest -q tests/routing_unit/test_stack_context.py` |
| T-03 · Vínculo registrado | `deploy/local-chat-gateway/src/local_chat_gateway/projects_catalog.py` | Disponibiliza o vínculo de módulo validado preservando a API e entradas antigas. | `gateway · python -m pytest -q tests/unit/test_projects_catalog.py` |
| T-04 · Casos de vínculo | `deploy/local-chat-gateway/tests/unit/test_projects_catalog.py` | Confere vínculo de sessão, raiz canônica e projetos sem novos metadados. | `gateway · python -m pytest -q tests/unit/test_projects_catalog.py` |
| T-05 · Montagem do contexto | `deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py` | Preserva núcleo e contrato do agente. Seleciona blocos opcionais inteiros, com orçamento e proveniência. | `gateway · python -m pytest -q tests/unit/test_governance_pipeline.py` |
| T-06 · Casos do compilador | `deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py` | Valida UTF-8, limite obrigatório, contexto opcional, deduplicação, isolamento e cache. | `gateway · python -m pytest -q tests/unit/test_governance_pipeline.py` |
| T-07 · Configuração do orçamento | `deploy/local-chat-gateway/src/local_chat_gateway/config.py` | Valida orçamento em bytes e preserva o modo somente leitura como padrão. | `gateway · python -m pytest -q tests/unit/test_config.py` |
| T-08 · Casos de configuração | `deploy/local-chat-gateway/tests/unit/test_config.py` | Cobre defaults, parâmetro inválido e compatibilidade dos modos. | `gateway · python -m pytest -q tests/unit/test_config.py` |
| T-09 · Fronteira do gateway | `deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py` | Propaga módulo e política nos dois formatos de resposta e encerra a chamada sem persistir avanço em caso de núcleo inválido. | `gateway · python -m pytest -q tests/integration/test_governance_phase5.py` |
| T-10 · Casos de rota | `deploy/local-chat-gateway/tests/integration/test_governance_phase5.py` | Confirma paridade da preparação de turno e preservação do estado quando a preparação falha. | `gateway · python -m pytest -q tests/integration/test_governance_phase5.py` |
| T-11 · Política do gateway | `deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py` | Concentra decisões por capacidade, escopo, modo e aprovação, com motivos estáveis. | `gateway · python -m pytest -q tests/unit/test_permission_policy.py` |
| T-12 · Casos de decisão | `deploy/local-chat-gateway/tests/unit/test_permission_policy.py` | Cobre escopo ausente, desconhecidos, limites de projeto e operações aprovadas com fixtures. | `gateway · python -m pytest -q tests/unit/test_permission_policy.py` |
| T-13 · Fronteira SDK | `deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py` | Aplica a decisão em todos os callbacks relevantes, com a mesma semântica para streaming e respostas completas. | `gateway · python -m pytest -q tests/unit/test_sdk_session.py` |
| T-14 · Casos de callback | `deploy/local-chat-gateway/tests/unit/test_sdk_session.py` | Demonstra decisões equivalentes, preservação de eventos e fluxo read-only legítimo. | `gateway · python -m pytest -q tests/unit/test_sdk_session.py` |
| T-15 · Fronteira headless | `tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py` | Valida a origem do caminho e limita acesso do auditor ao escopo da solicitação. | `runner · python -m pytest -q tests/runner_unit/test_sdk_adapter.py` |
| T-16 · Chamada de auditoria | `tools/headless-governance-runner/src/governance_runner/runner/use_cases.py` | Envia escopo estrito explicitamente e preserva o contrato de auditoria sem arquivos elegíveis. | `runner · python -m pytest -q tests/runner_unit/test_sdk_adapter.py` |
| T-17 · Casos do auditor | `tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py` | Confere o adaptador com escopo definido, escopo vazio e pedido sem caminho. | `runner · python -m pytest -q tests/runner_unit/test_sdk_adapter.py` |
| T-18 · Montagem padrão | `deploy/local-chat-gateway/docker-compose.yml` | Configura workspace somente leitura por padrão e mantém opt-in operacional para instalação com escrita aprovada. | `docker compose -f deploy/local-chat-gateway/docker-compose.yml config --quiet` |
| T-19 · Contrato de implantação | `deploy/local-chat-gateway/README.md` | Documenta compatibilidade do orçamento, modos, volume e rollback. | `docker compose -f deploy/local-chat-gateway/docker-compose.yml config --quiet` |
| T-20 · Registro de entrega | `CHANGELOG.md` | Acrescenta entrada Unreleased da Fase B. | `python -m pytest -n 0 -q tests/governance_audit/test_changelog_integrity.py` |
| T-21 · Recibo do lote | `docs/plans/implementation/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md` | Confronta arquivos alterados com allowlist e registra a verificação. | `git diff --check` |
| T-22 · Contrato do avaliador | `tools/headless-governance-runner/tests/synth_unit/test_evaluator.py` | Migra extração, pontuação, avaliação cega, orçamento, persistência e retomada para as entradas vigentes. | `runner · python -m pytest -q tests/synth_unit/test_evaluator.py` |
| T-23 · Extração e exportação | `tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b2_extraction.py` | Migra extração de workflow, consistência, sementes e exportação Silver para o contrato atual. | `runner · python -m pytest -q tests/synth_unit/test_synth_workflows_b2_extraction.py` |

## Critérios de aceite e blast radius

1. Resolver as oito stacks e um monorepo misto por módulo e papel. Confirmar as ordens de teste vigentes, o caso de ambiguidade e a proveniência das decisões.
2. Executar testes de montagem com Unicode, orçamento insuficiente, opcionais omitidos e atualização de fonte. Confirmar que o maior núcleo do repositório cabe no default e que a configuração abaixo do obrigatório encerra a chamada previsivelmente.
3. Exercitar escopo definido e ausente, operações conhecidas e desconhecidas, leitura e proposta autorizadas, caminhos de streaming e resposta completa. Confirmar que configuração do compose renderiza em ambos os modos e que a aprovação é exigida independentemente da configuração de volume.
4. Rodar as suítes completas de gateway e do runner, a paridade com `python -m tools.governance_sync --check`, o conjunto de governança e `git diff --check`. Preservar a cobertura sobre dados anteriores e configurações existentes. Registrar limitações de execução de container e de SDK real.
5. Auditar o diff contra a allowlist. Se a integração exigir alterações em arquivos adicionais, rever o escopo antes da mutação.

Os impactos observáveis são o tamanho máximo da mensagem de contexto, os diagnósticos quando o vínculo não for resolvido e o default de montagem do diretório de projetos. O rollback reverte somente o patch aprovado deste lote e permite restaurar a configuração anterior do volume conforme a documentação. Os registros de sessão anteriores devem continuar legíveis.

## Checklist Defensivo Pré-Code-Review

- [ ] Núcleo crítico íntegro e falha anterior ao despacho quando o orçamento for insuficiente.
- [ ] Resolução e permissões vinculadas ao projeto e módulo em execução.
- [ ] Permissões de leitura e aprovação testadas com entradas normais do gateway e runner.
- [ ] Configuração, compatibilidade, rollback e evidências registrados.
- [ ] Allowlist confrontada com o diff.

## Parecer do Revisor Cético Pré-HITL (R-064)

O Codex aplicou a rubrica diretamente conforme a autorização para trabalho sem subagentes. A independência permanece uma ressalva declarada. Foram revisadas a capacidade do orçamento para os núcleos existentes, a ordem de persistência do turno, a compatibilidade de configuração e os testes que cobrem a fronteira de autorização. As mudanças de default propostas constam no escopo submetido ao Gate 2.

## Aprovação humana (R-064)

Gate 2 da Fase B aprovado pelo usuário em 30/11/2026 para o lote técnico acima.

## Recibo de execução e conformidade

| Verificação | Resultado no Windows |
| --- | --- |
| Gateway completo em ambiente equivalente ao CI | `python -m pytest -q --tb=short` registrou 392 aprovações e 485 avisos. Uma rodada anterior teve uma falha intermitente de telemetria. |
| Gateway após o ajuste final na preparação do turno | 37 aprovações nos testes de montagem e da API. Foram confirmados os 34 núcleos com o limite padrão, o bloqueio anterior ao despacho quando o núcleo excede o limite, a seleção de um único projeto e a separação entre a raiz autorizada e projetos irmãos. |
| Runner, stack e autorização de auditoria | 50 aprovações em `tests/routing_unit/test_stack_context.py`, `tests/runner_unit/test_sdk_adapter.py` e `tests/runner_unit/test_runner_agent_audit.py`. |
| Runner integral | A coleta parou em dois módulos de testes sintéticos que importam `avaliar_lote` e `PRE_ETAPAS_WORKFLOW`. Ambos os símbolos já estavam ausentes no módulo `synth/evaluator.py` no commit base. |
| Governança | 1.153 aprovações e 5 xfails preexistentes em auditoria, roteamento e fluxo operacional. Sincronização com drift zero. 24 validações dos planos passaram. |
| Compose | `docker compose config` aprovou as duas configurações. A montagem renderizada de `/workspaces` mostrou somente leitura em `ro` e escrita quando configurada explicitamente como `rw`. |
| Git | Todos os arquivos conferidos contra a allowlist acumulada. `git diff --check` passou. |

A resolução usa o diretório de execução configurado para selecionar um projeto registrado e o módulo correspondente. O compilador mantém o núcleo obrigatório inteiro, usa 96 KiB como limite padrão em bytes UTF-8 e gera proveniência e motivos de omissão. Skills ficam disponíveis por referência e podem ser abertas sob demanda. A política local avalia também os pedidos que o SDK classifica como leitura. O caminho com revisão de diff requer autorização do workflow e decisão explícita. O caminho compatível com OpenAI aceita leitura autorizada e direciona a escrita para o fluxo com revisão. A auditoria headless usa escopo estrito inclusive sem arquivos elegíveis.

A revisão de conformidade foi feita diretamente. Os testes usam fixtures para SDK e MCP. A integração real com esses serviços e o isolamento de um container em execução ficam pendentes. Não há medida comparável de tokens, latência de modelo ou solicitações premium.

## Extensão aprovada e validação integral do runner

A extensão desbloqueou a coleta. A implementação restringiu-se aos seguintes arquivos de teste:

- `tools/headless-governance-runner/tests/synth_unit/test_evaluator.py`
- `tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b2_extraction.py`

A extensão deve migrar os casos para as entradas atuais de extração e avaliação em lote, preservando a cobertura de consistência de workflow, pontuação, persistência e exportação. Validação com os dois módulos e a suíte integral do runner. O usuário aprovou a extensão de escopo em 30/11/2026. Os dois arquivos foram incluídos na allowlist. Qualquer regressão funcional comprovada será descrita e terá alteração de produção submetida em escopo próprio.


Os **52 testes dos arquivos migrados passaram**. A suíte completa executou todos os 482 casos, com **450 aprovações, 32 falhas e zero erros de coleta**. A comparação por node ID reproduziu as mesmas 32 falhas em uma cópia limpa do commit base `8b332c6e3ae060f5b7b09f7a6e7ee58d7ce22d68`, usando os módulos correspondentes.

Os casos remanescentes abrangem assinaturas obsoletas com `env`, expectativas sobre a versão SQLite do schema, conjunto de referência e diagnósticos, e falhas no fluxo CLI da avaliação. O avaliador espera a interface `avaliar(prompt, modelo=...)` e a fábrica usada pelo CLI entrega um cliente que declara `invoke(SDKRequest)`. Essa incompatibilidade de runtime já existe no commit base e exige escopo próprio. Nenhum arquivo de produção foi alterado nesta extensão.

**Resultado desta rodada.** O bloqueio de coleta foi resolvido. As falhas restantes foram encaminhadas a um lote técnico separado.

## Encerramento da Fase B

O [lote de estabilização do runner](20261130-070000-governance-maintenance-estabilizacao-runner-sintetico.md) encerrou as falhas que bloqueavam o aceite. A suíte integral do runner passou com 486 testes, a do gateway com 392 e o gate de governança com 1.153 e cinco xfails preexistentes. O parecer direto da Fase B é `PASS_WITH_WARNINGS` pela homologação externa de SDK e MCP ainda pendente e pelos avisos conhecidos.
