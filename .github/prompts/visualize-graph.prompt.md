---
name: visualize-graph
description:
  Gera e abre a visualização interativa do grafo de conhecimento multi-repo em Angular Material 3
  (2D/3D), integrando AST de código, classificação de acoplamento, filtros arquiteturais
  (isolados/órfãos, papéis, camadas, multi-select de repositórios) e pontes de integração REST.
agent: 'agent'
router_bypass: slash_workflow
model: "Gemini 4 Hydrogen"
tools: ['read_file', 'file_search', 'list_dir', 'run_in_terminal', 'run_subagent', 'context-mode/ctx_execute', 'context-mode/ctx_batch', 'context-mode/ctx_search', 'context-mode/ctx_index', 'context-mode/ctx_resume']
argument-hint: '[--diff <ref> | --bridges <file>]'
---

# `/visualize-graph`

> **Propósito**: Compilar e abrir a visualização interativa unificada do Grafo de Conhecimento Multi-Repo
> com interface Angular Material 3, alternância 2D/3D e análise de blast radius.
> **Workspace**: `${workspaceFolder}`

---

## 🎯 Invocação e Variáveis Nativas

Invocação via comando slash `/visualize-graph` (argumento: `[--diff <ref> | --bridges <file>]`), com suporte às variáveis nativas do VS Code Copilot:
- `${file}`: Arquivo ativo atualmente aberto e em foco no editor.
- `${selection}`: Trecho de código ou texto selecionado no editor no momento da chamada.
- `${workspaceFolder}`: Diretório raiz do workspace ativo na sessão.

---

## 🛑 CRÍTICO: ESCOPO E NÃO-ESCOPO

- ❌ **NÃO** invocar `@agent-router` na triagem inicial — este Slash Prompt possui `router_bypass: slash_workflow` (exceção canônica a R-037/R-063) e seu fluxo já está definido abaixo; o Orquestrador Raiz DEVE executar diretamente as instruções deste `.prompt.md` (ou despachar diretamente para o subagente previsto neste próprio prompt).
- ✅ O uso de `context-mode` (`ctx_batch`, `ctx_execute`, `ctx_search`) é **100% OBRIGATÓRIO** quando disponível; ferramentas nativas são **fallback exclusivo** de indisponibilidade (`R-056`).
- ✅ **APENAS** compilar e abrir a visualização interativa do grafo local.
- ✅ **SEMPRE** utilizar dados reais dos bancos SQLite `.codegraph/graph.db`.
- ❌ **NÃO** alterar a estrutura de arquivos da aplicação ou do repositório durante a visualização.
- ❌ **NÃO** executar rebuild de grafos desnecessariamente quando já indexados.

---

---

## 📋 Fluxo de Execução Passo a Passo

1. **Coleta de Contexto**: Avaliar os insumos fornecidos (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos do comando `/visualize-graph`).
2. **Execução Governada**: Seguir rigorosamente as etapas operacionais detalhadas nas seções abaixo respeitando os limites de escopo e precedência do `context-mode` (`R-056`/`R-059`).
3. **Validação e Apresentação**: Verificar o checklist de conformidade antes de apresentar a saída consolidada.

---

## 🎯 Uso

```bash
/visualize-graph                                      → Gera grafo unificado em tools/codegraph-visualizer/dist/index.html e abre no navegador
/visualize-graph --diff HEAD~1                        → Destaca nós modificados e calcula blast radius de PR
/visualize-graph --bridges custom-bridges.json        → Utiliza mapeamento de pontes customizado
```

---

## 📋 Fluxo de Execução

1. **Localizar Bancos de Dados SQLite do Grafo**:
   - Verificar a existência dos arquivos `.codegraph/graph.db` nos repositórios registrados no catálogo (`projects.local.yaml` / `catalog.yaml`).
   - Se algum projeto não possuir grafo construído, alertar e sugerir rodar `codegraph build` no repositório correspondente.

2. **Carregar Pontes REST Cross-Repo**:
   - Carregar o registro central de pontes em `tools/codegraph-visualizer/bridges.json`.

3. **Executar Generator Multi-Repo**:
   - Executar o script Python de build no local único centralizado:
   ```bash
   python tools/codegraph-visualizer/generator/generate-graph.py --output "tools/codegraph-visualizer/dist/index.html" --open
   ```

4. **Confirmar e Entregar Evidência**:
   - Reportar ao usuário o total de nós, arestas, pontes mapeadas e o caminho do arquivo HTML gerado.

---

## 🚨 Regras de Autonomia

- ✅ SEMPRE utilizar o template standalone em `tools/codegraph-visualizer/template/index.html`.
- ✅ SEMPRE verificar se o arquivo HTML gerado é auto-contido e executável offline.
- ❌ NÃO recriar bancos SQLite do zero se o `graph.db` já existir e estiver atualizado.
- ❌ NÃO expor credenciais ou dados sensíveis nos títulos dos nós.

---

*v1.0 — visualize-graph prompt — 2026-09-04*

---

## ✅ Checklist Antes de Apresentar

- [ ] Escopo e limites de Não-Escopo (`R-056` / `R-059` / `R-060`) integralmente respeitados.
- [ ] Entradas e contexto (`${file}`, `${selection}`, `${workspaceFolder}` ou argumentos) validados.
- [ ] Todas as etapas operacionais do fluxo concluídas sem desvios ou inferências não autorizadas.
- [ ] Saída formatada com evidências rastreáveis e pronta para revisão do usuário.

---

## 📊 Formato de Saída

Apresente o resultado consolidado da execução de `/visualize-graph` conforme a estrutura operacional definida neste prompt:
- **Comando Executado**: `/visualize-graph`
- **Escopo Processado**: `${file}` / `${workspaceFolder}`
- **Status e Evidências**: Resumo objetivo das verificações/ações realizadas e próximo passo recomendado.

Ao usar Context Mode, consulte `.github/skills/context-mode/SKILL.md` antes do primeiro lote e aplique R-059/R-060 somente com as ferramentas declaradas. Use `ctx_execute` apenas para leitura e agregação em memória no escopo analítico.

Se o despacho incluir molde de recibo, consulte `.github/skills/agent-contracts/SKILL.md` para preencher o R-068. Em despacho real, registre uma única `telemetry_entry` `[HANDOFF]` com `session_id` e `sequence_index` observados, conforme `.github/skills/handoff-governance/SKILL.md`. Em retomada, recupere contexto apenas conforme o papel.
