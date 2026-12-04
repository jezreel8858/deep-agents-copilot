---
name: struts-backend-patterns
description: "Evoluir módulos Struts com fronteiras MVC e compatibilidade de versão verificadas. Use quando o módulo confirmar Struts e sua versão. Não use quando o código Java pertencer a outro framework."
triggers: ["Evoluir módulos Struts com fronteiras MVC e compatibilidade de versão verificadas"]
---

# struts-backend-patterns

## Quando Usar

- Use quando o módulo confirmar Struts e sua versão.

## Quando NÃO Usar

- Não use quando o código Java pertencer a outro framework.

## Diretrizes — Decisões por módulo


- Confirme a versão antes de alterar actions, interceptors e value stack. Mantenha validação na fronteira, regras de negócio fora da camada de entrada e tratamento consistente de erros.
- Verifique binding de parâmetros e saídas com os controles do projeto. Teste roteamento, validação e fronteiras da action pela configuração real. Planeje modernização em incrementos compatíveis.

## Checklist

- [ ] Actions e interceptors preservam o contrato verificável.

## Referências

- [Procedimento relacionado](../java-jdk-backend-governance/SKILL.md)
