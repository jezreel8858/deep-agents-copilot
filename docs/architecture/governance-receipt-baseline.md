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
