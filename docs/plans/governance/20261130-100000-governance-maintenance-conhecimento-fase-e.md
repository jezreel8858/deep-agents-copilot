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
related-planning-doc: docs/plans/implementation/20261130-090000-governance-maintenance-runtime-fase-d.md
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
  - docs/plans/governance/20261130-100000-governance-maintenance-conhecimento-fase-e.md
  - docs/plans/implementation/20261130-100000-governance-maintenance-conhecimento-fase-e.md
---

# Fase E — recuperação de conhecimento e atualização incremental

Este Gate 1 delimita as melhorias 10 e 11 do [plano de evolução](20261130-050000-governance-maintenance-evolucao-estabilizacao.md) e dá continuidade à [Fase D](../implementation/20261130-090000-governance-maintenance-runtime-fase-d.md). A aprovação autoriza a preparação do plano técnico. O Gate 2 apresentará a integração escolhida, os arquivos e as provas.

## Diagnóstico e ponto de partida

- **Origem Upstream.** O catálogo de projetos do gateway já resolve projetos e paths autorizados. O CodeGraph documenta registro, consulta de símbolos e impacto por Git. O Context Mode indexa fontes para recuperação e a infraestrutura já possui scanner, contratos de integração e orientações para ADRs, DDD e regras de negócio.
- **Análise de Escape.** Uma resposta encontrada no índice pode vir de outro projeto ou de uma revisão anterior. O `DiffChecker` existente classifica alterações de Git para visualização, e a capacidade de seguir renomes e promover uma nova revisão precisa ser confirmada no pipeline que de fato atualiza cada índice.
- **Neutralização na Fonte.** Reusar os índices e os catálogos. Associar cada resultado à origem, à revisão e ao escopo autorizado. Processar a atualização a partir de commits locais e validar a revisão nova antes de torná-la visível para leitura.

## Entregas propostas

| Melhoria | Evidência a exigir no Gate 2 |
| --- | --- |
| 10 · Recuperação | Definir um registro que carregue projeto, repositório, branch, commit, arquivo, símbolo, categoria, conteúdo, evidência e avaliação de confiabilidade e atualidade. Distinguir fatos verificados, inferências, registros ainda não verificados, obsoletos e substituídos. Classificar padrões aprovados, legado tolerado, antipadrões, regras de negócio, contratos e decisões de arquitetura. Integrar CodeGraph e Context Mode conforme as suas capacidades e entregar ao compilador de contexto apenas evidências relevantes e autorizadas. |
| 11 · Atualização incremental por Git | Ler a branch configurada e os commits locais, calcular renomes, remoções e alterações, consultar impacto e invalidar a geração anterior conforme a mudança. Validar e promover a revisão por projeto de forma atômica. Prever comando manual, reexecução idempotente e retomada depois de falha. |

## Conversão em plano técnico e verificação

1. Inventariar os pontos de entrada de recuperação, formato e versão dos índices atuais, dono dos registros e garantias reais de isolamento e atualização. Conferir os bindings do gateway, a documentação de CodeGraph e a infraestrutura de Context Mode.
2. Caracterizar um caso em que documentos e símbolos úteis vêm de mais de uma fonte. Verificar proveniência até commit e arquivo, distinção entre inferência e regra confirmada, descarte de antipadrões como recomendações e negação para outro projeto.
3. Caracterizar o pipeline Git com repositórios descartáveis. Testar ausência de mudanças, novo commit, renome e remoção, troca de branch, histórico divergente, interrupção, reinício e reindexação integral quando necessária. Provar que uma promoção incompleta preserva a revisão publicada.
4. Delimitar o patch e o rollback por etapa. A atualização deverá ler refs locais sem mudar branch ou working tree de projetos externos. Reusar armazenamento, índices e agendamento existentes. O efeito de um comando manual deve ser verificável por revisão publicada, métrica e evidência, dentro do escopo autorizado.

## Parecer do Revisor Cético Pré-HITL (R-064)

Revisão direta do Codex conforme instrução do usuário. A independência é a ressalva registrada. A próxima etapa precisa comprovar o contrato de atualização dos índices existentes e distinguir registros verificados de inferências antes de fechar a allowlist.

## Aprovação humana (R-064)

Gate 1 da Fase E aprovado pelo usuário em 2026-11-30. O [plano técnico da Fase E](../implementation/20261130-100000-governance-maintenance-conhecimento-fase-e.md) registra a implementação aprovada no Gate 2 e as evidências da fase.
