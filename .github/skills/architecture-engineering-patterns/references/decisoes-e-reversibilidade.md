# Decisões de arquitetura e reversibilidade

1. Escreva o cenário de atributo de qualidade com estímulo, fonte, condição, resposta esperada e medida. Separe o que o grafo confirmou do que ainda depende de evidência. Fixe a versão e o contrato que limitam as alternativas.
2. Compare manter, corrigir localmente e alterar a fronteira quando forem opções reais. Registre em ADR a decisão, condições que a invalidam, trade-offs e impacto operacional. Justifique um novo componente por um requisito demonstrado de coesão, isolamento, escalabilidade ou segurança.
3. Para contratos, inventarie produtores, consumidores, versões e janela de compatibilidade. Planeje mudanças aditivas antes de retirar campos ou rotas. Descreva limite transacional, consistência esperada, concorrência e efeito de falha parcial. Se houver retry, determine idempotência, tempo máximo e sinal de falha operacional.
4. Defina ameaça e observabilidade na fronteira, inclusive quem pode operar e onde aparecem falhas. Relacione logs, métricas e traces sem dados sensíveis. Use teste de contrato ou fault injection controlada que observe a invariante e a recuperação.
5. Ordene migração e verificação em etapas indivisíveis. Registre critério de promoção, sinais de rollback e dados que exigem roll-forward. Se rollback envolver consumidores antigos, caracterize o estado antes de iniciar. Rejeite design caro que apenas antecipa demanda hipotética.

**Exemplo.** Para evoluir uma API acoplada a migração de schema, comece adicionando o campo e mantendo leitores antigos. Verifique ambos os consumidores antes de remover compatibilidade. Introduzir duas plataformas para uma única incompatibilidade deve exigir uma condição de qualidade que a sequência incremental não atenda.

Consulte [contratos](../../integration-contract-analysis/SKILL.md), [migração](../../refactoring-planning-patterns/SKILL.md) e [seleção de padrões](../../design-pattern-selection-patterns/SKILL.md).
