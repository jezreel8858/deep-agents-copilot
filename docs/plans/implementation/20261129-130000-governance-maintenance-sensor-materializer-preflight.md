---
status: "APPROVED"
approved: true
author: "@python-arch-advisor"
reviewer: "@plan-critic"
plan_type: "implementation"
tier: "light"
created_at: "2026-11-29"
workflow: "WORKFLOW-GOVERNANCE-MAINTENANCE"
related-planning-doc: "docs/plans/governance/20261129-100000-governance-maintenance-separacao-planejar-materializar-preflight.md"
plan_ref: "docs/plans/governance/20261129-100000-governance-maintenance-separacao-planejar-materializar-preflight.md"
rollback_plan: "Remover tests/governance_audit/test_materializer_preflight_and_revision_routing.py (arquivo novo, sem dependentes); nenhum artefato T-01..T-18 do plano pai é tocado"
review_verdict: "PASS_WITH_NITS"
review_rounds: 2
review_tier1: "PASS"
session_id: "sess-20261129-gov-materializer-preflight-001"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-governance-separacao-planejar-materializar-preflight-p1-p12"
parent_plan_ref: "docs/plans/governance/20261129-100000-governance-maintenance-separacao-planejar-materializar-preflight.md"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 3
  nits: 0
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@python-arch-advisor"
allowed_files:
  - "tests/governance_audit/test_materializer_preflight_and_revision_routing.py"
post_exec_review_verdict: "PASS_WITH_NITS"
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: "2026-11-29"
---

# Plano de Implementação e Testes — Sensor Q3 T-19 (materializer preflight + roteamento de revisão)

## 1. Escopo e Contexto

- **Plano Pai (`related-planning-doc` / `parent_plan_ref`)**: `docs/plans/governance/20261129-100000-governance-maintenance-separacao-planejar-materializar-preflight.md`
- **Escopo de `allowed_files` (1 arquivo — criação)**: `tests/governance_audit/test_materializer_preflight_and_revision_routing.py`
- **Escopo**: criar um único arquivo de teste `pytest`, determinístico e somente-leitura sobre os artefatos `T-01..T-18` do plano pai. Cobre as 9 invariantes do sensor `T-19` do plano pai (§5), que nenhum teste existente cobre.
- **Q0 (RCA, evolutivo)**: o plano pai declara não haver teste que fixe `plano_revisao_conteudo`, `tipo`/`owner_sugerido`, o destino do roteamento, o teto do ciclo inteiro, o checklist `P1..P12` (com o teto de 2048 B) nem a frase `"Cadeia Pós-Plano Obrigatória"`. Sem o sensor, a regressão desses contratos é silenciosa.
- **Fora de escopo**: editar qualquer artefato de governança, `conftest` ou outro teste; duplicar o que `test_pre_hitl_skeptical_plan_gate.py` já cobre (YAGNI).

## 2. Decisão de Design Pattern (mini-ADR)

- **Contexto**: 9 invariantes de leitura textual sobre cerca de 24 arquivos.
- **Decisão**: nenhum pattern necessário; helpers de módulo (`_read_utf8`) e constantes de caminho, com `pytest.mark.parametrize` sobre as listas de arquivos.
- **Alternativas**: classe de teste ou fixture compartilhada (descartadas por YAGNI); parser Markdown (descartado, asserções substring/regex).
- **Consequências**: baixo acoplamento e falhas rastreáveis por arquivo; custo = fragilidade a reformulações textuais, mitigada por tokens canônicos e não frases inteiras.

## 3. Contrato técnico do sensor

- **Convenções do módulo (bloco de código)**: `from __future__ import annotations`, `Path`, `re`, `pytest`, `yaml` quando necessário. `REPO_ROOT = Path(__file__).resolve().parents[2]`. Helper `_read_utf8(rel: str) -> str` com `assert is_file` e mensagem com o caminho. Type hints, sem `print`, sem rede, sem escrita em disco. Nomes `test_deve_<resultado>_quando_<condição>`; o nome de cada teste contém o marcador `invNN` (`NN = 01..09`) da invariante coberta, para seleção por `-k`.
- **Lista A — 12 arquivos de alinhamento (devem conter `plano_revisao_conteudo`)**:
  1. `.github/agents/agent-auditor.agent.md`
  2. `.github/agents/feature-planner.agent.md`
  3. `.github/agents/refactor-planner.agent.md`
  4. `.github/agents/test-strategy.agent.md`
  5. `.github/agents/governance-factory.agent.md`
  6. `.github/agents/backend/database/database-arch-advisor.agent.md`
  7. `.github/agents/backend/ejb/ejb-arch-advisor.agent.md`
  8. `.github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md`
  9. `.github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md`
  10. `.github/agents/backend/struts/struts-arch-advisor.agent.md`
  11. `.github/agents/frontend/angular/angular-arch-advisor.agent.md`
  12. `.github/agents/frontend/react/react-arch-advisor.agent.md`
- **Lista B — 18 peers (contêm a frase `"Cadeia Pós-Plano Obrigatória"`; verificado em disco)**:
  - 3 planejadores (`feature-planner`, `refactor-planner`, `test-strategy` `.agent.md` em `.github/agents/`);
  - 7 arch-advisors (os mesmos 7 arquivos dos itens 6–12 da Lista A);
  - 8 routers:
    1. `.github/agents/backend/database/database-router.agent.md`
    2. `.github/agents/backend/ejb/ejb-router.agent.md`
    3. `.github/agents/backend/python/python-router.agent.md`
    4. `.github/agents/backend/spring-boot/spring-boot-router.agent.md`
    5. `.github/agents/backend/spring-reactive/spring-reactive-router.agent.md`
    6. `.github/agents/backend/struts/struts-router.agent.md`
    7. `.github/agents/frontend/angular/angular-router.agent.md`
    8. `.github/agents/frontend/react/react-router.agent.md`
- **Sobreposição `A∩B` = 10 arquivos** (3 planejadores + 7 arch-advisors). Só em A: `agent-auditor` e `governance-factory`. Só em B: os 8 routers. A união tem 20 arquivos distintos. `python-arch-advisor.agent.md` não contém a frase nem o motivo, então não pertence a nenhuma lista. Os 3 templates em `.github/agents/templates/` contêm a frase, mas ficam fora do escopo.
- **As 9 invariantes (somente-leitura; referência: `T-19`, §5 do plano pai)**:
  1. `inv01` **Checklist**: `.github/skills/plan-conformance-patterns/references/materializer-preflight-checklist.md` existe, ≤2048 bytes e ≤40 linhas; para `P1..P12` há linha `- **Pn:**` com `[F]` e `[C]`.
  2. `inv02` **Rubrica**: `.github/skills/plan-conformance-patterns/references/pre-hitl-skeptical-review-rubric.md` contém `M1`, `M12`, `tipo`, `owner_sugerido`, `Teto 2x`, `3x` e o teto do ciclo inteiro.
  3. `inv03` **Pointer e vedação em `.github/agents/docs-engineer.agent.md`**: toda linha com `materializer-preflight-checklist.md` tem ≤200 chars; o literal canônico `"vedado ao `@docs-engineer` alterar conteúdo"` está presente (linha 122, `D-06`), acompanhado de `plano_revisao_conteudo` (nº de linha apenas referencial; a asserção valida o token, não a posição).
  4. `inv04` **Motivo presente (`plano_revisao_conteudo`)**: em `.github/agents/plan-critic.agent.md`, `.github/agents/agent-router.agent.md`, `.github/agents/routing-graph.yaml` e `.github/skills/handoff-governance/SKILL.md`.
  5. `inv05` **Destinos**: em `agent-router.agent.md`, uma linha com `forma`, `->`, `@docs-engineer` e `plano_materializacao_pendente`; nele também, uma linha com `conteudo`, `author` e `plano_revisao_conteudo` (linhas ~229–231); em `plan-critic.agent.md`, os tokens `tipo: forma | conteudo` e `owner_sugerido`.
  6. `inv06` **Paridade prosa↔Mermaid**: em `.github/agents/workflows/workflow-governance-maintenance.md` e `.github/agents/workflows/invariantes-e-protocolos.md`, o token `plano_revisao_conteudo` ocorre em ≥1 linha com `-->` (bloco Mermaid: `RouterRev -- "conteudo (plano_revisao_conteudo)" --> Audit` na linha 24 do primeiro; `CriticGate -- "NEEDS_REVISION conteudo (plano_revisao_conteudo)"` na linha 308 do segundo) e em ≥1 linha sem `-->` (prosa: linha 56 do primeiro; linha 486 do segundo) (nº de linha apenas referencial; a asserção valida o token, não a posição).
  7. `inv07` **Escalonamento e tools**: `ESCALATED_HITL` presente em `plan-critic.agent.md`. O teste só faz parse do frontmatter (`split` por `---` e `yaml.safe_load`) e a lista `tools` não contém `create_file`. Nada além disso, pois `test_pre_hitl_skeptical_plan_gate.py` já cobre o resto do agent (YAGNI).
  8. `inv08` **P11**: o checklist cita a seção `"Parecer do Revisor Cético Pré-HITL (R-064)"` e as chaves `review_rounds`, `review_verdict` e `critic_findings_summary`.
  9. `inv09` **Alinhamento e peers**: (a) cada arquivo da Lista A existe e contém `plano_revisao_conteudo`; (b) cada arquivo da Lista B existe e contém `"Cadeia Pós-Plano Obrigatória"`; (c) nenhum arquivo da Lista B contém teto divergente de `2x`/`3x`, pela regex `[Tt]eto\s+(?:de\s+)?(?:1|[4-9]|\d{2,})x`. Não se afirma a presença de `"teto 2x R-065"` nos 18, porque a busca em disco não a confirmou.

## 4. Micro-Tarefas Atômicas de Execução

Progresso: 0/5 tarefas concluídas.

- [ ] `T-01` — Grounding e esqueleto: criar o arquivo com cabeçalho, `REPO_ROOT`, `_read_utf8`, constantes (caminhos da rubrica e do checklist, Listas A e B literais da §3, regex de `V2_KEYS` e regex de teto divergente) e 1 teste esqueleto `test_deve_existir_todos_arquivos_quando_listas_fixadas_inv00` (todos os caminhos das Listas A e B existem). Antes de escrever, consultar o padrão de `test_pre_hitl_skeptical_plan_gate.py` (leitura, sem mutação). `{paralelizavel: false, responsavel: "@python-developer"}`
  - `owner_agent`: `@python-developer`
  - `depends_on`: `[]`
  - `target_files`: `["tests/governance_audit/test_materializer_preflight_and_revision_routing.py"]`
  - `verification_command`: `python -m pytest tests/governance_audit/test_materializer_preflight_and_revision_routing.py -q --tb=short -k inv00`
  - **DoD**: antes, arquivo não existe (exit 4); depois, esqueleto passa (exit 0, 1 teste selecionado); constantes e `_read_utf8` definidos; as 20 entradas distintas `A∪B` existem em disco.
- [ ] `T-02` — Invariantes 1–3 (`inv01`, `inv02`, `inv03`). `{paralelizavel: false, responsavel: "@python-developer"}`
  - `owner_agent`: `@python-developer`
  - `depends_on`: `["T-01"]`
  - `target_files`: `["tests/governance_audit/test_materializer_preflight_and_revision_routing.py"]`
  - `verification_command`: `python -m pytest tests/governance_audit/test_materializer_preflight_and_revision_routing.py -q --tb=short -k "inv01 or inv02 or inv03"`
  - **DoD**: antes, nenhum teste selecionado (exit 5); depois, testes 1–3 passam (exit 0) com tokens canônicos da §3.
- [ ] `T-03` — Invariantes 4–5 (`inv04`, `inv05`). `{paralelizavel: false, responsavel: "@python-developer"}`
  - `owner_agent`: `@python-developer`
  - `depends_on`: `["T-02"]`
  - `target_files`: `["tests/governance_audit/test_materializer_preflight_and_revision_routing.py"]`
  - `verification_command`: `python -m pytest tests/governance_audit/test_materializer_preflight_and_revision_routing.py -q --tb=short -k "inv04 or inv05"`
  - **DoD**: antes exit 5; depois 4–5 passam (exit 0).
- [ ] `T-04` — Invariantes 6–8 (`inv06`, `inv07`, `inv08`). `{paralelizavel: false, responsavel: "@python-developer"}`
  - `owner_agent`: `@python-developer`
  - `depends_on`: `["T-03"]`
  - `target_files`: `["tests/governance_audit/test_materializer_preflight_and_revision_routing.py"]`
  - `verification_command`: `python -m pytest tests/governance_audit/test_materializer_preflight_and_revision_routing.py -q --tb=short -k "inv06 or inv07 or inv08"`
  - **DoD**: antes exit 5; depois 6–8 passam (exit 0); `inv07` só faz parse do frontmatter.
- [ ] `T-05` — Invariante 9 (`inv09`, itens a/b/c); depois revisar: sem `print`, nomes `test_deve_<resultado>_quando_<condição>`, type hints, sem acoplamento ao `conftest`. `{paralelizavel: false, responsavel: "@python-test-engineer"}`
  - `owner_agent`: `@python-test-engineer`
  - `depends_on`: `["T-04"]`
  - `target_files`: `["tests/governance_audit/test_materializer_preflight_and_revision_routing.py"]`
  - `verification_command`: `python -m pytest tests/governance_audit/test_materializer_preflight_and_revision_routing.py -q --tb=short -k inv09 && python -m pytest tests/governance_audit/test_materializer_preflight_and_revision_routing.py -q --tb=short`
  - **DoD**: antes, primeiro comando exit 5 e a conjunção falha; depois `inv09` passa e o arquivo inteiro passa (exit 0), cobrindo as invariantes 1–9.

## 5. Estratégia de Testes (Q2)

Suíte nova com pelo menos 9 testes (um por invariante, parametrizados por arquivo), determinística, sem I/O fora de `REPO_ROOT`, sem rede, sem relógio. Critério de saída: exit 0 do comando binário. A regressão `tests/governance_audit` deve seguir verde, nos gates atômicos `T-16..T-22` do plano pai (§5, P12). Execução: `python -m pytest tests/governance_audit/test_materializer_preflight_and_revision_routing.py -q --tb=short` (`scripts/dev/py-test.sh` opcional e fora do `verification_command`). Executores: `@python-developer` (código) e `@python-test-engineer` (revisão). Sequencial (arquivo único).

## 6. Q1 — Reúso e Q3

- **Q1**: reutiliza padrão `REPO_ROOT`/`_read_utf8` dos testes vizinhos, sem nova dependência e sem alterar `conftest`.
- **Q3**: este plano é o próprio sensor `T-19` do plano pai, executado pela cadeia Python (C7).

## 7. Riscos

- **Fragilidade textual (média)** → tokens canônicos fixos por invariante (§3) e regex tolerante; mensagens com arquivo e chave.
- **Listas A e B divergentes do disco (média)** → literais na §3, validados no esqueleto de `T-01` (`inv00`).
- **Falso positivo "peer contradiz o teto" (baixa)** → asserção negativa restrita à regex de teto divergente de `2x`/`3x`.
- **Ordem do plano pai (baixa)** → pré-condição: artefatos `T-01..T-18` aplicados.

## 8. Rollback

Remover o arquivo de teste (novo, sem dependentes). O repositório volta ao estado de `T-18`; nenhum artefato de governança é afetado.

### Checklist Defensivo Pré-Code-Review

- [ ] Sanitização/validação de inputs nas bordas (só caminhos fixos sob `REPO_ROOT`).
- [ ] Sem segredos/PII/`print`.
- [ ] Tratamento defensivo (`assert is_file` com mensagem; sem escrita em disco).
- [ ] Testes determinísticos atendendo aos quality gates.

## Parecer do Revisor Cético Pré-HITL (R-064)

- **Status**: `PASS_WITH_NITS` (Rodada 2/2)
- **Reviewer**: `@plan-critic`
- **Author Ref**: `@python-arch-advisor`
- **Tier 1 (Determinístico)**: `PASS` (`review_tier1: "PASS"`) — listas `A=12`, `B=18`, `A∩B=10` e `união=20` conferem em disco; linhas `24`, `56`, `122`, `308`, `486` e tokens `inv01`–`inv09` conferem; exit codes `4`/`5`/`0` coerentes; `0 BLOCKER` / `0 HIGH`.
- **Tier 2 (`@plan-critic`)**: `PASS_WITH_NITS` (`review_verdict: "PASS_WITH_NITS"`, `review_rounds: 2`)
- **Resumo de Findings (`critic_findings_summary`)**: `rounds: 2, blockers: 0, majors: 0, minors: 3, nits: 0, last_verdict: "PASS_WITH_NITS", author_ref: "@python-arch-advisor"`
- **Rubric Gaps (`critic_rubric_gaps`)**: `[]`
- **Findings e Resoluções (Rodada 2/2)**:

| # | Severidade | Tipo | Responsável | Achado | Resolução |
|---|---|---|---|---|---|
| #1 | MEDIUM | `forma` | `@docs-engineer` | `inv02` pede literal `M1..M12`, mas a rubrica traz `` `M1`..`M12` `` na linha 39 → trocar por tokens `M1` e `M12`. | Aplicado em `inv02` (ajuste textual mínimo para tokens `` `M1`, `M12` ``). |
| #2 | LOW | `forma` | `@docs-engineer` | Linhas citadas em `inv03`/`inv06` são só referência; a asserção usa o token, não a posição. | Aplicado em `inv03` e `inv06` (nota explícita de que as linhas são apenas referência). |
| #3 | LOW | `conteudo` | `@python-arch-advisor` | `T-05` mistura revisão por `@python-test-engineer` com `inv09` e usa `&&` em 2 comandos; separar ou aceitar. | Mantido como nit (`T-05` preservada sem alteração conforme `D-06`). |

## Parecer de Revisão de Conformidade Pós-Execução (R-064)

- **Status**: `PENDING`
- **Post-Exec Reviewer**: `@code-review`
- **Post-Exec Review Verdict**: `PENDING`
- **Post-Exec Reviewed At**: `N/A`
- **Auditoria em 3 Níveis (`plan-conformance-patterns`)**:
  - **N1 (Escopo Territorial `allowed_files` e Frontmatter `R-064`)**: `PENDING` — aguardando aprovação HITL e execução.
  - **N2 (Completude 1:1 de Micro-Tarefas `T-01..T-05` e Sensor Q3)**: `PENDING` — aguardando execução.
  - **N3 (Aderência Semântica, Invariantes 1–9 e Regressão)**: `PENDING` — aguardando execução.

## Parecer de Conformidade Pós-Execução (R-064)

- **Veredito (`post_exec_review_verdict`)**: `PASS_WITH_NITS` (`post_exec_reviewer`: `@agent-auditor`, `post_exec_reviewed_at`: `2026-11-29` — § 10.9)
- **N1 (Escopo / `allowed_files`)**: arquivos modificados ⊆ `allowed_files` (pai 24; filho 1), sem out-of-scope.
- **N2 (Completude e Critérios)**: `T-01`..`T-22` (pai) e `T-01`..`T-05` (filho) completos, sensor Q3 61 testes passam, checklist 1862 B (<2048 B).
- **N3 (Invariantes e Semântica)**: `plano_revisao_conteudo` roteado em `router`, `routing-graph`, `handoff`, `workflows` e `invariantes`; `tipo`/`owner_sugerido` no `plan-critic`; teto `2x`/`3x` e `ESCALATED_HITL` presentes; `docs-engineer` só forma; `R-043`/`R-044` sem violação.
- **Testes**: `routing_gate` 7 passed, `operational_flow` 53 passed, `governance_sync` 0 drift, `governance_audit` sem regressão nova; falhas pré-existentes não causadas por este plano: `test_ca01_all_related_planning_docs_resolve` (baseline), `test_s1_tools_exatas_do_agent_root`, tokens legados `R-066`.
- **Nits**:
  - **F1 (forma)**: `@docs-engineer`, esta persistência;
  - **F2 (fora de escopo)**: arquivos não rastreados fora de escopo (não commitar com o lote);
  - **F3 (conteúdo)**: `@governance-factory`, corrigir `related-planning-doc` do plano `20261128-140000-...-cost-opt` em plano separado.
