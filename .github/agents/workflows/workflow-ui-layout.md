> **Fonte de verdade operacional:** [`CLAUDE.md`](../../../CLAUDE.md) § R-050, R-064 e R-042.

> As etapas finas de grounding e delta seguem o [procedimento Graph-First](../../../docs/agent-context/graph-first-evidence.md). O template de pipeline aplica o perfil e o escopo sem alterar os checkpoints canônicos. Ajuste cosmético usa VFL. Mudança estrutural usa grounding antes do plano e delta antes da revisão.
> **Índice completo:** [`.github/agents/workflows.md`](../workflows.md).

---

### 3.A WORKFLOW AUXILIAR: `WORKFLOW-UI-LAYOUT` (Validação de Layout/UI Autenticada — VFL)

> **Objetivo**: Validar layout, responsividade e acessibilidade de telas Angular/React em apps autenticadas via Playwright MCP, sem expor credenciais, com paridade entre stacks.
> **Natureza**: workflow **auxiliar (não numerado)** — vinculado aos fluxos `WORKFLOW-FEATURE-DEVELOPMENT` (Estado de implementação/UI) e `WORKFLOW-BUG-FIX` (bugs de layout). **Não altera** a lista dos workflows canônicos 1-9.
> **Gatilho de Entrada**: pedido de validação visual/layout que exija login (VFL, `storageState`, SSO/MFA) em `[PROJETO-ALVO]`.
> **Skills de referência**: `.github/skills/frontend-visual-feedback-loop/SKILL.md` (ordem de ferramentas, viewports, cleanup) e `.github/skills/playwright-mcp/SKILL.md` (§ 7.1–7.3: versão fixa, auth, MCP vs CLI).

<!-- workflow-sync:begin workflow-ui-layout-mermaid -->
```mermaid
flowchart TD
    Start(["Pedido de validação de layout autenticado"]) --> S1["<b>1. Plano UI/Layout (R-064)</b><br/>Agente: @arch-advisor | @arch-advisor<br/>Seção UI/Layout: auth strategy, ambiente, origens, viewports, projeto-alvo"]
    S1 --> Gate{{"Aprovação humana via ask_questions<br/>(status: approved)"}}
    Gate --> S2["<b>2. Setup de Auth</b><br/>Agente: @test-engineer | @test-engineer<br/>Projeto setup grava storageState; segredos só por env"]
    S2 --> S3["<b>3. Implementação / Ajuste + Loop VFL</b><br/>Agente: @developer | @developer<br/>resize → snapshot → console → screenshot sob demanda → browser_close"]
    S3 --> S4["<b>4. Quality Gate de UI</b><br/>Viewports 375/768/1440, AOM, console limpo, zero segredos em logs/traces"]
    S4 --> End(["Evidências anexadas ao Gate do fluxo de origem"])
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
<!-- workflow-sync:end workflow-ui-layout-mermaid -->

<!-- workflow-sync:begin workflow-ui-layout-estados -->
| Estado | Responsável | Entrada | Saída / Critério |
| :--- | :--- | :--- | :--- |
| 1. Plano UI/Layout | `@arch-advisor` / `@arch-advisor` (read-only, sem tools `playwright/*`) | Pedido + contexto de `[PROJETO-ALVO]` | Plano R-064 com seção UI/Layout e aprovação humana (`plan_ref` aprovado) |
| 2. Setup de Auth | `@test-engineer` / `@test-engineer` | Plano aprovado | `storageState` gerado fora do versionamento; usuário de teste dedicado, menor privilégio, ambiente não produtivo; SSO/MFA via `--user-data-dir` com login humano |
| 3. Loop VFL | `@developer` / `@developer` | Sessão autenticada | Ajustes mínimos + evidências por viewport; `browser_close` ao final |
| 4. Quality Gate | Executor + revisão do fluxo de origem | Evidências | Checklist do VFL aprovado; sem credenciais literais |
<!-- workflow-sync:end workflow-ui-layout-estados -->

**Invariantes**:
- R-064: nenhuma edição de código de produção sem `plan_ref` aprovado; aprovação humana obrigatória antes do Estado 2.
- Auth por local do token (`token_storage`): `.github/skills/playwright-mcp/references/auth-token-storage-patterns.md`.
- Credenciais SOMENTE por variáveis de ambiente (nunca em prompt, `browser_type`/`browser_fill_form`, log, trace ou commit); `--extension` proibido.
- `@playwright/mcp` em versão fixa (sem tag flutuante); decisão MCP vs CLI conforme `playwright-mcp/SKILL.md` § 7.3.
- Roteamento: os routers de domínio (`@agent-router`, `@agent-router`) despacham em nível plano e não possuem tools `playwright/*`.

> Antes de cada envio ao `@plan-critic`, aplicar o [portão de frontmatter R-064](invariantes-e-protocolos.md#107-quality-gate-universal-de-revisão-cética-pré-hitl-plan-critic--adr-0014) (§ 10.7).

> **Diretórios Canônicos de Persistência R-064 (`docs/plans/<tipo>/`)**: Gate 1 (`plan_type: feature`) em `docs/plans/feature/` (e `docs/plans/requirements/` para requisitos, `docs/plans/architecture/` para arquitetura, `docs/plans/test-strategy/` para estratégia de testes); Gate 2 (`plan_type: implementation`) em `docs/plans/implementation/`. Agentes planejadores/advisors permanecem 100% Read-Only (com `author` preservando o autor intelectual real do plano e proibição de `@arch-advisor` (modo `solution`) materializar docs no `WORKFLOW-BUG-FIX`), delegando a escrita física do `.md` a `@docs-engineer` antes da aprovação humana (`status: APPROVED`, `approved: true`, `allowed_files`).
