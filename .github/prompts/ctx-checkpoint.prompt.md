---
name: ctx-checkpoint
description: Grava snapshot de sessão no Context Mode via `ctx_index` (persistência cross-session) para retomada com `/ctx-resume`.
agent: 'agent'
router_bypass: utility
model: "Gemini 4 Hydrogen"
tools: ['context-mode/ctx_index']
argument-hint: ''
---

# `/ctx-checkpoint`

Persiste o estado da sessão atual antes de pausar, trocar de tarefa ou fechar sessão.

> **Propósito**: Gravar snapshot de sessão no Context Mode via `ctx_index` para persistência e recuperação cross-session.
> **Workspace**: `${workspaceFolder}`

---

## 🎯 Invocação e Variáveis Nativas

Invocação via comando slash `/ctx-checkpoint` (sem argumentos obrigatórios), com suporte às variáveis nativas do VS Code Copilot:
- `${file}`: Arquivo ativo atualmente aberto e em foco no editor.
- `${selection}`: Trecho de código ou texto selecionado no editor no momento da chamada.
- `${workspaceFolder}`: Diretório raiz do workspace ativo na sessão.

---

## 🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO

- ✅ O uso de `context-mode` (`ctx_batch`, `ctx_execute`, `ctx_search`) é **100% OBRIGATÓRIO** quando disponível; ferramentas nativas são **fallback exclusivo** de indisponibilidade (`R-056`).
- ✅ **APENAS** persistir o snapshot condensado da sessão atual no FTS5 ContentStore via `ctx_index`.
- ✅ **SEMPRE** analisar a conversa e extrair os campos estruturados (`lastStep`, `nextStep`, `completedActions`, `decisions`).
- ❌ **NÃO** invocar `@agent-router` nem delegar via `run_subagent` — este prompt utilitário possui `router_bypass: utility` (exceção canônica a R-037/R-063) e DEVE ser executado diretamente pelo Orquestrador Raiz.
- ❌ **NÃO** gravar conteúdo bruto não filtrado no FTS5.
- ❌ **NÃO** modificar arquivos de código durante o checkpoint.

---

---

## 📋 Fluxo de Execução Passo a Passo

1. **Coleta de Contexto**: Avaliar os insumos fornecidos (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos do comando `/ctx-checkpoint`).
2. **Execução Governada**: Seguir rigorosamente as etapas operacionais detalhadas nas seções abaixo respeitando os limites de escopo e precedência do `context-mode` (`R-056`/`R-059`).
3. **Validação e Apresentação**: Verificar o checklist de conformidade antes de apresentar a saída consolidada.

---

## Quando usar

- Ao aproximar ~20 turnos de ferramentas na sessão ativa (`R-069` / `R-059`-`R-060`), rotacionando proativamente para um novo chat com `/ctx-resume`.
- Antes de fechar o chat atual e querer continuar em um novo com `/ctx-resume`.
- Antes de uma pausa longa (risco de compactação automática).
- Após concluir uma fase importante de trabalho.

## Por que `ctx_index` e não `ctx_execute echo`?

`ctx_execute echo` só grava no sandbox da sessão corrente — não persiste de forma confiável no FTS5 entre sessões.
`ctx_index` grava explicitamente no FTS5 ContentStore e é recuperável via `ctx_search` em qualquer sessão futura.

## Execução obrigatória

### Passo 0 — Pré-checagem de sessão (Opcional)
Se quiser confirmar telemetria, execute `ctx_stats` antes do checkpoint.
Se qualquer chamada `ctx_*` retornar `Not connected`, aplique R-022: 1 tentativa de recuperação com `/ctx-start` e retome.

### Passo 1 — Análise comprimida da sessão (obrigatório antes de indexar)

Antes de chamar `ctx_index`, analise a conversa atual e extraia os campos abaixo.
**Para chats longos (> 20 turnos):** priorize as últimas 5 trocas + decisões explícitas; descarte steps de exploração superados por versões posteriores.

| Campo | Limite | Critério de extração |
|---|---|---|
| `lastStep` | 1 linha · ≤ 100 chars | Ação mais recente concluída |
| `nextStep` | 1 linha · ≤ 100 chars | Próxima ação imediata |
| `completedActions` | máx 3 items · ≤ 80 chars cada | Ações significativas da sessão (não triviais) |
| `decisions` | máx 2 items · ≤ 80 chars cada | Decisões técnicas/arquiteturais tomadas |
| `blockers` | máx 2 items · ≤ 80 chars cada | Impedimentos ativos não resolvidos (ou `na`) |
| `summary` | 1 linha · ≤ 120 chars | Essência da sessão — o que foi feito e por quê |

> **Budget total do content:** ≤ 600 chars. Se estourar, comprima `completedActions` primeiro, depois `decisions`. Nunca omita `lastStep`, `nextStep` e `summary`.

### Passo 1.5 — Redação Obrigatória Pré-Indexação (`R-069` / `OWASP ASI06` / `R-043`-`R-044`)

Antes de invocar `ctx_index`, sanitize todos os campos extraídos aplicando substituição estrita:
- **Segredos e credenciais** (tokens, chaves de API, `Bearer`, senhas, connection strings) → `[REDACTED_SECRET]`
- **PII** (e-mails, documentos pessoais, telefones identificáveis) → `[REDACTED_PII]`
- **Caminhos locais e bindings privados** (caminhos absolutos de estação Windows/POSIX e referências a `.github/instructions/local/**`) → `<REPO_ROOT>` ou `[PROJETO-ALVO]`

### Passo 2 — Gravar checkpoint v2 no FTS5 via `ctx_index`

O `source` deve seguir o formato **v2** `checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>`, onde `<short-id>` é um sufixo hexadecimal curto `[a-f0-9]{6,8}` (gerado em Node.js, sem invocar `python.exe`), mantendo retrocompatibilidade de leitura no `/ctx-resume` e `/ctx-status` com registros legados **v1** (`checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>`):

```javascript
ctx_index({
  source: "checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>",
  content: `# CHECKPOINT

**task:** <task-slug>
**date:** <YYYY-MM-DD HH:mm>
**phase:** <fase-ou-na>
**status:** <status>
**tags:** <módulo>, <tecnologia>, <tipo-de-tarefa>, <status-keyword>
**lastStep:** <ação mais recente — 1 linha ≤100 chars>
**nextStep:** <próxima ação — 1 linha ≤100 chars>
**files:** <files-csv-ou-na>
**summary:** <resumo 1 linha ≤120 chars>

## Contexto Comprimido
**completedActions:**
- <ação 1 ≤80 chars>
- <ação 2 ≤80 chars>
- <ação 3 ≤80 chars>

**decisions:**
- <decisão 1 ≤80 chars>
- <decisão 2 ≤80 chars>

**blockers:**
- <bloqueio ≤80 chars>  (ou na)
`
})
```

> **Unicidade v2 e Compatibilidade v1:** `checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>` evita colisão mesmo quando múltiplos chats salvam checkpoints no mesmo minuto; leitores permanecem retrocompatíveis com chaves v1 (`checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>`).
>
> **Tags — critérios:** termos que um agente provavelmente usaria em buscas futuras. Exemplos:
> - Módulo/domínio: `governanca`, `agents`, `skills`, `integracao`
> - Tecnologia: `backend`, `frontend`, `api`, `database`, `queue`
> - Tipo de tarefa: `migration`, `endpoint`, `test`, `refactor`, `docs`
> - Status keyword: `in-progress`, `phase-done`, `blocked`, `waiting-review`

### Passo 3 — Confirmar

Responda ao usuário confirmando o checkpoint com o `source` completo gerado e instrua como retomar:

```
✅ Checkpoint gravado: checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>

Para retomar:
- Por slug:      /ctx-resume "<task-slug>"
- Por short-id:  /ctx-resume "<short-id>"  (em mesmo ou novo chat)
```

## Regras

- **Passos 1 e 1.5 são obrigatórios** — nunca indexar sem comprimir a sessão e aplicar redação (`[REDACTED_SECRET]`, `[REDACTED_PII]`, `<REPO_ROOT>` / `[PROJETO-ALVO]`).
- `source` deve usar o formato v2 `checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>` (`<short-id>` hex `[a-f0-9]{6,8}` sem `python.exe`), preservando compatibilidade documental com v1 `checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>`.
- Budget total do content: ≤ 600 chars — comprimir `completedActions` primeiro se necessário.
- O uso de `ctx_index(content: ...)` é permitido aqui apenas para payload curto e estruturado (checkpoint compacto).
- Não usar `ctx_execute echo` — não persiste cross-session.
- Não usar terminal; somente tools `ctx_*`.
- Não rodar testes/build junto do checkpoint.
- Se faltar parâmetro, preencher com `na` e seguir.

## Combina Com

- `/ctx-resume` → retoma o checkpoint gravado aqui
- `/ctx-status` → verifica consumo de contexto antes de criar checkpoint
- `/implement` → use checkpoint ao finalizar cada fase

---

## ✅ Checklist Antes de Apresentar

- [ ] Escopo e limites de Não-Escopo (`R-056` / `R-059` / `R-060`) integralmente respeitados.
- [ ] Entradas e contexto (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos) validados.
- [ ] Todas as etapas operacionais do fluxo concluídas sem desvios ou inferências não autorizadas.
- [ ] Saída formatada com evidências rastreáveis e pronta para revisão do usuário.

---

## 📊 Formato de Saída

Apresente o resultado consolidado da execução de `/ctx-checkpoint` conforme a estrutura operacional definida neste prompt:
- **Comando Executado**: `/ctx-checkpoint`
- **Escopo Processado**: `${file}` / `${workspaceFolder}`
- **Status e Evidências**: Resumo objetivo das verificações/ações realizadas e próximo passo recomendado.

## ⚙️ Protocolo de Execução Obrigatório

<execution_protocol>

**Protocolo Plan-Then-Batch (R-059):**

**Limiar >= 2 — ENUMERAR & Consolidar (`>= 2` alvos):** ENUMERE todos os arquivos/comandos antes de agir (mesmo em prompts curtos). Se a tarefa envolver 2 (dois) ou mais arquivos ou comandos, é TERMINANTEMENTE PROIBIDO disparar chamadas unitárias de `ctx_execute` por alvo no chat. Use compulsoriamente `ctx_batch(commands, queries)` OU script iterativo consolidado em `ctx_execute`. No `ctx_execute`, use obrigatoriamente `language: "javascript"` (`fs`/`path` nativos do Node.js) para I/O, inspeção e mutação de arquivos (proibido `language: "python"` ou `python -c` para I/O, evitando bloqueio do `python.exe` pelo Windows Defender/AMSI); em `ctx_batch`, use apenas comandos shell leves com escopo restrito (proibido `python -c` inline ou varreduras recursivas irrestritas). Em caso de timeout (`ETIMEDOUT`/`timed out`/`taskkill`), aplica-se **Circuit Breaker Fail-Fast**: tolerância zero para repetir a mesma chamada/runtime — máximo de **1 retry** exigindo troca obrigatória de estratégia (migrar para `language: "javascript"` puro com `fs` ou reduzir o lote); no 2º timeout, aborte novos spawns e reporte em formato Compact Error Reporting (R-020).

**Orçamento de Turnos & Warm Start (R-060):** Teto de **5 tool turns** por ciclo (1: Batch Gather / Warm Start silencioso; 2: Execução em lote; 3: Validação). Ao atingir o Turno 4 sem conclusão, acione o Circuit Breaker, salve evidências no `ctx_index` e finalize ou use `ask_questions` (`R-027`: 1–4 perguntas, `header` ≤ 25 chars, `allowFreeformInput: true`, 2–4 opções reais, `description` com `[Consequência prática + Trade-off]` e 1ª opção `(Recomendado)`).

**Recibo Estruturado de Etapa (R-068):** Encerre entregas de pipeline com bloco YAML `receipt` + `step_delta` conforme `.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml` (`mode: readonly_analysis` para Score 0; máx. 10 itens inline; excedente em `ctx_index` `wf:<trace>:delta:step-<n>`).

</execution_protocol>
