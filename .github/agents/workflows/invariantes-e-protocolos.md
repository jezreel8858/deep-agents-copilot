> **Fonte de verdade operacional:** [`CLAUDE.md`](../../../CLAUDE.md) § R-050, R-041 e R-042.  
> **Índice completo:** [`.github/agents/workflows.md`](../workflows.md).

---

## 4. Integração com o Protocolo de Handoff (`workflow_tracking`)

Para garantir que a cadeia sequencial seja seguida à risca e nenhum agente desvie do fluxo, todo handoff entre agentes em um workflow ativo transporta o bloco `workflow_tracking` dentro do `handoff_payload`:

```yaml
handoff_payload:
  versao: "1.2"
  para: "test-engineer"
  motivo: "Hipótese de bug confirmada — criar teste de regressão que falhe"
  emissor:
    nome: "debugger (modo triage)"
    versao: "1.1.0"
    modelo_llm: "Claude Sonnet 5.5"
    timestamp: "2026-09-10T12:00:00Z"
  workflow_tracking:
    workflow_id: "WORKFLOW-BUG-FIX"
    etapa_atual: 2
    total_etapas: 5
    nome_etapa: "red_test_reproduction"
    proximos_agentes_permitidos:
      - "developer"
    politica_desvio: "strict"  # proíbe delegar fora da lista sem evento R-042
  contexto:
    solicitacao_original: "Botão de login quebra com erro 500 ao clicar"
    trabalho_realizado: "Isolado NullPointerException no AuthService linha 45"
    descobertas_chave:
      - "Token JWT nulo ao submeter formulário sem provedor federado"
    artefatos:
      - "src/app/core/services/auth.service.ts"
  proximos_passos_sugeridos:
    - "Escrever spec isolado simulando payload sem provider"
```

**Perfis na IDE:** o perfil de execução (FAST / STANDARD / STRICT) é calculado pela política compartilhada via `governance-receipt/assess_execution_profile` e aplicado conforme § 4.4. O despacho e o retorno seguem o [procedimento comum de handoff](../../skills/handoff-governance/SKILL.md#perfis-de-execução-na-ide), independentemente do especialista. O perfil não substitui recibo nem altera gates obrigatórios ou permissões.

### 4.1 Extensão v1.4 do `workflow_tracking` (emitida pelo `@agent-router`)

Extensão retrocompatível: nenhum campo vigente (`workflow_id`, `etapa_atual`, `total_etapas`, `nome_etapa`, `proximos_agentes_permitidos`, `politica_desvio`, `chaining`, `projeto_alvo`) é removido ou renomeado. Campos derivados (`etapa_atual`, `total_etapas`, `nome_etapa`) devem concordar com `ordem_execucao`/`etapas[]`; divergência → parar e acionar `@agent-router`.

```yaml
workflow_tracking:
  # campos vigentes inalterados (ver bloco acima)
  workflow_trace_id: "<wf-...>"
  emitido_por: "@agent-router"
  ordem_execucao: [1, 2, 3]      # sequência autoritativa; só o router altera
  etapas:
    - n: 1
      nome: "<nome>"
      agent: "@agente-1"
      gate: human_explicit | none
      status: pending | in_progress | done | failed | blocked | skipped_by_router
      motivo: "<obrigatório se skipped_by_router/blocked>"
      receipt_ref: "<receipt_id | null>"
  execution_profile:             # § 4.4 — calculado pela ferramenta, nunca estimado
    risk_evidence: { mutates: false, scope_verified: true, high_confidence: true, impacts: [] }
    perfil: FAST | STANDARD | STRICT
    risco: LOW | MODERATE | HIGH | CRITICAL | UNKNOWN
    status: CONFIRMED | PROVISIONAL
    profile_note: "Perfil: <perfil> | Risco: <risco> | Status: <status>"
    locked: false                # true após plano aprovado ou 1ª etapa mutativa
```

##### 4.2 receipt (copiado do retorno do agent)

Todo agent delegado DEVE encerrar sua entrega emitindo o bloco YAML `receipt` (incluindo `step_delta` quando `status == done`) conforme o schema canônico em [`.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml`](../../skills/agent-contracts/references/receipt-step-delta-schema.yaml), preenchendo o molde que o raiz inclui em **todo** despacho (`handoff-governance/references/perfis-execucao-ide.md`). O formato vive só no molde e no schema; a instrução sincronizada dos especialistas apenas manda preenchê-lo, e `@agent-router`, `agent-root` e prompts `router_bypass: utility` não a carregam.

- O `agent-root` copia o recibo para o `workflow_tracking` (`§ 4.1`) e espelha em `ctx_index` (`source:"wf:<trace>:state"`).
- Campos raiz obrigatórios: `receipt_id`, `n`, `agent` (slug concreto do catálogo — Invariante 7), `banner_ref`, `handoff_seq`, `artefato`, `plan_ref`, `gate_resolucao`, `verdict_from_agent`, `status` (`done | failed | blocked`) e `step_delta`.
- Antes de copiar, confira tipos e aninhamento do schema e correspondência de `n`, `agent` e `handoff_seq` com o despacho. Se o recibo estiver ausente ou inválido, registre a etapa como `failed` no tracking, com motivo e `receipt_ref: null`, e pare sem avançar. Informe o campo inválido ou a ausência; não converta `Completed` do host em `done`, não normalize o retorno e não fabrique recibo.
- **Status fechado:** `done` só com o artefato da etapa entregue (gravado, se a etapa escreve). Entrega parcial, artefato não gravado, confirmação pendente ou alvo sem a capacidade pedida → `blocked`, com motivo `artefato_nao_gravado` | `aguarda_confirmacao` | `alvo_divergente` logo após o `profile_note` em `step_delta.notes_for_next_step`, copiado para `etapas[].motivo`. Não existe "done parcial". O raiz valida todo recibo de etapa com `governance-receipt/validate_step_receipt` (Q&A consultivo: `validate_advisory_receipt`) e grava em `etapas[n]` o `tracking_status` e o `motivo` devolvidos; recibo fora do schema → `failed`.

##### 4.3 Invariantes do pipeline emitido

1. `done` somente com recibo completo e `step_delta` aderente ao `receipt-step-delta-schema.yaml`; `etapa_atual` avança 1 passo por vez, monotônico, seguindo `ordem_execucao`.
2. Dispensa de etapa somente pelo `@agent-router` (`skipped_by_router` + motivo); o raiz nunca dispensa, reordena ou funde etapas (`R-068`).
3. `gate: human_explicit | none` em toda etapa; só `ask_questions` com resposta explícita abre gate.
4. Espelho de estado: `ctx_index` `source:"wf:<trace>:state"`.
5. **Escopo e Teto (`step_delta`):** Agentes `Score 0` usam `mode: readonly_analysis` (`files_modified: []`, `files_created: []`); limite de **10 itens** inline por lista (excedente em `ctx_index` `wf:<trace>:delta:step-<n>` via `overflow_ref`); `within_allowed_files: false` ou `out_of_scope_files != []` bloqueia o pipeline por `plan_drift_detected` (`R-064`).
6. **Pipeline por molde:** todo workflow tem molde em `pipeline-templates.json` (nesta pasta); com `workflow` informado, `assess_execution_profile` devolve `pipeline` já filtrado pelo perfil (`min_profile`) e pelos impactos (`impacts`), com `gate: human_explicit` na 1ª etapa mutativa. O router copia `ordem_execucao` e `etapas` **sem editar** (só acrescenta `status`/`motivo`/`receipt_ref`); a única troca permitida é o agent de uma etapa por um slug da lista `alternativas` dessa etapa, conforme o tema do pedido. `Delegado` = 1ª etapa. O router nunca compõe, funde, difere ou acrescenta etapas: com `pipeline_error` (`workflow_sem_molde` | `moldes_indisponiveis`), reavalia com um workflow de `workflows_com_molde` ou para com `Perfil: indisponível`. Etapa com `condicao` que só se conhece na execução (ex.: Golden Master se a cobertura for insuficiente) é despachada; o delegado conclui `done` registrando que a condição não se aplica.
7. **Alvo antes da avaliação:** se o projeto/módulo-alvo for ambíguo (workspace multi-projeto, R-006), o router pergunta via `ask_questions` **antes** de `assess_execution_profile`, em todo caminho (inclusive feature aberta com `@arch-advisor` (modo `prompt_synthesis`) na etapa 1, que refina o pedido já no projeto escolhido; projeto-alvo nunca vai para "Lacunas para handoff") (a resposta define `scope_verified`) e só então avalia e emite o pipeline; a escolha de alvo é decisão de negócio, sem opção `(Recomendado)` (R-027); as opções são os projetos devolvidos por `governance-receipt/resolve_target_project` (sem `id`), com texto livre permitido; a pergunta pede só o projeto (sem caminho, componente, print ou nome de agent: localizar é papel da 1ª etapa); `projeto_alvo` (`root_path`, `adapter_ref` absoluto na governança, `null` sem adapter) é copiado da mesma ferramenta chamada com o `id` escolhido (nunca "a resolver"); confirmar que o alvo tem a capacidade pedida é papel da 1ª etapa (`alvo_divergente`, item 9); a 1ª etapa é sempre do delegado do banner (`Delegado` = `etapas[ordem_execucao[0]].agent`).
8. **Trace:** a 1ª avaliação omite `trace`; o MCP gera `wf-<AAAAMMDD-HHMMSS>-<hex6>` (relógio real + aleatório) e o devolve em `trace`, copiado sem edição para `workflow_trace_id`. O router nunca inventa trace; reavaliações reutilizam o devolvido.
9. **Bloqueio e deriva:** `blocked`/`failed` param o pipeline. Com `alvo_divergente`, o raiz devolve ao `@agent-router` (`motivo: "deriva_de_intencao"`, R-042) sem formular perguntas nem opções próprias; o router repete o item 7 e emite nova avaliação e novo trace. Demais bloqueios: o raiz relata o motivo e para.

**Continuidade Graph-First.** Inclua `next_dispatch.structural_context` no
despacho da etapa pendente. As dependências vêm do molde compilado. O
consumidor declara os IDs e o digest da entrega obrigatória no recibo, conforme
handoff-governance §4.1. O replanejamento revalida as dependências afetadas e
preserva o histórico das mutações já executadas. Os gates continuam a verificar
validade e autorização.

##### 4.4 Perfil de execução proporcional ao risco

No Governance Receipt, opt-in explícito do mantenedor ou da configuração do host, verificado com os campos do schema, permitem ao router criar um trace com `lifecycle_version: 1` e `prepare_first: true`. O trace conserva a versão; legado omite ambos. Um workflow FAST com evidência de mutação devolve `profile_recheck_required` mesmo se a primeira etapa for read-only. O router reconfirma no trace e revisão atuais antes de qualquer reserva. Uma tentativa ativa exige reconciliação antes de reavaliar fatos novos. O envelope de handoff v1 conserva trace, revisão de pipeline/estado e, quando preparada, identidade da tentativa e molde. Root aplica gates existentes e despacha uma tentativa entregue na resposta original de avaliação, preparação ou conclusão. A conclusão v1 pode preparar a etapa seguinte no mesmo CAS. Replay e consulta de uma tentativa ativa devolvem estado diagnóstico, sem permitir nova delegação. Plan drift registra a tentativa e exige replanejamento na revisão corrente. Para resultado incerto, suspenda; só use `confirmed_not_run` com confirmação externa registrada. Preparação técnica usa a tentativa e seus manifests; o recibo continua obrigatório.

Fonte única da política: `tools/headless-governance-runner/src/governance_runner/execution_profile.py`, executada pela ferramenta MCP local `governance-receipt/assess_execution_profile` (registro por `workflow_trace_id`). Perfil ≠ Fast-Path ≠ rota ≠ tier de plano ≠ modelo ≠ autorização.

1. **Avaliação (router):** após escolher workflow e antes de emitir o pipeline, o `@agent-router` chama a ferramenta uma vez, sem `trace` (§ 4.3 item 8) e com `workflow` (§ 4.3 item 6), com `risk_evidence` derivada do pedido, do workflow e da resposta de alvo, se houve (zero discovery). Os quatro campos centrais são **sempre** enviados na triagem: `mutates` pelo tipo de workflow (`false` em consultivo/Q&A); `scope_verified: true` quando o pedido nomeia alvo concreto (arquivo, símbolo, tela) em um módulo — sem ler o arquivo —, senão `false`; `high_confidence: true` só quando o banner declara `Confiança: alta` (média/baixa → `false`); `impacts` com os códigos acionados pelo pedido (autenticação/autorização/credenciais → `SECURITY`; dados pessoais → `SENSITIVE_DATA`; DDL/migração de schema → `SCHEMA_MIGRATION`; API/contrato público → `PUBLIC_CONTRACT_BREAK`; transação/concorrência → `TRANSACTIONS_OR_CONCURRENCY`; regra crítica de negócio → `CRITICAL_BUSINESS_RULE`; produção/deploy → `PRODUCTION_OPERATIONS`; artefatos de governança → `GOVERNANCE_CONTROLS`; troca de framework → `MAJOR_MIGRATION`; refatoração multi-módulo → `HIGH_BLAST_RADIUS`; exclusão/drop → `DESTRUCTIVE_OPERATION`; incidente crítico → `CRITICAL_INCIDENT`), `[]` quando avaliado sem gatilho. Os demais campos são omitidos até verificação. O retorno separa `missing_evidence` (campo central ausente) de `unverified_evidence` (`scope_verified`/`high_confidence` enviados `false`); qualquer um não vazio torna o status `PROVISIONAL` (com impacto, o nível declarado é mantido e vira piso após o lock) e mantém `STRICT`; nunca reenvie fatos alterados para reduzir o perfil. `light_eligible`/`docs_exemption_verified` só após verificação por etapa. O resultado é copiado sem edição para `execution_profile` (§ 4.1) e para o banner (`Perfil`, `Risco`). Sem a ferramenta: `STRICT`/`UNKNOWN`/`PROVISIONAL` e banner `Perfil: indisponível`.
2. **Efeito no pipeline (aplicado pelo molde no MCP, § 4.3 item 6):** a etapa com `min_profile` só entra a partir desse perfil e a etapa com `impacts` só entra com um dos impactos declarados; o router não acrescenta nem dispensa etapas por perfil.
   - **FAST** (`LOW` + `CONFIRMED`): só as etapas sem `min_profile`; tier light/docs de R-064 somente com `light_eligible`/`docs_exemption_verified` verificados.
   - **STANDARD**: acrescenta as etapas `min_profile: STANDARD`.
   - **STRICT** (`HIGH`/`CRITICAL`/`UNKNOWN` ou `PROVISIONAL`): acrescenta as revisões `min_profile: STRICT` (`@code-review` e `@security-reviewer` distintas, R-065), sem tier light/docs. Em qualquer perfil, `SECURITY`/`SENSITIVE_DATA` incluem o checkpoint `@security-reviewer` antes do diff (R-048.1), `SCHEMA_MIGRATION`/`DATA_INTEGRITY` incluem `@developer` (modo `database`) com rollback, e plano R-064 com `@plan-critic` e gate `human_explicit` precedem a 1ª etapa mutativa.
   - Nenhum perfil dispensa gate `human_explicit`, plano exigido por R-064, testes ou quality gate do workflow; dispensa por perfil usa `skipped_by_router` com `motivo: "perfil_fast"`.
3. **Verificação (raiz, condicional):** só quando o tracking declara `FAST` e `risk_evidence.mutates: true` (único caso em que o perfil reduz controles de etapa mutativa), o raiz chama a mesma ferramenta com `trace` e `risk_evidence` emitidos antes do 1º despacho; perfil, risco ou status divergentes → retorno ao router (`motivo: "perfil_inconsistente"`), sem despacho. Nos demais casos não reconfere: `STANDARD`/`STRICT` não reduzem controles e, em Q&A consultivo, `validate_advisory_receipt` já confronta o recibo com o perfil registrado pelo router. A reconferência só detecta chamada ausente ou cópia divergente, não fatos declarados incorretos.
4. **Despacho e recibo:** o raiz inclui `profile_note` no `task`; o delegado inicia `notes_for_next_step` com ele, sem recalcular, e aplica a profundidade do perfil. Se verificar fatos de risco diferentes dos despachados, acrescenta na linha seguinte `Evidência verificada: <JSON de risk_evidence>`. Em Q&A consultivo, `validate_advisory_receipt` exige a nota registrada para o trace (`profile_not_assessed` / `receipt_profile_mismatch`). Reenvio: no máximo **1**, só quando o texto enviado não era o retorno integral (truncado/reformatado), sempre com o retorno original sem edição; 2ª rejeição → etapa `blocked`. Corrigir, completar ou normalizar o recibo é proibido.
5. **Reavaliação (raiz):** com `Evidência verificada` no recibo válido, o raiz reavalia com `locked: true` se já houve plano aprovado ou etapa mutativa. `change: raised` → pausa efeitos e retorna ao router (`motivo: "perfil_reavaliado"`); `lowered` (só antes do lock) → retorna ao router para reemitir as etapas pendentes; `replan_required` → reavalie etapas pendentes mesmo com perfil `unchanged`. Após o lock o perfil nunca desce. O enriquecimento dentro do escopo conserva o trace; expansão de escopo exige replanejamento e nova aprovação.

---

## 5. Regras de Não-Desvio (Invariantes de Execução)

1. **Invariante de Fast-Path**: Se a mensagem de entrada descreve um bug, erro, crash ou falha visual de layout, o `@agent-router` NUNCA deve invocar `@arch-advisor` (modo `prompt_synthesis`). O ingresso no `WORKFLOW-BUG-FIX` via `@debugger` (modo `triage`) é mandatório.
2. **Invariante de Teste Prévio (TDD)**: No `WORKFLOW-BUG-FIX`, é terminantemente proibido invocar o especialista de correção (`developer`) sem antes ter o teste automatizado que reproduza a falha (Estado 2 obrigatório antes do Estado 3).
3. **Invariante de Grafo em Refatoração**: No `WORKFLOW-REFACTORING`, o `@arch-advisor` (modo `refactoring_planning`) NUNCA deve realizar varredura manual de pastas; deve invocar compulsoriamente o `@codegraph-engine` para cálculo do blast radius (R-045).
4. **Invariante Anti Beco Sem Saída (R-047)**: Ao concluir seu estado, o agente ativo DEVE despachar via `run_subagent` para a próxima etapa do workflow OU invocar `ask_questions` caso dependa de decisão humana.
5. **Invariante de Deriva e Reset de Workflow (R-042 / R-052)**: Caso o usuário mude o escopo no meio do workflow (ex.: durante um bugfix, peça uma nova funcionalidade), ou **ao concluir qualquer workflow com sucesso**, o agente ativo encerra seu ciclo e DEVE acionar retorno imediato ao `@agent-router` com `motivo: "deriva_de_intencao"` ou `"conclusao_de_workflow_anterior"`. É expressamente proibido ao último agente ativo reter a sessão para a próxima solicitação (Anti Sticky-Agent).
6. **Invariante de Separação Declarador/Executor em Circuit Breaker**: Nenhum agente estritamente read-only/advisory (`@code-review`, `@arch-advisor` (modo `refactoring_planning`), `@agent-auditor`, etc. — mesma classe validada em `test_readonly_advisory_agents_do_not_contain_mutation_tools`) pode executar a mutação de reversão (`git checkout`/`git restore`) de um Circuit Breaker. Esse agente apenas DETECTA e DECLARA o veredito; a execução física é sempre delegada, via `run_subagent`, ao especialista com ferramentas de edição/terminal que originou o diff (`developer`/`test-engineer` em Workflow 1; domain router/specialist por nó do DAG em Workflow 2). Violação desta invariante é tratada com a mesma severidade de uma violação de contrato de agent (ver § 8.1, item 2).
7. **Invariante de Resolução de Papel Genérico**: Nenhum agente invoca `run_subagent` com um nome `specialist-<papel>` literal — o orquestrador resolve cada despacho tático pelo `id` e pela capacidade do catálogo, com o contexto técnico do módulo (§ 1.3).
8. **Invariante de Colaboração Dual-Stack em Migração (WORKFLOW-FRAMEWORK-MIGRATION)**: Em toda migração **cross-stack**, o blueprint de `@arch-advisor` (modo `solution`) e o pipeline identificam os contextos técnicos de origem e destino em todas as etapas de 1 a 6. O `@arch-advisor` com contexto de origem sustenta a paridade com a extração de `@docs-engineer` (modo `business_rules:extract`) e evidências até o sign-off da auditoria reversa de órfãos. O destino informa o contexto de execução e os critérios da stack moderna. Omitir o contexto de origem bloqueia o fluxo como pular um estado (ver § 3.7, Invariante de Colaboração Dual-Stack).
9. **Invariante de Exclusividade do Motor de Grafo em Migração (R-045)**: `@codegraph-engine` é co-agente OBRIGATÓRIO (nunca sub-rotina meramente permitida) nas Etapas 1, 3, 4, 5 e 6 do `WORKFLOW-FRAMEWORK-MIGRATION`. `@arch-advisor` (modo `solution`) e os agentes de entrega NUNCA mapeiam blast radius, dependências, ciclos ou auditoria reversa de símbolos manualmente durante uma migração — toda essa análise estrutural é delegada via `run_subagent` ao `@codegraph-engine`, com o mesmo rigor já aplicado em `WORKFLOW-REFACTORING` (Invariante 3). O `sign_off_codegraph_engine` (zero ciclos/dead-code novos e zero órfãos detectados) é pré-requisito do veredito final na Etapa 6, junto ao `sign_off_paridade_origem` de `@arch-advisor` com contexto de origem.
10. **Invariante de Fallback Proibido do Motor de Grafo (Falha de Tool Call)**: Se a chamada de tool do `@codegraph-engine` (ex.: `module_map`, `query`, `impact_analysis`) **falhar ou retornar erro/timeout**, é terminantemente proibido a qualquer agente (incluindo `@arch-advisor` (modo `solution`) e domain routers) recorrer a varredura manual substituta (`list_dir`, `grep`/`grep_search` em massa no repositório inteiro, leitura sequencial de dezenas de arquivos) como compensação silenciosa. A única ação permitida é: **(a)** retry da mesma consulta ao `@codegraph-engine` (build incremental se o índice estiver desatualizado) ou **(b)** declarar explicitamente ao usuário via relatório de 3 linhas (Causa/Local/Ação sugerida) que a análise estrutural determinística falhou e aguardar decisão (`ask_questions`) antes de prosseguir com qualquer heurística manual. Tratar a falha do tool como "gap silencioso" e prosseguir com grep manual é a mesma classe de violação de R-045 (ver `regr-023` e `regr-028`).
11. **Invariante de Checkpoint Humano Não-Satisfeito por Continuação Genérica**: Em qualquer Etapa marcada como *Checkpoint Humano Obrigatório* (ex.: Estado 2b de `WORKFLOW-FRAMEWORK-MIGRATION`, Estado 3b de `WORKFLOW-FEATURE-DEVELOPMENT`, Estado 2b de `WORKFLOW-GOVERNANCE-MAINTENANCE`), se o Dashboard/relatório apresentado contiver **qualquer item marcado `⚠️`, `[⏳ PENDENTE]` ou `[⚠️ DIVERGENTE]`** exigindo decisão de negócio ou arquitetura, uma resposta genérica do usuário ("prossiga", "continue", clique em sugestão automática de continuação) **NUNCA** é interpretada como aprovação explícita das decisões pendentes específicas. O agente ativo DEVE, antes de avançar para a próxima etapa mutativa: **(a)** re-listar objetivamente cada item pendente com opções concretas (ex.: manter `[PENDENTE]` para implementação nesta fase vs. reclassificar `[DESACOPLADO]` com justificativa) via `ask_questions`; **(b)** só então prosseguir com a decisão explicitamente escolhida. É proibido o agente decidir unilateralmente a reclassificação de itens `⚠️`/`[⏳ PENDENTE]` da Matriz De-Para com base apenas em um "prossiga" genérico.
12. **Invariante de Re-Banner em Transição de Fase (Extensão de R-048)**: Toda transição de um agente estritamente Advisory/Analítico (ex.: `@arch-advisor` (modo `solution`) na Etapa 1/2) para um agente ou papel que passa a **mutar arquivos** (codemod, implementação, criação de entidade/repositório) DEVE emitir um novo banner `Agente Ativo: <developer ou test-engineer>` **antes** da primeira tool call mutativa daquela etapa — mesmo dentro do mesmo workflow e da mesma sessão. É proibido a mesma resposta encadear dezenas de tool calls de implementação sob a identidade do agente analítico anterior sem declarar explicitamente o handoff de execução (mesma classe de violação de `regr-024`).
13. **Invariante de Exaustão de Símbolos e Tríplice Redundância Pós-Migração (WORKFLOW-FRAMEWORK-MIGRATION)**: É terminantemente proibido:
    **(a) Avançar para codemod sem Symbol Exhaustion de 100%**: A Matriz De-Para (Etapa 2) deve ter correspondência auditada mecanicamente via `@codegraph-engine` para 100% dos métodos públicos/privados, queries e nós condicionais do legado. Proibido inventário parcial por mera amostragem de happy path.
    **(b) Aceitar código com omissão silenciosa de AST**: A Etapa 3 exige o Anti-Omission AST Validator no sandbox para comprovar que branches de exceção e tabelas de persistência secundária foram portadas.
    **(c) Considerar migração concluída sem a Etapa 6**: Nenhuma migração pode ser dada como concluída ou aprovada para cutover sem passar pela Tríplice Camada de Redundância no Estado 6 (Reverse Orphan Audit, Mutation Parity Resilience e Differential Shadow Replay), com emissão formal do Certificado de Paridade Total em `docs/migrations/certificado-paridade-<alvo>.md`.
14. **Invariante de RCA Estruturado, Dupla Evidência e Mini Mutation em Bugfix (WORKFLOW-BUG-FIX)**: É terminantemente proibido:
    **(a) Formular hipótese causal sem evidência suficiente**: Toda RCA exige formalização (5 Whys / Fishbone) e correlação obrigatória do **mínimo de fontes independentes de evidência técnica observável definido no Gate de RCA do Estado 1** (*evidence before hypothesis* — ex.: stack trace + log em runtime; ou payload de rede HTTP + teste isolado reprodutível; ou métrica de observabilidade APM + call graph determinístico).
    **(b) Omitir a classificação de falha**: Toda ocorrência deve ser classificada explicitamente como `flaky` (instabilidade intermitente/race condition) vs `regressao_real`.
    **(c) Aplicar fix sem declarar blast radius e rollback**: O Estado 3 exige compulsoriamente a declaração prévia de `blast_radius_estimado` e `rollback_plan` no `workflow_state` antes de emitir qualquer diff cirúrgico.
    **(d) Aceitar falso-verde no teste de regressão**: O Estado 4 exige mini mutation-check proporcional ao risco (1 a 3 mutantes sintéticos injetados) para comprovar que o Red Test elimina os mutantes. Para defeitos críticos, o Estado 5 exige observação pós-fix/canary com critérios de telemetria definidos.
15. **Invariante de Contract Testing, Redundância Proporcional e Rollback com Blast Radius Revertido em Refatoração (WORKFLOW-REFACTORING)**: É terminantemente proibido:
    **(a) Refatorar contratos compartilhados sem Contract Testing**: Alterações em APIs públicas ou limites de bounded context exigem compulsoriamente testes de contrato no Estado 2a (Pact-style consumer-driven ou OpenAPI / JSON Schema Diff).
    **(b) Dispensar redundância em blast radius médio/alto**: Se o blast radius for moderado ou alto, o Estado 5 exige compulsoriamente a camada de redundância proporcional (auditoria reversa de símbolos via `@codegraph-engine`, mini mutation gate e differential replay leve em rotinas determinísticas).
    **(c) Reversão sem métrica de restauração**: Em caso de ativação do Circuit Breaker / Rollback (Estado 5b), é mandatório calcular e registrar formalmente o `blast_radius_revertido` no `workflow_state` e no handoff de escalonamento.

---

16. **Invariante de Proibição Estrita de Terceirização ao Usuário em Etapas Analíticas e Diagnósticas (R-057 / Smell 2.25)**: É expressamente vedado a qualquer agente participante de etapas analíticas, diagnósticas, de auditoria ou triagem (ex.: Etapa 1 de `WORKFLOW-BUG-FIX` com `@debugger` (modo `triage`), Etapa 1 de `WORKFLOW-GOVERNANCE-MAINTENANCE` com `@agent-auditor`, Etapa 1 de `WORKFLOW-TECHNICAL-ANALYSIS`, etc.), ao constatar falta de ferramentas de escrita ou identificar a necessidade de alterações de código ou governança, encerrar seu turno emitindo instruções para que o usuário execute edições manuais. O agente analítico DEVE compulsoriamente avançar para o checkpoint de aprovação ou transferir deterministamente o controle para o agente executor competente (ex.: `@governance-maintainer`, `@developer`).

17. **Invariante de Visibilidade Progressiva, Red-Teaming de Solution Space e Painel de Evidências em Síntese de Prompt (WORKFLOW-PROMPT-SYNTHESIS)**: É terminantemente proibido:
    **(a) Execução Blackbox**: Emitir o prompt final diretamente ou apenas a listagem de checkboxes [✅] sem apresentar o Painel de Evidências por Etapa com o detalhamento de cada uma das 5 etapas (Elicitação no Problem Space, Grounding de Arquivos Reais, Mapeamento de Não-Escopo, Síntese de Caching e Quality Gate).
    **(b) Alucinação de caminhos**: Listar arquivos em referências grounded sem verificação determinística de existência real no workspace via `@codegraph-engine` ou inspeção de contexto.
    **(c) Invasão de Solution Space (Red-Teaming Ativo Compulsório)**: Emitir prompt que viole qualquer um dos 4 critérios excludentes do checklist de corte de Solution Space: (1) classes ou métodos internos não solicitados; (2) bibliotecas, frameworks ou algoritmos não pedidos expressamente; (3) arquitetura interna ou design patterns prescritos no lugar de preservar a autonomia do especialista executor; (4) tecnologias não mencionadas na demanda original. Qualquer violação constitui bloqueio impeditivo no Estado 5, exigindo re-síntese cirúrgica no Estado 4.
    **(d) Desvirtuamento de Consumo (Não-Entrega Direta ao Usuário)**: Apresentar o prompt sintetizado como se fosse o código implementado ou a solução final de negócio para o usuário. O prompt gerado possui a finalidade declarada e restrita de consumo exclusivo downstream por outros agents e workflows canônicos na inicialização de uma nova sessão limpa.

---

18. **Invariante de Invocação Compulsória do Motor de Grafo em Síntese de Prompt (WORKFLOW-PROMPT-SYNTHESIS / R-045)**: É terminantemente proibido:
    **(a) Bypass de subagente com scripts manuais no sandbox**: Na Etapa 2 (Context Grounding & AST Mining), o `@codegraph-engine` é o agente executor OBRIGATÓRIO e DEVE ser acionado via `run_subagent(agentName: 'codegraph-engine', ...)`. É expressamente vedado ao prompt `/craft-prompt` ou ao `@arch-advisor` (modo `prompt_synthesis`) executar scripts manuais de varredura no sandbox (`ctx_execute` com `fs.readdirSync`/`fs.readFileSync` ou `walk(dir)`) para contornar a chamada do subagente (violação direta de R-045 / RNF-004 e Smell 2.26).
    **(b) MCP Tool Chaining no chat**: Encadear dezenas de chamadas unitárias sequenciais de `ctx_execute` no chat para explorar diretórios; toda análise estrutural e descoberta de dependências pertence com exclusividade ao motor determinístico de grafo.
    **(c) Falsa declaração de execução de subagente**: Declarar `• [✅] Etapa 2: Context Grounding & AST Mining → @codegraph-engine` no chat sem que o subagente tenha sido de fato invocado e executado via `run_subagent`.

---

19. **Invariante de Interrupção Compulsória por Ambiguidade, Elicitação Aprofundada e Proibição de Alucinação de Requisitos (WORKFLOW-PROMPT-SYNTHESIS / R-027)**: É terminantemente proibido:
    **(a) Inferência e Alucinação de Regras de Negócio**: Em solicitações que envolvam novas funcionalidades, telas ou regras de negócio abertas, o agente participante não pode deduzir, supor ou alucinar fluxos funcionais, critérios de aceitação, regras de aprovação ou entidades sem validação explícita do usuário.
    **(b) Bypass do Checkpoint Humano em Ambiguidade & Elicitação em 5 a 10 Rodadas**: A interação com o usuário na Etapa 1 via `ask_questions` é OBRIGATÓRIA e BLOQUEANTE quando a demanda possuir ambiguidade de domínio ou múltiplos caminhos de negócio viáveis (R-027). A palavra "Opcional" é expressamente proibida para este checkpoint. Em demandas funcionais do `WORKFLOW-PROMPT-SYNTHESIS`, a elicitação deve conduzir um processo iterativo aprofundado de no mínimo 5 e no máximo 10 rodadas estruturadas de `ask_questions` (sem checklist fixo, adaptativo ao domínio do usuário). Cláusula de Teto: caso o diálogo atinja a 10ª rodada e ainda restem indefinições residuais, o agente DEVE compulsoriamente interromper as perguntas, declarar as lacunas em aberto formalmente na seção `## Restrições e Não-Escopo` do prompt e prosseguir para a Etapa 2, impedindo loops infinitos.
    **(c) Invasão de Papel**: A elicitação, desambiguação e estruturação de requisitos de negócio e critérios de aceitação em demandas funcionais cabe com exclusividade ao `@arch-advisor` (modo `requirements`), cabendo ao `@arch-advisor` (modo `prompt_synthesis`) atuar na Etapa 1 apenas para tarefas estritamente técnicas ou após a elicitação de negócio, conduzindo as Etapas 3 a 5 (mapeamento de não-escopo, Prompt Caching, injeção de governança e emissão do bloco `.md`).

---

20. **Invariante de Blueprint Técnico e Decomposição Obrigatórios em Features Complexas (WORKFLOW-FEATURE-DEVELOPMENT / R-058 / Smell 2.27)**: É terminantemente proibido:
    **(a) Bypass Prematuro para Implementadores de Código**: Despachar solicitações de novas funcionalidades que envolvam novo schema de persistência (mesmo Firestore/BaaS), máquina de estados finita com 3+ transições, concorrência/transações atômicas ou integração de infraestrutura (plugins nativos, push notifications) diretamente para domain routers (`@agent-router`, `@agent-router`, `@agent-router`, etc.) ou executores de código sem a passagem compulsória pelo Estado 3 (`@arch-advisor` (modo `solution`)) para elaboração de Technical Blueprint e aprovação no Checkpoint 3b (`ask_questions`).
    **(b) Despejo de Lacunas Arquiteturais (Anti-Gap Dumping)**: O `@agent-router` identificar lacunas arquiteturais conceituais (ex.: matriz de papéis/permissões, formato de payload/coleções de banco, escopo de tokens de push notification) e despejá-las no bloco de "Lacunas para handoff" para que o especialista de implementação resolva no improviso durante a codificação.
    **(c) Omissão do `@arch-advisor` (modo `feature_planning`) em Demandas Multi-Task**: Omitir a decomposição formal de subtasks atômicas `[S]` e `[P]` quando a feature contiver 3 ou mais frentes de trabalho ou tarefas interdependentes, deixando a ordem de implementação a critério arbitrário do executor tático.


## 6. Padrão de Visibilidade no Chat (Roadmap Visual de Execução — Anti-Cegueira)

Para que o usuário nunca fique no escuro quanto ao fluxo em andamento, o `@agent-router` (ao despachar o workflow) e cada agente participante (ao reportar sua etapa) **DEVEM obrigatoriamente** renderizar o bloco visual `### 🗺️ Pipeline de Execução do Workflow` no início de sua mensagem.

### 6.1 Marcadores de Status Padronizados
- `[✅]` **Concluído**: Etapa finalizada com sucesso, evidência registrada e recibo (§ 4.2).
- `[▶]` **Em Andamento (Atual)**: Etapa sob execução do agente ativo no turno.
- `[⏳]` **Pendente**: Etapa futura a ser executada na sequência.
- `[⏭]` **Dispensada pelo router**: etapa com status `skipped_by_router` e `motivo`; nunca marcada pelo raiz.

---

### 6.2 Templates Visuais por Workflow

<!-- workflow-sync:begin pipeline-bug-fix -->
#### WORKFLOW 1: `WORKFLOW-BUG-FIX` (5 etapas)
```markdown
### 🗺️ Pipeline de Execução: WORKFLOW-BUG-FIX (5 etapas)
- [▶] **Etapa 1: Triagem & RCA Estruturado (2 Fontes)** → `@debugger` *(Em Andamento: 5 Whys/Fishbone, evidência de 2 fontes independentes e classificação flaky vs regressão real)*
- [⏳] **Etapa 2: Red Test de Caracterização & Baseline** → `test-engineer` *(Pendente: teste automatizado que falha comprovando o bug)*
- [⏳] **Etapa 3: Correção Cirúrgica Mínima** → `developer` *(Pendente: blast radius estimado & rollback plan declarados, diff cirúrgico R-002/R-046)*
- [⏳] **Etapa 4: Validação Green Test & Mini Mutation-Check** → `test-engineer` *(Pendente: 100% testes passando, linter limpo e mini mutation anti falso-verde)*
- [⏳] **Etapa 5: Quality Gate, Observação Pós-Fix / Canary & Quality Review Loop (§ 1.5)** → `@code-review` / `@pr-gatekeeper` *(Pendente: revisão final, autorreflexão R-033, loop de qualidade até 3x se achados não-bloqueantes e canary para bugs críticos)*
```
<!-- workflow-sync:end pipeline-bug-fix -->

<!-- workflow-sync:begin pipeline-refactoring -->
#### WORKFLOW 2: `WORKFLOW-REFACTORING` (5 etapas)
```markdown
### 🗺️ Pipeline de Execução: WORKFLOW-REFACTORING (5 etapas)
- [▶] **Etapa 1: Mapeamento de Regras Vigentes** → `@docs-engineer` (modo `business_rules:extract`) *(Em Andamento: extração de ground truth em .md)*
- [⏳] **Etapa 2: Blast Radius & Contract Testing** → `@codegraph-engine` + `@arch-advisor` (modo `solution`) *(Pendente: grafo determinístico via @optave/codegraph e Contract Testing Pact-style)*
- [⏳] **Etapa 3: Plano Macro Mikado & Safety Net** → `@arch-advisor` + `@arch-advisor` (modo `test_strategy`) *(Pendente: árvore Mikado, threshold de caracterização e rollback planejado)*
- [⏳] **Etapa 4: Execução Incremental em Lote** → `@developer` *(Pendente: micro-lotes com Gate Out por nó R-046)*
- [⏳] **Etapa 5: Validação de Regras, Redundância Proporcional & Quality Review Loop (§ 1.5)** → `@code-review` (modo `business_rules:validate`) + `@code-review` (modo `geral`) *(Pendente: ground truth 100% + auditoria reversa de símbolos + mini mutation gate + loop de qualidade até 3x + blast radius revertido se falha)*
```
<!-- workflow-sync:end pipeline-refactoring -->

```markdown
```

<!-- workflow-sync:begin pipeline-technical-analysis -->
#### WORKFLOW 3: `WORKFLOW-TECHNICAL-ANALYSIS` (3 etapas)
```markdown
### 🗺️ Pipeline de Execução: WORKFLOW-TECHNICAL-ANALYSIS (3 etapas)
- [▶] **Etapa 1: Despacho para Especialista Analítico** → `@<especialista>` *(Em Andamento: direcionamento direto)*
- [⏳] **Etapa 2: Coleta Determinística Read-Only** → `@<especialista>` *(Pendente: modo Advisory sem mutação de código)*
- [⏳] **Etapa 3: Síntese Técnica & Próximo Passo** → `@<especialista>` *(Pendente: relatório estruturado e handoff R-047)*
```
<!-- workflow-sync:end pipeline-technical-analysis -->

```markdown
```

<!-- workflow-sync:begin pipeline-feature-development -->
#### WORKFLOW 4: `WORKFLOW-FEATURE-DEVELOPMENT` (6 etapas)
```markdown
### 🗺️ Pipeline de Execução: WORKFLOW-FEATURE-DEVELOPMENT (6 etapas)
- [▶] **Etapa 1: Prompt Structuring** → `@arch-advisor` *(Em Andamento: refinamento Markdown Tarefa/Contexto/Restrições/Formato)*
- [⏳] **Etapa 2: Elicitação de Requisitos** → `@arch-advisor` (modo `requirements`) / `@arch-advisor` *(Pendente: critérios de aceitação BDD/EARS)*
- [⏳] **Etapa 3: Technical Blueprint & Contratos** → `@arch-advisor` *(Pendente: OpenAPI, modelo de dados e divisão por stack)*
- [⏳] **Etapa 4: Estratégia de Testes (TDD)** → `@arch-advisor` *(Pendente: matriz de riscos e casos de borda)*
- [⏳] **Etapa 5: Implementação Domain TDD & Paridade UI** → `Domain Routers & Specialists` *(Pendente: Red-Green-Refactor + Handoff UI 5a->5b)*
- [⏳] **Etapa 6: Duplo Quality Gate, Quality Review Loop (§ 1.5) & PR Preparation** → `Gate 1 (Lógica/Sec) + Gate 2 (UI Parity) → @pr-gatekeeper` *(Pendente: validação dupla, loop de qualidade até 3x se achados não-bloqueantes e PR)*
```
<!-- workflow-sync:end pipeline-feature-development -->

```markdown
```

<!-- workflow-sync:begin pipeline-governance-maintenance -->
#### WORKFLOW 5: `WORKFLOW-GOVERNANCE-MAINTENANCE` (5 etapas)
```markdown
### 🗺️ Pipeline de Execução: WORKFLOW-GOVERNANCE-MAINTENANCE (5 etapas)
- [▶] **Etapa 1: Diagnóstico Read-Only ou Pesquisa Prévia (+ RCA Upstream Q0 se corretivo)** → `@agent-auditor` (incl. modo `repo_hygiene`) / `@docs-engineer` / `@deep-search` *(Em Andamento: auditoria estrutural, documental e pesquisa prévia)*
- [⏳] **Etapa 2: Materialização Física do Plano R-064 & Revisão Cética Pré-HITL (§ 10.7)** → `@docs-engineer` (`status: DRAFT` em `docs/plans/governance/`) + `@plan-critic` (`Two-Tier Hybrid Gate`) *(Pendente: persistência do plano e revisão cética pré-HITL)*
- [⏳] **Etapa 3: Checkpoint Humano R-064** → `ask_questions` *(Pendente: aprovação humana explícita sobre `plan_ref`)*
- [⏳] **Etapa 4: Execução Governada em Lote** → `@governance-maintainer` (incl. modo `create`) / `@docs-engineer` *(Pendente: sincronização atômica SSOT R-015/R-046 e documentação técnica com `status: APPROVED`)*
- [⏳] **Etapa 5: Quality Gate de Governança & Quality Review Loop (§ 1.5)** → `pytest (Tier 1)` / `@agent-auditor` *(Pendente: validação determinística de smells, routing, isolamento e loop de qualidade até 3x)*
```
<!-- workflow-sync:end pipeline-governance-maintenance -->

```markdown
```

<!-- workflow-sync:begin pipeline-dependency-vulnerability-remediation -->
#### WORKFLOW 6: `WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION` (5 etapas)
```markdown
### 🗺️ Pipeline de Execução: WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION (5 etapas)
- [▶] **Etapa 1: Triagem de Vulnerabilidade & Advisory** → `@security-reviewer` *(Em Andamento: análise de CVE, CVSS e changelog)*
- [⏳] **Etapa 2: Mapeamento de Blast Radius da Dependência** → `@codegraph-engine` *(Pendente: mapa de impacto e consumidores R-045)*
- [⏳] **Etapa 3: Bump de Manifesto & Sincronização de Lockfile** → `specialist-developer` *(Pendente: atualização de dependências e lockfile)*
- [⏳] **Etapa 4: Adaptação de Breaking Changes & Compilação** → `developer` / `test-engineer` *(Pendente: compatibilização de APIs e compilação limpa)*
- [⏳] **Etapa 5: Verificação de Regressão, SCA & Quality Review Loop (§ 1.5)** → `test-engineer` + `@code-review` + `@security-reviewer` *(Pendente: 100% testes verdes, scan SCA limpo e loop de qualidade até 3x)*
```
<!-- workflow-sync:end pipeline-dependency-vulnerability-remediation -->

```markdown
```

<a id="workflow-7-workflow-framework-migration-6-estados--7-etapas-no-grafo-com-gate-r-064--cross-stack-exige-router-origem--destino--grafo"></a>

<!-- workflow-sync:begin pipeline-framework-migration -->
#### WORKFLOW 7: `WORKFLOW-FRAMEWORK-MIGRATION` (6 estados no headless / 7 passos no Copilot com Gate R-064 — Cross-Stack exige contextos de origem e destino + Grafo)
```markdown
### 🗺️ Pipeline de Execução: WORKFLOW-FRAMEWORK-MIGRATION (6 etapas)
- [▶] **Etapa 1 (Estado 0/1/1b): Pre-Flight Assessment, 5D & Symbol Exhaustion** → `@arch-advisor` + `@codegraph-engine` (obrigatório) + `@arch-advisor com contexto de origem` + `@docs-engineer` (modo `business_rules:extract`) *(Em Andamento: inventário de símbolos cobertos pelo índice + blast radius/ciclos do legado + extração 5D)*
- [⏳] **Etapa 2 (Estado 2/2b): Migration Phasing & Blueprint com Matriz De-Para** → `@arch-advisor` + `@arch-advisor com contexto de origem` + `@arch-advisor com contexto de destino` + `@docs-engineer` + `@plan-critic` (§ 10.7) *(Pendente: mapeamento de 100% dos símbolos na matriz + fases B1..BN + revisão pré-HITL + checkpoint humano)*
- [⏳] **Etapa 2b / Etapa 3 (Gate 2 R-064): Plano de Implementação Técnica** → `arch-advisor` + `@docs-engineer` + `@plan-critic` (§ 10.7) + `ask_questions` *(Pendente: plano R-064 em `docs/plans/implementation/` aprovado antes do codemod)*
- [⏳] **Etapa 3 / Etapa 4 (Estado 3): Codemod & Transformação em Lote com Anti-Omission** → `@developer` (executor) + `@arch-advisor com contexto de origem` (oráculo consultivo contínuo) + `@codegraph-engine` (obrigatório, blast radius por lote) *(Pendente: codemods no sandbox R-046 + validação anti-omissão AST)*
- [⏳] **Etapa 4: Refinamento & Paridade Funcional (Dual-Verification Expandido)** → `@arch-advisor com contexto de destino` + `@arch-advisor` (modo `business_rules:analyze`, contexto de origem) + `@code-review` (modo `business_rules:validate`) + `@codegraph-engine` (obrigatório, find_cycles/dead-code) *(Pendente: Golden Master + 100% regras de negócio cobertas + zero ciclos/dead-code novos)*
- [⏳] **Etapa 5: Baseline & Quality Gate de Migração** → `test-engineer` + `@code-review` + sign-off de `@arch-advisor com contexto de origem` + sign-off de `@codegraph-engine` *(Pendente: build limpo, testes verdes e PR preliminar)*
- [⏳] **Etapa 6: Post-Migration Verification, Redundancy Gate & Quality Review Loop (§ 1.5)** → `@code-review` + `@arch-advisor` (modo `test_strategy`) + `@docs-engineer` + `@test-engineer` *(Pendente: tríplice auditoria: reverse orphan audit + mutation parity resilience + differential shadow replay e loop de qualidade até 3x)*
```
<!-- workflow-sync:end pipeline-framework-migration -->

```markdown
```

<!-- workflow-sync:begin pipeline-release-readiness -->
#### WORKFLOW 8: `WORKFLOW-RELEASE-READINESS` (5 etapas)
```markdown
### 🗺️ Pipeline de Execução: WORKFLOW-RELEASE-READINESS (5 etapas)
- [▶] **Etapa 1: Contract & API Compatibility Audit** → `@arch-advisor` *(Em Andamento: diff OpenAPI v3 contra breaking changes)*
- [⏳] **Etapa 2: Database Rollout Pre-Flight** → `@code-review` *(Pendente: DDL idempotente e scripts de rollback testados)*
- [⏳] **Etapa 3: Security, Secrets & Repository Hygiene Scan** → `@security-reviewer` + `@agent-auditor` (modo `repo_hygiene`) *(Pendente: varredura de credenciais, .env, CVEs, licenças e higiene do repositório)*
- [⏳] **Etapa 4: Changelog, SemVer, Docs & Release Packaging** → `@pr-gatekeeper` + `@docs-engineer` *(Pendente: validação SemVer, documentação, compilação de changelog e draft de release)*
- [⏳] **Etapa 5: Release Verdict & Executive Summary** → `@code-review` + `ask_questions` *(Pendente: parecer único com convenções, matriz de risco e decisão Go/No-Go)*
```
<!-- workflow-sync:end pipeline-release-readiness -->

```markdown
```
**Nota obrigatória (Invariantes 8 e 9, § 5)**: se a migração for cross-stack, `@arch-advisor com contexto de origem` NUNCA é omitido do bloco acima após a Etapa 1 — ele permanece listado até a Etapa 5. `@codegraph-engine` é co-agente obrigatório (R-045) nas Etapas 1, 3, 4 e 5 — nunca apenas sub-rotina opcional.

<!-- workflow-sync:begin pipeline-prompt-synthesis -->
#### WORKFLOW 9: `WORKFLOW-PROMPT-SYNTHESIS` (5 etapas)
```markdown
### 🗺️ Pipeline de Execução: WORKFLOW-PROMPT-SYNTHESIS (5 etapas)
- [✅] **Etapa 1: Elicitação & Problem Space** → `@arch-advisor` (Negócio / `ask_questions`) ou `@arch-advisor` (modo `prompt_synthesis`, Técnico)
- [✅] **Etapa 2: Context Grounding & AST Mining** → `@codegraph-engine`
- [✅] **Etapa 3: Mapeamento de Restrições & Não-Escopo** → `@arch-advisor`
- [✅] **Etapa 4: Síntese Estruturada & Otimização de Caching** → `@arch-advisor`
- [✅] **Etapa 5: Quality Gate & Emissão do Bloco .md** → `@arch-advisor`
```
<!-- workflow-sync:end pipeline-prompt-synthesis -->

```markdown

---

### 📋 Painel de Evidências por Etapa (Rastreabilidade Operacional)

#### 🔍 Etapa 1: Elicitação & Problem Space
- **Problema de Negócio**: <descrição clara da dor sem código>
- **Atores & Papéis**: <usuários e sistemas afetados>
- **Critérios de Aceitação Preliminares (DoD)**: <itens de verificação obrigatórios>

#### 🗺️ Etapa 2: Context Grounding & AST Mining
- **Arquivos-Alvo Identificados no Repositório**:
  - `<caminho_real_1>`: <motivação de inclusão>
- **Componente Irmão Canônico Homologado**: `<caminho_irmao_canonico>`
- **Modelos/DTOs Existentes no Escopo**: `<caminho_models>`

#### 🛑 Etapa 3: Mapeamento de Restrições e Não-Escopo
- **Não-Escopo Negativo**: <o que NÃO deve ser alterado>
- **Convenções Obrigatórias Injetadas**: <R-046, regras de stack>

#### ⚡ Etapa 4: Síntese Estruturada & Caching
- **Segmentação Markdown**: Seções canônicas estruturadas.
- **Prompt Caching Alignment**: Regras no topo; dados variáveis da task na cauda.

#### 🛡️ Etapa 5: Quality Gate & Validação Final
- [x] Zero invasão de Solution Space (red-teaming contra 4 critérios aprovado).
- [x] Zero alucinações de caminhos de arquivos (100% verificados).
- [x] Zero ambiguidades nos critérios de aceite.
- [x] Zero over-prompting prejudicial a reasoning models.
- [x] Consumo exclusivo downstream assegurado.
- [x] Bloco Markdown completo e autocontido.

---

### 📦 Prompt Sintetizado para Novo Chat
```

---

## 7. Protocolo de Encadeamento de Workflows (Workflow Chaining & State Carry-Over — R-050.1)

### 7.1 O Problema da Perda de Contexto Pós-Diagnóstico
Quando um workflow analítico (`WORKFLOW-TECHNICAL-ANALYSIS`) conclui seu relatório (ex.: *"Identificadas 3 oportunidades de melhoria no módulo de agendamento do projeto [PROJETO-ALVO]"*), o usuário naturalmente responde no turno seguinte com uma ordem direta:
> *"Pode implementar a sugestão 1 e 2"* ou *"Aprovado, aplique a refatoração proposta"*.

Sem um protocolo explícito de encadeamento:
- O `@agent-router` (ao reavaliar no turno N+1 sob R-042) recebe uma frase curta fora de contexto ("implemente a 1").
- O roteador poderia classificar a frase como "ambígua" e desviá-la erroneamente para o `@arch-advisor` (modo `prompt_synthesis`).
- Mesmo se roteasse para um desenvolvedor, o agente downstream começaria do zero sem saber quais arquivos e linhas o especialista acabou de diagnosticar.

### 7.2 Regra de Fast-Chaining (Transição com Herança de Estado)
1. **Estruturação da Saída no Estado 3 (Análise)**: O especialista analítico SEMPRE rotula suas recomendações com identificadores formais (`[PROPOSTA-1]`, `[PROPOSTA-2]`) e indica o workflow de destino recomendado (`proximo_workflow: "WORKFLOW-REFACTORING"` ou `"WORKFLOW-FEATURE-DEVELOPMENT"`).
2. **Reconhecimento pelo `@agent-router` (Passo 0.4 - Fast-Chaining)**: Quando a mensagem do usuário for uma aprovação, seleção ou comando de execução baseado na análise do turno anterior (ex.: *"implemente a 1"*, *"aplique a melhoria"*, *"siga com o plano"*), o roteador:
   - **Bypassa 100% o `@arch-advisor` (modo `prompt_synthesis`)**.
   - Identifica o workflow executivo correspondente (`WORKFLOW-REFACTORING` para melhorias de código existente, `WORKFLOW-FEATURE-DEVELOPMENT` para novas features, `WORKFLOW-BUG-FIX` se foi diagnóstico de erro).
   - Injeta o `carry_over_state` no `workflow_tracking.chaining` do handoff, transferindo os artefatos, classes e regras já mapeadas diretamente para a Etapa 1 do novo workflow.

<!-- workflow-sync:begin encadeamento-mermaid -->
```mermaid
flowchart LR
    W3["WORKFLOW-TECHNICAL-ANALYSIS<br/>(Estado 3: Recomendações [PROPOSTA-1..N])"] --> UserApprove{"Usuário:<br/>'Aprovado, implemente a 1'"}
    UserApprove --> RouterChain["@agent-router<br/>(Fast-Chaining Check)"]
    RouterChain -- "Bypass @arch-advisor<br/>com carry_over_state" --> W2["⚡ WORKFLOW-REFACTORING<br/>(Etapa 1 direta com arquivos mapeados)"]
    RouterChain -- "Se for nova feature" --> W4["⚡ WORKFLOW-FEATURE-DEVELOPMENT<br/>(Etapa 2 direta com requisitos da análise)"]
    RouterHub["<b>Hub Central: @agent-router (R-037)</b>"] --> DocsDraft["<b>Materialização DRAFT (@docs-engineer)</b><br/>plano_materializacao_pendente (Preflight P1-P12)"]
    DocsDraft --> CriticGate{"<b>Revisão Cética (@plan-critic)</b><br/>NEEDS_REVISION (<= 2x/3x ciclo) / ESCALATED_HITL"}
    CriticGate -- "NEEDS_REVISION forma (plano_materializacao_pendente)" --> DocsDraft
    CriticGate -- "NEEDS_REVISION conteudo (plano_revisao_conteudo)" --> AuthorRev["<b>Reingresso Author (owner_sugerido)</b><br/>Via @agent-router: plano_revisao_conteudo"]
    AuthorRev --> RouterHub
    CriticGate -- "PASS / ESCALATED_HITL" --> GateHITL{"<b>Gate HITL (ask_questions)</b><br/>Fail-Closed R-064"}
    GateHITL -- "REJECTED" --> PlanRej["<b>status: REJECTED</b><br/>Retorno via @agent-router"]
    PlanRej --> RouterHub
    GateHITL -- "APPROVED" --> Step5a["<b>Subetapa 5a: Quality Gate & Testes</b>"]
    Step5a -- "Falha (5a-CB)" --> Step5aCB["<b>Subetapa 5a-CB: Circuit Breaker de Autofix</b><br/>Via @agent-router"]
    Step5aCB --> Step5a
    Step5a -- "Sucesso (REVIEW_PENDING)" --> Step5b["<b>Subetapa 5b: Revisão Pós-Execução</b><br/>revisao_conformidade_pos_execucao via @agent-router"]
```
<!-- workflow-sync:end encadeamento-mermaid -->

---

## 8. Circuit Breaker, Tolerância a Falhas e Estados de Rollback (R-050.2)

### 8.1 Prevenção de Loops e Corrupção de Workspace
Nenhum workflow mutativo pode deixar o repositório em estado quebrado, sujo ou entrar em loops infinitos de autocorreção.

1. **Orçamento Rígido de Autocorreção (Circuit Breaker)**:
   - Em `WORKFLOW-BUG-FIX` (Etapa 4), o `test-engineer` possui um teto absoluto de **3 tentativas** para corrigir testes quebrados (ver § 3.1 Estado 4).
   - Se os testes não passarem na 3ª tentativa, o fluxo **NÃO** prossegue para o Quality Gate nem continua tentando cegamente.
2. **Ativação Compulsória do Estado de Rollback (Estado 4b) — Separação Declarador/Executor**:
   - **2a. `WORKFLOW-BUG-FIX` (contrato corrigido)**: o `test-engineer` (que apenas consome o recibo `tools/runtime_readiness`, determinístico e read-only, e não executa a reversão neste estado) apenas DETECTA o esgotamento do teto e DECLARA o veredito de bloqueio. A reversão física dos diffs (`git checkout -- <arquivos>`) é sempre EXECUTADA pelo `developer`/`test-engineer` ativo (que possuem `run_in_terminal` + `insert_edit_into_file`) via `run_subagent` acionado pelo `test-engineer`, estritamente amparado pelo `rollback_plan` previamente declarado no Estado 3. **Um agente read-only nunca executa a mutação de rollback diretamente** — essa separação declarador/executor é invariante de arquitetura (ver Seção 5, item 6).
   - **2b. `WORKFLOW-REFACTORING` (Estado 5b — contrato corrigido)**: o `@arch-advisor` (modo `refactoring_planning`) não possui **nenhuma** ferramenta de edição ou terminal em seu frontmatter (nem `run_in_terminal`) — é ainda mais estritamente read-only que o `test-engineer`. Ele DETECTA a violação (via relatório de `@code-review` (modo `business_rules:validate`)) e DECIDE o escopo do rollback (quais nós do DAG Mikado precisam reverter, com base na árvore de dependências que ele mesmo desenhou no Estado 3 — pode ser rollback parcial dos últimos micro-lotes, não necessariamente do plano inteiro). A EXECUÇÃO física da reversão é sempre delegada, nó a nó, por despacho direto do orquestrador ao `@developer` que aplicou o nó, com reversão limitada aos arquivos que alterou, registrando compulsoriamente o `blast_radius_revertido` no `workflow_state`.
   - Em ambos os casos, o agente responsável gera um relatório compacto de falha (3 linhas: Causa, Local, Ação sugerida) e aciona `ask_questions` para decisão humana:
     - *Opção A: Ajustar a estratégia de teste manualmente.*
     - *Opção B: Revisar hipótese de causa raiz.*
     - *Opção C: Cancelar a tarefa mantendo o workspace limpo.*
3. **Rollback em Refatoração (Estado 5b) — Granularidade, Acionamento & Blast Radius Revertido**:
   - Se o `@code-review` (modo `business_rules:validate`) detectar no Estado 5 que qualquer regra de negócio do ground truth (Estado 1) foi alterada ou violada, se o gate de contratos falhar, OU se um Gate Out de qualquer nó do DAG (Estado 4) falhar de forma persistente, o `@arch-advisor` (modo `refactoring_planning`) aciona o plano de rollback desenhado no Estado 3 **antes** de qualquer aprovação humana adicional — mas a reversão física é sempre executada pelo `@developer` que executou cada nó afetado (nunca pelo `@arch-advisor` (modo `refactoring_planning`) diretamente, ver item 2b).
   - Rollback é preferencialmente **incremental** (reverte apenas os nós do DAG posteriores ao ponto de violação identificado), não obrigatoriamente o plano inteiro — o Gate Out por nó (compilação limpa + testes verdes) já valida cada micro-lote durante o Estado 4, reduzindo o blast radius de uma violação tardia. O relatório final de rollback registra expressamente o `blast_radius_revertido` (nós revertidos, callers e arquivos restaurados) no `workflow_state`.
4. **Circuit Breaker Complementar de Delegação (`handoff-governance/SKILL.md` § 2.4)**: o teto de 3 tentativas acima trata de *retry de teste*; um mecanismo **distinto e complementar** protege contra loop infinito de *handoff entre agentes* (`call_stack_depth >= 3` ou ciclo A→B→A) — ambos podem estar ativos simultaneamente sem conflito, pois medem falhas de naturezas diferentes.

---


### 8.5 Invariante de Paridade Atômica Prosa ↔ Mermaid (Anti-Recorrência W-01..W-08)

Declare alterações de etapas, gates (`@docs-engineer`, `@plan-critic`, `HITL`, `REJECTED`, `5a`, `5a-CB`, `5b`) e rotas de agentes em `routing-graph.yaml`. Gere os blocos Markdown e Mermaid com `python -m tools.governance_sync --apply` e verifique `--check` no mesmo diff. Preserve prosa normativa e contratos manuais.

---

## 9. Rastreamento Multi-Projeto no `workflow_tracking` (`projeto_alvo` — R-050.3)

### 9.1 O Desafio de Repositórios Externos Conectados
Em ecossistemas multi-projeto onde este repositório (`deep-agents-copilot`) atua como base de governança central e outros projetos (ex.: `[PROJETO-ALVO]`) são repositórios de produto conectados:
- O agente downstream precisa saber a raiz exata do projeto (`project_root`).
- O agente deve carregar as instruções específicas do projeto (`.github/instructions/local/<projeto>.instructions.md` — R-043).
- É terminantemente proibido criar arquivos de código da aplicação dentro do repositório de governança (R-034/R-043).

### 9.2 Schema de `projeto_alvo` no Handoff (v1.3)
Todo handoff executivo transporta o contexto do projeto resolvido no `workflow_tracking`:

```yaml
workflow_tracking:
  workflow_id: "WORKFLOW-TECHNICAL-ANALYSIS"
  etapa_atual: 1
  total_etapas: 3
  nome_etapa: "advisory_dispatch"
  projeto_alvo:
    id: "[PROJETO-ALVO]"
    root_path: "<workspace>/[PROJETO-ALVO]"
    adapter_ref: ".github/instructions/local/[PROJETO-ALVO].instructions.md"
  chaining:
    origem_workflow_id: null       # ou "WORKFLOW-TECHNICAL-ANALYSIS" se veio de chaining
    proposta_referenciada: null    # ex.: "PROPOSTA-1"
    carry_over_state:
      arquivos_afetados:
        - "src/app/features/exemplo/exemplo-list.component.ts"
      diagnostico_previo: "3 memory leaks detectados em subscriptions manuais sem takeUntil"
```
Com esse bloco, qualquer especialista na cadeia sequencial sabe exatamente onde ler, onde testar e quais convenções de stack aplicar, sem ambiguidades.

Nota (v1.4): `projeto_alvo` coexiste com `etapas[]` no mesmo bloco `workflow_tracking`, sem mudança de schema (§ 4.1).

---

## Graph-First nos recibos de execução

A projeção de etapas finas vem de pipeline-templates.json e da política compartilhada. Em migrações, vincule os lotes da Matriz De-Para por `migration_batches` e valide o delta de cada lote antes da paridade. Antes de confirmar o lock de escopo mutativo com delta obrigatório, informe projeto, baseline retida, `plan_ref` e allowlist do plano aprovado ao assessment. O despacho mutativo requer um assessment bem-sucedido com `locked: true` e o pin físico verificado. Para cada lote nomeado, retenha o snapshot inicial daquele lote e reavalie com o mesmo trace imediatamente antes do codemod. Preserve as fases canônicas, R-064/R-065 e Flat Delegation. Encaminhe graph_requirement com o despacho e graph_evidence ou graph_evidence_ref com o recibo. O router declara intenção com Zero Discovery. A raiz carrega as referências, solicita replanejamento também quando o escopo estrutural muda com o mesmo perfil. Transfira os recibos por `step_id` e verifique `canAdvance` e `replan_required` antes do despacho seguinte. Veja [Graph-First](../../../docs/agent-context/graph-first-evidence.md).

## 10. R-064 — Duplo Gate Documental de Planejamento e Implementação Universal

> **Fonte de verdade normativa:** [`CLAUDE.md`](../../../CLAUDE.md) § R-064 e [`.github/copilot-instructions.md`](../../copilot-instructions.md) § 1.1 e § 2.  
> **Diretórios canônicos:** [`docs/plans/`](../../../docs/plans/README.md) e [`docs/plans/implementation/`](../../../docs/plans/implementation/README.md).
> **Enforcement por host:** o [guia do Governance Kernel](../../../docs/guides/governance-kernel.md) descreve controles preventivos do SDK, evidência detectiva no Stop e a decisão de recusar um efeito crítico quando o host não consegue comprovar uma capacidade obrigatória.

### 10.1 Princípio Operacional e Estrutura dos Gates

Todo workflow canônico que envolva mutação de código (`WORKFLOW-BUG-FIX`, `WORKFLOW-REFACTORING`, `WORKFLOW-FEATURE-DEVELOPMENT`, `WORKFLOW-GOVERNANCE-MAINTENANCE`, `WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION`, `WORKFLOW-FRAMEWORK-MIGRATION`) opera compulsoriamente sob dois portões documentais versionados prévios à execução:

```text
Etapa Inicial (Elicitação / RCA / Escopo)
                   │
                   ▼
  [ GATE 1: PLANO DE PLANEJAMENTO ]
  ├─ Arquivo: docs/plans/<tipo>/<AAAAMMDD-HHMMSS>-<workflow>-<identificador-curto>.md
  ├─ Autoria: Especialista analítico/triagem dono da Etapa 1/2
  ├─ Insumo: Não autoriza alteração de código da aplicação
  ├─ Materialização: Orquestrador Raiz (Flat Delegation R-037/R-042)
  └─ Checkpoint: ask_questions obrigatório (Aprovar / Solicitar Ajustes)
                   │ (Aprovado pelo Usuário)
                   ▼
  [ GATE 2: PLANO DE IMPLEMENTAÇÃO TÉCNICA (UNIVERSAL) ]
  ├─ Arquivo: docs/plans/implementation/<AAAAMMDD-HHMMSS>-<workflow>-<identificador-curto>.md
  ├─ Autoria: arch-advisor (domínio específico) ou especialista técnico do workflow
  ├─ Tiers: Tier Full (complexo/alto risco) ou Tier Light (cirúrgico/≤20 linhas/1 arquivo)
  ├─ Materialização: Orquestrador Raiz
  └─ Checkpoint: ask_questions obrigatório (Aprovar / Solicitar Ajustes)
                   │ (Aprovado pelo Usuário -> status: approved, gera plan_ref)
                   ▼
Etapa de Execução / Mutação de Código (Batch Execution R-046 / R-059)
```

### 10.2 Matriz de Responsabilidade de Autoria por Workflow

<!-- workflow-sync:begin autoria-r064 -->
| Workflow Canônico | Gate 1: Plano de Planejamento (`docs/plans/`) | Gate 2: Plano de Implementação (`docs/plans/implementation/`) |
| :--- | :--- | :--- |
| **WORKFLOW-BUG-FIX** | `@debugger` (RCA, evidências e escopo como insumo em `docs/plans/`) | `arch-advisor` (SEMPRE emite o plano em `docs/plans/implementation/`, podendo ser delta enxuto referenciando o plano do debugger) |
| **WORKFLOW-REFACTORING** | `@arch-advisor` (modo `refactoring_planning`) (diagnóstico e Mikado DAG) | `arch-advisor` (detalhamento técnico de blast radius e allowlist de arquivos) |
| **WORKFLOW-FEATURE-DEVELOPMENT** | `@arch-advisor` (modo `requirements`) / `@arch-advisor` (modo `solution`) | `arch-advisor` (arquitetura e etapas técnicas) |
| **WORKFLOW-GOVERNANCE-MAINTENANCE** | `@agent-auditor` (incl. modo `repo_hygiene`) | Especialista analítico do lote (`@governance-maintainer` ou `@agent-auditor` — plano tipo `governance`) |
| **WORKFLOW-DEPENDENCY-VULNERABILITY** | Especialista de segurança / scan (`@security-reviewer`) | `arch-advisor` (estratégia técnica de adaptação de breaking changes) |
| **WORKFLOW-FRAMEWORK-MIGRATION** | `@arch-advisor` (modo `solution`) (5D Assessment e De-Para) | `arch-advisor` (estratégia técnica de paridade e codemod) |
<!-- workflow-sync:end autoria-r064 -->

### 10.3 Isenções e Regras de Exceção

1. **Exceções Formais (Não exigem Plano do Arch-Advisor)**:
   - **(a) Tarefas Testes-Only**: Autoria ou manutenção exclusiva de suítes de testes (`test-engineer` / `@arch-advisor` (modo `test_strategy`)) sem qualquer alteração em código de produção da aplicação. Opera estritamente sob o plano de testes / test-strategy aprovado.
   - **(b) Documentação Pura (`docs_only`)**: A isenção `isencao_r064: docs_only` aplica-se **exclusivamente** a documentação pura em `docs/**` (exceto `docs/plans/**`), `README.md` ou `CHANGELOG.md`, sendo **estritamente proibida** (`isencao_r064` inválida) quando o escopo tocar `.github/agents/**`, `.github/skills/**`, `.github/prompts/**`, `.github/instructions/**`, `CLAUDE.md`, `AGENTS.md`, `tools/**`, `tests/**` ou arquivos `.py`/`.json`/`.yaml`.
2. **NÃO São Exceções (Exigem Plano de Implementação R-064)**:
   - **Hotfix**: Correções urgentes NÃO possuem isenção de plano; são classificadas estritamente em Tier `light` ou Tier `full` conforme os critérios técnicos da regra, gerando plano e exigindo aprovação humana.
   - **Retry R-053**: Tentativas subsequentes de compilação ou execução dentro do escopo de plano já aprovado reutilizam o mesmo `plan_ref` (sem novo plano). Caso haja mudança de escopo de arquivos ou persistam mais de 2 falhas consecutivas, o fluxo interrompe a execução e retorna ao `arch-advisor`.
3. **Fast-Path Determinístico (R-041, Tier 1)**: Para correções pontuais, refatorações com alvo definido e análises diretas, o Plano de Planejamento (`docs/plans/`) pode ser dispensado, mas o **Plano de Implementação (`docs/plans/implementation/`) permanece 100% obrigatório** antes de tocar em código.
4. **Workflows Read-Only**: `WORKFLOW-TECHNICAL-ANALYSIS`, `WORKFLOW-RELEASE-READINESS` e `WORKFLOW-PROMPT-SYNTHESIS` são isentos do Plano de Implementação (não realizam mutação de código na aplicação), podendo produzir apenas o Plano de Planejamento quando a profundidade analítica demandar alinhamento prévio.
5. **Zero Discovery pelo Router (R-054)**: O `@agent-router` não inspeciona o sistema de arquivos para descobrir planos; eles apenas propagam e exigem o parâmetro `plan_ref` e `status: approved` no payload de despacho downstream.

### 10.4 Pré-condição de Codificação Universal (R-064) & Contrato do Plano

Nenhum agente codificador (desenvolvedores `developer`, engenheiros de teste `test-engineer` quando alterando código de produção, especialistas de banco de dados `developer` (modo `database`), `developer` (modo `database`), `developer` (modo `database`) ou qualquer codificador de workflows presentes e futuros) pode criar ou editar código sem `plan_ref` de plano de implementação aprovado em `docs/plans/implementation/` elaborado pelo `arch-advisor` (ou fallback de governança) e aprovado por humano.

1. **Pré-condição no Codificador (Linha de Guarda)**: Se um agente codificador receber despacho sem `plan_ref` com `status: approved` ou for solicitado a editar arquivo fora da allowlist do plano, deve compulsoriamente abortar a edição e retornar imediatamente ao router com:
   ```yaml
   handoff_payload:
     para: "@agent-router"
     motivo: "pre_condicao_plano"
     contexto:
       mensagem: "Execução de código bloqueada por ausência de plan_ref aprovado em docs/plans/implementation/ (R-064)"
   ```
2. **Contrato do Plano de Implementação (Frontmatter Canônico)**:
   ```yaml
   ---
   status: approved # 'draft' antes do checkpoint, 'approved' após aprovação humana via ask_questions
   tier: full | light | governance
   plan_ref: docs/plans/implementation/<AAAAMMDD-HHMMSS>-<workflow>-<identificador>.md
   allowed_files:
     - src/main/java/com/exemplo/Service.java
     - src/main/resources/application.yml
   rollback_plan:
     estrategia: git_restore
     arquivos_afetados: [...]
   ---
   ```
3. **Pós-Fato (Plan Drift Detection)**: Após a execução, o `@code-review` e `@pr-gatekeeper` auditam o diff real contra `allowed_files` e escopo planejado via skill `plan-conformance-patterns`. Qualquer desvio ou adição de arquivo não previsto reabre compulsoriamente o Gate 2 para nova aprovação.

### 10.5 Tiers de Plano de Implementação e Hotfix

A autoria do Plano de Implementação pelo `arch-advisor` divide-se em dois níveis técnicos determinísticos:

1. **Tier `full` (Plano Completo)**:
   - **Gatilhos**: >3 arquivos afetados, OU >1 camada arquitetural, OU migração/schema/DDL de banco de dados, OU autenticação/segurança/dados sensíveis, OU introdução de nova biblioteca/dependência, OU baixa confiança/complexidade alta.
   - **Estrutura**: Documento estruturado em `docs/plans/implementation/` contendo análise de blast radius, decomposição de tarefas com granularidade micro-batch, dependências, matriz de risco, estratégia de rollback e allowlist de arquivos.
2. **Tier `light` (Plano Mínimo / Fast Delta)**:
   - **Gatilhos**: Diff cirúrgico descritível em 1 frase, ≤20 linhas modificadas, 1 único arquivo, 1 única camada, e ausência total dos gatilhos de Tier `full`.
   - **Estrutura**: Documento conciso em `docs/plans/implementation/` (ou delta enxuto de 1 parágrafo referenciando o plano de triagem) AINDA elaborado pelo `arch-advisor` (modo validar delta) com frontmatter canônico e submetido à aprovação humana via `ask_questions`.
   - **Hotfix**: Correções emergenciais utilizam obrigatoriamente Tier `light` ou `full` segundo seus critérios técnicos — não há exceção sem plano para hotfix.

### 10.6 Stacks sem Arch-Advisor e Fallback Fora de Stack

1. **Codificadores Fora de Stack de Domínio (Fail-Closed R-064)**: Em fluxos de governança (`WORKFLOW-GOVERNANCE-MAINTENANCE`), o plano (`plan_type: "governance"`) é estruturado pelo `@agent-auditor` e obrigatoriamente materializado fisicamente em `docs/plans/governance/<AAAAMMDD-HHMMSS>-governance-maintenance-<slug>.md` (via `@docs-engineer` em modo `DRAFT`) ANTES do checkpoint `ask_questions`. O fluxo opera em modo **Fail-Closed**: nenhuma mutação de lote pode iniciar sem `plan_ref` físico existente em `docs/plans/<tipo>/` com `approved: true`.
2. **Stack sem Arch-Advisor Dedicado**: Caso uma stack tecnológica do projeto não possua ainda um `arch-advisor` especializado no catálogo, adota-se o mesmo fallback explícito: o plano técnico é elaborado pelo especialista analítico disponível ou router de stack, validado por humano e persistido sob o contrato de `docs/plans/implementation/`.

### 10.7 Quality Gate Universal de Revisão Cética Pré-HITL (`@plan-critic` / ADR-0014)

- **Two-Tier Hybrid Gate antes de `ask_questions` (Gate 1 e Gate 2)**: Em toda submissão ou ressubmissão nas 8 categorias, o chamador executa `python -m tools.plan_lineage_query.preflight <plan_path>` no DRAFT persistido com `--expect-rounds <N>`, usando a contagem observada de pareceres do workflow, conforme [o portão R-064](../../skills/plan-conformance-patterns/references/plan-frontmatter-r064.md). FAIL, resultado ausente ou hash divergente bloqueia o crítico e o HITL, sem parecer nem incremento de `review_rounds`. O materializador recebe erros de forma e solicita ao autor ou à origem da sessão os valores substantivos ausentes. Após PASS, enviar caminho, hash, requisitos originais e adapters R-043. A revisão avalia o conteúdo sob Context Firewall e aplica as demais verificações do corpo da rubrica. O chamador confere o hash da versão revisada antes de aceitar o parecer.
- **Política de Iteração e Noise Budget**: Fast-Pass 1x quando Tier 1 = `PASS` e 0 findings `BLOCKER`/`HIGH`; teto máximo de 2 rodadas (3 em `tier: full`); Noise Budget ≤ 5 findings acionáveis (`BLOCKER`/`HIGH` apenas, sob **R-064 § 10.7**; nota de desambiguação: **R-065** designa exclusivamente o **Guard de Severidade Arquitetural no Quality Review Loop** em `workflows.md` § 1.5 / § 10.2, enquanto a proibição de prefixos `PLAN-`/`REQ-` em caminhos de `docs/plans/` integra a convenção de persistência física de **R-064 § 10.6**). Se persistir `BLOCKER` após o teto, marca `review_verdict: ESCALATED_HITL` e apresenta ao humano os bloqueios residuais no `ask_questions`.
- **Preflight do Materializador (`P1`–`P12`) e Bifurcação `NEEDS_REVISION` (`forma` × `conteudo`)**: Antes de gravar o `DRAFT`, o `@docs-engineer` aplica `.github/skills/plan-conformance-patterns/references/materializer-preflight-checklist.md` (restrito à forma `[F]`, vedada edição de conteúdo `[C]`). Cada finding do `@plan-critic` emite `tipo` (`forma` | `conteudo`) e `owner_sugerido`. Em `NEEDS_REVISION`, o `@agent-router` roteia `forma` → `@docs-engineer` (`motivo: "plano_materializacao_pendente"`), `conteudo` → `author` (`motivo: "plano_revisao_conteudo"`) e misto → `conteudo` primeiro seguido de materialização. O teto de 2x (3x em `tier: full`) conta o **ciclo inteiro** (`review_rounds`), sem reiniciar por rota.

---

### 10.8 Invariante para Novos Workflows com Etapa de Código

Qualquer novo workflow canônico ou customizado adicionado ao ecossistema que envolva mutação de arquivos de código de aplicação DEVE cumprir compulsoriamente:
1. Declarar a etapa `implementation_plan_authoring` posicionada estritamente antes de qualquer etapa de codificação no `routing-graph.yaml`.
2. Declarar a guarda `requires_plan: true` em cada etapa subsequente de edição de código.
3. Conectar o checkpoint de aprovação humana via `ask_questions` antes de autorizar a entrega do `plan_ref` ao agente executor.

> **Árvore Universal R-064**: Subpastas tipadas canônicas de `docs/plans/<tipo>/`: `docs/plans/feature/`, `docs/plans/refactor/`, `docs/plans/architecture/`, `docs/plans/implementation/`, `docs/plans/test-strategy/`, `docs/plans/bug-triage/`, `docs/plans/requirements/` e `docs/plans/governance/`. O campo `author` registra sempre o `@<agente-planejador>` autor intelectual real (100% Read-Only), a persistência física ocorre via handoff para `@docs-engineer`, `@arch-advisor` (modo `solution`) é proibido de materializar documentos no `WORKFLOW-BUG-FIX`, e todo plano exige `plan_type`, `allowed_files`, `status: APPROVED` e `approved: true`.

O Agency Score mede o potencial das ferramentas disponíveis. O perfil operacional define quais ações o agente pode praticar e o modo seleciona a competência ativa. O perfil de execução determina os controles proporcionais ao risco. O contrato Read-Only restringe a atuação do revisor, inclusive quando a presença de `run_in_terminal` mantém o `@code-review` no Agency Score 3.

### Política Anti-Timeout, Runtime Preferencial JavaScript (`fs` nativo) e Circuit Breaker Fail-Fast (`ctx_execute` / `ctx_batch`)

1. **Runtime Obrigatório `language: "javascript"` no `ctx_execute` (Anti-Defender/AMSI Hang)**:
   - No Windows, a invocação de `python.exe` (`language: "python"` ou `python -c`) ou cadeias pesadas de subshells a partir do processo Node.js do servidor MCP `context-mode` sofre interceptação síncrona pelo Windows Defender (`MsMpEng.exe` / Behavior Monitoring / AMSI), causando bloqueios severos de I/O e timeouts (`ETIMEDOUT` / `taskkill /F /T`).
   - Portanto, `language: "javascript"` (com módulos nativos `fs` e `path` do Node.js) é o **runtime obrigatório** no `ctx_execute` para leitura, inspeção, busca, parsing JSON/texto e modificação em lote de arquivos.
   - É **terminantemente proibido** invocar `language: "python"`, `python -c` ou subshells aninhados para I/O de arquivos. (A execução de binários Python via `child_process` é restrita exclusivamente a ferramentas CLI do ecossistema, como `pytest` ou scripts de sincronização canônicos, nunca para ler/editar arquivos).
2. **Higiene de Comandos em `ctx_batch`**:
   - Os comandos shell em `ctx_batch` devem ser leves, atômicos e com escopo de diretório estritamente restrito.
   - É **proibido** disparar `python -c` inline em lote ou varreduras recursivas irrestritas na raiz do workspace sem filtro de pasta/extensão (evitando estourar o orçamento de tempo do batch).
3. **Política Fail-Fast & Circuit Breaker de Timeout (Máx. 1 Retry com Troca de Estratégia)**:
   - Em caso de erro de timeout (`ETIMEDOUT`, `timed out`, `taskkill`) em `ctx_execute` ou `ctx_batch`, o agente tem **tolerância zero para repetir a mesma chamada/runtime**.
   - É permitido no **máximo 1 retry**, contanto que haja **troca obrigatória de estratégia** (migrar de `python`/`shell` para `language: "javascript"` puro com `fs` nativo, ou dividir o lote em comandos menores/escopo restrito).
   - Se ocorrer um **2º timeout**, o **Circuit Breaker Fail-Fast** abre imediatamente: o agente deve abortar novas tentativas de spawn, registrar a evidência e acionar o fallback canônico ou reportar o bloqueio em formato Compact Error Reporting (R-020).

### Invariante 19 — Clarificação Estruturada via `ask_questions` (R-027)

- **Contrato de UX e Qualidade do `ask_questions` (CA-03, CA-04, CA-05 / R-027)**:
  - **CA-03 (Padrão Obrigatório do `description`)**: Toda opção DEVE preencher `description` (1–2 frases) no formato `[Consequência prática / O que faz] + [Trade-off principal ou quando escolher]`. Proibido `options` sem `description` ou que apenas repita o `label`.
  - **CA-04 (Regra da Opção Recomendada — Default Effect)**: Quando houver melhor prática técnica ou arquitetural clara, posicioná-la como **1ª opção** com sufixo `(Recomendado)` no `label` e justificativa técnica no `description`. **Exceção explícita**: decisões puramente de negócio/produto sem alternativa técnica superior NÃO devem forçar `(Recomendado)`.
  - **CA-05 (Anti-Strawman & Limites Ergonômicos)**: Entre **2 e 4 alternativas reais, viáveis, mutuamente exclusivas e defensáveis** por pergunta (proibido opções espantalho/strawman ou dummy `"Outro"`), **1 a 4 perguntas por chamada**, `header` ≤ 25 caracteres e `allowFreeformInput: true` por padrão (SSOT: `structured-intake-patterns`).

### Exceção Canônica — Slash Prompts Explícitos (`router_bypass: utility | slash_workflow` — R-037 / R-063)

Quando o usuário invocar explicitamente qualquer Slash Prompt (`.github/prompts/<nome>.prompt.md` com `router_bypass: utility` ou `router_bypass: slash_workflow` no frontmatter — todos os Slash Prompts exceto `/agent-router`), o comando já foi selecionado pelo usuário e possui fluxo determinístico próprio; portanto, o Orquestrador Raiz **NUNCA deve invocar `@agent-router`** na triagem inicial, devendo executar diretamente as instruções/fluxo do `.prompt.md` (ou despachar diretamente para o subagente previsto no próprio `.prompt.md`). Para solicitações em chat livre (ou via `/agent-router`), a passagem inicial por `@agent-router` permanece 100% obrigatória (R-037 / R-063).

### Raiz declarada (@agent-root — R-037 / R-062 / R-063 / ADR-0015)

O agent selecionado no chat como `@agent-root` é o turno raiz e a identidade oficial dele; a autodenominação `agent-root` não viola R-062 e nenhum outro nome de especialista é permitido. O `@agent-router` continua o único classificador (R-037 / R-063); o `agent-root` nunca classifica e sua 1ª ação é invocar o router. A exceção vale só para o nome literal no turno raiz — sem agent selecionado, R-062 / R-063 seguem integrais. Registro: `docs/adr/0015-raiz-declarada-agent-root.md`.

---

### 10.9 Quality Gate Universal Pós-Execução de Conformidade com o Plano (R-064)

Todo workflow regido por um plano físico R-064 (`active_plan_ref` em `docs/plans/<tipo>/`) **DEVE** executar obrigatoriamente um **Quality Gate Pós-Execução de Conformidade com o Plano** após a conclusão das ondas de mutação/implementação e **antes** de promover o plano para `status: "COMPLETED"` ou encerrar o fluxo no `@agent-router`.

#### 1. Matriz Canônica de Revisores Pós-Execução por `plan_type`

<!-- workflow-sync:begin revisores-r064 -->
| `plan_type` | Diretório Canônico | Agente Executor Primário | Revisor Pós-Execução Canônico (Read-Only) | Co-Revisores Especializados (Quando Aplicável) |
| :--- | :--- | :--- | :--- | :--- |
| `governance` | `docs/plans/governance/` | `@governance-maintainer` (incl. modo `create`) | `@agent-auditor` | `@test-engineer` (Tier 1 determinístico `pytest` em 5a) |
| `implementation` | `docs/plans/implementation/` | Desenvolvimento (`@developer`, com contexto técnico da stack) | `@code-review` | `@security-reviewer` (superfície de segurança/auth/CWE), `@code-review` (modo `adr`) (invariantes de ADRs) |
| `architecture` | `docs/plans/architecture/` | Developers de stack / `@docs-engineer` | `@code-review` | `@code-review` (modo `adr`) (obrigatório), `@security-reviewer` |
| `requirements` | `docs/plans/requirements/` | Developers de stack | `@code-review` | `@arch-advisor` (modo `requirements`) (rastreabilidade EARS `REQ-NN`) |
| `test-strategy` | `docs/plans/test-strategy/` | Engenharia de testes (`@test-engineer`, com contexto técnico da stack) | `@code-review` | `@agent-auditor` (quando envolver `tests/governance_audit/`) |
<!-- workflow-sync:end revisores-r064 -->

#### 2. Protocolo de Verificação em 3 Níveis (`plan-conformance-patterns` N1 / N2 / N3)

Ao concluir a escrita, o agente executor promove o plano de `status: "APPROVED"` para `status: "REVIEW_PENDING"` (sendo **terminantemente vedado** ao executor autodeclarar `status: "COMPLETED"`) e aciona handoff com `motivo: "revisao_conformidade_pos_execucao"`. O revisor pós-execução audita o diff real contra o `active_plan_ref` nos três níveis da skill `plan-conformance-patterns`:

1. **N1 — Escopo Territorial e Frontmatter R-064**:
   - Verificar que 100% dos arquivos efetivamente criados/modificados pertencem à allowlist `allowed_files` aprovada no Gate HITL (zero *scope creep* ou mutação fora de escopo);
   - Validar a integridade do frontmatter YAML R-064 (`status: "REVIEW_PENDING"`, `approved: true`, linhagem OTel e metadados pós-execução).
2. **N2 — Completude 1:1 da Matriz De-Para e Checklist**:
   - Auditar que todas as tarefas planejadas (`T-01..T-NN` / `[GOVERNANCE_TASKS]` / requisitos EARS `REQ-NN`) foram efetivamente cumpridas e marcadas (`[x]`), sem omissões silenciosas, stubs incompletos ou placeholders;
   - Em planos de governança com requisito Q3 (R-055), confirmar que a Onda 4B (`@agent-router` → `@arch-advisor` → `@test-engineer`) materializou e validou o sensor determinístico em `tests/governance_audit/` (Estado 5a).
3. **N3 — Aderência Semântica e Invariantes de Governança/Arquitetura**:
   - Inspecionar cirurgicamente o conteúdo semântico do diff contra as especificações do plano aprovado, invariantes de workflow (`W-01`..`W-09`), regras globais (`R-001`..`R-065`) e ADRs vigentes;
   - Confirmar que os portões determinísticos de Tier 1 (`pytest`, `python -m tools.governance_sync --check`, `get_errors`) passaram sem regressões.

#### 3. Vereditos Pós-Execução, Ciclo de Vida e Escalonamento HITL

- **`PASS`**: Conformidade integral em N1, N2 e N3. O plano recebe `post_exec_review_verdict: "PASS"`, `post_exec_reviewer`, `post_exec_reviewed_at`, preenchimento da seção `## Parecer de Conformidade Pós-Execução (R-064)` e promoção final para `status: "COMPLETED"`.
- **`PASS_WITH_WARNINGS`**: Conformidade integral em N1 e N2, com observações cosméticas ou não-bloqueantes em N3 registradas na seção `## Parecer de Conformidade Pós-Execução (R-064)`. Promove para `status: "COMPLETED"`.
- **`FAIL`**: Violação de escopo em N1, tarefa omitida/incompleta em N2 ou desvio semântico/invariante em N3. O plano permanece em `status: "REVIEW_PENDING"` (`post_exec_review_verdict: "FAIL"`) e o fluxo retorna obrigatoriamente ao agente executor com `motivo: "conformidade_reprovada_retorno_execucao"` contendo a lista determinística de desvios a corrigir.
- **Teto de Iterações e Circuit Breaker (Máx. 2 Rodadas)**: O loop corretivo pós-execução (`Executor ⇄ Revisor Pós-Execução`) possui teto rígido de **2 rodadas**. Se o veredito permanecer `FAIL` após a 2ª rodada corretiva (ou se for detectada violação estrutural grave R-065), o fluxo é suspenso e escalado obrigatoriamente ao usuário humano via `ask_questions` (R-027).

## Identidade do modo no despacho

Quando a etapa usar `agent_mode_contract: 1`, o pipeline registra o par agente e `agent_mode`. O handoff e o receipt preservam o modo e carregam trace, step_id e sequência. O validador usa o estado do despacho. Recibos legados não avançam etapas que exigem o contrato de capacidade. O modo e as skills não concedem autorização de escrita. A assistência de Jira permanece condicionada ao ponto de autorização verificado no cliente.
