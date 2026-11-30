---
status: COMPLETED
approved: true
approved_by: usuário
approved_at: '2026-11-30'
author: Codex
author_ref: Codex
plan_type: implementation
tier: full
created_at: '2026-11-30'
plan_ref: docs/plans/governance/20261130-050000-governance-maintenance-evolucao-estabilizacao.md
related-planning-doc: docs/plans/governance/20261130-050000-governance-maintenance-evolucao-estabilizacao.md
parent_plan_ref: docs/plans/governance/20261130-050000-governance-maintenance-evolucao-estabilizacao.md
session_id: sess-evolucao-estabilizacao-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-evolucao-estabilizacao-20261130
reviewer: null
reviewed_directly_by: Codex
critic_rubric_gaps: []
review_mode: direct_review_approved_by_user
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_review_mode: direct
post_exec_reviewed_at: '2026-11-30'
review_rounds: 1
review_verdict: PASS_WITH_NITS
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: Codex
allowed_files:
- tests/governance_audit/test_a2a_agentcard_compliance.py
- tests/governance_audit/test_agent_guardrails_regression.py
- tests/governance_audit/test_agent_headings_standardization.py
- tests/governance_audit/test_agent_model_tier_governance.py
- tests/governance_audit/test_agent_root_contract.py
- tests/governance_audit/test_angular_consolidation_governance.py
- tests/governance_audit/test_bug_fixer_blast_radius.py
- tests/governance_audit/test_changelog_integrity.py
- tests/governance_audit/test_database_consolidation_governance.py
- tests/governance_audit/test_e2e_writer_workflow_wiring.py
- tests/governance_audit/test_ejb_consolidation_governance.py
- tests/governance_audit/test_embedded_maven_runtime_governance.py
- tests/governance_audit/test_governance_smells.py
- tests/governance_audit/test_hybrid_model_routing_and_zero_noise_governance.py
- tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py
- tests/governance_audit/test_migration_engine_governance.py
- tests/governance_audit/test_otel_handoff_hydration_governance.py
- tests/governance_audit/test_perf_tuner_safety_gate.py
- tests/governance_audit/test_plan_lessons_harvester_governance.py
- tests/governance_audit/test_planner_preflight_v2_enforcement.py
- tests/governance_audit/test_playwright_mcp_frontend_governance.py
- tests/governance_audit/test_python_consolidation_governance.py
- tests/governance_audit/test_r064_otel_correlation_fields.py
- tests/governance_audit/test_react_consolidation.py
- tests/governance_audit/test_root_orchestrator_silent_execution_governance.py
- tests/governance_audit/test_router_agents.py
- tests/governance_audit/test_router_model_tier_fanout.py
- tests/governance_audit/test_router_return_section_golden_master.py
- tests/governance_audit/test_source_docs_frontmatter_absence_governance.py
- tests/governance_audit/test_spring_boot_consolidation.py
- tests/governance_audit/test_spring_reactive_consolidation_governance.py
- tests/governance_audit/test_spring_reactive_perf_tuner_registration.py
- tests/governance_audit/test_struts_consolidation_governance.py
- tests/governance_audit/test_sync_execution_protocol_invariants.py
- tests/governance_audit/test_systemic_reuse_gate.py
- tests/governance_audit/test_template_sections.py
- tests/governance_audit/test_test_writer_mutation_awareness.py
- tests/governance_audit/test_universal_plan_materialization_governance.py
- tests/governance_audit/test_workflow_domain_exceptions.py
- tests/governance_audit/test_workflows_parity_and_gates.py
- tests/governance_audit/_helpers.py
- tests/governance_audit/test_root_instruction_file_budget.py
- tests/governance_audit/test_session_lifecycle_governance.py
- .github/agents/arch-advisor.agent.md
- .github/agents/developer.agent.md
- .github/agents/test-engineer.agent.md
- .github/agents/agent-root.agent.md
- docs/plans/governance/20261128-140000-governance-maintenance-session-lifecycle-cost-opt.md
- CHANGELOG.md
- docs/plans/implementation/20261130-050000-governance-maintenance-estabilizacao-fase-a.md
rollback_plan:
  estrategia: reverter_patch_do_lote
  arquivos_afetados:
  - tests/governance_audit/test_a2a_agentcard_compliance.py
  - tests/governance_audit/test_agent_guardrails_regression.py
  - tests/governance_audit/test_agent_headings_standardization.py
  - tests/governance_audit/test_agent_model_tier_governance.py
  - tests/governance_audit/test_agent_root_contract.py
  - tests/governance_audit/test_angular_consolidation_governance.py
  - tests/governance_audit/test_bug_fixer_blast_radius.py
  - tests/governance_audit/test_changelog_integrity.py
  - tests/governance_audit/test_database_consolidation_governance.py
  - tests/governance_audit/test_e2e_writer_workflow_wiring.py
  - tests/governance_audit/test_ejb_consolidation_governance.py
  - tests/governance_audit/test_embedded_maven_runtime_governance.py
  - tests/governance_audit/test_governance_smells.py
  - tests/governance_audit/test_hybrid_model_routing_and_zero_noise_governance.py
  - tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py
  - tests/governance_audit/test_migration_engine_governance.py
  - tests/governance_audit/test_otel_handoff_hydration_governance.py
  - tests/governance_audit/test_perf_tuner_safety_gate.py
  - tests/governance_audit/test_plan_lessons_harvester_governance.py
  - tests/governance_audit/test_planner_preflight_v2_enforcement.py
  - tests/governance_audit/test_playwright_mcp_frontend_governance.py
  - tests/governance_audit/test_python_consolidation_governance.py
  - tests/governance_audit/test_r064_otel_correlation_fields.py
  - tests/governance_audit/test_react_consolidation.py
  - tests/governance_audit/test_root_orchestrator_silent_execution_governance.py
  - tests/governance_audit/test_router_agents.py
  - tests/governance_audit/test_router_model_tier_fanout.py
  - tests/governance_audit/test_router_return_section_golden_master.py
  - tests/governance_audit/test_source_docs_frontmatter_absence_governance.py
  - tests/governance_audit/test_spring_boot_consolidation.py
  - tests/governance_audit/test_spring_reactive_consolidation_governance.py
  - tests/governance_audit/test_spring_reactive_perf_tuner_registration.py
  - tests/governance_audit/test_struts_consolidation_governance.py
  - tests/governance_audit/test_sync_execution_protocol_invariants.py
  - tests/governance_audit/test_systemic_reuse_gate.py
  - tests/governance_audit/test_template_sections.py
  - tests/governance_audit/test_test_writer_mutation_awareness.py
  - tests/governance_audit/test_universal_plan_materialization_governance.py
  - tests/governance_audit/test_workflow_domain_exceptions.py
  - tests/governance_audit/test_workflows_parity_and_gates.py
  - tests/governance_audit/_helpers.py
  - tests/governance_audit/test_root_instruction_file_budget.py
  - tests/governance_audit/test_session_lifecycle_governance.py
  - .github/agents/arch-advisor.agent.md
  - .github/agents/developer.agent.md
  - .github/agents/test-engineer.agent.md
  - .github/agents/agent-root.agent.md
  - docs/plans/governance/20261128-140000-governance-maintenance-session-lifecycle-cost-opt.md
  - CHANGELOG.md
---

# Plano de implementação da Fase A — estabilização

## Contexto e escopo

Este plano técnico implementa a Fase A aprovada no [Gate 1](../governance/20261130-050000-governance-maintenance-evolucao-estabilizacao.md), partindo de `8b332c6e3ae060f5b7b09f7a6e7ee58d7ce22d68` na branch `codex/evolucao-estabilizacao-deep-agents`. O escopo cobre a melhoria 01 e o restabelecimento do check de governança da melhoria 15. As fases B–F seguem com escopos próprios.

O [gate de governança Linux](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46372815184) publicou 1.055 aprovações, 180 falhas, 6 erros, 2 skips, 5 xfails e 8 warnings. A deduplicação do log pelo resultado, caminho e node ID confirmou 186 ocorrências em 40 arquivos. O [CI dos subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46372815191) confirmou 383 testes do gateway, 485 warnings e lint/build aprovados. O lint e o build também passaram no Windows. O gate local excedeu os limites de 210 s com `-n auto` e de 125 s com `-n 2`, sem contagem final. O gateway local, com o Copilot SDK opcional instalado, teve 371 aprovações, 12 falhas e 485 warnings. Onze falhas ocorreram em chamadas com bundle incompleto do SDK no Windows e uma foi uma asserção de telemetria que exige reprodução. A matriz abaixo parte do baseline Linux do gate.

## Arquitetura e decisões

- Validar a especialização pela tríade genérica em `.github/agents/`, pelo catálogo, pelo grafo e pelos oito YAMLs de stack em `.github/instructions/stack-contexts/`. Verificar o registro e a resolução de papéis, skills e adapters. Manter identificadores fixos para as oito stacks deliberadamente suportadas e derivar inventários que mudam por design.
- Reusar `tests/governance_audit/_helpers.py` para resolver fontes de contrato e comparar paridade. Preservar conjuntos mínimos explícitos quando representam uma exigência de segurança ou uma interface. Validar que a parametrização cobre o conjunto esperado e falha com associação ausente.
- Ler a execução declarativa do workflow e verificar a projeção com `tools.governance_sync`. A fonte deve explicar a etapa, o papel, a stack e o gate. O grafo e as projeções ficam como entradas de teste nesta fase.
- Corrigir o metadado de relacionamento do plano histórico na fonte. Os dois alvos existem. Preservar a trilha, manter a referência principal no campo que aceita um caminho e documentar o segundo alvo no corpo.
- Conferir as seis ferramentas do agente raiz contra a norma e a justificativa de cada capacidade. Preservar a política de menor privilégio. A asserção deve conferir o conjunto autorizado completo e detectar permissões extras.
- Reconciliar os papéis genéricos com a estrutura do template e suas capacidades reais. Testar a etapa responsável por delegação e o retorno do especialista. Uma falha de smell em um especialista, sozinha, não justifica ampliar suas permissões.
- Usar `[Unreleased]` como seção do changelog e manter a validação estrita das seções de release com versões e datas.

## Origem, escape e neutralização

O PR #69 substituiu os agentes de stack por papéis genéricos. Os PRs #70 e #71 consolidaram procedimentos e workflows. O check de push da `develop` falhou nos três merges. A Fase A migra os consumidores de teste das fontes legadas, corrige os metadados incompatíveis no ponto de origem e preserva os controles que precisam de cobertura funcional. Divergência de segurança ou de capacidade fora da lista aprovada deve ser registrada com sua prova e submetida à revisão de escopo.

O preflight de migração que reclama de diretórios antigos é uma função definida na própria suíte. O teste migrado deve verificar as entradas atuais e conservar os casos positivos, negativos e de mapeamento domínio/stack. A falha de referência do plano de ciclo de vida é uma divergência de formato de metadado. A presença de uma sexta ferramenta no agente raiz exige uma decisão de política baseada na norma, e os casos de guardrails precisam de verificações que falhem quando a proteção for retirada. O commit 2cc5557 inclui ctx_stats como adição explícita de diagnóstico ao agente raiz. Preserve as seis ferramentas aprovadas e rejeite permissões extras.

## Modelagem de ameaças e requisitos de segurança (Shift-Left)

O gateway, as credenciais e a configuração local ficam fora da alteração. Usar fixtures determinísticas de permissão e escopo existentes para a linha de base defensiva. Preservar negação por padrão, isolamento de workspace, restrição de ferramentas e os checkpoints de aprovação. Guardrails de execução, autoria e roteamento devem continuar detectando perda de capacidade após a migração. Casos com exigência de serviço externo serão descritos no recibo com a limitação de teste.

## Matriz de microtarefas atômicas

Cada linha tem um arquivo primário, uma verificação objetiva e um comando focado. Os nomes prefixados por `test_` na tabela residem em `tests/governance_audit/`. Em cada linha, `P nome.py` é o comando não interativo `python -m pytest -n 0 -q tests/governance_audit/nome.py`. Separar numa execução adicional todo caso que exigir verificação em processo consumidor. As contagens são casos únicos do CI, e as classes descrevem a triagem inicial do lote. Um caso pode mudar de classe após reproduzido.

| Tarefa | target_files | Base · classe | Resultado | verification_command |
| --- | --- | --- | --- | --- |
| T-01 | `test_a2a_agentcard_compliance.py` | 1 · B/D | Conferir cobertura de cards por ID e paridade com o catálogo | `P test_a2a_agentcard_compliance.py` |
| T-02 | `test_agent_guardrails_regression.py` | 7 · B/F | Migrar inventário, routers e guardrails Score 0/1 para papéis e rotas efetivas, incluindo os seis erros | `P test_agent_guardrails_regression.py` |
| T-03 | `test_agent_headings_standardization.py` | 1 · B | Verificar cabeçalhos em todos os agentes concretos descobertos | `P test_agent_headings_standardization.py` |
| T-04 | `test_agent_model_tier_governance.py` | 1 · B/D | Conferir catálogo completo e paridade de perfil por papel | `P test_agent_model_tier_governance.py` |
| T-05 | `test_agent_root_contract.py` | 1 · B/F | Manter allowlist exata das ferramentas autorizadas e restrição a ferramentas de leitura e orquestração | `P test_agent_root_contract.py` |
| T-06 | `test_angular_consolidation_governance.py` | 5 · B | Verificar papéis, adapters e skills Angular e ordem test-last | `P test_angular_consolidation_governance.py` |
| T-07 | `test_bug_fixer_blast_radius.py` | 6 · B/F | Preservar guarda de blast radius no desenvolvedor e no contrato aplicável de cada stack | `P test_bug_fixer_blast_radius.py` |
| T-08 | `test_changelog_integrity.py` | 1 · C | Distinguir Unreleased e releases com versão/data em posições e formatos válidos | `P test_changelog_integrity.py` |
| T-09 | `test_database_consolidation_governance.py` | 6 · B | Preservar advisory, especialistas de banco e adapters registrados | `P test_database_consolidation_governance.py` |
| T-10 | `test_e2e_writer_workflow_wiring.py` | 3 · B/D | Ligar a etapa E2E a test-engineer e à capacidade aplicável por stack | `P test_e2e_writer_workflow_wiring.py` |
| T-11 | `test_ejb_consolidation_governance.py` | 6 · B | Preservar papéis, adapters e invariantes especializados de EJB | `P test_ejb_consolidation_governance.py` |
| T-12 | `test_embedded_maven_runtime_governance.py` | 24 · B/F | Testar runtime embutido Java e exceções Python através de roles, contextos e referências | `P test_embedded_maven_runtime_governance.py` |
| T-13 | `test_governance_smells.py` | 4 · B/C/F | Validar ferramentas por papel, integridade de documentação e violações de contexto com política explícita | `P test_governance_smells.py` |
| T-14 | `test_hybrid_model_routing_and_zero_noise_governance.py` | 1 · B | Validar executores atuais do catálogo e contrato de handoff/modelo | `P test_hybrid_model_routing_and_zero_noise_governance.py` |
| T-15 | `test_markdown_ssot_counts_and_mermaid_sync.py` | 1 · B/D | Vincular inventário Markdown aos IDs e ao check do gerador | `P test_markdown_ssot_counts_and_mermaid_sync.py` |
| T-16 | `test_migration_engine_governance.py` | 6 · B | Verificar preflight por contexto registrado, com validação de domínio e casos negativos | `P test_migration_engine_governance.py` |
| T-17 | `test_otel_handoff_hydration_governance.py` | 1 · B | Cobrir todas as definições vivas e manter exigência de hidratação | `P test_otel_handoff_hydration_governance.py` |
| T-18 | `test_perf_tuner_safety_gate.py` | 10 · B/F | Testar gate de performance e regras defensivas nas stacks que o exigem | `P test_perf_tuner_safety_gate.py` |
| T-19 | `test_plan_lessons_harvester_governance.py` | 1 · B | Verificar extração de lições no planejador genérico e nos planejadores vigentes | `P test_plan_lessons_harvester_governance.py` |
| T-20 | `test_planner_preflight_v2_enforcement.py` | 8 · B/F | Verificar emissor, preflight e proibição de mutação por papel/stack | `P test_planner_preflight_v2_enforcement.py` |
| T-21 | `test_playwright_mcp_frontend_governance.py` | 19 · B/F | Preservar proprietários, ferramentas, fallback e evidência visual nos contextos frontend | `P test_playwright_mcp_frontend_governance.py` |
| T-22 | `test_python_consolidation_governance.py` | 7 · B | Verificar papéis, adapter Python e habilidades especializadas | `P test_python_consolidation_governance.py` |
| T-23 | `test_r064_otel_correlation_fields.py` | 1 · B/F | Cobrir todos os papéis efetivos com correlação e guardas de gate | `P test_r064_otel_correlation_fields.py` |
| T-24 | `test_react_consolidation.py` | 4 · B | Verificar contexto React, limites de UI e responsabilidades da tríade | `P test_react_consolidation.py` |
| T-25 | `test_root_orchestrator_silent_execution_governance.py` | 1 · B | Verificar propagação de R-063 nas entradas de roteamento atuais | `P test_root_orchestrator_silent_execution_governance.py` |
| T-26 | `test_router_agents.py` | 2 · B | Conferir routers realmente registrados e rotas por stack | `P test_router_agents.py` |
| T-27 | `test_router_model_tier_fanout.py` | 12 · B | Verificar fanout e perfis dos papéis atuais por rota de stack | `P test_router_model_tier_fanout.py` |
| T-28 | `test_router_return_section_golden_master.py` | 1 · B | Checar a projeção de retorno em todo o inventário aplicável | `P test_router_return_section_golden_master.py` |
| T-29 | `test_source_docs_frontmatter_absence_governance.py` | 1 · C | Preservar ausência de tokens legados e corrigir seus consumidores | `P test_source_docs_frontmatter_absence_governance.py` |
| T-30 | `test_spring_boot_consolidation.py` | 4 · B | Verificar papéis, adapter Spring Boot e limites de responsabilidade | `P test_spring_boot_consolidation.py` |
| T-31 | `test_spring_reactive_consolidation_governance.py` | 5 · B | Verificar papéis, adapter reativo e gate de performance | `P test_spring_reactive_consolidation_governance.py` |
| T-32 | `test_spring_reactive_perf_tuner_registration.py` | 5 · B | Provar especialização reativa via skill, contexto e papel genérico | `P test_spring_reactive_perf_tuner_registration.py` |
| T-33 | `test_struts_consolidation_governance.py` | 6 · B | Verificar papéis, adapter Struts e critérios especializados | `P test_struts_consolidation_governance.py` |
| T-34 | `test_sync_execution_protocol_invariants.py` | 1 · B/D | Derivar universo de projeções do contrato de sincronização e manter prova de completude | `P test_sync_execution_protocol_invariants.py` |
| T-35 | `test_systemic_reuse_gate.py` | 2 · B/F | Testar destino Python/Q3 atual e trava a favor de reúso sistêmico | `P test_systemic_reuse_gate.py` |
| T-36 | `test_template_sections.py` | 4 · B/C | Checar template, seções obrigatórias, inventário e divergências reais de perfis | `P test_template_sections.py` |
| T-37 | `test_test_writer_mutation_awareness.py` | 6 · B/F | Preservar testes de limites e critérios de mutação do test-engineer por contexto | `P test_test_writer_mutation_awareness.py` |
| T-38 | `test_universal_plan_materialization_governance.py` | 9 · B/D/F | Migrar planejadores para IDs atuais e preservar validação de links e materialização | `P test_universal_plan_materialization_governance.py` |
| T-39 | `test_workflow_domain_exceptions.py` | 1 · B/D | Validar exceção Angular por stack e papel usando o contrato test-last | `P test_workflow_domain_exceptions.py` |
| T-40 | `test_workflows_parity_and_gates.py` | 1 · B/D/F | Validar bifurcação Python e fail closed no grafo e na projeção | `P test_workflows_parity_and_gates.py` |
| T-41 | `_helpers.py` | B/D | Centralizar apenas a resolução comum usada por mais de um teste migrado | `P test_agent_count_per_stack_governance.py` |
| T-42 | `test_root_instruction_file_budget.py` | C | Reconciliar referência removida com a norma atual do orçamento | `P test_root_instruction_file_budget.py` |
| T-43 | `test_session_lifecycle_governance.py` | C | Reconciliar os tokens de governança removidos com o contrato de sessão vigente | `P test_session_lifecycle_governance.py` |
| T-44 | `.github/agents/arch-advisor.agent.md` | C/F | Alinhar a estrutura ao template preservando papel read-only | `P test_template_sections.py` |
| T-45 | `.github/agents/developer.agent.md` | C | Alinhar escopo e checklist às responsabilidades efetivas | `P test_template_sections.py` |
| T-46 | `.github/agents/test-engineer.agent.md` | C | Alinhar escopo e checklist às responsabilidades efetivas | `P test_template_sections.py` |
| T-47 | `.github/agents/agent-root.agent.md` | F | Conferir e ajustar a lista de ferramentas à norma aplicável | `P test_agent_root_contract.py` |
| T-48 | `docs/plans/governance/20261128-140000-governance-maintenance-session-lifecycle-cost-opt.md` | D | Corrigir o vínculo no frontmatter e preservar o segundo alvo na trilha | `P test_universal_plan_materialization_governance.py` |
| T-49 | `CHANGELOG.md` | C | Registrar o lote no bloco Unreleased | `P test_changelog_integrity.py` |
| T-50 | `docs/plans/implementation/20261130-050000-governance-maintenance-estabilizacao-fase-a.md` | D | Registrar evidência de execução e conformidade à allowlist | `git diff --check` |

## Plano de validação e critérios de passagem

1. Executar a matriz de microtarefas por família. Registrar cada node ID que mudar de alvo e seu comportamento equivalente. Para uma regressão corrigida, demonstrar o caso antes e depois.
2. Executar na raiz `python -m tools.governance_sync --check`, `python -m tools.toolsmith_verify` e `python -m pytest tests/routing_gate/ tests/governance_audit/ tests/operational_flow/ -n 2 -q -m "slow or not slow"`. Registrar resultados por sistema, warnings por categoria e qualquer diferença em relação ao comando de CI.
3. Executar no gateway `python -m pytest -q` e em `apps/web` `npm run lint` e `npm run build`. O primeiro reteste do gateway no Windows deve espelhar o ambiente de CI e instalar somente o extra dev, em um ambiente isolado sem SDK opcional. A validação defensiva focada usa `python -m pytest -q tests/unit/test_permission_policy.py` dentro do gateway.
4. Exigir zero falhas e erros nas suítes da fase, ausência de skips/xfails adicionados para ocultar condições e nenhuma perda de cobertura dos papéis, contextos e gates migrados. A execução Linux no SHA base é baseline. O recibo depois da mudança deve identificar separadamente ambiente e SHA/diff.
5. Validar o diff com `git diff --check` e comparar os arquivos alterados à allowlist. Registrar cobertura preservada, riscos, evidência de execução e alterações no CHANGELOG. Uma nova mudança de escopo exige atualizar o Gate 2.

## Blast radius e rollback

Os testes de auditoria e o metadado histórico têm como consumidores pytest e a trilha de planejamento. Os ajustes nos quatro perfis de agente podem afetar comportamento de seleção ou instruções de IDE. Registrar o contrato antes e depois e validar a paridade do catálogo, do grafo e dos Agent Cards. O plano autoriza somente mudanças estreitas nos quatro perfis listados, em torno de estrutura e menor privilégio, e exclui modificação da arquitetura de roteamento e do gateway. O rollback restaura somente o patch de implementação dos arquivos rastreados deste lote, preservando alterações locais anteriores e os recibos. Não há replay de sessão ou migração de dados.

## Checklist Defensivo Pré-Code-Review

- [ ] Cobertura de stacks e papéis demonstrada pelo catálogo e pelo consumidor.
- [ ] Guardrails de segurança exercitados com casos positivos e negativos e sem ampliação de privilégio.
- [ ] Handoffs e materialização aprovados em execução e em paridade documental.
- [ ] Testes, avisos e limitações registrados por ambiente.
- [ ] Allowlist confrontada com o diff e rollback reproduzível.

## Parecer do Revisor Cético Pré-HITL (R-064)

O Codex fez a revisão direta, conforme autorização do Gate 1 e a restrição de trabalhar sem subagentes. Ressalva de independência registrada. A revisão verificou que a matriz cobre os 40 arquivos com falha, relaciona cada alvo ao contrato atual e condiciona o aceite à preservação dos controles e aos resultados das suítes. A verificação estrutural do documento confere a allowlist e as contagens com a evidência de CI.

## Aprovação humana (R-064)

Gate 2 aprovado pelo usuário em 30/11/2026 para a execução técnica da Fase A.

## Recibo de execução e conformidade pós-execução

| Validação | Resultado verificado |
| --- | --- |
| Auditoria de governança, Windows | `python -m pytest tests/governance_audit/ -n 4 --dist worksteal -vv --tb=short -m "slow or not slow"` registrou 1.092 aprovações e 5 xfails preexistentes, sem falhas nem erros. |
| Roteamento e fluxo operacional, Windows | A suíte registrou 48 aprovações antes do limite local. Os 13 node IDs pendentes passaram em nova execução com dois workers. A união cobre exatamente os 61 IDs coletados. |
| Governança combinada | 1.153 aprovações e 5 xfails na execução por lotes, sem falhas nem erros. A execução agrupada atingiu 99% e sofreu interrupção de worker pelo limite do host. A linha de base Linux tem outra topologia de teste. |
| Toolsmith e sincronização | `python -m tools.toolsmith_verify --core --json` passou. As verificações de protocolo, retornos e projeções registraram drift zero. As suítes das etapas padrão do Toolsmith foram executadas nos lotes acima. |
| Gateway, Windows | `python -m pytest -q --tb=short` no ambiente isolado com os extras de CI registrou 383 aprovações e 485 warnings. As 12 falhas da tentativa com SDK opcional deixaram de ocorrer no ambiente equivalente ao CI. A suíte de permissões local registrou 78 aprovações. |
| Frontend, Windows | ESLint e Next build, executados pelos binários definidos no package.json, saíram com código zero. |
| Git | 47 arquivos rastreados alterados, todos na allowlist, com 481 adições e 2.010 remoções. `git diff --check` passou. |

A revisão direta de conformidade conferiu a allowlist, os vínculos dos papéis de entrega e contextos, o preflight R-064, as restrições de escopo e menor privilégio, o roteamento, a exportação de Agent Cards e as projeções. Os testes parametrizados por arquivos de agentes removidos agora exercitam os papéis ativos, as skills e os pontos de entrada declarados. O changelog registra o lote em Unreleased.

O agente raiz preserva `ctx_stats`, introduzido explicitamente em `2cc5557`. Os executores mantêm Zero Noise e o planejador mantém os gates de materialização, revisão e aprovação. A alteração preserva o fluxo documentado de validação visual por MCP ou CLI. Uma sessão real do SDK opcional e uma jornada Playwright real com credenciais ficam pendentes de homologação.

**Parecer direto pós-execução** `PASS_WITH_WARNINGS`. Os cinco xfails estão associados aos bits de execução dos scripts. A matriz documental de Agency Score ainda cita agentes removidos e deve ser reconciliada durante a fase de orquestração. A evidência Linux corresponde ao commit base. O diff foi validado no Windows.
