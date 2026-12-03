---
title: Capability-First Engineering Quality — execução direta e evidências
status: DRAFT
approved: false
author: '@codex'
plan_type: implementation
created_at: '2026-12-03'
date: '2026-12-03'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
related-planning-doc: docs/plans/governance/20261203-175226-governance-maintenance-capability-first-engineering-quality.md
plan_ref: docs/plans/implementation/20261203-183219-governance-maintenance-capability-first-engineering-quality.md
tier: full
reversibility: T2
progress: 0
rollback_plan: Reverter cada unidade de governança, contexto ou empacotamento com
  os testes e derivados correspondentes, preservando alterações anteriores do usuário.
parent_plan_ref: docs/plans/governance/20261203-175226-governance-maintenance-capability-first-engineering-quality.md
session_id: sess-01a23da7-884c-75f3-82c1-1d8463a99d40
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-20261203-175226-capability-first-engineering-quality
baseline_commit: 91173ec8710d6f92188db483c4252424b349b59b
review_verdict: PENDING
review_tier1: PENDING
review_rounds: 0
reviewer: null
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: '@codex'
allowed_files:
- .a2a/agentcards/arch-advisor.agentcard.json
- .a2a/agentcards/developer.agentcard.json
- .a2a/agentcards/test-engineer.agentcard.json
- .github/agents/arch-advisor.agent.md
- .github/agents/catalog.yaml
- .github/agents/developer.agent.md
- .github/agents/test-engineer.agent.md
- .github/instructions/README.md
- .github/instructions/angular-v21-frontend.instructions.md
- .github/instructions/react-frontend.instructions.md
- .github/instructions/spring-boot-backend.instructions.md
- .github/instructions/stack-contexts/angular.yaml
- .github/instructions/stack-contexts/ejb.yaml
- .github/instructions/stack-contexts/python.yaml
- .github/instructions/stack-contexts/react.yaml
- .github/instructions/stack-contexts/spring-boot.yaml
- .github/instructions/stack-contexts/spring-reactive.yaml
- .github/instructions/stack-contexts/struts.yaml
- .github/skills/.index.json
- .github/skills/README.md
- .github/skills/agent-safety-guardrails/SKILL.md
- .github/skills/architecture-engineering-patterns/SKILL.md
- .github/skills/ejb-backend-patterns/SKILL.md
- .github/skills/python-backend-patterns/SKILL.md
- .github/skills/software-engineering-patterns/SKILL.md
- .github/skills/specialist-hybrid-advisory-implementation-patterns/SKILL.md
- .github/skills/struts-backend-patterns/SKILL.md
- .github/skills/technical-context-resolution/SKILL.md
- .github/skills/test-engineering-patterns/SKILL.md
- docs/plans/implementation/20261203-183219-governance-maintenance-capability-first-engineering-quality.md
- tests/evals/agent_parity_cases.yaml
- tests/evals/capability_first_metrics.py
- tests/evals/test_capability_first_metrics.py
- tests/governance_audit/test_export_bundle.py
- tests/governance_audit/test_r064_arch_advisor_gate.py
- tools/export_bundle.py
- tools/headless-governance-runner/src/governance_runner/routing/stack_context.py
- tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
- tools/headless-governance-runner/tests/routing_unit/test_stack_context.py
- tools/hooks/receipt_mcp.js
---

# Capability-First Engineering Quality — execução direta e evidências

## Contexto e aprovação

Derivado do [plano de governança](../governance/20261203-175226-governance-maintenance-capability-first-engineering-quality.md), com a mesma arquitetura, sequência T-01 a T-09 e 31 aceites. O usuário aprovou expressamente a implementação no chat e determinou execução direta, sem invocação de agentes ou subagentes. O registro permanece em DRAFT para revisão canônica. A verificação executada pelo Codex é revisão de autor. O Parecer Independente e a promoção formal não foram registrados.

## Checklist técnico e evidência

| Referência | Entrega e arquivos concretos | Evidência |
| --- | --- | --- |
| T-01 | Baseline em 91173ec8710d6f92188db483c4252424b349b59b; inventário dos perfis, manifests, integrações e exportação. | 91 testes da baseline focal aprovados antes das alterações. |
| T-02 | Migração do uso corrente para technical-context-resolution; alias histórico preserva os templates em seu caminho existente. Perfis, catálogo, cinco manifests consumidores, índice e fixtures de paridade sincronizados. | Validação dos templates e fixtures de paridade passou na rodada final focal. |
| T-03 | Resolvedor Python existente e MCP de projetos compartilham binding, módulo, runner, versão declarada/instalada quando demonstrável, skill de fase e adapter. Globs de frameworks que disputavam TS/JS/Java foram substituídos por seleção via manifest. | Casos positivos de manifesto, isolamento de módulo, conflito, resolução interativa por MCP e stack sintética. |
| T-04 | Novas skills técnica, de software, testes e arquitetura, mais Python/EJB/Struts. Mantidas as skills existentes de frontend, Spring e implementação de testes. | Regras de template, índice e referências exercitadas na suíte focal. |
| T-05 | Perfis e catálogo introduzem resolução por fase, skills críticas, limites de papel e parada dependente. Manifestos usam skill primária por fase de autoria ou parecer; ferramentas e skills complementares dependem de seleção explícita. | Catálogo, paridade, roles e sequência dos workflows na suíte focal. |
| T-06 | MCP e handoff SDK estendem a estrutura existente com contexto técnico de origem confiável. Leitura obrigatória por fase expõe conteúdo e hash com limite de bytes. Provas de aplicação são registradas após resultado observável. | MCP testado com e sem leitura requerida, recusa de caminho fora do contexto e validação de sintaxe Node. |
| T-07 | Copilot e Cursor mantêm os targets. Claude exporta frontmatter nativo e resolver reutilizável. Codex exporta TOML, AGENTS.md, skills nativas e resolver. Archives reproduzíveis. | Smoke determinístico de bundles, TOML, permissões representáveis e bytes de ZIP. |
| T-08 | Regressões por componente e métricas separadas para carga, bloqueio correto/indevido, conclusão válida, precisão e recall. | Duas rodadas finais focais com 111 testes aprovados (86 de governança/contexto/avaliações e 25 de SDK/MCP operacional). Execução ampla com teste operacional excedeu 205 s; sem conclusão atribuída a essa rodada. |
| T-09 | Revisão direta, checagem de diff, sintaxe JS, sync e relato de limites. | Diff check e sync sem drift. Revisão independente, avaliação comportamental real e promoção formal pendentes. |

## Escopo, ordem e rollback

A allowlist lista os caminhos concretos observados na execução, incluindo as três projeções A2A atualizadas pela sincronização existente, e este registro. Os novos caminhos observados são as sete skills, o agregador e seu teste. Nenhuma exclusão é autorizada. O DAG e o mecanismo de autorização do plano pai continuam aplicáveis. As verificações de produção, testes e governança executadas diretamente nesta conversa têm a autorização do usuário para esse modo de trabalho. Os controles operacionais de separação de funções dos agentes do projeto seguem definidos no workflow.

Para reverter, revisar o diff e reverter somente o conjunto desta execução, por unidade: catálogo/perfis/manifests/índice e projeções A2A; resolvedor/MCP/handoff; exportador e testes; métricas e fixtures. Preservar os planos e alterações anteriores do usuário. Em implantação futura, interromper promoção caso qualquer condição de escopo, compatibilidade ou segurança deixe de ser demonstrada.

## Validação e pendências de promoção

- [x] Baseline focal anterior à mudança (91 testes).
- [x] Testes focados no diff final (111 testes), incluindo MCP sem iniciar o runner, resolução, artefatos nativos, métricas, fluxo e SDK.
- [x] `git diff --check`, `node --check tools/hooks/receipt_mcp.js` e `python -m tools.governance_sync --check`.
- [ ] Repetir a suíte ampla e o teste operacional que ficaram sem conclusão no tempo disponível.
- [ ] Observar, por host, o agente destinatário aplicar as instructions da stack e concluir uma tarefa real autorizada, além de verificar a recusa correspondente. O teste determinístico cobre o MCP e a entrega do conteúdo em fixture, sem executar um agente real.
- [ ] Executar corpus A/B real nos três papéis, inclusive casos triviais, intermediários e complexos, e reportar ganho, custo, precisão/recall e taxas separadas. Nenhum resultado comportamental foi inferido de testes estruturais.
- [ ] Verificar controle de escopo por papel nos hosts interativos e assegurar fallback seguro quando uma capacidade não possa ser aplicada mecanicamente.
- [ ] Registrar revisão independente, conformidade pós-execução e decisão de promoção pelos gates formais.

## Parecer do Revisor Cético Pré-HITL (R-064)

Pendente. O preflight de forma é verificado separadamente, sem equivalência com parecer.
