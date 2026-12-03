---
name: python-backend-patterns
description: "Aplicar padrões Python por módulo, versão e framework comprovados. Use quando o manifesto confirmar um módulo Python. Não use quando o framework ou módulo for apenas presumido."
triggers: ["Aplicar padrões Python por módulo"]
---

# python-backend-patterns

## Quando Usar

- Use quando o manifesto confirmar um módulo Python.

## Quando NÃO Usar

- Não use quando o framework ou módulo for apenas presumido.

## Diretrizes — Decisões por módulo


- Determine versão e dependências pelas fontes do ambiente. Use tipagem onde clarifica contrato, context managers para recursos e exceções com causa preservada. Em código assíncrono, respeite cancelamento e isole bloqueios.
- Identifique o framework existente antes de adotar seus recursos. Valide interfaces, persistência e dados sensíveis no limite correto. Use a configuração de pytest ou runner efetivo para comportamento e integração.

[Adapter Python](../../instructions/python-backend.instructions.md)

## Checklist

- [ ] A versão de runtime e o runner foram confirmados.

## Referências

- [Procedimento relacionado](../../instructions/python-backend.instructions.md)
