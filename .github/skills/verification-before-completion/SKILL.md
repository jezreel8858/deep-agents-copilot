---
name: verification-before-completion
description: "Define como reunir evidência atual para concluir mudanças de software. Use quando for declarar uma correção concluída, testes aprovados ou uma entrega pronta para revisão. Não use para substituir a estratégia de testes ou aprovar integração."
tier: 2
category: quality
triggers:
  - "validar antes de concluir"
  - "confirmar que os testes passaram"
  - "preparar entrega para revisão"
tools: []
adapted_from: "obra/superpowers/skills/verification-before-completion"
source_url: "https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/verification-before-completion"
source_license: "MIT"
adaptation_notes: "Adaptada para o fluxo de evidências, recibos e aprovações do projeto, com comandos escolhidos pelo módulo."
---

# Verificação antes de concluir

## Quando usar

Antes de afirmar que uma mudança funciona, que um teste passou ou que o diff está pronto para revisão, obtenha evidência para a afirmação no estado atual da entrega. Use [plan-conformance-patterns](../plan-conformance-patterns/SKILL.md) para aderência ao plano e [test-coverage-governance](../test-coverage-governance/SKILL.md) para selecionar cobertura por risco.

## Procedimento

1. Liste as afirmações necessárias e associe cada uma a uma verificação. Para uma correção, inclua a reprodução ou o teste de regressão. Para uma declaração sobre o build completo, inclua o build relevante.
2. Use o comando de validação do módulo com o ambiente, runner e parâmetros adequados. Aplique [terminal-governance](../terminal-governance/SKILL.md) e mantenha o escopo e a ordem de validação do workflow aprovado.
3. Leia o código de saída e o resumo. Confira o que realmente executou, as falhas e os casos pulados. Em monorepos, registre quais módulos foram cobertos.
4. Registre módulo, comando, resultado e revisão ou estado do diff. Quando houver recibo de etapa, use os campos existentes em [agent-contracts](../agent-contracts/SKILL.md).
5. Se o código, a configuração ou o ambiente relevante mudou depois da coleta, atualize a evidência afetada. Quando a verificação estiver bloqueada, indique o motivo e o resultado parcial que é possível demonstrar.

## Limites

Resultados de etapas anteriores podem ser reaproveitados quando correspondem ao mesmo estado relevante e o recibo identifica comando e resultado. Preserve a autoria de testes do workflow, os gates de revisão e a aprovação humana. Use esta verificação para sustentar a decisão de status da etapa.

Consulte [o mapa de compatibilidade do Superpowers](references/superpowers-compatibility.md) para localizar as demais práticas no catálogo local. A adaptação mantém a [licença MIT](references/LICENSE.superpowers).

## Procedimentos sob demanda

- [Autorrevisao](references/autorrevisao.md) — Preservar reflexão opcional e link ao plano; mover qualquer regra do parecer independente para plan-conformance-patterns, com fonte única.
