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

## Decisão de implementação após a campanha do PR #114

**Manter B na implementação.** A implementação aprovada reduz a quantidade de processos na avaliação e permite reserva inicial e projeção da etapa seguinte pelo mesmo contrato. Na comparação consultiva de 500 avaliações por lado, B preservou 100% de sucesso e entregou 104,4% do throughput da referência. Essa coleta consultiva mede o caminho tradicional que continua suportado. O cold p95 ficou em +5,6% e o p99 em +73,9%, acima do limite de +10%. O init observado fez zero subprocessos e zero trabalho SQLite instrumentado. A rechecagem fria sem probe e com ordem invertida não mostrou o aumento do p99. No primeiro par de 100 workflows ordinários, o p95 de Complete final caiu de 1158,5 para 617,2 ms, com a mesma contagem de subprocessos no Complete final. As medições ainda não isolam o efeito de ordem, do probe e da variação do host. [Resultados e reprodução](governance-receipt-baseline.md#campanha-de-fechamento-do-pr-114).

**C segue condicional.** Um experimento com worker só se justifica se os regimes equivalentes mostrarem que startups repetidos respondem por um desvio material que a alternativa pode resolver nos termos desta ADR. A cauda fria observada não demonstra essa condição. Preservar B também evita incorporar fila, cancelamento e recuperação de worker sem esse ganho demonstrado.

**Cutover pendente.** A decisão de implementação preserva compatibilidade e guardrails. A autorização do cutover depende de resolver o desvio ou de um parecer explícito nos termos do plano, completar o corpus e confirmar a compatibilidade e a retenção nos hosts aplicáveis.
