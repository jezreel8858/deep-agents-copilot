# Desenho, determinismo e sensibilidade ao defeito

1. Converta os riscos em cenários verificáveis. Para intervalos, use uma partição válida, uma inválida e os limites imediatamente dentro e fora. Especifique a condição inicial, a ação e a observação que muda se houver defeito.
2. Prefira teste unitário para regra pura, integração para persistência/contrato, componente para interação local e E2E para percurso crítico que depende de várias fronteiras reais. Caso o custo ou a observabilidade impeça uma camada, registre qual risco continua descoberto.
3. Use AAA para separar preparação, ação e asserções. Aplique FIRST: rápido para a camada, independente, repetível, autoverificável e no momento adequado ao workflow. Fixe relógio, semente e entradas e use fixtures com restauração explícita. Prefira o dublê mais simples e mantenha real a regra que está sob teste.
4. Prove sensibilidade aguardando a falha no caso conhecido ou introduzindo, em fixture descartável, uma variação que deveria mudar o resultado. Um falso positivo comum é a asserção de status que deixa de verificar autorização ou o efeito no banco. Use mutation testing para regras de alto risco quando disponível e property testing para invariantes com bom oráculo e entradas variadas.
5. Diante de flakiness, colete a primeira falha e compare ordem, tempo, rede e dados. Reproduza com a mesma semente e isolamento antes de classificar. Retries servem para diagnóstico com evidência; não promovem um teste instável. Em snapshots, revise a alteração observável antes de atualizar.
6. Mantenha asserções de contrato durante correções. Exija resultado e ausência do efeito indevido nos negativos. Evite tolerâncias arbitrárias, desligar casos ou contar execução de linhas sem verificar comportamento.

**Exemplo.** Para cancelamento, verifique que a resposta é de cancelamento e que nenhuma persistência posterior acontece. Substitua o relógio ou scheduler na fronteira. Um sleep seguido de “não lançou exceção” não distingue implementação correta de corrida.

Consulte [cobertura](../../test-coverage-governance/SKILL.md) e os procedimentos [backend](../../test-implementation-backend/SKILL.md) e [frontend](../../test-implementation-frontend/SKILL.md) para o runner confirmado.
