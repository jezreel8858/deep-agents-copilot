---
status: COMPLETED
approved: true
approved_by: usuário
approved_at: '2026-11-30'
author: Codex
author_ref: Codex
plan_type: implementation
tier: full
created_at: "2026-11-30"
session_id: sess-evolucao-estabilizacao-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-evolucao-estabilizacao-20261130
parent_plan_ref: docs/plans/governance/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md
related-planning-doc: docs/plans/implementation/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md
plan_ref: docs/plans/governance/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md
reviewer: null
reviewed_directly_by: Codex
review_mode: direct_review_approved_by_user
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_review_mode: direct
post_exec_reviewed_at: '2026-11-30'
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
  - tools/headless-governance-runner/src/governance_runner/synth/use_cases.py
  - tools/headless-governance-runner/src/governance_runner/synth/golden.py
  - tools/headless-governance-runner/src/governance_runner/cli.py
  - tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
  - tools/headless-governance-runner/src/governance_runner/synth/evaluator.py
  - tools/headless-governance-runner/src/governance_runner/synth/diagnostic_exporter.py
  - tools/headless-governance-runner/tests/runner_unit/test_cli.py
  - tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
  - tools/headless-governance-runner/tests/synth_unit/test_blind_eval.py
  - tools/headless-governance-runner/tests/synth_unit/test_budget_gate.py
  - tools/headless-governance-runner/tests/synth_unit/test_diagnose.py
  - tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b1_schema.py
  - tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b3_diagnostics.py
  - tools/headless-governance-runner/tests/synth_unit/test_graph_seeding.py
  - tools/headless-governance-runner/tests/synth_unit/test_golden.py
  - tools/headless-governance-runner/tests/synth_e2e/conftest.py
  - tools/headless-governance-runner/tests/synth_e2e/test_pipeline_e2e.py
  - tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_workflows.md
  - tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_workflows.yaml
  - tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_edges_only.md
  - CHANGELOG.md
  - docs/plans/implementation/20261130-070000-governance-maintenance-estabilizacao-runner-sintetico.md
rollback_plan:
  estrategia: reverter_exclusivamente_o_patch_deste_lote
  arquivos_afetados:
    - tools/headless-governance-runner/src/governance_runner/synth/use_cases.py
    - tools/headless-governance-runner/src/governance_runner/synth/golden.py
    - tools/headless-governance-runner/src/governance_runner/cli.py
    - tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
    - tools/headless-governance-runner/src/governance_runner/synth/evaluator.py
    - tools/headless-governance-runner/src/governance_runner/synth/diagnostic_exporter.py
    - tools/headless-governance-runner/tests/runner_unit/test_cli.py
    - tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
    - tools/headless-governance-runner/tests/synth_unit/test_blind_eval.py
    - tools/headless-governance-runner/tests/synth_unit/test_budget_gate.py
    - tools/headless-governance-runner/tests/synth_unit/test_diagnose.py
    - tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b1_schema.py
    - tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b3_diagnostics.py
    - tools/headless-governance-runner/tests/synth_unit/test_graph_seeding.py
    - tools/headless-governance-runner/tests/synth_unit/test_golden.py
    - tools/headless-governance-runner/tests/synth_e2e/conftest.py
    - tools/headless-governance-runner/tests/synth_e2e/test_pipeline_e2e.py
    - tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_workflows.md
    - tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_workflows.yaml
    - tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_edges_only.md
    - CHANGELOG.md
---

# Estabilização da avaliação sintética e do CLI do runner

## Escopo aprovado para planejamento

O usuário aprovou a abertura deste lote em 30/11/2026 após revisar o [recibo da Fase B](../implementation/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md). O lote trata as 32 falhas que restaram depois da migração dos dois primeiros arquivos do avaliador. Mutações dos alvos abaixo dependem do Gate 2 específico deste documento.

## RCA Upstream

- **Origem.** A implementação atual do runner combina a API do avaliador textual, um cliente SDK de auditoria baseado em `invoke(SDKRequest)`, um schema de armazenamento v4 e diagnósticos com métricas adicionais. Parte dos testes usa parâmetros, retornos e expectativas de versões anteriores. Há também divergências em produção. A geração e o diagnóstico resolvem por padrão `tests/evals/routing_golden_set.yaml`, ausente no checkout, enquanto a fonte canônica está em `.github/agents/evals/casos-roteamento.yaml`. A fábrica do CLI entrega um cliente com `invoke` a um avaliador que chama `avaliar`. A exportação com um identificador inexistente chega à integridade referencial do SQLite.
- **Análise de escape.** A coleta integral abortava em dois imports antes de testar as entradas restantes. Com esses imports migrados, o runner executou 482 casos, com 450 aprovações e 32 falhas. Os mesmos 32 node IDs foram reproduzidos em uma cópia limpa de `8b332c6e3ae060f5b7b09f7a6e7ee58d7ce22d68`. O gateway e o gate de governança têm evidência própria registrada na Fase B.
- **Neutralização na fonte.** Ligar a referência padrão à fonte canônica. Adaptar o cliente existente ao caso de uso sintético sob as restrições de autorização vigentes. Migrar testes cujos contratos mudaram e revisar diferenças de serialização e sanitização antes de atualizar os arquivos de referência.

## Decisões e critérios por família

| Família | Falhas no baseline | Decisão e prova de paridade |
| --- | --- | --- |
| Orçamento e avaliação cega | 13 | Verificar validação anterior à criação do cliente, limite de chamadas, dados de avaliação cega e divisão entre pedido e instruções. Preservar testes negativos com dublês. |
| Schema SQLite | 7 | Exercitar v2 e v3 como versões de origem e v4 como destino. Verificar transações, backups existentes, idempotência, contagem de registros e colunas relevantes. |
| Diagnósticos e referências | 6 | Comparar categorias aos insumos, validar sanitização de Markdown e medir as métricas nas saídas persistidas. Normalizar quebras de linha na comparação de referência e revisar campos semanticamente diferentes antes de alterar fixtures. |
| CLI, pipeline e seeding | 6 | Exercitar o CLI normal e as funções públicas. Preservar operação offline em modo template, reutilizar configuração reconhecida e tornar identificadores ausentes erros controlados. |

O adaptador deve reutilizar a sessão e a política read-only existentes. O transporte deve manter o contrato de orçamento do caso de uso. A integração do CLI será testada com as respostas do SDK simuladas. Arquivos de relatório devem ser gerados em raiz autorizada. O pipeline deve tratar como dados as strings de diagnóstico recebidas de prompts e respostas, inclusive antes de renderizar Markdown. A atualização de referências exige comparação com a intenção original dos testes.

## Microtarefas

Os comandos iniciados por `python -m pytest -q tests/runner_unit/`, `tests/synth_unit/` ou `tests/synth_e2e/` partem de `tools/headless-governance-runner`. Para o CHANGELOG e o diff, usar a raiz do repositório.

| Tarefa | target_files | Comportamento | verification_command |
| --- | --- | --- | --- |
| T-01 | `tools/headless-governance-runner/src/governance_runner/synth/use_cases.py` | Resolver o conjunto de referência pelo caminho canônico e pelo contexto da instalação. Validar o run de avaliação antes de criar um filho de exportação. Preservar orçamento, retomada e persistência. | `python -m pytest -q tests/synth_unit/test_budget_gate.py` |
| T-02 | `tools/headless-governance-runner/src/governance_runner/synth/golden.py` | Reconciliar as contagens registradas com o YAML canônico da revisão. Manter a validação da taxonomia dos casos. | `python -m pytest -q tests/synth_unit/test_golden.py` |
| T-03 | `tools/headless-governance-runner/src/governance_runner/cli.py` | Conectar geração, avaliação e exportação às entradas atuais e verificar erros de uso antes de criar clientes ou gravar artefatos. | `python -m pytest -q tests/runner_unit/test_cli.py` |
| T-04 | `tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py` | Adaptar o cliente SDK à chamada de avaliação textual usando a sessão e o controle de ferramentas existentes. Preservar o contrato invoke e o escopo read-only da auditoria. | `python -m pytest -q tests/runner_unit/test_sdk_adapter.py` |
| T-05 | `tools/headless-governance-runner/src/governance_runner/synth/evaluator.py` | Normalizar a resposta do adaptador preservando a origem da rota, o custo reportado e a separação entre instruções confiáveis e pedido cego. | `python -m pytest -q tests/synth_unit/test_evaluator.py` |
| T-06 | `tools/headless-governance-runner/src/governance_runner/synth/diagnostic_exporter.py` | Escapar HTML não confiável em campos textuais do Markdown gerado e manter tabelas e YAML estáveis. | `python -m pytest -q tests/synth_unit/test_diagnose.py` |
| T-07 | `tools/headless-governance-runner/tests/runner_unit/test_cli.py` | Verificar CLI offline pelo diretório normal e por diretório alternativo, exportação com run existente e rejeição de run ausente. | `python -m pytest -q tests/runner_unit/test_cli.py` |
| T-08 | `tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py` | Comprovar com dublês o contrato do cliente de avaliação e a preservação das permissões da auditoria. | `python -m pytest -q tests/runner_unit/test_sdk_adapter.py` |
| T-09 | `tools/headless-governance-runner/tests/synth_unit/test_blind_eval.py` | Assegurar no transporte que resultado esperado e metadados do grafo não entram no pedido. Exercitar a restrição de ferramentas no adaptador. | `python -m pytest -q tests/synth_unit/test_blind_eval.py` |
| T-10 | `tools/headless-governance-runner/tests/synth_unit/test_budget_gate.py` | Migrar as chamadas públicas. Preservar valores válidos e inválidos, rejeição pré-SDK e contabilização. | `python -m pytest -q tests/synth_unit/test_budget_gate.py` |
| T-11 | `tools/headless-governance-runner/tests/synth_unit/test_diagnose.py` | Validar categorias emitidas para os dados do teste e sanitização de saída. Distinguir presença da categoria de cobertura A/B de ausência de insumo. | `python -m pytest -q tests/synth_unit/test_diagnose.py` |
| T-12 | `tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b1_schema.py` | Testar abertura de bancos v2 e v3, destino v4, backups, idempotência e preservação de linhas. Conferir versão e estrutura das tabelas. | `python -m pytest -q tests/synth_unit/test_synth_workflows_b1_schema.py` |
| T-13 | `tools/headless-governance-runner/tests/synth_unit/test_synth_workflows_b3_diagnostics.py` | Validar métricas via relatório persistido e YAML, compatibilidade sem workflow e serialização determinística com normalização de fim de linha. | `python -m pytest -q tests/synth_unit/test_synth_workflows_b3_diagnostics.py` |
| T-14 | `tools/headless-governance-runner/tests/synth_unit/test_graph_seeding.py` | Validar a geração padrão com fontes reais e manter a asserção de zero sementes de grafo quando desativadas. | `python -m pytest -q tests/synth_unit/test_graph_seeding.py` |
| T-15 | `tools/headless-governance-runner/tests/synth_unit/test_golden.py` | Conferir o caminho canônico e a quantidade real de casos por classe, com leitura do próprio arquivo publicado. | `python -m pytest -q tests/synth_unit/test_golden.py` |
| T-16 | `tools/headless-governance-runner/tests/synth_e2e/conftest.py` | Atualizar o dublê offline que é usado pelos casos de uso e pelo CLI. Manter as restrições de chamadas externas. | `python -m pytest -q tests/synth_e2e/test_pipeline_e2e.py` |
| T-17 | `tools/headless-governance-runner/tests/synth_e2e/test_pipeline_e2e.py` | Demonstrar geração, avaliação, exportação e promoção no ponto de entrada real, com banco e diretório de saída temporários. | `python -m pytest -q tests/synth_e2e/test_pipeline_e2e.py` |
| T-18 | `tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_workflows.md` | Atualizar a referência Markdown após validar semântica e sanitização. | `python -m pytest -q tests/synth_unit/test_synth_workflows_b3_diagnostics.py` |
| T-19 | `tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_workflows.yaml` | Reconciliar somente diferenças verificadas nas métricas serializadas de workflow. | `python -m pytest -q tests/synth_unit/test_synth_workflows_b3_diagnostics.py` |
| T-20 | `tools/headless-governance-runner/tests/synth_unit/golden/diagnostic_edges_only.md` | Preservar a referência sem workflows e revisar o efeito da sanitização. | `python -m pytest -q tests/synth_unit/test_synth_workflows_b3_diagnostics.py` |
| T-21 | `CHANGELOG.md` | Registrar o lote em Unreleased. | `python -m pytest -n 0 -q tests/governance_audit/test_changelog_integrity.py` |
| T-22 | `docs/plans/implementation/20261130-070000-governance-maintenance-estabilizacao-runner-sintetico.md` | Registrar os resultados e conferir a allowlist. | `git diff --check` |

## Checklist Defensivo Pré-Code-Review

- [ ] A geração template funciona offline com o conjunto de referência canônico.
- [ ] O caso de uso real do CLI conecta o transporte de avaliação em testes com dublês e preserva as decisões de menor privilégio.
- [ ] Avaliação cega, orçamento, retomada, SQLite e vínculos dos runs têm cobertura positiva e negativa.
- [ ] Campos textuais do relatório são tratados como dados e os snapshots representam diferenças verificadas.
- [ ] Executar a suíte integral do runner sem erros de coleta, falhas ou novos skips para ocultar os casos. Reexecutar os testes da extensão anterior, a integração do gateway afetada pelo SDK compartilhado, o gate de governança e `git diff --check`.
- [ ] Registrar comandos, ambientes, comparação com os 32 node IDs e resultados no recibo. A validação remota do SDK depende de credenciais e fica identificada separadamente.

## Blast radius e rollback

O CLI, o adaptador comum do SDK, a evolução SQLite, as referências e os relatórios são os pontos de verificação. O plano preserva bancos anteriores pelo caminho de migração vigente. O rollback reverte o patch deste lote sem restaurar bancos ou apagar artefatos do usuário. Bancos da validação são temporários. Uma revisão da Fase B após este lote usa os resultados do runner integral e a prova de compatibilidade do SDK compartilhado.

## Parecer do Revisor Cético Pré-HITL (R-064)

Revisão direta pelo Codex conforme a autorização para trabalhar sem subagentes. Ressalva de independência registrada. A revisão confere os alvos e distingue divergências de teste de regressões dos pontos de entrada. Qualquer mudança de produção fora dos destinos enumerados exige revisão de escopo antes da edição.

## Aprovação humana (R-064)

Gate 2 deste lote aprovado pelo usuário em 30/11/2026.

## Recibo do lote

| Verificação no Windows | Resultado |
| --- | --- |
| Runner integral — `python -m pytest -n 4 --dist worksteal -vv --tb=line` | 486 aprovações, zero falhas e zero erros de coleta. O baseline já coletável tinha 450 aprovações e 32 falhas. |
| Gateway integral — `python -m pytest -vv --tb=line` no ambiente equivalente ao CI | 392 aprovações, 485 avisos preexistentes. A primeira tentativa em paralelo excedeu o limite local. |
| Gate de governança — pytest em routing_gate, governance_audit e operational_flow | 1.153 aprovações e 5 xfails preexistentes. |
| `python -m tools.governance_sync --check` e `git diff --check` | Zero drift e ausência de problemas de whitespace. |

A geração offline lê o conjunto canônico, inclusive a partir de outro cwd. O CLI usa o adaptador de avaliação do cliente SDK no pipeline e mantém o transporte de auditoria. Nos testes, a chamada de avaliação separa as instruções do pedido, omite a rota esperada e nega operações de repositório. A exportação valida o run pai e usa o exportador existente para decidir a raiz autorizada. O diagnóstico mantém as métricas no YAML e registra o snapshot correspondente no banco. O teste de migração confirma v2 e v3 para v4, incluindo preservação de linhas e integridade referencial. Os snapshots de diagnóstico tiveram os IDs determinísticos reconciliados e as comparações agora são portáveis entre LF e CRLF.

**Revisão direta de conformidade** `PASS_WITH_WARNINGS`. Os arquivos alterados foram conferidos com as allowlists acumuladas. A revisão registrou 20 arquivos rastreados que constam da allowlist deste lote. A execução do pipeline e do SDK neste lote usou dublês offline. A execução remota com credenciais e a medição de billing permanecem sem homologação.
