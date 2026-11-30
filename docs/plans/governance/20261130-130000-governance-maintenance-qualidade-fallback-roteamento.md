---
status: APPROVED
approved: true
approved_by: usuário
approved_at: "2026-11-30"
author: Codex
author_ref: Codex
plan_type: governance
created_at: "2026-11-30"
session_id: sess-evolucao-estabilizacao-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-evolucao-estabilizacao-20261130
parent_plan_ref: docs/plans/governance/20261130-110000-governance-maintenance-avaliacao-fase-f.md
related-planning-doc: docs/plans/governance/20261130-110000-governance-maintenance-avaliacao-fase-f.md
review_tier1: PASS
review_verdict: PASS_WITH_NITS
review_mode: direct_review_approved_by_user
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: Codex
allowed_files:
  - docs/plans/governance/20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md
  - docs/plans/implementation/20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md
---

# Qualidade do roteamento em pedidos que caem no fallback

O [recibo da Fase F](../implementation/20261130-110000-governance-maintenance-avaliacao-fase-f.md) mediu 4/11 acertos. A [correção de deriva](../implementation/20261130-120000-bug-fix-deriva-tech-solution-architect.md) eliminou a falha crítica da amostra e preservou esse total. A PR #72 foi mesclada em `develop` no commit `fa3212f7af55a9835bd3597b3dda4baa87f313ae`, e os dois workflows disparados pelo merge concluíram com sucesso.

## Diagnóstico

| Caso | Score | Resultado |
| --- | --- | --- |
| Bug em Python | 0,273 | Fallback |
| Feature em React | 0,000 | Fallback |
| Refatoração em Spring Boot | 0,167 | Fallback |
| Planejamento em Angular | 0,250 | Fallback |
| Revisão em EJB | 0,333 | Fallback |
| Desempenho em Spring Reactive | 0,333 | Fallback |
| Regras de negócio em banco de dados | 0,200 | Fallback |

A pontuação atual é a fração de palavras-chave correspondentes por aresta. As sete decisões ficaram abaixo do mínimo de 0,50. O próximo gate deve medir para cada caso a aresta esperada, a melhor concorrente e sua margem antes de escolher o ajuste. O caso de React com score zero requer análise dos sinais disponíveis.

## Entregas e verificação

1. Usar `develop` no merge indicado como base da comparação e preservar o corpus congelado. Acrescentar casos de controle independentes para paráfrases, ambiguidades e mensagens realmente fora de escopo.
2. Caracterizar sinais direcionados por intenção e prioridade no grafo. Propor primeiro o menor ajuste que se sustente nos controles. Justificar separadamente qualquer mudança na fórmula ou no limiar.
3. Exigir melhora pareada sobre 4/11, preservar os quatro acertos atuais e os controles de deriva, aprovação e handoff. Conferir erros de roteamento por stack e fallback em pedidos insuficientemente específicos.
4. Enumerar a allowlist, testes, regeneração de projeções quando aplicável e rollback no Gate 2. Registrar scores e resultados antes e depois, com execução local e CI após a revisão do patch.

## Parecer pré-HITL

Revisão direta do Codex. A independência é a ressalva registrada. Os controles adicionais são necessários para distinguir uma melhora do classificador de ajustes específicos às frases do corpus.

## Aprovação humana

Gate 1 aprovado pelo usuário em 2026-11-30. O [plano técnico](../implementation/20261130-130000-governance-maintenance-qualidade-fallback-roteamento.md) registra a implementação do Gate 2 e a comparação final.
