---
status: "APPROVED"
approved: true
author: "@agent-auditor"
reviewer: "@plan-critic"
plan_type: "governance"
tier: "light"
created_at: "2026-11-29"
related-planning-doc: "docs/plans/governance/20261128-120000-governance-maintenance-plan-critic-v2-rejeicoes.md"
rollback_plan: "git restore dos 22 arquivos existentes de allowed_files e remoção dos 2 arquivos criados (materializer-preflight-checklist.md e test_materializer_preflight_and_revision_routing.py). Reversão é atômica por commit único; sem migração de dados."
review_verdict: "PASS_WITH_NITS"
review_rounds: 2
review_tier1: "PASS"
post_exec_review_verdict: "PASS_WITH_NITS"
post_exec_reviewer: "@agent-auditor"
post_exec_reviewed_at: "2026-11-29"
session_id: "sess-20261129-gov-materializer-preflight-001"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-governance-separacao-planejar-materializar-preflight-p1-p12"
parent_plan_ref: "N/A — plano raiz"
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 3 # 1 MEDIUM + 2 LOW
  nits: 0
  last_verdict: "PASS_WITH_NITS"
  author_ref: "@agent-auditor"
allowed_files:
  - ".github/skills/plan-conformance-patterns/references/materializer-preflight-checklist.md" # CRIAÇÃO
  - ".github/skills/plan-conformance-patterns/SKILL.md"
  - ".github/skills/plan-conformance-patterns/references/pre-hitl-skeptical-review-rubric.md"
  - ".github/skills/handoff-governance/SKILL.md"
  - ".github/agents/docs-engineer.agent.md"
  - ".github/agents/plan-critic.agent.md"
  - ".github/agents/agent-router.agent.md"
  - ".github/agents/agent-auditor.agent.md"
  - ".github/agents/feature-planner.agent.md"
  - ".github/agents/refactor-planner.agent.md"
  - ".github/agents/test-strategy.agent.md"
  - ".github/agents/governance-factory.agent.md"
  - ".github/agents/backend/database/database-arch-advisor.agent.md"
  - ".github/agents/backend/ejb/ejb-arch-advisor.agent.md"
  - ".github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md"
  - ".github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md"
  - ".github/agents/backend/struts/struts-arch-advisor.agent.md"
  - ".github/agents/frontend/angular/angular-arch-advisor.agent.md"
  - ".github/agents/frontend/react/react-arch-advisor.agent.md"
  - ".github/agents/workflows/invariantes-e-protocolos.md"
  - ".github/agents/workflows/workflow-governance-maintenance.md"
  - ".github/agents/workflows.md"
  - ".github/agents/routing-graph.yaml"
  - "tests/governance_audit/test_materializer_preflight_and_revision_routing.py" # CRIAÇÃO
---

# Plano de Manutenção de Governança — Separação Planejar × Materializar, Roteamento do Loop NEEDS_REVISION e Preflight P1–P12 do Materializador

## Destino e Papel Read-Only (R-064)

- Destino: docs/plans/governance/20261129-100000-governance-maintenance-separacao-planejar-materializar-preflight.md.
- Autoria/persistência: diagnóstico por @agent-auditor (Read-Only, Score 0), planejador de origem no WORKFLOW-GOVERNANCE-MAINTENANCE. Persistência DRAFT por @docs-engineer (motivo plano_materializacao_pendente). Revisão por @plan-critic (teto 2x, tier light). Gate HITL via ask_questions.
- Execução (C7): tarefas declarativas: @governance-maintainer. Tarefa Python (T-19): cadeia @python-router → @python-arch-advisor → @python-developer / @python-test-engineer, com plano filho implementation e parent_plan_ref apontando para este plano.
- YAGNI (R-011): C1–C10, hard-stop validate_plan_v2_frontmatter, 6 chaves v2 e o pointer do checklist nos emissores (parent plan) ficam fora de escopo; só regressão nos gates T-16..T-22. Nos planejadores entra apenas 1 linha de reingresso (T-12..T-15), pois o autor é o destinatário de plano_revisao_conteudo.

## 1. Escopo da Manutenção, Achados e Diagnóstico Forense (Q0)

Frente A — Separação de papéis planejar × materializar: @docs-engineer corrige só forma; @plan-critic classifica cada finding com tipo (forma | conteudo) e owner_sugerido; roteamento NEEDS_REVISION: forma → @docs-engineer (plano_materializacao_pendente), conteudo → author do plano com motivo plano_revisao_conteudo (no WORKFLOW-GOVERNANCE-MAINTENANCE o author é o @agent-auditor); teto do ciclo inteiro 2x (3x em tier full), qualquer rota; ESCALATED_HITL inalterado. Os planejadores que repetem a Cadeia Pós-Plano Obrigatória recebem 1 linha de alinhamento.
Frente B — Preflight de materialização: checklist lazy N3 materializer-preflight-checklist.md (P1..P12) que garante a forma antes de gravar, evitando que @plan-critic gaste rodadas em defeitos mecânicos (T1) e liberando M1..M12 para conteúdo.
Achados: G-01 (2.12/2.34, Alto) loop NEEDS_REVISION → DocsEng em workflow-governance-maintenance.md:22 e invariantes-e-protocolos.md:305-307 não distingue forma de conteúdo; @docs-engineer recebe achados que não pode corrigir. G-02 (2.12, Alto) plan-critic.agent.md emite findings sem tipo nem owner_sugerido; rubrica §9 define teto só por rodada. G-03 (2.34/R-064, Alto) docs-engineer.agent.md:120 só valida schema v2, sem checklist de forma P1..P12. G-04 (2.12, Alto) agent-auditor, feature-planner, refactor-planner, test-strategy, 7 *-arch-advisor e governance-factory descrevem a cadeia pós-plano sem o reingresso plano_revisao_conteudo. G-05 (2.29/R-055 Q3, Médio) nenhum sensor cobre destino do roteamento, tipo/owner_sugerido, teto do ciclo, P1..P12 forma/conteudo ou paridade Prosa↔Mermaid do novo ramo.

### Diagnóstico Forense — RCA Upstream (R-055 Q0)

- Origem Upstream: o @docs-engineer (Score 3) é o único materializador, mas não tem preflight próprio de forma, e o loop NEEDS_REVISION não tem regra de roteamento por natureza do achado; toda rejeição retorna ao mesmo agente e o autor do conteúdo nunca é reacionado.
- Análise de Escape: sensores atuais (test_pre_hitl_skeptical_plan_gate, test_universal_plan_materialization_governance, test_planner_preflight_v2_enforcement) validam presença de tokens e C1–C10 nos emissores; nenhum valida o destino do retorno de NEEDS_REVISION; o Mermaid PlanCritic → RouterRev → DocsEng passa em test_workflows_parity_and_gates (tokens, linha 315) porque os tokens existem. Nenhum teste fixa a frase "Cadeia Pós-Plano Obrigatória".
- Neutralização na Fonte: Frente A: tipo + owner_sugerido no @plan-critic, plano_revisao_conteudo no SSOT (handoff-governance), decision tree no @agent-router, alinhamento de 12 planejadores. Frente B: checklist P1..P12 no materializador. Sensor Q3 que quebra o build se qualquer elo divergir.

## 2. Artefatos Afetados e `allowed_files`

24 caminhos: 22 existentes (verificados em disco) + 2 de criação (materializer-preflight-checklist.md e test_materializer_preflight_and_revision_routing.py); sem itens condicionais; todos têm tarefa de mutação (T-01..T-15, T-19).
Distribuição: 3 skills/references; 3 agents do fluxo (docs-engineer, plan-critic, agent-router); 12 planejadores (agent-auditor, feature-planner, refactor-planner, test-strategy, governance-factory, 7 *-arch-advisor); 4 workflows/roteamento; 1 sensor (test_materializer_preflight_and_revision_routing.py).
Tetos (P12), linhas atuais → limite: router 493 (+≤8) → 550; agents especialistas ≤ 460 (agent-auditor 200, feature-planner 174, refactor-planner 208, test-strategy 145, governance-factory 335, docs-engineer 157, plan-critic 145, arch-advisors 126–151); SKILL.md ≤ 300 (plan-conformance 147); sem teto de bytes em agents, invariantes, workflows.md, routing-graph.yaml.

### 2.1 Mapa P1..P12 ↔ M1..M12

P = forma, determinístico, @docs-engineer, antes de gravar (corrige sozinho a parte "forma"). M = conteúdo, semântico, @plan-critic. A parte "conteudo" de cada P não é corrigida pelo @docs-engineer: devolve ao author com plano_revisao_conteudo. validate_plan_v2_frontmatter equivalente em Node.js no Windows.

| P | Ref. | Forma (docs-engineer corrige) | Conteúdo (devolve ao author) | M |
|---|---|---|---|---|
| P1 | T1-4 | plan_type implementation sem tier, plan_ref ou rollback_plan: acrescentar campo ausente já definido no plano | valor de tier/rollback_plan que exige decisão | M2 |
| P2 | T1-4/T2-CONS | plan_ref autorreferencial: apontar ao plano pai ou omitir, conforme plan-frontmatter-r064.md | qual é o plano pai correto | M4 |
| P3 | T1-7 | placeholders (`TODO`, `TBD`, `<...>`, `"..."` isolado), inclusive em rollback_plan: detectar e bloquear gravação | texto que substitui o placeholder | M8 |
| P4 | T1-8 | 6 chaves v2 (session_id, workflow_id, workflow_trace_id, parent_plan_ref, critic_rubric_gaps, critic_findings_summary) se created_at ≥ 2026-11-15; reviewer ≠ author; author_ref == author; via validate_plan_v2_frontmatter (Node no Windows) | valor semântico de parent_plan_ref | M4 |
| P5 | T1-5/T2-SCOPE | allowed_files inexistentes não declarados criação; itens condicionais; contagem declarada divergente da lista | alvo de allowed_files sem mutação em nenhuma tarefa (incluir tarefa ou remover caminho) | M6 |
| P6 | T1-1/T1-3/T1-6 | regex `^\d{8}-\d{6}-[a-z0-9-]+\.md$`; plan_type == subpasta; seções do template presentes | adequação do slug e título à intenção | M1 |
| P7 | T2-MICRO-TASKS/T2-TEST | só FORMA: IDs T-NN, target_files ⊆ allowed_files, verification_command presente e não interativo | mérito da tarefa e do comando (atomicidade 2–5 min, binário) | M7 |
| P8 | T2-COH/C10 | números coerentes entre frontmatter, lista e texto; sem sincronização cosmética de frontmatter ↔ parecer pendente | quais números/escopo estão corretos | M10 |
| P9 | C10/R-043/R-044 | sem .github/instructions/local/**, *.local.*, slug de projeto local (exceção `<path_externo>/docs/**`); paridade Prosa↔Mermaid se workflow-*.md/invariantes em allowed_files | fluxo semanticamente correto do ramo | M9 |
| P10 | T2-RCA | presença formal das 3 seções (Origem Upstream, Análise de Escape, Neutralização na Fonte) ou isenção evolutivo | substância da RCA | M5 |
| P11 | R-064 | seção "## Parecer do Revisor Cético Pré-HITL (R-064)" + frontmatter (review_rounds, review_verdict, critic_findings_summary) sincronizados na mesma gravação | veredito e findings do crítico | M11 |
| P12 | R-055 Q3 | listar testes de tests/governance_audit/ que auditam os arquivos alterados (golden master, tetos) e registrar se não cobertos | suficiência da estratégia de testes | M12 |

M1 título, slug e escopo coerentes com a intenção | M2 plan_type e intencao_plano coerentes | M3 completude do escopo vs solicitação (YAGNI) | M4 parent_plan_ref e linhagem | M5 substância da RCA Q0 | M6 allowed_files mínimo e suficiente | M7 micro-tarefas atômicas com verification_command binário | M8 rollback e riscos plausíveis | M9 segregação C7 e isolamento territorial | M10 fluxos, decisões e números semanticamente corretos | M11 veredito/rodadas e Portão Q1/Q2/Q3 substantivos | M12 estratégia de testes suficiente.
Formato do checklist (T-01): uma linha por item, `- **P1:** [F] ... | [C] ...`, [F] = forma (docs-engineer corrige), [C] = conteúdo (devolve com plano_revisao_conteudo). Cabeçalho + 12 linhas; ≤ 2048 B e ≤ 40 linhas.

## 3. Plano de Correção em Lote (Plan-Then-Batch)

Formato: no checklist `- **P1:** ...`; na rubrica `M1:`. Comandos node -e não interativos; exit 1 antes e 0 depois. Executor das tarefas declarativas: @governance-maintainer.
T-01 (3 min) depends_on []; target: materializer-preflight-checklist.md (P1..P12 do §2 com [F]/[C]). target_files: [.github/skills/plan-conformance-patterns/references/materializer-preflight-checklist.md]. verification_command: node -e "const fs=require('fs');const s=fs.readFileSync('.github/skills/plan-conformance-patterns/references/materializer-preflight-checklist.md','utf8');const ok=Buffer.byteLength(s)<=2048&&s.split('\n').length<=40&&Array.from({length:12},(_,i)=>'P'+(i+1)+':').every(k=>s.includes(k))&&s.includes('[F]')&&s.includes('[C]')&&s.includes('plano_revisao_conteudo');process.exit(ok?0:1)"
T-02 (2 min) ponteiro em plan-conformance-patterns/SKILL.md; depends T-01; passa a 4 referências; ≤ 300 linhas. target_files: [.github/skills/plan-conformance-patterns/SKILL.md]. verification_command: node -e "const fs=require('fs');const s=fs.readFileSync('.github/skills/plan-conformance-patterns/SKILL.md','utf8');process.exit(s.includes('materializer-preflight-checklist.md')&&!s.includes('3 referências suplementares')&&s.split('\n').length<=300?0:1)"
T-03 (5 min) rubrica: seção M1..M12, campos tipo/owner_sugerido, teto do ciclo inteiro; depends T-01; preservar "Teto 2x","3x", Noise Budget 5. target_files: [.github/skills/plan-conformance-patterns/references/pre-hitl-skeptical-review-rubric.md]. verification_command: node -e "const fs=require('fs');const s=fs.readFileSync('.github/skills/plan-conformance-patterns/references/pre-hitl-skeptical-review-rubric.md','utf8');const ok=['owner_sugerido','tipo','plano_revisao_conteudo','Teto 2x','3x','Noise Budget'].every(k=>s.includes(k))&&Array.from({length:12},(_,i)=>'M'+(i+1)+':').every(k=>s.includes(k));process.exit(ok?0:1)"
T-04 (4 min) plan-critic.agent.md: findings com tipo/owner_sugerido; teto do ciclo inteiro; depends T-03; banner e Retorno ao Router inalterados. target_files: [.github/agents/plan-critic.agent.md]. verification_command: node -e "const s=require('fs').readFileSync('.github/agents/plan-critic.agent.md','utf8');process.exit(['owner_sugerido','tipo','plano_revisao_conteudo'].every(k=>s.includes(k))&&!s.includes('create_file')&&s.split('\n').length<=460?0:1)"
T-05 (4 min) docs-engineer.agent.md: pointer do preflight (linha ≤ 200 chars) + vedação de alterar conteúdo; depends T-01; tools e seções inalteradas. target_files: [.github/agents/docs-engineer.agent.md]. verification_command: node -e "const s=require('fs').readFileSync('.github/agents/docs-engineer.agent.md','utf8');const l=s.split('\n').filter(x=>x.includes('materializer-preflight-checklist.md'));process.exit(l.length>0&&l.every(x=>x.length<=200)&&s.includes('plano_revisao_conteudo')&&s.split('\n').length<=460?0:1)"
T-06 (3 min) handoff-governance/SKILL.md: registrar plano_revisao_conteudo (+≤ 6 linhas). target_files: [.github/skills/handoff-governance/SKILL.md]. verification_command: node -e "process.exit(require('fs').readFileSync('.github/skills/handoff-governance/SKILL.md','utf8').includes('plano_revisao_conteudo')?0:1)"
T-07 (4 min) agent-router.agent.md: decision tree NEEDS_REVISION por tipo/owner_sugerido (forma → @docs-engineer; conteudo → author via plano_revisao_conteudo); depends T-06; atual 493 linhas, +≤ 8 (teto 550); sem context-mode (R-054). target_files: [.github/agents/agent-router.agent.md]. verification_command: node -e "const s=require('fs').readFileSync('.github/agents/agent-router.agent.md','utf8');process.exit(['plano_revisao_conteudo','owner_sugerido','@docs-engineer'].every(k=>s.includes(k))&&s.split('\n').length<=550?0:1)"
T-08 (4 min) routing-graph.yaml: motivo e transição na etapa de materialização/revisão; depends T-06. target_files: [.github/agents/routing-graph.yaml]. verification_command: node -e "process.exit(require('fs').readFileSync('.github/agents/routing-graph.yaml','utf8').includes('plano_revisao_conteudo')?0:1)"
T-09 (5 min) invariantes-e-protocolos.md §10.7 + Mermaid (aresta NEEDS_REVISION linhas 305–307, bifurcação forma/conteúdo, teto do ciclo); depends T-03. target_files: [.github/agents/workflows/invariantes-e-protocolos.md]. verification_command: node -e "const s=require('fs').readFileSync('.github/agents/workflows/invariantes-e-protocolos.md','utf8');process.exit(['plano_revisao_conteudo','ESCALATED_HITL','NEEDS_REVISION'].every(k=>s.includes(k))&&(s.match(/plano_revisao_conteudo/g)||[]).length>=2?0:1)"
T-10 (5 min) workflow-governance-maintenance.md: prosa do Estado 3 + aresta Mermaid linha 22 (retorno ao @agent-auditor); depends T-09; 1 único cabeçalho "Estado 3". target_files: [.github/agents/workflows/workflow-governance-maintenance.md]. verification_command: node -e "const s=require('fs').readFileSync('.github/agents/workflows/workflow-governance-maintenance.md','utf8');process.exit((s.match(/plano_revisao_conteudo/g)||[]).length>=2?0:1)"
T-11 (3 min) workflows.md: linha da tabela do workflow de governança (e Mermaid, se houver); depends T-09. target_files: [.github/agents/workflows.md]. verification_command: node -e "process.exit(require('fs').readFileSync('.github/agents/workflows.md','utf8').includes('plano_revisao_conteudo')?0:1)"
T-12 (4 min) alinhamento D-10 em agent-auditor, feature-planner, refactor-planner, test-strategy (.agent.md em .github/agents/); depends T-06. target_files: [.github/agents/agent-auditor.agent.md, .github/agents/feature-planner.agent.md, .github/agents/refactor-planner.agent.md, .github/agents/test-strategy.agent.md]. verification_command: node -e "const fs=require('fs');const f=['agent-auditor','feature-planner','refactor-planner','test-strategy'].map(n=>'.github/agents/'+n+'.agent.md');process.exit(f.every(p=>{const s=fs.readFileSync(p,'utf8');return s.includes('plano_revisao_conteudo')&&s.split('\n').length<=460})?0:1)"
T-13 (3 min) alinhamento D-10 em governance-factory.agent.md (335 linhas, ≤ 460), junto ao contrato pós-plano da linha 335; depends T-06. target_files: [.github/agents/governance-factory.agent.md]. verification_command: node -e "const s=require('fs').readFileSync('.github/agents/governance-factory.agent.md','utf8');process.exit(s.includes('plano_revisao_conteudo')&&s.split('\n').length<=460?0:1)"
T-14 (5 min) alinhamento D-10 nos arch-advisors database, ejb, spring-boot, spring-reactive, struts (`.github/agents/backend/<stack>/<stack>-arch-advisor.agent.md`); depends T-06. target_files: [.github/agents/backend/database/database-arch-advisor.agent.md, .github/agents/backend/ejb/ejb-arch-advisor.agent.md, .github/agents/backend/spring-boot/spring-boot-arch-advisor.agent.md, .github/agents/backend/spring-reactive/spring-reactive-arch-advisor.agent.md, .github/agents/backend/struts/struts-arch-advisor.agent.md]. verification_command: node -e "const fs=require('fs');const f=['database','ejb','spring-boot','spring-reactive','struts'].map(n=>'.github/agents/backend/'+n+'/'+n+'-arch-advisor.agent.md');process.exit(f.every(p=>{const s=fs.readFileSync(p,'utf8');return s.includes('plano_revisao_conteudo')&&s.split('\n').length<=460})?0:1)"
T-15 (3 min) alinhamento D-10 nos arch-advisors angular e react (.github/agents/frontend/angular/angular-arch-advisor.agent.md e .github/agents/frontend/react/react-arch-advisor.agent.md); depends T-06. target_files: [.github/agents/frontend/angular/angular-arch-advisor.agent.md, .github/agents/frontend/react/react-arch-advisor.agent.md]. verification_command: node -e "const fs=require('fs');const f=['angular','react'].map(n=>'.github/agents/frontend/'+n+'/'+n+'-arch-advisor.agent.md');process.exit(f.every(p=>{const s=fs.readFileSync(p,'utf8');return s.includes('plano_revisao_conteudo')&&s.split('\n').length<=460})?0:1)"
T-16 (2 min) gate estrutural Read-Only; depends T-01..T-15; target_files: []. verification_command: node -e "const fs=require('fs');const c=[['.github/agents/plan-critic.agent.md','owner_sugerido'],['.github/agents/docs-engineer.agent.md','materializer-preflight-checklist.md'],['.github/agents/agent-router.agent.md','plano_revisao_conteudo'],['.github/agents/routing-graph.yaml','plano_revisao_conteudo'],['.github/skills/handoff-governance/SKILL.md','plano_revisao_conteudo'],['.github/skills/plan-conformance-patterns/references/materializer-preflight-checklist.md','P12:']];process.exit(c.every(([f,k])=>fs.readFileSync(f,'utf8').includes(k))?0:1)"
T-17 (4 min) gate tetos, golden master e guardrails; depends T-16; target_files: []. verification_command: python -m pytest tests/governance_audit/test_instruction_budget.py tests/governance_audit/test_router_return_section_golden_master.py tests/governance_audit/test_router_agents.py tests/governance_audit/test_router_return_sync_invariants.py tests/governance_audit/test_agent_guardrails_regression.py -q --tb=short
T-18 (5 min) gate planos e workflows; depends T-16; target_files: []. verification_command: python -m pytest tests/governance_audit/test_pre_hitl_skeptical_plan_gate.py tests/governance_audit/test_universal_plan_materialization_governance.py tests/governance_audit/test_planner_preflight_v2_enforcement.py tests/governance_audit/test_plan_lessons_harvester_governance.py tests/governance_audit/test_workflows_parity_and_gates.py tests/governance_audit/test_markdown_ssot_counts_and_mermaid_sync.py tests/governance_audit/test_post_execution_conformance_gate.py tests/governance_audit/test_plan_conformance_skill_boundaries.py -q --tb=short
T-19 (5 min) sensor Q3 via cadeia Python (@python-router → @python-arch-advisor → @python-developer/@python-test-engineer); depends T-17, T-18; target_files: [tests/governance_audit/test_materializer_preflight_and_revision_routing.py]. Invariantes (sem print): (1) checklist existe, ≤ 2048 B, ≤ 40 linhas, P1..P12 cada um com [F] e [C]; (2) rubrica com M1..M12, tipo, owner_sugerido, "Teto 2x" e "3x", teto do ciclo inteiro; (3) pointer no docs-engineer com linha ≤ 200 chars e vedação de alterar conteúdo; (4) plano_revisao_conteudo em plan-critic, agent-router, routing-graph.yaml e handoff-governance; (5) invariantes de destino: agent-router roteia forma → @docs-engineer e conteudo → author via plano_revisao_conteudo, plan-critic emite tipo e owner_sugerido; (6) paridade Prosa↔Mermaid do motivo em workflow-governance-maintenance.md e invariantes-e-protocolos.md; (7) ESCALATED_HITL presente e plan-critic sem create_file; (8) P11: checklist cita a seção do parecer pré-HITL e as chaves review_rounds, review_verdict, critic_findings_summary; (9) os 12 arquivos de alinhamento contêm plano_revisao_conteudo e nenhum dos 18 peers contradiz o teto ("teto 2x R-065"). verification_command: python -m pytest tests/governance_audit/test_materializer_preflight_and_revision_routing.py -q --tb=short (falha antes: arquivo inexistente).
T-20 (5 min) gate suíte completa; depends T-19; target_files: []. verification_command: python -m pytest tests/governance_audit -q --tb=short
T-21 (4 min) gate routing e trajetórias; depends T-20; target_files: []. verification_command: python -m pytest tests/routing_gate tests/operational_flow -q --tb=short
T-22 (2 min) gate de sincronização de catálogo; depends T-21; target_files: []. verification_command: python -m tools.governance_sync --check

## 4. Decisões

D-01 Novo motivo plano_revisao_conteudo (router → author do plano, em achados de conteúdo). Achados de forma reutilizam plano_materializacao_pendente → @docs-engineer; sem motivo novo para forma (YAGNI).
D-02 Cada finding do @plan-critic carrega tipo: forma | conteudo e owner_sugerido: @agente; para conteúdo, owner_sugerido = author do plano.
D-03 Decision tree NEEDS_REVISION: só forma → @docs-engineer; só conteúdo → author com plano_revisao_conteudo; misto → conteúdo primeiro, depois materialização.
D-04 Teto 2x (3x em tier full) conta o ciclo inteiro, qualquer rota; contador é do @plan-critic (review_rounds), não reinicia por rota.
D-05 ESCALATED_HITL inalterado: BLOCKER/HIGH após o teto → ask_questions.
D-06 @docs-engineer não altera conteúdo; só forma, conforme P1..P12 (parte [F]).
D-07 Paridade Prosa↔Mermaid (W-01..W-08): cada ramo novo na prosa e no Mermaid de workflow-governance-maintenance.md e invariantes-e-protocolos.md.
D-08 Checklist com tetos de C1–C10: ≤ 2048 B e ≤ 40 linhas.
D-09 No WORKFLOW-GOVERNANCE-MAINTENANCE o planejador de origem é o @agent-auditor; plano_revisao_conteudo retorna a ele.
D-10 Alinhamento dos planejadores: 1 linha (≤ 300 chars) "Reingresso NEEDS_REVISION: conteudo → author via plano_revisao_conteudo; forma → @docs-engineer; teto 2x (3x full) do ciclo inteiro"; sem tocar seções R-042 nem C1–C10.

## 5. Reúso Sistêmico (R-055: Q0/Q1/Q2/Q3) e Sensores `tests/governance_audit/` — Estratégia de Testes

### Q1 — Peers (lista real em disco: 64 agents; 18 com a frase literal "Cadeia Pós-Plano Obrigatória")

- 3 planejadores: feature-planner, refactor-planner, test-strategy.
- 7 *-arch-advisor: database, ejb, spring-boot, spring-reactive, struts, angular, react.
- 8 routers (Score 1): database, ejb, python, spring-boot, spring-reactive, struts, angular, react.
- Sem a frase literal: agent-auditor (contrato em :141-142), governance-factory (contrato em :335) e python-arch-advisor.
Decisão: editar 12 arquivos com 1 linha de alinhamento (≤ 300 chars): agent-auditor, feature-planner, refactor-planner, test-strategy, governance-factory e 7 *-arch-advisor. Não editar: os 8 routers (Score 1 não planejam; a regra de roteamento fica no agent-router e no SSOT handoff-governance) e python-arch-advisor (não repete a cadeia). O sensor T-19 prova que nenhum dos 18 peers contradiz o teto. Os outros 8 workflows com @plan-critic herdam §10.7 (SSOT). Reconciliação YAGNI: 1 linha por arquivo, sem duplicar a regra completa (2.13); C1–C10 intocado.

### Q2 — Templates

Sem alteração de templates canônicos (já exigem seção de revisão pré-HITL). Novo checklist em references/ da skill plan-conformance-patterns (N3, lazy); SKILL.md recebe apenas o ponteiro (T-02).

### Q3 — Sensor

tests/governance_audit/test_materializer_preflight_and_revision_routing.py via cadeia Python (C7). Escopo no §3 T-19.

### Estratégia de Testes

Gates atômicos T-16..T-22 (2–5 min cada). P12 — testes de tests/governance_audit/ que auditam os arquivos alterados:
- Tetos de linhas: test_instruction_budget (router ≤ 550, especialistas ≤ 460, skills ≤ 300; sem teto de bytes).
- Retorno ao Router (golden master): test_router_return_section_golden_master, test_router_return_sync_invariants, test_router_agents, test_template_sections.
- Guardrails dos agents: test_agent_guardrails_regression (auditor, governance-factory, planejadores, arch-advisors).
- Planejadores e arch-advisors: test_planner_preflight_v2_enforcement, test_universal_plan_materialization_governance, test_planning_doc_template_governance, test_systemic_reuse_gate, test_upstream_rca_gate, test_r064_arch_advisor_gate, test_r064_author_resolution, test_r065_severity_guard e os test_*_consolidation_governance por stack.
- Rubrica e checklist: test_pre_hitl_skeptical_plan_gate (inclui test_rubric_noise_budget_and_ceilings), test_plan_conformance_skill_boundaries, test_plan_lessons_harvester_governance (C1–C10 intocado: 1983 B).
- Workflows e roteamento: test_workflows_parity_and_gates, test_markdown_ssot_counts_and_mermaid_sync, routing_gate/test_routing_quality_gate, operational_flow/test_workflow_trajectories.
- Handoff e pós-execução: test_post_execution_conformance_gate, test_otel_handoff_hydration_governance, test_r064_otel_correlation_fields.
Não cobertos por teste existente (cobertura só pelo sensor T-19): motivo plano_revisao_conteudo, tipo/owner_sugerido, destino do roteamento, teto do ciclo inteiro, checklist P1..P12 (incl. teto de 2048 B) e a frase "Cadeia Pós-Plano Obrigatória" (nenhum teste a fixa).
Falhas esperadas: nenhuma; se teste existente falhar por token, ajustar a redação do alvo (circuit breaker 5a-CB ≤ 1x), nunca o teste.

## 6. Riscos

Golden master "Retorno ao Router" → não tocar seções R-042 de docs-engineer, plan-critic, router e demais agents editados; T-17 roda o teste. Estouro de linhas no router (493/550) → decision tree ≤ 8 linhas, T-07. Estouro de linhas em planejadores (maior: governance-factory 335/460) → 1 linha por arquivo, T-12..T-15. Divergência Prosa↔Mermaid → T-09/T-10/T-11 e invariante 6. Rubrica perde Teto 2x/3x/Noise Budget 5 → T-03 e test_rubric_noise_budget_and_ceilings (em test_pre_hitl_skeptical_plan_gate.py) em T-18. Ambiguidade de @docs-engineer corrigir conteúdo → D-06 + invariante 3. @docs-engineer sem python → P1..P12 por Node.js; validate_plan_v2_frontmatter mantido. Peers sem alteração (8 routers e python-arch-advisor) → cobertos pela invariante 9.

## 7. Rollback

Conforme rollback_plan do frontmatter. Sensor T-19 independente.

## Parecer do Revisor Cético Pré-HITL (R-064)

- review_verdict: PASS_WITH_NITS | review_rounds: 2 | reviewer: "@plan-critic" | review_tier1: PASS
- Tier 1 PASS: nomenclatura/pasta/plan_type; frontmatter R-064 + 6 chaves v2; reviewer != author; allowed_files 22 existentes + 2 criações marcadas (# CRIAÇÃO) coerentes com rollback_plan; seções do template em ordem; RCA com Origem/Escape/Neutralização; sem placeholders, sem caminhos absolutos/local/** (C10, R-044).
- Rodada 1 (NEEDS_REVISION: 1 BLOCKER, 3 HIGH, 3 MEDIUM, 1 NIT): achados #1..#8 todos RESOLVIDOS na rodada 2, sem rebaixar severidade.
- Cobertura do pedido: Frente A (docs-engineer só forma D-06/T-05; plan-critic tipo/owner_sugerido D-02/T-04; roteamento NEEDS_REVISION D-01/D-03/D-09/T-06..T-08; teto 2x/3x do ciclo inteiro D-04; ESCALATED_HITL inalterado D-05); Frente B (checklist P1..P12 T-01/T-02, rubrica M1..M12 T-03); sensor Q3 via cadeia Python T-19; R-055 Q0..Q3; R-043/R-044.
- Achados remanescentes (não bloqueantes, 0 BLOCKER/0 HIGH):
  | # | Severidade | tipo | owner_sugerido | Evidência | Recomendação |
  | --- | --- | --- | --- | --- | --- |
  | 1 | MEDIUM | conteudo | @agent-auditor | §2.1: coluna M repete M4 (P2, P4); M3 sem P; P1→M2 e P3→M8 fracos; mapa não 1:1 | Alinhar P↔M; declarar M3 só-conteúdo. Não bloqueante |
  | 2 | LOW | forma | @docs-engineer | T-06..T-11 sem rótulo explícito `target_files:` (R-068/T2-MICRO-TASKS) | Acrescentar `target_files:` em cada T-NN ⊆ allowed_files |
  | 3 | LOW | conteudo | @agent-auditor | T-14 (5 min, 5 arquivos) no limite da janela 2–5 min; âncoras Mermaid 305–307 e 22 não verificadas (UNKNOWN) | Dividir T-14 ou aceitar; reverificar âncoras na execução |
- Estado: sem BLOCKER/HIGH → ESCALATED_HITL afastado; segue ao Gate HITL.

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
