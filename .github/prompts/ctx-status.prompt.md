---
name: ctx-status
description: Exibe estatísticas de consumo do Context Mode (`ctx_stats`) e lista checkpoints ativos (`checkpoint::*`, v1 e v2).
agent: 'agent'
router_bypass: utility
model: "Gemini 4 Hydrogen"
tools: ['context-mode/ctx_stats', 'context-mode/ctx_search']
argument-hint: ''
---

## 🎯 Invocação e Variáveis Nativas

Invocação via comando slash `/ctx-status` (sem argumentos obrigatórios), com suporte às variáveis nativas do VS Code Copilot:
- `${file}`: Arquivo ativo atualmente aberto e em foco no editor.
- `${selection}`: Trecho de código ou texto selecionado no editor no momento da chamada.
- `${workspaceFolder}`: Diretório raiz do workspace ativo na sessão.

---

## 🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO

- ❌ **NÃO** invocar `@agent-router` nem delegar via `run_subagent` — este prompt utilitário possui `router_bypass: utility` (exceção canônica a R-037/R-063) e DEVE ser executado diretamente pelo Orquestrador Raiz.
- ❌ **NÃO** modificar o banco de dados do FTS5 ou resetar telemetria.
- ❌ **NÃO** poluir o chat com dumps excessivos além do resumo formatado.
- ✅ O uso de `context-mode` (`ctx_batch`, `ctx_execute`, `ctx_search`) é **100% OBRIGATÓRIO** quando disponível; ferramentas nativas são **fallback exclusivo** de indisponibilidade (`R-056`).
- ✅ **APENAS** coletar e exibir estatísticas consolidadas de consumo e a listagem de checkpoints ativos (`checkpoint::*`), dispensando `/ctx-list` (`R-069`).
- ✅ **SEMPRE** apresentar resumo de bytes, chamadas, savings ratio e checkpoints ativos (v1/v2).

---

## 📋 Fluxo de Execução Passo a Passo

1. **Coleta de Contexto**: Avaliar os insumos fornecidos (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos do comando `/ctx-status`).
2. **Execução Governada**: Seguir rigorosamente as etapas operacionais detalhadas nas seções abaixo respeitando os limites de escopo e precedência do `context-mode` (`R-056`/`R-059`).
3. **Validação e Apresentação**: Verificar o checklist de conformidade antes de apresentar a saída consolidada.

---

## Sintaxe

```
/ctx-status
```

## Execução obrigatória

### Passo 0 — Coleta direta
`/ctx-status` já usa `ctx_stats` como primeira ação; não precisa pré-checagem adicional.

### Passo 1 — Obter Snapshot de Consumo
1. Execute `ctx_stats` sem argumentos.
2. Exiba a saída completa do `ctx_stats`.
3. Em seguida, adicione um resumo curto com os principais indicadores (bytes, chamadas, tokens estimados, savings ratio).
4. Se houver anomalia ou aproximação de ~20 turnos de ferramentas (`R-069`), recomende ação objetiva (ex.: `/ctx-checkpoint` + rotação com `/ctx-resume`, `queries` em lote, indexar por `path`).

### Passo 2 — Listar Checkpoints Ativos (`checkpoint::*` — v1 e v2)
1. Execute `ctx_search({ queries: ["task date status summary"], source: "checkpoint::" })` para consultar checkpoints ativos na sessão/worktree.
2. Parseie chaves **v2** (`checkpoint::<slug>::<YYYY-MM-DD-HHmm>::<short-id>`, 4 segmentos) e **v1** legadas (`checkpoint::<slug>::<YYYY-MM-DD-HHmm>`, 3 segmentos → exibir `v1-legacy` na coluna `short-id`).
3. Apresente tabela enxuta contendo `slug`, `timestamp`, `short-id` (ou `v1-legacy`) e `status` resumido (ou informe `"Nenhum checkpoint ativo encontrado"` se vazio), eliminando a necessidade de um comando separado `/ctx-list`.

## Exemplo de execução

```javascript
ctx_stats()
ctx_search({ queries: ["task date status summary"], source: "checkpoint::" })
```

## Resposta esperada

- Saída completa do `ctx_stats`.
- Total de bytes no contexto, ferramentas com maior consumo e `context savings ratio`.
- Tabela resumida de checkpoints ativos (`slug` | `timestamp` | `short-id` / `v1-legacy` | `status`).
- Recomendação curta quando o consumo ou contagem de turnos estiver alto (`R-069`).

## Regras

- Não usar terminal para esse diagnóstico; use apenas `ctx_stats` e `ctx_search`.
- Não executar testes/build junto com `/ctx-status`.
- Se `ctx_stats` falhar, reportar erro no formato compacto (Causa / Local / Ação).
- Não resumir sem apresentar o output completo primeiro.

## Combina Com

- `/ctx-doctor` → diagnostique conectividade se `ctx_stats` falhar
- `/ctx-checkpoint` → grave um checkpoint antes de compactar quando consumo estiver alto
- `/ctx-insight` → abra o dashboard para análise mais profunda

---

## ✅ Checklist Antes de Apresentar

- [ ] Escopo e limites de Não-Escopo (`R-056` / `R-059` / `R-060`) integralmente respeitados.
- [ ] Entradas e contexto (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos) validados.
- [ ] Todas as etapas operacionais do fluxo concluídas sem desvios ou inferências não autorizadas.
- [ ] Saída formatada com evidências rastreáveis e pronta para revisão do usuário.

---

## 📊 Formato de Saída

Apresente o resultado consolidado da execução de `/ctx-status` conforme a estrutura operacional definida neste prompt:
- **Comando Executado**: `/ctx-status`
- **Escopo Processado**: `${file}` / `${workspaceFolder}`
- **Status e Evidências**: Resumo objetivo das verificações/ações realizadas e próximo passo recomendado.

## ⚙️ Protocolo de Execução Obrigatório

<execution_protocol>

**Protocolo Plan-Then-Batch (R-059):**

**Limiar >= 2 — ENUMERAR & Consolidar (`>= 2` alvos):** ENUMERE todos os arquivos/comandos antes de agir (mesmo em prompts curtos). Se a tarefa envolver 2 (dois) ou mais arquivos ou comandos, é TERMINANTEMENTE PROIBIDO disparar chamadas unitárias de `ctx_execute` por alvo no chat. Use compulsoriamente `ctx_batch(commands, queries)` OU script iterativo consolidado em `ctx_execute`. No `ctx_execute`, use obrigatoriamente `language: "javascript"` (`fs`/`path` nativos do Node.js) para I/O, inspeção e mutação de arquivos (proibido `language: "python"` ou `python -c` para I/O, evitando bloqueio do `python.exe` pelo Windows Defender/AMSI); em `ctx_batch`, use apenas comandos shell leves com escopo restrito (proibido `python -c` inline ou varreduras recursivas irrestritas). Em caso de timeout (`ETIMEDOUT`/`timed out`/`taskkill`), aplica-se **Circuit Breaker Fail-Fast**: tolerância zero para repetir a mesma chamada/runtime — máximo de **1 retry** exigindo troca obrigatória de estratégia (migrar para `language: "javascript"` puro com `fs` ou reduzir o lote); no 2º timeout, aborte novos spawns e reporte em formato Compact Error Reporting (R-020).

**Orçamento de Turnos & Warm Start (R-060):** Teto de **5 tool turns** por ciclo (1: Batch Gather / Warm Start silencioso; 2: Execução em lote; 3: Validação). Ao atingir o Turno 4 sem conclusão, acione o Circuit Breaker, salve evidências no `ctx_index` e finalize ou use `ask_questions` (`R-027`: 1–4 perguntas, `header` ≤ 25 chars, `allowFreeformInput: true`, 2–4 opções reais, `description` com `[Consequência prática + Trade-off]` e 1ª opção `(Recomendado)`).

**Recibo Estruturado de Etapa (R-068):** Encerre entregas de pipeline com bloco YAML `receipt` + `step_delta` conforme `.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml` (`mode: readonly_analysis` para Score 0; máx. 10 itens inline; excedente em `ctx_index` `wf:<trace>:delta:step-<n>`).

</execution_protocol>
