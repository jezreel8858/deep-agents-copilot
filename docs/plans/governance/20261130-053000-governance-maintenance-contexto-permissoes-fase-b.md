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
related-planning-doc: docs/plans/implementation/20261130-050000-governance-maintenance-estabilizacao-fase-a.md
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
  - docs/plans/governance/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md
  - docs/plans/implementation/20261130-053000-governance-maintenance-contexto-permissoes-fase-b.md
---

# Fase B — contexto técnico e permissões

Este plano delimita as melhorias 02, 05 e 07 do [plano de evolução](20261130-050000-governance-maintenance-evolucao-estabilizacao.md). A [Fase A](../implementation/20261130-050000-governance-maintenance-estabilizacao-fase-a.md) encerrou com 1.153 aprovações no conjunto de governança, 383 no gateway e 78 na execução focada da política de permissões. A Fase B parte desse estado validado. O Gate 1 cobre o planejamento. O Gate 2 terá arquivos, tarefas e testes concretos antes de qualquer alteração de runtime.

## Diagnóstico e ponto de partida

- **Origem Upstream.** Os oito contextos YAML concentram a especialização por stack. O gateway já carrega governança e monta contexto em `governance_pipeline.py`. O plano técnico deve rastrear a leitura dos YAMLs até os pontos de entrada, incluindo quem resolve os módulos em projetos mistos, e medir as lacunas antes de definir interfaces.
- **Análise de Escape.** A paridade estática entre catálogo, grafo e definições verifica a existência de papéis e skills. A Fase A também exercitou a suíte atual de permissões. Esses checks deixam em aberto seleção efetiva por módulo, orçamento do contexto emitido e equivalência das decisões nas entradas de runtime.
- **Neutralização na Fonte.** Usar uma resolução determinística consumida pela montagem existente e levar as regras de autorização à fronteira que decide se uma operação pode prosseguir. Proteger o núcleo do contexto durante a seleção de material complementar. Registrar a proveniência de cada artefato e validar a política nos consumidores reais com entradas defensivas controladas.

## Entregas propostas

| Melhoria | Ponto de partida e resultado verificável |
| --- | --- |
| 02 · Stack Context Resolver | Reusar os oito YAMLs, adapters e vínculo de projeto existentes. Resolver por módulo e papel em monorepos, preservar a ordem de teste e emitir proveniência. Validar referências, ausência, ambiguidade e conflitos. Cobrir as oito stacks em testes determinísticos. |
| 05 · Context Compiler | Evoluir `carregar_contexto_governanca` e `montar_contexto`. Preservar instruções críticas e estruturas inteiras, selecionar material complementar, identificar a unidade do orçamento, registrar omissões e invalidar cache quando a entrada mudar. Exercitar Unicode, orçamento, proveniência e fronteira entre conteúdo confiável e dados. |
| 07 · Segurança e permissões | Mapear os caminhos de autorização do gateway e do adaptador SDK headless. Confirmar operações, escopo, efeito e requisito de aprovação nos pontos de uso. Preservar os casos legítimos com testes positivos e negativos, incluindo streaming, workspace vazio e operações desconhecidas. Avaliar compatibilidade e implantação antes de mudar defaults ou mounts. |

## Conversão em plano técnico e gates

1. Rastrear carregamento de contexto, vinculação, montagem e autorização a partir dos pontos de entrada normais do gateway e do runner. Catalogar funções e testes existentes e identificar a configuração efetiva em cada caminho.
2. Registrar no plano técnico a precedência das fontes, os artefatos obrigatórios, a fronteira da política de permissões, os impactos de compatibilidade e as microtarefas na allowlist. Separar decisões de default, migração e implantação que afetem ambientes existentes.
3. Validar com a suíte de permissões, testes focados de contexto e binding, suíte de gateway e paridade de governança. Usar fixtures determinísticas para integrações de runtime. Registrar a diferença entre teste local e integração externa.
4. Reverter somente o patch de cada lote aprovado. Qualquer mudança de default terá o caminho de volta e os efeitos sobre configurações existentes descritos no Gate 2.

## Parecer do Revisor Cético Pré-HITL (R-064)

Revisão direta feita pelo Codex conforme a autorização para trabalhar sem subagentes. A ressalva de independência permanece registrada. A proposta delimita a análise às melhorias 02, 05 e 07 e condiciona alterações de defaults, mounts ou runtime à descrição técnica e à aprovação de escopo. O planejamento atual não autoriza alteração de código.

## Aprovação humana (R-064)

Gate 1 da Fase B aprovado pelo usuário em 30/11/2026. O plano técnico segue ao Gate 2.
