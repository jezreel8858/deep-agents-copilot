---
name: del-project-context
description: Propõe e aplica a remoção de um projeto do registro local.
agent: 'agent'
router_bypass: slash_workflow
model: "Gemini 4 Hydrogen"
tools: ['read_file', 'ask_questions', 'context-mode/ctx_execute', 'context-mode/ctx_batch', 'context-mode/ctx_search', 'context-mode/ctx_index', 'context-mode/ctx_resume']
argument-hint: '<id-do-projeto>'
---

# /del-project-context

## 🎯 Invocação e Variáveis Nativas

Execute na raiz `${workspaceFolder}`. `${file}` e `${selection}` fornecem contexto opcional e não concedem acesso a caminhos.

## 🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO

Execute o fluxo diretamente conforme `router_bypass: slash_workflow`. A triagem inicial dispensa invocar `@agent-router`. A aprovação delimita o escopo de qualquer instalação ou escrita externa.

## 📋 Fluxo de Execução Passo a Passo

1. Execute via context-mode `node tools/bootstrap/cli.js remove --id <id> --allow-root <raiz-autorizada>`. Inclua as demais raízes autorizadas para reconciliar os projetos restantes.
2. Apresente `pending_actions` para aprovação humana. Após aprovação, repita a chamada com `--confirmed --approval-token <token>`.
3. Informe o resultado do registro e a invalidação das relações com base no JSON. Uma exclusão de arquivos do projeto ou de adapters personalizados exige escopo e autorização próprios.

O [guia do bootstrap](../../docs/agent-context/ecosystem-bootstrap.md) descreve a recuperação e os artefatos locais.

## ✅ Checklist Antes de Apresentar

- Confira a identidade dos projetos, as permissões e o status recebido da CLI.

## 📊 Formato de Saída

Informe o estado operacional, o que foi reconciliado e as ações pendentes.

Ao usar Context Mode, consulte `.github/skills/context-mode/SKILL.md` antes do primeiro lote e aplique R-059/R-060 somente com as ferramentas declaradas. Quando a escrita estiver autorizada, siga a validação agrupada de `.github/skills/efficient-batch-code-modification/SKILL.md` dentro de `allowed_files`.

Se o despacho incluir molde de recibo, consulte `.github/skills/agent-contracts/SKILL.md` para preencher o R-068.
