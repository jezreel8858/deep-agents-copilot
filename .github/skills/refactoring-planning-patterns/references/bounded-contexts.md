# Mapeamento de bounded contexts

Use na análise consultiva de código existente. A saída é um mapa de fronteiras candidatas. A coleta estrutural segue R-045.

1. Colete módulo, imports, dependências e ciclos com o responsável por CodeGraph. Registre a revisão e a cobertura da coleta. Se faltar um insumo obrigatório, sinalize o bloqueio conforme o workflow.
2. Classifique evidências de vocabulário por domínio. Distinga linguagem do negócio de camadas como controllers, repositories e serviços. Para uma fronteira incerta, registre a hipótese, a evidência que falta e a pergunta de esclarecimento.
3. Identifique dependências cruzadas, acesso a entidades internas e classes que misturam responsabilidades. Informe os caminhos ou símbolos e o acoplamento observado.
4. Entregue uma tabela com contexto candidato, termos, módulos, fronteiras invadidas, evidência e confiança. Separe a recomendação de avaliação de arquitetura da autorização para executar.

O agente selecionado pelo workflow conserva seu contrato de ferramentas. Sem autoridade para esclarecer o escopo ou obter o grafo, devolva a pendência ao ponto de entrada responsável.
