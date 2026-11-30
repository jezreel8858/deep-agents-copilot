---
status: COMPLETED
approved: true
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: "2026-11-30"
author: "@agent-auditor"
plan_type: governance
created_at: "2026-11-30"
related-planning-doc: "N/A"
review_verdict: PASS_WITH_NITS
review_rounds: 2
reviewer: "@plan-critic"
review_tier1: PASS
session_id: "sess-20261130-consolidacao-agentes"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-governance-20261130-consolidacao-agentes"
parent_plan_ref: "N/A — plano raiz"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: "@agent-auditor"
allowed_files:
  - "docs/plans/governance/20261130-120000-governance-maintenance-consolidacao-review-procedimentos.md"
  - ".github/agents/code-review.agent.md"
  - ".github/agents/code-style-enforcer.agent.md"
  - ".github/agents/agent-router.agent.md"
  - ".github/agents/codegraph-engine.agent.md"
  - ".github/agents/catalog.yaml"
  - ".github/agents/routing-graph.yaml"
  - ".github/agents/README.md"
  - ".github/agents/evals/casos-roteamento.yaml"
  - ".github/agents/workflows/workflow-release-readiness.md"
  - ".github/agents/workflows/workflow-refactoring.md"
  - ".github/agents/workflows/workflow-bug-fix.md"
  - ".github/agents/workflows/invariantes-e-protocolos.md"
  - ".github/agents/governance-factory.agent.md"
  - ".github/agents/governance-maintainer.agent.md"
  - ".github/agents/bug-triage.agent.md"
  - ".github/agents/debugger.agent.md"
  - ".github/agents/arch-advisor.agent.md"
  - ".github/agents/tech-solution-architect.agent.md"
  - ".github/skills/.index.json"
  - ".github/skills/agent-safety-guardrails/references/agency-score-matrix.md"
  - ".github/skills/code-review-patterns/SKILL.md"
  - ".github/skills/efficient-batch-code-modification/SKILL.md"
  - ".github/skills/efficient-batch-code-modification/references/governance-execution.md"
  - ".github/skills/code-tracing/SKILL.md"
  - ".github/skills/code-tracing/references/diagnostic-workflow.md"
  - ".github/skills/specialist-hybrid-advisory-implementation-patterns/SKILL.md"
  - ".github/skills/specialist-hybrid-advisory-implementation-patterns/references/shared-architecture-rubric.md"
  - "README.md"
  - "docs/guides/synth-routing-eval-copilot-sdk-guide.md"
  - "docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md"
---

# Consolidar revisão de estilo e procedimentos dos agentes

## Objetivo e limites

Incorporar o agente de estilo ao `@code-review`, reduzindo de 35 para 34 identidades no catálogo ativo. Capturar em skills existentes os procedimentos comuns de três outros pares, preservando as seis identidades e seus contratos. O plano de consolidação dos agentes de entrega de 2026-11-30 tem objetivo distinto. Usar a topologia atual como linha de base e preservar documentos, resultados e planos históricos.

A execução começa após a revisão cética e aprovação humana dos dois planos. O mantenedor verifica o gate R-064, registra o plano ativo e aplica os limites territoriais. O plano filho obrigatório R-055/Q3, [Consumidores e testes da revisão consolidada](../implementation/20261130-120100-governance-maintenance-consumidores-revisao.md), detalha os scripts Python, os testes, os manifestos e a publicação A2A fora do território do mantenedor. O mantenedor executa a governança declarativa em `.github/**` e o README raiz. O desenvolvedor executa a configuração de modelos, o mapa de papéis do sincronizador, o extrator e a atualização dos AgentCards A2A sob o plano filho. O engenheiro de testes é responsável pelos arquivos de teste e sua execução. O engenheiro de documentação atualiza o guia em `docs/guides/` após o gate. A allowlist controla o plano e cada agente conserva seus limites territoriais. O plano filho integra a mesma entrega e o mesmo PR. Divergências de inventário reabrem a análise de escopo antes de editar arquivos fora da lista.

## Decisões

| Frente | Decisão e consequência |
|---|---|
| Estilo | Um único destino com modo explícito de convenções para pedidos diretos e rubrica de estilo incorporada na revisão geral. Os checkpoints de bugfix e refatoração usam um parecer por gate. No release, o Estado 3 conserva os agentes e condições de segurança, segredos, CVEs, licenças e higiene para chegar ao Estado 4. O Estado 5 concentra conformidade de estilo e demais dimensões do parecer único de revisão, preserva a matriz executiva e o Go/No-Go humano. Isso remove o parecer independente de estilo e transfere essa etapa de Gemini para o modelo padrão do review, sujeito aos overrides configurados para `code-review`. |
| Governança | Reusar a skill de modificação em lote para preflight comum, operação em lote e evidências. A factory conserva pesquisa, R-067 e escopo de criação sob agents, skills e prompts. O maintainer conserva Schema v2, R-064 e seus limites de manutenção. |
| Diagnóstico | Reusar code-tracing para reproduzir, coletar logs e estados observáveis, formular e validar hipóteses. Triage mantém Fast-Path, severidade e impacto. Debugger mantém investigação aprofundada sob demanda. Runtime verifier continua independente. |
| Arquitetura | Reusar a skill híbrida para critérios de impacto, alternativas, evidência e validação. O blueprint R-058 e o plano executável R-064 recebem apenas o bloco comum e conservam seus formatos, gates e responsáveis. |

Manter um agente separado para estilo preservaria o segundo parecer, mas também repetiria a mesma dimensão nos três workflows. Fundir os demais pares aumentaria o risco de ampliar permissões ou misturar artefatos sujeitos a gates distintos.

## Sequência de execução

1. Fotografar os IDs e os modelos ativos, a lista de referências do agente aposentado, os casos de roteamento, o estado Git e a suíte de referência antes do patch. Usar a branch de trabalho com prefixo `codex/`, partindo da base `develop`, e reservar apenas os arquivos autorizados. Verificar a CLI e o mecanismo disponível para criar o PR. Preservar os arquivos locais preexistentes e evitar alterações em configuração global.
2. Atualizar primeiro as expectativas de roteamento e governança. Registrar a falha específica da nova expectativa com a implementação antiga. Cobrir intenção exclusiva de estilo, review geral, veredito de convenções cosméticas, apenas uma etapa de review nos gates afetados, paridade dos IDs ativos e permissões read-only do review. A autoria e validação de testes seguem o papel autorizado na rota aplicável.
3. Definir na skill existente o modo de revisão de convenções e sua ativação pelo handoff. A saída informa adapter, regra, evidência e arquivo:linha. Achados puramente cosméticos são sugestões. Na revisão geral, defeitos funcionais, casos de segurança e outras dimensões continuam sob as severidades atuais. Remover o ID antigo do catálogo e de todos os despachos novos, atualizar roteador, grafo, workflows, perfis, matriz de agência, índice e protocolos. Em dados históricos, preservar o identificador. Para checkpoints legados, verificar os consumidores reais e documentar uma re-triagem quando aparecer o ID antigo. Nenhuma rota nova deve despachar o ID aposentado. No release, alinhar o grafo, a prosa, o Mermaid e os testes para manter a transição do Estado 3 independente da análise cosmética e concentrar o parecer de estilo no Estado 5.
4. Extrair as três referências locais indicadas na allowlist. Cada referência identifica entradas, passos, saída e pontos em que o agente chamador aplica suas próprias permissões ou contratos. Os seis prompts passam a carregar o procedimento sob demanda. Preservar os checkpoints de aprovação, os emissores de planos, as listas de ferramentas e a validação de preflight. Se a gravação de uma nova referência exigir atualizar metadados gerados, usar a fonte e a rotina oficiais.
5. Sincronizar os consumidores do catálogo inventariados, distinguindo fixtures que representam topologia ativa de exemplos históricos. O extrator local precisa atribuir o agente correto a solicitações ou rastros correntes. O teste unitário do gateway deve usar um ID ativo ou testar explícita e separadamente o caso de compatibilidade, de acordo com o comportamento real. Colher evidência de que manifesto, perfis de modelo e ferramentas de consulta concordam com o catálogo, o índice A2A e o conjunto de cartões A2A. Verificar como o plano filho regenera o card de review e exclui o card aposentado.
6. Rodar as verificações da seção abaixo. Apresentar o diff e as evidências à auditoria pós-execução `@agent-auditor`. O executor marca `REVIEW_PENDING` conforme o fluxo e a revisão canônica sela `COMPLETED` após veredito aceito. Corrigir regressões dentro da allowlist antes de avançar.
7. Publicar a branch e abrir um PR com base em `develop` após a conformidade. Incluir decisões, efeitos da troca de modelo, testes executados e limitações verificadas. Conferir o diff remoto, a base e o URL. Em caso de bloqueio de autenticação, rede ou permissão, registrar a operação pendente com evidência.

## Verificação e aceite

- Executar `python -m tools.toolsmith_verify` e confirmar governança, workflows operacionais e sincronizações. Executar `python -m pytest tests/evals/test_routing_accuracy_evals.py tests/routing_gate/test_routing_quality_gate.py -q`. Para os consumidores do gateway, executar o teste unitário focal com o runner e as dependências locais do gateway. Se houver falhas na linha de base, documentar comparação e tratar toda regressão causada pela entrega.
- Executar `python -m pytest tests/context_insight_visualizer/test_agent_invocations.py tests/context_insight_visualizer/test_visualizer.py -q` para verificar atribuição de invocações e regressão do visualizador.
- Confirmar que pedidos explícitos de estilo chegam a `@code-review` no modo correto, que os gates relevantes contêm um parecer e que o catálogo ativo contém 34 agentes. Conferir que a revisão de estilo mantém proveniência e sugestões cosméticas. A ausência do ID aposentado aplica-se a referências ativas, com exceções de compatibilidade justificadas e testadas.
- Conferir que os pares de governança, diagnóstico e arquitetura continuam com seus papéis, ferramentas, territórios e gates. Testar negativa de preflight do maintainer e confirmar que a factory não ganha capacidades de planejamento ou escrita do maintainer. Confirmar que triagem e blueprint mantêm seu percurso canônico.
- Executar `git diff --check` e comparar o diff integral com as allowlists aprovadas. Conferir YAML, links internos, compatibilidade dos consumidores e paridade exata de IDs com os cartões A2A e seu índice, incluindo ausência do arquivo aposentado. Registrar explicitamente qualquer verificação bloqueada e sua consequência para o aceite.

## Reversão

Se uma regressão surgir antes da publicação, corrigir ou reverter só os commits da entrega e repetir a validação afetada. Depois da publicação, reverter os commits por frente quando independentes. Para desfazer a fusão de estilo, restaurar de forma coordenada catálogo, perfil, workflows, rota, testes e consumidores para impedir destinos órfãos. Preservar arquivos locais e outros commits da branch.

## Reúso sistêmico e tarefas de governança

- Q0. `intencao_plano: evolutivo`. Os três workflows chamam a revisão de estilo como etapa adicional por desenho. A mudança concentra essa responsabilidade no contrato da revisão de código e adiciona sensores para rota, catálogo e checkpoints.
- Q1. Todos os consumidores ativos do agente aposentado entram no lote pai e filho. Os seis agentes que passam a consultar procedimentos comuns constituem as três famílias em escopo.
- Q2. Os templates seguem descrevendo papéis e permissões genéricos. A migração incide nas instâncias e nas skills de domínio que fornecem seus procedimentos.
- Q3. O plano filho especifica os sensores que substituem asserções nominais pela preservação do comportamento, incluindo falso positivo de severidade e despacho órfão.

[GOVERNANCE_TASKS]

| ID | Responsável | Alvos sob a allowlist deste plano | Verificação |
|---|---|---|---|
| T-01 | `@governance-maintainer` | Catálogo, roteador, grafo, review, exclusão do agente aposentado, codegraph, workflows, evals e READMEs. | `python -m pytest tests/operational_flow/test_operational_workflows.py -q`, executado por `@test-engineer`. |
| T-02 | `@governance-maintainer` | Skill de revisão, matriz de agência e índice de skills. | `python -m pytest tests/governance_audit/test_agent_guardrails_regression.py tests/governance_audit/test_ctx_execute_capability_profile.py -q`, executado por `@test-engineer`. |
| T-03 | `@governance-maintainer` | Seis perfis dos pares, três skills compartilhadas e as três referências locais indicadas. | `python -m tools.toolsmith_verify`, executado por `@test-engineer`. |
| T-04 | `@docs-engineer` | Guia de avaliações sintéticas, recibos de materialização e ajuste de 35 para 34 nós no diagrama do guia de arquitetura, autorizado separadamente. | `git diff --check` e `python -m tools.governance_sync --check`. |

## Parecer do Revisor Cético Pré-HITL (R-064)

Tier 1: PASS. Parecer após duas rodadas: PASS_WITH_NITS. O efeito da troca de modelo descreve o perfil padrão. Overrides configurados para `code-review` continuam aplicáveis.

## Parecer de Conformidade Pós-Execução (R-064)

`@agent-auditor` emitiu `PASS_WITH_WARNINGS` (N1 e N2 `PASS`, N3 `PASS_WITH_WARNINGS`). Os 44 caminhos alterados corresponderam à união das allowlists aprovadas. O protocolo, o fluxo operacional e o sincronizador declarativo passaram. O exportador confirmou 34 cartões A2A com zero divergências, e os 28 testes unitários do gateway passaram. O roteador headless resolveu um pedido explícito de convenções para `code-review`. O modo no despacho direto usa a mensagem original e a persona do agente. A verificação headless cobre a seleção da rota, sem executar um parecer do modelo.

A suíte geral de auditoria permanece vermelha. Na comparação por ID, a maioria dos resultados foi reproduzida na base. As diferenças observadas envolviam dois acessos ao arquivo de configuração negados pelo sandbox, a presença da árvore temporária de baseline na varredura e dois testes de contagem executados antes do ajuste autorizado no diagrama. O teste focal do visualizador preserva a telemetria legada. Dois testes de contagem obsoleta do visualizador falham também com o arquivo da base.

Após remover a árvore temporária e sincronizar o diagrama, a reexecução focal verificou fluxo operacional, paridade A2A, preflight e sincronização de contagens. Foram 63 passes e uma falha na asserção fixa de 64 agentes, enquanto a base já tinha 35. Os dois sensores de divergência de contagem e a unicidade do especialista de banco passaram nessa reexecução.
