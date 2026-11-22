---
status: APPROVED
approved: true
author: "@governance-factory"
plan_type: "governance"
created_at: "2026-11-21"
related-planning-doc: "docs/plans/governance/20261003-090100-governance-maintenance-progressive-disclosure-source-docs.md"
reversibility: "T2"
rollback_plan: "Reversão granular por micro-tarefa via git checkout HEAD -- <target_files>; em caso de falha na migração de consumidores ou descomissionamento (T-08), restaurar atomicamente CI, sincronizadores, testes e artefatos via git checkout HEAD -- .github/workflows/routing-quality-gate.yml tools/agent_source_docs_sync/ tools/agent_protocol_sync/sync_execution_protocol.py tests/governance_audit/ .github/agents/ .github/skills/ .github/prompts/, revalidando com pytest tests/governance_audit/test_r066_progressive_disclosure_budget.py -q."
review_verdict: "PASS_WITH_NITS"
post_exec_review_verdict: null
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: null
review_rounds: 2
reviewer: "@plan-critic"
review_tier1: "PASS"
session_id: "sess-20261121-gov-rereview-001"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-gov-plan-rereview-001"
parent_plan_ref: "N/A — plano raiz"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  high: 0
  majors: 0
  medium: 1
  minors: 1
  low: 2
  nits: 1
  summary: "0 BLOCKER, 0 HIGH, 1 MEDIUM, 2 LOW, 1 NIT"
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@governance-factory"
allowed_files:
  - "audit_t01_report.json"
  - ".github/agents/**/*.agent.md"
  - ".github/agents/templates/agent-template.md"
  - ".github/prompts/**/*.prompt.md"
  - ".github/skills/**/SKILL.md"
  - ".github/skills/**/references/*.md"
  - ".github/skills/templates/skill-template.md"
  - ".github/skills/.index.json"
  - ".github/workflows/routing-quality-gate.yml"
  - "tools/agent_protocol_sync/sync_execution_protocol.py"
  - "tools/agent_source_docs_sync/**"
  - "tests/governance_audit/test_r066_progressive_disclosure_budget.py"
  - "tests/governance_audit/test_sync_required_source_docs_invariants.py"
  - "tests/governance_audit/test_playwright_mcp_frontend_governance.py"
  - "tests/governance_audit/test_telemetry_emission_governance.py"
  - "docs/plans/governance/20261121-020000-migracao-r066-progressive-disclosure.md"
---
# Plano de Manutenção de Governança — Remediação R-066, Desacoplamento Unidirecional e Descomissionamento Seguro de Sincronizadores Legados

## 1. Objetivo, Contexto de Consolidação e Escopo

Consolidar em um único artefato canônico (`docs/plans/governance/20261121-020000-migracao-r066-progressive-disclosure.md`, evoluindo o antecedente `docs/plans/governance/20261003-090100-governance-maintenance-progressive-disclosure-source-docs.md`) a remediação estrutural de orçamento de contexto (*Instruction Budget* — `R-066`), o desacoplamento unidirecional `Prompt -> Agent -> Skill -> references/`, a padronização de gatilhos semânticos Tier 1 (`"Use quando"`) nas *skills* e o descomissionamento controlado de `tools/agent_source_docs_sync/**` após substituição verde pelo validador canônico `tests/governance_audit/test_r066_progressive_disclosure_budget.py`.

Esta revisão incorpora integralmente as correções da Rodada 1/2 do @plan-critic (`workflow_trace_id: wf-gov-plan-rereview-001`): remoção de qualquer referência a plano externo inexistente, alinhamento estrito para **9 micro-tarefas (`T-01` a `T-09`)**, inclusão obrigatória de inventário determinístico de consumidores (`T-07`) antes da remoção de `tools/agent_source_docs_sync/**` (`T-08`), reconciliação metodológica reproduzível das contagens de artefatos, `verification_command` binário em todas as tarefas e simetria exata entre `allowed_files` e `target_files`.

### Escopo Incluído

- Geração e congelamento determinístico do baseline em `audit_t01_report.json` (`T-01`), excluindo diretórios efêmeros (`tmp/`) e `templates/`.
- Correção da violação territorial `R-043` em `.github/agents/pr-gatekeeper.agent.md`, normalização de `.github/prompts/agent-router.prompt.md` e enxugamento modular de todos os `.agent.md` ativos acima de 300 linhas para `<= 300` linhas extraindo matrizes extensas para `.github/skills/**/references/*.md` (`T-02`).
- Erradicação completa dos acoplamentos inversos `Skill -> Agent/Prompt/Instructions` nos frontmatters de `.github/skills/**/SKILL.md`, consolidando associações em `.github/skills/.index.json` (`T-03`).
- Padronização e asserção binária do gatilho de descoberta `"Use quando"` no campo `description` das 81 *skills* ativas (`T-04`).
- Ressincronização de `source_docs_lazy`, cláusula `CLAUSE_LAZY_DOCS` em `tools/agent_protocol_sync/sync_execution_protocol.py` e limpeza de marcadores legados nos templates canônicos (`T-05`).
- Ampliação e aprovação **verde prévia** de `tests/governance_audit/test_r066_progressive_disclosure_budget.py` como validador único de *Progressive Disclosure* (`T-06`), antes de qualquer deleção de ferramentas legadas.
- Inventário determinístico por varredura (`grep`/AST textual) de todos os consumidores de `agent_source_docs_sync` / `sync_required_source_docs` / `sync_lazy_source_docs` em `.githooks/`, `.github/workflows/`, `tests/`, `tools/toolsmith_verify/`, `.github/agents/` e `.github/skills/` (`T-07`).
- Migração dos consumidores reais mapeados (CI `.github/workflows/routing-quality-gate.yml` e testes de governança) e remoção controlada de `tools/agent_source_docs_sync/**` somente após suíte substituta verde (`T-08`).
- Sincronização documental em catálogo de smells e fechamento do plano para `REVIEW_PENDING` com `verification_command` escopado (`T-09`).

### Não-Escopo Explícito

- Não alterar código ou regras de negócio de `[PROJETO-ALVO]` nem ler/modificar overlays locais ignorados pelo Git (`R-043` / `R-044`).
- Não criar scripts validadores paralelos fora de `tests/governance_audit/` (rejeitada a criação de `scripts/validate_progressive_disclosure.py` por `YAGNI`).
- Não manter entradas órfãs em `allowed_files` que não sejam efetivamente tocadas por `T-01` a `T-09`.

## 2. Crítica Cética, Filtro YAGNI e Sequenciamento Seguro

### 2.1 Avaliação Crítica das Premissas Contra o Código-Fonte Real

| Premissa Avaliada | Verificação Contra Fonte Real do Repositório | Decisão no Plano |
|---|---|---|
| **Remover `tools/agent_source_docs_sync/**` diretamente sem mapear consumidores** | Há consumidores reais ativos em CI (`.github/workflows/routing-quality-gate.yml`), suíte `tests/governance_audit/` (4 arquivos de teste) e templates (`agent-template.md`, `skill-template.md`). Deleção direta quebraria o pipeline. | **Corrigido**: inserida `T-07` (inventário exaustivo) após `T-05`/`T-06` (novo validador já verde) e antes de `T-08` (migração de consumidores + remoção). |
| **Criar novo script `scripts/validate_progressive_disclosure.py`** | `tests/governance_audit/test_r066_progressive_disclosure_budget.py` já existe, roda no `pytest` e valida `R-066`. Criar script paralelo duplica manutenção. | **Rejeitado (`YAGNI`)**: reaproveitar e estender exclusivamente `test_r066_progressive_disclosure_budget.py` (`T-06`). |
| **Descartar `T-04` (`"Use quando"`) ou movê-la para outro plano** | Sem acoplamento explícito `Skill -> Agent` (`T-03`) e sem `sync_required_source_docs.py` (`T-08`), a ativação sob demanda depende 100% do gatilho semântico em `description` das 81 *skills* (81/81 já contêm `Use quando`). | **Mantida e justificada**: pré-condição direta de descoberta Tier 1 pós-desacoplamento com esforço residual mínimo e guarda binária determinística. |

### 2.2 Justificativa Anti-YAGNI de `T-04` e Reaproveitamento de Validador

1. **Por que `T-04` permanece neste plano (e não em plano separado)**: no modelo *Progressive Disclosure* (`R-066`), a remoção de referências cruzadas manuais transfere a descoberta da *skill* para o resumo de Tier 1 (`description` no frontmatter de `SKILL.md`). Garantir que 100% das 81 *skills* exibam o marcador padronizado `"Use quando"` previne regressão silenciosa de roteamento imediatamente após `T-03` e `T-08`, evitando o custo burocrático de abrir um ciclo R-064 autônomo para normalizar apenas desvios residuais.
2. **Por que `test_r066_progressive_disclosure_budget.py` substitui scripts avulsos**: centraliza todas as invariantes estruturais de orçamento de linhas, grafo unidirecional e gatilho `"Use quando"` em um único módulo `pytest` já integrado aos *quality gates* do repositório.

## 3. Diagnóstico Forense e Reconciliação Reproduzível de Contagens (R-055 Q0)

### 3.1 Fonte e Reconciliação Metodológica das Métricas

As divergências numéricas observadas entre rascunhos anteriores (`204`, `188 = 95/71/22`, `64/81`, `47`, `5 agents > 300L`) decorriam de recortes distintos (inclusão/exclusão de subpastas, `templates/`, `workflows/`, `instructions/` e snapshots históricos). A tabela abaixo registra a medição real atual sobre `HEAD` e o comando Python reproduzível que será congelado por `T-01` em `audit_t01_report.json`:

| Métrica / Citação Histórica | Valor Real Medido Agora (`HEAD`) | Reconciliação com Números Citados Anteriormente | Comando Reproduzível de Verificação |
|---|---|---|---|
| **Artefatos ativos com frontmatter (`204` vs `188 [95/71/22]` vs `64/81`)** | **64** `.agent.md` + **81** `SKILL.md` + **24** `.prompt.md` = **169** artefatos core (+ **6** `.instructions.md` globais + **11** docs em `agents/workflows/` = **186**; + **42** `skills/**/references/*.md`) | • `64/81`: corresponde exatamente aos **64** `.agent.md` ativos e às **81** `SKILL.md` ativas medidas em `HEAD` (excluindo `templates/`).<br>• `188 (95/71/22)`: referia-se à contagem de entradas/declarações `source_docs*` em snapshot anterior (95 em agents, 71 em skills, 22 em prompts = 188 declarações; estado atual: 64/81/24 arquivos com chave e 1096 itens — revalidado em `T-01`).<br>• `204`: universo amplo do snapshot anterior somando `agents + skills + prompts + instructions/outros` antes da exclusão estrita de `templates/` e `tmp/` (em `audit_t01_report.json` bruto: `70+83+28+9 = 190` com templates). | `python -c "import pathlib; r=pathlib.Path('.github'); ag=[p for p in r.rglob('*.agent.md') if 'templates' not in p.parts]; sk=[p for p in r.glob('skills/*/SKILL.md') if p.parent.name!='templates']; pr=[p for p in r.rglob('*.prompt.md') if 'templates' not in p.parts]; print({'agents':len(ag),'skills':len(sk),'prompts':len(pr),'sum_core':len(ag)+len(sk)+len(pr)})"` |
| **Acoplamentos inversos `Skill -> Agent/Prompt/Instructions` (`47`)** | **50** ocorrências em **36** `SKILL.md` (a medir/confirmar em `T-01` antes da limpeza de `T-03`) | O valor `47` correspondia ao total de referências `*.agent.md`, `*.prompt.md` e `*.instructions.md` nos frontmatters de `SKILL.md` no snapshot pré-saneamento; `T-01` grava a contagem exata vigente em `audit_t01_report.json` e `T-03` reduz para `0`. | `python -c "import pathlib,re; sk=[p for p in pathlib.Path('.github/skills').glob('*/SKILL.md') if p.parent.name!='templates']; m=[re.findall(r'[^\s"\x27`]+\.(?:agent|prompt|instructions)\.md', p.read_text('utf-8').split('---',2)[1]) for p in sk]; print({'skills_affected':sum(1 for x in m if x),'occurrences':sum(len(x) for x in m)})"` |
| **Agentes acima de 300 linhas (`5 agents > 300L`)** | **6** agentes > 300L medidos hoje: `bug-triage.agent.md` (436L), `adapter-generator.agent.md` (428L), `business-rules-extractor.agent.md` (353L), `binding-initializer.agent.md` (346L), `governance-factory.agent.md` (339L), `tech-solution-architect.agent.md` (325L) | O rascunho inicial listava 5 agentes (`bug-triage`, `adapter-generator`, `business-rules-extractor`, `governance-factory`, `tech-solution-architect`) e omitia `binding-initializer.agent.md` (346L). `T-01` congela a lista integral e `T-02` reduz **todos** os `.agent.md` ativos para `<= 300` linhas. | `python -c "import pathlib; ag=sorted((len(p.read_text('utf-8').splitlines()),str(p)) for p in pathlib.Path('.github/agents').rglob('*.agent.md') if 'templates' not in p.parts); print([x for x in ag if x[0]>300])"` |
| **Padrão `"Use quando"` em `SKILL.md`** | **81/81** `SKILL.md` com `Use quando` no frontmatter | Meta pós-`T-04`: **81/81** (100% das *skills* ativas verificadas por asserção binária). | `python -c "import pathlib,re; sk=[p for p in pathlib.Path('.github/skills').glob('*/SKILL.md') if p.parent.name!='templates']; ok=[p for p in sk if re.search(r'Use quando\b', p.read_text('utf-8').split('---',2)[1])]; print(len(ok),'/',len(sk))"` |

## 4. Alternativas Consideradas e Rejeitadas (R-064)

| Opção | Descrição Resumida | Motivo da Decisão |
|---|---|---|
| **Opção A — Remendo Apenas na `LAZY_ALLOWLIST`** | Mover documentos > 300L para `source_docs_lazy` mantendo `tools/agent_source_docs_sync/**`, os agentes > 300L e os acoplamentos inversos nas *skills*. | **Rejeitada.** Preserva desperdício de *system prompt* nos `.agent.md` > 300L, mantém ciclos `Skill <-> Agent` e perpetua manutenção manual duplicada de sincronizadores legados. |
| **Opção B — Remoção *Big-Bang* de `tools/agent_source_docs_sync/**` sem Inventário Prévio** | Deletar `tools/agent_source_docs_sync/**` antes de inventariar consumidores em CI/hooks/testes e antes de ter o validador substituto verde. | **Rejeitada.** Quebra imediatamente `.github/workflows/routing-quality-gate.yml` e 4 módulos em `tests/governance_audit/`. |
| **Opção C — Criar Novo Script `scripts/validate_progressive_disclosure.py`** | Criar um validador standalone em `scripts/validate_progressive_disclosure.py` separado da suíte `pytest` existente. | **Rejeitada (`YAGNI`).** Duplica infraestrutura já existente e madura em `tests/governance_audit/test_r066_progressive_disclosure_budget.py`. |
| **Opção D — Segregar `T-04` (`"Use quando"`) em Plano Autônomo Futuro** | Postergar a padronização e verificação de `"Use quando"` nos frontmatters de `SKILL.md` para outro plano de governança. | **Rejeitada.** `T-04` é salvaguarda semântica direta da descoberta Tier 1 ao remover acoplamentos explícitos de *skills* (`T-03`/`T-08`), com custo incremental ínfimo. |
| **Opção E — Migração Sequenciada com Validador Verde Prévio e Inventário de Consumidores (Escolhida)** | Executar baseline binário (`T-01`), enxugamento `<= 300L` (`T-02`), grafo unidirecional (`T-03`), guarda `"Use quando"` (`T-04`), ajuste de protocolo/templates (`T-05`), validador `pytest` verde (`T-06`), inventário por `grep` (`T-07`), migração de consumidores + deleção segura (`T-08`) e fechamento escopado (`T-09`). | **Escolhida.** Elimina risco de quebra em CI/hooks, respeita `YAGNI` e garante reversibilidade determinística `T2`. |

## 5. Blast Radius Quantificado e Guardrails de Segurança

### 5.1 Blast Radius por Camada

| Camada Afetada | Escopo Quantificado | Risco | Mitigação |
|---|---|---|---|
| Agentes e Prompts (`.github/agents/`, `.github/prompts/`) | Enxugamento dos 6 agentes > 300L, ajuste `R-043` em `pr-gatekeeper.agent.md`, `agent-router.prompt.md` e ressincronização `<execution_protocol>` | Médio | Extração sem perda semântica para `references/*.md` e validação `<= 300` linhas em `T-02`/`T-06`. |
| Skills (`.github/skills/`) | 81 `SKILL.md` verificados (`"Use quando"` + zero acoplamento inverso), `.index.json` e referências extraídas | Baixo | Validação binária de frontmatter YAML em `T-03`, `T-04` e `T-06`. |
| Sincronizadores, CI e Testes (`tools/`, `.github/workflows/`, `tests/`) | Descomissionamento de `tools/agent_source_docs_sync/**` e atualização dos consumidores mapeados em `T-07` (`routing-quality-gate.yml` e 4 arquivos `pytest`) | Alto se fora de ordem | Ordem estrita `T-05` → `T-06` (verde) → `T-07` (inventário) → `T-08` (migração + deleção) + rollback de CI e sincronizadores documentado. |

### 5.2 Guardrails Territoriais e Segurança (`R-043` / `R-044`)

- Nenhuma tarefa lê, referencia ou modifica diretórios de instruções locais ignorados pelo Git ou overlays específicos de máquina (`R-043`).
- Qualquer exemplo ilustrativo permanece parametrizado como `[PROJETO-ALVO]`.

## 6. Decomposição em 9 Micro-Tarefas Atômicas (`T-01` a `T-09`)

```mermaid
graph LR
  T01["T-01: Baseline JSON"] --> T02["T-02: R-043 & Agents <=300L"]
  T01 --> T03["T-03: Skills Unidirecionais"]
  T03 --> T04["T-04: Assert 'Use quando'"]
  T02 --> T05["T-05: Protocol & Templates"]
  T04 --> T05
  T05 --> T06["T-06: Pytest R-066 Verde"]
  T06 --> T07["T-07: Inventário Consumidores"]
  T07 --> T08["T-08: Migrar CI/Tests & Remover Sync"]
  T08 --> T09["T-09: Docs & REVIEW_PENDING"]
```

### T-01 — Medição Reproduzível e Gravação Binária do Baseline em `audit_t01_report.json`

- **task_id**: `T-01`
- **depends_on**: `[]`
- **target_files**:
  - `audit_t01_report.json`
- **Ação**: Executar medição determinística sobre `.github/agents/`, `.github/skills/`, `.github/prompts/` e `.github/instructions/` (ignorando `tmp/`, `templates/` e overlays locais ignorados pelo Git), gravando em `audit_t01_report.json` as chaves `active_agents`, `active_skills`, `active_prompts`, `reverse_couplings`, `agents_gt_300` e `eager_docs_gt_300` para reconciliação auditável das contagens.
- **verification_command**: `python -c "import json, pathlib, sys; p = pathlib.Path('audit_t01_report.json'); assert p.is_file() and p.stat().st_size > 50, 'Baseline ausente'; d = json.loads(p.read_text(encoding='utf-8')); assert {'active_agents', 'active_skills', 'active_prompts', 'reverse_couplings', 'agents_gt_300', 'eager_docs_gt_300'}.issubset(d.keys()), 'Chaves ausentes'; sys.exit(0)"`
- **Critério de aceite**: Arquivo `audit_t01_report.json` gravado em disco com todas as chaves obrigatórias; comando falha com exit code `!= 0` caso o arquivo esteja ausente ou incompleto.

### T-02 — Saneamento `R-043`, Normalização do Router e Enxugamento dos Agentes > 300 Linhas

- **task_id**: `T-02`
- **depends_on**: `["T-01"]`
- **target_files**:
  - `.github/agents/**/*.agent.md`
  - `.github/prompts/**/*.prompt.md`
  - `.github/skills/**/references/*.md`
- **Ação**: Remover qualquer referência a overlay local *gitignored* em `.github/agents/pr-gatekeeper.agent.md`, normalizar `.github/prompts/agent-router.prompt.md` (`agent-router.agent.md` <= 300L em `source_docs`) e enxugar todos os `.agent.md` ativos com mais de 300 linhas medidos em `T-01` (`bug-triage.agent.md` (436L), `adapter-generator.agent.md` (428L), `business-rules-extractor.agent.md` (353L), `binding-initializer.agent.md` (346L), `governance-factory.agent.md` (339L), `tech-solution-architect.agent.md` (325L)) extraindo tabelas/catálogos verbosos para `.github/skills/**/references/*.md`.
- **verification_command**: `pytest tests/governance_audit/test_local_project_isolation.py -q && python -c "import pathlib, sys; over = [f'{p}:{len(p.read_text(encoding="utf-8").splitlines())}' for p in pathlib.Path('.github/agents').rglob('*.agent.md') if 'templates' not in p.parts and len(p.read_text(encoding='utf-8').splitlines()) > 300]; assert not over, f'Agents > 300L: {over}'; sys.exit(0)"`
- **Critério de aceite**: Zero violações `R-043`/`R-044` e `0` arquivos `.agent.md` ativos acima de 300 linhas (exit code `0`).

### T-03 — Desacoplamento Unidirecional em `SKILL.md` e Atualização de `.index.json`

- **task_id**: `T-03`
- **depends_on**: `["T-01"]`
- **target_files**:
  - `.github/skills/**/SKILL.md`
  - `.github/skills/.index.json`
- **Ação**: Remover todas as declarações inversas `*.agent.md`, `*.prompt.md` e `*.instructions.md` de `source_docs` e `source_docs_lazy` nos frontmatters de `.github/skills/**/SKILL.md`, preservando o mapeamento reverso exclusivamente em `related_agents` dentro de `.github/skills/.index.json`.
- **verification_command**: `python -c "import json, pathlib, re, sys; idx = json.loads(pathlib.Path('.github/skills/.index.json').read_text(encoding='utf-8')); assert idx, 'Index vazio'; bad = [str(p) for p in pathlib.Path('.github/skills').glob('*/SKILL.md') if p.parent.name != 'templates' and re.search(r'\.(?:agent|prompt|instructions)\.md', p.read_text(encoding='utf-8').split('---', 2)[1])]; assert not bad, f'Acoplamento inverso residual: {bad}'; sys.exit(0)"`
- **Critério de aceite**: `0` referências a `.agent.md`, `.prompt.md` ou `.instructions.md` em frontmatters de `SKILL.md` e `.index.json` íntegro (exit code `0`).

### T-04 — Padronização e Asserção Binária do Gatilho `"Use quando"` por Skill

- **task_id**: `T-04`
- **depends_on**: `["T-03"]`
- **target_files**:
  - `.github/skills/**/SKILL.md`
- **Ação**: Garantir que 100% das *skills* ativas em `.github/skills/*/SKILL.md` contenham no campo `description` do frontmatter o gatilho explícito `"Use quando"`, assegurando descoberta progressiva Tier 1 determinística sem depender de links reversos `source_docs`.
- **verification_command**: `python -c "import pathlib, re, sys; skills = sorted(p for p in pathlib.Path('.github/skills').glob('*/SKILL.md') if p.parent.name != 'templates'); assert len(skills) >= 81, len(skills); missing = [str(p) for p in skills if not re.search(r'Use quando\b', p.read_text(encoding='utf-8').split('---', 2)[1])]; assert not missing, f'Skills sem Use quando: {missing}'; sys.exit(0)"`
- **Critério de aceite**: Exit code `0` com 100% das `SKILL.md` ativas contendo `"Use quando"` validado individualmente no frontmatter.

### T-05 — Reclassificação `source_docs_lazy`, Sincronização `<execution_protocol>` e Saneamento de Templates

- **task_id**: `T-05`
- **depends_on**: `["T-02", "T-04"]`
- **target_files**:
  - `tools/agent_protocol_sync/sync_execution_protocol.py`
  - `.github/agents/**/*.agent.md`
  - `.github/prompts/**/*.prompt.md`
  - `.github/agents/templates/agent-template.md`
  - `.github/skills/templates/skill-template.md`
- **Ação**: Reclassificar documentos > 300 linhas para `source_docs_lazy` nos agentes/prompts aplicáveis, remover comentários/marcadores legados `AGENT-SOURCE-DOCS-SYNC` / `sync_required_source_docs` de `agent-template.md` e `skill-template.md`, e executar `tools/agent_protocol_sync/sync_execution_protocol.py` garantindo paridade estrita de `CLAUSE_LAZY_DOCS` sem exceder 300 linhas nos `.agent.md`.
- **verification_command**: `python tools/agent_protocol_sync/sync_execution_protocol.py --check`
- **Critério de aceite**: `sync_execution_protocol.py --check` retorna exit code `0` e templates canônicos isentos de marcadores legados.

### T-06 — Evolução e Verde Prévio do Validador Canônico `test_r066_progressive_disclosure_budget.py`

- **task_id**: `T-06`
- **depends_on**: `["T-05"]`
- **target_files**:
  - `tests/governance_audit/test_r066_progressive_disclosure_budget.py`
- **Ação**: Reaproveitar e expandir `tests/governance_audit/test_r066_progressive_disclosure_budget.py` (sem criar scripts paralelos) para validar nativamente: (1) proibição universal de qualquer arquivo > 300 linhas em `source_docs` full-load; (2) teto de 300 linhas em `.agent.md` e `SKILL.md` ativos (ignorando `tmp/` e `templates/`); (3) proibição de acoplamento inverso `Skill -> Agent/Prompt/Instructions`; (4) presença obrigatória de `"Use quando"` por `SKILL.md`; e (5) remoção do acoplamento interno deste teste ao subprocesso legado `sync_lazy_source_docs.py`, exigindo execução **100% verde antes** do descomissionamento em `T-08`.
- **verification_command**: `pytest tests/governance_audit/test_r066_progressive_disclosure_budget.py -q`
- **Critério de aceite**: Novo validador consolidado passando 100% em verde (exit code `0`) antes da remoção do validador/sincronizador antigo.

### T-07 — Inventário Determinístico de Consumidores de `agent_source_docs_sync` por Varredura

- **task_id**: `T-07`
- **depends_on**: `["T-06"]`
- **target_files**:
  - `audit_t01_report.json`
- **Ação**: Executar varredura determinística equivalente a `grep -rnE "agent_source_docs_sync|sync_required_source_docs|sync_lazy_source_docs|AGENT-SOURCE-DOCS-SYNC"` sobre `.githooks/`, `.github/workflows/`, `tests/`, `tools/toolsmith_verify/`, `.github/agents/` e `.github/skills/` (excluindo `docs/plans/` e `CHANGELOG.md`), registrando a lista completa de consumidores em `audit_t01_report.json["consumers_inventory"]` para guiar a migração cirúrgica em `T-08`.
- **verification_command**: `python -c "import json, pathlib, sys; d = json.loads(pathlib.Path('audit_t01_report.json').read_text(encoding='utf-8')); inv = d.get('consumers_inventory'); assert isinstance(inv, dict) and {'githooks', 'ci_workflows', 'tests', 'toolsmith_verify', 'agents_and_skills'}.issubset(inv.keys()), 'Inventário incompleto'; sys.exit(0)"`
- **Critério de aceite**: `consumers_inventory` persistido em `audit_t01_report.json` cobrindo explicitamente os 5 escopos (`.githooks`, CI, `tests`, `toolsmith_verify`, `agents/skills`) com exit code `0`.

### T-08 — Migração dos Consumidores Mapeados e Remoção Controlada de `tools/agent_source_docs_sync/**`

- **task_id**: `T-08`
- **depends_on**: `["T-07"]`
- **target_files**:
  - `.github/workflows/routing-quality-gate.yml`
  - `tests/governance_audit/test_sync_required_source_docs_invariants.py`
  - `tests/governance_audit/test_playwright_mcp_frontend_governance.py`
  - `tests/governance_audit/test_telemetry_emission_governance.py`
  - `tools/agent_source_docs_sync/**`
- **Ação**: Com `test_r066_progressive_disclosure_budget.py` já verde (`T-06`) e guiado por `consumers_inventory` (`T-07`), substituir a chamada a `tools/agent_source_docs_sync/...` em `.github/workflows/routing-quality-gate.yml` pela execução de `pytest tests/governance_audit/test_r066_progressive_disclosure_budget.py -q`, migrar/remover asserções acopladas a `sync_required_source_docs` nos 3 arquivos de teste consumidores e remover o diretório `tools/agent_source_docs_sync/**`.
- **verification_command**: `pytest tests/governance_audit/test_r066_progressive_disclosure_budget.py tests/governance_audit/test_playwright_mcp_frontend_governance.py tests/governance_audit/test_telemetry_emission_governance.py -q && python -c "import pathlib, sys; assert not pathlib.Path('tools/agent_source_docs_sync').exists(), 'Diretório ainda existe'; hits = [str(p) for base in ('.githooks', '.github/workflows', 'tests', 'tools/toolsmith_verify', '.github/agents') if pathlib.Path(base).exists() for p in pathlib.Path(base).rglob('*') if p.is_file() and '__pycache__' not in p.parts and any(k in p.read_text(encoding='utf-8', errors='ignore') for k in ('agent_source_docs_sync', 'sync_required_source_docs', 'sync_lazy_source_docs'))]; assert not hits, f'Consumidores órfãos: {hits}'; sys.exit(0)"`
- **Critério de aceite**: Suíte migrada verde, `tools/agent_source_docs_sync/` removido e `0` consumidores órfãos em `.githooks`, CI, `tests`, `toolsmith_verify` e `.github/agents` (exit code `0`).
- **Escopo da varredura de órfãos e tratamento de resíduos (`R-065` Ajuste 3)**: a varredura de órfãos em `T-08` não abrange `.github/skills/**` nem os templates (`.github/agents/templates/agent-template.md` e `.github/skills/templates/skill-template.md`, já tratados em `T-05` e inspecionados em `T-07`) porque o resíduo documental remanescente em `.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md` é saneado e validado especificamente na etapa subsequente (`T-09`).

### T-09 — Sincronização Documental de Governança e Transição Escopada para `REVIEW_PENDING`

- **task_id**: `T-09`
- **depends_on**: `["T-08"]`
- **target_files**:
  - `.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md`
  - `docs/plans/governance/20261121-020000-migracao-r066-progressive-disclosure.md`
- **Ação**: Atualizar a referência histórica a `agent_source_docs_sync` em `.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md` apontando para `tests/governance_audit/test_r066_progressive_disclosure_budget.py` e atualizar `docs/plans/governance/20261121-020000-migracao-r066-progressive-disclosure.md` para `status: REVIEW_PENDING` visando auditoria pós-execução N1/N2/N3 por @agent-auditor.
- **verification_command**: `pytest tests/governance_audit/test_r066_progressive_disclosure_budget.py tests/governance_audit/test_local_project_isolation.py -q && python -c "import pathlib, sys; sm = pathlib.Path('.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md').read_text(encoding='utf-8'); pl = pathlib.Path('docs/plans/governance/20261121-020000-migracao-r066-progressive-disclosure.md').read_text(encoding='utf-8'); assert 'test_r066_progressive_disclosure_budget.py' in sm and 'status: REVIEW_PENDING' in pl; sys.exit(0)"`
- **Critério de aceite**: Testes escopados do domínio R-066/isolamento passando com exit code `0` (sem executar a suíte inteira) e plano real em `REVIEW_PENDING`.

## 7. Critérios de Aceitação Globais e Estratégia de Rollback (Reversibilidade T2)

### Critérios de Aceitação Globais

1. **Orçamento R-066 Estrito**: `0` documentos > 300 linhas em `source_docs` full-load e `0` arquivos `.agent.md` ou `SKILL.md` ativos acima de 300 linhas.
2. **Grafo Unidirecional e Descoberta Tier 1**: `0` ocorrências de `*.agent.md`, `*.prompt.md` ou `*.instructions.md` nos frontmatters de `SKILL.md` e 100% das 81 *skills* com gatilho `"Use quando"` validado.
3. **Descomissionamento Sem Órfãos**: `tools/agent_source_docs_sync/**` removido somente após `test_r066_progressive_disclosure_budget.py` verde (`T-06`) e inventário limpo (`T-07`/`T-08`).
4. **Simetria de Conformidade `R-064`**: 100% das entradas de `allowed_files` tocadas por pelo menos uma tarefa entre `T-01` e `T-09`, `within_allowed_files: true` e `out_of_scope_files: []`.

### Estratégia de Rollback (Pipeline CI e Sincronizadores)

- **Classificação de Reversibilidade**: `T2` (alterações exclusivamente em arquivos rastreados pelo Git, sem mutação externa).
- **Rollback Granular por Micro-Tarefa (`T-01` a `T-09`)**: se o `verification_command` binário falhar após 1 tentativa de reparo, reverter imediatamente os `target_files` da tarefa via `git checkout HEAD -- <target_files>` (e remover artefato novo não rastreado se aplicável).
- **Rollback Específico de Pipeline CI e Sincronizadores (`T-08`)**: caso a substituição de `agent_source_docs_sync` em `.github/workflows/routing-quality-gate.yml` ou a migração dos testes consumidores gere falso-positivo ou regressão no pipeline de CI:
  1. Restaurar atomicamente o sincronizador, o workflow de CI e os testes consumidores: `git checkout HEAD -- .github/workflows/routing-quality-gate.yml tools/agent_source_docs_sync/ tests/governance_audit/`.
  2. Reexecutar `pytest tests/governance_audit/test_r066_progressive_disclosure_budget.py -q` para atestar retorno imediato ao estado verde anterior.
- **Rollback Global de Emergência**: `git checkout HEAD -- audit_t01_report.json .github/workflows/routing-quality-gate.yml tools/agent_source_docs_sync/ tools/agent_protocol_sync/sync_execution_protocol.py tests/governance_audit/ .github/agents/ .github/skills/ .github/prompts/`, mantendo o registro diagnóstico neste plano.

## 8. Parecer do Revisor Cético Pré-HITL (R-064)

- **Revisor**: `@plan-critic`
- **Workflow Trace ID**: `wf-gov-plan-rereview-001`
- **Rodada**: `2/2` (`review_tier1: PASS`)
- **Veredito**: `PASS_WITH_NITS`
- **Resumo de Achados**: `0 BLOCKER, 0 HIGH, 1 MEDIUM, 2 LOW, 1 NIT`
- **Status do Plano**: mantido em `DRAFT` (`approved: false`) aguardando deliberação humana no Gate HITL (`R-064`).
- **Histórico Rodada 1/2 (`NEEDS_REVISION` → saneado)**: eliminada referência a plano externo inexistente, alinhadas as 9 micro-tarefas (`T-01` a `T-09`), incluído inventário `T-07` antes da deleção em `T-08`, reconciliadas as contagens em `T-01`, assegurado `verification_command` binário em 100% das tarefas e justificada `T-04` (`YAGNI`).

| # | Severidade | Achado (Rodada 2/2) | Diretriz / Resolução Aplicada |
|---|---|---|---|
| 1 | `MEDIUM` | `T-05` e `T-08` com globs amplos em `target_files`. | Subdividir por lote na execução caso passem de 5 min. |
| 2 | `LOW` | `rollback_plan` restaura `.githooks/pre-commit`, que não está em `allowed_files`/`target_files`. | **Ajustado**: `.githooks/pre-commit` (e reconfiguração acoplada de `core.hooksPath`) removido do `rollback_plan` no frontmatter e da Seção 7 no corpo do plano. |
| 3 | `LOW` | Varredura de órfãos em `T-08` não cobre `.github/skills/**` e templates. | **Ajustado**: registrado em `T-08` que os templates são tratados em `T-05`/`T-07` e que o resíduo em `.github/skills/governance-audit-patterns/references/smells-catalog-detailed.md` é tratado em `T-09`. |
| 4 | `NIT` | Frontmatter desatualizado após re-revisão. | **Ajustado**: frontmatter atualizado (`review_verdict: "PASS_WITH_NITS"`, `review_rounds: 2`, `review_tier1: "PASS"`, `critic_findings_summary`). |

## 9. Parecer de Conformidade Pós-Execução (R-064 / § 10.9)

- `post_exec_review_verdict`: `null` *(aguardando aprovação HITL e execução pelo @governance-maintainer)*
- `post_exec_reviewer`: `@agent-auditor`
- `post_exec_reviewed_at`: `null`

## 10. Checklist de Governança e Idempotência Pós-Revisão (`/plan-lessons-harvester`)

- [x] Frontmatter YAML `R-064` completo com `status: DRAFT`, `approved: false`, `related-planning-doc` real e `rollback_plan` consistente com a Seção 7.
- [x] Simetria 1:1 entre `allowed_files` e os `target_files` das **9 micro-tarefas (`T-01` a `T-09`)**, sem caminhos órfãos e sem paths locais (`R-043` / `R-044`).
- [x] Sequência causal `T-05`/`T-06` (verde prévio) → `T-07` (inventário) → `T-08` (migração + remoção) → `T-09` (validação escopada) com `verification_command` binário em 100% das tarefas.
- [x] Revisão cética Pré-HITL Rodada 2/2 aprovada por @plan-critic (`PASS` ou `PASS_WITH_NITS`).
- [ ] Aprovação explícita do usuário no Gate HITL (`R-064`).
- [ ] Elegível para colheita idempotente futura via `/plan-lessons-harvester` após conclusão (`lessons_extracted: false`).
