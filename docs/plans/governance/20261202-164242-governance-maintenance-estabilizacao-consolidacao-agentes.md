---
status: COMPLETED
approved: true
author: "@agent-auditor"
plan_type: governance
created_at: "2026-12-02"
related-planning-doc: "docs/plans/governance/20261202-060300-governance-maintenance-consolidacao-agents-onda-3.md"
baseline_commit: cfdea4437fb492fc1bfc42942ba6340abcf1f753
intencao_plano: corretivo
review_verdict: PASS
review_tier1: PASS
review_rounds: 2
reviewer: "@plan-critic"
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: "2026-12-02T20:25:42Z"
session_id: "sess-20261202-164242-estabilizacao-consolidacao-agentes"
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: "wf-governance-20261202-164242-estabilizacao-consolidacao-agentes"
parent_plan_ref: "N/A — plano raiz"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: PASS
  author_ref: "@agent-auditor"
allowed_files:
  - ".a2a/agentcards/pr-gatekeeper.agentcard.json"
  - ".github/agents/agent-router.agent.md"
  - ".github/agents/catalog.yaml"
  - ".github/agents/code-review.agent.md"
  - ".github/agents/debugger.agent.md"
  - ".github/agents/deep-search.agent.md"
  - ".github/agents/developer.agent.md"
  - ".github/agents/docs-engineer.agent.md"
  - ".github/agents/evals/casos-roteamento.yaml"
  - ".github/agents/pr-gatekeeper.agent.md"
  - ".github/agents/routing-graph.yaml"
  - ".github/agents/security-reviewer.agent.md"
  - ".github/agents/templates/agent-template.md"
  - ".github/agents/templates/research-agent.md"
  - ".github/agents/workflows.md"
  - ".github/agents/workflows/invariantes-e-protocolos.md"
  - ".github/agents/workflows/pipeline-templates.json"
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
  - ".github/skills/code-tracing/references/modo-triage.md"
  - ".github/skills/governance-audit-patterns/SKILL.md"
  - ".github/skills/governance-factory-patterns/references/workflow-invariants.md"
  - ".github/skills/jira-mcp/SKILL.md"
  - ".github/skills/plan-conformance-patterns/SKILL.md"
  - ".github/skills/requirements-engineering-patterns/references/modo-requirements.md"
  - ".github/skills/specialist-hybrid-advisory-implementation-patterns/references/modo-database.md"
  - ".github/skills/task-decomposition-patterns/references/modo-feature-planning.md"
  - "docs/plans/governance/20261202-164242-governance-maintenance-estabilizacao-consolidacao-agentes.md"
  - "tests/governance_audit/test_agent_guardrails_regression.py"
  - "tests/governance_audit/test_auditor_evidence_contract.py"
  - "tests/governance_audit/test_database_consolidation_governance.py"
  - "tests/operational_flow/casos-workflows.yaml"
  - "tests/operational_flow/test_operational_workflows.py"
  - "tests/routing_gate/test_routing_quality_gate.py"
  - "tools/agent_protocol_sync/sync_execution_protocol.py"
  - "tests/context_insight_visualizer/test_agent_invocations.py"
  - "tests/governance_audit/test_sync_execution_protocol_invariants.py"
  - ".github/prompts/validate.prompt.md"
  - ".github/prompts/plan.prompt.md"
  - ".github/skills/code-tracing/references/plan-template-bug-triage.md"
  - ".github/skills/documentation-writing-patterns/SKILL.md"
  - ".github/skills/governance-audit-patterns/references/smells-catalog-detailed.md"
  - ".github/skills/governance-factory-patterns/SKILL.md"
  - ".github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md"
  - ".github/skills/plan-conformance-patterns/references/plan-frontmatter-r064.md"
  - ".github/skills/refactoring-planning-patterns/references/plan-template-refactor.md"
  - ".github/skills/requirements-engineering-patterns/references/plan-template-requirements.md"
  - ".github/skills/specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md"
  - ".github/skills/task-decomposition-patterns/references/plan-template-feature.md"
  - ".github/skills/test-coverage-governance/references/plan-template-test-strategy.md"
  - "tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py"
  - "tools/headless-governance-runner/src/governance_runner/synth/golden.py"
---

# Estabilização da consolidação de agentes

## Escopo da manutenção e achados

Pedido de referência: missão de estabilização, §§1–8. Baseline da auditoria: `cfdea4437fb492fc1bfc42942ba6340abcf1f753`, branch `develop`. Rota `WORKFLOW-GOVERNANCE-MAINTENANCE`. Perfil de contingência `STRICT/UNKNOWN/PROVISIONAL` enquanto o avaliador de perfil não estiver disponível.

| Finding | Severidade | Evidência e contraprova no HEAD | Tarefas |
|---|---|---|---|
| F-01 · `CONFIRMED` · §1 | HIGH | Router §Jira, deriva do docs-engineer e skill jira-mcp atribuem escrita ao planejador. Catálogo e listas de ferramentas já dão as quatro operações de escrita ao pr-gatekeeper. O arch-advisor já só dispõe de capacidades Jira de leitura. | T-01 |
| F-02 · `CONFIRMED` · §2 | HIGH | Debugger, code-review, security-reviewer e deep-search autorizam modificações em texto local. Os modos requirements, triage e feature_planning contêm cláusulas conflitantes. O gerador inclui pós-mutação no debugger ao detectar `get_errors`, uma ferramenta diagnóstica. Invariantes e maintenance indicam materializador alternativo onde o Estado 2 e R-064 determinam docs-engineer. | T-02, T-03 |
| F-03 · `CONFIRMED` · §3 | MEDIUM | A matriz e o contrato do code-review apontam Score 3 pela superfície de terminal, enquanto cinco workflows afirmam Score 0 e o cabeçalho da tabela de revisores estende essa classificação ao code-review. O papel de revisor continua read-only. | T-04 |
| F-04 · `CONFIRMED` · §5 | HIGH | Release Readiness atribui a auditoria de migrations ao developer no grafo, molde e documentação. O modo database tem escopo executor e exige plano aprovado, que não é pré-requisito da revisão consultiva solicitada. | T-05 |

Os pontos a seguir orientam a revisão e a validação, sem tarefas de mutação próprias neste DRAFT:

- **§4, segurança.** Manter os 15 agentes e o `security-reviewer` nos checkpoints R-048.1 e nas revisões independentes de STRICT. O catálogo possui identidades e modelos distintos. A autorização deste plano se limita às inconsistências confirmadas e à preservação dos gates, inclusive receipts e vereditos por etapa. A inclusão de um modo especializado, migração e eventual remoção exigem evidência comportamental e aprovação específicas em etapa posterior, conforme os critérios cumulativos da missão. A referência de contexto é o DRAFT da Onda 4 em `docs/plans/governance/20261202-060400-governance-maintenance-consolidacao-agents-onda-4.md`, com baseline e escopo próprios.
- **§6, modelos.** Preservar a configuração atual. A documentação do VS Code descreve override explícito na invocação de subagentes no harness Local. Isso não demonstra seleção pelo modo operacional do projeto nem paridade entre modelos. O ensaio offline de arquitetura, feature planning e triagem terminou com 11 casos `NOT_RUN`, zero chamadas de modelo e código 1. A tentativa de execução real do SDK saiu com código 2 por falta de `COPILOT_SDK_TOKEN`. A avaliação pareada por fixtures com baseline `8b332c6e` retornou código 0, sem medir comportamento de modelos.
- **§7, handoffs.** Inspecionar identidades de etapa, transições e receipts. Um rótulo repetido do Estado 2 nas projeções de Requirements não comprova despacho duplicado. Manter etapas, aliases e gates enquanto não houver evidência de trabalho duplicado.

## Diagnóstico Forense — RCA Upstream (R-055 Q0)

**Classificação de Intenção:** `corretivo`.

| Finding | Origem Upstream (Fonte Geradora) | Análise de Escape (Falha de Contenção) | Neutralização na Fonte |
|---|---|---|---|
| F-01 | Divisão de capacidades já aplicada no catálogo, com instruções operacionais e skill legadas. | Sensores de ferramentas delimitam o executor, mas não provam concordância da rota por intenção e dos gates de persistência no texto operacional. | T-01 reconcilia os contratos de entrada, as capabilities e os casos existentes de roteamento. |
| F-02 | Texto local migrado, referências divergentes e predicado de geração que confunde `get_errors` com edição. | A verificação de sincronização confirma fidelidade ao gerador. A regressão existente do perfil de computação read-only não cobre toda capacidade diagnóstica nem as references. | T-02 corrige instruções e preserva as fronteiras. T-03 corrige a inferência e regenera o bloco. |
| F-03 | Trechos repetidos nos workflows ficaram desatualizados em relação à matriz e ao contrato. | Checar matriz e frontmatter sem cruzar a alegação textual permite o descompasso. | T-04 alinha as referências e amplia o sensor existente se necessário. |
| F-04 | O grafo e o molde de Release Readiness assumem o executor como auditor do próprio rollout. | Projeções e documentação aceitam o executor antigo como ator de revisão. A suíte verifica a existência da etapa, mas não garante a separação de papéis em todas as representações. | T-05 migra a etapa nas fontes, sincroniza as projeções e valida a consistência de ator, responsabilidade e controles. |

## Artefatos afetados e `allowed_files`

A lista do frontmatter é a união dos alvos das tarefas e deste DRAFT. Cada caminho externo ao plano de governança deve ser validado contra a fronteira da onda responsável. Arquivos derivados seguem os geradores existentes. Se uma execução exigir mudanças fora da lista, interromper o lote e submeter a alteração territorial à revisão.

## Plano de correção em lote (Plan-Then-Batch)

A execução declarativa passa pelo gate humano após o parecer pré-HITL. Python e testes seguem a Onda 4B via router, com plano de implementação vinculado, revisão e aprovação antes de mutar os respectivos arquivos. Encaminhar o gerador ao executor de código e os sensores ao test-engineer. As alterações do predicado e do bloco derivado devem terminar no mesmo estado de sincronização. A revisão pós-execução usa diff, evidências e recibos por etapa.

### T-01 · Jira e autorização externa — F-01

Alinhar router, deriva do docs-engineer, contrato do pr-gatekeeper, catálogo, skill e casos de roteamento existentes. Prévia e planejamento permanecem em memória no arch-advisor, com ferramentas Jira apenas de leitura. Enviar as quatro operações de persistência exclusivamente ao pr-gatekeeper. Criação e atualização exigem plano aprovado e confirmação explícita na própria etapa. Comentários e transições exigem a confirmação aplicável. Antes de transicionar, validar a transição via `jira_get_transitions`. Permitir o binding estritamente de leitura apenas para pr-gatekeeper e somente se o MCP do host anunciar a ferramenta. Bloquear a transição se a ferramenta ou a credencial estiver ausente ou inutilizável. Sincronizar o AgentCard do pr-gatekeeper com o exporter atual, que já serializa as ferramentas. A administração Jira pode seguir sem PR ou code review quando esses requisitos não se aplicarem. Reutilizar o mecanismo de modos existente somente se necessário. Exercitar localmente os casos de leitura, prévia, mutação autorizada ou bloqueada e administração sem PR, sem operações reais no Jira.

`target_files`

- `.github/agents/agent-router.agent.md`
- `.github/agents/docs-engineer.agent.md`
- `.github/agents/pr-gatekeeper.agent.md`
- `.github/agents/catalog.yaml`
- `.a2a/agentcards/pr-gatekeeper.agentcard.json`
- `.github/skills/jira-mcp/SKILL.md`
- `.github/agents/evals/casos-roteamento.yaml`
- `tests/routing_gate/test_routing_quality_gate.py`

`verification_command`

```text
python -m pytest -n 0 tests/routing_gate/test_routing_quality_gate.py tests/context_insight_visualizer/test_agent_invocations.py -q --tb=short
```

### T-02 · Escopo read-only e persistência — F-02

Corrigir cláusulas afirmativas locais e de references, incluindo checklist e passos do modo requirements. Manter planejamento em memória, inspeção, agregação, diagnóstico, reprodução autorizada, recibos e telemetria inerte. A persistência inicial do plano em DRAFT cabe ao docs-engineer, seguida da revisão R-065 e da aprovação humana. O governance-maintainer atua na execução pós-aprovação. Alinhar somente as notas que ainda admitem materializador alternativo para a persistência inicial, preservando referências legítimas à execução. Atualizar as regiões projetadas a partir do routing-graph. Alinhar as cláusulas de materialização inicial dos templates `agent-template.md` e `research-agent.md`. Neste último, corrigir as autorizações afirmativas a mutar e a cláusula pós-mutação na fonte aplicável, preservando inspeção. O batching executor do template operacional permanece coerente com o seu perfil. Estender o sensor existente apenas para lacunas confirmadas nas references e cláusulas operacionais.

`target_files`

- `.github/agents/debugger.agent.md`
- `.github/agents/code-review.agent.md`
- `.github/agents/security-reviewer.agent.md`
- `.github/agents/deep-search.agent.md`
- `.github/skills/requirements-engineering-patterns/references/modo-requirements.md`
- `.github/skills/code-tracing/references/modo-triage.md`
- `.github/skills/task-decomposition-patterns/references/modo-feature-planning.md`
- `.github/agents/workflows/workflow-governance-maintenance.md`
- `.github/agents/workflows/invariantes-e-protocolos.md`
- `.github/agents/workflows.md`
- `.github/agents/templates/agent-template.md`
- `.github/agents/templates/research-agent.md`
- `.github/agents/workflows/workflow-ui-layout.md`
- `.github/agents/workflows/workflow-technical-analysis.md`
- `.github/agents/workflows/workflow-release-readiness.md`
- `.github/agents/workflows/workflow-refactoring.md`
- `.github/agents/workflows/workflow-prompt-synthesis.md`
- `.github/agents/workflows/workflow-framework-migration.md`
- `.github/agents/workflows/workflow-feature-development.md`
- `.github/agents/workflows/workflow-dependency-vulnerability-remediation.md`
- `.github/agents/workflows/workflow-bug-fix.md`
- `.github/skills/governance-audit-patterns/SKILL.md`
- `.github/skills/plan-conformance-patterns/SKILL.md`
- `.github/agents/routing-graph.yaml`
- `tests/governance_audit/test_agent_guardrails_regression.py`

`verification_command`

```text
python -m pytest -n 0 tests/governance_audit/test_agent_guardrails_regression.py tests/governance_audit/test_project_adapter_materialization.py -q --tb=short
```

### T-03 · Geração do protocolo read-only — F-02

Remover `get_errors` da inferência de autoridade de mutação, preservando ferramentas de escrita e perfis que realmente autorizam esse comportamento. Regenerar o bloco afetado pela ferramenta oficial. Ampliar a contraprova existente para mostrar que um papel diagnóstico pode oferecer `get_errors` sem obter a cláusula de pós-mutação e que um executor legítimo continua a recebê-la.

`target_files`

- `tools/agent_protocol_sync/sync_execution_protocol.py`
- `.github/agents/debugger.agent.md`
- `tests/governance_audit/test_auditor_evidence_contract.py`

`verification_command`

```text
python tools/agent_protocol_sync/sync_execution_protocol.py --check
```

### T-04 · Agency Score em consumidores — F-03

Alinhar os cinco workflows ao Score 3 já estabelecido para code-review pela superfície real de `run_in_terminal`. Remover a generalização Score 0 na fonte do cabeçalho compartilhado e sincronizar a projeção. Alinhar também a reference de invariantes da factory, que atribui Score 0 ao code-review. Explicitar a diferença entre potencial de ferramentas, perfil operacional, modo ativo, execução proporcional ao risco e restrição read-only. Cobrir o desalinhamento no sensor existente, mantendo a classificação da matriz e o contrato read-only.

`target_files`

- `.github/agents/workflows/workflow-feature-development.md`
- `.github/agents/workflows/workflow-bug-fix.md`
- `.github/agents/workflows/workflow-refactoring.md`
- `.github/agents/workflows/workflow-framework-migration.md`
- `.github/agents/workflows/workflow-dependency-vulnerability-remediation.md`
- `.github/agents/routing-graph.yaml`
- `.github/skills/governance-factory-patterns/references/workflow-invariants.md`
- `.github/agents/workflows/invariantes-e-protocolos.md`
- `tests/governance_audit/test_agent_guardrails_regression.py`

`verification_command`

```text
python -m pytest -n 0 tests/governance_audit/test_agent_guardrails_regression.py -q --tb=short
```

### T-05 · Preflight de banco independente — F-04

Migrar o preflight de rollout no grafo e no molde de pipeline para code-review, com projeções atualizadas pelo gerador canônico. Alinhar o contrato e as evidências esperadas de cada papel: arch-advisor planeja e emite parecer, developer implementa e executa apenas com autorização, test-engineer verifica integridade/migration/rollback e code-review revisa evidências sem mutação. Manter os controles de rollback, idempotência, descontinuação antes de operações destrutivas, bind parameters, integridade, compatibilidade e vedação de DDL não autorizado em produção. Verificar que a auditoria consultiva prescinde de aprovação de implementação e que as etapas de execução continuam sujeitas aos gates vigentes.

`target_files`

- `.github/agents/routing-graph.yaml`
- `.github/agents/workflows/pipeline-templates.json`
- `.github/agents/workflows/workflow-release-readiness.md`
- `.github/agents/workflows/invariantes-e-protocolos.md`
- `.github/agents/catalog.yaml`
- `.github/agents/developer.agent.md`
- `.github/agents/code-review.agent.md`
- `.github/skills/specialist-hybrid-advisory-implementation-patterns/references/modo-database.md`
- `tests/operational_flow/casos-workflows.yaml`
- `tests/operational_flow/test_operational_workflows.py`
- `tests/governance_audit/test_database_consolidation_governance.py`

`verification_command`

```text
python -m pytest -n 0 tests/operational_flow/test_operational_workflows.py tests/governance_audit/test_database_consolidation_governance.py -q --tb=short
```


### Registro do plano

Este arquivo registra a aprovação e os pareceres após as respectivas manifestações. A verificação da criação do DRAFT consiste em validar seus bytes e seu hash via preflight R-064.

## Alternativas Rejeitadas

- Criar um agente ou workflow de Jira. O catálogo já contém o executor e as capacidades necessárias.
- Corrigir apenas o bloco gerado do debugger. A sincronização reproduziria a cláusula incorreta.
- Rebaixar Agency Score ou usar modo como sandbox. A superfície real de ferramentas permanece a base da classificação.
- Deslocar o security gate ou mudar modelos para atingir a contagem-alvo. A missão condiciona isso à evidência comportamental e à preservação das revisões independentes.
- Fundir etapas pelo nome do executor. A decisão deve considerar identidade, entradas, evidências, receipting e veredito.

## Reúso sistêmico e validação

Baseline da auditoria: 60 testes direcionados aprovados e `python -m tools.governance_sync --check` com drift zero.

- **Q1 (reúso).** Reutilizar as skills de Jira, protocolos R-064 a R-068, o grafo, moldes, sensores e evals existentes.
- **Q2 (propagação).** Sincronizar os blocos de protocolo, os artefatos governados pelo grafo e AgentCards com os geradores existentes. Conferir o diff gerado contra `allowed_files` antes de prosseguir.
- **Q3 (detecção).** Estender os testes indicados nas tarefas apenas nas lacunas confirmadas. Cobrir a concordância de Jira, cláusulas afirmativas read-only, Agency Score e o ator do preflight. Executar regressões das cadeias R-064/R-065/R-068, STRICT, security gates, orçamento de instruções e referências órfãs na suíte existente.
- Executar `python -m pytest -n 2 tests/governance_audit/ tests/routing_gate/ tests/operational_flow/ -q -m "slow or not slow" --tb=short`, `python -m pytest -n 2 tests/evals tests/context_insight_visualizer -q --tb=short`, `python tools/agent_protocol_sync/sync_execution_protocol.py --check`, `python tools/agent_router_return_sync/sync_router_return.py --check`, `python tools/agentcard_exporter/export_agentcards.py --check` e `python -m tools.governance_sync --check`.
- Executar `python -m tests.evals.evolution_pair_eval --baseline-ref 8b332c6e3ae060f5b7b09f7a6e7ee58d7ce22d68` para a cobertura offline existente. Reportar separadamente testes estruturais, fixtures, casos `NOT_RUN` e chamadas reais de modelo. A validação da consolidação do security-reviewer requer evidência que não está no DRAFT atual.

## Rollback e critério de pronto

Se houver regressão, reverter apenas os hunks do finding afetado e, quando necessário, rodar novamente seu gerador na fonte restaurada. Preservar alterações alheias e repetir o sensor da tarefa. Se as fronteiras de Jira, R-064/R-065/R-068 ou um gate de segurança divergirem, interromper a execução e deixar o plano pendente de revisão. Não usar operações Git destrutivas.

Considerar pronto após testes e sincronizações aplicáveis com resultados registrados, validação do diff pelo Evidence Gate do agent-auditor e publicação do relatório pedido no §10 da missão. Distinguir indicação offline de paridade comportamental demonstrada. Registrar riscos residuais e número de agentes ativos.

## Parecer do Revisor Cético Pré-HITL (R-064)

- **Tier 1:** `PASS`.
- **Tier 2:** `PASS` na rodada 2, sem achados abertos.
- **Revisor:** `@plan-critic`.
- **Rodadas:** 2.

### Histórico da rodada 1 (`NEEDS_REVISION`)
- **Achado HIGH — Transições Jira e artefato gerado:** o plano precisava autorizar explicitamente a consulta necessária e incluir o AgentCard derivado. T-01 agora delimita o binding read-only por disponibilidade do host, bloqueia transições sem capacidade ou credencial utilizável e inclui a projeção gerada.
- **Achado HIGH — Cobertura de templates e referência de Score:** a allowlist deixava de fora os templates que permitiam materializador alternativo, o conflito read-only do template de pesquisa e a reference de invariantes da factory com Score 0 para code-review. T-02 e T-04 incluem os alvos e as correções propostas.
- **Achado NIT — Registros de eval:** o dry-run com 11 casos `NOT_RUN` saiu com código 1. O código 0 é da avaliação pareada por fixtures e a tentativa com SDK sem token saiu com código 2.
- **Resolução na rodada 2:** o revisor confirmou as três correções no plano e emitiu `PASS`. A implementação aguarda aprovação humana explícita.

## Parecer de Conformidade Pós-Execução (R-064 / § 10.9)

- **Post-Exec Reviewer:** `@agent-auditor`.
- **Post-Exec Review Verdict:** `PASS_WITH_WARNINGS`.
- **Post-Exec Reviewed At:** `2026-12-02T20:25:42Z`.
- **N1 — escopo e frontmatter:** PASS. Os 57 arquivos rastreados modificados e este plano estão entre os 60 caminhos aprovados; nenhuma remoção.
- **N2 — completude e sensores:** PASS. Tier 1 com 1.355 aprovados e 5 falhas esperadas, runner com 651 aprovados na segunda execução completa e perfis/allowlist com 269 aprovados. Os quatro checks de sincronização passaram sem divergências.
- **N3 — semântica, gates e invariantes:** PASS_WITH_WARNINGS. Preservados os gates Jira e STRICT, o materializador único e a separação entre execução e auditoria de migrations. Os 15 agentes permanecem ativos. Jira real, ativação de modo na IDE e paridade via SDK ficaram fora da validação.

## Ampliação pontual aprovada

O usuário aprovou explicitamente os 15 caminhos deste adendo no chat, após a revisão do plano original. Os caminhos abaixo passam a integrar `allowed_files` para as correções de T-01, T-02 e T-03 descritas nesta seção.

- T-01, sensor de paridade Jira que ainda espera a lista anterior de ferramentas
  - `tests/context_insight_visualizer/test_agent_invocations.py`
- T-03, sensor que ainda usa `get_errors` como evidência de autoridade de mutação, e prompt somente leitura que recebe a cláusula legada do gerador
  - `tests/governance_audit/test_sync_execution_protocol_invariants.py`
  - `.github/prompts/validate.prompt.md` (projeção regenerada)
- T-02, cláusulas que ainda permitem materialização inicial pelo agente executor de governança
  - `.github/prompts/plan.prompt.md`
  - `.github/skills/code-tracing/references/plan-template-bug-triage.md`
  - `.github/skills/documentation-writing-patterns/SKILL.md`
  - `.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md`
  - `.github/skills/governance-factory-patterns/SKILL.md`
  - `.github/skills/governance-factory-patterns/references/artifact-specs-and-stack-topology.md`
  - `.github/skills/plan-conformance-patterns/references/plan-frontmatter-r064.md`
  - `.github/skills/refactoring-planning-patterns/references/plan-template-refactor.md`
  - `.github/skills/requirements-engineering-patterns/references/plan-template-requirements.md`
  - `.github/skills/specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md`
  - `.github/skills/task-decomposition-patterns/references/plan-template-feature.md`
  - `.github/skills/test-coverage-governance/references/plan-template-test-strategy.md`

O runner headless existente retorna agente e workflow sem transportar o modo registrado na aresta. Os casos Jira novos verificam o contrato declarativo da IDE, e as sondagens headless conferem apenas classificação. A ativação do modo e a disponibilidade das ferramentas Jira dependem do host.

## Validação do escopo autorizado

- Suítes de governança, roteamento, fluxo operacional, context insight, evals e OTel, sem exclusões: 1.355 aprovados e 5 falhas esperadas.
- Perfis e allowlist: 269 aprovados. Os quatro checks de sincronização passaram sem divergência.
- Avaliação pareada em fixtures offline: 24 casos, zero falhas ou regressões críticas. A execução comportamental via SDK continua indisponível sem a credencial exigida.
- A chamada direta à máquina de estados confirmou bloqueio do executor `developer` no preflight e completou as etapas 2 a 5 com os revisores e responsáveis previstos.

### Ajustes do runner aprovados

A verificação adicional do runner identificou duas expectativas anteriores ao plano. O usuário aprovou explicitamente a inclusão dos dois caminhos abaixo e solicitou a abertura de PR para `develop` após a validação.

- `tools/headless-governance-runner/tests/routing_unit/test_TC05_state_machine_valid_transitions.py` ainda despacha `developer` na etapa de preflight de banco. Atualizar o ator esperado para `code-review` e preservar o avanço sequencial.
- `tools/headless-governance-runner/src/governance_runner/synth/golden.py` declara 54 casos canônicos em `CONTAGENS_ESPERADAS_POR_SUITE`. O corpus aprovado tem 60 após os seis casos de Jira. Atualizar a constante na fonte e preservar a asserção estrita de `test_golden.py`.

## Checklist

- [x] DRAFT com autoria intelectual do agent-auditor.
- [x] Parecer do plan-critic obtido.
- [x] Aprovação humana explícita registrada para o plano e a ampliação de 15 caminhos.
- [x] Correções e sincronizações verificadas.
- [x] Evidence Gate pós-execução e relatório concluídos.
