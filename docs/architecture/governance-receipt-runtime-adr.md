# Gateway e MCP — execução da política do Governance Receipt

## Decisão

Usar um único subprocesso Python para avaliação, compilação e primeira projeção quando a operação entra pelo novo lifecycle sem binding ou histórico. A política continua em `execution_profile.py` e `graph_policy.py`. O caminho tradicional permanece para clientes legados, reavaliação, preflight e operações com outras dependências. A decisão não muda os gates e permissões do host.

| Alternativa | Evidência e decisão |
| --- | --- |
| A. Subprocessos separados | Referência do checkout `16ae39b`: três inicializações na avaliação de Prompt Synthesis e uma por consulta de despacho. O caminho legado continua disponível. |
| B. Um subprocesso por operação inicial elegível | Uma inicialização para avaliação, compilação e projeção. Consultas conceituais sem dependências mutáveis reutilizam a projeção com chave de versão e limite de memória. O teste stdio valida a contagem de processos. |
| C. Worker persistente | Permanece condicionado a uma comparação controlada que evidencie a meta de ganho sobre B e justifique fila, cancelamento, shutdown e restart. As amostras locais disponíveis não cobrem a cauda de produção ou todas as classes para selecionar C. |

A seleção de B reduz fronteiras no caminho medido. Não extrapolar para classificação consultiva, Graph-First pesado, persistência sob contenção ou tempo total de host. Os resultados iniciais e as limitações estão no [benchmark de referência](governance-receipt-baseline.md). A comparação final de qualquer worker deve usar o mesmo corpus, reportar sucesso/timeout e verificar paridade de decisões e recuperação.

## Revisão da decisão no PR #114

A comparação agora chama as operações reais de preparação, conclusão, preparo seguinte e replay em ambos os lados. A consulta atendida pelo cache não entra como tempo de preparação. O relatório discrimina chamadas por workflow, subprocessos, tempo instrumentado em SQLite, payload, RSS amostrado do Node e taxa de respostas aceitas. Replay histórico preserva a conclusão e não devolve a reserva seguinte.

As diferenças de p50 observadas na coleta anterior de Q&A, avaliação e partida a frio são hipóteses a repetir, não causalidade estabelecida. O ensaio direcionado não isola custo de hooks, variação do host, GC e pressão concorrente. A coleta ampla excedeu o orçamento da execução local. Comparações de throughput e cauda em workloads Graph-First, habilidades em múltiplas fases e runtimes distintos continuam necessárias antes de adjudicar o cutover. Mantemos B onde o corpus demonstra equivalência e redução de subprocessos. C permanece condicional aos critérios da ADR.

## Revisão complementar do PR #114

A consolidação une a validação do receipt e a próxima projeção em um subprocesso nas conclusões sem observação estrutural a recompilar. Os demais caminhos continuam usando a política validada e a revalidação apropriada. A série de 32 conclusões confirma a redução de 48 para 32 subprocessos frente a `5169c51`, mas o p50 do workflow total aumentou nessa comparação. Os picos e quantis da [amostra](governance-receipt-baseline.md#revisão-complementar--conclusão-consolidada) não substituem os regimes e os budgets aprovados. Não foi estabelecida causalidade para a variação em Q&A, Assess ou partida a frio. O worker permanece condicionado aos critérios da ADR e o cutover segue pendente.
