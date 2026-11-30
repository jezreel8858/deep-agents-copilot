---
status: COMPLETED
approved: true
approved_by: usuário
approved_at: "2026-11-30"
completed_at: "2026-11-30"
implementation_verification: passed_with_warnings
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_review_mode: direct
author: Codex
author_ref: Codex
plan_type: implementation
tier: full
created_at: "2026-11-30"
session_id: sess-evolucao-estabilizacao-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-evolucao-estabilizacao-20261130
parent_plan_ref: docs/plans/governance/20261130-080000-governance-maintenance-orquestracao-fase-c.md
related-planning-doc: docs/plans/governance/20261130-080000-governance-maintenance-orquestracao-fase-c.md
plan_ref: docs/plans/implementation/20261130-080000-governance-maintenance-orquestracao-fase-c.md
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
allowed_files:
  - docs/plans/implementation/20261130-080000-governance-maintenance-orquestracao-fase-c.md
  - docs/plans/governance/20261130-080000-governance-maintenance-orquestracao-fase-c.md
  - tools/headless-governance-runner/src/governance_runner/routing/router.py
  - tools/headless-governance-runner/src/governance_runner/routing/model.py
  - tools/headless-governance-runner/src/governance_runner/routing/graph_loader.py
  - tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json
  - tools/headless-governance-runner/tests/routing_unit/test_TC01_direct_match.py
  - tools/headless-governance-runner/tests/routing_unit/test_TC02_cascade_thresholds.py
  - tools/headless-governance-runner/tests/routing_unit/test_workflow_spec_gatilhos.py
  - tools/headless-governance-runner/tests/routing_unit/test_graph_consistency_cross_ref.py
  - tools/headless-governance-runner/tests/runner_unit/test_runner_agent_audit.py
  - tools/headless-governance-runner/tests/runner_unit/test_TC12_handoff_contract.py
  - deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
  - deploy/local-chat-gateway/tests/integration/test_routes_commands.py
  - deploy/local-chat-gateway/tests/unit/test_permission_policy.py
  - .github/agents/routing-graph.yaml
  - .github/agents/workflows.md
  - .github/skills/agent-safety-guardrails/references/agency-score-matrix.md
  - tools/governance_sync/workflow_rendering.py
  - tests/governance_audit/test_governance_sync_core.py
  - tests/governance_audit/test_agent_guardrails_regression.py
---

# Fase C — plano técnico de orquestração e fontes canônicas

O [Gate 1](../governance/20261130-080000-governance-maintenance-orquestracao-fase-c.md) aprovou a investigação das melhorias 03, 04, 06 e 12. O Gate 2 aprova o patch delimitado abaixo. O trabalho parte do checkout local na branch `codex/evolucao-estabilizacao-deep-agents`, com alterações acumuladas das fases anteriores.

## Diagnóstico e linha de base

- O runner passou em 161 testes de roteamento. O sincronizador auditou 21 artefatos com zero drift. Essa checagem cobre as projeções registradas e a matriz histórica de Agency Score ainda contém identificadores de papéis por stack removidos.
- O router normaliza o texto, divide as correspondências pela quantidade de palavras-chave da aresta e classifica o score em níveis. Na zona de ambiguidade, a prioridade resolve a disputa, seguida da ordem de declaração quando houver empate. Após selecionar o agente, o router toma o primeiro workflow elegível pela etapa inicial.
- Há três agentes com mais de um workflow elegível. `prompt-structuring` é comum a Feature Development e Prompt Synthesis. `security-reviewer` é comum a Technical Analysis e Dependency Vulnerability Remediation. `tech-solution-architect` é comum a Technical Analysis, Framework Migration e Release Readiness.
- Na amostra manual, “corrigir bug” e “refatorar código” produziram respectivamente scores de aproximadamente 0,091 e 0,167 e seguiram pelo fallback. “Stack Python” também seguiu pelo fallback. Esses casos caracterizam a política atual para este lote. O gateway possui seu próprio tratamento de sessão e comandos explícitos antes ou ao redor do roteamento de texto livre.

## Entregas e sequência

1. **Caracterização de roteamento (04).** Fixar casos de normalização, sinais, limites, margem, prioridade e empates nos testes existentes. Cobrir os três conjuntos de agentes compartilhados, ausência de sinal e sinais conflitantes. Incluir casos de comando explícito, contexto de stack e sessão ativa pelo ponto de entrada que consome cada informação.
2. **Seleção e explicação (03 e 04).** Restringir candidatos aos workflows que aceitam o agente na etapa inicial. Entre eles, priorizar um workflow quando apenas um tiver gatilho declarativo literal reconhecido por normalização e correspondência de frase ou comando. Em caso de zero ou múltiplos workflows com gatilho reconhecido, aplicar a ordem declarada e expor o motivo. Manter o comportamento da cascata de agente e do fallback, incluindo a rota padrão quando o nível for fora de domínio. Tornar o motivo da decisão disponível de modo aditivo, com valor padrão compatível com os consumidores atuais. No gateway, conservar a precedência de comandos reconhecidos e os guardas de retomada, drift e handoff. Testar que o motivo observado corresponde ao resultado e que o grafo invertido mantém a decisão quando há um gatilho único.
3. **Fontes e projeções (03 e 12).** Registrar a propriedade dos campos no inventário abaixo. Corrigir a lista e as contagens da matriz usando os papéis vigentes e o contrato de Agency Score, com teste que detecte nomes obsoletos e divergência de contagem. Usar o grafo e o sincronizador para as regiões geradas. Cobrir que IDs, resolução de agentes, limites dos ciclos e transições continuam válidos. Executar o gerador com `--apply` após prever a lista de saídas e comprovar idempotência por hash das projeções. Se uma saída adicional exigir alteração, reabrir o escopo do Gate 2.
4. **Enforcement por consumidor (06).** Usar o runner CLI/caso de uso e o gateway HTTP/pipeline como pontos de entrada. No runner, evidenciar limites de turno/custo e contrato de handoff no percurso de auditoria. No gateway, evidenciar transição ilegal, handoff inválido, bloqueio em checkpoints humanos ou falta de plano aprovado e autorização por projeto conforme o caminho existente. Conferir orçamento e recibos no consumidor em que cada controle for aplicável. Registrar no recibo de execução o ponto de entrada, condição, resultado e teste para cada prova. Identificar expressamente controles documentais e dependências do host, inclusive o alcance da garantia da allowlist sobre mutações e recibos. Qualquer correção que exija arquivo adicional, ampliação de autoridade ou mudança de contrato retorna ao Gate 2.

## Propriedade dos dados

| Dado | Fonte e consumidores a verificar |
| --- | --- |
| Identidade e metadados de descoberta | `.github/agents/catalog.yaml` para os registros do catálogo. Conferir frontmatter dos cards e consumidores de descoberta do gateway. |
| Workflows, gatilhos, sequência e limites | `.github/agents/routing-graph.yaml`, schema e compilação do runner. O renderizador consome os metadados de apresentação declarados e escreve as regiões geradas. |
| Modelo e capacidade | Cards, configuração canônica de modelos e binding efetivo do host. Inventariar o proprietário por campo e medir quais consumidores validam a projeção. |
| Skills | Manifestos, conteúdo da skill e referências no catálogo/cards. Verificar existência e consistência com os validadores atuais. |
| Agency Score | Contrato normativo da skill, identificação dos agentes ativos no catálogo e cards. A matriz é a projeção documental dos papéis e controles. |

## Validação e critérios de aceitação

- Testes de roteamento, contrato de handoff, runner e gateway nas entradas normais, com SDK simulado onde couber. As regressões cobrem gatilho específico, conflito entre gatilhos, fallback, sessão, stack, autorização e transições.
- Executar as suítes completas do runner, gateway e governança após os testes focados. Registrar totais, xfails e a evidência de qualquer falha. Rodar `python -m tools.governance_sync --check` antes e depois do patch. Confirmar que duas passagens de `--apply` produzem o mesmo conteúdo.
- Comparar somente o patch da Fase C com a allowlist, a partir do estado local registrado antes da implementação. Fazer revisão pós-execução e registrar os controles cuja prova depende do consumidor ou do host.

## Reversão

Preservar o estado local anterior por arquivo. Se um lote precisar ser revertido, remover apenas seu patch e restaurar as projeções pela fonte daquele estado. Reexecutar os testes focados e o check de sincronização.

## Parecer do Revisor Cético Pré-HITL (R-064)

Revisão direta do Codex conforme a instrução para trabalhar sem subagentes. A independência da revisão é a ressalva registrada. O plano define a precedência dos gatilhos, a compatibilidade em conflitos, a allowlist nominal e os pontos de prova. Lacunas de enforcement fora da allowlist serão tratadas como achados sujeitos a novo Gate 2.

## Aprovação humana (R-064)

Gate 2 aprovado pelo usuário em 2026-11-30.


## Recibo de execução da Fase C

A seleção de agente mantém a normalização, os limiares, a margem e a prioridade existentes. Dentro dos workflows elegíveis para o agente escolhido, um único workflow com gatilho reconhecido decide o resultado. Com zero ou mais de um workflow correspondente, vale a ordem declarada. O pipeline do gateway preserva o motivo quando utiliza a decisão do roteador. Retomada sem deriva, checkpoints e decisões próprias do gateway continuam usando seus caminhos atuais.

A matriz de Agency Score foi alinhada aos 34 agentes ativos, distribuídos em 11/2/1/20. A auditoria verifica identificadores, contagem e cobertura do catálogo. O grafo, seu schema e os IDs de workflows permaneceram com o mesmo conteúdo. `model-profiles.yaml` é a fonte dos perfis e dos defaults, e `model-allowlist.yaml` delimita os modelos permitidos. A auditoria verifica a paridade desses dados com o catálogo e o frontmatter dos cards. Os manifests de skills permanecem a fonte do conteúdo e da identidade de cada skill.

### Controles nos pontos de entrada

| Consumidor | Condição e resultado observado | Evidência |
| --- | --- | --- |
| Router e gateway | Um gatilho único escolhe o workflow entre alternativas do mesmo papel. Gatilhos conflitantes seguem a ordem declarada. Uma sessão sem deriva preserva o workflow ativo. | `test_workflow_spec_gatilhos.py` e `test_governance_pipeline.py`, incluindo um turno de release com o grafo real. |
| Runner de auditoria | Teto de turnos ou de premium requests retorna `budget_exhausted`. O handler recusa escrita e leitura fora do escopo. O helper de handoff rejeita payload inválido e destino fora dos candidatos. | `test_runner_agent_audit.py` e `test_TC12_handoff_contract.py`. O teste integrado usa SDK simulado. |
| Gateway HTTP | Orçamento diário esgotado retorna HTTP 429. Resposta inválida a checkpoint mantém o bloqueio; transição ilegal recebe resposta controlada. O handler limita leitura e escrita ao projeto registrado e a escrita depende das guardas de workflow. | `test_governance_phase4.py`, `test_governance_phase5.py` e `test_permission_policy.py`. |
| Hook do host | Mutação sem recibo, desvio da allowlist e execução com plano em DRAFT são bloqueados. O recibo válido dentro da allowlist é aceito. | `tests/operational_flow/test_stop_hook_receipt_validator.py`, com execução do validador em ambientes temporários. |

### Limites verificados

- O campo de motivo explica a seleção de workflow depois da classificação de agente. A expressão isolada `/craft-prompt` fica no fallback do grafo atual, como antes, e o endpoint de catálogo de comandos lista as opções para a interface.
- `criar_delegar_tool` monta um callback validado nos testes, mas o cliente real do runner registra apenas o bridge de permissões. A cobertura atual demonstra o contrato do helper e o caminho com SDK simulado. O [Gate 1 da Fase D](../governance/20261130-090000-governance-maintenance-runtime-fase-d.md) inclui verificar o registro efetivo da ferramenta no SDK.
- No gateway, o checkpoint e a autorização por projeto são guardas em execução. A validação do plano físico e da allowlist do plano foi demonstrada no hook do host. O evento de conclusão do SDK gravado pelo gateway fornece contagens e motivo de parada, com alcance diferente do recibo de governança.
- O texto de referência na skill ainda menciona 64 agentes, em arquivo fora da allowlist desta fase. A matriz validada cobre os 34 ativos.

### Verificação final

- Runner: 495 testes passaram. Gateway: 393 passaram. Gate canônico de CI: 1153 passaram e 5 falhas esperadas por bits de execução no índice Git.
- Sincronização: 21 artefatos, zero drift. Os hashes das projeções de workflow ficaram iguais antes e depois de dois `--apply`.
- A rodada ampliada na raiz teve 1453 testes aprovados, duas falhas por testes antigos do visualizador que ainda exigem routers e arquitetos por stack, e três erros de coleta de OpenTelemetry por falta de Pydantic na venv da raiz. A reexecução do OpenTelemetry com a venv do gateway passou em 19 testes.
- Revisão direta pós-execução: alterações da Fase C conferidas contra a lista aprovada e `git diff --check` sem erro nos arquivos rastreados do lote. A allowlist e o diagnóstico limitam as correções que seguem para o planejamento da Fase D.
