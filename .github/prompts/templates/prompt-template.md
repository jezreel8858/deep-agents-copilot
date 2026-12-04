---
name: <slug-kebab-case>
description: "<Descrição concisa em 3ª pessoa do comando slash, ≤ 200 caracteres, com propósito e gatilho de uso.>"
agent: "<agent-alvo-ou-agent-router>"
# Opcional — router_bypass: utility | slash_workflow (todos os Slash Prompts exceto /agent-router declaram router_bypass para execução direta sem passar por @agent-router)
# router_bypass: utility | slash_workflow (prompts router_bypass: slash_workflow requerem context-mode/ctx_index, ctx_search, ctx_batch e ctx_resume; prompts router_bypass: utility não requerem context-mode/ctx_resume)
model: "Gemini 4 Hydrogen"
tools: ['grep_search', 'file_search', 'list_dir', 'get_errors', 'run_subagent', 'context-mode/ctx_execute', 'context-mode/ctx_batch', 'context-mode/ctx_index', 'context-mode/ctx_resume', 'context-mode/ctx_search']
argument-hint: "[caminho-ou-escopo] [--opcoes]"
---

# `/<verbo>-<objeto>`

> **Propósito**: Descreva o que este prompt executa em 1-2 frases diretas e imperativas.
> **Arquivo Ativo**: `${file}`
> **Workspace**: `${workspaceFolder}`

---

## 🎯 Invocação e Variáveis Nativas

Este prompt utiliza as variáveis de contexto nativas do VS Code Copilot:

```bash
# Execução direta com base no arquivo ativo no editor:
/<verbo>-<objeto>

# Execução passando argumento explícito ou filtro:
/<verbo>-<objeto> <argumento>
```

### Variáveis Disponíveis no Template
- `${file}`: Caminho absoluto do arquivo aberto e em foco no editor.
- `${selection}`: Trecho de código ou texto atualmente selecionado pelo usuário.
- `${workspaceFolder}`: Diretório raiz do workspace ativo.
- `${input:nomeDoParametro}`: Parâmetro dinâmico solicitado ao usuário no momento da invocação.

---

## 🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO

- ✅ O uso de `context-mode` (`ctx_batch`, `ctx_execute`, `ctx_search`) é **100% OBRIGATÓRIO** quando disponível; ferramentas nativas são **fallback exclusivo** de indisponibilidade (`R-056`).

- ✅ **APENAS** processar o arquivo alvo `${file}` ou a seleção `${selection}`.
- ✅ **SEMPRE** verificar erros via `get_errors` antes e após alterações.
- ❌ **NÃO** inferir requisitos ou refatorar além da intenção declarada ("Never infer intent").
- ❌ **NÃO** executar operações destrutivas ou irreversíveis sem confirmação prévia explícita.
- ❌ **NÃO** modificar arquivos fora do escopo sem instrução direta.

---

> **Nota para Prompts Avaliadores / Read-Only**: (1) Quando existir simulador CLI determinístico para o domínio avaliado, adote arquitetura **Two-Tier** (Tier 1 CLI determinístico via `ctx_execute` + Tier 2 julgamento semântico sobre 1 cenário por turno); (2) exija declaração explícita da **Fonte de Evidência Observada** (sessão, `${file}` ou `ctx_search`), emitindo veredito `INCONCLUSIVO` na ausência de evidência empírica (proibido emitir `APROVADO` em dry-run teórico); (3) em prompts estritamente read-only, o passo de validação do fluxo read-only opera exclusivamente como verificação estrutural da resposta formatada.

---

## 📋 Fluxo de Execução Passo a Passo

### Passo 1 — Coleta de Contexto e Linha de Base
- Avalie se o usuário forneceu `${selection}` ou se o alvo é o arquivo completo `${file}`.
- Se necessário um parâmetro complementar em runtime, interaja via `${input:nomeDoParametro}`.
- Leia o arquivo alvo usando `read_file` e colete o estado atual de integridade via `get_errors`.

### Passo 2 — Processamento e Transformação
- Aplique a transformação técnica planejada respeitando convenções e menor privilégio.
- Preserve estilo existente, tipagem estrita e regras de linting do projeto.

### Passo 3 — Validação e Checagem Imediata
- Execute novamente `get_errors` sobre o arquivo alterado.
- Caso novos erros ou avisos apareçam, corrija-os antes de apresentar a conclusão.

### Passo 4 — Saída Estruturada
- Apresente um resumo enxuto e rastreável do resultado obtido.

---

## ✅ Checklist Antes de Apresentar

- [ ] Seção `Formato de Saída` CommonMark-safe: nenhum campo ou cabeçalho em linhas adjacentes de texto puro sem prefixo `- ` ou linha em branco.
- [ ] Arquivo alvo (`${file}` ou argumento) verificado antes da intervenção.
- [ ] Transformação aplicada de forma atômica e pontual.
- [ ] `get_errors` rodado com 0 novos erros introduzidos.
- [ ] Limites de Não-Escopo respeitados.
- [ ] Nenhuma alteração não autorizada fora do arquivo alvo.

---

## 📊 Formato de Saída

> **Regra Anti-Colapso CommonMark (CommonMark-safe)**: Qualquer novo campo, metadado (`Campo: valor`) ou cabeçalho (`Agente Ativo:`, `[Se aplicável] Handoff:`, `[CURRENT_STATE_LOCK: ...]`, separadores) adicionado a `Formato de Saída` DEVE usar item de lista Markdown (`- `) ou separação por linha em branco (`\n\n`) para evitar colapso de quebra de linha no chat.

```markdown
### Execução de `/<verbo>-<objeto>`

- **Arquivo Processado**: `${file}`
- **Status de Integridade**: ✅ Sem erros (`get_errors` validado)

### Alterações Realizadas
- <Item 1 das alterações executadas>
- <Item 2 das alterações executadas>

### Próximo Passo Sugerido
- <Próxima ação recomendada, ex.: rodar testes ou comando encadeado>
```

---

## 🚨 Regras de Autonomia

- ❌ **NUNCA** executar comandos de exclusão, git push, migrações de banco ou reescrita massiva sem confirmação humana.
- ❌ **NÃO** encapsular a resposta inteira em bloco global de código markdown nem aninhar cercas de mesma quantidade de backticks quando gerar múltiplos artefatos copiáveis.
- ✅ **SEMPRE** expor evidências com referências de linhas e arquivos tocados.

---

## 🔄 Combina Com (Encadeamento)

```text
/<prompt-anterior> → /<verbo>-<objeto> → /<prompt-seguinte>
```

- `/<prompt-anterior>`: Gera o insumo ou contexto preliminar.
- `/<prompt-seguinte>`: Consome o artefato produzido (ex.: `/review` ou `/commit`).

---

Aplique as orientações da skill `.github/skills/context-mode/SKILL.md` somente se houver ferramentas Context Mode no papel.

- **Guarda Pre-Commit de Frontmatter e Portabilidade (`[T-B3.4]` / `[R-044]`)**: Em `model:`, use sempre o identificador canônico entre aspas idêntico a `model-profiles.yaml` (ex.: `model: "Gemini 4 Carbon"`), sendo **proibido** incluir o sufixo `(copilot)` injetado pela UI do VS Code (evita bloqueio `[T-B3.4]` em `.githooks/pre-commit`). No corpo do prompt, é **proibido** usar caminhos absolutos locais que casem com a regex `([A-Za-z]:\\(Users|workspace)|/home/[A-Za-z0-9_.-]+/|/Users/[A-Za-z0-9_.-]+/)` de `[R-044]` — use sempre `${workspaceFolder}` ou placeholders neutros (`<WORKSPACE_ROOT>`, `<HOME_DO_USUARIO>`).

Para clarificação (R-027, CA-03..CA-05), use `.github/skills/structured-intake-patterns/SKILL.md` e a primeira opção (Recomendado).
