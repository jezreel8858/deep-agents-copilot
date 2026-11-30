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
related-planning-doc: docs/plans/implementation/20261130-100000-governance-maintenance-conhecimento-fase-e.md
reviewer: null
reviewed_directly_by: Codex
review_mode: direct_review_approved_by_user
review_tier1: PASS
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
  - docs/plans/governance/20261130-110000-governance-maintenance-avaliacao-fase-f.md
  - docs/plans/implementation/20261130-110000-governance-maintenance-avaliacao-fase-f.md
---

# Fase F — avaliação determinística, CI e frontend

Este Gate 1 delimita a melhoria 14 e o trabalho restante da melhoria 15 do [plano de evolução](20261130-050000-governance-maintenance-evolucao-estabilizacao.md). A [Fase E](../implementation/20261130-100000-governance-maintenance-conhecimento-fase-e.md) fornece o contexto para medir recuperação e origem de evidências. A aprovação autoriza a preparação do plano técnico.

## Diagnóstico e ponto de partida

- **Origem Upstream.** O repo usa cenários de avaliação em `.github/agents/evals`, testes de roteamento e fluxos operacionais, runner sintético, visualizadores e telemetria. O gate canônico já executa roteamento, auditoria e fluxos operacionais.
- **Análise de Escape.** O build e o lint do frontend passaram na Fase D. O Vitest da aplicação informou ausência de arquivos de teste. Uma rodada ampliada na Fase C encontrou dois testes do visualizador com expectativas de agentes removidos e dependências ausentes da venv raiz para testes de OpenTelemetry. A Fase E isolou também uma intermitência no teste de IDs de trace, que espera por 10 ms antes de verificar o despacho assíncrono. Custos, tokens e latência de runtime exigem dados observados e uma base pareada.
- **Neutralização na Fonte.** Consolidar a matriz de CI usando as suítes e fixtures existentes. Pares de avaliação terão o mesmo corpus, versão e critério, com a fonte de cada métrica. Cobrir a interface por testes de contrato e de estado com transporte simulado.

## Entregas propostas

| Melhoria | Evidência a exigir no Gate 2 |
| --- | --- |
| 14 · Avaliação e custos | Cobrir bug, feature, refatoração, planejamento, revisão, segurança, desempenho, regras de negócio, integração, stack, projeto misto, ambiguidade, deriva e retomada. Reusar o runner sintético e os coletores existentes. Comparar acurácia, sucesso, primeira passagem, conformidade, precisão de contexto, evidência, violações e falhas de handoff com corpus fixo. Custos, tokens e latência exigem medição confiável. Declarar N/A quando a fonte estiver indisponível. |
| 15 · CI, frontend e higiene | Auditar matriz Windows/Linux, audit/gates, runner, gateway, suíte sintética e lint, tipagem, Vitest e build. Fechar lacunas com prioridades para streaming, aprovações, elicitação, edição, erros, cancelamento, reenvio, retomada e duplicatas. Compatibilizar testes com papéis vigentes quando houver erro de premissa. Registrar dependências e condições verificáveis por ambiente. |

## Conversão em plano técnico e verificação

1. Identificar onde cada suíte é executada e a configuração de suas dependências. Reproduzir ausências, xfails e discrepâncias da execução anterior e registrar casos por nome.
2. Definir comparações pareadas, conjuntos de cenários, coleta, denominadores e critérios. Identificar explicitamente execução sintética, SDK simulado e qualquer métrica realmente observada no runtime.
3. Mapear fluxos de UI para os pontos de entrada existentes. Preferir testes de estado e contrato que consigam simular timeout, perda de conexão e eventos fora de ordem. Medir o custo da suíte em CI.
4. Enumerar os arquivos e comandos aprováveis, ordem de execução, critérios e rollback por lote. O recibo final consolidará evidências, limitações e estado das fases anteriores.

## Parecer do Revisor Cético Pré-HITL (R-064)

Revisão direta do Codex conforme instrução do usuário. A independência é a ressalva registrada. O plano exige um caminho para cada critério de aceite e separa medições sintéticas das métricas que dependem do runtime observado.

## Aprovação humana (R-064)

Gate 1 da Fase F aprovado pelo usuário em 2026-11-30. O [plano técnico da Fase F](../implementation/20261130-110000-governance-maintenance-avaliacao-fase-f.md) registra as evidências do Gate 2 e o fechamento da evolução.
