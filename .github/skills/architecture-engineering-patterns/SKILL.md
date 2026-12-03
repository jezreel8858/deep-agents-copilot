---
name: architecture-engineering-patterns
description: "Fundamentar decisões de arquitetura read-only e produzir planos proporcionais, verificáveis e reversíveis. Use quando houver decisão ou planejamento técnico read-only. Não use quando a ação solicitada for editar a implementação."
triggers: ["Fundamentar decisões de arquitetura read-only e produzir planos proporcionais"]
---

# architecture-engineering-patterns

## Quando Usar

- Use quando houver decisão ou planejamento técnico read-only.

## Quando NÃO Usar

- Não use quando a ação solicitada for editar a implementação.

## Diretrizes — Procedimento de decisão


- Delimite problema, invariantes, módulos, versões, consumidores e requisitos de qualidade. Separe fatos, inferências e hipóteses. Consuma evidência Graph-First autorizada.
- Avalie a alternativa mais simples, inclusive mudança localizada, em relação a fronteiras, dependências, contratos, consistência, concorrência, resiliência, performance, segurança, observabilidade e operação. Explique trade-offs relevantes. Use ADR para decisões duráveis.
- Registre impacto, riscos, passos de migração, validação e reversão. Cada microtarefa precisa de módulo, responsável, dependências, arquivos autorizáveis, comando, evidência e rollback quando aplicável.
- Exemplo: alteração aditiva de contrato pode evitar migração coordenada. Compare com incompatibilidade assumida e explique a estratégia verificável de transição.
- Encaminhe o plano ao fluxo de materialização e revisão. Pare quando faltar evidência que altere a decisão.

[Rubrica compartilhada](../specialist-hybrid-advisory-implementation-patterns/references/shared-architecture-rubric.md) · [Contratos de integração](../integration-contract-analysis/SKILL.md)

## Checklist

- [ ] A decisão tem fonte, alternativas, validação e reversão.

## Referências

- [Procedimento detalhado](references/decisoes-e-reversibilidade.md)

- [Procedimento relacionado](../design-pattern-selection-patterns/SKILL.md)
