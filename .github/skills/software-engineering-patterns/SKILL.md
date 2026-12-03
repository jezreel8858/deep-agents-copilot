---
name: software-engineering-patterns
description: "Implementar alterações de produção simples, compatíveis e verificáveis, preservando contratos e regras de negócio. Use quando houver implementação de produção aprovada. Não use quando a ação pertencer à autoria exclusiva de testes."
triggers: ["Implementar alterações de produção simples"]
---

# software-engineering-patterns

## Quando Usar

- Use quando houver implementação de produção aprovada.

## Quando NÃO Usar

- Não use quando a ação pertencer à autoria exclusiva de testes.

## Diretrizes — Procedimento de implementação


- Mapeie entradas, consumidores, efeitos, invariantes e casos de falha. Compare assinaturas e comportamento do caminho normal antes de alterar chamadas, persistência ou concorrência.
- Escolha a menor mudança que preserve coesão e fronteiras. Use composição, tipos, nulabilidade, imutabilidade e dependências existentes onde reduzirem risco concreto. Justifique abstrações e novas dependências por casos reais.
- Valide entradas nas fronteiras, preserve autorização, dados sensíveis e causa dos erros. Em operações com recursos ou retries, verifique fechamento, atomicidade e idempotência quando necessária. Evite silenciar falhas ou aceitar estados inválidos.
- Revise diff, compatibilidade com versões, lint, build, tipos, propriedades funcionais e uso de recursos conforme risco. Execute testes existentes conforme o workflow e encaminhe autoria de testes ao papel responsável.
- Exemplo: preserve a exceção original ao traduzi-la em erro de domínio; devolver sucesso vazio mascararia a falha. Justifique opção, riscos e resultado verificável no handoff.

[Conformidade](../plan-conformance-patterns/SKILL.md) · [Verificação](../verification-before-completion/SKILL.md)

## Checklist

- [ ] Contratos e caminho normal foram verificados.

## Referências

- [Procedimento detalhado](references/decisoes-e-verificacao.md)

- [Procedimento relacionado](../verification-before-completion/SKILL.md)
