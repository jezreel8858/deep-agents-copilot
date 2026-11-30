---
name: ctx-resume
description: Retoma contexto específico via `ctx_search(source:"checkpoint::<slug>")`. Cobre cenário de múltiplos chats abertos com checkpoints distintos — lista e seleciona o correto.
agent: 'agent'
router_bypass: utility
model: "Gemini 4 Hydrogen"
tools: ['context-mode/ctx_search', 'ask_questions']
argument-hint: '<task-slug | short-id> (opcional)'
---

# `/ctx-resume`

Reidrata contexto antes de planejar, implementar ou validar. Cobre: mesmo chat, novo chat, e múltiplos chats simultâneos com checkpoints diferentes.

> **Propósito**: Reidratar e restaurar o contexto de uma sessão anterior a partir de checkpoints salvos no FTS5.
> **Workspace**: `${workspaceFolder}`

---

## 🎯 Invocação e Variáveis Nativas

Invocação via comando slash `/ctx-resume` (argumento opcional: `<task-slug | short-id>`), aceitando registros **v2** (`checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>`, 4 segmentos) e **v1** legados (`checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>`, 3 segmentos), com suporte às variáveis nativas do VS Code Copilot:
- `${file}`: Arquivo ativo atualmente aberto e em foco no editor.
- `${selection}`: Trecho de código ou texto selecionado no editor no momento da chamada.
- `${workspaceFolder}`: Diretório raiz do workspace ativo na sessão.

---

## 🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO

- ❌ **NÃO** invocar `@agent-router` nem delegar via `run_subagent` — este prompt utilitário possui `router_bypass: utility` (exceção canônica a R-037/R-063) e DEVE ser executado diretamente pelo Orquestrador Raiz.
- ✅ O uso de `context-mode` (`ctx_batch`, `ctx_execute`, `ctx_search`) é **100% OBRIGATÓRIO** quando disponível; ferramentas nativas são **fallback exclusivo** de indisponibilidade (`R-056`).
- ✅ **APENAS** buscar e reidratar os dados de checkpoints previamente salvos no FTS5.
- ✅ **SEMPRE** listar opções claras via `ask_questions` quando o slug não for fornecido.
- ❌ **NÃO** sobrescrever checkpoints existentes durante a retomada.
- ❌ **NÃO** executar ações do plano antes que o usuário confirme a retomada do contexto.

---

---

## 📋 Fluxo de Execução Passo a Passo

1. **Coleta de Contexto**: Avaliar os insumos fornecidos (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos do comando `/ctx-resume`).
2. **Execução Governada**: Seguir rigorosamente as etapas operacionais detalhadas nas seções abaixo respeitando os limites de escopo e precedência do `context-mode` (`R-056`/`R-059`).
3. **Validação e Apresentação**: Verificar o checklist de conformidade antes de apresentar a saída consolidada.

---

## Sintaxe

```
/ctx-resume                     → lista todos os checkpoints disponíveis (v1 e v2)
/ctx-resume "<task-slug>"       → resolve por task-slug exato (direto se único; ask_questions R-027 se múltiplos)
/ctx-resume "<short-id>"        → resolve direto pelo sufixo curto hexadecimal v2 ([a-f0-9]{6,8})
```

## Execução obrigatória

### Passo 0 — Tentar retomada diretamente
Execute a busca de checkpoints primeiro.
Se houver falha por `Not connected`, aplique R-022 (1 auto-recuperação) e repita a busca uma única vez.

### Cenário 1 — Múltiplos chats / não sei qual retomar (sem argumento)

**Passo 1a — Listar todos os checkpoints disponíveis:**

```javascript
ctx_search({
  queries: ["task date lastStep nextStep summary"],
  source: "checkpoint::",
  limit: 10
})
```

**Passo 1b — Seleção e desambiguação via `ask_questions` (`R-027`):**

Ordene os candidatos (v2 de 4 segmentos e v1-legacy de 3 segmentos) do mais recente para o mais antigo (2–4 opções reais, `header` ≤ 25 chars, `allowFreeformInput: true`, 1ª opção `(Recomendado)` e `description` no formato `[Consequência prática + Trade-off]`):

```javascript
ask_questions({
  questions: [{
    header: "Retomar Checkpoint",
    question: "Qual checkpoint deseja restaurar nesta sessão?",
    allowFreeformInput: true,
    options: [
      {
        label: "<task-slug>::<YYYY-MM-DD-HHmm>::<short-id> (Recomendado)",
        description: "Restaura imediatamente o snapshot mais recente deste fluxo; ignora checkpoints anteriores."
      },
      {
        label: "<task-slug>::<YYYY-MM-DD-HHmm> (v1-legacy ou anterior)",
        description: "Restaura estado anterior compatível com v1/v2; exige revisar deltas mais novos."
      },
      {
        label: "🔍 Detalhar: <task-slug>",
        description: "Exibe os campos completos do checkpoint em markdown puro antes de confirmar a retomada."
      }
    ]
  }]
})
```

**Se o usuário selecionou um checkpoint direto (sem 🔍):** ir para o Passo 1c.

**Se o usuário selecionou 🔍 Detalhar `<task-slug>`:** responder com **somente markdown** (sem nenhuma tool call — garante renderização correta).

Inclua todos os campos disponíveis no checkpoint recuperado:

```markdown
**🔖 <task-slug>::<YYYY-MM-DD-HHmm>  ✅ done**

↩ **último:** <lastStep>
→ **próximo:** <nextStep>
📁 `<arquivo1>` · `<arquivo2>`
🏷 <tag1> · <tag2>

📋 **Resumo:** <summary>

✅ **Ações concluídas:**
- <ação 1>
- <ação 2>

🧠 **Decisões:**
- <decisão 1>

🚧 **Blockers:** nenhum (ou lista)

---
Para retomar responda **"retomar"**, ou rode **/ctx-resume** para ver a lista novamente.
```

> Campos obrigatórios: `🔖 header`, `↩ último`, `→ próximo`, `📁 files`, `🏷 tags`, `📋 Resumo`.
> Campos condicionais (exibir se presentes): `✅ Ações concluídas`, `🧠 Decisões`, `🚧 Blockers`.

**Passo 1c — Após a escolha, buscar o checkpoint específico:**

```javascript
ctx_search({
  queries: ["task lastStep nextStep files summary"],
  source: "checkpoint::<task-slug-escolhido>",
  limit: 3
})
```

---

### Cenário 2 — `task-slug` ou `short-id` informado (com argumento)

**Passo 2a — Resolver por `task-slug` exato ou `short-id` (v1 e v2):**

```javascript
// Se argumento for <task-slug>, filtra source "checkpoint::<task-slug>";
// se for <short-id> ([a-f0-9]{6,8}), busca em source "checkpoint::" e filtra pelo 4º segmento ::<short-id>.
ctx_search({
  queries: ["task lastStep nextStep files summary"],
  source: "checkpoint::",
  limit: 10
})
```

> **Regra de resolução (`R-069` / `R-027`)**: Se houver **match único** (por `task-slug` em chave v1/v2 ou por `short-id` exato em chave v2), restaure diretamente sem perguntar. Se houver **múltiplos checkpoints candidatos** para o mesmo `slug`/filtro, invoque `ask_questions` em estrita conformidade com `R-027` (`header` ≤ 25 chars, `allowFreeformInput: true`, 2–4 opções ordenadas do mais recente com 1ª opção `(Recomendado)` e `description` no formato `[Consequência prática + Trade-off]`).

---

### Passo final — Resumir e propor

## Saída esperada

```
Contexto recuperado [checkpoint::<task-slug>::<date>]:

- task: ...
- Último passo: ...
- Próximo passo: ...
- Arquivos relevantes: ...
- Decisões/bloqueios: ...

Posso seguir com [ação proposta]?
```

## Regras

- **Sem argumento:** `ask_questions` compacto com opções de retomada direta + `🔍 Detalhar` por checkpoint. Se usuário escolher detalhe → próxima resposta é **somente markdown** (sem tool call). Se retomar direto → Passo 1c.
- **Com argumento (`<task-slug>` ou `<short-id>`):** aceitar transparentemente chaves v1 (3 segmentos `::`) e v2 (4 segmentos `::`); em match único, prosseguir sem perguntar.
- **Múltiplos checkpoints candidatos:** desambiguar obrigatoriamente via `ask_questions` (`R-027`: `header` ≤ 25 chars, `allowFreeformInput: true`, 1ª opção `(Recomendado)` no mais recente e `description` com consequência + trade-off).
- **`ask_questions` é obrigatório** para qualquer seleção interativa neste comando.
- Timeline geral (`sort: "timeline"`) é fallback apenas se `source: "checkpoint::"` retornar vazio.
- Não executar build/teste automaticamente.
- Não usar terminal; somente tools `ctx_*`.

## Retomada Após Crash/Trava SEM Checkpoint Prévio (Fallback Best-Effort)

Quando não há checkpoint salvo via `/ctx-checkpoint` (nem checkpoint automático pré-risco de `agent-memory-policy/SKILL.md` § 3.2) — sessão travou/crashou sem persistência prévia — aplicar reconstrução best-effort.

### Passo F1 — Inspecionar estado do repositório

```bash
git --no-pager status
git --no-pager diff --stat
```

### Passo F2 — Inspecionar arquivos recentemente modificados (via sandbox, nunca via terminal find/ls)

```javascript
const { execSync } = require('child_process');
console.log(execSync('git --no-pager diff --name-only', { encoding: 'utf8' }));
```

### Passo F3 — Reportar reconstrução ao usuário e confirmar antes de prosseguir

```markdown
⚠️ Nenhum checkpoint encontrado — reconstrução best-effort a partir do estado do repositório:

**Arquivos modificados (não commitados):** <lista de git diff --stat>
**Último commit:** <git log -1 --oneline>

Não é possível recuperar decisões/raciocínio de sessões anteriores. Confirme se devo prosseguir a partir deste estado ou se prefere descartar as mudanças pendentes.
```

- Nunca assumir automaticamente o próximo passo — sempre confirmar via `ask_questions` antes de prosseguir.
- Esta é a via de **último recurso**; o checkpoint automático pré-risco (`agent-memory-policy/SKILL.md` § 3.2) existe justamente para evitar cair neste cenário.

---

## Combina Com

- `/ctx-checkpoint` → cria o checkpoint que este retoma
- `/plan` → use após retomar para planejar próximo passo
- `/implement` → use após retomar para continuar implementação

---

## ✅ Checklist Antes de Apresentar

- [ ] Escopo e limites de Não-Escopo (`R-056` / `R-059` / `R-060`) integralmente respeitados.
- [ ] Entradas e contexto (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos) validados.
- [ ] Todas as etapas operacionais do fluxo concluídas sem desvios ou inferências não autorizadas.
- [ ] Saída formatada com evidências rastreáveis e pronta para revisão do usuário.

---

## 📊 Formato de Saída

Apresente o resultado consolidado da execução de `/ctx-resume` conforme a estrutura operacional definida neste prompt:
- **Comando Executado**: `/ctx-resume`
- **Escopo Processado**: `${file}` / `${workspaceFolder}`
- **Status e Evidências**: Resumo objetivo das verificações/ações realizadas e próximo passo recomendado.

> **Contrato de UX `ask_questions` (R-027 / CA-03..CA-05)**: 1–4 perguntas/chamada, `header` ≤ 25 chars, `allowFreeformInput: true`, 2–4 opções reais e mutuamente exclusivas (Anti-Strawman), `description` obrigatório (`[Consequência prática / O que faz] + [Trade-off principal ou quando escolher]`) e 1ª opção `(Recomendado)` quando houver melhor prática técnica (exceção: decisão puramente de negócio/produto).

## ⚙️ Protocolo de Execução Obrigatório

<execution_protocol>

**Protocolo Plan-Then-Batch (R-059):**

**Limiar >= 2 — ENUMERAR & Consolidar (`>= 2` alvos):** ENUMERE todos os arquivos/comandos antes de agir (mesmo em prompts curtos). Se a tarefa envolver 2 (dois) ou mais arquivos ou comandos, é TERMINANTEMENTE PROIBIDO disparar chamadas unitárias de `ctx_execute` por alvo no chat. Use compulsoriamente `ctx_batch(commands, queries)` OU script iterativo consolidado em `ctx_execute`. No `ctx_execute`, use obrigatoriamente `language: "javascript"` (`fs`/`path` nativos do Node.js) para I/O, inspeção e mutação de arquivos (proibido `language: "python"` ou `python -c` para I/O, evitando bloqueio do `python.exe` pelo Windows Defender/AMSI); em `ctx_batch`, use apenas comandos shell leves com escopo restrito (proibido `python -c` inline ou varreduras recursivas irrestritas). Em caso de timeout (`ETIMEDOUT`/`timed out`/`taskkill`), aplica-se **Circuit Breaker Fail-Fast**: tolerância zero para repetir a mesma chamada/runtime — máximo de **1 retry** exigindo troca obrigatória de estratégia (migrar para `language: "javascript"` puro com `fs` ou reduzir o lote); no 2º timeout, aborte novos spawns e reporte em formato Compact Error Reporting (R-020).

**Orçamento de Turnos & Warm Start (R-060):** Teto de **5 tool turns** por ciclo (1: Batch Gather / Warm Start silencioso; 2: Execução em lote; 3: Validação). Ao atingir o Turno 4 sem conclusão, acione o Circuit Breaker, salve evidências no `ctx_index` e finalize ou use `ask_questions` (`R-027`: 1–4 perguntas, `header` ≤ 25 chars, `allowFreeformInput: true`, 2–4 opções reais, `description` com `[Consequência prática + Trade-off]` e 1ª opção `(Recomendado)`).

**Recibo Estruturado de Etapa (R-068):** Encerre entregas de pipeline com bloco YAML `receipt` + `step_delta` conforme `.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml` (`mode: readonly_analysis` para Score 0; máx. 10 itens inline; excedente em `ctx_index` `wf:<trace>:delta:step-<n>`).

</execution_protocol>
