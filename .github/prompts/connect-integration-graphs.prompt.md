---
name: connect-integration-graphs
description: Reconcilia e consulta evidências de integrações entre projetos registrados.
agent: 'agent'
router_bypass: slash_workflow
model: "Claude Sonnet 5.5"
tools: ['read_file', 'ask_questions', 'context-mode/ctx_execute', 'context-mode/ctx_batch', 'context-mode/ctx_search', 'context-mode/ctx_index', 'context-mode/ctx_resume']
argument-hint: '[id-do-projeto]'
---

# /connect-integration-graphs

## 🎯 Invocação e Variáveis Nativas

Execute na raiz `${workspaceFolder}`. `${file}` e `${selection}` fornecem contexto opcional e não concedem acesso a caminhos.

## 🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO

Execute o fluxo diretamente conforme `router_bypass: slash_workflow`. A triagem inicial dispensa invocar `@agent-router`. A aprovação delimita o escopo de qualquer instalação ou escrita externa.

## 📋 Fluxo de Execução Passo a Passo

1. Execute via context-mode `node tools/bootstrap/cli.js connect --allow-root <raiz-autorizada>`, repetindo a opção para cada raiz autorizada relevante.
2. Consulte `node tools/bootstrap/cli.js query --allow-root <raiz-autorizada>`. Use `--project <id>` para filtrar. Mostre evidências, revisão e estado de aprovação. Encaminhe as ambiguidades para decisão humana.
3. Se o usuário pedir aprovação de uma relação confirmada, execute `connect --approve-integration <id-da-relação>` com as mesmas raízes. Apresente a relação exata e, após aprovação explícita, repita com `--confirmed`.
4. Use o catálogo para integrações de runtime. Alterações de regras arquiteturais em boundaries seguem o fluxo próprio de governança.

O [guia do bootstrap](../../docs/agent-context/ecosystem-bootstrap.md) descreve as consultas.

## ✅ Checklist Antes de Apresentar

- Confira a identidade dos projetos, as permissões e o status recebido da CLI.

## 📊 Formato de Saída

Informe o estado operacional, o que foi reconciliado e as ações pendentes.

Ao usar Context Mode, consulte `.github/skills/context-mode/SKILL.md` antes do primeiro lote e aplique R-059/R-060 somente com as ferramentas declaradas. Quando a escrita estiver autorizada, siga a validação agrupada de `.github/skills/efficient-batch-code-modification/SKILL.md` dentro de `allowed_files`.

Se o despacho incluir molde de recibo, consulte `.github/skills/agent-contracts/SKILL.md` para preencher o R-068.
