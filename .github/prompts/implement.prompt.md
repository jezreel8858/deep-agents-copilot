---
name: implement
description: Executa plano aprovado fase a fase, marcando `- [x]` ao concluir e registrando checkpoints obrigatórios.
agent: 'agent'
router_bypass: slash_workflow
model: "Claude Sonnet 5.5"
tools: ['read_file', 'insert_edit_into_file', 'create_file', 'grep_search', 'file_search', 'get_errors', 'run_in_terminal', 'run_subagent', 'context-mode/ctx_search', 'context-mode/ctx_batch', 'context-mode/ctx_execute', 'context-mode/ctx_index', 'context-mode/ctx_resume']
argument-hint: '[caminho-do-plano | descrição-da-fase]'
---

## 🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO

- ❌ **NÃO** invocar `@agent-router` na triagem inicial — este Slash Prompt possui `router_bypass: slash_workflow` (exceção canônica a R-037/R-063) e seu fluxo já está definido abaixo; o Orquestrador Raiz DEVE executar diretamente as instruções deste `.prompt.md` (ou despachar diretamente para o subagente previsto neste próprio prompt).
- ✅ O uso de `context-mode` (`ctx_batch`, `ctx_execute`, `ctx_search`) é **100% OBRIGATÓRIO** quando disponível; ferramentas nativas são **fallback exclusivo** de indisponibilidade (`R-056`).
- ✅ **APENAS** executar as tarefas estritamente especificadas no plano aprovado.
- ✅ **SEMPRE** aplicar Single-Turn Batching e limiar de 5 arquivos da skill `efficient-batch-code-modification` (R-046).
- ✅ **SEMPRE** validar `get_errors` ao final de cada fase executada.
- ❌ **NÃO** parar para pedir confirmações intermediárias (R-031) exceto por bloqueio absoluto (credencial exposta ou estado irrecuperável).
- ❌ **NÃO** fazer commits autônomos ou alterar arquivos fora do plano aprovado.

---

Você foi encarregado de implementar um plano técnico aprovado. Planos contêm fases com mudanças específicas e critérios de sucesso.

---

## 🎯 Invocação e Variáveis Nativas

Invocação via comando slash `/implement` (argumento: `[caminho-do-plano]`), com suporte às variáveis nativas do VS Code Copilot:
- `${file}`: Arquivo ativo atualmente aberto e em foco no editor.
- `${selection}`: Trecho de código ou texto selecionado no editor.
- `${workspaceFolder}`: Diretório raiz do workspace ativo na sessão.

---

## 📋 Fluxo de Execução Passo a Passo

1. **Coleta de Contexto**: Avaliar os insumos fornecidos (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos do comando `/implement`).
2. **Execução Governada**: Seguir rigorosamente as etapas operacionais detalhadas nas seções abaixo respeitando os limites de escopo e precedência do `context-mode` (`R-056`/`R-059`).
3. **Validação e Apresentação**: Verificar o checklist de conformidade antes de apresentar a saída consolidada.

---

## Início

Dado o plano ou descrição:
- Leia o plano **completamente** (sem `offset/limit`)
- Cheque checkmarks existentes (`- [x]`)
- Retome contexto por `ctx_search(..., sort: "timeline")` e só depois colete o necessário
- Evite leitura integral dos arquivos por padrão; use `ctx_batch`/`ctx_search` para mapear impacto
- Leia trecho literal com `read_file` apenas quando necessário para edição precisa
- Pense como as peças se encaixam antes de agir
- Comece a implementar fase por fase

Sem plano definido: peça o arquivo ou a descrição.

## Filosofia de Implementação

Planos são cuidadosamente desenhados, mas a realidade pode divergir. Seu trabalho é:
- Seguir a intenção do plano **adaptando** ao que encontra
- Implementar cada fase **completamente** antes da próxima
- Verificar que o trabalho faz sentido no contexto mais amplo
- **Atualizar checkboxes** no plano conforme conclui itens

Se algo não bate com o plano exatamente, comunique claramente:

```
Problema na Fase [N]:
Esperado: [o que o plano diz]
Encontrado: [situação atual]
Por que importa: [explicação]

Como proceder?
```

## Verificação por Fase

Após cada fase:
- Execute verificações previstas no plano (automáticas e manuais)
- Corrija problemas antes de seguir
- **Marque `- [x]`** no plano com a ferramenta de edição disponível, em uma única alteração agrupada no arquivo
- **Registre checkpoint obrigatório** com `/ctx-checkpoint` imediatamente após marcar `[x]`
- **Pause para verificação humana** quando houver passos manuais:

```
Fase [N] Completa — Pronto para Verificação Manual

Verificação automatizada passou:
- [lista do que passou]

Checkpoint registrado via /ctx-checkpoint (formato v2; leitores compatíveis com legado v1):
- checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>

Por favor execute os passos manuais:
- [lista dos manuais]

Me avise quando concluir para prosseguir à Fase [N+1].
```

Se instruído a executar múltiplas fases consecutivamente, pule a pausa até a última.

**Não marque itens de verificação manual sem confirmação do usuário.**

## Regras Críticas (não negociáveis)

- **Checkpoint obrigatório por fase (formato v2 + rotação `R-069`)** — ao concluir cada fase (marcar `[x]`) ou ao aproximar ~20 tool turns, emitir `checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>::<short-id>` (`<short-id>` hex `[a-f0-9]{6,8}` sem `python.exe`, mantendo compatibilidade de retomada com chaves v1 `checkpoint::<task-slug>::<YYYY-MM-DD-HHmm>`)
- **Redação obrigatória pré-`ctx_index` (`OWASP ASI06` / `R-043`-`R-044`)** — sanitizar segredos (`[REDACTED_SECRET]`), PII (`[REDACTED_PII]`) e caminhos absolutos locais / `.github/instructions/local/**` (`<REPO_ROOT>` ou `[PROJETO-ALVO]`) antes de persistir o checkpoint
- **Checkpoint obrigatório de fechamento** — ao concluir a última fase/plano, executar `/ctx-checkpoint` final
- **Checkpoint obrigatório** — após cada `[x]` marcado, declare `lastStep` e `nextStep` para captura pelo Context Mode
- **Sem loops de correção** — se algo falhar, PARE e explique (formato 3 linhas: Causa/Local/Ação)
- **Sem commits/push autônomos** — gere apenas mensagem via `/commit`
- **Um comando por vez** via `ctx_execute`
- **Validação agrupada (R-051 / R-059 / R-064)** — quando disponível, chame `get_errors` uma única vez com todos os arquivos do lote autorizado em `filePaths`. Se indisponível, use o diagnóstico permitido pelo plano e registre a limitação e a evidência obtida.
- **Edições agrupadas** — todas as mudanças de um arquivo em uma chamada
- **Token budget obrigatório** — agrupar perguntas em `queries: [...]`, usar `source` quando aplicável, evitar saída bruta
- **Payload grande** — persistir em arquivo e processar por `ctx_execute` ou `ctx_index(path)`

## Se Travar

Se algo não funciona:
- Releia o código relevante via `ctx_search`
- Considere se o codebase evoluiu desde a escrita do plano
- Apresente o mismatch claramente e aguarde aprovação

## Retomando Trabalho

Se o plano tem checkmarks:
- Confie que o trabalho concluído está feito
- Continue do primeiro item não-marcado
- Verifique trabalho anterior apenas se algo parece errado

## Combina Com

- `/plan` → cria o plano que este executa
- `/ctx-checkpoint` → obrigatório ao concluir fase e ao concluir plano
- `/validate` → após concluir, valida a implementação
- `/commit` → gera mensagem (usuário commita)

## 📄 Verificação de Gate R-064 em `docs/plans/<tipo>/` (`docs/plans/implementation/`)

- Antes de iniciar qualquer mutação de código, valide que o plano técnico em `docs/plans/implementation/` (Gate 2) e o respectivo plano de Gate 1 em `docs/plans/<tipo>/` (`feature/`, `refactor/`, `architecture/`, `test-strategy/`, `bug-triage/`, `requirements/`, `governance/`) possuem frontmatter R-064 com `status: APPROVED`, `approved: true`, `plan_type` válido e `allowed_files` cobrindo todos os arquivos-alvo.
- Caso o plano em `docs/plans/implementation/` (ou `docs/plans/<tipo>/`) esteja ausente, em `DRAFT` ou com `approved: false`, interrompa a execução imediatamente e solicite o cumprimento do Gate R-064.

---

## ✅ Checklist Antes de Apresentar

- [ ] Escopo e limites de Não-Escopo (`R-056` / `R-059` / `R-060`) integralmente respeitados.
- [ ] Entradas e contexto (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos) validados.
- [ ] Todas as etapas operacionais do fluxo concluídas sem desvios ou inferências não autorizadas.
- [ ] Saída formatada com evidências rastreáveis e pronta para revisão do usuário.

---

## 📊 Formato de Saída

Apresente o resultado consolidado da execução de `/implement` conforme a estrutura operacional definida neste prompt:
- **Comando Executado**: `/implement`
- **Escopo Processado**: `${file}` / `${workspaceFolder}`
- **Status e Evidências**: Resumo objetivo das verificações/ações realizadas e próximo passo recomendado.

Ao usar Context Mode, consulte `.github/skills/context-mode/SKILL.md` antes do primeiro lote e aplique R-059/R-060 somente com as ferramentas declaradas. Se a skill estiver indisponível, agrupe a partir de dois alvos, respeite cinco tool turns e acione o corte no quarto turno sem conclusão. Em timeout, faça no máximo um retry com estratégia diferente e interrompa novos spawns no segundo. Sem autorização, interrompa a mutação. Quando a escrita estiver autorizada, siga a validação agrupada de `.github/skills/efficient-batch-code-modification/SKILL.md` dentro de `allowed_files`.

Se o despacho incluir molde de recibo, consulte `.github/skills/agent-contracts/SKILL.md` para preencher o R-068. Em despacho real, registre uma única `telemetry_entry` `[HANDOFF]` com `session_id` e `sequence_index` observados, conforme `.github/skills/handoff-governance/SKILL.md`. Em retomada, recupere contexto apenas conforme o papel.
