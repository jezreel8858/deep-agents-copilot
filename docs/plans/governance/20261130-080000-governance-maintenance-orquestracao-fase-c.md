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
parent_plan_ref: docs/plans/governance/20261130-050000-governance-maintenance-evolucao-estabilizacao.md
related-planning-doc: docs/plans/implementation/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md
reviewer: null
reviewed_directly_by: Codex
review_mode: direct_review_approved_by_user
review_rounds: 1
review_verdict: PASS_WITH_NITS
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: Codex
intencao_plano: hibrido
allowed_files:
  - docs/plans/governance/20261130-080000-governance-maintenance-orquestracao-fase-c.md
  - docs/plans/implementation/20261130-080000-governance-maintenance-orquestracao-fase-c.md
---

# Fase C — orquestração e fontes canônicas

Este Gate 1 delimita as melhorias 03, 04, 06 e 12 do [plano de evolução](20261130-050000-governance-maintenance-evolucao-estabilizacao.md). O [recibo da Fase B](../implementation/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md) registra a montagem de contexto e a autorização por projeto. A estabilização do runner estabeleceu uma linha de base testável para caracterizar o roteamento antes de alterar seus critérios. A allowlist deste gate cobre os dois documentos de planejamento.

## Diagnóstico e ponto de partida

- **Origem Upstream.** O PR #71 materializou projeções de fluxos a partir do grafo com `tools/governance_sync/workflow_rendering.py`. A seleção de workflow em `routing/router.py` ainda procura o primeiro workflow cujo estágio inicial permite o agente escolhido. Papéis genéricos podem aparecer em mais de um fluxo. A matriz documental de Agency Score ainda lista agentes removidos.
- **Análise de Escape.** A sincronização verifica a paridade das projeções, e a máquina de estados já rejeita transições ilegais. Ainda é preciso medir casos concorrentes de roteamento, conferir divergências de desempate e separar, por ponto de entrada, o que é política escrita, o que é verificado em execução e o que depende de capacidade do host.
- **Neutralização na Fonte.** Reutilizar grafo, router, máquina de estados e sensores existentes. Corrigir a responsabilidade pela decisão em sua fonte e regenerar as projeções afetadas. Associar cada controle crítico a uma prova no consumidor. Manter a trilha de migração dos papéis de entrega sem reintroduzir agentes removidos.

## Entregas propostas

| Melhoria | Escopo e prova requerida |
| --- | --- |
| 03 · Workflows declarativos | Preservar a consolidação do PR #71. Identificar dados executáveis e metadados de apresentação no grafo. Medir paridade, limites de ciclos, resolução de agentes, transições e estabilidade de IDs. Validar `check` e idempotência de `apply`. |
| 04 · Routing engine | Caracterizar normalização, sinais, limiares, margem, desempate e seleção de workflow. Usar os casos de roteamento existentes e cenários ambíguos. Provar que a explicação da decisão corresponde ao mecanismo executado. |
| 06 · Governance kernel | Mapear a máquina de estados, drift, autorização de despacho, orçamento, handoffs, recibos e aprovação de planos. Reusar os guardas já existentes e validar nos pontos de entrada. Manter as aprovações humanas para mutações. |
| 12 · Fontes canônicas | Identificar o proprietário de cada campo usado por catálogo, grafo, modelos, skills, cards e documentos. Corrigir a matriz de Agency Score e alinhar projeções e validadores às fontes responsáveis. |

## Conversão em plano técnico e verificação

1. Executar os casos de caracterização do router e comparar previsão, margem e decisão com o contrato declarado. Incluir mais de um workflow com o mesmo agente inicial, comando explícito, contexto de stack e estado existente.
2. Inventariar as fontes, consumidores e projeções antes de refatorar. Medir arquivos, testes de paridade e drift usando as ferramentas que já existem. O plano técnico identificará arquivos concretos e mudanças de comportamento observáveis.
3. Demonstrar o enforcement nos pontos normais do runner e do gateway sem ampliar permissões. Cobrir fluxos bloqueados por falta de plano, transição inválida, handoff inválido, orçamento e recibo fora da allowlist, conforme aplicável ao consumidor.
4. Reverter somente o patch de cada lote autorizado. Regenerar projeções pela fonte vigente e validar novamente `check`, suíte do runner, gateway e governança.

## Parecer do Revisor Cético Pré-HITL (R-064)

Revisão direta do Codex conforme autorização para trabalhar sem subagentes. A independência permanece declarada como ressalva. A delimitação preserva o trabalho do PR #71 e exige caracterização antes de mudar limiares, desempate ou enforcement. Os arquivos de produção serão enumerados no Gate 2 técnico.

## Aprovação humana (R-064)

Gate 1 da Fase C aprovado pelo usuário em 2026-11-30. O Gate 2 foi aprovado e o [recibo da Fase C](../implementation/20261130-080000-governance-maintenance-orquestracao-fase-c.md) registra a implementação, a verificação e os limites observados.
