---
name: init-context
description: Inicializa a governança e reconcilia o ecossistema local.
agent: 'agent'
router_bypass: slash_workflow
model: "Gemini 4 Hydrogen"
tools: ['read_file', 'ask_questions', 'context-mode/ctx_execute', 'context-mode/ctx_batch', 'context-mode/ctx_search', 'context-mode/ctx_index', 'context-mode/ctx_resume']
argument-hint: '[status|dry-run|full|repair]'
---

# /init-context

## 🎯 Invocação e Variáveis Nativas

Execute na raiz `${workspaceFolder}`. `${file}` e `${selection}` fornecem contexto opcional e não concedem acesso a caminhos.

## 🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO

Execute o fluxo diretamente conforme `router_bypass: slash_workflow`. A triagem inicial dispensa invocar `@agent-router`. A aprovação delimita o escopo de qualquer instalação ou escrita externa.

## 📋 Fluxo de Execução Passo a Passo

1. Leia `CLAUDE.md` e `.github/copilot-instructions.md` via context-mode. Aplique as regras da sessão.
2. Na raiz da governança, execute via context-mode `node tools/bootstrap/cli.js`. Acrescente o modo solicitado e, quando conhecidos, `--client idea|vscode|cline` e `--allow-root <caminho>` para cada raiz autorizada.
3. Use o resultado JSON para informar status, bloqueios e a próxima ação exigida. Quando um fluxo depende de Receipt, Context Mode ou CodeGraph, obtenha uma resposta real da ferramenta no cliente ativo antes de declarar a capacidade disponível.
4. Quando uma operação exigir instalação, escrita externa ou permissão extra, apresente o escopo e obtenha aprovação antes da ação. Falhas de serviços opcionais afetam apenas os fluxos que dependem deles.

O [guia do bootstrap](../../docs/agent-context/ecosystem-bootstrap.md) descreve permissões, comandos e estados.

## ✅ Checklist Antes de Apresentar

- Confira a identidade dos projetos, as permissões e o status recebido da CLI.

## 📊 Formato de Saída

Informe o estado operacional, o que foi reconciliado e as ações pendentes.

## ⚙️ Protocolo de Execução Obrigatório

<execution_protocol>

**Protocolo Plan-Then-Batch (R-059):**

**Limiar >= 2 — ENUMERAR & Consolidar (`>= 2` alvos):** ENUMERE todos os arquivos/comandos antes de agir (mesmo em prompts curtos). Se a tarefa envolver 2 (dois) ou mais arquivos ou comandos, é TERMINANTEMENTE PROIBIDO disparar chamadas unitárias de `ctx_execute` por alvo no chat. Use compulsoriamente `ctx_batch(commands, queries)` OU script iterativo consolidado em `ctx_execute`. No `ctx_execute`, use obrigatoriamente `language: "javascript"` (`fs`/`path` nativos do Node.js) para I/O, inspeção e mutação de arquivos (proibido `language: "python"` ou `python -c` para I/O, evitando bloqueio do `python.exe` pelo Windows Defender/AMSI); em `ctx_batch`, use apenas comandos shell leves com escopo restrito (proibido `python -c` inline ou varreduras recursivas irrestritas). Em caso de timeout (`ETIMEDOUT`/`timed out`/`taskkill`), aplica-se **Circuit Breaker Fail-Fast**: tolerância zero para repetir a mesma chamada/runtime — máximo de **1 retry** exigindo troca obrigatória de estratégia (migrar para `language: "javascript"` puro com `fs` ou reduzir o lote); no 2º timeout, aborte novos spawns e reporte em formato Compact Error Reporting (R-020).

**Orçamento de Turnos & Warm Start (R-060):** Teto de **5 tool turns** por ciclo (1: Batch Gather / Warm Start silencioso; 2: Execução em lote; 3: Validação). Ao atingir o Turno 4 sem conclusão, acione o Circuit Breaker, salve evidências no `ctx_index` e finalize ou use `ask_questions` (`R-027`: 1–4 perguntas, `header` ≤ 25 chars, `allowFreeformInput: true`, 2–4 opções reais, `description` com `[Consequência prática + Trade-off]` e 1ª opção `(Recomendado)`).

**Recibo de Etapa (R-068):** Se o `task` trouxer o molde `receipt`, encerre com **um único** bloco ```yaml preenchido a partir dele (schema `.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml`): identidade do despacho inalterada, `status: done | failed | blocked` e `notes_for_next_step` iniciando com o `profile_note`, sem recalcular o perfil (`invariantes-e-protocolos.md` § 4.4); fatos de risco verificados diferentes dos despachados vão na linha seguinte como `Evidência verificada: <JSON de risk_evidence>`. Em etapa com escrita, preencha `files_modified`/`files_created` e `plan_conformance` contra `allowed_files` do `plan_ref`. Sem molde, a entrega está fora de pipeline: não emita recibo.

**Pós-Mutação (R-051 / R-064):** Execute mutações em lote atômico e rode `get_errors` agrupado uma única vez ao final; com `plan_ref` ativo, não altere arquivos fora de `allowed_files`.

</execution_protocol>
