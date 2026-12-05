# Governance Receipt — Referência e comparação stdio

A referência usa o servidor de `16ae39bafa96ea96b9707ed7dda66d3bab1926da`. O candidato usa o mesmo corpus `receipt-stdio-v1`, com o contrato 1 escolhido na avaliação de Prompt Synthesis. Roda em processos Node novos por repetição, com uma pasta temporária para auditoria e SQLite por processo, e verifica a estrutura das respostas antes de aceitar cada amostra. As contagens de subprocesso foram observadas em `spawnSync`. Nenhum payload de solicitação ou resposta é incluído nas métricas.

## Reproduzir

Use o harness a partir do checkout que o contém e aponte `--root` para uma cópia da referência ou para o candidato. O diretório de resultados deve ser novo e ficar fora do checkout medido.

```powershell
python tools/benchmarks/governance_receipt.py --root <checkout-referencia> --output <saida-referencia> --samples 4 --repetitions 3 --instrument
python tools/benchmarks/governance_receipt.py --root <checkout-candidato> --output <saida-candidato> --samples 4 --repetitions 3 --instrument --lifecycle-version 1
```

Windows 10 AMD64, quatro CPUs lógicas, Node 24.15.0 e Python 3.12.4. Cada caminho de ferramenta teve 12 respostas aceitas por execução, sem timeout nessa amostra. Inicialização e listagem tiveram três respostas cada. Os quantis usam posto mais próximo acima. O manifesto registra revisão e ambiente; o candidato registra também o digest do servidor e do diff.

| Caminho | Referência p50 / p95, ms | Candidato p50 / p95, ms | Python por chamada, ref. → cand. |
| --- | ---: | ---: | ---: |
| Q&A, avaliação | 196,9 / 1662,1 | 292,3 / 781,0 | 1 → 1 |
| Prompt Synthesis, avaliação | 777,0 / 5718,8 | 967,2 / 2146,0 | 3 → 1 |
| Prompt Synthesis, consulta do despacho | 188,6 / 1080,5 | 5,3 / 9,5 | 1 → 0 |
| Cold até initialize | 93,2 / 396,7 | 154,4 / 166,0 | 0 → 0 |

Os SHA-256 de `samples.jsonl` são `55745530121482f9409eaa0f4714b9f5832d50cc424bef99dc9c7757ba1e2044` (referência) e `a3afb0876d527786326679847de477a8bccbe9de311000866f8152c5c8296025` (candidato). Digest do servidor candidato: `299b4500337df1491ee6d1c729bebd989e37014cf624a10bcbffff8bcd9b3c2b`.

A mediana de avaliação e a de cold aumentaram nessa amostra; a consulta aquecida eliminou a invocação Python para o cenário puramente conceitual. A amostragem é pequena e sujeita a variação da máquina, portanto os percentis de cauda são descritivos. A meta absoluta de 250 ms na preparação comum e o ganho total sobre workflows reais ainda não estão demonstrados. As suites de contrato verificam durabilidade, disputa de CAS e rejeição de replay conflitante separadamente. Um comparativo de carga precisa incluir o corpus de Graph-First pesado, hooks, diferentes runtimes, contenção, cache invalidado e evidências do host antes de uma decisão de cutover. A [ADR](governance-receipt-runtime-adr.md) condiciona a introdução de um worker a esse resultado.

## Comparação da revisão do PR #114

Comparativo entre `681158e` e o candidato, com Node 24.15.0 e Python 3.12.4 em Windows, quatro CPUs lógicas. A versão de servidor medida no candidato tem SHA-256 `3ec4906b0e01df9540d4d17f3782cae2b37e755fd1f1d370345d84d2caf03941`. Foram 16 workflows por lado (oito por processo, dois processos), com 32 conclusões por lado. A coleta inclui **Prepare real**, as duas conclusões e um replay deliberado. Nenhuma amostra do recorte comparável falhou ou atingiu timeout.

| Operação | Revisado p50 / p95 / p99, ms | Candidato p50 / p95 / p99, ms |
| --- | ---: | ---: |
| Q&A, avaliação | 416,6 / 902,8 / 902,8 | 454,2 / 1089,8 / 1089,8 |
| Cold até initialize | 146,0 / 184,3 / 184,3 | 188,3 / 234,8 / 234,8 |
| Assess da etapa inicial | 934,5 / 1963,6 / 1963,6 | 1223,4 / 1850,6 / 1850,6 |
| Prepare | 15,4 / 27,6 / 27,6 | 13,7 / 40,2 / 40,2 |
| Complete (inclui próxima preparação elegível) | 1013,3 / 2536,3 / 2778,5 | 1171,7 / 2396,3 / 2496,0 |
| Replay | 10,8 / 17,0 / 17,0 | 4,3 / 6,4 / 6,4 |
| Workflow total no harness | 2991,0 / 5902,2 / 5902,2 | 3857,1 / 5361,3 / 5361,3 |

O fluxo comparável usou cinco chamadas por trace incluindo o replay provocado. Teste separado da negociação com `prepare_first` verifica que a resposta de avaliação e as duas conclusões bastam para duas etapas elegíveis, sem consulta ou preparação intermediária. O replay devolveu 45.790 → 11.534 bytes em 16 chamadas, mantendo a conclusão histórica e omitindo o despacho. Os dois lados usaram 16 subprocessos em Assess e 48 nas 32 conclusões desse corpus. O Node atingiu aproximadamente 62 MiB de RSS amostrado. O probe registrou 114,4 → 133,3 ms acumulados em SQLite nas 16 preparações e 286,2 → 417,8 ms nas 32 conclusões. São tempos instrumentados por chamada ao banco, sem decomposição de espera de lock e sync. Somar as diferenças de SQLite não explica a diferença de latência da avaliação. O ensaio menor teve mudanças de mediana em direções diferentes, portanto a investigação de causalidade para Q&A, Assess e cold start segue aberta.

Reprodução com a versão do harness desta revisão, usando em `--root` cada checkout imutável:

```powershell
python tools/benchmarks/governance_receipt.py --root <checkout> --output <saida> --corpus transitions --samples 8 --repetitions 2 --instrument
```

Digest dos JSONL sanitizados: revisado `059ba176b9de88502eca4d3ef272eec497dce149052fe543ad030c403fabf16c`; candidato `cf8e084f3b9bee01ac82c9ebc074ad7e79c865a99be087cc43a489da952217fe`.

O corpus `--corpus lifecycle` acrescenta avaliações de Bug Fix FAST/STANDARD/STRICT, Feature, Governança, Análise Técnica, registro de projeto, escopo multi-módulo, fases de skills, deriva, concorrência e restart. Um smoke local confirmou as fases do projeto registrado. A campanha ampla atingiu o limite do processo local, então não produz uma comparação completa. A meta amostral do plano, provas positivas ponta a ponta de Graph-First e multi-módulo, isolamento de hooks, RSS dos filhos, tokens por host e tempos de cold/warm/invalidated cache na matriz completa continuam pendentes. Os resultados acima sustentam a correção funcional do replay e um recorte de desempenho; não encerram H03 nem tornam obrigatório um worker.
