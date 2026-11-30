# Execução em lote de governança

Entradas obrigatórias: objetivo, agente responsável, artefatos-alvo, regras aplicáveis e aprovação quando exigida. O chamador aplica sua própria allowlist e as etapas exclusivas do workflow.

1. Confirme o gate e a permissão territorial. A Factory mantém pesquisa prévia, R-067 e limites de criação. O Maintainer valida o plano aprovado e o preflight Schema v2.
2. Enumere fontes, consumidores ativos, índices e validações. Agrupe a inspeção inicial e confronte o impacto com os arquivos autorizados.
3. Prepare a alteração em memória e valide âncoras. Aplique o lote em um processo de Context Mode quando disponível ou agrupe edições no fallback autorizado. Confira o diff contra o escopo aprovado.
4. Agrupe a verificação de sintaxe e diagnósticos, paridade entre catálogo e consumidores, referências e invariantes aplicáveis. Encaminhe código Python e testes fora do território ao executor autorizado.
5. Registre arquivos, resultados, pendências e handoff no recibo da etapa. Se um arquivo necessário estiver fora do plano, devolva a evidência ao roteador.
