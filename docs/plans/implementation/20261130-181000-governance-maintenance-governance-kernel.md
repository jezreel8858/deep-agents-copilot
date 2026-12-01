---
status: REVIEW_PENDING
approved: true
approved_by: usuário
approved_at: "2026-11-30"
author: Codex
plan_type: implementation
tier: full
reversibility: T2
progress: 97
created_at: "2026-11-30"
date: "2026-11-30"
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
session_id: sess-governance-kernel-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-governance-kernel-20261130
parent_plan_ref: docs/plans/governance/20261130-180000-governance-maintenance-governance-kernel.md
related-planning-doc: docs/plans/governance/20261130-180000-governance-maintenance-governance-kernel.md
plan_ref: docs/plans/implementation/20261130-181000-governance-maintenance-governance-kernel.md
baseline_commit: 9b4e0ee65c0e8025674cf5f17d83b13870c96763
review_verdict: PASS
review_tier1: PASS
review_tier2: PASS
review_rounds: 2
reviewer: "@plan-critic"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: PASS
  author_ref: Codex
rollback_plan:
  estrategia: preservar_estado_pre_lote_e_reverter_patch_autorizado
  criterio: Recusar mutações sem garantias e executar os testes críticos após a reversão.
allowed_files:
  - .github/agents/workflows/invariantes-e-protocolos.md
  - deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
  - deploy/local-chat-gateway/src/local_chat_gateway/config.py
  - deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py
  - deploy/local-chat-gateway/src/local_chat_gateway/plan_attestation.py
  - deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py
  - deploy/local-chat-gateway/src/local_chat_gateway/session_store.py
  - deploy/local-chat-gateway/tests/integration/test_governance_phase4.py
  - deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
  - deploy/local-chat-gateway/tests/integration/test_session_store.py
  - deploy/local-chat-gateway/tests/unit/test_config.py
  - deploy/local-chat-gateway/tests/unit/test_permission_policy.py
  - deploy/local-chat-gateway/tests/unit/test_plan_attestation.py
  - deploy/local-chat-gateway/tests/unit/test_sdk_session.py
  - docs/guides/governance-kernel.md
  - docs/plans/implementation/20261130-181000-governance-maintenance-governance-kernel.md
  - tests/operational_flow/governance_kernel_cases.json
  - tests/operational_flow/test_stop_hook_receipt_validator.py
  - tools/headless-governance-runner/src/governance_runner/cli.py
  - tools/headless-governance-runner/src/governance_runner/policy.py
  - tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py
  - tools/headless-governance-runner/src/governance_runner/runner/use_cases.py
  - tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py
  - tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py
  - tools/hooks/validate_step_receipt.js
---

# Implementação do Governance Kernel

## 1. Contexto e objetivo

O [Gate 1](../governance/20261130-180000-governance-maintenance-governance-kernel.md) aprovou o escopo e registrou 236 testes focados aprovados, verificação do JS e 21 artefatos normativos sincronizados no baseline `9b4e0ee`. Duas tentativas amplas ficaram sem totais conclusivos por limite/indisponibilidade do executor. Uma nova execução independente confirmou Gateway integração 74 aprovados, Gateway unitária 345 aprovados e um teste CodeGraph que excedeu 4 s e passou na repetição isolada, fluxos operacionais 54 aprovados e roteamento/governança 1.101 aprovados e 5 `xfail`. A suíte Headless teve 531 aprovados em 504,75 s. A nova verificação de sincronização auditou 21 artefatos sem deriva. Registrar resultados e ambiente no guia de evidências.

**Origem upstream.** O Gateway já consome `governance_runner`. O enforcement disperso persiste nos callbacks do SDK e nas fronteiras que conhecem ao mesmo tempo o projeto, o ator, o plano e a operação.

**Análise de escape.** A cobertura isolada de grafo/handoff, estado de plano e recibo deixa sem caracterização a autoridade da entrada real, a concessão que sobrevive a mudanças de contexto e a ausência de evidência do host.

**Neutralização na fonte.** Reusar as decisões compartilhadas e normalizar provas confiáveis na borda. Testes de contrato e efeito nas entradas reais sustentam a remoção de checagens duplicadas.

O Gate 2 cobre segurança e múltiplas camadas. A mutação de código decorre de aprovação humana explícita deste plano após parecer pré-HITL.

## 2. Opções consideradas e decisão técnica

A opção escolhida evolui a dependência Python existente e mantém JavaScript no Stop. Compartilhar somente schemas deixaria a duplicação Python. Extrair runtime exigiria nova distribuição e autoridade operacional para predicados locais.

### Núcleo Python e Headless

- Adicionar `governance_runner/policy.py` com decisão imutável (`allowed`, `reason_code`, `policy_id`, `required_gate`, `scope`, `evidence`) e funções pequenas para permissões, agência, caminho/escopo normalizados, handoff selecionado, contexto de checkpoint, concessão e capacidade. Relógio e evidência já normalizada entram como dados. Reusar `routing.transicionar` e `validar_handoff` para suas regras atuais.
- Headless normaliza a permissão SDK e o delegado escolhido, distingue identidade ou evidência faltante e registra capacidade indisponível/falha com motivo estável. Auditoria segue read-only, com escopo estreito, sem introduzir execução de transições ou mutação no caso de uso existente. Preservar convenções de falha/retorno das superfícies SDK e CLI, sem confiar no emissor declarado pelo modelo.

### Gateway e autorização de efeito

- Configuração opt-in `GATEWAY_APPROVED_PLAN_ATTESTATIONS_PATH`. O operador provisiona um arquivo de leitura do Gateway fora de todas as raízes canônicas cadastradas. A fonte exige controle de escrita do operador e isolamento por permissões do sistema operacional em relação ao processo SDK e a usuários do workspace; uma configuração cuja integridade o adapter não consegue estabelecer deixa mutações indisponíveis. Sem endpoint, serviço, banco ou dependência novos.
- Selecionar uma única atestação ativa por projeto confiável, raiz canônica, workflow e agente. Validar autorizador e revisão, expiração, `plan_ref` físico executável e com schema válido, SHA-256 dos bytes e digest de `allowed_files` determinístico sobre sua representação validada. Recusar duplicidade ativa, entradas ilegíveis/inconsistentes, referências fora da raiz permitida e ausência de contenção física ou de escopo. Texto do modelo e frontmatter editável são dados de verificação. O bearer compartilhado autentica acesso ao Gateway e apenas concede acesso geral.
- Em implantação de operador único, carregar o segredo opcional `GATEWAY_OPERATOR_APPROVAL_TOKEN` fora do workspace, isolado do processo SDK e distinto do bearer geral. Usar o header `X-Gateway-Operator-Approval` na rota respond existente, normalmente injetado exclusivamente por proxy que autentica o operador e remove qualquer valor fornecido pelo cliente. Verificar a prova em tempo constante antes de encaminhar a aprovação. Falta, configuração ambígua/multiusuário, coincidência com o bearer ou credencial inválida recusam aprovação e preservam o nonce pendente para nova tentativa autorizada. Preservar mesmo caminho e corpo JSON. A operação só é suportada quando a implantação garante controle exclusivo da credencial e sua revogação/rotação, sem trânsito pelo SDK e sem logs ou repasse do segredo ao modelo.
- Antes de apresentar o diff, pré-validar escopo e plano. Após a espera de aprovação humana, recarregar a atestação e a visão confiável de projeto/sessão/checkpoint. Comparar revisão, scope, caminho canônico, efeito e diff reais da operação. Vincular concessão a essas evidências e consumir o nonce uma vez sob serialização. A CAS de sessão/SQLite compara identidade ativa, projeto, workflow e revisão no vínculo persistido. Usar relógio do servidor, revalidar a autoridade do operador na decisão final mediante prova opaca vinculada à geração da credencial atual, sem persistir o segredo, e detectar revogação ou rotação durante a espera e revalidar identidade do alvo imediatamente antes de responder `ApproveOnce`. O SDK precisa provar a correspondência entre caminho e efeito. Recusar em expiração, replay, revisão/escopo alterado, comunicação perdida ou quando o SDK não fornece as provas/garantias necessárias. Diferenciar busy/indisponível de autorização. Um registro de concessão representa pré-autorização do efeito, e sucesso físico exige evidência independente.
- AG-UI preserva aprovação humana existente e exige atestação e validações aplicáveis para aplicar diff. A rota compatível com OpenAI continua recusando aplicação. Preservar leitura, proposta de edição, endpoints, IDs, JSON, compatibilidade de sessões e o conjunto de tools reconhecidos. O adapter mapeia motivos internos para os formatos públicos atuais.

### Stop hook

- `validate_step_receipt.js` mantém execução detectiva e contrato JSON/exit 0/2. Distinguir Git com alterações, vazio e indisponível. Validar caminho portátil dentro da raiz, ancestral existente mais próximo e ambos os lados de rename. Validar contenção física do plano e `allowed_files` conclusivo para mutações de código aplicáveis.
- Caracterizar e preservar semânticas legadas e de documentação pura quando compatíveis com evidência. Wrapper que depende de Node/script permanece. Documentar essa ausência e a incapacidade de converter observação posterior em autorização preventiva.

## 3. Alternativas rejeitadas

A reimplementação de grafo, handoff ou estado criaria donos concorrentes. Uma API pública de aprovação ampliaria a superfície sem necessidade. A aprovação baseada somente em frontmatter vincularia autoridade a dados do workspace. Um bridge entre runtimes mudaria a operação do Stop.

## 4. Escopo, fronteiras e R-055

A allowlist tem 25 arquivos exatos, cobertos pelas tarefas abaixo. Cada tarefa pode atuar somente em seus alvos. `checkpoint_engine.py`, grafo, catálogo, wrapper do Stop, SDK externo e caminhos globais ficam fora do diff. Alterar o recorte ou a autoridade do provedor exige nova aprovação do Gate 2. Nenhum lote inclui arquivos preexistentes de trabalho da pessoa usuária.

| Pergunta | Resposta e verificação |
| --- | --- |
| Q0 — identificação do sintoma | Comparar o caminho real Gateway/Headless/Stop, incluindo onde uma negativa ocorre e qual prova demonstra efeito. |
| Q1 — reutilização | Usar `governance_runner` e APIs de roteamento já consumidas. Preservar CAS de sessão e aprovação AG-UI existente. |
| Q2 — duplicação | Congelar predicados e medições na seção 7; excluir uma regra antiga só após fixtures e fluxos positivos. |
| Q3 — propagação/sincronização | Atualizar a referência em invariantes e o guia com consumidores, capacidades e compatibilidade. Rodar `python -m tools.governance_sync --check`. Grafo e projeções de fluxo permanecem fora do escopo. |

## 5. Microtarefas atômicas

[GOVERNANCE_TASKS]

| ID | Objetivo | responsavel | target_files | verification_command | Depende de | DoD |
| --- | --- | --- | --- | --- | --- | --- |
| T-01 | Fixar as fixtures sintéticas | `@developer` | `tests/operational_flow/governance_kernel_cases.json` | `F` | — | JSON lista os 12 casos e controles positivos com IDs únicos. |
| T-02 | Definir decisão imutável, motivos e evidência mínima | `@developer` | `tools/headless-governance-runner/src/governance_runner/policy.py`, `tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py` | `P` | 01 | Resultado determinístico para as mesmas entradas e sem valor sensível. |
| T-03 | Consolidar decisão de capacidade e agência | `@developer` | `tools/headless-governance-runner/src/governance_runner/policy.py`, `tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py` | `P` | 02 | Leitura válida e recusa de escrita read-only ou incapacidade diferenciadas. |
| T-04 | Validar contenção e escopo normalizados | `@developer` | `tools/headless-governance-runner/src/governance_runner/policy.py`, `tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py` | `P` | 03 | Escopo legítimo aceito; traversal e arquivo externo recusados. |
| T-05 | Validar ator/destino de handoff e projeto de checkpoint | `@developer` | `tools/headless-governance-runner/src/governance_runner/policy.py`, `tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py` | `P` | 04 | Emissor/destino inválido e checkpoint de outro projeto recusados. |
| T-06 | Validar vínculos e validade da concessão | `@developer` | `tools/headless-governance-runner/src/governance_runner/policy.py`, `tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py` | `P` | 05 | Expiração, reuso e deriva são distinguíveis sem I/O. |
| T-07 | Integrar a ponte de permissão read-only do Headless | `@developer` | `tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py`, `tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py` | `H` | 04 | Leituras escopadas preservadas; operações fora do conjunto continuam recusadas. |
| T-08 | Validar handoff selecionado no SDK Headless | `@developer` | `tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py`, `tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py` | `H` | 05 | Destino legítimo preservado; falta de identidade/destino falha fechada. |
| T-09 | Propagar falha de registro SDK como capacidade indisponível | `@developer` | `tools/headless-governance-runner/src/governance_runner/runner/sdk_adapter.py`, `tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py` | `H` | 07–08 | Falha explícita com motivo estável, sem conceder delegação. |
| T-10 | Expor capacidade no caso de uso de auditoria | `@developer` | `tools/headless-governance-runner/src/governance_runner/runner/use_cases.py` | `H/R` | 09 | Auditoria conserva forma pública e orçamento e distingue capacidade ausente. |
| T-11 | Normalizar capacidade indisponível na fronteira CLI | `@developer` | `tools/headless-governance-runner/src/governance_runner/cli.py` | `H/R` | 10 | A CLI preserva código e forma de erro consumidos; routing verde. |
| T-12 | Adicionar opt-in de atestação | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/config.py`, `deploy/local-chat-gateway/tests/unit/test_config.py` | `C` | — | Ausência mantém aplicação indisponível; caminho configurado é validado na borda. |
| T-13 | Adicionar credencial singleton separada ao config | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/config.py`, `deploy/local-chat-gateway/tests/unit/test_config.py` | `C` | 12 | Ausência ou igualdade ao bearer desabilita aprovação sem expor credenciais. |
| T-14 | Validar localização e exclusividade da fonte de prova | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/plan_attestation.py`, `deploy/local-chat-gateway/tests/unit/test_plan_attestation.py` | `A` | 12 | Arquivo externo às raízes, sem ambiguidade ou escape por vínculo. |
| T-15 | Validar integridade e vigência da prova do plano | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/plan_attestation.py`, `deploy/local-chat-gateway/tests/unit/test_plan_attestation.py` | `A` | 14 | Entrada ativa única, schema executável e digests conferem; revisão ou TTL divergente recusam. |
| T-16 | Aplicar plano e escopo na política Gateway | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/permission_policy.py`, `deploy/local-chat-gateway/tests/unit/test_permission_policy.py` | `W` | 04, 15 | Permissão escrita exige prova; proposta segura e leitura continuam disponíveis. |
| T-17 | Vincular contexto confiável na rota | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py`, `deploy/local-chat-gateway/tests/integration/test_governance_phase4.py` | `E` | 15 | Projeto, workflow, agente e raiz vêm da sessão e da configuração. |
| T-18 | Comparar estado e consumir nonce em CAS | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/session_store.py`, `deploy/local-chat-gateway/tests/integration/test_session_store.py` | `S` | 06, 17 | Um único consumo consistente por identidade, projeto, workflow e revisão. |
| T-19 | Conectar revalidação de estado à rota mediante CAS | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py`, `deploy/local-chat-gateway/tests/integration/test_governance_phase4.py` | `E` | 18 | Mudança entre turnos invalida a concessão e mantém checkpoint válido. |
| T-20 | Validar prova de operador no respond existente | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py`, `deploy/local-chat-gateway/tests/integration/test_governance_phase5.py` | `E` | 13, 19 | Bearer sozinho/prova inválida recusam sem consumir o ID; operador válido pode tentar o mesmo ID. |
| T-21 | Unificar classificação nativa dos callbacks SDK | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py`, `deploy/local-chat-gateway/tests/unit/test_sdk_session.py` | `U` | 16, 20 | Classes já reconhecidas preservam as mesmas restrições; OpenAI mantém recusa de aplicação. |
| T-22 | Pré-validar plano e efeito para apresentar diff | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py`, `deploy/local-chat-gateway/tests/unit/test_sdk_session.py` | `U` | 21 | Proposta sem aplicação permanece suportada e prova ausente não abre concessão. |
| T-23 | Revalidar autoridade de operador, identidade e efeito pós-espera | `@developer` | `deploy/local-chat-gateway/src/local_chat_gateway/sdk_session.py`, `deploy/local-chat-gateway/tests/unit/test_sdk_session.py` | `U` | 22 | Rotação/revogação, alvo diferente ou garantia SDK ausente negam o efeito antes de `ApproveOnce`. |
| T-24 | Provar round-trip autorizado e concorrência em AG-UI | `@developer` | `deploy/local-chat-gateway/tests/integration/test_governance_phase5.py` | `E` | 23 | Aprovação com plano e operador funciona no mesmo endpoint; duas decisões concorrentes não aplicam duas vezes. |
| T-25 | Distinguir estados de observação Git | `@developer` | `tools/hooks/validate_step_receipt.js`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `J` | 01 | Alterado, vazio e indisponível têm saídas distinguíveis. |
| T-26 | Verificar contenção física do caminho e rename | `@developer` | `tools/hooks/validate_step_receipt.js`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `J` | 25 | Ancestral verificável, contenção e dois lados de rename validados. |
| T-27 | Verificar plano e allowed_files no efeito observado | `@developer` | `tools/hooks/validate_step_receipt.js`, `tests/operational_flow/test_stop_hook_receipt_validator.py` | `J` | 26 | Mutação aplicável exige plano contido e escopo conclusivo, com motivos estáveis. |
| T-28 | Caracterizar recibo legado e docs-only com fixtures | `@developer` | `tests/operational_flow/test_stop_hook_receipt_validator.py` | `J` | 27 | Interseção detectiva e contratos JSON/exit e cenários legados registrados nos testes. |
| T-29 | Atualizar referência normativa | `@docs-engineer` | `.github/agents/workflows/invariantes-e-protocolos.md` | `D` | 24, 28 | Controles preventivo/detectivo têm ponteiro consistente e sem projeção divergente. |
| T-30 | Registrar operação e evidências no guia | `@docs-engineer` | `docs/guides/governance-kernel.md` | `D` | 29 | Setup singleton positivo, recusa em configuração ambígua, limitações, contagens e rollback registrados. |
| T-31 | Conferir allowlist, progresso e evidências do Gate 2 | `@docs-engineer` | `docs/plans/implementation/20261130-181000-governance-maintenance-governance-kernel.md` | `L` | 30 | 31 tarefas mapeadas, diff conferido e recibos prontos para a revisão pós-execução. |

- [x] T-01 Fixar as fixtures sintéticas {paralelizavel: true, responsavel: "@developer"}
- [x] T-02 Definir decisão imutável, motivos e evidência mínima {paralelizavel: false, responsavel: "@developer"}
- [x] T-03 Consolidar decisão de capacidade e agência {paralelizavel: false, responsavel: "@developer"}
- [x] T-04 Validar contenção e escopo normalizados {paralelizavel: false, responsavel: "@developer"}
- [x] T-05 Validar ator/destino de handoff e projeto de checkpoint {paralelizavel: false, responsavel: "@developer"}
- [x] T-06 Validar vínculos e validade da concessão {paralelizavel: false, responsavel: "@developer"}
- [x] T-07 Integrar a ponte de permissão read-only do Headless {paralelizavel: true, responsavel: "@developer"}
- [x] T-08 Validar handoff selecionado no SDK Headless {paralelizavel: false, responsavel: "@developer"}
- [x] T-09 Propagar falha de registro SDK como capacidade indisponível {paralelizavel: false, responsavel: "@developer"}
- [x] T-10 Expor capacidade no caso de uso de auditoria {paralelizavel: false, responsavel: "@developer"}
- [x] T-11 Normalizar capacidade indisponível na fronteira CLI {paralelizavel: false, responsavel: "@developer"}
- [x] T-12 Adicionar opt-in de atestação {paralelizavel: true, responsavel: "@developer"}
- [x] T-13 Adicionar credencial singleton separada ao config {paralelizavel: false, responsavel: "@developer"}
- [x] T-14 Validar localização e exclusividade da fonte de prova {paralelizavel: false, responsavel: "@developer"}
- [x] T-15 Validar integridade e vigência da prova do plano {paralelizavel: false, responsavel: "@developer"}
- [x] T-16 Aplicar plano e escopo na política Gateway {paralelizavel: true, responsavel: "@developer"}
- [x] T-17 Vincular contexto confiável na rota {paralelizavel: false, responsavel: "@developer"}
- [x] T-18 Comparar estado e consumir nonce em CAS {paralelizavel: false, responsavel: "@developer"}
- [x] T-19 Conectar revalidação de estado à rota mediante CAS {paralelizavel: false, responsavel: "@developer"}
- [x] T-20 Validar prova de operador no respond existente {paralelizavel: false, responsavel: "@developer"}
- [x] T-21 Unificar classificação nativa dos callbacks SDK {paralelizavel: false, responsavel: "@developer"}
- [x] T-22 Pré-validar plano e efeito para apresentar diff {paralelizavel: false, responsavel: "@developer"}
- [x] T-23 Revalidar autoridade de operador, identidade e efeito pós-espera {paralelizavel: false, responsavel: "@developer"}
- [ ] T-24 Provar round-trip autorizado e concorrência em AG-UI {paralelizavel: false, responsavel: "@developer"}
- [x] T-25 Distinguir estados de observação Git {paralelizavel: true, responsavel: "@developer"}
- [x] T-26 Verificar contenção física do caminho e rename {paralelizavel: false, responsavel: "@developer"}
- [x] T-27 Verificar plano e allowed_files no efeito observado {paralelizavel: false, responsavel: "@developer"}
- [x] T-28 Caracterizar recibo legado e docs-only com fixtures {paralelizavel: false, responsavel: "@developer"}
- [x] T-29 Atualizar referência normativa {paralelizavel: true, responsavel: "@docs-engineer"}
- [x] T-30 Registrar operação e evidências no guia {paralelizavel: false, responsavel: "@docs-engineer"}
- [x] T-31 Conferir allowlist, progresso e evidências do Gate 2 {paralelizavel: false, responsavel: "@docs-engineer"}

Progresso: 30/31 tarefas concluídas

[/GOVERNANCE_TASKS]

IDs na coluna de dependências referem-se aos sufixos de T-NN. Tarefas paralelizáveis têm alvos independentes quando suas dependências estão cumpridas. Os códigos abaixo representam comandos exatos, executados a partir da raiz. `H/R` exige ambos, na ordem.

| Código | Comando |
| --- | --- |
| `F` | `python -m json.tool tests/operational_flow/governance_kernel_cases.json` |
| `P` | `python -m pytest -q tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py` |
| `H` | `python -m pytest -q tools/headless-governance-runner/tests/runner_unit/test_sdk_adapter.py` |
| `R` | `python -m pytest -q tools/headless-governance-runner/tests/routing_unit` |
| `C` | `python -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_config.py` |
| `A` | `python -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_plan_attestation.py` |
| `W` | `python -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_permission_policy.py` |
| `S` | `python -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/integration/test_session_store.py` |
| `U` | `python -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_sdk_session.py` |
| `E` | `python -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/integration/test_governance_phase4.py deploy/local-chat-gateway/tests/integration/test_governance_phase5.py` |
| `J` | `python -m pytest -q tests/operational_flow/test_stop_hook_receipt_validator.py` |
| `D` | `python -m tools.governance_sync --check` |
| `L` | `python -m tools.plan_lineage_query --strict --workflow-trace-id wf-governance-kernel-20261130 --format json` |

O conjunto de testes de cada tarefa valida seu DoD antes que ela forneça insumo à tarefa dependente. T-31 submete o lote à revisão pós-execução.

## 6. Riscos, rollback e publicação

| Falha | Controle operacional |
| --- | --- |
| Provedor ou plano inacessível; assinatura lógica do escopo diverge | Desabilitar aplicação enquanto a prova estiver ausente e manter leituras/propostas autorizadas pelos controles prévios. |
| Prova de operador ausente, inválida, rotacionada ou igual ao bearer geral | Recusar aprovação, preservar ID pendente quando a prova na entrada é inválida e aceitar nova prova autorizada antes da expiração. Invalidar concessão já vinculada à geração anterior. |
| Projeto/checkpoint muda durante HITL, concorrência ou concessão perdida | Revalidar na borda do efeito e fechar uso único; exigir evidência independente antes de registrar execução. |
| Adapter SDK ou observação Git perde garantias | Denunciar motivo estruturado. Mutação preventiva permanece desabilitada. Stop registra evidência indisponível no contrato aplicável. |
| Compatibilidade legada muda | Separar comportamento reduzido de decisão de escrita; executar controles do endpoint e da migração antes de promover. |

Capturar estado inicial dos alvos da tarefa e seu patch. Suspender promoção no primeiro bloqueio R-065. Restaurar apenas o patch do lote e entradas/artefatos da missão criados pelo lote, após conferir estado e allowlist. Manter recusa de mutações se a restauração reintroduzir perda de garantias. Executar testes críticos e sincronização antes de reativar. Preservar o estado local original e registros de auditoria. Uma branch `codex/governance-kernel` com PR para `develop` é a entrega solicitada, após Gate 2, testes e revisão de conformidade. Verificar o diff de implementação apenas contra a allowlist do Gate 2. Para o stage da PR, usar a união das duas allowlists. O plano do Gate 1 foi materializado e aprovado em fase própria.

## 7. Aceite, testes e medidas congeladas

**Baseline de complexidade.** Medir Python via AST: uma unidade por `If`, `IfExp`, `ExceptHandler`, `Match` e `len(values)-1` em `BoolOp`. Atribuir ramos a escopos aninhados separadamente. O recorte Gateway de `9b4e0ee` é:

| Módulo | Símbolos e contagem de ramos |
| --- | --- |
| `api/routes.py` | `_governance_permission_handler` 2, `_handler` 3, `_preparar_turno_de_governanca` 44, `file_edit_respond` 3 |
| `permission_policy.py` | `resolver_caminho_escopado` 10, `decidir_chamada_escopada` 17, `PermissionPolicyStub.autorizar_escrita` 6 e `_caminho_permitido` 4 |
| `sdk_session.py` | `_caminho_escrita_seguro` 4, `_identificador_e_seguro_nativo` 11, `_aguardar_interacao` 2, `stream_chat._bridge_permissao` 14, `resolver_edicao_arquivo` 2, `stream_chat_ag_ui._bridge_permissao` 16 e `_bridge_edicao_arquivo` 7 |
| `session_store.py`, `checkpoint_engine.py` | `persistir_estado_turno` 5, `reiniciar_workflow_por_projeto` 0, `get_open_checkpoint` 1, `parse_checkpoint_response` 7 |
| Subtotal Gateway | 158 |
| Headless | `criar_delegar_tool` 0 e `delegar` 2; `construir_permission_handler_read_only` 0 e `handler` 10; `_registrar_delegacao` 5 e `executar` 5; `_bridge_permissao` 11. Subtotal 33 |
| Roteamento compartilhado | `_validar_agente_permitido` 2, `_validar_checkpoint_humano` 3, `_transicionar_a_partir_do_router` 3, `_transicionar_dentro_do_workflow` 8, `transicionar` 2. Subtotal 18 |
| Total Python congelado | 209 |

**JS.** Uma unidade por `if`, `catch` e ternário explícitos, excluindo curto-circuito. Em `9b4e0ee`, observação `getGitChangedFiles` a `getTurnChangedFiles` 11 (267, 277, 285, 287, 290, 313, 316, 325, 333, 336, 342); matcher 6 (350–353, 367, 370); entrada `runHook` até validar 8 (615, 618, 623, 627, 635, 646, 656, 657); final da validação de efeito 8 (505, 511, 513, 521, 524, 530, 538, 540). Subtotal 33. Medir JS e Python em unidades distintas.

**Predicados semânticos congelados.** Modo/agência de escrita, proposta sem escrita, checkpoint aberto, contenção/caminho sensível e normalização de leitura/tool nativos. Contar proprietários e implementações independentes no Gateway e Headless. Regra de grafo/handoff já compartilhada fica como controle. Com os símbolos congelados nas tabelas, medir separadamente o recorte legado e o completo, contando código deslocado no núcleo, novo provedor e adapters envolvidos. Documentar acréscimos de segurança, impacto líquido e qualquer meta de redução sem comprovação.

**Fixtures.** Compartilhar os 12 casos aprovados no Gate 1 (read-only, sem plano, handoff, transição, checkpoint de outro projeto, expirada, reutilizada, traversal, allowed files, deriva, capacidade e comunicação) e controles positivos. Usar Python para decisões determinísticas e fronteiras reais aplicáveis. JS consome a interseção detectiva. Não representar bloqueio de entrada como evidência de execução em host que carece dela.

**Critérios.**

1. Validar caso AG-UI positivo com atestação + prova de operador e casos negativos, concorrência, mudança de estado após a espera, ausência de efeito e isolamento entre projetos. Testar bearer sozinho, prova inválida, prova de operador válida na segunda tentativa com o mesmo ID e revogação/rotação antes da aplicação. Preservar APIs, ferramentas reconhecidas, restrições read-only, gates humanos, transições e circuit breakers.
2. Validar Headless e ausência de garantia SDK, a transição inválida antiga e o hook com recibos físicos, escopo, rename, ausência de Git/capacidade. Usar códigos internos estáveis, inclusive `read_only`, `capability_unavailable`, `plan_required`, `path_outside_scope`, `outside_allowed_files`, `handoff_identity_mismatch`, `handoff_target_not_allowed`, `checkpoint_project_mismatch`, `approval_scope_changed`, `approval_expired`, `approval_reused` e `adapter_unavailable`, conforme os efeitos exercitados.
3. Executar `python -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests`, `python -m pytest -q tools/headless-governance-runner`, `python -m pytest -q tests/governance_audit tests/routing_gate tests/operational_flow`, `node --check tools/hooks/validate_step_receipt.js` e `python -m tools.governance_sync --check`. Registrar contagens, arquitetura antes/depois, matriz por host e lacunas da auditoria, inclusive `test_stop_hook_receipt_validator.py`. Encerrar a revisão pós-execução R-064 N1/N2/N3 com recibo correspondente às tarefas antes da PR.

## 8. Requisitos defensivos

- Aceitar identidade e contexto da sessão/SDK autenticada. A identidade declarada no handoff é consistente com o ator verificado e o destino selecionado; nenhuma aprovação depende de afirmação do modelo.
- Vincular aprovação a plano físico de integridade verificada, sessão/projeto, revisão e operação. Usar um relógio confiável, revalidar após espera e fechar uso único. Preservar segurança de caminhos e menor privilégio.
- Auditar motivos e evidência operacional mínima. Excluir segredos, texto de prompts, conteúdo do diff e dados sensíveis. Expor estado indisponível, falha de comunicação e prova detectiva conforme sua autoridade.
- Caracterizar Windows/POSIX e dados legados, inclusive ferramentas sem capacidade. Provar que falha parcial ou retry não converte ausência de prova em aprovação.

## Checklist defensivo pré-code-review

- [ ] Sanitização e validação de borda dos tipos, tamanhos e formatos de entradas externas.
- [ ] Ausência de credenciais, tokens e certificados fixados no código e fixtures.
- [ ] Omissão de informações sensíveis e pessoais em logs e traces.
- [ ] Controle de acesso e autorização consistente de objeto, projeto, função e operação.
- [ ] Tratamento seguro de falhas, preservação de estado e mensagens públicas sem stacktrace.
- [ ] Testes defensivos para erros, entradas inválidas e condições de contorno.

## Parecer do Revisor Cético Pré-HITL (R-064)

### Rodada 1 de 2

- Revisor independente `@plan-critic` (subagente Codex na função de revisor).
- Tier 1 `FAIL`, Tier 2 `NEEDS_REVISION`, veredito `NEEDS_REVISION`.
- Dois BLOCKER e um HIGH na versão revisada originalmente.

| Achado | Severidade | Evidência revisada | Correção submetida |
| --- | --- | --- | --- |
| F1 T1-4 | BLOCKER | Frontmatter `plan_ref` apontava ao plano pai | Referência executável aponta ao próprio plano; linhagem Gate 1 preservada. |
| F2 T2-MICRO-TASKS | BLOCKER | § 5 agregava fases extensas em sete tarefas | Tarefas numeradas com dependências, caminhos, comandos e DoD específicos; papel `@developer`. |
| F3 T2-SEC | HIGH | § 2 não tinha prova independente de operador | Prova singleton separada no respond e vinculada ao efeito final; negativas, retry e rotação definidos. |

### Rodada 2 de 2

- Revisor independente `@plan-critic` (subagente Codex na função de revisor).
- Tier 1 `PASS`, Tier 2 `PASS`, veredito `PASS`. A rodada atual terminou sem achados.
- Validação estrita de linhagem confirmou dois planos e zero erros. O `plan_ref` aponta ao próprio plano técnico e a linhagem aponta ao Gate 1 aprovado. As 31 tarefas correspondem aos 25 caminhos exatos autorizáveis.
- As três correções foram verificadas. O parecer reconfirmou a separação da autoridade de operador e seu vínculo final, os 12 casos de conformidade, as fronteiras SDK/JS e a estratégia de rollback.

## Aprovação humana do Gate 2

Aprovado em 2026-11-30. Em resposta ao pedido de aprovação explícita deste plano após o parecer independente `PASS`, a pessoa usuária escreveu `aprovado`.

## Conformidade pós-execução

- N1. Os arquivos de implementação respeitam a allowlist do Gate 2. A entrega inclui também o plano do Gate 1, autorizado separadamente.
- N2. T-24 permanece em aberto para um teste de ponta a ponta com um SDK que consiga vincular a autorização à escrita. Os testes do Gateway exercitam a atestação, o callback AG-UI, o header de operador e a concorrência na CAS com provas sintéticas.
- N3. A revisão apontou a integridade da fonte e a falta de vínculo atômico do SDK. A fonte agora exige verificação de mount POSIX somente leitura e o SDK instalado recusa aplicação. A redução total de ramos não foi atingida. [Limites e evidências](../../guides/governance-kernel.md)
- O estado permanece `REVIEW_PENDING`. O PR em rascunho permite revisão do diff com essas pendências explícitas.
