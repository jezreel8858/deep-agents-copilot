# Frontmatter R-064 Comum e Taxonomia `docs/plans/<tipo>/`

> Referência detalhada (lazy) da skill `plan-conformance-patterns`.

## Frontmatter YAML Comum

```yaml
---
status: DRAFT
approved: false
author: "@<nome-do-agent-planejador>"
plan_type: "feature | refactor | architecture | implementation | test-strategy | bug-triage | requirements | governance"
created_at: "AAAA-MM-DD"
related-planning-doc: "docs/plans/<tipo>/<arquivo>.md | N/A"
review_verdict: PENDING
review_rounds: 0
reviewer: null
review_tier1: PENDING
session_id: "sess-20261115-r064-otel"
workflow_id: "WORKFLOW-FEATURE-DEVELOPMENT"
workflow_trace_id: "wf-feature-20261115-200000"
parent_plan_ref: "N/A — plano raiz | docs/plans/requirements/<AAAAMMDD-HHMMSS>-<slug>.md"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: "@<agent-planejador-ou-advisor>"
allowed_files:
  - "caminho/ou/glob/**"
---
```

| Campo | Regra |
|---|---|
| `status` | `DRAFT` até o Gate R-064; `APPROVED` após aprovação humana |
| `approved` | `false` em DRAFT; `true` somente com aprovação humana explícita |
| `author` | Agent planejador (`@nome`), não o persistidor |
| `plan_type` | Uma das 8 subpastas da taxonomia |
| `created_at` | Data ISO `AAAA-MM-DD` |
| `related-planning-doc` | Plano antecedente (ex.: blueprint → implementation) ou `N/A` |
| `allowed_files` | Allowlist de arquivos/globs usada pelo Nível 1 da conformidade |
| `lessons_extracted` | *(Opcional)* `bool` (`false \| true`); ausente ou `false` indica plano elegível na Fase 1 do `/plan-lessons-harvester`; `true` indica plano já processado e ignorado em execuções futuras |
| `lessons_applied_to` | *(Opcional)* Lista de `str` com os agents/skills blindados a partir das lições do plano (`[]` quando analisado sem ação necessária) |
| `lessons_at` | *(Opcional)* Data ISO `AAAA-MM-DD` da selagem de idempotência (gravada exclusivamente após suíte `pytest tests/governance_audit/` 100% verde) |

## Taxonomia das 8 Subpastas

| `plan_type` | Destino canônico | Planejador típico | Skill/template |
|---|---|---|---|
| `feature` | `docs/plans/feature/` | `arch-advisor` (modo `feature_planning`) | `task-decomposition-patterns` |
| `refactor` | `docs/plans/refactor/` | `arch-advisor` (modo `refactoring_planning`) | `refactoring-planning-patterns` |
| `architecture` | `docs/plans/architecture/` | `arch-advisor` (modo `solution`), `*-arch-advisor` | `task-decomposition-patterns` |
| `implementation` | `docs/plans/implementation/` | especialistas híbridos (Gate 2) | `specialist-hybrid-advisory-implementation-patterns` |
| `test-strategy` | `docs/plans/test-strategy/` | `arch-advisor` (modo `test_strategy`) | `test-coverage-governance` |
| `bug-triage` | `docs/plans/bug-triage/` | `bug-triage` | `code-tracing` |
| `requirements` | `docs/plans/requirements/` | `arch-advisor` (modo `requirements`) | `requirements-engineering-patterns` |
| `governance` | `docs/plans/governance/` | `agent-auditor` | `governance-audit-patterns` |

## Regras

- Planejadores/advisors são 100% Read-Only; emitem o plano e delegam a materialização `.md` a `@docs-engineer` (ou `@governance-maintainer`).
- Padrão canônico de nomenclatura de arquivo em todas as 8 subpastas: `docs/plans/<tipo>/<AAAAMMDD-HHMMSS>-<slug>.md` (e `docs/plans/implementation/<AAAAMMDD-HHMMSS>-<workflow>-<slug>.md` em `implementation/`, regex `^\d{8}-\d{6}-[a-z0-9]+(-[a-z0-9]+)*\.md# Frontmatter R-064 Comum e Taxonomia `docs/plans/<tipo>/`

> Referência detalhada (lazy) da skill `plan-conformance-patterns`.

## Frontmatter YAML Comum

```yaml
---
status: DRAFT | APPROVED
approved: false | true
author: "@<nome-do-agent-planejador>"
plan_type: "feature | refactor | architecture | implementation | test-strategy | bug-triage | requirements | governance"
created_at: "AAAA-MM-DD"
related-planning-doc: "docs/plans/<tipo>/<arquivo>.md | N/A"
allowed_files:
  - "caminho/ou/glob/**"
---
```

| Campo | Regra |
|---|---|
| `status` | `DRAFT` até o Gate R-064; `APPROVED` após aprovação humana |
| `approved` | `false` em DRAFT; `true` somente com aprovação humana explícita |
| `author` | Agent planejador (`@nome`), não o persistidor |
| `plan_type` | Uma das 8 subpastas da taxonomia |
| `created_at` | Data ISO `AAAA-MM-DD` |
| `related-planning-doc` | Plano antecedente (ex.: blueprint → implementation) ou `N/A` |
| `allowed_files` | Allowlist de arquivos/globs usada pelo Nível 1 da conformidade |

## Taxonomia das 8 Subpastas

| `plan_type` | Destino canônico | Planejador típico | Skill/template |
|---|---|---|---|
| `feature` | `docs/plans/feature/` | `arch-advisor` (modo `feature_planning`) | `task-decomposition-patterns` |
| `refactor` | `docs/plans/refactor/` | `arch-advisor` (modo `refactoring_planning`) | `refactoring-planning-patterns` |
| `architecture` | `docs/plans/architecture/` | `arch-advisor` (modo `solution`), `*-arch-advisor` | `task-decomposition-patterns` |
| `implementation` | `docs/plans/implementation/` | especialistas híbridos (Gate 2) | `specialist-hybrid-advisory-implementation-patterns` |
| `test-strategy` | `docs/plans/test-strategy/` | `arch-advisor` (modo `test_strategy`) | `test-coverage-governance` |
| `bug-triage` | `docs/plans/bug-triage/` | `bug-triage` | `code-tracing` |
| `requirements` | `docs/plans/requirements/` | `arch-advisor` (modo `requirements`) | `requirements-engineering-patterns` |
| `governance` | `docs/plans/governance/` | `agent-auditor` | `governance-audit-patterns` |

## Regras

- Planejadores/advisors são 100% Read-Only; emitem o plano e delegam a materialização `.md` a `@docs-engineer` (ou `@governance-maintainer`).
). Prefixos `PLAN-`, `REQ-` ou nomes sem timestamp são estritamente proibidos.
- Divergência entre `allowed_files` e diff real reabre o Gate 2 (Plan Drift Detection).

## Portão Python de admissão à revisão

O comando de referência na raiz do workspace é `python -m tools.plan_lineage_query.preflight <plan_path>`. Em validação, retorna JSON com `status`, `plan_path`, `sha256` e `errors`. O processo retorna 0 para PASS e código diferente de 0 para falha. As validações do Schema v2 reutilizam `validate_plan_v2_frontmatter`.

1. Materialização ou emenda em DRAFT: passe os bytes UTF-8 candidatos ao comando com `--stdin --expect-rounds <N>`. Use N=0 na primeira submissão e a contagem observada no workflow nas emendas. Em caso de PASS, grave os mesmos bytes e valide o arquivo persistido com `--expect-sha256 <hash>`. O materializador saneia forma já decidida. Valores substantivos ou de sessão ausentes voltam à fonte responsável.
2. Antes de cada envio ao crítico, inclusive reenvios e chamadas diretas, o chamador roda o mesmo comando no arquivo persistido com `--expect-rounds <N>`, obtendo N do estado de revisão do workflow. Se recebeu um hash do materializador, use `--expect-sha256 <hash>`. O chamador passa o caminho e o hash obtido diretamente da ferramenta ao crítico. Saída ausente, inválida ou FAIL bloqueia o envio e o Gate HITL. A falha fica no preflight, sem parecer e sem incrementar `review_rounds`.
3. O crítico lê o snapshot com `python -m tools.plan_lineage_query.preflight <plan_path> --expect-sha256 <hash> --snapshot` via `ctx_batch` e revisa somente o Markdown emitido pelo comando com código 0. Se o arquivo mudar entre leitura e parecer, o chamador descarta o parecer e revalida. Depois de persistir o parecer em DRAFT, o materializador roda o preflight para conferir a coerência dos metadados.

Primeira submissão usa `review_verdict: PENDING`, `review_tier1: PENDING`, `review_rounds: 0`, `reviewer: null`, contadores zerados e `last_verdict: null`. Na revisão seguinte, mantenha o último parecer efetivamente registrado até existir um novo. Para `implementation`, `plan_ref` é o caminho deste próprio plano de execução. Use `parent_plan_ref` e `related-planning-doc` para linhagem. O comando cobre o frontmatter do DRAFT, com o opt-in e o cutoff v2 vigentes. A promoção humana e a auditoria pós-execução seguem suas transições próprias.

## Metadados de Revisão Cética Pré-HITL (R-064 / ADR-0014)

Todo plano avaliado pelo Quality Gate Pré-HITL Two-Tier Hybrid registra no frontmatter:

- `review_verdict`: `PASS | PASS_WITH_NITS | NEEDS_REVISION | ESCALATED_HITL`
- `review_rounds`: `1..3` (Fast-Pass 1x se Tier 1 = PASS e 0 BLOCKER/HIGH; teto 2x padrão ou 3x em `tier: full`)
- `reviewer`: `"@plan-critic"` (subagente revisor cético 100% Read-Only sob Context Firewall)
- `review_tier1`: `PASS | FAIL` (resultado da validação estrutural determinística Tier 1)

## Campos de Correlação OTel e Telemetria do Revisor Cético (Schema v2 — R-064)

Para eliminar pontos cegos de rastreabilidade entre sessões de chat, execuções de workflow e rodadas do Revisor Cético Pré-HITL (`@plan-critic`), o Schema v2 do frontmatter R-064 introduz 6 chaves canônicas:

| Chave | Formato / Tipo | Semântica e Mapeamento Canônico |
|---|---|---|
| `session_id` | string (`^[a-z0-9][a-z0-9-]{7,95}$`) | Identificador único da sessão de chat ativa; mapeado diretamente para `gen_ai.conversation.id` (OTel GenAI Semantic Conventions). |
| `workflow_id` | enum canônico | Nome do workflow canônico em execução: `WORKFLOW-FEATURE-DEVELOPMENT`, `WORKFLOW-BUG-FIX`, `WORKFLOW-REFACTORING`, `WORKFLOW-FRAMEWORK-MIGRATION`, `WORKFLOW-GOVERNANCE-MAINTENANCE`, `WORKFLOW-TECHNICAL-ANALYSIS`, `WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION`, `WORKFLOW-RELEASE-READINESS`, `WORKFLOW-UI-LAYOUT`, `WORKFLOW-PROMPT-SYNTHESIS`. |
| `workflow_trace_id` | string (`^[a-z0-9][a-z0-9-]{7,95}$`) | Instância única de execução do workflow (`trace_id` lógico de ponta a ponta). |
| `parent_plan_ref` | string | `"N/A — plano raiz"` (para planos primários como `requirements`, `bug-triage`, `governance`) ou caminho explícito existente em `docs/plans/<tipo>/<AAAAMMDD-HHMMSS>-<slug>.md` (ex.: plano `architecture`/`feature` apontando para `requirements`). |
| `critic_rubric_gaps` | lista YAML (`list[str]`) | Lista de códigos canônicos da rubrica (`T1-1..T1-8`, `T2-1..T2-7` ou `T2-SCOPE`, `T2-YAGNI`, `T2-TRACE`, `T2-ALT`, `T2-ADR`, `T2-TEST`, `T2-SEC`, `T2-COH`, `T2-CONS`, `T2-COMP`, `T2-MICRO-TASKS`, `T2-RCA`) que falharam nas rodadas de revisão antes da aprovação (`[]` quando aprovado na 1ª rodada sem falhas). |
| `critic_findings_summary` | objeto YAML | Objeto estruturado `{ rounds, blockers, majors, minors, nits, last_verdict, author_ref }` consolidando a telemetria quantitativa e o autor auditado (`author_ref == author` e `reviewer != author`). |

### Política de Transição Retrocompatível (Cutoff `2026-11-15`)

- **Planos novos (`created_at >= "2026-11-15"`) ou com opt-in explícito v2**: a presença e validade das 6 chaves v2 são **100% obrigatórias** e verificadas deterministicamente no Tier 1 (`T1-8`).
- **Planos legados (`created_at <= "2026-11-14"` sem chaves v2)**: permanecem **100% válidos** sob o Schema v1 original (retrocompatibilidade estrita sem exigir migração retroativa de histórico). Se um plano legado optar por declarar qualquer chave v2 (opt-in explícito), o conjunto v2 completo passa a ser validado. — **Cadeia Pós-Plano R-064/R-065**: retorno `motivo: "plano_materializacao_pendente"` (`plan_gate_status: "pending_materialization"`) → `@docs-engineer` (materializador canônico único das 8 subpastas de `docs/plans/<tipo>/` em `DRAFT`) → `@plan-critic` (teto 2x R-065, `review_verdict: "PASS" | "PASS_WITH_NITS"`) → Gate HITL (`ask_questions`) → executor (`status: "APPROVED"`, `approved: true`; Q&A consultivo puro isento).

### Isolamento de Projetos Locais (R-043/R-044) e Fronteira Territorial (C10)
- **Planos dentro do repositório `deep-agents-copilot`** (`docs/**`, `.github/**`, `tests/**`, `README.md`, `AGENTS.md`, `CLAUDE.md`): o Tier 1 determinístico **DEVE bloquear com `review_tier1: "FAIL"` (`BLOCKER` — C10)** caso `allowed_files` contenha qualquer caminho `.github/instructions/local/**` ou `*.local.*` (R-043) ou caso o corpo/frontmatter mencione nominalmente qualquer slug de projeto local externo extraído dinamicamente de `.github/projects.local.yaml` e `.github/instructions/local/` (R-044, exigindo genericização para `[PROJETO-ALVO]` ou `[PROJETO-EXEMPLO]`).
- **Exceção Única Canônica à R-044 (`<path_externo>/docs/**` do Projeto Local)**: Se o plano ou documento `.md` reside **dentro da pasta `docs/` do próprio projeto local externo** (`<path_externo>/docs/plans/<tipo>/...` ou `<path_externo>/docs/...`, cujo `path_externo` foi resolvido em `.github/projects.local.yaml`), é **100% permitido, válido e esperado** referenciar nominalmente o próprio projeto local dono da pasta e listar seus arquivos reais em `allowed_files` e no corpo do documento.

### Metadados do Quality Gate Pós-Execução de Conformidade (`invariantes-e-protocolos.md § 10.9`)

Após a execução das tarefas de um plano `APPROVED`, o executor deve atualizar `status: "REVIEW_PENDING"` e acionar o revisor pós-execução canônico (`motivo: "revisao_conformidade_pos_execucao"`). Nenhum plano R-064 pode transicionar para `status: "COMPLETED"` sem o preenchimento dos campos abaixo pelo revisor pós-execução (`@agent-auditor` para `plan_type: "governance"`; `@code-review` para `implementation | architecture | requirements | test-strategy`):

```yaml
post_exec_review_verdict: "PASS | PASS_WITH_WARNINGS | FAIL"
post_exec_reviewer: "@agent-auditor | @code-review"
post_exec_reviewed_at: "YYYY-MM-DD"
```

- **Ciclo de Vida Canônico de `status`**: `DRAFT` → `APPROVED` (Gate HITL) → `REVIEW_PENDING` (pós-escrita pelo executor) → `COMPLETED` (após veredito `PASS` ou `PASS_WITH_WARNINGS` na auditoria N1/N2/N3). Em caso de `FAIL`, permanece em `REVIEW_PENDING` e retorna ao executor via `motivo: "conformidade_reprovada_retorno_execucao"` (teto de 2 rodadas antes de escalonamento HITL).
