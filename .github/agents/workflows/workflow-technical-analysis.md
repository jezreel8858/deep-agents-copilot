> **Fonte de verdade operacional:** [`CLAUDE.md`](../../../CLAUDE.md) § R-050, R-041 e R-042.  

> As etapas finas de grounding e delta seguem o [procedimento Graph-First](../../../docs/agent-context/graph-first-evidence.md). O template de pipeline aplica o perfil e o escopo sem alterar os checkpoints canônicos. O mapeamento estrutural permanece em FAST. Um pedido conceitual segue para parecer consultivo.
> **Índice completo:** [`.github/agents/workflows.md`](../workflows.md).

---

### 3.3 WORKFLOW 3: `WORKFLOW-TECHNICAL-ANALYSIS` (Análise Técnica, Diagnóstico e Auditoria Especializada)

- **Objetivo**: Conduzir investigações conceituais, diagnósticos de segurança, performance, conformidade de domínio, arquitetura de telas/fluxos por stack técnica ou levantamento de arquitetura de forma estritamente analítica e não mutativa, concluindo com propostas acionáveis para Fast-Chaining.
- **Gatilhos de Fast-Path**: `"analisar"`, `"diagnosticar"`, `"como funciona"`, `"mapear arquitetura"`, `"verificar segurança"`, `"avaliar performance"`, `"conformidade adr"`, `"bounded context"`, `"analisar tela"`, `"analisar fluxo"`, `"identificar melhorias"`.
- **Política R-041**: **Bypass Total** de `@arch-advisor` (modo `prompt_synthesis`). Direcionamento imediato ao especialista analítico.

**Consulta localizada (Q&A puro):** para explicar um símbolo identificado, sem alteração,
plano, diagnóstico transversal ou decisão humana, o router emite `ordem_execucao: [1]`
em modo `advisory_readonly`. A etapa sem gate reúne leitura delimitada, resposta com
evidência e recibo do mesmo especialista; não emitir etapa separada de síntese. Os estados
analíticos abaixo não são delegações distintas nesse caso. Não abrir sub-rotina nem pedir
decisão sobre implementação não solicitada. O perfil (`FAST` quando a leitura é verificada e delimitada) é calculado pelo router antes da emissão ([§ 4.4](invariantes-e-protocolos.md)) e segue o [handoff comum](../../skills/handoff-governance/SKILL.md#perfis-de-execução-na-ide) na mesma etapa.

<!-- workflow-sync:begin workflow-technical-analysis-mermaid -->
```mermaid
flowchart TD
    Start(["⚡ Fast-Path Análise Técnica"]) --> RouterSelect["<b>1. Triagem & Despacho Analítico</b><br/>Agente: @agent-router<br/>Ação: Seleciona especialista de domínio ou stack"]
    RouterSelect --> CatGlobal{"Categoria de Análise"}
    CatGlobal -- "Arquitetura Global / Domínio" --> A1["@codegraph-engine / @arch-advisor (modo ddd) / @code-review (modo adr)"]
    CatGlobal -- "Segurança & Compliance" --> A2["@security-reviewer / @code-review (modo compliance)"]
    CatGlobal -- "Performance & Otimização" --> A3["@code-review (modo performance) / @arch-advisor"]
    CatGlobal -- "Arquitetura de Tela / Frontend" --> A4["@agent-router → @arch-advisor (Read-Only)"]
    CatGlobal -- "Arquitetura de Serviço / Backend" --> A5["@agent-router / @agent-router / @agent-router / @agent-router / @agent-router / @agent-router (Advisors)"]
    CatGlobal -- "Solução Cross-Stack / Contratos" --> A6["@arch-advisor (modo solution)"]
    CatGlobal -- "Infraestrutura / DevOps / CI-CD" --> A7["@code-review (modo devops) (Read-Only)"]
    CatGlobal -- "Múltiplas Dimensões Independentes [P]" --> FanOut["<b>1d. Fan-out Multidimensional</b><br/>Fan-out/Fan-in (handoff-governance § 5.1)<br/>Ação: Dispara N especialistas em paralelo"]
    FanOut --> Collect["<b>2. Coleta Determinística Read-Only</b><br/>Agente: Especialista Ativo<br/>Ação: Inspeção via AST/Grafo/context-mode sem mutação"]
    A1 --> Collect
    A2 --> Collect
    A3 --> Collect
    A4 --> Collect
    A5 --> Collect
    A6 --> Collect
    A7 --> Collect
    Collect --> CheckComposed{"Exige Sub-rotina<br/>Multidisciplinar?"}
    CheckComposed -- "Sim" --> SubAnalytic["<b>2b. Sub-rotina Analítica Composta</b><br/>Agente: sub-agente especialista em sub-rotina<br/>Ação: Análise complementar com return_to_parent"]
    SubAnalytic --> Collect
    CheckComposed -- "Não" --> Synth["<b>3. Síntese Técnica & Propostas Acionáveis</b><br/>Agente: Especialista Ativo<br/>Ação: Relatório com evidências e tabela [PROPOSTA-1..N]"]
    Synth --> ChainingDecision{"Usuário decide<br/>implementar?"}
    ChainingDecision -- "Sim ('implemente a 1')" --> FastChaining["⚡ Fast-Chaining R-050.1 → WORKFLOW-REFACTORING ou FEATURE"]
    ChainingDecision -- "Dúvida / Ajuste" --> AskUser["Esclarecimento via ask_questions (R-047)"]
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
<!-- workflow-sync:end workflow-technical-analysis-mermaid -->

#### Cadeia Sequencial e Papéis:
<!-- workflow-sync:begin workflow-technical-analysis-estado-1 -->
1. **Estado 1 — Despacho para Especialista Analítico**:
   <!-- workflow-sync:end workflow-technical-analysis-estado-1 -->
   O router direciona sem desvios para o agente cujo domínio ou stack cobre a pergunta:
   - *Arquitetura Estrutural & Grafo*: `@codegraph-engine` (dependências/ciclos), `@arch-advisor` (modo `ddd`) (domínios/God Classes), `@code-review` (modo `adr`) (conformidade arquitetural).
   - *Segurança & Governança*: `@security-reviewer` (OWASP/CVE/secrets), `@code-review` (modo `compliance`) (LGPD/SOC 2).
   - *Engenharia de Performance*: `@code-review` (modo `performance`) (CWV/N+1/profiling), `@arch-advisor` (planos de execução SQL Oracle/Informix).
   - *Arquitetura de Telas & Fluxos por Stack*: `@arch-advisor` (reatividade de estado, memory leaks, detecção de mudança, SSR), `@arch-advisor` (concorrência, camada de persistência, clean architecture), `@arch-advisor` (reatividade não-bloqueante, backpressure, event-loop), `@arch-advisor` (transações distribuídas, Stateless pools).
   - *Viabilidade Técnica & Contratos*: `@arch-advisor` (modo `solution`) (Technical Blueprint, OpenAPI, modelo de dados).
   - *Infraestrutura & DevOps*: `@code-review` (modo `devops`) (Dockerfile, Kubernetes, pipelines CI/CD, Infrastructure-as-Code — read-only).
   - *Sub-rotina 1d (Fan-out Multidimensional)*: Se a solicitação abranger **2+ categorias independentes simultâneas** (ex.: "avalie segurança E performance deste módulo"), marcada `[P]` por R-018, o `@agent-router` aplica o padrão **Fan-out/Fan-in (Orchestrator-Workers)** já definido em `handoff-governance/SKILL.md` § 5.1: dispara os N especialistas em paralelo (cada um estritamente read-only, sem efeito colateral, portanto seguro paralelizar) e agrega os achados em UM relatório único no Estado 3 (fan-in obrigatório — nunca fragmentar em múltiplas respostas sem síntese).
<!-- workflow-sync:begin workflow-technical-analysis-estado-2 -->
2. **Estado 2 — Coleta & Diagnóstico Determinístico (Guardrail de Imutabilidade)**:
   <!-- workflow-sync:end workflow-technical-analysis-estado-2 -->
   - O agente opera estritamente em modo Read-Only / Advisory: **proibido o uso de ferramentas mutativas** (`create_file`, `replace_string_in_file`, `insert_edit_into_file`).
   - Todo achado DEVE citar `arquivo:linha` (R-044) e usar o `context-mode` MCP (`ctx_execute` / `ctx_search`) para evitar saturação da janela de contexto.
   - *Sub-rotina 2b (Análise Composta)*: Se a investigação exigir visão multidisciplinar (ex.: arquiteto consultando especialista de banco), aciona sub-rotina com `call_type: "subroutine"` e `return_to_parent: true`. Sujeita ao teto `MAX_DEPTH = 3` de `handoff-governance/SKILL.md` § 2.4 — acima disso, força retorno ao `parent_agent`/`@agent-router` com `motivo: "circuit_breaker_max_depth_exceeded"`.
<!-- workflow-sync:begin workflow-technical-analysis-estado-3 -->
3. **Estado 3 — Síntese e Propostas Acionáveis para Fast-Chaining (R-047 / R-050.1)**:
   <!-- workflow-sync:end workflow-technical-analysis-estado-3 -->
   - Emissão de relatório técnico estruturado (Abordagem · Diagnóstico · Evidências com `arquivo:linha` · Impacto · **Confiança** `<0.00–1.00>` conforme `confidence-fallback-policy`).
   - **Tabela Mandatória de Propostas Acionáveis (com Escape Hatch)**: O relatório DEVE concluir com a listagem formal numerada (`[PROPOSTA-1]`, `[PROPOSTA-2]`) indicando o tipo de esforço, arquivos-alvo e o workflow de destino recomendado (`WORKFLOW-REFACTORING`, `WORKFLOW-FEATURE-DEVELOPMENT` ou `WORKFLOW-BUG-FIX`). **Se a análise não revelar achado acionável relevante**, o especialista declara explicitamente `"Nenhuma proposta necessária — conformidade validada"` em vez de manufaturar sugestões de baixo valor apenas para preencher o formato.
   - Encerramento ativo com pergunta ao usuário via `ask_questions` (R-047), habilitando o **Fast-Chaining (R-050.1)** imediato no turno seguinte.

#### Typed State Bag (`workflow_state`):
```yaml
workflow_state:
  tipo_analise: "arquitetura_stack | seguranca_owasp | performance_cwv | grafo_blast_radius | ddd_bounded_context | conformidade_adr"
  escopo_alvo:
    modulo_ou_tela: "<nome-do-modulo-ou-tela>"
    arquivos_analisados:
      - "<caminho/arquivo.ext:linha>"
  diagnostico_sumario: "<resumo dos achados em 1-3 linhas>"
  confianca: 0.85
  analise_multidimensional:
    aplicavel: false
    especialistas_fan_out: []
  propostas_acionaveis:
    - id: "PROPOSTA-1"
      titulo: "<titulo-da-melhoria>"
      tipo: "refactoring | feature | bug_fix"
      arquivos_afetados:
        - "<caminho/arquivo.ext>"
      proximo_workflow: "WORKFLOW-REFACTORING"
```

---

> Antes de cada envio ao `@plan-critic`, aplicar o [portão de frontmatter R-064](invariantes-e-protocolos.md#107-quality-gate-universal-de-revisão-cética-pré-hitl-plan-critic--adr-0014) (§ 10.7).

> **Diretórios Canônicos de Persistência R-064 (`docs/plans/<tipo>/`)**: Gate 1 (`plan_type: architecture`) em `docs/plans/architecture/` (e `docs/plans/requirements/` para requisitos, `docs/plans/architecture/` para arquitetura, `docs/plans/test-strategy/` para estratégia de testes); Gate 2 (`plan_type: implementation`) em `docs/plans/implementation/`. Agentes planejadores/advisors permanecem 100% Read-Only (com `author` preservando o autor intelectual real do plano e proibição de `@arch-advisor` (modo `solution`) materializar docs no `WORKFLOW-BUG-FIX`), delegando a escrita física do `.md` a `@docs-engineer` antes da aprovação humana (`status: APPROVED`, `approved: true`, `allowed_files`).
