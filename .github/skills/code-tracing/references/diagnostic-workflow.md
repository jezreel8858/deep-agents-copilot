# Diagnóstico de falhas

Entradas: comportamento esperado e observado, alvo, ambiente e evidência disponível. A saída registra reprodução, logs ou estados observáveis, hipótese, experimento de confirmação e confiança.

1. Defina a menor reprodução segura, as condições e o resultado observado. Se a reprodução não estiver disponível, explicite a lacuna.
2. Reúna logs e transições do grafo quando pertinentes. Use o CodeGraph para encadear símbolos e dependências conforme as regras de delegação do chamador.
3. Localize o primeiro ponto de divergência. Formule uma hipótese capaz de explicar os sintomas e indique uma observação que possa refutá-la.
4. Execute a verificação permitida ou especifique o teste confirmatório para o executor autorizado. Distinga observação de inferência no relatório.
5. Entregue a evidência ao fluxo de origem. O triage decide severidade e blast radius. O debugger aprofunda hipóteses e sugere verificação. A validação independente em runtime fica com o verifier.
