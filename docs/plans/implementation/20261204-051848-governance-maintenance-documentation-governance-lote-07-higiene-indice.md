---
title: Retirada de artefatos regeneráveis do índice
status: COMPLETED
approved: true
post_exec_review_verdict: PASS
post_exec_reviewer: '@code-review'
post_exec_reviewed_at: '2026-12-04'
author: '@codex'
plan_type: implementation
tier: full
created_at: '2026-12-04'
date: '2026-12-04'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
plan_ref: docs/plans/implementation/20261204-051848-governance-maintenance-documentation-governance-lote-07-higiene-indice.md
parent_plan_ref: docs/plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md
related-planning-doc: docs/plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md
session_id: sess-01a23ff7-e0f7-7a71-8748-512e001d8a13
workflow_trace_id: wf-20261204-043801-documentation-governance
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
reversibility: T2
progress: 100
rollback_plan: "Para inverter o lote, recompor apenas as entradas retiradas a partir dos blobs originais registrados, preservando bytes locais e qualquer staging preexistente."
allowed_files:
  - deploy/local-chat-gateway/src/local_chat_gateway.egg-info/PKG-INFO
  - deploy/local-chat-gateway/src/local_chat_gateway.egg-info/SOURCES.txt
  - deploy/local-chat-gateway/src/local_chat_gateway.egg-info/dependency_links.txt
  - deploy/local-chat-gateway/src/local_chat_gateway.egg-info/requires.txt
  - deploy/local-chat-gateway/src/local_chat_gateway.egg-info/top_level.txt
  - deploy/local-chat-gateway/.coverage
  - tools/headless-governance-runner/src/governance_runner.egg-info/PKG-INFO
  - tools/headless-governance-runner/src/governance_runner.egg-info/SOURCES.txt
  - tools/headless-governance-runner/src/governance_runner.egg-info/dependency_links.txt
  - tools/headless-governance-runner/src/governance_runner.egg-info/entry_points.txt
  - tools/headless-governance-runner/src/governance_runner.egg-info/requires.txt
  - tools/headless-governance-runner/src/governance_runner.egg-info/top_level.txt
---

# Lote 7 — Retirada de artefatos regeneráveis do índice

## 1. Vínculo, estado e autorização

[Plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), frente T-04a. **Revisão e aprovação humanas registradas no chat em 2026-12-04.** Descoberta realizada em leitura. O preflight determinístico deste rascunho verifica a forma; parecer pré-HITL e aprovação devem corresponder à versão executada. Autorização de staging aplicada apenas ao subconjunto com regeneração comprovada.

## 2. Evidência de partida e dependências

DG-013 — índice contém um .coverage do Gateway e 11 arquivos de metadados .egg-info nos dois subprojetos; as regras vigentes já excluem as três áreas em git check-ignore --no-index.

Confirmar regeneração e consumidores em modo leitura antes do Gate 2. Lote 4 fornece detector; o bloqueio integral pode esperar esta limpeza.

Preflight de regeneração em diretório temporário: o backend setuptools recriou os seis nomes de `governance_runner.egg-info`. O coverage recriou o arquivo SQLite esperado sem escrever no checkout. O Gateway atual gera `deep_agents_gateway.egg-info`, e os cinco caminhos legados `local_chat_gateway.egg-info` foram excluídos deste Gate 2 por não regenerarem no caminho original. Sua disposição permanece pendente.

Fixar no início da execução o HEAD, hashes, estado preexistente de worktree e índice, e os contratos e consumidores em leitura. O SHA do frontmatter registra a referência usada nesta preparação; as medições específicas dos novos checks devem ser coletadas e registradas. Os lotes que compartilham caminhos devem validar o estado resultante do lote anterior antes da escrita.

## 3. Sequência de execução e evidências

Progresso: 2/2 tarefas concluídas.

- [x] L07-01 — Em modo leitura, registrar paths, modos e hashes do índice, produtores e consumidores. Provar recuperação em checkout ou ambiente temporário, com ferramentas já aprovadas. Se a regeneração de algum arquivo não for comprovada, reduzir o escopo antes do Gate 2. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Manutenção; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: Todos os 7 alvos da allowlist.
  - Dependências: seção 2.
  - `verification_command`: `git check-ignore --no-index -v -- deploy/local-chat-gateway/.coverage tools/headless-governance-runner/src/governance_runner.egg-info/PKG-INFO tools/headless-governance-runner/src/governance_runner.egg-info/SOURCES.txt tools/headless-governance-runner/src/governance_runner.egg-info/dependency_links.txt tools/headless-governance-runner/src/governance_runner.egg-info/entry_points.txt tools/headless-governance-runner/src/governance_runner.egg-info/requires.txt tools/headless-governance-runner/src/governance_runner.egg-info/top_level.txt`.
  - DoD e evidência esperada: Regras de ignore, hashes e evidência de regeneração por alvo; nenhum conteúdo local removido.
  - Rollback: Para inverter o lote, recompor apenas as entradas retiradas a partir dos blobs originais registrados, preservando bytes locais e qualquer staging preexistente.

- [x] L07-02 — Somente após autorização específica para staging, retirar do índice os paths autorizados com git rm --cached -- e a lista literal, sem diretório recursivo e sem force. Recusar staging concorrente nesses paths. Conferir checkout e índice. {paralelizavel: false, responsavel: "@codex"}
  - Responsabilidade: Manutenção; finding ou justificativa registrados na seção 2.
  - `target_files` e `allowed_files` da etapa: Todos os 7 alvos da allowlist.
  - Dependências: seção 2 e conclusão da tarefa anterior.
  - `verification_command`: `git ls-files -- deploy/local-chat-gateway/.coverage tools/headless-governance-runner/src/governance_runner.egg-info/PKG-INFO tools/headless-governance-runner/src/governance_runner.egg-info/SOURCES.txt tools/headless-governance-runner/src/governance_runner.egg-info/dependency_links.txt tools/headless-governance-runner/src/governance_runner.egg-info/entry_points.txt tools/headless-governance-runner/src/governance_runner.egg-info/requires.txt tools/headless-governance-runner/src/governance_runner.egg-info/top_level.txt`.
  - DoD e evidência esperada: Nenhum alvo permanece no índice; hash local preservado e staging alheio intacto.
  - Rollback: Para inverter o lote, recompor apenas as entradas retiradas a partir dos blobs originais registrados, preservando bytes locais e qualquer staging preexistente.

## 4. Aceite e encerramento

CA-05, CA-09 e CA-16 parciais. Guardar lista dos 7 caminhos, provas de regeneração e staging antes/depois. Preservar checkout local e demais alterações no índice.

Conferir o diff contra a allowlist literal, executar o preflight R-064 e registrar o checkpoint pré-HITL e o Gate 2 antes de alterar os alvos. Após a execução, registrar hashes, comandos e resultados e aguardar o parecer de conformidade pós-execução antes de marcar o lote concluído. Pendências de intervenção ficam no próprio plano.

## Aditivo de disposição — PR #108

O pedido de complemento final autoriza concluir a disposição dos cinco metadados legados dentro da allowlist aprovada do plano macro. O checkout isolado confirmou o nome de distribuição atual `deep-agents-gateway`, os cinco antigos arquivos de `local_chat_gateway.egg-info`, a regra versionada de ignore e a ausência de consumidores textuais desses caminhos fora dos planos e dos próprios metadados. Os arquivos antigos não são insumo do build atual.

A extensão literal da allowlist acima cobre apenas a retirada desses cinco arquivos do índice. Preservar os bytes no checkout. Confirmar com `git ls-files` e `git diff --cached --name-status`. A reversão reintroduz somente as entradas de índice dos blobs anteriores. A decisão do solicitante fica registrada; o parecer R-064 pós-execução permanece pendente.

## Parecer de Conformidade Pós-Execução (R-064)

Retirados sete caminhos do índice, com regeneração comprovada em ambiente temporário e hashes locais preservados. `git ls-files` confirmou a retirada dos alvos. Somente as sete retiradas esperadas foram acrescentadas ao staging. Os cinco metadados legados do Gateway continuam rastreados e aguardam decisão documentada sobre sua disposição. Conformidade pós-execução pendente.

### Revisão independente em 2026-12-04

`PASS` para o SHA `70d56d43316a3f24c74b4d7967615f92a109d772`. Revisão read-only executada em 2026-12-04 por `@agent-auditor`, instância `/root/post_exec_auditor`, com autorização explícita do solicitante.

N1 confirmou as 12 retiradas autorizadas. N2 comprovou sete em `9f553b9` e cinco em `0ecb772`, com evidência no índice, recibos de preservação dos bytes e diagnóstico de regeneração ou ausência de consumidores. N3 confirmou a aderência à disposição aprovada.

### F23 — Natureza do parecer anterior

O parecer real de `@agent-auditor` sobre `70d56d4` permanece no corpo como evidência complementar. Os campos canônicos aguardam execução de `@code-review`, conforme o contrato de frontmatter e a matriz `revisores-r064`.

### Parecer canônico F23 em 2026-12-04

`@code-review`, instância independente `/root/canonical_code_review`, emitiu `PASS` sobre `c4a42a46b882f8547bd9117e4c8bee9e5048c9aa`. N1/N2: 12 retiradas literais confirmadas, zero no índice e 12 matches de ignore, com recibos 7+5. N3: disposição autorizada e reversível.
