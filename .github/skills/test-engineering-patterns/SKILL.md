---
name: test-engineering-patterns
description: "Projetar testes comportamentais determinísticos, proporcionais ao risco e capazes de detectar regressões reais. Use quando houver desenho, implementação ou avaliação de testes. Não use quando o pedido exigir alteração indevida de produção."
triggers: ["Projetar testes comportamentais determinísticos"]
---

# test-engineering-patterns

## Quando Usar

- Use quando houver desenho, implementação ou avaliação de testes.

## Quando NÃO Usar

- Não use quando o pedido exigir alteração indevida de produção.

## Diretrizes — Procedimento de testes


- Derive casos de requisitos, contratos, invariantes e riscos. Use partições, limites e negativos; selecione nível unitário, integração, componente ou E2E com menor custo que observe o comportamento.
- Estruture preparação, ação e asserção explícita. Controle relógio, aleatoriedade, dados, recursos e concorrência; use dublês nas fronteiras. Um teste de fallback deve provar a chamada ao destino correto e a ausência do efeito proibido, além do resultado retornado.
- Respeite runner e ordem aprovados. Em caracterização ou regressão, demonstre sensibilidade ao defeito com execução controlada. Use property/mutation testing e testes de migração/rollback quando proporcionais.
- Classifique produção, teste, flakiness, infraestrutura, configuração, versão, dados/fixtures, integração, observabilidade e pré-requisito. Investigue causa antes de modificar asserts/snapshots. Escale defeitos de produção e respeite R-053.
- Registre comando, status, cenário, evidência e cobertura de riscos. Proteja dados de teste.

[Cobertura](../test-coverage-governance/SKILL.md) · [Backend](../test-implementation-backend/SKILL.md) · [Frontend](../test-implementation-frontend/SKILL.md)

## Checklist

- [ ] Asserções detectam a regressão e o runner foi verificado.

## Referências

- [Procedimento detalhado](references/desenho-e-sensibilidade.md)

- [Procedimento relacionado](../test-coverage-governance/SKILL.md)
