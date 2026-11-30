# Consolidar agentes de entrega por papel

## Decisão

Adotar três agentes de entrega no catálogo raiz, mantendo os agentes transversais. A intenção seleciona o papel e o escopo identifica o projeto, as stacks e as práticas técnicas. Em mudanças que atravessam stacks, registrar arquivos e validações por módulo em um único plano, sem criar delegações apenas para repetir a identificação de contexto.

## Skills

| Papel | Reuso | Ajuste |
|---|---|---|
| arch-advisor | specialist-hybrid-advisory-implementation-patterns, design-pattern-selection-patterns, integration-contract-analysis e agent-contracts | Seleção de adapters por arquivo e contrato de entrega do plano ao materializador |
| developer | efficient-batch-code-modification, code-tracing, plan-conformance-patterns e skills de implementação existentes | Vincular as skills ao módulo e preservar a separação entre código de produção e autoria de testes |
| test-engineer | test-coverage-governance, test-implementation-frontend, test-implementation-backend e skills dos runners existentes | Identificar runner por configuração, preservar a ordem do workflow e isolar casos que demandem integração ou navegador |

Estender a skill de especialistas existente para resolver contexto por papel. Manter receitas específicas nos adapters e skills existentes. Preservar práticas de Oracle e Informix junto ao contexto de banco de dados. Criar uma nova skill somente se surgir uma lacuna técnica reutilizável sem destino existente.

## Migração

1. Registrar os três papéis, permissões, modelos e contratos de saída no catálogo raiz. Preservar análise somente leitura, R-064/R-065, limites de mutação e de retries.
2. Substituir routers e aliases de stack por destinos explícitos no grafo, workflows e casos de avaliação. Tratar testes isolados, mudanças multi-stack, ausência de binding e planos de sessões anteriores.
3. Sincronizar consumidores do catálogo e artefatos derivados, incluindo perfis de modelos, A2A, exportação, documentação ativa e gateway. Preservar os registros históricos.
4. Substituir verificações dependentes da topologia antiga por invariantes dos três papéis e executar as suítes de governança, roteamento, runner e gateway. Comparar resultados com a linha de base.
5. Abrir PR para develop com os resultados, decisões de compatibilidade e riscos remanescentes.

## Critérios de aceite

- Nenhum router de stack ou agente de stack permanece registrado ou despachável.
- Arquitetura conserva o gate de materialização e a aprovação humana anterior à execução.
- Developer altera somente código de produção permitido, e test-engineer conserva a autoria dos testes.
- A ordem de testes definida pelo workflow continua explícita e verificável. A seleção de contexto usa evidências do workspace e sinaliza ambiguidade.
- Catálogo, grafo, AgentCards, exportação e testes descrevem a mesma topologia.
## Alternativas avaliadas

- Manter um router por stack reduziria a alteração inicial, mas preservaria a duplicação de catálogo, os saltos de delegação e o custo para habilitar uma nova stack.
- Um único agente para análise, produção e testes reduziria ainda mais o catálogo, porém enfraqueceria a fronteira de escrita, a autoria independente de testes e o controle de avanço por recibo.
- A divisão recomendada mantém três perfis de permissão. O custo adicional é validar a resolução de contexto em monorepos, especialmente quando a mesma linguagem tem mais de um framework ou runner.

## Validação antes de solicitar merge

- Comparar a suíte ampla da branch com a linha de base e revisar cada teste atrelado a um agente removido. Mover as verificações de comportamento para um papel, adapter ou skill de destino. Retirar somente expectativas que exigiam a topologia substituída.
- Executar trajetórias para backend TDD, frontend test-last, teste isolado, correção com reprodução, alteração em dois módulos, migração de framework, revisão NEEDS_REVISION e sessão retomada com um ID antigo.
- Confirmar seleção de runner por módulo e validar bundles Copilot, Claude Code e Cursor com as referências locais.
- Verificar gateway, hub de agent cards, perfis de modelo e leitura dos checkpoints que antecedem a migração. Um plano antigo deve exigir revalidação se mudar escopo ou autorização de escrita.
- Publicar a branch e abrir PR com base em develop após verificar as regressões da migração.
