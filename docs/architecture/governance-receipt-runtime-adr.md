# Gateway e MCP — execução da política do Governance Receipt

## Decisão

Usar um único subprocesso Python para avaliação, compilação e primeira projeção quando a operação entra pelo novo lifecycle sem binding ou histórico. A política continua em `execution_profile.py` e `graph_policy.py`. O caminho tradicional permanece para clientes legados, reavaliação, preflight e operações com outras dependências. A decisão não muda os gates e permissões do host.

| Alternativa | Evidência e decisão |
| --- | --- |
| A. Subprocessos separados | Referência do checkout `16ae39b`: três inicializações na avaliação de Prompt Synthesis e uma por consulta de despacho. O caminho legado continua disponível. |
| B. Um subprocesso por operação inicial elegível | Uma inicialização para avaliação, compilação e projeção. Consultas conceituais sem dependências mutáveis reutilizam a projeção com chave de versão e limite de memória. O teste stdio valida a contagem de processos. |
| C. Worker persistente | Permanece condicionado a uma comparação controlada que evidencie a meta de ganho sobre B e justifique fila, cancelamento, shutdown e restart. As amostras locais disponíveis não cobrem a cauda de produção ou todas as classes para selecionar C. |

A seleção de B reduz fronteiras no caminho medido. Não extrapolar para classificação consultiva, Graph-First pesado, persistência sob contenção ou tempo total de host. Os resultados iniciais e as limitações estão no [benchmark de referência](governance-receipt-baseline.md). A comparação final de qualquer worker deve usar o mesmo corpus, reportar sucesso/timeout e verificar paridade de decisões e recuperação.
