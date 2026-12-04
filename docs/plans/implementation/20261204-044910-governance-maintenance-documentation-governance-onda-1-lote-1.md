---
title: Governança documental — Onda 1, Lote 1
status: COMPLETED
approved: true
author: '@codex'
plan_type: implementation
tier: light
created_at: '2026-12-04'
date: '2026-12-04'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
plan_ref: docs/plans/implementation/20261204-044910-governance-maintenance-documentation-governance-onda-1-lote-1.md
parent_plan_ref: docs/plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md
related-planning-doc: docs/plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md
session_id: sess-01a23ff7-e0f7-7a71-8748-512e001d8a13
workflow_trace_id: wf-20261204-043801-documentation-governance
baseline_commit: 91173ec8710d6f92188db483c4252424b349b59b
review_verdict: PENDING
review_tier1: PENDING
review_rounds: 0
reviewer: null
post_exec_review_verdict: PASS
post_exec_reviewer: '@code-review'
post_exec_reviewed_at: '2026-12-04T04:55:29-03:00'
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: '@codex'
reversibility: T1
progress: 100
rollback_plan: Inverter apenas o patch aprovado no README dos planos de implementação.
allowed_files:
  - docs/plans/implementation/README.md
---

# Governança documental — Lote 1: reparar o README dos planos de implementação

## 1. Vínculo, aceite e autorização

Plano pai de [governança documental](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md), tarefas T-00 e T-01. O usuário registrou aceite técnico do macro e orientou seguir com a dispensa do `@plan-critic` nesta tramitação. A dispensa fica registrada como decisão do solicitante, com zero rodadas de parecer. Em 2026-12-04, o solicitante aprovou no chat o Gate 1 do plano macro e o Gate 2 deste lote, com escrita restrita ao README da allowlist.

## 2. Diagnóstico e baseline em leitura

| Finding | Evidência observada | Tratamento |
|---|---|---|
| DG-001 | O [README dos planos de implementação](README.md#L13) contém uma segunda introdução e uma segunda seção `## 1. Convenção de Nomenclatura`. A expressão de nomenclatura está interrompida entre as linhas 13 e 25. | Corrigir neste lote, preservando a regra e a estrutura do documento. |
| DG-002 | O [Governance Sync](../../../tools/governance_sync/sync_docs_counts_and_mermaid.py#L45) usa `docs/plans/` como prefixo de exclusão. O `--check` atual auditou 21 artefatos, com drift zero. | Validar a correção do README diretamente neste lote. Tratar a classificação e a cobertura do validador em lote próprio. |

Baseline do alvo: `95aa1310fb3045705d66870ccc90a5b9b346639b96a44c69e9aa33947b7113f9` (SHA-256 dos bytes observados). O alvo estava limpo no Git na coleta. Este é o baseline dos findings confirmados para o lote e da cobertura do verificador atual. O inventário de findings dos validadores novos será coletado em modo de relatório à medida que cada verificador ficar disponível.

## 3. Decisões e ordem de implantação

1. Corrigir DG-001 com verificação local e com o gate atual. A tarefa usa a evidência do próprio documento e independe da futura ativação dos validadores documentais.
2. Nos lotes seguintes, introduzir novos checks em modo de relatório sobre um snapshot de referência. Registrar os findings preexistentes com identidade estável, evidência, responsável e lote de saneamento. A origem e o destino de renomeações devem manter a rastreabilidade do finding.
3. Após aprovar o mecanismo de comparação, usar o baseline como dívida transitória e fazer o gate falhar para novos findings ou agravamentos da severidade. Findings resolvidos saem do baseline. A aceitação do baseline transitório deve ter prazo ou onda de remoção e será vedada a inclusão silenciosa de novas entradas.
4. Antes do fechamento, retirar o tratamento transitório e exigir zero findings determinísticos bloqueantes com o gate integral ativo. Mapear CA-01 a CA-16 a evidências reproduzíveis nos respectivos lotes. Este lote fornece evidência parcial de CA-01, CA-09 e CA-16.

## 4. Escopo e microtarefa

O único alvo de escrita é `docs/plans/implementation/README.md`, listado explicitamente no plano raiz. O plano raiz, as fontes normativas, o sincronizador, os testes, o CI e os demais planos são dependências de leitura. Se a correção exigir outro arquivo, registrar o impacto e reabrir o Gate 2.

Progresso: 1/1 tarefas concluídas.

- [x] IMP-01 — Recompor a seção de nomenclatura do README {paralelizavel: false, responsavel: "@codex"}
  - `finding_id`: `DG-001`.
  - `target_files` e `allowed_files`: `docs/plans/implementation/README.md`.
  - Dependências: Gate 1, Gate 2, hash do alvo conferido antes da edição e resolução de qualquer divergência no trecho a editar.
  - Procedimento: remover o bloco duplicado e recompor o item do timestamp e do nome com base em `docs/plans/README.md`, preservando a continuação, as seções 2 a 5 e os exemplos de workflow.
  - `verification_command`:
    - `python -c "from pathlib import Path; s=Path('docs/plans/implementation/README.md').read_text(encoding='utf-8-sig'); assert s.count('## 1. Convenção de Nomenclatura') == 1; assert s.count('# Planos de Implementação Técnica') == 1; assert all(s.count(f'\n## {i}. ') == 1 for i in range(1, 6))"`
    - `git diff --check -- docs/plans/implementation/README.md`
    - `python -m tools.governance_sync --check`
  - DoD: uma introdução, uma seção de nomenclatura, padrão de nome completo, seções restantes preservadas e diff restrito ao trecho aprovado. A verificação local deve falhar antes da correção e passar depois. Conferir a renderização do texto, da expressão e dos delimitadores Markdown na inspeção do diff.
  - Evidência esperada: hash inicial e final, diff do alvo, saída dos três comandos e atualização do estado de DG-001.
  - Rollback: aplicar somente a inversão do patch deste lote após conferir o diff atual, preservando qualquer edição posterior de terceiros.

## 5. Riscos e aprovação

O impacto se concentra na leitura do padrão R-064 e na navegação do README. O principal risco é remover a parte válida da regra junto com o bloco duplicado. Conferir a seção resultante contra a referência de nomenclatura do diretório pai. O resultado de linhagem ou do Governance Sync atual tem cobertura distinta da verificação de conteúdo desta microtarefa.

Preflight determinístico obrigatório antes da submissão. Parecer pré-HITL do crítico dispensado pelo solicitante nesta tramitação. Gates 1 e 2 aprovados no chat em 2026-12-04. O preflight do rascunho passou com zero rodadas de parecer.

## Parecer de Conformidade Pós-Execução (R-064)

**PASS** emitido por `@code-review` em revisão somente leitura autorizada pelo solicitante.

- **N1 — Escopo e linhagem.** O revisor reconstruiu o baseline do alvo a partir do blob de `91173ec` com a terminação de linha do checkout. O SHA-256 coincidiu com o registrado no plano. A reprodução da alteração autorizada gerou exatamente os bytes atuais do único alvo, presente nas allowlists do lote e do plano raiz. A validação estrita de linhagem retornou dois planos sem erros.
- **N2 — Execução.** IMP-01 concluída. A verificação estrutural falhou no baseline e passou no resultado. As seções 2 a 5 permaneceram idênticas byte a byte. DG-001 foi resolvido e DG-002 segue para T-03.
- **N3 — Aderência.** A expressão corresponde ao padrão do README pai, aceita um slug válido e rejeita o prefixo `PLAN-`. O diff passou no `git diff --check` e o Governance Sync passou no escopo atual.

O parecer encerra apenas o Lote 1. As evidências contribuem para CA-01, CA-09 e CA-16. A cobertura dos novos verificadores fica para os lotes previstos.

- SHA-256 final do alvo: `5af3acc767d89130371372b3e2706b1d101519a141656f67730812508f9633a5`.
- Verificação estrutural: falhou no baseline e passou após o patch.
- `git diff --check -- docs/plans/implementation/README.md`: passou.
- `python -m tools.governance_sync --check`: passou com 21 artefatos auditados e zero drift no escopo atual.
