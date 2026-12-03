---
status: DRAFT
approved: false
author: Codex
author_ref: Codex
plan_type: implementation
tier: full
created_at: "2026-12-01"
date: "2026-12-01"
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
session_id: sess-governance-kernel-20261130
workflow_trace_id: wf-governance-kernel-20261130
parent_plan_ref: docs/plans/governance/20261130-180000-governance-maintenance-governance-kernel.md
related-planning-doc: docs/plans/governance/20261130-180000-governance-maintenance-governance-kernel.md
plan_ref: docs/plans/implementation/20261201-090000-governance-maintenance-fechamento-missao-01.md
reversibility: T2
progress: 0
baseline_commit: 6c5cad28fb42d05e5a075aa79df70fc08a42a368
review_verdict: PENDING
review_rounds: 0
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: PENDING
  author_ref: Codex
rollback_plan:
  estrategia: restaurar somente o diff aprovado de cada lote
  condicao: manter apply indisponível quando a garantia de escrita faltar
allowed_files:
  - docs/plans/implementation/20261201-090000-governance-maintenance-fechamento-missao-01.md
  - docs/plans/implementation/20261130-181000-governance-maintenance-governance-kernel.md
  - docs/guides/governance-kernel.md
  - deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
  - deploy/local-chat-gateway/src/local_chat_gateway/config.py
  - deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
  - deploy/local-chat-gateway/src/local_chat_gateway/plan_attestation.py
  - deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
  - deploy/local-chat-gateway/src/local_chat_gateway/session_store.py
  - deploy/local-chat-gateway/src/local_chat_gateway/workspace_writer.py
  - deploy/local-chat-gateway/tests/unit/test_permission_policy.py
  - deploy/local-chat-gateway/tests/unit/test_plan_attestation.py
  - deploy/local-chat-gateway/tests/unit/test_sdk_session.py
  - deploy/local-chat-gateway/tests/unit/test_workspace_writer.py
  - deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
  - deploy/local-chat-gateway/tests/integration/test_session_store.py
  - tools/headless-governance-runner/src/governance_runner/policy.py
  - tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py
  - tools/hooks/validate_step_receipt.js
  - tests/operational_flow/governance_kernel_cases.json
  - tests/operational_flow/test_stop_hook_receipt_validator.py
---

# Fechamento técnico da Missão 01

## Contexto e objetivos

O PR #75 foi mesclado em `develop`. A ponta observada `6c5cad2` tem a mesma árvore do commit `d0a59f9` que passou pelos seis checks do PR. O [Gate 2 original](20261130-181000-governance-maintenance-governance-kernel.md) registra T-24 e a redução líquida como pendências. Foram preservados dez caminhos locais preexistentes.

A autorização física do AG-UI depende de um executor de efeito protegido. No SDK instalado, a resposta `PermissionDecisionApproveOnce` só aceita o indicador de que houve interação. A API oferece ferramentas com handler controlado pelo host. O Gateway já bloqueia a escrita sem capacidade vinculada. O Docker do checkout monta projetos em modo somente leitura por padrão e executa o serviço com UID 10001. O daemon Linux não respondeu e o WSL só listou a distribuição do Docker no ambiente local inicial. A prova POSIX deverá rodar em executor Linux disponível, inclusive o CI existente, caso o ambiente local continue indisponível.

O recorte congelado mede 209→416 ramos Python e 33→60 ramos JavaScript. Gateway responde por 338 ramos após a primeira entrega. Os 172 ramos dos auxiliares novos do Gateway incluem controles obrigatórios, com 99 no provedor de atestação e 33 na prova de efeito e ambiente. A queda necessária é de 208 em Python e 28 em JavaScript para ficar abaixo de cada baseline. Um lote inicial de equivalência mede o potencial antes de comprometer alterações maiores.

## Estratégia e alternativas

**Escopo:** fixar o contrato comum de caminhos e `allowed_files` com fixtures de padrões válidos, inválidos, literais e Windows. Compartilhar predicados Python onde as regras forem equivalentes e reutilizar o resultado normalizado na mesma operação. O JavaScript mantém seu executor e consome a mesma semântica portátil. Documentar e testar diferenças legítimas, como observação Git e escopo de microtarefa do Stop e autoridade do provedor no Gateway.

**Escrita real:** avaliar primeiro um executor com garantia nativa verificável. Se o SDK oferecer apenas autorização antecipada, usar um handler do Gateway com ferramenta explícita e escopo estreito dentro da sessão AG-UI existente. A solicitação do modelo é uma proposta de caminho e conteúdo. O Gateway controla a prévia, o vínculo e a concessão. Reutilizar a decisão de política antes e depois da espera com evidências atualizadas. O executor deve revalidar a prova, operar sobre alvo e conteúdo precisos, serializar alterações concorrentes sob a autoridade de escrita da implantação, registrar o resultado do efeito e recusar ambientes sem essa garantia. Para substituição, publicação atômica e CAS de conteúdo são garantias distintas. Uma substituição atômica genérica não prova que o conteúdo anterior ainda é o aprovado.

**Capacidade de implantação:** exigir evidência de que o SDK e outros escritores fora da autoridade do Gateway não podem alterar o espaço durante o efeito, ou uma primitiva real que condicione a mutação ao estado verificado. Verificar essa premissa no perfil POSIX escolhido com tentativas independentes de escrita e troca de ancestral. Permissões, variáveis e locks cooperativos isolados não provam essa capacidade. Se a topologia atual exigir ampliação de permissões, novo isolamento de implantação ou arquivos fora da allowlist, interromper o lote de escrita e reabrir o Gate 2 com os alvos exatos. Manter a recusa em hosts sem capacidade.

**Alternativas descartadas:** liberar o `ApproveOnce` padrão, substituir apenas a lógica de CAS por `os.replace`, mover ramos para omiti-los da medição, introduzir engine de regras, mesclar execução Python no hook JS ou alterar o critério de aceite sem aprovação expressa.

## Execução e verificação

| Microtarefa | Alvos | DoD |
| --- | --- | --- |
| T-01 Congelar baseline | guia; Gate 2 original | comparar a árvore e recontar por símbolo. |
| T-02 Caracterizar gramática de escopo | fixtures comuns | registrar padrões, caminhos e resultados esperados. |
| T-03 Testar paridade no Stop | teste operacional; fixtures comuns | executar casos portáteis e regressão 8.3. |
| T-04 Extrair predicado comum Python | policy.py; teste do kernel | provar glob, literal e escopo inválido. |
| T-05 Migrar escopo do plano | plan_attestation.py; teste de atestação | preservar hashes, validade, origem e razões. |
| T-06 Migrar caminho do Gateway | permission_policy.py; teste de política | preservar bloqueios de caminho e modos. |
| T-07 Provar isolamento do escritor | workspace_writer.py; teste do escritor | ensaio POSIX com principal independente e fail-closed no Windows. |
| T-08 Provar publicação física | workspace_writer.py; teste do escritor | comparar conteúdo, alvo e concorrência; recusar deriva. |
| T-09 Confinar a configuração de aplicação | config.py; teste do escritor | ausência de capacidade não habilita mutação. |
| T-10 Integrar autorização de escrita à rota | api/routes.py; teste de integração AG-UI | manter projeto, sessão, operador, plano e rotas públicas. |
| T-11 Unificar revalidação de efeito no SDK | sdk_session.py; teste SDK | preservar ordem antes/depois e prova atualizada. |
| T-12 Manter consumo único e rollback | session_store.py; teste do store | apenas uma concessão vence; falha não reaplica. |
| T-13 Provar T-24 no fluxo real | teste de integração AG-UI | HTTP operador, bytes em disco, replay e deriva recusados. |
| T-14 Simplificar normalização no Stop | validador JS; teste operacional | paridade de escopo, 8.3, rename e três estados de Git. |
| T-15 Registrar resultados e preparar PR | guia; ambos os Gate 2 | diff territorial, recontagem, testes, revisão e rastreio. |

- [ ] T-01 Congelar baseline {paralelizavel: false, responsavel: "@developer"}
- [ ] T-02 Caracterizar gramática de escopo {paralelizavel: false, responsavel: "@developer"}
- [ ] T-03 Testar paridade no Stop {paralelizavel: false, responsavel: "@developer"}
- [ ] T-04 Extrair predicado comum Python {paralelizavel: false, responsavel: "@developer"}
- [ ] T-05 Migrar escopo do plano {paralelizavel: false, responsavel: "@developer"}
- [ ] T-06 Migrar caminho do Gateway {paralelizavel: false, responsavel: "@developer"}
- [ ] T-07 Provar isolamento do escritor {paralelizavel: false, responsavel: "@developer"}
- [ ] T-08 Provar publicação física {paralelizavel: false, responsavel: "@developer"}
- [ ] T-09 Confinar a configuração de aplicação {paralelizavel: false, responsavel: "@developer"}
- [ ] T-10 Integrar autorização de escrita à rota {paralelizavel: false, responsavel: "@developer"}
- [ ] T-11 Unificar revalidação de efeito no SDK {paralelizavel: false, responsavel: "@developer"}
- [ ] T-12 Manter consumo único e rollback {paralelizavel: false, responsavel: "@developer"}
- [ ] T-13 Provar T-24 no fluxo real {paralelizavel: false, responsavel: "@developer"}
- [ ] T-14 Simplificar normalização no Stop {paralelizavel: false, responsavel: "@developer"}
- [ ] T-15 Registrar resultados e preparar PR {paralelizavel: false, responsavel: "Codex"}

Progresso: 0/15 tarefas concluídas

Comandos de verificação: `python -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests`, `python -m pytest -q tools/headless-governance-runner/tests`, `python -m pytest -q tests/operational_flow tests/routing_gate tests/governance_audit`, `python -m tests.evals.evolution_pair_eval --baseline-ref 8b332c6e3ae060f5b7b09f7a6e7ee58d7ce22d68`, `node --check tools/hooks/validate_step_receipt.js` e `python -m tools.governance_sync --check`.

R-055 acompanha reutilização dos predicados, elimina duplicação somente após paridade e mantém o grafo e a sincronização canônicos. A medição CA-04 usa o inventário do Gate 2 original, incluindo decisões movidas e código novo do executor. Publicar ramo e proprietário de cada predicado, números legado e líquido e acréscimos necessários de segurança. Se não houver redução líquida mantendo os controles, mostrar os resultados e manter aberto o critério original. Uma mudança do critério exige decisão humana expressa.

## Segurança, rollback e publicação

Preservar identidade do operador, plano físico atestado, escopo, vigência, autorização por projeto, checkpoint, validade e consumo de uso único. Isolar fonte administrativa e SDK. Usar hashes de conteúdo, nunca o texto de uma afirmação do modelo como prova. Auditar códigos estáveis com evidência mínima, sem segredos ou conteúdo do diff. Cobrir concorrência, cancelamento, falha do adapter e recuperação após interrupção. Concessão consumida com efeito incerto exige inspeção antes de nova solicitação.

Registrar a alteração do arquivo somente após observar o efeito real. Em rollback, restaurar o diff do lote preservando os arquivos locais preexistentes, concessões e registros de auditoria. Restaurar o bloqueio de aplicação se a garantia for retirada. Validar `git diff --check`, a allowlist e a linhagem do plano. O PR aponta para `develop`. A promoção da missão a `COMPLETED` depende de T-24 com arquivo real, redução líquida no recorte original e revisão pós-execução R-064/R-065.

## Checklist defensivo pré-code-review

- [ ] Tool de escrita tem escopo e autoridade verificados.
- [ ] Provas ausentes ou ambíguas bloqueiam efeitos.
- [ ] Uso único e revalidação preservados sob concorrência.
- [ ] Saídas públicas e hosts read-only preservados.
- [ ] Evidências auditáveis sem dados sensíveis.
- [ ] Rollback e suíte crítica reproduzíveis.

## Revisão pré-HITL

A estrutura e o escopo são verificados de forma direta, conforme a restrição de conduzir sem subagentes. A aprovação vigente no Gate 1 cobre o objetivo da missão. A mudança do executor e a nova allowlist precisam de aprovação específica deste plano antes de editar código.
