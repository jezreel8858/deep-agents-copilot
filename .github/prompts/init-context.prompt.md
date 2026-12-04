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

Ao usar Context Mode, consulte `.github/skills/context-mode/SKILL.md` antes do primeiro lote e aplique R-059/R-060 somente com as ferramentas declaradas. Quando a escrita estiver autorizada, siga a validação agrupada de `.github/skills/efficient-batch-code-modification/SKILL.md` dentro de `allowed_files`.

Se o despacho incluir molde de recibo, consulte `.github/skills/agent-contracts/SKILL.md` para preencher o R-068.
