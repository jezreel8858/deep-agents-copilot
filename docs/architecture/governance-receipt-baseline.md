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

## Campanha de fechamento do PR #114

A referência é `16ae39bafa96ea96b9707ed7dda66d3bab1926da`. O candidato medido é `8663feed09ae71e2f8c9e45233855b122afe2328`. O commit de validação acrescenta harness, testes e documentação. A implementação medida permanece idêntica. Windows AMD64, 4 CPUs lógicas, Node 24.15.0 com `node:sqlite` e Python 3.12.4. Cada lote usa checkout explícito e diretório de saída novo fora dele. `manifest.json` fixa revisão, hash do servidor, runtime, flags e amostragem. `samples.jsonl` conserva somente operações, resultados e medidas sanitizadas. Os quantis usam a posição `ceil(q × n)`, com as amostras válidas agrupadas por versão e regime. Conservar também o resultado de cada lote, pois o agrupamento esconde a variância entre execuções.

| Regime | n por versão | Referência p50 / p95 / p99 (ms) | Candidato p50 / p95 / p99 (ms) | Sucesso / timeout |
| --- | ---: | ---: | ---: | --- |
| Inicialização fria até resposta de `initialize` | 100 (2 × 50 processos) | 112,9 / 202,4 / 229,7 | 101,3 / 213,8 / 399,3 | 100% / 0 nos dois |
| Assess consultivo aquecido, separado do lifecycle | 500 (5 × 100, mais 1 aquecimento excluído por lote) | 257,2 / 481,7 / 923,5 | 249,6 / 447,5 / 668,5 | 100% / 0 nos dois |

O p95 frio ficou **5,6%** acima da referência e o p99 ficou **73,9%** acima, frente ao teto de +10%. O p95 do candidato variou de 146,6 a 377,4 ms entre os dois lotes. No original, variou de 177,4 a 211,8 ms. A segunda execução concentrou a cauda do candidato. A instrumentação contou zero subprocessos e 0 ms de SQLite durante `initialize` nos dois lados. O resultado exige exame do ambiente de partida, do probe e de novas repetições. A precisão de p99 com 100 partidas é baixa. O ensaio não estabelece a causa nem autoriza uma exceção ao teto.

No consultivo, throughput de lote **3,271 → 3,416 avaliações/s** (+4,4%) em **152,85 → 146,39 s** de tempo agregado observado. Cada lado fez 500 chamadas e 500 subprocessos síncronos, sem SQLite. Picos RSS apenas do Node, com probe, de 58,36 → 58,16 MiB em cold e 60,15 → 59,72 MiB no consultivo. Esses picos não representam a soma de processos dos budgets. O p95 por lote consultivo variou de 333,0 a 881,2 ms na referência e 321,1 a 583,4 ms no candidato. A melhora do consultivo não se estende por inferência a Assess estrutural nem a Complete final.

SHA-256 do conteúdo concatenado dos JSONL válidos na ordem dos nomes dos lotes:

| Regime | Referência | Candidato |
| --- | --- | --- |
| Cold | `e733dc3e04df0bbae81b7aaa7dfd86ceab5a2dcee6128dfd68e8a53ea77186ca` | `e8b105c9c6fb78219b43b0485b97cbad07e57156cb29c1b142c030a303869add` |
| Consultivo | `e019597f2648f977dd43f3bec9eeb94fc4ce832457951d051c7e9b924b7d3e76` | `2e9246befe07cef93683bad563b7dc51a44e2f866de2986e99ad34b57e337f57` |

### Execução por lotes

Usar o mesmo harness para os dois checkouts. Alternar a ordem dos lados entre lotes, registrar todos os resultados e repetir um lote interrompido por falha do executor com destino novo. Para o consultivo e demais fixtures aquecidos, fazer cinco lotes de 100 por lado. Para processos frios, o primeiro par usou dois lotes de 50 por lado.

```powershell
python -B tools/benchmarks/governance_receipt.py --root <checkout> --output <saida> --corpus startup --samples 50 --repetitions 1 --instrument
python -B tools/benchmarks/governance_receipt.py --root <checkout> --output <saida> --corpus assessments --fixture advisory --samples 100 --repetitions 1 --instrument
python -B tools/benchmarks/governance_receipt.py --root <original> --output <saida> --corpus legacy-transitions --ordinary --samples 100 --repetitions 1 --instrument --aggregate-rss
python -B tools/benchmarks/governance_receipt.py --root <candidato> --output <saida> --corpus transitions --ordinary --samples 100 --repetitions 1 --instrument --aggregate-rss
python -B tools/benchmarks/governance_receipt.py --root <checkout> --output <saida> --corpus technical-phases --samples 100 --repetitions 1 --instrument --aggregate-rss
python -B tools/benchmarks/governance_receipt.py --root <checkout> --output <saida> --corpus hooks --samples 100 --repetitions 1
```

Em avaliações vinculadas por fixture, usar `assessments --fixture bug_fast|bug_standard|bug_strict|feature|governance|technical_analysis` com um fixture por execução. Passar `--lifecycle-version 1` nas avaliações vinculadas e em `technical-phases` se o checkout for o candidato. `--ordinary` exclui replay do número de chamadas e do tempo por workflow e marca a primeira observação como aquecimento. Para replay provocado, rodar os mesmos corpora de transições sem `--ordinary`. Para restart, replanejamento e escrita concorrente no mesmo banco, usar `--corpus lifecycle` no candidato. Esses resultados representam caminhos de exceção. A referência não oferece o mesmo contrato SQLite, CAS ou de reconciliação após restart.

`--aggregate-rss` requer `psutil` instalado no Python de medição. Amostra Node e descendentes aproximadamente a cada 15 ms. Processos abaixo desse intervalo podem escapar à medição. Hooks externos ao processo MCP não entram nessa soma. O corpus `hooks` mede execução direta do Stop hook, com Git real em projeto temporário e receipt íntegro, incluindo a inicialização do processo. Não observa hooks simultâneos de um host nem uso de tokens. O probe de SQLite soma operações instrumentadas, incluindo espera quando contida no trecho, sem medir fsync separadamente. Bytes do protocolo são observáveis, tokens de modelo e tempo fim a fim dos clientes não são observáveis no stdio local.

### Evidência funcional e limites de cutover

O teste Graph-First publica grafo nativo em projeto com 25 arquivos TypeScript, verifica uma referência persistida, rejeita outra prova válida para o escopo errado e conclui com a prova esperada após nova invocação do MCP. Ele demonstra preservação de prova e não fornece amostra de carga do grafo. O teste do Stop hook verifica mudança real e aprovada em manifesto e lockfile e rejeita alteração adicional fora do plano. O teste de contexto v1 verifica reidratação na mesma tentativa após alteração de lockfile. O teste de recuperação usa backup e restauração SQLite compatíveis com o estado corrente, verifica CAS obsoleto e replay diagnóstico e permite concluir com a tentativa restaurada. Os resultados locais não cobrem interoperabilidade do cliente real, recuperação de perda de energia nem a série sustentada de RSS e retenção.

O cutover permanece pendente enquanto houver teto excedido, séries obrigatórias incompletas ou evidência de host indisponível. Para rollout, reaplicar os critérios do plano integralmente, incluindo 30 min de RSS agregado, budgets de consulta e preparação, cauda por classe, throughput, sucesso e redução de tokens onde observáveis.

### Primeiro lote ordinário e rechecagem fria

O primeiro par ordinário completou 100 workflows válidos por versão, após um aquecimento excluído por lado. O teste rodou em série com probe e RSS agregado no mesmo Windows. Cada workflow termina duas etapas de Prompt Synthesis. O original foi executado primeiro. O candidato em `3ef53df31b3def1f87465d701da2fb3aa1ab503c` conserva o código da implementação revisada. O hash do servidor é `589e4b13ef74426843c7503bdbac1e27c91285da959e40dc0b39918e274f8a6a`.

| Operação | Original p50 / p95 / p99 (ms) | Candidato p50 / p95 / p99 (ms) |
| --- | ---: | ---: |
| Assess, com primeira reserva quando elegível no v1 | 1102,5 / 2270,6 / 3329,0 | 504,6 / 870,8 / 1508,3 |
| Complete inicial, com preparo seguinte no v1 | 800,1 / 1948,1 / 2532,3 | 363,6 / 660,8 / 808,6 |
| Complete final | 537,7 / 1158,5 / 1706,3 | 371,0 / 617,2 / 936,0 |
| Workflow inteiro pelo protocolo | 3114,9 / 5821,2 / 6631,7 | 1259,3 / 2189,5 / 2960,7 |
| Rechecagem de `initialize` sem probe, 100 novos processos por lado | 116,7 / 235,7 / 472,2 | 129,6 / 235,0 / 382,8 |

O par ordinário totalizou **341,15 → 136,81 s** de latência somada do protocolo (0,293 → 0,731 workflows/s no recorte) e **350,84 → 139,55 s** decorridos por comando, incluindo criação do fixture e aquecimento. Houve 100% de sucesso e zero timeouts. Foram **500 → 300 chamadas MCP** e **800 → 300 invocações síncronas** capturadas pelo probe. A redução de chamadas é de 40% neste workflow inteiro, que também conta o Assess inicial. As duas etapas passaram de quatro chamadas separadas para duas conclusões encadeadas após o Assess. Em Complete final, a contagem síncrona ficou em 100 por lado. O custo instrumentado de SQLite do candidato foi 3.885,2 ms no lote ordinário, dos quais 1.327,6 ms no Complete final. O pico da soma amostrada de Node e filhos nas janelas RPC foi **102,0 → 104,8 MiB**. Faltam os demais lotes, os hooks coexistentes e a série sustentada para avaliar o orçamento de RSS. Este par informa a investigação de Assess e Complete final, com uma observação por lado do efeito de ordem e sem amostra suficiente para encerrar H01.

A rechecagem fria inverteu a ordem e omitiu `--instrument` e `--aggregate-rss`. Registrou 100% de sucesso e zero timeouts. O p99 mais alto do candidato na coleta instrumentada não se repetiu. A troca de ordem e a retirada do probe coincidiram, o que deixa separação causal pendente. Conservar os resultados de cada regime e repetir aos pares com instrumentação e ordem controladas antes de julgar o teto de cauda.

| SHA-256 dos JSONL | Referência | Candidato |
| --- | --- | --- |
| Lote ordinário 1 | `1cc03fd5882bd59775952f0d932925018211be860d5b90f8ceaabd02cdc38238` | `23c198e4a0427332b630d29dddc1138f2343095774b9f78b9d29649f5658bbd9` |
| Rechecagem fria sem probe | `5d62e911c3c59d21debfdddf3e3464d68201e86553b768f32fb19630fa001d7e` | `f8f5c00fad36d22a9328dcdae855e77b94f7a59882a6f385ae41171d8a6d4018` |


## Aprovação do plano unificado

- Baseline de execução: `cd819e96739bcb3e1c0dde58a47e6d08a19641be`.
- Em 2026-12-05, o mantenedor aprovou o snapshot e determinou usar exclusivamente o seu parecer para iniciar a execução. A revisão independente foi dispensada para este snapshot por essa decisão. Nenhuma rodada, identidade ou parecer independente foi registrado.
- SHA-256 integral do DRAFT validado: `0d392db35d2cbbc84de3ee66cecde3577b0dbe2774f0cc252b3445c8a31dc6d2`.
- SHA-256 integral do APPROVED: `6d62331e88c5b52acb8db2c796646c758c23dde2e05ede03f723676a95a6f2c1`. A transição alterou somente status, aprovação, autor da aprovação e data. O registro externo a este plano vincula os dois snapshots.

### P0 — Caracterização da baseline

- T-01 a T-03: corpus comum em `tests/fixtures/governance_receipt_critical_cases.json`; 18 casos MCP divididos entre legado e v1, matriz de 9 entradas no Gateway e 5 conclusões representáveis pelo Runner. As entradas inválidas preservam a etapa ou a tentativa. O Runner recebe objetos tipados, sem parser YAML.
- Divergência a acompanhar em GR-16/P5: no mesmo receipt com `status` duplicado, MCP devolve rejeição e Gateway levanta `OverlayError("duplicate YAML key")` na chamada direta ao loader/adapter. A caracterização verifica a rejeição em ambas as superfícies. Não comprova ainda o contrato HTTP nem a paridade dos diagnósticos. O oráculo futuro deve observar a rota e seguir F36. O replay literal do MCP funciona nos dois protocolos, mas reordenar chaves e escapar Unicode no mesmo objeto JSON produz `receipt_replay_conflict`. No Gateway, as duas entradas válidas do corpus (Unicode literal com LF e com CRLF) produziram o mesmo digest. Registrar e isolar cada fator no oráculo futuro antes de modificar o parser.
- T-04 a T-14: os dez templates foram compilados pelo MCP real e comparados com a projeção da baseline. Prompt Synthesis e Technical Analysis também foram conduzidos até o terminal no perfil de leitura com escopo conceitual. Bug Fix e Governance Maintenance também chegaram ao terminal com receipts de materialização, revisão e mutação em workspace de teste. Bug Fix usou confirmação documental controlada pelo fixture. A projeção STRICT de Bug Fix foi caracterizada com o alvo estrutural sintético `api/getOrder`. Feature Development, Release Readiness, UI Layout e Dependency Vulnerability Remediation também chegaram ao terminal em workspaces de teste. O último usou prova de grafo e snapshot controlada, com checagem da entrega no runtime. Em Refactoring e Framework Migration, a etapa com `business_rules:extract` foi compilada, mas o MCP legou `graph_context_invalid` ao projetá-la. A asserção de caracterização mantém as duas etapas bloqueadas. Causa reproduzida: `normalizeGraphDispatch` valida o modo com um token que não aceita dois-pontos. Registrar o oráculo normativo de GR-11 em P2; o teste de baseline não contabiliza esses dois workflows como terminais.
- T-15: um verificador controlado aceita a prova sintética de grafo e o verificador de produção rejeita a mesma entrada onde não há prova física. Os testes nativos separados para referência e evidência inline passaram no Windows local. Este resultado descreve CodeGraph, não homologação da IDE.
- Os resultados foram coletados no checkout Windows sobre a árvore do merge `cd819e96739bcb3e1c0dde58a47e6d08a19641be`. A prova da implementação inclui o diff em teste e ainda precisa de SHA de entrega. Promoção de P0 depende das cadeias restantes e das suítes integrais por plataforma.

#### Triagem do gate Windows

- Execução integral local: 1.563 aprovados, 5 xfailed da baseline e 2 falhas. `test_runtime_protocol_retired` encontrou somente arquivos `__pycache__` não rastreados no checkout de trabalho. `test_sequence_guard_uses_one_atomic_marker_per_session` excedeu o timeout de 15 s sob a execução local concorrente. Em um checkout limpo da mesma árvore, com o diff P0 aplicado, os dois testes passaram. Esta rechecagem foi focada. O gate integral em checkout limpo ainda é necessário.
- Suites focadas: corpus MCP legado/v1, dez projeções, materialização/mutação em Bug Fix e Governance Maintenance, provas nativas e controlados de Graph-First, Gateway unitário e transição de Runner. A rodada final das seis cadeias documentais passou; duas registram o bloqueio esperado de GR-11.


## Revisão corretiva P0-01–P0-05 do PR #116

Baseline de produção `cd819e96739bcb3e1c0dde58a47e6d08a19641be`. HEAD da revisão que solicitou as mudanças `77dc8fbc8d03844e7522f164e125ca3147a0a6e7`. Snapshot APPROVED preservado byte a byte no blob de execução, SHA-256 `6d62331e88c5b52acb8db2c796646c758c23dde2e05ede03f723676a95a6f2c1`. O SHA corrigido, os gates e os IDs dos artefatos da rodada final ficam na [matriz de evidências do PR #116](https://github.com/jezreel8858/deep-agents-copilot/pull/116#matriz-de-evidências-p0) para vincular o commit exato sem exigir autorreferência deste arquivo.

| Finding | Correção verificável | Oráculo e limitação |
| --- | --- | --- |
| P0-01 | `tests/fixtures/governance_receipt_critical_cases.json` define 30 casos. Inclui block-style, multilinha, âncora/alias, aninhamento 24/64, 32.768/32.769 bytes UTF-8, duplicatas de plano/gate/status/veredito, Unicode e escape, CRLF e tipos incompatíveis/implícitos. | Não se inferiu um limite máximo de profundidade dos dois pontos medidos. O limite de bytes é do ingresso MCP. Reusar os oráculos de plano/delta existentes. |
| P0-02 | Os dois patches abaixo podem ser extraídos do Git e aplicados apenas a um checkout descartável. | RED do pytest registrado como falha de asserção com código 1. Casos novos tipados/lexicais caracterizam a baseline sem habilitar xfail ou aplicar o patch na suíte normal. |
| P0-03 | Comparação texto → objeto → digest → decisão pela ferramenta MCP, Hook real, Gateway unitário/rota HTTP e Runner tipado. | Stop não recebe autorização nem persiste tentativa MCP. Runner não interpreta YAML. Gateway usa seu estado de sessão. A rota HTTP usa SDK substituído e verificador controlado, com parser/callback e store reais. |
| P0-04 | Comparação da resposta de projeção e da linha SQLite integral em casos inválidos v1. Provas de negativos legítimos exercitam as transições read-only. | Em inválido, revision/digest/snapshot e tentativa permanecem idênticos. Em failed, sem avanço e com histórico da tentativa original. Em blocked, persiste suspensão sem nova reserva. |
| P0-05 | SHA e links de jobs/artefatos registrados na matriz do PR. Patches normativos e saídas RED estão versionados neste índice. | GitHub Actions guarda JUnit por 14 dias. Não se usa stdout local para homologação. Nativo CodeGraph teve provas próprias em testes W1; IDEs continuam por homologar. |

**Observações.** A recodificação por ordem de chaves e CRLF conserva o objeto e aceita replay nos MCPs legado/v1. Escapar Unicode, mantendo ordem e LF, preserva o significado JSON mas o extrator Node devolve a sequência literal `\\u...`, altera o digest e gera `receipt_replay_conflict`. O Gateway aceita as três recodificações no mesmo despacho e calcula o digest canônico do objeto efetivamente carregado. Seu loader lança `OverlayError` em duplicatas. Na rota HTTP, sintaxe YAML malformada é descartada com HTTP 200 e duplicata de veredito retorna HTTP 500; as duas entradas preservam estado de conclusão/dispatch a partir do callback. A distinção do erro HTTP e a equivalência Unicode permanecem com GR-16/P5. O corpus também isola o `yes` implícito do YAML: o Gateway o interpreta como booleano; o MCP o mantém como texto e rejeita conformance. A compatibilidade só será decidida no incremento proprietário.

### Registro dos RED futuros

| Prova | Entrada | Observado na baseline | Oráculo final | Incremento responsável |
| --- | --- | --- | --- | --- |
| Patch A / `test_compiled_business_rules_mode_is_dispatchable[ground_truth_rules_extraction-business_rules:extract]` | Template Refactoring, estágio canônico de extração | Compilado no modo correto; projeção bloqueada com `graph_context_invalid` | Candidato para o mesmo estágio e modo | GR-11/P2 |
| Patch A / `test_compiled_business_rules_mode_is_dispatchable[ground_truth_validation-business_rules:validate]` | Template Refactoring, estágio canônico de validação | Compilado no modo correto; projeção bloqueada com `graph_context_invalid` | Candidato para o mesmo estágio e modo | GR-11/P2 |
| Patch A / `test_unicode_escape_replays_same_receipt[legacy]` e `[v1]` | Mesmo recibo com Unicode literal na conclusão e escape Unicode no replay, LF e ordem constantes | `receipt_replay_conflict` | Replay histórico sem alteração de estado | GR-16/P5 |
| Patch B / `test_bound_gateway_dispatches_graph_then_rca_and_keeps_trace` | Resposta do delegado com veredito duplicado no callback da rota Graph-First | HTTP 500, sem progressão; YAML malformado retorna HTTP 200 | Tratar as duas rejeições pela fronteira HTTP sem erro 500 e sem progressão | GR-16/P5 |

Em GR-11, `normalizeGraphDispatch` em `tools/hooks/receipt_mcp.js` usa `token` ao validar `next.agent_mode`. O token genérico não aceita dois-pontos. `capabilityProperties.mode` já usa o padrão específico que aceita os dois modos. O Gate P0 preserva a caracterização. Revisar também a seleção de alternativa no ponto proprietário, que usa a mesma forma genérica.

### Custódia e recuperação

O repositório e o histórico do PR custodiam os patches legíveis, SHA-256 e saídas RED sanitizadas. Para recuperar, ler este arquivo pelo SHA apontado na matriz do PR, copiar apenas o conteúdo das cercas `diff` como UTF-8 sem BOM com LF e conferir o SHA-256 indicado. Em checkout descartável da baseline, usar `git apply --check -` e `git apply -` com os bytes do patch enviados ao stdin. Para o Patch B, passar também `--unidiff-zero` nos dois comandos. Rodar os node IDs e guardar saída com o código 1 esperado. O Patch B usa o ambiente do Gateway e os diretórios `src` do Gateway e do Runner no PYTHONPATH do checkout descartável. Nenhum patch é coletado pela suíte obrigatória.

Os JUnit da matriz do PR têm custódia do Actions durante a retenção configurada (14 dias). Recuperar com `gh run download <run-id> -n <nome-do-artefato> -D <diretório-vazio>`, mantendo run, HEAD e plataforma. Os resultados e as referências por nome/ID permanecem no PR, mesmo após expirar a janela dos arquivos. Enquanto a prova bruta for necessária à promoção, o mantenedor deve recuperar antes da expiração e armazenar no destino de evidências autorizado. A expiração de JUnit não é suprida por fixture ou parecer de homologação.

### Patch A — projeção e replay MCP

SHA-256: `ffb942f8beae2da3efb44061ba6d034aee74d10de56e9a11dd6ab8ec6345de4e`.

```diff
diff --git a/tests/operational_flow/_receipt_future_red.py b/tests/operational_flow/_receipt_future_red.py
new file mode 100644
--- /dev/null
+++ b/tests/operational_flow/_receipt_future_red.py
@@ -0,0 +1,50 @@
+import json
+
+import pytest
+
+from test_stop_hook_receipt_validator import LEITURA_VERIFICADA, _canonical_stages_only, _mcp_stdio
+
+
+@pytest.mark.parametrize(("stage", "mode"), [
+    ("ground_truth_rules_extraction", "business_rules:extract"),
+    ("ground_truth_validation", "business_rules:validate"),
+])
+def test_compiled_business_rules_mode_is_dispatchable(tmp_path, stage, mode):
+    with _mcp_stdio(tmp_path, node_setup=_canonical_stages_only(stage)) as call:
+        result = call("assess_execution_profile", {
+            "workflow": "WORKFLOW-REFACTORING", "structural": {"kind": "documentary"},
+            "evidence": LEITURA_VERIFICADA | {"mutates": True, "impacts": ["SECURITY"]},
+        })
+        assert result["pipeline"]["etapas"][0]["agent_mode"] == mode
+        reply = call("validate_step_receipt", {"trace": result["trace"], "dispatch_query": True})
+        assert reply["status"] == "candidate", reply
+        assert reply["next_dispatch"]["agent_mode"] == mode
+
+
+@pytest.mark.parametrize("lifecycle", [False, True], ids=["legacy", "v1"])
+def test_unicode_escape_replays_same_receipt(tmp_path, lifecycle):
+    with _mcp_stdio(tmp_path) as call:
+        options = {"lifecycle_version": 1, "prepare_first": True} if lifecycle else {}
+        result = call("assess_execution_profile", {
+            "workflow": "WORKFLOW-PROMPT-SYNTHESIS", "structural": {"kind": "conceptual"},
+            "evidence": LEITURA_VERIFICADA, **options,
+        })
+        trace = result["trace"]
+        envelope = result if lifecycle else call("validate_step_receipt", {"trace": trace, "dispatch_query": True})
+        row = envelope["receipt_template"] | {
+            "receipt_id": "unicode-oracle", "banner_ref": "fixture", "status": "done",
+            "verdict_from_agent": "Revisão concluída",
+        }
+        row["step_delta"]["notes_for_next_step"] = result["profile_note"]
+        args = {"trace": trace, "n": row["n"], "agent": row["agent"], "handoff_seq": row["handoff_seq"]}
+        if lifecycle:
+            args.update(step_attempt_id=envelope["step_attempt_id"], expected_state_revision=envelope["state_revision"])
+
+        def complete(escaped):
+            return call("validate_step_receipt", args | {
+                "text": "```yaml\nreceipt: " + json.dumps(row, ensure_ascii=escaped) + "\n```",
+            })
+
+        assert complete(False)["canAdvance"]
+        replay = complete(True)
+        assert replay.get("replayed") is True, replay
```

Comando executado: `python -m pytest -n 0 -q --tb=short tests/operational_flow/_receipt_future_red.py`.

Saída RED (trechos de asserção e resumo; identificadores efêmeros suprimidos), exit 1:

```text
E   AssertionError: {'trace': '<trace>', 'can_invoke': False, 'pipeline_revision': '631d13f359285795e0500437ad9a3758e1f1cfe1e1efabd4da95d937e267ab55', 'status': 'blocked', ...}
E   assert 'blocked' == 'candidate'
E   AssertionError: {'trace': '<trace>', 'can_invoke': False, 'pipeline_revision': '6753308fe17909b71b7928b51c8e28781da3cc9ed5dc4c1f930a4c9ff865796c', 'status': 'blocked', ...}
E   assert 'blocked' == 'candidate'
E   AssertionError: {'canAdvance': False, 'tracking_status': 'failed', 'reasonCode': 'receipt_replay_conflict'}
E   assert None is True
E   AssertionError: {'canAdvance': False, 'can_invoke': False, 'status': 'blocked', 'reasonCode': 'receipt_replay_conflict'}
E   assert None is True
FAILED tests/operational_flow/_receipt_future_red.py::test_compiled_business_rules_mode_is_dispatchable[ground_truth_rules_extraction-business_rules:extract]
FAILED tests/operational_flow/_receipt_future_red.py::test_compiled_business_rules_mode_is_dispatchable[ground_truth_validation-business_rules:validate]
FAILED tests/operational_flow/_receipt_future_red.py::test_unicode_escape_replays_same_receipt[legacy]
FAILED tests/operational_flow/_receipt_future_red.py::test_unicode_escape_replays_same_receipt[v1]
4 failed in 16.26s
```

### Patch B — diagnóstico HTTP no Gateway

SHA-256: `42044526bb98edd78168ff6f60b212891c43655e5622628df3450de4ac5a4755`.

```diff
diff --git a/deploy/local-chat-gateway/tests/integration/test_governance_phase5.py b/deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
--- a/deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
+++ b/deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
@@ -868 +868 @@
-    with TestClient(application) as client, patch.object(
+    with TestClient(application, raise_server_exceptions=False) as client, patch.object(
@@ -965,0 +966,19 @@
+        projections = []
+
+        async def submit_malformed_receipt(*args, **kwargs):
+            projections.append(store.get_session("bound-graph").graph_workflow)
+            await kwargs["graph_receipt"](raw_receipt)
+            return _stub_completion()
+
+        sdk.side_effect = submit_malformed_receipt
+        for raw_receipt, expected_status in [
+            ("```yaml\nreceipt: [unclosed\n```", 200),
+            ("```yaml\nreceipt:\n  verdict_from_agent: PASS\n  verdict_from_agent: FAIL\n```", 200),
+        ]:
+            response = client.post("/v1/chat/completions", json=payload, headers=headers)
+            assert response.status_code == expected_status, response.text
+            before_receipt = projections[-1]
+            assert before_receipt["trace"] == first_state["trace"]
+            assert before_receipt["completed"] == first_state["completed"]
+            assert store.get_session("bound-graph").graph_workflow == before_receipt
+
```

Comando executado: `python -m pytest -q --tb=short -c deploy/local-chat-gateway/pyproject.toml deploy/local-chat-gateway/tests/integration/test_governance_phase5.py::test_bound_gateway_dispatches_graph_then_rca_and_keeps_trace`.

Saída RED (trechos de asserção e resumo; identificadores efêmeros suprimidos), exit 1:

```text
E   AssertionError: Internal Server Error
E   assert 500 == 200
FAILED deploy\local-chat-gateway\tests\integration\test_governance_phase5.py::test_bound_gateway_dispatches_graph_then_rca_and_keeps_trace
1 failed, 1 warning in 4.43s
```


### P1 — Efeitos compilados e autoridade no Gateway

Baseline de execução: merge `6e35a84e482a63747570bcd7b42d2252fd7214e6` do PR #116 em develop. O [PR #116](https://github.com/jezreel8858/deep-agents-copilot/pull/116) registra as provas corrigidas de P0. O plano APPROVED continua apontando para o SHA-256 físico `6d62331e88c5b52acb8db2c796646c758c23dde2e05ede03f723676a95a6f2c1`.

- T-16 a T-20: a classe compilada diferencia efeitos possíveis do bit `mutates` legado. DRAFT continua materializável pelo contrato e destino registrados, apenas por preparo explícito. Resultado incerto conserva tentativa suspensa no v1. FAST retém um efeito compilado incompatível mesmo quando o bit legado é falso. Proposta de PR não recebe efeito externo por inferência; o modo administrativo reconhecido continua dependente do cliente autorizado.
- Progresso em T-94/T-95: nova classe de efeito em etapa antes tratada como leitura não herda a reserva executável. O Runner read-only nega materialização, mesmo com o bit legado falso. Esses testes provam a guarda de software, não um verificador autenticado do host.
- T-97 (Runner): uma conclusão em FAST conserva a etapa pendente quando a classe compilada implica efeito, mesmo que o bit legado de mutação esteja ausente. Classe desconhecida também impede a conclusão. A regressão reproduziu avanço indevido nos dois casos e inclui um controle read-only que avança.
- T-23/T-24: no-op de `testes_red` exige test-last do contexto técnico vinculado ao despacho; ordem ausente não satisfaz a condição. A prova React no fixture usa orçamento de conteúdo ampliado para exercitar o resolvedor e manifestos reais. A declaração de no-op é rotulada `delegate_declared`; prova de RED observado para pós-implementação permanece no ponto previsto.
- T-25–T-33 e T-98, alcance desta entrega: a autorização do Gateway preserva a atestação existente e vincula trace, etapa, destinatário, modo, despacho, digest do pipeline, efeito, alvo e revisão da sessão. O consumo compara o despacho persistido dentro da transação e preserva a aprovação reutilizável do plano para uma próxima operação autorizada. Exercitados digest alterado, revogação da atestação, troca de operador/projeto/alvo/modo/pipeline/despacho, FAST incompatível, checkpoint e mudança entre emissão e CAS. A prova documental mantém o hash integral do APPROVED quando o índice externo é atualizado e rejeita a atestação antiga após a alteração do arquivo.
- Verificação focada em Windows: 138 testes Gateway, 99 do kernel/Runner e 20 do MCP. A auditoria documental passou sem bloqueios.
- T-35 (Stop Hook): a observação de `git mv` rejeita origem ou destino fora do território, mesmo com o lado permitido declarado no receipt. O rename com ambos os caminhos no território foi aprovado. Os três casos passaram localmente no Windows. Esse teste observa o estado de Git no hook, sem atestar o efeito nativo de outro adapter.
- CI do primeiro candidato P1 (`54ec4dad9d10b80e322d5465799ca81c193b7411`): [CI Subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47556176393) passou para Gateway e Runner/evaluations nos dois sistemas. O [Routing Quality Gate](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47556176454) falhou em sete casos da mesma auditoria em Windows e Linux. O teste de moldes ainda não reconhece `effect_class` na lista de campos. O mantenedor liberou a continuidade após esse resultado. A auditoria passou a reconhecer `effect_class` e conserva a rejeição de campos desconhecidos. Esses runs antecedem a regressão específica de rename.
- CI da correção de auditoria (`772e241f004bc4d134975487698707ab4410548a`): [Routing Quality Gate](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47558418620) e [CI Subprojetos](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/47558418607) passaram em Windows e Linux. As execuções incluem os três casos de rename e antecedem a guarda T-97 na máquina de estados.
- Gateway (T-34/T-36/T-96): o fluxo AG-UI entrega o autorizador de escrita ao bridge. O host com o SDK padrão não fornece `guarded_write`, necessário para aplicar os bytes no alvo verificado. O handler recusa a aplicação nessa configuração. As provas de atestação, CAS e autorização em fixture não homologam aplicação ou observação de efeito no host.
- F33/P1 — disposição do mantenedor em 2026-12-05: prosseguir com o plano e manter a homologação nativa no VS Code e no IntelliJ pendente de validação futura, sem efeito bloqueante no P1. Registrar `HOST_LIMITATION` para essas IDEs até haver prova de aprovação autenticada e de efeito observado no host. O transporte stdio cobre apenas a sua própria fronteira. Os demais critérios de promoção do P1 seguem aplicáveis.

## Governance Receipt incremental — Entrega 1

Em 2026-12-05, o mantenedor confirmou a direção incremental (PASS, 9,9/10), revisou o plano da Estabilização (PASS_WITH_NITS, 9,8/10, sem bloqueador material) e autorizou a execução das cinco tarefas. O preflight passou no DRAFT `d3b513a6b5d885d149f53b17b37880bffc4be69409e898d6e30741b6fbe7ba4e`. Os snapshots locais da direção e da Entrega 1 aprovadas têm respectivamente SHA-256 `1a9c471c1c4ee99288dd76427d01b73fd89b729ad8c36590c4e059bc00ce7580` e `db265cc2fa6eafefc8d9b6e4b9b584fbce3fb096e9480bc7cd18674a3a108a5e`. O parecer humano fica registrado como tal. A revisão independente de agente permanece sem rodada registrada. Os planos APPROVED anteriores preservam seus bytes e o histórico; as ondas restantes cedem lugar ao roadmap incremental para trabalho futuro.

A alteração sucessora do [PR #118](https://github.com/jezreel8858/deep-agents-copilot/pull/118) parte de `446d504a3a98eb70e48b00e2ea8b32a921b558cd`. O Gateway padrão continua em `HOST_LIMITATION` para escrita de projeto. Nos despachos vinculados, a recusa da ferramenta tem precedência sobre o receipt. O Gateway emite o motivo e a etapa pendente na própria resposta AG-UI ou OpenAI, inclusive se o delegado omitir o receipt. Uma escrita obrigatória sem suporte de aplicação mantém a etapa pendente. Leitura, no-ops canônicos e declarações aceitas pelos respectivos contratos continuam disponíveis. A procedência de um efeito declarado é atribuída pelo adapter como `delegate_declared`. Território, plano, aprovação, CAS e consumo único mantêm as guardas existentes.

Evidência proporcional conforme a [política de revisão](review-policy.md). O RED na base mostrou cinco avanços indevidos e uma ausência de diagnóstico. O GREEN direcionado exercita as rotas, o handler e SQLite, incluindo ausência de operação, alegação fabricada, no-ops válidos e inválidos e replay após reabertura. O SDK e o pipeline selecionado são controlados na fixture. Os checks e o SHA exato ficam vinculados no PR sucessor. T-34/T-36/T-96 continuam parciais na fronteira nativa. A disposição F33 das IDEs conserva seu escopo próprio.

Após recusa, o operador pode encerrar a tentativa ou executar a atividade em um host autorizado, respeitando seus gates. Retomada entre hosts depende de um contrato já existente. Para rollback, suspender o uso da rota vinculada em etapas que exigem escrita, reverter apenas o sucessor e verificar leitura e no-op com SQLite e histórico preservados.


## Governance Receipt incremental — entrega final unificada

O mantenedor autorizou as sete microtarefas em 2026-12-05 (PASS_WITH_NITS, 9,8/10, sem bloqueadores materiais). O preflight canônico passou no DRAFT `efb30c35d4bc16e71324dc65e9db3eb609c8638d437713c89e291a5bdce482eb`. O snapshot local aprovado tem SHA-256 `a7ac906118b3e1860344fdde7a482b86cdf746d8bc4dc910229e63e826b40984`. Os planos aprovados anteriores preservam os bytes. O parecer é humano e nenhuma rodada independente foi registrada.

| Área | Prova na base `f2c8286` e resultado da correção |
| --- | --- |
| GR-11 · despacho | O Patch A de P0 reproduziu os dois modos bloqueados. O MCP passou a aplicar o padrão existente de capability ao despacho principal e à alternativa. Os casos dirigidos exercitam legado e v1. Refactoring e Framework Migration alcançaram o terminal nas cadeias documentais com provedor e snapshot controlados. |
| GR-13 · piso de risco | Em legado, o classificador controlado produziu HIGH/STRICT, uma indisponibilidade trouxe UNKNOWN/STRICT e a recuperação caía para LOW/FAST. O MCP conserva em memória a última assessment utilizável durante a indisponibilidade sob lock e entrega ao mesmo classificador quando ele volta. As seis regressões de guardas e negativas já passaram na base. Nenhuma mudança adicional de status, transição ou perfil foi introduzida. |
| GR-10/16/17/20 · replay | O Patch A reproduziu o conflito Unicode nos dois protocolos. A equivalência de replay normaliza escapes apenas no veredito em prosa. A comparação conserva barras literais e os demais campos. O digest original permanece disponível para reenvio histórico e rollback, com digest semântico opcional na conclusão existente quando há escape. A prova v1 entre a versão antiga e a candidata aceitou o receipt original nos dois sentidos, rejeitou conteúdo diferente e conservou a linha SQLite integral. A recuperação segue o [runbook](governance-receipt-runbook.md). |
| GR-16 · Gateway | O Patch B reproduziu HTTP 500 para veredito duplicado. A fronteira de receipt trata o erro de duplicata do loader como rejeição controlada. A regressão HTTP preserva trace, despacho e concluídos. A escrita recusada da Entrega 1 segue pendente com diagnóstico do host. |
| GR-23 · custo | Smoke `technical-phases`, Node 24.15.0 no Windows, 1 amostra por repetição e 3 repetições, com instrumentação existente. Comparação `f2c82862c9e495c6550485037f7c93abcd50ac07` → `c275c8900b8980fd35c9574fda625e883ed038a2`. Os dois lados tiveram 33 chamadas bem-sucedidas, 78 subprocessos Python, 7.992 bytes de entrada e 539.805 bytes de saída. P50 de `assess` medido em 2.512/1.348 ms e de `warm_parecer` em 1.789/1.207 ms, com variação local e três observações por caso. Sem otimização adicional ou alegação de economia de tokens. A fixture `transitions` já interrompia na base com `prompt_lifecycle/complete: unexpected_result`. O smoke alternativo cobre apenas fases técnicas. |

O CI aplicável e seu SHA estão vinculados ao PR da entrega. F33 e a `HOST_LIMITATION` do Gateway preservam as disposições anteriores. Para rollback, reverter o PR e manter SQLite e histórico. Reenviar o receipt original às versões anteriores. Se houver efeito incerto, reconciliar ou manter a tentativa suspensa antes de reexecutar.
