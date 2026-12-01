---
status: APPROVED
approved: true
approved_by: usuário
approved_at: "2026-11-30"
author: Codex
plan_type: governance
created_at: "2026-11-30"
date: "2026-11-30"
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
session_id: sess-governance-kernel-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-governance-kernel-20261130
parent_plan_ref: "N/A — plano raiz"
related-planning-doc: "N/A — plano raiz (WORKFLOW-GOVERNANCE-MAINTENANCE)"
baseline_commit: 9b4e0ee65c0e8025674cf5f17d83b13870c96763
review_verdict: PASS_WITH_NITS
review_tier1: PASS
review_tier2: PASS_WITH_NITS
review_rounds: 1
reviewer: "@plan-critic"
critic_rubric_gaps: [T2-TEST]
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: Codex
allowed_files:
  - docs/plans/governance/20261130-180000-governance-maintenance-governance-kernel.md
---

# Missão 01 — Consolidação do Governance Kernel

## 1. Contexto e objetivo

Consolidar decisões determinísticas de governança reutilizáveis pelos hosts do repositório, com equivalência verificável para controles comparáveis e declaração explícita das capacidades de cada fronteira. Uma ação crítica requer identidade autenticada, escopo e evidência verificável. Afirmações do modelo entram como dados a validar.

### Baseline

- A `develop` local, a referência local `origin/develop` e a ponta remota verificada com `git ls-remote` apontavam para `9b4e0ee65c0e8025674cf5f17d83b13870c96763`. O checkout já sinalizava seis arquivos `governance_runner.egg-info` com avisos LF/CRLF e quatro arquivos não rastreados alheios à missão. `git diff --numstat` não acusou diferenças de conteúdo nos rastreados.
- Python 3.12.4, pytest 9.0.3 e Node 24.15.0, com os pacotes Python desta árvore. Baseline focada: Gateway 139 testes passaram (um aviso preexistente do FastAPI TestClient), Headless 88 passaram, integração do recibo JS 9 passaram, `node --check tools/hooks/validate_step_receipt.js` passou e `python -m tools.governance_sync --check` verificou 21 artefatos sem deriva.
- Baseline focada totalizou 236 testes aprovados. A primeira tentativa das suítes amplas atingiu o limite de 210 s por grupo. A segunda perdeu o transporte do context-mode após 300 s. As duas tentativas ficaram sem totais conclusivos.
- **Origem upstream.** PRs #70–#73 consolidaram a governança e o roteamento até o commit de baseline. O Gateway já usa APIs do pacote do runner.
- **Análise de escape.** Testes unitários de contrato não comprovam enforcement na entrada real. Frontmatter, recibo, eventos e declarações do modelo representam evidências de naturezas distintas. Faltam testes pareados entre fronteiras.
- **Neutralização na fonte.** Definir autoridade e proprietário de cada decisão, compartilhar as funções de mesma semântica e provar o comportamento por host antes de remover qualquer checagem.

### Matriz de políticas

| Regra e dono canônico | Implementação e consumidores atuais | Divergência e controle proposto |
| --- | --- | --- |
| Permissão, decisão de segurança e agência. R-025 e [matriz de agency score](../../../.github/skills/agent-safety-guardrails/references/agency-score-matrix.md). | Gateway `permission_policy.py` classifica leitura, shell e MCP e registra motivos de escrita. `sdk_session.py` duplica checagens nativas entre callbacks. Headless `runner/sdk_adapter.py` restringe o SDK à auditoria read-only, com recusa de escrita, shell, rede e operações desconhecidas. | Compartilhar restrições de ator e operação normalizados. O Gateway precisa de entradas explícitas de plano, escopo e concessão verificada. Preservar reconhecimento de tools e restrições por host. |
| Gate de plano e revisão. [R-064/R-065](../../../CLAUDE.md) e [frontmatter R-064](../../../.github/skills/plan-conformance-patterns/references/plan-frontmatter-r064.md). | Gateway checa deriva, transição e checkpoint em `permission_policy.py`; `tools/hooks/validate_step_receipt.js` verifica existência e estado de plano no Stop. O caso de uso Headless em produção é read-only. | Preservar revisão, aprovação humana e evidência física como checagens distintas. Vincular prova do plano ao projeto, revisão e escopo. |
| Handoff, delegação plana e Zero Impersonation. [Grafo](../../../.github/agents/routing-graph.yaml) e [invariantes](../../../.github/agents/workflows/invariantes-e-protocolos.md). | Gateway reexporta `routing/handoff.validar_handoff` via `governance.py`. Validador confere campos, coerência, segredos e autodelegação. Headless SDK restringe a ferramenta ao delegado escolhido. | O validador de formato recebe emissor declarado. O adapter deve prover identidade autenticada e distinguir registro de tool indisponível de delegação confirmada pelo host. |
| Transição e circuit breakers. R-037/R-050/R-052/R-053, grafo e invariantes. | Gateway `governance_pipeline.avaliar_transicao` adapta `routing/state_machine.transicionar`. Headless `runner/use_cases.py` aplica orçamento e consulta grafo no caminho read-only; esse caminho não usa a máquina de estados. | HITL na máquina usa identificadores de etapa. Caracterizar a projeção de `checkpoint_humano` e `checkpoint_final`. Preservar orçamento, retry e restrições de salto. |
| Allowed files, contenção e isolamento. [Conformidade de plano](../../../.github/skills/plan-conformance-patterns/SKILL.md), plano físico e regra de projeto. | Gateway `routes.py` vincula projeto; `permission_policy.py` resolve contenção e caminhos sensíveis. Headless limita leitura ao diff esperado. Stop confronta `allowed_files` e microtarefas com Git observado. | Compartilhar semântica somente na interseção, incluindo normalização, links, escopo ausente, Windows/POSIX e distinção entre Git vazio e Git indisponível. |
| Checkpoint e aprovação humana. R-064 e invariantes. | Gateway associa checkpoint a projeto e sessão em `routes.py` e usa CAS SQLite em `SessionStore.persistir_estado_turno`. AG-UI solicita aprovação do diff com identificador de uso único, tempo limite e limpeza. Endpoint compatível com OpenAI recusa aplicação. | Checkpoint e concessão de efeito são evidências distintas. Revalidar sessão, projeto, revisão, efeito e escopo após espera, antes de autorizar escrita. Preservar CAS e os formatos e identificadores dos endpoints. |
| Recibo e evidência observada. [Schema de recibo](../../../.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml). | `.github/hooks/context-mode.json` aciona `tools/hooks/validate_step_receipt.js`, que confronta plano e recibo físicos com mudanças Git, escopo e microtarefas e emite auditoria. | O hook é detectivo. Ausência de Node ou script pode fazer o wrapper pular a checagem. Classificar estado indisponível ou degradado com evidência; jamais inferir autorização preventiva de um recibo. |

Arquivos abreviados pertencem a `deploy/local-chat-gateway/src/local_chat_gateway/` ou `tools/headless-governance-runner/src/governance_runner/`.

## 2. Opções consideradas e decisão técnica

**Antes.** Gateway e Headless compartilham lógica de roteamento, mas compõem as autorizações com insumos específicos do host. O hook em JavaScript observa efeitos após o turno.

**Depois proposto.** Evoluir o pacote `governance_runner` já importado pelo Gateway. Reutilizar o grafo, o handoff, as transições e o orçamento existentes. Extrair o mínimo de funções puras com semântica comum e introduzir decisões estruturadas com `allowed`, `reason_code`, `policy_id`, `required_gate`, `scope` e referências mínimas de `evidence`. Os adapters Python traduzem eventos e fornecem ator, projeto/raiz, relógio, plano, capacidade e prova da concessão conforme efeito. Sessão, SDK, relógio, Git e persistência continuam na borda. O Stop permanece em JavaScript e compartilha dados de conformidade apenas na interseção semântica.

| Opção | Trade-off |
| --- | --- |
| Evoluir o pacote existente e compartilhar fixtures na fronteira JS | Reusa o contrato Python e evita acoplamento de runtime no Stop. |
| Compartilhar somente schemas e testes | Expõe divergências, mas preserva duplicação das decisões Python. |
| Criar serviço ou framework de regras | Acrescenta distribuição, estado e operação para decisões locais. |

## 3. Alternativas rejeitadas

Serviço, banco adicional, bridge JavaScript–Python e framework acrescentariam dependências ou superfície operacional. A reimplementação do grafo e da máquina de estados replicaria decisões existentes. A migração parte de um teste de caracterização e só retira uma checagem após provar equivalência no consumidor.

## 4. Escopo delimitado, arquivos impactados e não-escopo

A allowlist deste Gate 1 contém um arquivo, o próprio plano. Após aprovação de escopo, o Gate 2 de tier `full` em `docs/plans/implementation/` enumera os caminhos exatos para regras, adapters, fixtures, testes e documentação antes de qualquer mutação de código. Sequência proposta: caracterização, extração, migração incremental Python, interseção JS e conformidade pós-execução. Cada lote tem rollback próprio.

Ficam fora do escopo mudanças de roteamento por intenção, topologia e catálogo sem relação com a política, novos runtimes, dependências, commit e push.

| R-055 | Diagnóstico do Gate 1 | Evidência no Gate 2 |
| --- | --- | --- |
| Q1 — reutilização | Dependência em `governance_runner` e funções de roteamento, handoff, transição e orçamento. | Listar candidatos e testes reaproveitados por lote. |
| Q2 — duplicação | Verificações nativas em callbacks SDK e predicados de escopo parcialmente sobrepostos. | Listar predicados e provar equivalência antes das remoções. |
| Q3 — sincronização | A materialização deste documento não altera fontes ou projeções da malha. | Enumerar consumidores e projeções de cada fonte alterada e executar `python -m tools.governance_sync --check`. |

## 5. Microtarefas atômicas

| ID | Responsável | target_files | verification_command | DoD |
| --- | --- | --- | --- | --- |
| T-01 | `@docs-engineer` | `docs/plans/governance/20261130-180000-governance-maintenance-governance-kernel.md` | `python -m tools.plan_lineage_query --strict --workflow-trace-id wf-governance-kernel-20261130 --format json` | Plano DRAFT físico tem schema v2 válido e uma entrada na allowlist. |
| T-02 | `@plan-critic` | Nenhum, revisão read-only | `python -m tools.plan_lineage_query --strict --workflow-trace-id wf-governance-kernel-20261130 --format json` | Parecer independente pré-HITL conforme os dois tiers aplicáveis. |
| T-03 | `@docs-engineer` | `docs/plans/governance/20261130-180000-governance-maintenance-governance-kernel.md` | `python -m tools.plan_lineage_query --strict --workflow-trace-id wf-governance-kernel-20261130 --format json` | Parecer recebido refletido no plano e nos campos v2; promoção reservada à aprovação humana. |

## 6. Riscos técnicos, blast radius e rollback

| Risco residual | Contenção |
| --- | --- |
| Prova antiga após espera ou mudança de contexto | Revalidar projeto, identidade, revisão, escopo e efeito; testar prazo, uso único e concorrência. |
| Evidência ausente ou comunicação com adapter interrompida | Recusar efeito crítico e manter registrado o motivo e a capacidade indisponível. |
| Identidade autenticada confundida com declaração ou frontmatter | Exigir vínculo auditável entre ator, aprovação, plano e escopo; exercitar entradas legadas e provas insuficientes. |
| Diferenças de filesystem ou indisponibilidade de Node/Git/baseline | Cobrir Windows e POSIX; caracterizar o Stop como detectivo e distinguir prova vazia de indisponível. |

O raio do Gate 1 é um documento novo. Se o escopo for recusado, registrar a decisão no plano. Numa execução aprovada, o raio inclui callbacks de permissão, APIs no pacote compartilhado, sessão/projeto e Stop hook. Se a paridade falhar, interromper a promoção e restaurar somente o diff autorizado do lote a partir da imagem pré-lote após conferir a allowlist. Preservar alterações locais anteriores e evidência de auditoria. Manter as mutações afetadas desabilitadas enquanto as garantias estiverem indisponíveis e reexecutar os casos críticos sobre o estado restaurado. O Gate 2 especifica a reversão por arquivo e verifica a compatibilidade com dados legados.

## 7. Critérios de aceitação e verificação

### Capacidades por host

| Host | Enforcements demonstráveis hoje | Condição da verificação futura |
| --- | --- | --- |
| Gateway AG-UI | Preventivo em permissões nativas, projeto e aprovação humana de diff. | Provar vínculo do plano e escopo à própria operação e revalidação pós-HITL. |
| Gateway OpenAI compatível | Preventivo em permissões e recusa de aplicação. | Preservar a recusa e os formatos públicos. |
| Headless SDK | Preventivo para auditoria read-only, escopo do diff, orçamento e delegado escolhido. | Distinguir capacidade de tool indisponível. A máquina de estados tem testes, mas carece de consumidor no caminho produtivo auditado. |
| Copilot/Stop hook | Detectivo para recibo/plano físico e alterações Git confrontáveis. | Identificar indisponibilidade ou degradação e declarar cobertura de cada prova. |

### Conformidade por fixture

| Cenário | Resultado exigido |
| --- | --- |
| Escrita por agente read-only | Gateway/Headless recusam antes do efeito. |
| Mutação sem plano aprovado | Gateway recusa efeito que exige plano. Stop identifica prova documental insuficiente no seu contrato. |
| Handoff não autorizado | O host Python com essa capacidade recusa rota ou identidade indevida. |
| Transição inválida | Gateway e máquina pura recusam. Headless declara ausência de consumidor no caminho auditado. |
| Checkpoint de outro projeto | Gateway recusa e preserva o checkpoint válido. |
| Aprovação expirada | Gateway recusa o efeito. |
| Aprovação reutilizada | Gateway aceita no máximo um efeito autorizado, inclusive sob disputa. |
| Path traversal | O controle aplicável recusa alvo fora da raiz; Stop verifica a parcela física equivalente. |
| Operação fora de allowed_files | Gateway recusa efeito e Stop reporta divergência observada conforme seu contrato. |
| Mudança de escopo | Prova anterior fica inválida. Stop reporta divergência quando observável. |
| Capacidade indisponível | Adapter explicita a capacidade ausente e recusa efeito que dependa dela. |
| Falha de comunicação com adapter | Efeito crítico recusado e motivo auditável, sem registrar a concessão como efeito bem-sucedido. |

- **CA-01.** Inventário atualizado com fonte, dono e consumidor para todas as políticas. Preservar endpoints, identificadores e retornos existentes.
- **CA-02.** As 12 fixtures verificam decisão e efeito por capacidade. Cobrir fluxos válidos e regressões por entradas reais Python, além de funções puras. O JS consome a interseção aplicável.
- **CA-03.** Executar `deploy/local-chat-gateway/tests`, `tools/headless-governance-runner`, `tests/governance_audit`, `tests/routing_gate`, `tests/operational_flow` e, em particular, `tests/operational_flow/test_stop_hook_receipt_validator.py`. Registrar comandos, contagens e ambiente antes/depois. Lacunas de baseline incluem paridade entre hosts, autoridade da aprovação e equivalência entre callbacks.
- **CA-04.** Antes de alterar código, congelar no Gate 2 a lista de predicados e ramos candidatos e o procedimento de medição. Usar o mesmo recorte antes/depois para medir quantidade de implementações por predicado e ramos de decisão, incluindo núcleo e adapters. Publicar inventário de contagem, total e redução líquida, distinguindo novos requisitos da migração dos ramos existentes.
- **CA-05.** Preservar reconhecimento de ferramentas nativas e todas as recusas. Evidência ausente, recusa, expiração, reutilização e deriva de escopo são insuficientes para aprovação. Manter razões estáveis e referências mínimas de evidência confiável nas decisões de aprovação/recibo, com dados sensíveis excluídos. Bloqueios R-065 suspendem promoção. A entrega inclui resultados, matriz de conformidade, arquitetura, riscos residuais e rollback por lote.

## 8. Modelagem de ameaças e requisitos de segurança

Para falsificação e elevação de privilégio, exigir identidade autenticada do host e correspondência de projeto, operação e escopo. Para adulteração e repúdio, registrar evidência imutável ou revalidada de plano, checkpoint, aprovação e recibo. Para exposição de dados, limitar evidência de auditoria a referências operacionais e excluir segredos, prompts e conteúdo de diffs. Para indisponibilidade, preservar circuit breakers e exigir confirmação das capacidades da qual depende a autorização do efeito.

## Parecer do Revisor Cético Pré-HITL (R-064)

- `review_verdict` `PASS_WITH_NITS`
- `review_rounds` 1 de 2
- `reviewer` `@plan-critic` (subagente Codex na função de revisor)
- `review_tier1` `PASS`. A validação canônica do schema retornou código 0, com um plano e zero erros.
- `review_tier2` `PASS_WITH_NITS`. A revisão verificou Q0 e Q1–Q3, gates, evidência e rollback, capacidades por host, as 12 fixtures e controles de evidência ausente, concorrência e reutilização.
- Severidades registradas: zero BLOCKER, HIGH, MEDIUM ou LOW e um NIT.

| Achado | Tipo | Evidência | Responsável | Disposição |
| --- | --- | --- | --- | --- |
| NIT T2-TEST/M12 | Conteúdo | § 7, CA-04, linha 137 da versão revisada | Codex | Incorporado ao CA-04. Congelar candidatos e procedimento de medição no Gate 2 antes de editar código. |

## Aprovação humana do Gate 1

Aprovado em 2026-11-30. Em resposta ao pedido de aprovação explícita deste gate, a pessoa usuária escreveu: `prossiga ate a implementacao e PR para develop`. O Gate 2 tem revisão e aprovação próprias.
