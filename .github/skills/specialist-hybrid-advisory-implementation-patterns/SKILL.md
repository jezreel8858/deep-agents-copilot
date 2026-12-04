---
name: specialist-hybrid-advisory-implementation-patterns
description: "Alias histórico para resolução de contexto e acesso a templates de planos preservados. Use quando for necessário consultar um template histórico preservado. Não use quando for necessário resolver contexto técnico atual."
triggers: []
---

# Referências históricas de planejamento

## Quando Usar

- Use quando for necessário consultar um template histórico preservado.

## Quando NÃO Usar

- Não use quando for necessário resolver contexto técnico atual.

## Diretrizes

Use [technical-context-resolution](../technical-context-resolution/SKILL.md) para ativação por módulo, papel e fase. Os templates e rubricas em [references](references/) permanecem disponíveis para os consumidores históricos. A ordem de testes vem do workflow e do manifesto confirmado para o módulo.

## Checklist

- [ ] Valide o Formato de Saída CommonMark-safe pelo template e preserve a ordem de testes aprovada.

## Referências

- [Procedimento relacionado](../technical-context-resolution/SKILL.md)
