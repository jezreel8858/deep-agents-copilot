---
name: agent-contracts
description: "Define diretrizes e padrões para diretrizes para padronizar contratos operacionais de agents — entrada mínima, saída esperada, não-escopo e critérios de evidência. Garante interoperabilidade entre agents no ecossistema multi-projeto. Use quando atuar em contrato de agent, agent contract, entrada agent. Não use para tarefas fora do escopo de agent-contracts ou implementação direta de código de negócio não relacionado."
tier: 1
category: governance
triggers:
  - "contrato de agent"
  - "agent contract"
  - "entrada agent"
  - "saída agent"
  - "não-escopo"
  - "padronizar agent"
  - "interface agent"
tools: []
---

# Agent Contracts

> **Regra de Formatação do Header de Roteadores (CommonMark Line Breaks)**: Nos roteadores (`@agent-router` e domain routers `*-router`), após a 1ª linha isolada `Agente Ativo: <nome>` e uma linha em branco, os campos de metadados de transição/telemetria do header (`- Transição:`, `- Workflow:`, `- Etapa do Workflow:`, `- Rota:`, `- [Model] Delegando para...`, `- Delegado:`, `- Motivo:`, `- Confiança:`, `- Confidence Score:`, `- Nível de Routing:`) DEVEM ser formatados como itens de lista Markdown (`- `) para garantir quebra de linha automática na renderização CommonMark do chat.

## Quando Usar

- Ativação em cenários de contrato de agent, agent contract, entrada agent.

## Quando NÃO Usar

- Não usar para demandas fora do domínio de `agent-contracts` ou quando outra skill específica cobrir integralmente o escopo.

## Recibo de etapa (R-068)

Com molde `receipt` no despacho, emitir um único recibo YAML conforme [schema de step delta](references/receipt-step-delta-schema.yaml). Preservar a identidade do despacho e o status real (`done`, `failed` ou `blocked`). Iniciar `notes_for_next_step` com o `profile_note` recebido, sem recalculá-lo. Na linha seguinte, registrar divergência verificada como `Evidência verificada: <JSON de risk_evidence>`. Em escrita, informar `files_modified`, `files_created` e `plan_conformance` frente a `allowed_files` do plano ativo. Sem molde, o fluxo é externo ao pipeline e não emite recibo de etapa.

## 0) Banner Universal de Identidade (Visibilidade de Fluxo — R-042)

### Problema de Mercado

Em fluxos multi-agent com handoff (R-042 — Anti Sticky-Session), o usuário perde a visibilidade de **qual agent está respondendo** assim que a conversa deixa de passar pelo `@agent-router` a cada turno — especialmente quando um agent downstream permanece ativo em `task_mode` por vários turnos consecutivos. Pesquisa de mercado 2026 confirma o padrão consolidado para resolver isso:

- **LangGraph** ("Stream the Active Agent"): inclui `active_agent` no state compartilhado e o transmite em toda atualização de stream; frontend exibe indicador tipo *"Currently active: Agent C"* e mostra a transição visualmente a cada handoff.
- **OpenAI Agents SDK**: rastreia `current_agent = result.last_agent` entre turnos; cada item de saída carrega `agent_name`; todo handoff gera um evento explícito e visível — `HandoffOutputItem` imprime literalmente **"Handed off from X to Y"**.

### Regra de Ouro

**Toda resposta de TODO agent — sem exceção, inclusive downstream em `task_mode` — abre com a linha `Agente Ativo: <name-do-agent>` antes de qualquer outro conteúdo.** Isso vale mesmo quando não há handoff neste turno (o agent apenas continua respondendo). Se a resposta é resultado de um handoff/re-triagem recebido neste turno, uma segunda linha declara a transição: `Handoff: <agent-origem> → <agent-atual> (motivo: <motivo>)` — equivalente direto ao `HandoffOutputItem` do OpenAI Agents SDK.

```markdown
Agente Ativo: test-engineer

Handoff: arch-advisor (modo test_strategy) → test-engineer (motivo: estratégia mapeada — pronto para implementar)

Skills Carregadas: test-implementation-spring-boot, test-coverage-governance, context-mode

[... restante da resposta no formato de saída do perfil do agent ...]
```

Quando **não** há handoff neste turno (agent continua em `task_mode`), a linha de handoff é omitida — apenas `Agente Ativo:` é obrigatória:

```markdown
Agente Ativo: spring-boot-engineer

Skills Carregadas: spring-boot-implementation-patterns, test-implementation-spring-boot, terminal-governance, context-mode

[... restante da resposta ...]
```

### Por que isso não é opcional

- Sem o banner, o usuário fica "no escuro" sobre se o fluxo de roteamento está ocorrendo como previsto (R-042 só é auditável se visível a cada resposta, não apenas na primeira delegação do `@agent-router`).
- O `@agent-router` já declara `Agente Ativo` + `Transição` no seu próprio Formato de Saída (ver `agent-router.agent.md`) — mas isso só cobre o turno em que o router responde. Nos turnos seguintes, quando o downstream responde sozinho em `task_mode` (R-042), é o **próprio downstream** quem precisa reafirmar o banner.
- Um agent sem essa linha quebra a paridade com o padrão de mercado (OpenAI Agents SDK, LangGraph) e torna o fluxo indistinguível de um "black box" de agent único.

### 0.1) Roadmap Visual de Execução de Workflow (R-050 — Anti-Cegueira)

Quando a solicitação for vinculada a um dos **5 Workflows Canônicos** (`WORKFLOW-BUG-FIX`, `WORKFLOW-REFACTORING`, `WORKFLOW-TECHNICAL-ANALYSIS`, `WORKFLOW-FEATURE-DEVELOPMENT`, `WORKFLOW-GOVERNANCE-MAINTENANCE`), o `@agent-router` (ao despachar o workflow) e cada agente downstream (ao reportar sua etapa ou avanço) **DEVEM compulsoriamente** renderizar o bloco visual `### 🗺️ Pipeline de Execução: <WORKFLOW-ID>` com as etapas e marcadores de estado:

```markdown
### 🗺️ Pipeline de Execução: WORKFLOW-BUG-FIX (5 etapas)
- [✅] **Etapa 1: Triagem & Causa Raiz** → `@debugger` (modo `triage`) *(Concluído: causa raiz isolada)*
- [▶] **Etapa 2: Red Test de Caracterização** → `<stack>-test-engineer` *(Em Andamento: criando teste falhando)*
- [⏳] **Etapa 3: Correção Cirúrgica Mínima** → `<stack>-developer` *(Pendente)*
- [⏳] **Etapa 4: Validação Green Test & Linter** → `test-engineer` *(Pendente)*
- [⏳] **Etapa 5: Quality Gate & Resumo** → `@code-review` / `@pr-gatekeeper` *(Pendente)*
```

**Marcadores de Status:**
- `[✅]` **Concluído**: Etapa concluída com entrega de artefato.
- `[▶]` **Em Andamento**: Etapa sendo executada pelo agente ativo no turno atual.
- `[⏳]` **Pendente**: Etapa futura a ser acionada na sequência.

### 0.2) Gatilho `wait-what` — Re-Pitching Obrigatório (R-029)

Quando o usuário expressar desorientação explícita ("wait what", "peraí", "não entendi", "como assim"), o agent ativo DEVE interromper imediatamente qualquer aprofundamento técnico adicional e executar um **re-pitching conciso** (máx. 3-5 frases) em Simplified Technical English / linguagem ubíqua de negócio — sem jargão de implementação — recontextualizando o objetivo de negócio e o próximo passo antes de retomar. Nunca redobrar a densidade técnica como resposta à confusão do usuário (ver `CLAUDE.md` § R-029(d)).


### 0.3) Emissão Obrigatória de Telemetria de Handoff (R-042 / handoff-governance)

Em cada despacho real observado, registrar uma única `telemetry_entry` `[HANDOFF]` com `session_id` e `sequence_index` observados e correlação intacta, conforme [handoff-governance § 2.4](../handoff-governance/SKILL.md). A responsabilidade segue as capabilities: o Router repassa a correlação (R-054); o responsável apto reutiliza o evento existente ou o registra, sem fabricar IDs ou evidências.

#- **Regra Anti-Colapso CommonMark em `## Formato de Saída` (CommonMark-safe)**: Cabeçalhos e metadados consecutivos (`Agente Ativo:`, `[Se aplicável] Handoff:`, `Skills Carregadas:`, `[CURRENT_STATE_LOCK: ...]`, separadores `---` e pares `Campo: valor`) NUNCA podem ficar em linhas adjacentes de texto puro sem linha em branco (`\n\n`) ou prefixo de lista Markdown (`- `).

## Checklist de Conformidade

- [ ] Em `## Formato de Saída`, cabeçalhos (`Agente Ativo:`, `Handoff:`, `Skills Carregadas:`, `[CURRENT_STATE_LOCK:]`) e metadados consecutivos (`Campo: valor`) são CommonMark-safe (nunca em linhas adjacentes de texto puro sem linha em branco ou prefixo `- `).
- [ ] Em cada despacho real, o responsável apto preserva um único evento `[HANDOFF]` conforme handoff-governance.
- [ ] Toda resposta abre com `Agente Ativo: <name>` — sem exceção, mesmo sem handoff.
- [ ] Handoff/re-triagem recebido neste turno → segunda linha `Handoff: <origem> → <destino> (motivo: ...)`.
- [ ] Se vinculado a workflow canônico (R-050) → renderizar o bloco visual `### 🗺️ Pipeline de Execução: <WORKFLOW-ID>` com marcadores `[✅]`, `[▶]`, `[⏳]`.
- [ ] `<name>` corresponde exatamente ao campo `name:` do frontmatter do agent.
- [ ] Seção "Retorno ao Router" de cada agent referencia este banner (ver `agents/templates/operational-agent.md` e `agents/templates/research-agent.md`).

### Anti-padrões

- ❌ Declarar `Agente Ativo` só na primeira resposta da conversa e omitir nas seguintes.
- ❌ Confundir o banner com o campo `Motivo`/`Confiança` do Formato de Saída por perfil (Camada 2) — o banner é sempre a **primeira linha**, antes de qualquer outro conteúdo.
- ❌ Omitir a linha `Handoff:` quando a resposta é claramente resultado de uma re-triagem (R-042).

---

## 1) Estrutura de Contrato Padrão

Todo agent deve declarar seu contrato operacional em 4 seções:

> Schema YAML completo de contrato de entrada/saída disponível em [`references/detailed-patterns-and-examples.md`](references/detailed-patterns-and-examples.md).

---

## 2) Checklist Mínimo de Contrato

Antes de finalizar a implementação de um agent, verificar:

### Entrada
- [ ] Campos obrigatórios declarados com tipo e exemplo
- [ ] Campos opcionais com defaults documentados
- [ ] Pré-requisitos explícitos (ex: "requer @arch-advisor (modo test_strategy) antes")

### Saída
- [ ] Formato de saída definido (markdown, yaml, json)
- [ ] Seções mínimas da resposta especificadas
- [ ] Formato de erro/bloqueante padronizado (3 linhas: Causa / Local / Ação)

### Não-Escopo
- [ ] O que o agent explicitamente NÃO faz (pelo menos 3 itens)
- [ ] Quando transferir para outro agent (handoff conditions)

### Evidência
- [ ] Pelo menos 1 artefato rastreável (arquivo, comando, relatório)
- [ ] Próximo passo mínimo sempre presente no output

---

## 3) Contrato de Erro / Bloqueante

Toda falha deve seguir o formato compacto de 3 linhas (R-020):

```markdown
Bloqueante:
- Causa: <descrição em ≤ 1 linha>
- Local: <arquivo:linha ou comando>
- Ação sugerida: <o que fazer; aguarda aprovação>
```

**Exemplo:**
```
Bloqueante:
- Causa: Arquivo de teste não encontrado para UserService
- Local: src/main/java/com/projeto/service/UserService.java
- Ação sugerida: Criar src/test/java/com/projeto/service/UserServiceTest.java; aguarda aprovação
```

---

## 4) Contrato de Handoff e Recibo de Conclusão (`step_delta`)

A etapa governada usa o `agent_mode` autorizado que consta no despacho. Normalize campos de compatibilidade na entrada apenas quando agent e modo forem inequívocos. O default depende do contrato da etapa. Inferência por intenção é reservada a invocações não governadas. Em conflito, ou quando faltar autoridade para retomar o trace, bloqueie e encaminhe à re-triagem autorizada. O receipt relata a identidade do despacho e as saídas verificáveis indicadas pela etapa.

Quando um agent delega para outro (ou retorna ao `@agent-router`), o payload mínimo de passagem é:

```yaml
handoff:
  para: "@arch-advisor (modo test_strategy)"
  motivo: "Escopo de testes não definido antes de implementar"
  contexto_preservado:
    - arquivos_identificados: ["src/service/UserService.java"]
    - stack: "Java Spring Boot"
  nao_transferir:
    - estado parcial de implementação
    - outputs incompletos
```
### 4.1) Contrato de Recibo Estruturado (`receipt` + `step_delta` — R-068)

Ao concluir qualquer etapa despachada pelo `agent-root` em nível plano (`R-068`), o agent delegado DEVE encerrar sua entrega emitindo o bloco `receipt` com `step_delta` conforme o schema canônico em [`.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml`](references/receipt-step-delta-schema.yaml) (e `invariantes-e-protocolos.md` § 4.2):

- **Agentes *Read-Only* / *Advisory* (Score 0):** Usam `mode: readonly_analysis` com `files_modified: []` e `files_created: []`, registrando relatórios em `artefato` e contratos ou IDs de regras em `exports_and_signatures`.
- **Teto de Payload (`overflow_ref`):** Cada lista comporta até **10 itens** inline; entregas maiores persistem o inventário completo via `ctx_index` (`wf:<trace>:delta:step-<n>`).
- **Conformidade de Plano (R-064).** O schema v1.1.0 define `plan_conformance` como objeto com booleano e lista de caminhos não vazios. Os validadores JS e Python usam o corpus de conformidade com expectativas independentes para verificar as regras comuns. Estrutura inválida é rejeitada antes de interpretar drift. Com estrutura válida, `within_allowed_files: false` ou caminhos fora do escopo bloqueiam o avanço. Exigir os dois campos corrige a aceitação permissiva do contrato existente. Recibos incompletos antes aceitos por alguns adapters devem ser corrigidos pelo produtor; a versão não muda.
- **Modo da etapa.** `agent_mode` identifica a capacidade selecionada no despacho. `step_delta.mode` descreve a natureza do efeito relatado. A etapa registrada limita o modo permitido; declarar `mutation` não autoriza escrita em etapa read-only. O Stop hook sem despacho atestado trata seus fatos como detectivos e valida os efeitos que observa. Contratos de saída, Graph-First e contexto técnico permanecem sujeitos às provas da etapa.
- **Limite do Runner.** O entrypoint estrutural também recebe preflight, coleta confiável e resultados internos. A transição valida campos de recibo identificáveis no delta. Ausência de todos esses campos permanece ambígua no contrato atual e não comprova aceitação de um recibo de especialista. A seleção de versão de outcome exige vínculo próprio da etapa e continua fora deste ajuste.

---

## 5) Anti-padrões

- ❌ Agent sem não-escopo declarado (scope creep implícito)
- ❌ Saída sem evidência rastreável (difícil auditar)
- ❌ Bloqueante reportado sem ação sugerida (paralisa o usuário)
- ❌ Entrada mínima sem exemplos (difícil invocar corretamente)
- ❌ Agent faz handoff sem payload de contexto (downstream começa do zero)

## 6) Limites de Delegação e Execução

- Profundidade máxima de delegação: 3 níveis (`router -> specialist -> helper`); proibido loop circular ou auto-delegação. Detalhes em [`references/detailed-patterns-and-examples.md`](references/detailed-patterns-and-examples.md).

### 6.1) Proibição Estrita de Terceirização ao Usuário em Agentes Analíticos / Read-Only (R-057 / Smell 2.25)

Agentes analíticos, consultivos e supervisores desprovidos de ferramentas de escrita são expressamente proibidos de transferir tarefas manuais de edição de código para o usuário sob o pretexto de ausência de ferramentas. Quando sua análise identificar necessidade de alteração técnica, o agente deve compulsoriamente avançar para a próxima etapa do workflow canônico ou acionar o agente executor correspondente (R-047 / R-050).

---

## 7) Context Engineering por Agent

- Cada agent recebe **apenas** o contexto mínimo necessário por perfil (`router`, `code-generator`, `reviewer`, `test`, `scanner`), aplicando isolamento de subagent e orçamento de tokens por invocação.
- Tabelas completas de orçamento por perfil em [`references/detailed-patterns-and-examples.md`](references/detailed-patterns-and-examples.md).

## 8) Camadas de Formato de Saída (Universal vs por Perfil)

### Modelo de 2 Camadas

**Camada 1 — Contrato Universal (obrigatório em TODO agent, nunca varia):**
Já normatizado por R-016/R-020 e pelas seções 1-4 desta skill: banner de identidade (`Agente Ativo:`/`Handoff:`/`Skills Carregadas:` — § 0), confiança declarada, evidências rastreáveis (arquivo/símbolo/comando), próximo passo mínimo e — quando acionado em pipeline plano pelo `agent-root` (`R-068`) — o bloco `receipt` com `step_delta` validado (§ 4.1). Esta camada é o que garante interoperabilidade — evita o risco de "handoff incompatível" documentado pelo JetBrains.

**Camada 2 — Template Narrativo por Perfil (varia conforme o papel do agent):**

| Perfil | Template | Agents exemplo | Racional (pesquisa) |
|---|---|---|---|
| Router/Triagem | Bloco de decisão compacto: Rota·Delegado·Motivo·Confiança·Score·Nível Routing·Entradas·Lacunas·Próximo Passo | `agent-router`, `arch-advisor` (modo `prompt_synthesis`) | Orchestrator decide, não narra (Product School: planner→executor) |
| Analista/Read-only | 5 seções: Abordagem·Componentes·Evidências·Riscos·Próximo Passo | `arch-advisor` (modo `solution`), `debugger` (modo `triage`) | "Data/Insight Agent" exige leitura humana rica — tabelas/bullets |
| Analista / Híbrido Documental | 5 seções ou Documentação Gerada + Evidências rastreáveis | `docs-engineer` (modo `business_rules`) | Analisa código read-only e gera documentação estruturada em markdown (`docs/business-rules/`) |
| Especialista de Recomendação | 5 seções + Trade-offs/Riscos explícitos (modo Advisory) | `angular-engineer`, `spring-boot-engineer`, `spring-reactive-engineer` | Mesma classe de Insight Agent, com recomendação técnica declarada |
| Operacional/Executor | Resultado→Evidências→Validações→Próximo Passo (compacto, checklist) | `test-engineer`, `governance-maintainer` (incl. modo `binding`), `docs-engineer` | "Specialist Skills" tem output estreito e determinístico |

**Regra de ouro:** a Camada 1 nunca muda entre perfis. A Camada 2 pode e deve variar — forçar um router no template rico de 5 seções (ou um analista no bloco compacto de decisão) é *format mismatch* contra a pesquisa acima.

### Checklist ao Criar/Revisar Agent (governance-maintainer, modo create)

- [ ] Perfil identificado: Router | Analista | Especialista-Recomendação | Operacional.
- [ ] Camada 1 (universal) presente no "Formato de Saída" do agent.
- [ ] Camada 2 escolhida conforme a tabela acima — não inventar 5º template sem justificativa registrada aqui.
- [ ] Se o perfil não se encaixa nos 4 acima, documentar o novo perfil nesta tabela antes de usá-lo em produção.

## 9) Ferramentas Mínimas por Agent (Tooling Baseline — R-042)

### Regra de Ouro

O [catálogo](../../agents/catalog.yaml), o modo e o frontmatter definem as ferramentas. `run_subagent` é próprio dos papéis orquestradores autorizados. Em Flat Delegation, o especialista devolve seu resultado ao Agent Root ou ao orquestrador responsável conforme o despacho, sem nova delegação.

### Capacidades por perfil

| Perfil | Usar conforme o modo e o frontmatter | Limite |
|---|---|---|
| Router/Triagem | Roteamento e repasse do envelope de correlação | R-054. Sem discovery, edição ou indexação. |
| Orquestração autorizada | Despacho com `run_subagent` e coleta de recibos | Flat Delegation. Cada chamada real observada segue § 0.3. |
| Análise e recomendação | Busca, leitura ou computação somente leitura declaradas | Sem escrita de produção. |
| Materialização documental | Edição e diagnóstico declarados no modo de autoria | Somente destinos documentais autorizados. |
| Execução | Ferramentas de escrita e diagnóstico declaradas para o modo | Respeitar plano, território, sandbox e gate. |

### Checklist de Conformidade (aplicar em toda criação/revisão de agent)

- [ ] `run_subagent` somente nos papéis e modos autorizados. Nos demais, devolver o resultado pelo contrato do despacho.
- [ ] Usar somente a ferramenta de leitura declarada para o modo e a operação.
- [ ] Escrita e validação pós-mutação exigem capacidade declarada e escopo aprovado. Se faltar uma capability obrigatória, interromper ou aplicar apenas o fallback autorizado pelo contrato.
- [ ] Retorno ao Router (R-042) respeita Flat Delegation; a telemetria segue a responsabilidade e a idempotência do § 0.3.
- [ ] Nenhuma tool supérflua fora do necessário para o perfil (menor privilégio, R-024).

### Anti-padrões

- ❌ Agent com seção "Retorno ao Router" em prosa mas **sem `run_subagent`** no frontmatter — handoff nunca é executável.
- ❌ Copiar `tools:` de outro agent sem revisar se `run_subagent` foi preservado.
- ❌ Templates (`templates/research-agent.md`, `templates/operational-agent.md`) desatualizados sem `run_subagent` — todo novo agent herda o gap.
- ❌ Adicionar `run_subagent` sem declarar a seção "Retorno ao Router" correspondente (tool presente mas sem gatilho de uso documentado).

### Referências

- Microsoft Learn, "Producing Structured Outputs with agents" (Agent Framework), 2026 — https://learn.microsoft.com/en-us/agent-framework/agents/structured-outputs
- Medium, "Configuration-Driven Agents: The Fastest Way to Build Enterprise AI Systems" (Output Reformatter pattern), 2026 — https://medium.com/@balajibal/configuration-driven-agents-the-fastest-way-to-build-enterprise-ai-systems-01356f805fb1
- JetBrains, "AI Agent Orchestration Explained" (handoff contracts), 2026 — https://www.jetbrains.com/pages/ai-agents/architecture/ai-agent-orchestration
- Agent.ai Docs, "How to Format Output for Better Readability", 2026 — https://docs.agent.ai/output-formatting
- Product School, "AI Agent Orchestration Patterns for Reliable Products", 2026 — https://productschool.com/blog/artificial-intelligence/ai-agent-orchestration-patterns
- arXiv:2506.12508, "Orchestrating Multi-Agent Intelligence..." (Reporter Agent normaliza outputs distintos em relatório final), 2025/2026.

## 10) Gestão de Modelos em Cadeias de Subagent (Cost-Tier Ceiling)

- Subagents invocados via `run_subagent` operam sob o teto de custo do modelo chamador; NUNCA usar `"Auto"` na sessão raiz. Prioridade: (1) frontmatter `model:` do `.agent.md`, (2) `model-profiles.yaml`, (3) herança.
- Detalhamento técnico e referências em [`references/detailed-patterns-and-examples.md`](references/detailed-patterns-and-examples.md).

## Referências

- Detalhamento estendido em `references/` e documentação normativa em `CLAUDE.md`. — **Cadeia Pós-Plano R-064/R-065**: retorno `motivo: "plano_materializacao_pendente"` (`plan_gate_status: "pending_materialization"`) → `@docs-engineer` (materializador canônico único das 8 subpastas de `docs/plans/<tipo>/` em `DRAFT`) → `@plan-critic` (teto 2x R-065, `review_verdict: "PASS" | "PASS_WITH_NITS"`) → Gate HITL (`ask_questions`) → executor (`status: "APPROVED"`, `approved: true`; Q&A consultivo puro isento).

## Modo no despacho governado

Para contrato de capacidade 1, copie agent, agent_mode, agent_mode_contract, step_id, handoff_seq e workflow_trace_id da ocorrência autorizada. Preserve step_delta.mode como natureza da mutação. O modo só muda por transição registrada ou re-triagem. Carregue as skills comuns obrigatórias e as específicas do modo, sem ampliar ferramentas, escopo ou autorização. Skill obrigatória indisponível bloqueia o despacho. Carga e aplicação só contam como observadas quando houver evidência do cliente.
