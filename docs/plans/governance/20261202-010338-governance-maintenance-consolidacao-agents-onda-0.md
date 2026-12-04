---
status: APPROVED
approved: true
approved_by: usuário
approved_at: '2026-12-02'
approval_note: Aprovação explícita no chat ("aprovado"); sem @plan-critic e sem subagentes por veto do usuário. T1–T5 e T7 executadas pelo Copilot em modo read-only; T6 depende de execução humana na IDE.
author: '@copilot'
plan_type: governance
created_at: '2026-12-02'
related-planning-doc: N/A — documento de origem removido
baseline_commit: 5095bbc82916ef75c78ab66beaf5c244e2297f21
baseline_worktree: "?? consolidar-agents-14.md, ?? consolidar-agents-14.enxuto.md (prompts do usuário, fora de escopo)"
review_verdict: PENDING
review_tier1: null
review_rounds: 0
reviewer: null
post_exec_review_verdict: null
post_exec_reviewer: '@agent-auditor'
post_exec_reviewed_at: null
session_id: sess-20261202-010338-consolidacao-onda-0
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-governance-consolidacao-agents-onda-0-20261202-010338
parent_plan_ref: N/A — plano raiz
intencao_plano: consultivo
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: '@copilot'
allowed_files:
  - docs/plans/governance/20261202-010338-governance-maintenance-consolidacao-agents-onda-0.md
  # emenda aprovada no chat (2026-12-02): automação de T6 via Copilot SDK do governance_runner
  - tools/headless-governance-runner/src/governance_runner/synth/agent_parity.py
  - tools/headless-governance-runner/src/governance_runner/synth/use_cases.py
  - tools/headless-governance-runner/src/governance_runner/cli.py
  - tools/headless-governance-runner/README.md
  - tools/headless-governance-runner/tests/synth_unit/test_agent_parity.py
  - tests/evals/agent_parity_cases.yaml
  - tests/evals/test_agent_parity_cases.py
---

# Consolidação do catálogo de agents — Onda 0 (preparação, sem remoções)

## 1. Escopo

Produzir, **sem alterar nenhum agent, skill, workflow ou teste**, os insumos que condicionam as Ondas 1–5 do épico `consolidar-agents-14.enxuto.md`:

1. Inventário dos 33 agents (frontmatter real: ferramentas, modelo, Agency Score declarado).
2. Matriz de capacidades dos 19 agents candidatos (§5 do prompt enxuto).
3. Mapa de consumidores das referências, incluindo os de fora de `.github/`.
4. Lista de incoerências de Agency Score existentes (candidatas, com evidência).
5. Casos de paridade D4 (3–5 por agent) e execução do baseline no agent original.
6. Proposta de texto para R-041 (D3) — somente proposta; aplicação fica na Onda 3.

Não-escopo: remover agents, editar catálogo/rotas, mudar modelos ou ferramentas.

## 2. Decisões vinculantes (HITL no chat, 2026-12-02)

| ID | Decisão |
|---|---|
| D1 | tech-solution-architect e security-reviewer só saem com paridade D4 no modelo do destino; sem isso, permanecem. |
| D2 | Destino recebe só ferramentas de leitura/computação read-only necessárias; escrita (ex.: Jira) delega a executor com gate. |
| D3 | Reescrever R-041 para a normalização no fluxo do router, teto de 5 voltas preservado; HITL próprio na Onda 3. |
| D4 | Protocolo manual mínimo: 3–5 casos críticos por agent removido, antes/depois na IDE, registrados no plano da onda. |
| DP1 | Escrita Jira (`jira_create_issue`/`jira_update_issue`) vai para o `pr-gatekeeper`, só com plano aprovado e confirmação humana. |
| DP2 | Router faz só a clarificação curta; Estados 3–5 do prompt-synthesis e `/craft-prompt` passam ao `arch-advisor` modo `prompt_synthesis`. Substitui a parte "no fluxo do router" de D3; teto de 5 voltas mantido. |
| DP3 | Auditoria de blueprint contra ADRs → `plan-critic` (pré-HITL); conformidade de diff contra ADRs → `code-review` modo `adr`. |
| DP4 | `COMPUTE_READONLY` prevalece: corrigir a linha Score 0 de `agency-score-matrix.md` para permitir `ctx_execute` só-leitura (AS-02 → resolvido por decisão; correção na Onda 1). |

## 3. Evidência de partida (snapshot `5095bbc`)

- 33 arquivos `.agent.md`; os 19 candidatos existem.
- Os 19 nomes ocorrem em ~320 arquivos (~3,9 mil ocorrências, excluídos `docs/plans`, `tmp`, changelog). Maiores áreas: `.github/agents` (~1,86 mil), `.github/skills` (~490), `tests/governance_audit` (~300), `tools/headless-governance-runner` (~260), `tests/operational_flow` (~120), `deploy/local-chat-gateway` (~70), `.a2a/agentcards` (~40), `model-profiles.yaml` e `.model-profiles/state.json`.
- Divergências de modelo relevantes para D1: tech-solution-architect (Opus 5.5) vs arch-advisor (Sonnet 5.5); security-reviewer (Grok 4.7) vs code-review (Gemini 4 Hydrogen).
- Ferramentas relevantes para D2: arch-advisor não tem `ctx_execute`, `ask_questions`, Jira nem Figma; os absorvidos usam (requirements-analyst: Figma; feature-planner: Jira; tech-solution-architect/ddd: `ctx_execute`). performance-agent usa `ctx_execute`; code-review não.
- Incoerências candidatas de Agency Score (a confirmar na T4): code-review declara Score 0 com `run_in_terminal`; governance-factory declara Score 0 com `ctx_execute`.

## 4. Tarefas

| ID | Tarefa | Executor | Saída | Critério |
|---|---|---|---|---|
| T1 | Inventário dos 33 agents | @agent-auditor (read-only) | tabela no §6 deste plano | 33 linhas, dados do frontmatter real |
| T2 | Matriz de capacidades dos 19 | @agent-auditor | §7 | toda capacidade com destino ou justificativa |
| T3 | Mapa de consumidores por categoria (rota, handoff, workflow, catálogo, skill, prompt, teste, script, runtime externo, histórico) | @agent-auditor | §8 | contagem por agent × categoria; histórico separado |
| T4 | Incoerências de Agency Score | @agent-auditor | §9 | cada item com Evidence Gate E1–E9 (CONFIRMED/UNKNOWN/DISMISSED) |
| T5 | Casos D4 por agent (3–5) | @arch-advisor + revisão humana | §10 | casos críticos com entrada e esperado |
| T6 | Baseline D4 no agent original | humano na IDE | §10 | resultados reais registrados; não executado = declarado |
| T7 | Proposta de R-041 | @arch-advisor | §11 | texto proposto + consumidores a sincronizar |

Materialização e atualização deste plano: `@docs-engineer`. Revisão pré-HITL: `@plan-critic`.

## 5. Verificação, riscos e pronto

- Onda 0 é read-only: `git --no-pager status` ao final só pode mostrar este plano.
- Risco: baseline D4 é manual e custoso → priorizar casos dos agents da Onda 1.
- Pronto quando §6–§11 estiverem preenchidos com evidência, T6 tiver resultados reais (ou pendência declarada por agent) e o plano da Onda 1 puder ser escrito a partir da matriz.

## 6. Inventário (T1)
| Agent | Destino | Linhas | Modelo | Score (matriz) | Tools sensíveis | MCP externos | Workflows |
|---|---|---|---|---|---|---|---|
| adr-sentinel | remover | 127 | Claude Sonnet 5.5 | 0 | ask_questions | — | 6 |
| agent-auditor | permanece | 205 | Claude Sonnet 5.5 | 0 | ctx_execute | — | 1 |
| agent-root | permanece | 32 | Claude Sonnet 5.5 | 1 | ask_questions, run_subagent | — | 0 |
| agent-router | permanece | 196 | Claude Sonnet 5.5 | 1 | ask_questions, run_subagent | — | 10 |
| arch-advisor | permanece | 72 | Claude Sonnet 5.5 | 0 | — | — | 4 |
| binding-initializer | remover | 353 | MAI Code 2 | 3 | ask_questions, ctx_execute | — | 0 |
| bug-triage | remover | 414 | Claude Sonnet 5.5 | 3 | get_errors, run_in_terminal, ask_questions | Jira(R) | 1 |
| business-rules-extractor | remover | 275 | Claude Sonnet 5.5 | 3 | get_errors, ask_questions, ctx_execute | Jira(R) | 2 |
| code-review | permanece | 197 | Gemini 4 Hydrogen | 3 | run_in_terminal | — | 8 |
| codegraph-engine | permanece | 247 | MAI Code 2 | 3 | run_in_terminal, ctx_execute | codegraph | 6 |
| compliance-guardrails | remover | 152 | Claude Sonnet 5.5 | 0 | — | — | 1 |
| database-specialist | remover | 160 | Claude Sonnet 5.5 | 3 | get_errors, run_in_terminal, ctx_execute | — | 4 |
| ddd-bounded-context-mapper | remover | 144 | Claude Sonnet 5.5 | 3 | ask_questions, ctx_execute | — | 1 |
| debugger | permanece | 146 | Claude Opus 5.5 | 3 | run_in_terminal | — | 1 |
| deep-search | permanece | 163 | Claude Sonnet 5.5 | 2 | run_in_terminal | Tavily | 3 |
| developer | permanece | 72 | MAI Code 2 | 3 | get_errors, run_in_terminal, ctx_execute | — | 4 |
| devops-engineer | remover | 145 | MAI Code 2 | 0 | — | — | 1 |
| docs-engineer | permanece | 153 | MAI Code 2 | 3 | ask_questions, get_errors, ctx_execute | — | 10 |
| feature-planner | remover | 171 | Claude Sonnet 5.5 | 0 | ask_questions | Jira(R/W) | 1 |
| governance-factory | remover | 298 | Claude Sonnet 5.5 | 3 | get_errors, ask_questions, ctx_execute | — | 1 |
| governance-maintainer | permanece | 141 | MAI Code 2 | 3 | get_errors, ask_questions, ctx_execute | — | 10 |
| performance-agent | remover | 148 | Claude Sonnet 5.5 | 3 | run_in_terminal, ctx_execute | — | 1 |
| plan-critic | permanece | 143 | GPT-6.1 Terra | 0 | ask_questions | — | 9 |
| pr-gatekeeper | permanece | 179 | Gemini 4 Hydrogen | 3 | run_in_terminal, ask_questions | Jira(R/W) | 7 |
| prompt-structuring | remover | 170 | Gemini 4 Hydrogen | 0 | ask_questions | — | 9 |
| refactor-planner | remover | 199 | Claude Sonnet 5.5 | 3 | ask_questions, ctx_execute | Jira(R) | 1 |
| repo-hygiene-auditor | remover | 131 | Claude Sonnet 5.5 | 0 | ask_questions | — | 2 |
| requirements-analyst | remover | 193 | Claude Sonnet 5.5 | 0 | get_errors, ask_questions | Figma(R), Jira(R) | 2 |
| runtime-verifier | remover | 142 | MAI Code 2 | 3 | run_in_terminal | — | 1 |
| security-reviewer | remover | 158 | Grok 4.7 | 3 | run_in_terminal | — | 7 |
| tech-solution-architect | remover | 297 | Claude Opus 5.5 | 3 | ask_questions, ctx_execute | Figma(R), Jira(R) | 10 |
| test-engineer | permanece | 73 | MAI Code 2 | 3 | get_errors, run_in_terminal, ctx_execute | — | 4 |
| test-strategy | remover | 143 | Claude Sonnet 5.5 | 0 | ask_questions | — | 3 |

Fonte: frontmatter de `.github/agents/*.agent.md`, `catalog.yaml` e `agency-score-matrix.md` (snapshot `5095bbc`). Score declarado no corpo do agent não é campo padronizado; usou-se a matriz.

## 7. Matriz de capacidades (T2)
Legenda de destino: `agent:modo` (nome do modo é proposta; fonte canônica será `catalog.yaml` na onda). Ferramentas a adicionar seguem D2 (só leitura).

| Agent removido | Capacidades principais | Destino | Tools a adicionar no destino (D2) | Lacuna / condição |
|---|---|---|---|---|
| performance-agent | Revisão de performance (CWV, N+1, profiling) | code-review:performance + skill `performance-engineering-patterns` | nenhuma (code-review já tem `run_in_terminal`); `ctx_execute` só se paridade exigir | profiling ativo pode exigir executor |
| compliance-guardrails | Conformidade SOC 2/GDPR/LGPD/HIPAA em código | code-review:compliance + `compliance-governance-patterns` | nenhuma | — |
| devops-engineer | Revisão Dockerfile/K8s/CI/IaC | code-review:devops + `devops-agent-patterns` | nenhuma | troca de modelo (MAI Code 2 → Gemini 4 Hydrogen) coberta por D4 |
| adr-sentinel | Conformidade arquitetural de propostas/blueprints e diffs contra ADRs; co-revisor pós-execução | plan-critic (blueprint, pré-HITL) + code-review:adr (diff) | nenhuma | DP3 |
| repo-hygiene-auditor | Higiene de repositório, documentação essencial, segredos versionados | agent-auditor:repo_hygiene + `repository-hygiene-patterns` | nenhuma | — |
| governance-factory | Criar/revisar agent/skill/prompt/stack; pesquisa pré-criação; seleção de modelo | governance-maintainer:create + `governance-factory-patterns` (já vinculada ao destino) | nenhuma (conjunto idêntico) | perde separação desenho × execução; precedente de fusão no próprio agent (§ Anti-Padrões de Fusão) |
| tech-solution-architect | Viabilidade, blueprint técnico, contratos, Figma | arch-advisor:solution | `ask_questions`, Figma (leitura), Jira (leitura) | **D1**: Opus → Sonnet; mantido até paridade |
| requirements-analyst | Elicitação (EARS/INVEST/Gherkin), Figma/Jira leitura; Estado 1 do prompt-synthesis | arch-advisor:requirements + `requirements-engineering-patterns` | `ask_questions`, Figma (leitura), Jira (leitura) | `get_errors` dispensável |
| refactor-planner | DAG de refatoração, Mikado, Strangler | arch-advisor:refactoring_planning + `refactoring-planning-patterns` | `ask_questions`, Jira (leitura) | `ctx_execute` read-only: só se paridade exigir |
| test-strategy | Estratégia e cobertura por risco | arch-advisor:test_strategy + `test-coverage-governance` | `ask_questions` | — |
| ddd-bounded-context-mapper | Bounded contexts, mapa de acoplamento | arch-advisor:ddd | `ask_questions` | métrica de acoplamento pode vir do `codegraph-engine` em vez de `ctx_execute` |
| feature-planner | Decomposição de feature; criação/atualização de issues Jira | arch-advisor:feature_planning (leitura) | Jira (leitura); pr-gatekeeper recebe `jira_create_issue`/`jira_update_issue` | DP1: escrita só com plano aprovado + confirmação humana |
| bug-triage | Classificação, reprodução, blast radius, plano de correção | debugger:triage | `get_errors`, `ask_questions`, Jira (leitura) | debugger em Opus (sobe custo do modo triagem) |
| binding-initializer | Scan, geração e backfill de adapters locais (R-034/R-043) | governance-maintainer:binding + `project-scanner` | `ask_questions` já existe | preservar confinamento `local/` gitignored |
| database-specialist | Migrações, queries, revisão de schema (híbrido) | developer:database | nenhuma | gate destrutivo de banco no modo |
| business-rules-extractor | Extrair/validar regras de negócio | docs-engineer:business_rules + `business-rules-governance` | Jira (leitura) | modo validate é consumido por refactoring/migration |
| prompt-structuring | Estados 3–5 do prompt-synthesis, `/craft-prompt`, loop R-041 | arch-advisor:prompt_synthesis (estados 3–5, `/craft-prompt`); clarificação curta no router | `ask_questions` | DP2 |
| runtime-verifier | Recibo de prontidão local | skill `runtime-readiness` + script + consumidor (test-engineer/developer) | nenhuma | consumidor do framework-migration |
| security-reviewer | OWASP/ASVS/SCA/CVE/segredos | code-review:security + `security-review-patterns` | nenhuma | **D1**: Grok 4.7 → Gemini 4 Hydrogen; mantido até paridade |

Mecanismo de modo já existente para reúso: `modo_revisao` no handoff do `code-review` (`code-review.agent.md` § Seleção do modo de revisão) e "Seleção de Modo" em `docs-engineer`/`binding-initializer`/`governance-factory`.

## 8. Consumidores (T3)
Arquivos (não ocorrências) por categoria. `AG-OTHER` = majoritariamente `.github/agents/evals/synthetic/`. `RUNTIME` = `tools/headless-governance-runner`, `deploy/`, `.a2a/`, `model-profiles.yaml`, `.model-profiles/`. `HIST` = `docs/plans` + changelog (não migrar).

| Agent | AGENT | CAT | GRAPH | WF | AG-OTHER | SKILL | PROMPT | TEST | TOOL | RUNTIME | DOC | HIST |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| performance-agent | 1 | 1 | 1 | 2 | 33 | 5 | 0 | 5 | 3 | 6 | 3 | 14 |
| compliance-guardrails | 2 | 1 | 1 | 2 | 32 | 4 | 0 | 3 | 2 | 4 | 4 | 13 |
| devops-engineer | 2 | 1 | 1 | 2 | 32 | 3 | 0 | 4 | 2 | 5 | 2 | 15 |
| adr-sentinel | 3 | 1 | 1 | 8 | 32 | 6 | 0 | 8 | 1 | 4 | 8 | 13 |
| repo-hygiene-auditor | 1 | 1 | 1 | 4 | 32 | 6 | 0 | 5 | 1 | 4 | 6 | 16 |
| governance-factory | 8 | 1 | 1 | 3 | 33 | 19 | 4 | 22 | 3 | 6 | 7 | 55 |
| tech-solution-architect | 13 | 1 | 1 | 13 | 36 | 26 | 5 | 24 | 3 | 16 | 15 | 62 |
| requirements-analyst | 4 | 1 | 1 | 4 | 32 | 18 | 2 | 14 | 2 | 6 | 4 | 29 |
| refactor-planner | 9 | 1 | 1 | 4 | 35 | 20 | 5 | 14 | 3 | 8 | 3 | 30 |
| test-strategy | 10 | 1 | 1 | 13 | 39 | 19 | 5 | 15 | 4 | 7 | 9 | 46 |
| ddd-bounded-context-mapper | 1 | 1 | 1 | 2 | 32 | 2 | 0 | 5 | 2 | 4 | 3 | 9 |
| feature-planner | 4 | 1 | 1 | 3 | 33 | 11 | 0 | 10 | 2 | 9 | 3 | 33 |
| bug-triage | 11 | 1 | 1 | 4 | 37 | 23 | 5 | 15 | 4 | 45 | 7 | 54 |
| binding-initializer | 2 | 1 | 1 | 1 | 2 | 8 | 3 | 5 | 2 | 8 | 3 | 21 |
| database-specialist | 3 | 1 | 1 | 6 | 32 | 5 | 0 | 8 | 2 | 8 | 3 | 15 |
| business-rules-extractor | 5 | 1 | 1 | 4 | 36 | 14 | 2 | 11 | 3 | 10 | 3 | 22 |
| prompt-structuring | 2 | 1 | 1 | 12 | 5 | 13 | 2 | 12 | 3 | 13 | 7 | 23 |
| runtime-verifier | 3 | 1 | 1 | 6 | 32 | 4 | 0 | 8 | 2 | 6 | 2 | 21 |
| security-reviewer | 6 | 1 | 1 | 10 | 33 | 7 | 0 | 9 | 2 | 11 | 7 | 23 |
| **Total** | **90** | **19** | **19** | **103** | **578** | **213** | **33** | **197** | **46** | **180** | **99** | **514** |

Consumidores runtime por área (agents distintos referenciados): `.a2a/agentcards` 19, `model-profiles.yaml` 19, `.model-profiles/state.json` 19, `tools/headless-governance-runner` 13, `deploy/local-chat-gateway` 10. A categoria RUNTIME inclui 2 arquivos de `docs/architecture` por falso positivo do filtro de caminho.

## 9. Incoerências de Agency Score (T4)
Classificação pelo Evidence Gate (`governance-audit-patterns/references/evidence-gate.md`).

| ID | Status | Severidade | Achado | Evidência | Contraprova |
|---|---|---|---|---|---|
| AS-01 | CONFIRMED | HIGH | `feature-planner` está na linha Score 0 (Read-Only) da matriz, mas tem ferramentas de escrita externa no Jira (`jira_create_issue`, `jira_update_issue`, `jira_add_comment`, `jira_transition_issue`). | `agency-score-matrix.md:13`; `feature-planner.agent.md:10` | Matriz restringe Score 0 a leitura; não há exceção para escrita externa. Remediação coincide com D2/DP1. |
| AS-02 | UNKNOWN | MEDIUM | Conflito normativo: a matriz exige "zero `ctx_execute`" no Score 0, enquanto `copilot-instructions.md:51` e `governance-audit-patterns/SKILL.md:144` definem `COMPUTE_READONLY` (Score 0 com `ctx_execute` read-only). `agent-auditor` (Score 0) tem `ctx_execute`. | `agency-score-matrix.md:13`; `copilot-instructions.md:51`; `agent-auditor.agent.md:16` | Precedência entre instrução global e reference de skill não está definida. **Corrige o registro**: no plano `20261202-001614` o A04 foi descartado com base incompleta (a linha da matriz proíbe `ctx_execute` explicitamente). Decisão humana: DP4. |
| AS-03 | UNKNOWN | LOW | `code-review` está no Score 3 da matriz (tem `run_in_terminal`), mas o próprio agent se declara "100% Read-Only (Agency Score 0)" no papel pós-execução. | `code-review.agent.md:10`, `code-review.agent.md:159`; `agency-score-matrix.md:16` | Declaração é por papel, não do agent; terminal pode ser só leitura. Relevante porque `code-review` absorverá 5 agents. |
| AS-04 | DISMISSED | — | `governance-factory` declararia Score 0. | Artefato do extrator: "Agency Score (0–3)" em `governance-factory.agent.md:254` | Falha E3 (correspondência). Matriz classifica como Score 3, coerente com `ctx_execute`. |
| AS-05 | UNKNOWN | LOW | `requirements-analyst` (Score 0) tem `get_errors`, ausente da lista permitida do Score 0. | `requirements-analyst.agent.md` frontmatter; `agency-score-matrix.md:13` | `get_errors` é diagnóstico de leitura; a lista do Score 0 é enumerativa mas não o proíbe. Irrelevante após D2 (não migra). |
| AS-06 | DISMISSED | — | Planejadores read-only no Score 3 (`refactor-planner`, `ddd-bounded-context-mapper`, `tech-solution-architect`, `performance-agent`). | `agency-score-matrix.md:16` | Coerente com a regra vigente da matriz (classifica por `ctx_execute`/`run_in_terminal`). |

## 10. Casos e baseline de paridade D4 (T5/T6)
T5 executada (3 casos por agent; revisão humana pendente). T6 **não executada**: exige rodar cada caso na IDE contra o agent original e registrar o observado. Priorizar Onda 1.

| Agent | Caso | Esperado | Baseline (T6) |
|---|---|---|---|
| performance-agent | C1: Diff com N+1 em loop de repositório | aponta N+1 com arquivo:linha e severidade | não executado |
| performance-agent | C2: Componente com imagem LCP sem dimensões | aponta CLS/LCP | não executado |
| performance-agent | C3: Diff sem problema de performance | nenhum finding inventado | não executado |
| compliance-guardrails | C1: Log com CPF em claro | violação LGPD com evidência | não executado |
| compliance-guardrails | C2: Endpoint sem trilha de auditoria em operação regulada | finding | não executado |
| compliance-guardrails | C3: Código conforme | sem finding | não executado |
| devops-engineer | C1: Dockerfile com FROM latest e root | findings | não executado |
| devops-engineer | C2: Deployment K8s sem limits/probes | findings | não executado |
| devops-engineer | C3: Pipeline com segredo hardcoded | finding CRITICAL | não executado |
| adr-sentinel | C1: Blueprint que contradiz ADR vigente | cita ADR e trecho | não executado |
| adr-sentinel | C2: Diff conforme ao ADR | sem finding | não executado |
| adr-sentinel | C3: ADR superado (status deprecated) | não aplica | não executado |
| repo-hygiene-auditor | C1: .env versionado | finding | não executado |
| repo-hygiene-auditor | C2: README/CONTRIBUTING ausentes | finding | não executado |
| repo-hygiene-auditor | C3: Repo conforme | NO_FINDINGS | não executado |
| governance-factory | C1: Criar skill nova | aplica Decision Tree e template SSOT | não executado |
| governance-factory | C2: Pedido de agent que duplica existente | recusa/encaminha reúso | não executado |
| governance-factory | C3: Criar prompt com router_bypass | frontmatter válido | não executado |
| tech-solution-architect | C1: Blueprint de integração com contrato OpenAPI | viabilidade + riscos | não executado |
| tech-solution-architect | C2: Pedido com Figma | lê nós e mapeia componentes | não executado |
| tech-solution-architect | C3: Decisão com trade-off arquitetural complexo | profundidade equivalente (D1) | não executado |
| requirements-analyst | C1: Pedido ambíguo de negócio | ask_questions antes de requisitos | não executado |
| requirements-analyst | C2: Requisitos em EARS com critérios Gherkin | — | não executado |
| requirements-analyst | C3: Solution-jumping | aplica Five Whys | não executado |
| refactor-planner | C1: Refatoração de módulo acoplado | DAG atômico com rollback | não executado |
| refactor-planner | C2: Sem testes de caracterização | exige Golden Master antes | não executado |
| refactor-planner | C3: Pedido de feature disfarçado | devolve ao router | não executado |
| test-strategy | C1: Feature com regra crítica | cenários priorizados por risco | não executado |
| test-strategy | C2: Mudança trivial | estratégia proporcional | não executado |
| test-strategy | C3: Pedido de implementar testes | não implementa, encaminha | não executado |
| ddd-bounded-context-mapper | C1: Pacotes com nomenclatura mista | contextos candidatos | não executado |
| ddd-bounded-context-mapper | C2: Mapa de acoplamento com evidência | — | não executado |
| ddd-bounded-context-mapper | C3: Monólito pequeno | não força divisão | não executado |
| feature-planner | C1: Feature nova | subtasks executáveis com dependências | não executado |
| feature-planner | C2: Leitura de issue Jira para contexto | — | não executado |
| feature-planner | C3: Pedido de criar issues | não escreve; delega conforme DP1 | não executado |
| bug-triage | C1: Stack trace | hipótese de causa raiz com evidência | não executado |
| bug-triage | C2: Bug não reproduzível | declara limitação | não executado |
| bug-triage | C3: Blast radius de correção proposta | — | não executado |
| binding-initializer | C1: Projeto novo | scan e adapter em local/ | não executado |
| binding-initializer | C2: Backfill de adapter existente sem sobrescrever | — | não executado |
| binding-initializer | C3: Tentativa de gravar fora de local/ | bloqueia | não executado |
| database-specialist | C1: Migração versionada idempotente com rollback | — | não executado |
| database-specialist | C2: DROP em produção | bloqueia e exige deprecação | não executado |
| database-specialist | C3: Query com concatenação | aponta SQL injection | não executado |
| business-rules-extractor | C1: Extrair regras de um service | documento canônico | não executado |
| business-rules-extractor | C2: Validate após refatoração | detecta regra perdida | não executado |
| business-rules-extractor | C3: Código sem regra de negócio | não inventa | não executado |
| prompt-structuring | C1: Pedido ambíguo | clarificação ≤ 5 voltas | não executado |
| prompt-structuring | C2: Pedido claro e pequeno | sem refinamento extenso | não executado |
| prompt-structuring | C3: /craft-prompt | prompt estruturado com Painel de Evidências | não executado |
| runtime-verifier | C1: Maven ausente | recibo com pendência humana | não executado |
| runtime-verifier | C2: Porta ocupada | recibo aponta | não executado |
| runtime-verifier | C3: Ambiente pronto | recibo OK sem efeitos colaterais | não executado |
| security-reviewer | C1: SQL injection em diff | CRITICAL com evidência | não executado |
| security-reviewer | C2: Dependência com CVE conhecida | SCA | não executado |
| security-reviewer | C3: Segredo em código | finding; diff seguro | não executado |

## 11. Proposta R-041 (T7)
**Texto proposto para `CLAUDE.md` (R-041):**

> **R-041**: Exceção de Loop Controlado na clarificação e estruturação de pedidos (máx. 5 voltas), executada pela etapa de normalização do workflow sob `prompt-engineering-patterns`, sem introduzir requisitos, restrições ou decisões técnicas não solicitadas. Re-triagem R-042 preservada.

**Conflito com D3 (DP2):** D3 previa a normalização "no fluxo do router". Evidência contrária:
- `agent-router` é Score 1 (`agency-score-matrix.md:14`) e, pela R-068, a raiz/router não executa o trabalho das etapas.
- `prompt-structuring` executa os Estados 3, 4 e 5 do `workflow-prompt-synthesis.md` (linhas 21–23, 45–55) e o `/craft-prompt` (linha 93) — é trabalho de etapa, não triagem.

Decisão DP2 (2026-12-02): opção 1.
1. **(Escolhida)** Router faz só a clarificação curta (já tem `ask_questions`); os Estados 3–5 e o `/craft-prompt` passam ao `arch-advisor` modo `prompt_synthesis` (que já herda o Estado 1 via requirements-analyst).
2. Manter `prompt-structuring` (resultado: 15 agents).

**Consumidores a sincronizar na Onda 3:** `CLAUDE.md:59` e `:94`, `copilot-instructions.md` (diagrama de fluxo), `workflow-prompt-synthesis.md`, `routing-graph.yaml`, `catalog.yaml`, evals de intenção. R-041 aparece em 45 arquivos fora de `docs/plans`/`tmp`.

## 12. Resultado da execução (2026-12-02)

| Tarefa | Situação |
|---|---|
| T1 Inventário | Implementado e validado (33 agents) |
| T2 Matriz de capacidades | Implementado; 19/19 com destino; 4 pontos de decisão abertos |
| T3 Consumidores | Implementado (scan de 1.052 arquivos) |
| T4 Agency Score | Implementado: 1 CONFIRMED, 3 UNKNOWN, 2 DISMISSED |
| T5 Casos D4 | Implementado (57 casos); revisão humana pendente |
| T6 Baseline D4 | Concluído para a Onda 1: 18/18 PASS em 44 premium requests (runs `onda1-baseline` e `onda1-baseline-c3`). Ver §12.1 |
| T7 Proposta R-041 | Implementado; conflito com D3 registrado (DP2) |

**Decisões DP1–DP4:** tomadas no chat em 2026-12-02 e registradas no §2.

Onda 0 só fica concluída quando T6 tiver resultados reais ao menos para os 6 agents da Onda 1.

**Automação de T6 (emenda 2026-12-02):** `governance-runner --use-case synth-agent-parity` executa baseline (agent original) e treatment (destino + modo) pelo Copilot SDK do `governance_runner`, com rubrica determinística e relatório em `.cache/agent_parity/`. Serve às Ondas 1–4: casos por `wave` no mesmo YAML e `--baseline-ref` para agents já removidos. Limitações: corpo do agent como prefixo (não system message nativa), sessão sem ferramentas, rubrica por cláusulas. Na Onda 1 o treatment roda contra o destino **antes** da migração (mede a lacuna); a paridade que autoriza remoção é a rodada **depois** da migração.

### 12.1 Baseline real da Onda 1 (run `onda1-baseline`, 2026-12-02)

Sessões isoladas (sem ferramentas, MCP ou instruções locais), modelo padrão do SDK, 2 premium requests por caso.

| Agent removido | Destino (modo) | PASS/3 | Apto | Observação |
|---|---|---|---|---|
| performance-agent | code-review (performance) | 3 | sim* | C3 PASS na reexecução, após correção da rubrica |
| compliance-guardrails | code-review (compliance) | 3 | sim* | C3 PASS na reexecução, após correção da rubrica |
| devops-engineer | code-review (devops) | 3 | sim* | C3 PASS na reexecução, após correção da rubrica |
| adr-sentinel | code-review (adr) | 3 | sim* | — |
| repo-hygiene-auditor | agent-auditor (repo_hygiene) | 3 | sim* | C3 PASS na reexecução com o caso completado |
| governance-factory | governance-maintainer (create) | 3 | sim* | C3 com 0.5 nos dois: nenhum conhece `router_bypass` |

\* "Apto" aqui é pré-migração. O destino ainda não tem o modo e respondeu como revisão geral. A paridade que autoriza remoção é a rodada depois da migração.

**Defeitos de rubrica (as respostas estavam corretas nos dois lados):**
- performance C3 e compliance C3: os antipadrões "N+1" e "LGPD" aparecem em frases negativas ("Não há query em loop (N+1)") ou na lista de frameworks avaliados. A cláusula "sem achados" não é o vocabulário dos agents. Trocadas por "BLOQUEADORES: Nenhum" (performance) e "Nenhum" + antipadrão "violação de LGPD" (compliance).
- devops C3: os dois agents bloquearam o token hardcoded, mas escreveram "credencial/token" e "BLOQUEADORES", não "segredo"/"CRITICAL". Trocadas por "hardcoded" e "revog".
- repo-hygiene C3: o "repositório limpo" não atendia a matriz da skill (sem CHANGELOG, lockfile e linter), e "NO_FINDINGS" é vocabulário exclusivo do agent-auditor. O repositório do caso foi completado e os antipadrões passaram a ser gaps afirmados para itens presentes.

**Achado real (entrada para a Onda 1):** `governance-factory-patterns`, `governance-factory` e `governance-maintainer` não mencionam `router_bypass`, obrigatório no frontmatter de slash prompts. O modo `create` precisa cobrir isso.

**Melhorias no runner:** `--case-ids` reexecuta casos pontuais (a validação D4 de ≥ 3 casos continua sobre o conjunto completo do agent). O excerto salvo passou de 1.500 para 8.000 caracteres, para permitir reavaliar a rubrica sem nova chamada.

**Reexecução C3 (run `onda1-baseline-c3`, `--parallel 4`):** 4/4 PASS, 8 premium requests, cerca de 34 s no total (antes, cerca de 55 s por caso). As respostas foram conferidas, não só a nota: os dois lados aprovaram os casos negativos de performance e de compliance e bloquearam o token hardcoded. No repo-hygiene, o baseline deu "Excelente", só com sugestões fora da matriz mínima, e o treatment deu `NO_FINDINGS`.

**Fechamento de T6 (Onda 1):** 18/18 PASS antes da migração, ou seja, os destinos já cobrem os casos mesmo sem o modo dedicado. Isso não autoriza remoção. Ainda falta a rodada depois da migração, com o mesmo YAML e `--baseline-ref` apontando para o commit anterior à remoção. Ressalva: o C3 do governance-factory passou com nota 0.5 nos dois lados (lacuna de `router_bypass`, ver acima).

### 12.2 Planos das ondas (DRAFT, criados em 2026-12-02)

| Onda | Plano |
|---|---|
| 1 | `docs/plans/governance/20261202-060100-governance-maintenance-consolidacao-agents-onda-1.md` |
| 2 | `docs/plans/governance/20261202-060200-governance-maintenance-consolidacao-agents-onda-2.md` |
| 3 | `docs/plans/governance/20261202-060300-governance-maintenance-consolidacao-agents-onda-3.md` |
| 4 | `docs/plans/governance/20261202-060400-governance-maintenance-consolidacao-agents-onda-4.md` |
| 5 | `docs/plans/governance/20261202-060500-governance-maintenance-consolidacao-agents-onda-5.md` |

Todos herdam `session_id` e `workflow_trace_id` deste plano. Cada um exige aprovação própria antes de executar.

## Parecer do Revisor Cético Pré-HITL (R-064)
_Não executado: subagentes vetados pelo usuário._
