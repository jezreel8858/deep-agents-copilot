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

## Relatório documental inicial

`python -m tools.governance_sync --report` emite um relatório JSON no contrato de findings existente. É somente leitura e mantém o comportamento dos três modos de sincronização. O relatório verifica destinos de links relativos simples em Markdown e aponta candidatos rastreados em `.coverage` e `.egg-info`. Links mecanicamente inválidos em documentos versionados vigentes podem ter estado `CONFIRMED`; destinos ambíguos e artefatos sem comprovação ficam como `UNKNOWN`. O relatório explicita cobertura incompleta como `PARTIAL`.

Use `snapshot_ref` para identificar a coleta e `finding_id` para comparar snapshots. O ID deriva da regra, do arquivo e do destino normalizado. Mudanças de linha preservam a identidade. O modo retorna 2 quando a descoberta falha e 0 ao emitir o relatório. Ele não bloqueia o CI por candidatos preexistentes.

### Vigência na descoberta do relatório

O relatório classifica os Markdown descobertos e verifica referências simples dos documentos vigentes. Os dois índices de planos são vigentes. Registros de planos, entradas históricas de ADRs, changelog, histórico e exemplos são contabilizados, com conteúdo preservado. Fora dos índices canônicos, `lifecycle` ou `document_lifecycle` pode declarar `draft`, `active`, `deprecated`, `superseded` ou `historical`. Vigência documental é distinta do status de execução de planos. Metadados de vigência não desabilitam as verificações de documentos em caminhos vigentes. Um índice canônico mantém sua classe mesmo com metadados incompatíveis, e a divergência entra no relatório.

A classificação neste comando produz efeito no Governance Sync. Outros consumidores, incluindo Context Mode, CodeGraph e bootstrap, precisam de verificação própria para declarar integração.


### Inventário gerado do Repo Map

A região `governance-sync:begin repo-inventory` / `governance-sync:end repo-inventory` deriva contagens das fontes canônicas existentes e topologia do índice Git. `--check` detecta drift e exige exatamente um par de marcadores válidos na ordem correta, `--dry-run` exibe o diff, e `--apply` atualiza a região pelo mecanismo de escrita existente. Manter prosa e explicações de caminhos locais fora da região gerada.

`python -m tools.governance_sync --gate` retorna 1 para violações confirmadas ou erro de leitura reportado e 2 se a coleta falhar antes de produzir resultado. A checagem é restrita às verificações mecânicas cobertas. A saída `PARTIAL` permanece explícita quando há controles ou consumidores ainda sem cobertura.


Para registrar a dívida, guarde a saída de `--report` e o SHA coletado. Compare duas coletas com `python -m tools.governance_sync --report --compare-baseline <relatório.json> --rename-from <sha>`. A comparação aponta achados novos, resolvidos e agravados. Ela não é aceita por `--gate`, de modo que alterar um relatório anterior não introduz tolerância no CI.

A evidência de vigência informada por metadata não desativa o gate. Links explícitos para o ambiente, escapes e destinos inseguros permanecem bloqueantes em documentos rastreados, inclusive após movimentação. Exemplos em blocos de código e placeholders não alimentam a validação normativa. A declaração versionada de R-033 em `CLAUDE.md` é verificada separadamente. Ausência, duplicidade ou erro de leitura bloqueiam o gate sem reclassificar outras violações como candidatas.


O relatório lista as fontes efetivamente lidas em `evidence_sources`. O snapshot muda se a evidência ou a severidade mudar, mesmo com o mesmo `finding_id`. Quando uma identidade aparece mais de uma vez, a ocorrência confirmada com evidência completa prevalece sobre o candidato ambíguo.

O catálogo de agentes, o grafo e o índice de skills são fontes obrigatórias do relatório. Ausência, corrupção, estrutura inválida e definição física indisponível aparecem em `discovery_errors`, com a categoria afetada e estado `UNKNOWN`. O relatório conserva `PARTIAL` e o gate bloqueia a descoberta incompleta dessas fontes. Para um overlay local, a evidência de exceção inclui a regra R-043, o template versionado no mesmo bloco de documentação e a regra de ignore correspondente.

O inventário do Repo Map deriva entrypoints dos `__main__.py` versionados, das declarações de console e GUI em `pyproject.toml`, de `bin` e `scripts.start` em `package.json` e de `ENTRYPOINT` e `CMD` dos Dockerfiles versionados. A projeção registra a fonte do comando, inclusive quando o destino só é materializado no build.
