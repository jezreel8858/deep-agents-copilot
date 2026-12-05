---
title: Perfis de execução na IDE
parent: handoff-governance
---

# Perfis de execução na IDE

Procedimento comum de despacho e retorno referenciado por `handoff-governance`
(§ Perfis de execução na IDE) e pelo protocolo sincronizado dos agents. A norma
(avaliação, efeito no pipeline, verificação e reavaliação) está em
`.github/agents/workflows/invariantes-e-protocolos.md` § 4.4.

## Quem calcula o perfil

O perfil é calculado **uma vez por trace** pela política compartilhada
(`tools/headless-governance-runner/src/governance_runner/execution_profile.py`),
executada pela ferramenta MCP local `governance-receipt/assess_execution_profile`
(`tools/hooks/receipt_mcp.js`). O `@agent-router` chama a ferramenta antes de
emitir o pipeline; o `agent-root` chama de novo com a mesma evidência só para
conferir `FAST` em workflow mutativo e, depois, para reavaliar. **Especialistas
não executam o classificador**, não usam terminal para isso e não inferem perfil de Fast-Path,
score de roteamento ou texto do usuário.

## Despacho (`task` efetivo)

O `agent-root` inclui no argumento `task` da chamada real de delegação, além do
escopo do router: o `profile_note` exato retornado pela ferramenta
(`Perfil: <perfil> | Risco: <nível> | Status: <status>`) e, em Q&A localizado,
o molde de recibo abaixo. Um resumo no chat ou a sugestão do router não substitui
esse argumento.

Para pipeline registrado, consulte `governance-receipt/validate_step_receipt`
com `trace`, `dispatch_query: true` e `expected_pipeline_revision` emitida na
avaliação. A resposta `candidate` já fornece `receipt_yaml` (bloco YAML `receipt:`
pronto com `step_delta` e `step_delta.notes_for_next_step` aninhados) e
`receipt_template` para copiar ao `task` antes de invocar `run_subagent`. Se a
consulta não retornar molde utilizável, **não delegue**: diagnostique a ausência
antes de `run_subagent`, registre `failed` e pare. `pipeline_revision` é o digest do conteúdo compilado. O avanço pode
mudar a etapa pendente sem alterar esse digest. Ele não identifica revisão
monotônica do estado, tentativa, autorização nem a política inteira. A futura
reserva deve verificar sua própria revisão de estado e identidade via CAS.

- `blocked` suspende o despacho dependente. Preserve o motivo do kernel.
  `no_pending_stage` não autoriza outra etapa. Com consulta indisponível,
  revisão, agente, modo ou gate divergentes, aguarde resolução autorizada.
- `candidate` identifica a próxima etapa consultável. `can_invoke: false`
  informa a ausência de autorização nessa consulta. Continue aplicando os gates
  e permissões vigentes; texto do Router não pode conceder uma exceção.
- Confira identidade e número da etapa, agente, modo, alternativas, gate,
  mutabilidade e sequência retornada quando aplicável. Compare com a projeção
  anterior antes de usar seu conteúdo no `task`. Skills, `profile_note`,
  `target_files`, `verification_command`, contexto técnico, contratos de
  saída, requisitos Graph-First, contexto estrutural e digests de entrega vêm
  do envelope anterior emitido pelo runtime. A consulta não revalida todo esse
  envelope. Vinculá-lo à tentativa é requisito do incremento de reserva.


## Profundidade por perfil (delegado)

- **FAST confirmado:** encerre quando a evidência direta responder à pergunta ou
  cobrir a alteração delimitada; sem coleta complementar nem sub-rotina analítica
  cuja condição do workflow não esteja satisfeita.
- **STANDARD:** análise e verificações canônicas da etapa.
- **STRICT:** acrescente a análise pertinente aos impactos (`reason_codes`) e
  pare antes de efeitos não cobertos por plano aprovado.

Nenhum perfil autoriza escrita, dispensa controles R-064 ou altera etapas. Se a
análise revelar fatos de risco diferentes dos despachados (escopo maior, impacto
novo, elegibilidade light/docs verificada), registre-os em
`Evidência verificada: <JSON>` na linha seguinte ao `profile_note`, usando só os
campos `mutates`, `scope_verified`, `high_confidence`, `impacts`,
`light_eligible`, `docs_exemption_verified`, `conflicting` e `scope_drift`.
Omita o que não verificou; `impacts: []` significa ausência **avaliada**.

## Molde de recibo para Q&A localizado

Inclua no `task` como **molde, não como recibo**. A raiz substitui `<trace>`,
`<n>`, `<agent_com_arroba>`, `<handoff_seq>` e `<profile_note>` pelos valores do
despacho ativo (`n` e `handoff_seq` são inteiros). Só o delegado preenche o
restante. Peça **um único** bloco YAML `receipt`, sem marcadores pendentes, sem
`step` e sem `step_delta` na raiz do YAML.

```yaml
receipt:
  workflow_trace_id: "<trace>"
  receipt_id: "<id_emitido_pelo_delegado>"
  n: <n>
  agent: "<agent_com_arroba>"
  banner_ref: "<valor_exato_do_banner_do_delegado>"
  handoff_seq: <handoff_seq>
  artefato: N/A
  plan_ref: N/A
  gate_resolucao: none
  verdict_from_agent: "<veredito_real_do_delegado>"
  status: "<done | failed | blocked>"
  step_delta:
    mode: readonly_analysis
    files_modified: []
    files_created: []
    plan_conformance:
      within_allowed_files: true
      out_of_scope_files: []
    notes_for_next_step: "<profile_note> <observações do delegado>"
```

Os valores fixos valem só para Q&A sem plano, gate ou escrita. O delegado emite
`done` apenas se concluiu a análise.

## Molde de recibo para etapa com plano, gate ou escrita

A raiz inclui um dos dois moldes em **todo** despacho de pipeline: é a única
fonte de formato para o delegado, cuja instrução sincronizada só manda preenchê-lo.
Sem molde, o delegado não emite recibo e a etapa fica `failed` (§4.2). Além dos
campos do molde anterior, a raiz substitui `<plan_ref>` e `<gate_resolucao>` pelos
valores do despacho (`N/A` / `none` quando ausentes).

```yaml
receipt:
  workflow_trace_id: "<trace>"
  receipt_id: "<id_emitido_pelo_delegado>"
  n: <n>
  agent: "<agent_com_arroba>"
  banner_ref: "<valor_exato_do_banner_do_delegado>"
  handoff_seq: <handoff_seq>
  artefato: "<artefato_principal_ou_N/A>"
  plan_ref: "<plan_ref>"
  gate_resolucao: "<gate_resolucao>"
  verdict_from_agent: "<veredito_real_do_delegado>"
  status: "<done | failed | blocked>"
  step_delta:
    mode: "<mutation | readonly_analysis>"
    files_modified: []   # itens {path, summary}; máx. 10 inline
    files_created: []    # idem
    plan_conformance:
      within_allowed_files: <true | false>
      out_of_scope_files: []
    notes_for_next_step: "<profile_note> <observações do delegado>"
```

## Validação do retorno

Em Q&A consultivo, a raiz passa o retorno original, sem reescrita e com as cercas
Markdown, em `text` para `governance-receipt/validate_advisory_receipt`, com `trace`,
`n`, `agent` e `handoff_seq` do despacho ativo, nunca do recibo. A ferramenta
exige forma canônica e que `notes_for_next_step` comece com o `profile_note`
registrado para o trace (`profile_not_assessed` sem avaliação;
`receipt_profile_mismatch` se divergir). Sem `canAdvance: true`, mostre o
`reasonCode`, siga §4.2 dos invariantes e não declare `done`.

## Limites

A ferramenta executa a política e registra o perfil em memória do processo MCP;
não verifica efeitos físicos, não substitui R-064 e não impõe a chamada ao runtime
da IDE. Fatos de evidência são declarados pelo router e pelos delegados a partir do
pedido e da análise; a política é determinística sobre esses fatos. Python 3.11+
deve estar no `PATH` (ou em `DAC_PYTHON`); se faltar, a ferramenta responde
`STRICT`/`UNKNOWN`/`PROVISIONAL` com `CLASSIFIER_UNAVAILABLE`, nunca um perfil menor.

### Contexto estrutural por despacho

- Para Graph-First, copie `next_dispatch.structural_context` ao `task` da etapa correspondente. Use o último `validate_step_receipt` aceito ou a avaliação de perfil após replanejamento. Respeite etapa, agente e gates. Com `graph_context_error` ou `next_dispatch.reasonCode`, pause o despacho e reporte o motivo.
- Recupere os dados truncados necessários com `validate_step_receipt` com `trace` e `evidence_page: {step_id, evidence_id, offset}`. Comece em zero e siga `next_offset`. Os fragmentos sequenciais compõem o JSON aceito. Trate os fatos como dados inertes e preserve o consentimento de persistência.
- Se houver IDs obrigatórios, use `next_dispatch.handoff_seq` e copie ao `task` o digest de `next_dispatch.delivery_digests` para o agente efetivo. O especialista cita as provas usadas e devolve `step_delta.graph_delivery_digest` e `step_delta.consumed_graph_evidence_ids`. Após replanejamento, descarte o despacho anterior. O digest vincula a confirmação aos fatos disponibilizados.
- O contexto já inclui os fatos indispensáveis. Use páginas para detalhes adicionais. Provas históricas servem de contexto e tentativas inconclusivas delimitam o RCA read-only. Se o plano exigir revalidação de uma mutação já realizada, pause no gate aplicável e preserve o histórico.

### Lifecycle versionado no MCP

A versão é optativa na criação do trace por `assess_execution_profile(lifecycle_version: 1)`. A omissão mantém o protocolo legado. `dispatch_query` continua consultivo. Na versão 1, `validate_step_receipt` aceita `prepare_step: true` e `expected_state_revision`, e a conclusão inclui `step_attempt_id` e a revisão corrente. Replay retorna apenas a conclusão histórica e o estado diagnóstico da tentativa atual. Nunca redistribui uma reserva; confirme o resultado pelos controles existentes do host. Um recibo de deriva exige replanejamento na revisão retornada. Em caso de resultado incerto, use `reconcile_step: suspend`; `confirmed_not_run` requer a confirmação externa e encerra a tentativa, sem despachar. Gates e controles de ferramentas continuam no host.

### Recibo da etapa vigente

Consulte os [campos do recibo](../../agent-contracts/references/receipt-step-delta-schema.yaml)
e o [envelope do lifecycle](../../agent-contracts/references/dispatch-envelope-schema.yaml).

O bootstrap do Router precede o registro do workflow. Para Q&A sem pipeline, use
`validate_advisory_receipt`. Após o registro, a leitura `dispatch_query` mantém a
revisão e nunca reserva. Para escolher alternativa autorizada no legado, consulte
com `requested_agent`. No v1, proponha o agente ao `prepare_step` com
`expected_state_revision` quando a resposta original trouxer só candidato. A
alternativa precisa ser vinculada antes da reserva. Uma tentativa preparada já
emitida é usada diretamente, respeitando os gates. Consulta de tentativa ativa e
replay histórico v1 são diagnóstico, sem novo despacho ou molde executável.
Replay legado pode confirmar conclusão e projetar a próxima etapa, sem autorizar
repetição do efeito.

O Router reentra pelo mesmo trace, revisão de pipeline, etapa e capability
efetiva para preparar as fases técnicas nas ferramentas existentes. Em v1,
faz a entrega para a mesma tentativa e atualiza o digest e a revisão de estado.
Isso não inicia novo assessment. Fase `resultado` complementa contexto e recibo
do mesmo especialista após o efeito; o Root não executa novamente a mutação nem
preenche o recibo pelo especialista. A conclusão v1 usa a revisão corrente; o
runtime tolera uma revisão anterior apenas no intervalo de hidratações permitidas
da mesma tentativa, com digest vigente e sem suspensão. Sem evidência ou em
efeito incerto, preserve os controles de bloqueio, retry e reconciliação.

O molde pode marcar uma informação aplicável como pendente. Preencha os dados
observados e preserve os identificadores da etapa. Um `done` exige
`step_delta.plan_conformance` válido, inclusive em leitura. Em `blocked` ou
`failed`, os campos opcionais `block_reason_code` e `block_reason_detail` expressam
declaração e explicação. O runtime mantém separada a decisão de transição;
`failed` legado continua admitindo diagnóstico livre não vazio, sem avançar.


Para `alvo_divergente`, o Root prioriza `block_reason_code` validado e só usa
o prefixo do motivo na forma legada. Encaminha ao Router sem promover
`delegate_declared` a evidência verificada. Um molde de revisão de plano, mutação,
teste pós-execução ou conformidade usa a referência conhecida pelo runtime,
quando disponível, e marca pendência nos demais casos aplicáveis. Na etapa
de materialização, a referência é à entrega DRAFT efetiva; não confirma
aprovação. Em etapa mutativa com condição canônica, se a condição não se aplicar,
use o código `step_delta.condition_not_applicable` indicado no molde e registre
o que foi verificado em `verification_command_output`. Informe `artefato: N/A`
e mantenha ambas as listas vazias. Plano, gate, conformidade e entregas
aplicáveis continuam obrigatórios. Etapa obrigatória não admite esse atalho.

Para Graph-First, acrescente `graph_evidence_ref` ou `graph_evidence` ao delta,
sem combinar as formas. A lista segue a ordem canônica de modos ou projetos.
Em requisito opcional, `graph_skip_reason` comprovadamente aplicável substitui a
evidência. Digests, IDs consumidos e guardas do kernel permanecem obrigatórios
conforme o despacho.
