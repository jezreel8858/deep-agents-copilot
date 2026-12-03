> **Fonte de verdade operacional:** [`CLAUDE.md`](../../../CLAUDE.md) § R-050, R-041 e R-042.  

> As etapas finas de grounding e delta seguem o [procedimento Graph-First](../../../docs/agent-context/graph-first-evidence.md). O template de pipeline aplica o perfil e o escopo sem alterar os checkpoints canônicos. O comparativo opcional de release exige baseline publicado quando solicitado. A consulta usa escopo de release, independente de allowlist de mutação.
> **Índice completo:** [`.github/agents/workflows.md`](../workflows.md).

---

### 3.8 WORKFLOW 8: `WORKFLOW-RELEASE-READINESS` (Prontidão de Release, Breaking Changes & Deploy Pre-Flight)

- **Objetivo**: Executar a auditoria consolidada de pré-lançamento e prontidão operacional de uma release ou entrega principal, validando compatibilidade de contratos de API (OpenAPI/gRPC), idempotência e reversibilidade de migrações de banco DDL, ausência de segredos vazados (`.env`, credenciais), conformidade de licenças, integridade do changelog semântico e veredito formal de Go/No-Go para deploy.
- **Gatilhos de Fast-Path**: `"preparar release"`, `"release readiness"`, `"pre-flight deploy"`, `"auditar release"`, `"prontidão de entrega"`, `"validar versão"`, `"tagging de release"`.
- **Política R-041**: **Bypass Total** de `@arch-advisor` (modo `prompt_synthesis`).

<!-- workflow-sync:begin workflow-release-readiness-mermaid -->
```mermaid
flowchart TD
    Start(["⚡ Solicitação de Pre-Flight de Release / Deploy (Fast-Path)"]) --> ContractAudit["<b>1. Contract & API Compatibility Audit</b><br/>Agente: @arch-advisor<br/>Ação: Diff OpenAPI v3 contra breaking changes não-versionadas"]
    ContractAudit --> CheckContract{"Contratos 100%<br/>retrocompatíveis?"}
    CheckContract -- "Não (Breaking Change Ilegal)" --> BlockContract["🛑 Bloqueio: Exige versionamento de rota /v2/ ou deprecation plan"]
    CheckContract -- "Sim" --> DBRollout["<b>2. Database Rollout Pre-Flight</b><br/>Agente: @code-review<br/>Ação: Confirmação de DDL idempotente e scripts de rollback testados"]
    DBRollout --> CheckDB{"DDL idempotente<br/>e reversível?"}
    CheckDB -- "Não" --> BlockDB["🛑 Bloqueio: Script DDL não possui rollback idempotente"]
    CheckDB -- "Sim" --> SecScan["<b>3. Security, Secrets & Repository Hygiene Scan</b><br/>Agente: @security-reviewer + @agent-auditor (modo repo_hygiene)<br/>Ação: Varredura de credenciais expostas, .env commitado, CVEs, licenças e higiene do repositório"]
    SecScan --> CheckSec{"Segredos ou CVEs<br/>detectados?"}
    CheckSec -- "Sim" --> BlockSec["🛑 Bloqueio: Segredos expostos ou CVE crítica não tratada"]
    CheckSec -- "Não" --> Packaging["<b>4. Changelog, SemVer, Docs & Release Packaging</b><br/>Agente: @pr-gatekeeper + @docs-engineer<br/>Ação: Validação SemVer, documentação técnica, compilação de changelog e draft de release"]
    Packaging --> VerdictGate{"<b>5. Release Verdict & Executive Summary</b><br/>Agente: @code-review + ask_questions<br/>Ação: Parecer único com convenções, matriz de risco e decisão Go / No-Go"}
    VerdictGate -- "Go (Aprovado)" --> EndGo(["🚀 Release Aprovada para Deploy"])
    VerdictGate -- "No-Go" --> EndNoGo(["🟡 Release Pausada — Pendências Críticas"])
    %% --- R-064 PARITY START ---
    RouterHub["<b>Hub Central: @agent-router</b><br/>Flat Delegation (R-037)"] --> DocsDraft["<b>Materialização DRAFT (@docs-engineer)</b><br/>Handoff: plano_materializacao_pendente"]
    DocsDraft --> CriticGate{"<b>Revisão Cética (@plan-critic)</b><br/>Validação Pré-HITL R-064"}
    CriticGate -- "NEEDS_REVISION (<= 2x)" --> DocsDraft
    CriticGate -- "PASS / PASS_WITH_NITS / ESCALATED_HITL" --> GateHITL{"<b>Gate Humano (HITL)</b><br/>ask_questions"}
    GateHITL -- "REJECTED / Replanejar" --> PlanRej["<b>status: REJECTED</b><br/>Retorno via @agent-router"]
    PlanRej --> RouterHub
    GateHITL -- "APPROVED (status: APPROVED)" --> Step5a["<b>Subetapa 5a: Validação Técnica / Quality Gate</b>"]
    Step5a -- "Falha (5a-CB)" --> Step5aCB["<b>Subetapa 5a-CB: Autofix / Ajuste</b><br/>Via @agent-router"]
    Step5aCB --> Step5a
    Step5a -- "Sucesso (REVIEW_PENDING)" --> Step5b["<b>Subetapa 5b: Revisão Pós-Execução</b><br/>revisao_conformidade_pos_execucao via @agent-router<br/>(@code-review / @pr-gatekeeper)"]
```
<!-- workflow-sync:end workflow-release-readiness-mermaid -->

#### Cadeia Sequencial e Papéis:
<!-- workflow-sync:begin workflow-release-readiness-estado-1 -->
1. **Estado 1 — Contract & API Compatibility Audit (`@arch-advisor`)**:
   <!-- workflow-sync:end workflow-release-readiness-estado-1 -->
   - *Ação*: Validação de diffs de especificação OpenAPI v3 / contratos de integração entre a versão atual e a release pretendida. Verificação estrita de *breaking changes* não versionadas contra clientes consumidores.
<!-- workflow-sync:begin workflow-release-readiness-estado-2 -->
2. **Estado 2 — Database Rollout Pre-Flight & Rollback Check (`@code-review`)**:
   <!-- workflow-sync:end workflow-release-readiness-estado-2 -->
   - *Ação*: Auditoria read-only de scripts de migração e evidências de teste: confirmar idempotência do DDL, compatibilidade de schema, integridade referencial, uso de bind parameters, deprecação antes de operações destrutivas e rollback testado. Bloquear o preflight se faltar evidência obrigatória. A revisão consultiva prescinde de plano de implementação e nunca aplica migrações ou DDL.
<!-- workflow-sync:begin workflow-release-readiness-estado-3 -->
3. **Estado 3 — Security, Secrets & Repository Hygiene Scan (`@security-reviewer` + `@agent-auditor` (modo `repo_hygiene`))**:
   <!-- workflow-sync:end workflow-release-readiness-estado-3 -->
   - *Ação*: Varredura de diffs contra credenciais vazadas, variáveis `.env` expostas, pacotes de licença incompatível, CVEs nos pacotes e conformidade de arquivos essenciais (`README`, `CHANGELOG`, `.gitignore`).
<!-- workflow-sync:begin workflow-release-readiness-estado-4 -->
4. **Estado 4 — Changelog, SemVer, Docs & Release Packaging (`@pr-gatekeeper` + `@docs-engineer`)**:
   <!-- workflow-sync:end workflow-release-readiness-estado-4 -->
   - *Ação*: Compilação das alterações agrupadas por convenção Conventional Commits (`feat`, `fix`, `refactor`, `perf`), validação do bump SemVer (`major`, `minor`, `patch`), geração de release notes e sincronização de documentação técnica via `@docs-engineer`, e atualização formal do `CHANGELOG.md`.
<!-- workflow-sync:begin workflow-release-readiness-estado-5 -->
5. **Estado 5 — Release Verdict & Executive Summary (`@code-review` + `ask_questions`)**:
   <!-- workflow-sync:end workflow-release-readiness-estado-5 -->
   - *Ação*: Emissão da Matriz de Risco Executiva de Release (parecer único do `@code-review`, incluindo convenções documentadas e sugestões para achados cosméticos) e checkpoint formal de decisão humana (Go / No-Go / Contingência) via `ask_questions`.

#### Typed State Bag (`workflow_state`):
```yaml
workflow_state:
  release_versao: "v2.8.0"
  semver_tipo: "major | minor | patch"
  contract_compatibility_status: "compativel | breaking_changes_versionadas"
  database_preflight_status: "aprovado_com_rollback | pendencia_ddl"
  security_secrets_scan: "limpo | segredos_detectados"
  repo_hygiene_status: "conforme | inconforme"
  changelog_atualizado: true
  veredito_final: "GO | NO_GO | PENDENCIA"
```

---

> Antes de cada envio ao `@plan-critic`, aplicar o [portão de frontmatter R-064](invariantes-e-protocolos.md#107-quality-gate-universal-de-revisão-cética-pré-hitl-plan-critic--adr-0014) (§ 10.7).

> **Diretórios Canônicos de Persistência R-064 (`docs/plans/<tipo>/`)**: Gate 1 (`plan_type: test-strategy`) em `docs/plans/test-strategy/` (e `docs/plans/requirements/` para requisitos, `docs/plans/architecture/` para arquitetura, `docs/plans/test-strategy/` para estratégia de testes); Gate 2 (`plan_type: implementation`) em `docs/plans/implementation/`. Agentes planejadores/advisors permanecem 100% Read-Only (com `author` preservando o autor intelectual real do plano e proibição de `@arch-advisor` (modo `solution`) materializar docs no `WORKFLOW-BUG-FIX`), delegando a escrita física do `.md` a `@docs-engineer` antes da aprovação humana (`status: APPROVED`, `approved: true`, `allowed_files`).
