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

## Revisão complementar — conclusão consolidada

Ensaio Windows com Node 24.15.0, Python 3.12.4 e dois processos por versão (oito workflows por processo). O corpus usa as mesmas duas etapas de Prompt Synthesis, uma repetição explícita do primeiro recibo e 16 avaliações consultivas por versão. O fluxo original, `16ae39b`, usa consultas legadas. Os commits `5169c51` e `8c77390` usam Prepare real no lifecycle v1. A resposta da primeira conclusão v1 prepara a segunda etapa na própria chamada. Os três recortes terminaram com respostas aceitas em todas as operações medidas.

| Operação, ms | Original p50 / p95 / p99 | Revisado p50 / p95 / p99 | Candidato p50 / p95 / p99 |
| --- | ---: | ---: | ---: |
| Assess | 1592,1 / 4964,9 / 4964,9 | 771,4 / 1413,4 / 1413,4 | 999,8 / 1742,4 / 1742,4 |
| Prepare real | — | p95 22,2 | p95 47,1 |
| Complete da primeira etapa, com preparo seguinte no v1 | 1482,0 / 3619,1 / 3619,1 | 1044,4 / 1432,6 / 1432,6 | 874,2 / 1792,9 / 1792,9 |
| Complete final | 736,4 / 2935,2 / 2935,2 | 706,4 / 920,7 / 920,7 | 806,4 / 1120,1 / 1120,1 |
| Replay | 372,7 / 1294,0 / 1294,0 | 4,6 / 7,3 / 7,3 | 5,0 / 15,3 / 15,3 |
| Workflow total | 5137,7 / 12584,2 / 12584,2 | 2635,3 / 3646,5 / 3646,5 | 2769,5 / 3808,7 / 3808,7 |

Em 32 conclusões, os subprocessos caíram de **48 no revisado para 32 no candidato**. A política Python projeta o passo seguinte no mesmo subprocesso quando não há uma observação estrutural que exija revalidar/recompilar. O candidato preserva a validação Node dos resultados e o CAS. A transação só confirma a conclusão e a possível reserva junto ao estado corrente. Quando não há projeção válida, a conclusão não confirma um próximo despacho.

A amostra registrou **96 / 80 / 80** chamadas por 16 workflows, incluindo o replay provocado. Nos 32 Completes do revisado e do candidato, o probe acumulou respectivamente **267,7 / 250,0 ms em SQLite**, **66,0 / 84,0 ms em hashing** e **12,5 / 11,4 ms em serialização**. Os picos de RSS amostrados do Node para original, revisado e candidato foram **64,5 / 61,6 / 62,8 MiB**. Os valores do probe abrangem as operações instrumentadas e não separam fsync de espera de lock. O custo medido dessas operações é insuficiente para atribuir a mudança no p50 total. A redução da mediana do primeiro Complete convive com aumento da cauda nesta amostra, e o p50 total sobe frente ao revisado. As medianas de Q&A foram 355,5 / 316,3 / 385,4 ms. Com somente duas partidas por lado, o p95 até initialize foi 221,2 / 220,6 / 345,0 ms. Não há base para atribuir essas diferenças ao algoritmo ou ratificar throughput e cauda.

Reproduzir com o harness desta revisão em cada checkout:

```powershell
python tools/benchmarks/governance_receipt.py --root <original> --output <saida> --corpus legacy-transitions --samples 8 --repetitions 2 --instrument
python tools/benchmarks/governance_receipt.py --root <revisado-ou-candidato> --output <outra-saida> --corpus transitions --samples 8 --repetitions 2 --instrument
```

SHA-256 dos JSONL: original `f98ac956dff03ee2d8caaa0a0fcfcbbeeeee8f32929085c1b1cd1a19047b36de`; revisado `4da6e87bc8716e9de9243b680ae7cb4e84f77420cd689ae16eaee8fd09e75f7f`; candidato `ab953e4adc9b3bba45682b4d6274499175dd5f3904b79b08cb3a4c9035ede5d8`.

**Estado da evidência.** Os budgets e tamanho amostral do plano aprovado continuam inalterados: p95 aquecido de 50 ms para consulta simples, 250 ms para preparação comum, cold p95 e p99 até +10%, throughput de pelo menos 95% da referência e RSS agregado limitado por +64 MiB e +25%. Esta coleta não cumpre a meta amostral. A campanha ampla ainda precisa provar throughput, timings por classe sob contenção, invalidação de cache sob carga, RSS dos filhos e hooks, tokens observáveis e Graph-First positivo nos runtimes aplicáveis. O smoke confirma funcionamento do corpus, sem inferência de performance. Os resultados não autorizam cutover nem obrigam a adoção de um worker.
