# `tools/governance_sync`

Sincronizador determinístico de contagens e projeções dos workflows (R-015, R-033, R-055 e R-064).

O comando atualiza as contagens nos documentos vivos e audita a cobertura de agentes do catálogo. Os caminhos históricos em `docs/plans/`, `CHANGELOG.md` e `docs/adr/` ficam fora da sincronização.

## Workflows

Edite a estrutura em `.github/agents/routing-graph.yaml`. O schema do headless runner valida o grafo e sua extensão `documentacao_workflows`. A lista `workflows` mantém a projeção executável e `workflows_auxiliares` descreve workflows documentais como UI Layout. A contagem documental inclui ambas.

Em `documentacao_workflows.blocos`, cada bloco tem um `id` global, um `arquivo` Markdown e um `tipo`. Os tipos disponíveis são `mermaid`, `matriz`, `pipelines`, `tabela` e `linhas`. Um par de marcadores delimita cada região no destino.

```markdown
<!-- workflow-sync:begin exemplo -->
Conteúdo gerado
<!-- workflow-sync:end exemplo -->
```

Use referências `estado: {workflow: WORKFLOW-…, etapa: 1}` para reaproveitar fatos da projeção executável. `campo` seleciona o nome, agente ou gate. Rotas ou rótulos específicos da apresentação podem ser declarados na projeção documental. Mantenha a orientação narrativa ao redor dos marcadores.

Defina valores reaproveitados em `documentacao_workflows.valores`. Os blocos podem consultá-los por `valor` e combinar referências e texto por `partes`. Use `total_estados` para contar as etapas declaradas de um workflow e `total_passos` para contar os passos de sua projeção visual.

Os diagramas usam nós com forma e rótulo e transições com origem e destino. Cada ciclo precisa de uma aresta com `limite` ou com `excecao_ciclo`, acompanhada da justificativa já aplicável ao fluxo. Um rótulo de nó pode usar `{limite}` quando suas arestas de saída declaram um único valor. Uma condição pode usar o limite da própria aresta. Reutilize segmentos comuns por `incluir`, com a definição em `subgrafos`.

A política de Mermaid por arquivo deriva de `gate_r064` e `isencao_r064`. Marque os nós de revisão e aprovação do R-064 com `papel_r064`. O gerador valida a presença do revisor e do checkpoint nos rótulos e a passagem pelo crítico antes do gate humano.

## Uso via CLI

```bash
python -m tools.governance_sync --check
python -m tools.governance_sync --dry-run
python -m tools.governance_sync --apply
```

- `--check` verifica schema, referências, marcadores e drift e retorna código 1 se houver divergências ou erros.
- `--dry-run` lista as diferenças planejadas sem gravar os destinos.
- `--apply` valida o lote completo antes de atualizar os arquivos. Aplica somente os arquivos alterados e preserva os bytes fora de cada região de workflow.

O comando funciona localmente com Python, PyYAML e jsonschema. O Copilot lê o Markdown já preparado no repositório.
