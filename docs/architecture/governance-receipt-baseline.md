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
