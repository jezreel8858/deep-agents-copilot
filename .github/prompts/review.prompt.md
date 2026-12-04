---
name: review
description:
  Aciona o agent @code-review para revisar diff/PR/arquivo por qualidade,
  segurança, convenções, impacto e testes. Gera relatório por severidade.
  NÃO executa alterações.
agent: 'agent'
router_bypass: slash_workflow
model: "Gemini 4 Hydrogen"
tools: ['read_file', 'grep_search', 'file_search', 'run_in_terminal', 'run_subagent', 'context-mode/ctx_execute', 'context-mode/ctx_batch', 'context-mode/ctx_search', 'context-mode/ctx_index', 'context-mode/ctx_resume']
argument-hint: '[caminho-do-arquivo | diff]'
---

# `/review`

Atalho manual on-demand para o agent [`@code-review`](../agents/code-review.agent.md) — revisão de código orientada por qualidade, convenções e impacto técnico.

> **Propósito**: Analisar código (diff, PR ou arquivo) contra as convenções do projeto e identificar bugs, riscos, melhorias e gaps de teste, classificados por severidade.
> **Arquivo Ativo**: `${file}`
> **Workspace**: `${workspaceFolder}`
>
> **NÃO executa alterações** — apenas analisa e reporta (agent `@code-review` é read-only).
>
> A lógica completa (taxonomia de severidade, dimensões de análise, critérios de bloqueio, anti-padrões) vive em `code-review.agent.md` + `code-review-patterns/SKILL.md` — este prompt apenas dispara o fluxo manualmente, sem duplicar a regra (R-003).

---

## 🎯 Invocação e Variáveis Nativas

Invocação via comando slash `/review` (argumento: `[caminho-do-arquivo | diff]`), com suporte às variáveis nativas do VS Code Copilot:
- `${file}`: Arquivo ativo atualmente aberto e em foco no editor.
- `${selection}`: Trecho de código ou texto selecionado no editor no momento da chamada.
- `${workspaceFolder}`: Diretório raiz do workspace ativo na sessão.

---

## 🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO

- ❌ **NÃO** invocar `@agent-router` na triagem inicial — este Slash Prompt possui `router_bypass: slash_workflow` (exceção canônica a R-037/R-063) e seu fluxo já está definido abaixo; o Orquestrador Raiz DEVE executar diretamente as instruções deste `.prompt.md` (ou despachar diretamente para o subagente previsto neste próprio prompt).
- ✅ **APENAS** analisar código e emitir relatório de revisão estruturado por severidade (Bloqueador/Alto/Sugestão).
- ✅ **SEMPRE** classificar os achados nas 6 dimensões canônicas (correção, segurança, convenções, impacto, testes, performance).
- ❌ **NÃO** modificar ou corrigir arquivos de código diretamente (perfil read-only).
- ❌ **NÃO** emitir sugestões fora do diff ou de escopo não afetado.

---

---

---

## 📋 Fluxo de Execução Passo a Passo

1. **Coleta de Contexto**: Avaliar os insumos fornecidos (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos do comando `/review`).
2. **Execução Governada**: Seguir rigorosamente as etapas operacionais detalhadas nas seções abaixo respeitando os limites de escopo e precedência do `context-mode` (`R-056`/`R-059`).
3. **Validação e Apresentação**: Verificar o checklist de conformidade antes de apresentar a saída consolidada.

---

## 🎯 Uso

```bash
/review                          → revisa mudanças não commitadas (git --no-pager diff HEAD)
/review <arquivo>                → revisa arquivo específico
/review <arquivo> <outro>        → revisa múltiplos arquivos
```

---

## 📋 Fluxo

### PASSO 1 — Coletar mudanças

```bash
# Diff não commitado (padrão)
git --no-pager diff HEAD

# Ou ler arquivo(s) alvo diretamente
```

### PASSO 2 — Delegar ao agent `@code-review`

Aplicar a Decision Tree e o formato de saída definidos em [`code-review.agent.md`](../agents/code-review.agent.md), usando [`code-review-patterns/SKILL.md`](../skills/code-review-patterns/SKILL.md) como base de severidade/dimensões e `.github/instructions/README.md` para identificar o adapter de stack aplicável.

### PASSO 3 — Apresentar o relatório

O relatório e o veredito final (`APROVADO | APROVADO COM RESSALVAS | BLOQUEADO`) seguem exatamente o "Formato de Saída" do agent `@code-review` — ver arquivo referenciado.

---

## 🔀 Roteamento Automático (herdado do agent)

| Achado | Ação |
|--------|------|
| Bug crítico encontrado | Reportar no relatório + handoff `@debugger` (modo `triage`) |
| Impacto em dependências | Reportar + handoff `@arch-advisor` (modo `solution`) |
| Falta de testes | Reportar + handoff `@arch-advisor` (modo `test_strategy`) |
| Dívida técnica estrutural | Reportar + handoff `@arch-advisor` (modo `refactoring_planning`) |
| Apenas convenção/estilo | Incluir no relatório, sem escalação |

---

## 🚨 Regras de Autonomia

- ❌ **NUNCA** alterar o código sendo revisado
- ❌ **NUNCA** criar commits ou arquivos derivados da revisão
- O uso de `context-mode` (`ctx_batch`, `ctx_execute`, `ctx_search`) é 100% OBRIGATÓRIO para inspecionar arquivos e diffs sob Single-Turn MCP Batching (R-008, R-046, R-056, Smell 2.26). É terminantemente proibido o uso de `read_file` ou comandos de varredura no terminal quando o context-mode estiver ativo.
- ✅ **APENAS** analisar e reportar achados (delegado ao agent `@code-review`)
- ✅ Se achado exige ação complexa → sugerir o agent correto via handoff

---

## 🔄 Combina Com

- [`@code-review`](../agents/code-review.agent.md) → agent que concentra a lógica completa deste prompt.
- `@agent-router` → roteamento em linguagem natural ("revisa esse código") sem precisar digitar `/review`.

---

*v2.0 — review prompt — 2026-08-29 (consolidado como alias do agent @code-review, remove duplicação de lógica — R-003)*

---

## ✅ Checklist Antes de Apresentar

- [ ] Escopo e limites de Não-Escopo (`R-056` / `R-059` / `R-060`) integralmente respeitados.
- [ ] Entradas e contexto (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos) validados.
- [ ] Todas as etapas operacionais do fluxo concluídas sem desvios ou inferências não autorizadas.
- [ ] Saída formatada com evidências rastreáveis e pronta para revisão do usuário.

---

## 📊 Formato de Saída

Apresente o resultado consolidado da execução de `/review` conforme a estrutura operacional definida neste prompt:
- **Comando Executado**: `/review`
- **Escopo Processado**: `${file}` / `${workspaceFolder}`
- **Status e Evidências**: Resumo objetivo das verificações/ações realizadas e próximo passo recomendado.

Ao usar Context Mode, consulte `.github/skills/context-mode/SKILL.md` antes do primeiro lote e aplique R-059/R-060 somente com as ferramentas declaradas. Use `ctx_execute` apenas para leitura e agregação em memória no escopo analítico.

Se o despacho incluir molde de recibo, consulte `.github/skills/agent-contracts/SKILL.md` para preencher o R-068. Em despacho real, registre uma única `telemetry_entry` `[HANDOFF]` com `session_id` e `sequence_index` observados, conforme `.github/skills/handoff-governance/SKILL.md`. Em retomada, recupere contexto apenas conforme o papel.
