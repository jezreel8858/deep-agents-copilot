---
name: ejb-backend-patterns
description: "Evoluir módulos EJB respeitando container, transações, concorrência e compatibilidade Java EE/Jakarta EE. Use quando o binding e o manifesto confirmarem módulo EJB. Não use quando o módulo Java não usar EJB."
triggers: ["Evoluir módulos EJB respeitando container"]
---

# ejb-backend-patterns

## Quando Usar

- Use quando o binding e o manifesto confirmarem módulo EJB.

## Quando NÃO Usar

- Não use quando o módulo Java não usar EJB.

## Diretrizes — Decisões por módulo


- Confirme empacotamento, versão da API e application server. Preserve ciclo de vida administrado, contratos de lookup/injeção, pooling e controle declarativo de transações e principal.
- Verifique persistência e concorrência com testes executados no container quando a semântica depender dele. Empregue mudança incremental quando a migração de namespace ou servidor afetar consumidores.

## Checklist

- [ ] O teste respeita o container e a semântica de transação.

## Referências

- [Procedimento relacionado](../java-jdk-backend-governance/SKILL.md)
