# Governance Receipt — Operação e recuperação

O lifecycle 1 está disponível por opt-in na criação do trace via `assess_execution_profile`. A resposta informa as revisões. O host continua responsável por gates e permissões das ferramentas. O banco local depende de `node:sqlite` no Node do servidor. O caminho legado não exige o módulo.

## Diagnosticar uma etapa

1. Consultar `validate_step_receipt` com `dispatch_query: true` e a revisão do pipeline. Conferir trace, versão e revisão retornados, incluindo binding e Graph-First. O retorno consultivo não adquire uma tentativa.
2. Para uma etapa ainda sem tentativa, chamar `prepare_step: true` com a revisão de estado atual. Reservas simultâneas usam CAS. Em `state_revision_mismatch`, reler o estado. Em `step_attempt_active` ou `reconciliation_required`, localizar o despacho original e reconciliar o resultado. Nunca redistribuir a partir de uma consulta ou replay.
3. Enviar o recibo original com `step_attempt_id` e `expected_state_revision`. A resposta distingue conclusão registrada e prontidão atual de próximo despacho. A rejeição por revisão, binding, Graph-First ou digest suspende a progressão.
4. Em deriva, enviar o receipt antes de replanejar o mesmo trace com a revisão devolvida pelo MCP. A tentativa anterior permanece no histórico, o lock de execução é revogado e o risco confirmado é preservado.
5. Se o resultado não puder ser confirmado, chamar `reconcile_step: suspend` com a tentativa e revisão correntes. Um receipt válido ainda pode concluir a tentativa original. Usar `confirmed_not_run` com `confirmation_ref` somente após confirmação externa do host ou do mantenedor. A referência registra a confirmação; ela não comprova efeito por si só. A transição encerra a tentativa sem delegar.
6. Hidratar cada fase v1 com `step_attempt_id`. O resolver devolve a revisão atual e a procedência preparada. O MCP revalida os manifests na conclusão e tolera a revisão da reserva somente se as alterações intermediárias forem hidratações da mesma tentativa. Se binding, módulo ou dependência mudar, reidratar as fases exigidas.

## Estado e retorno

O estado fica em `.context/governance-receipt/state.sqlite3` por padrão. Para laboratório, `DAC_RECEIPT_STATE_DIR` isola o banco. Preservar o banco e seus arquivos auxiliares. Se estiver corrompido, interromper avanço e recuperar somente um snapshot consistente cuja versão e revisão possam ser confirmadas. Não recriar a tentativa a partir de um receipt incompleto ou de um resultado de mutação incerto.

Em rollback, parar a adesão de traces novos, drenar as tentativas conhecidas e preservar o estado e os recibos auditados. Traces já optados exigem servidor que honre o contrato fixado. Manter esses traces sem progressão se for preciso voltar a um binário incompatível. O caminho legado continua atendendo os traces legados. A autorização de escrita do Gateway e os hooks existentes permanecem com suas respectivas fronteiras.


### Recuperar uma conclusão após perda de resposta

No lifecycle v1, consulte o trace e mantenha o `step_attempt_id` original. Se o host já enviou a conclusão, reenvie o receipt original com a identidade da etapa e a revisão usada na submissão. Um replay histórico retorna `replayed: true` e deixa a revisão, a tentativa e o histórico intactos. Consulte a projeção atual antes de pedir a próxima reserva. O legado mantém replay no contexto do próprio processo e segue o envelope legado.

Use o texto original de receipts históricos cujo veredito continha escapes Unicode. A normalização cobre escapes Unicode no veredito em prosa e conserva barras literais. Identidade, modo, território e demais campos do receipt conservam sua interpretação. Em `receipt_replay_conflict`, recupere o conteúdo original. A rejeição de um replay não autoriza repetir a ferramenta.

Se a consulta devolver `reconciliation_required` e o efeito continuar incerto, conserve a tentativa suspensa. Confirme no host responsável se a ferramenta chegou a executar. Somente uma confirmação de que a ação não rodou autoriza a transição `confirmed_not_run`, conforme o procedimento acima. Um relatório do delegado pode orientar a investigação nos limites da autoridade do host.

Quando o Gateway recebe YAML de receipt com veredito duplicado, ele descarta o receipt e mantém a etapa. Corrija o envelope antes de reenviar. Se a escrita foi recusada pelo Gateway padrão, siga o diagnóstico do próprio host e a limitação de escrita registrada na Entrega 1.

## Rastreabilidade da revisão do PR #114

Os testes abaixo são evidência de comportamento nos caminhos exercitados. Os itens parciais mantêm os critérios do plano aprovado.

| Requisito | Microtarefa | Implementação | Teste ou evidência | Estado |
| --- | --- | --- | --- | --- |
| Saída sanitizada | T-01 | `tools/benchmarks/governance_receipt.py`, schema numérico de amostras | `test_benchmark_record_keeps_only_sanitized_metrics` | Implementada |
| Referência, corpus e tempo total | T-02 | Harness stdio e lifecycle, fixtures de perfil, registry, módulo, fases, concorrência, replanejamento e retomada | `--corpus startup` (100 processos por lado); `--corpus assessments --fixture advisory` (500 por lado); `--corpus hooks` e `test_lifecycle_preserves_native_graph_evidence_after_rejected_scope_and_restart` | Parcial. Consultivo e cold reproduzidos. Grafo nativo conclui com prova no escopo e rejeita prova de outro alvo. P99 frio excedeu o teto. Faltam corpus de carga Graph-First, tempos e tokens dos hosts e a matriz integral de regimes. |
| Candidato inicial e molde | T-03 | `receipt_mcp.js`, avaliação com opt-in e reserva quando elegível | `test_initial_handoff_and_complete_omit_intermediate_preparation` | Implementada |
| Próximo despacho | T-04 | `receipt_mcp.js`, conclusão original devolve preparo ou candidato | O mesmo teste verifica a segunda etapa sem consulta intermediária. | Implementada |
| Negociação e identidade | T-05a | Ferramentas existentes do MCP, envelope versionado e documentação do Router | `test_lifecycle_negotiation`, `test_lifecycle_uses_same_public_tools_without_sqlite` | Implementada |
| Pré-condições e riscos | T-05b | Graph-First, binding, fase, lock de risco preservado após deriva e gate do host | `test_lifecycle_preserves_native_graph_evidence_after_rejected_scope_and_restart`, `test_lifecycle_drift_replan_preserves_completed_steps_and_uses_cas` e `test_approved_dependency_manifest_and_lockfile_changes_remain_on_disk` | Parcial. Windows cobriu prova real com escopo correto e incorreto, replanejamento e Stop hook com mudança aprovada intacta. Matriz v1 de perfis e mutações nos clientes reais pendente. |
| Migração e wrappers | T-05c | Serde por versão em `receipt_mcp.js`; v1 exige tentativa e revisão | `test_lifecycle_uses_same_public_tools_without_sqlite` e `test_lifecycle_rollback_compatible_snapshot_retains_cas_and_completed_history` | Parcial. Restauração compatível em Windows preserva CAS, rejeita revisão velha, devolve replay diagnóstico e permite completar a tentativa restaurada. Faltam rollback e paridade em todos os hosts. |
| Conclusão, deriva e reconciliação | T-06 | CAS, suspensão/reconciliação e histórico separado de projeção | Testes lifecycle de deriva, bloqueio, falha, CAS concorrente e replay | Implementada |
| Gateway e autorização de escrita | T-07 | `session_store.py` rejeita dispatch obsoleto, trace ou workflow trocado. Guarda write revision por sessão e invalida autorização da etapa encerrada. `governance_pipeline.py` continua compilando e revalidando a sessão local sem usar a autoridade MCP. | `test_graph_receipt_can_only_consume_the_current_dispatch_once`, `test_write_revision_is_single_use_bound_to_project_and_checkpoint`, reabertura do store e suíte do pipeline | Implementada |
| Comparar A e B | T-08a | Ferramentas de benchmark, probe de subprocessos/SQLite, comparação de revisão | Benchmark por lotes emparelhados contra `16ae39b` e `test_runtime_bundles_initial_lifecycle_assessment` | Parcial. Throughput consultivo 104,4% da referência. P99 frio +73,9% frente ao teto de +10%. Corpus completo e causa da cauda pendentes. |
| Worker | T-08b | ADR mantém worker condicionado a evidência adicional | Nenhum worker selecionado | Condicional não selecionada |
| ADR quantitativa | T-08c | ADR de runtime e benchmark de referência | Curva fria e série consultiva registradas no benchmark | B mantida na implementação. Cutover pendente. Não houve evidência para selecionar C. |
| Cache e invalidação | T-09 | Projeção pura e cache técnico por tentativa/módulo/fase, manifesto v1 com dependências locais e revalidação de conteúdo | `test_mcp_requires_prepared_technical_context_for_the_bound_dispatch` e `--corpus technical-phases` | Parcial. A mudança de lockfile gerou novo digest e a tentativa reaproveitou as fases reidratadas no fixture de dois módulos. Budgets de cache por regime e host pendentes. |
| Entrega de skills | T-10 | `stack_context.py` e `receipt_mcp.js` vinculam digests à tentativa; o SDK registra submissão efetiva ao SDK separada de consumo pelo especialista | `test_mcp_requires_prepared_technical_context_for_the_bound_dispatch`, teste mutativo do Stop hook e suíte do SDK | Parcial. Reidratação e conclusão v1 no fixture, mudança mutativa legítima no Stop hook, submissão observada no SDK. Falta homologar o ciclo integrado dos clientes. Consumo de skills pelo especialista depende de evidência do host. |
| Persistência e CAS | T-11a | SQLite local e envelope persistido; restauração de tentativa e suspensão | `test_lifecycle_rollback_compatible_snapshot_retains_cas_and_completed_history`, teste de CAS concorrente e testes de banco inválido | Parcial. Recuperação do snapshot preserva etapa concluída e revisão ativa. Falta ensaio de interrupção física e validação de durabilidade nos demais filesystems. |
| Retenção e saturação | T-11b | Limites por banco, quantidade de traces e registro; expiração só para concluídos | `test_lifecycle_capacity_preserves_active_state_and_expired_trace_stays_closed`, `test_lifecycle_rejects_write_above_per_trace_budget` | Parcial. Casos de capacidade e expiração preservam traces ativos e impedem reabrir encerrados. Medição sob carga prolongada pendente. |
| Superfície e legado | T-11c | Novas variantes nas mesmas ferramentas MCP; opt-in explícito | Tools/list via `_mcp`, testes de fallback, contrato root/router e suíte antiga | Implementada |
| Relatório, matriz e CI | T-12 | Benchmark, ADR, runbook e esta matriz | Governance Sync, Actions do PR e evidências descritas nos itens acima | Parcial. Documentação e comandos de reprodução atualizados. A autorização do cutover depende dos resultados restantes do plano. |

## Complemento do commit 5169c51

Em FAST mutativo, `profile_recheck_required` impede reserva automática e prepara a reconferência no trace e revisão atuais, inclusive quando a primeira etapa é somente leitura. `prepare_step` também rejeita enquanto a reconferência estiver pendente. Uma tentativa ativa continua impedindo reavaliação irrestrita. Reconcilie antes de recalcular perfil ou replanejar diante de fato novo.

Trace nativo v1 tem prefixo próprio; o v1 originado por binding registrado conserva sua identidade e recebe um marcador v1 separado. Marcador antigo de início, sem identificação de versão, continua suficiente para recusar reabertura, mas a leitura legada ignora o SQLite. Para recuperar um binding v1 antigo sem marcador específico, faça uma operação explicitamente v1: o MCP só registra a versão após verificar a linha persistida. Banco indisponível ou corrompido mantém o trace v1 bloqueado sem fallback para legado.

Se o lockfile ou manifesto mudou dentro da etapa, revalide os manifests. Reidrate as fases afetadas na mesma tentativa e use no receipt o digest atual já conferido. Os digests superados permanecem como histórico; o MCP não autoriza repetir efeitos da etapa. Se binding, plano, gate ou escopo deixarem de ser válidos, use a reconciliação e o replanejamento existentes.

| Finding residual | Microtarefa | Evidência | Estado |
| --- | --- | --- | --- |
| B01, reserva FAST | T-03, T-05a/b e T-10 | `test_fast_mutative_profile_is_rechecked_before_initial_reservation`, parametrização FAST consultivo, STANDARD e STRICT; promoção com risco novo | Corrigido no contrato e nos testes |
| H01, latência de conclusão | T-02, T-06 e T-08 | A/B com a referência original e o candidato. Consultivo aquecido atingiu throughput, p95 frio dentro do teto e p99 frio fora dele. Primeiro par ordinário de 100 workflows registrou 5 → 3 chamadas por workflow e p95 de Complete final de 1158,5 → 617,2 ms | Parcial. Faltam repetições do ordinário, controle separado de probe e ordem na cauda fria e outros budgets |
| H02, alteração sem reversão | T-09 e T-10 | Contexto v1 reidrata na mesma tentativa com o lockfile alterado. Stop hook aprova as duas mudanças no escopo e bloqueia com alteração adicional fora do plano | Correção homologada no fixture v1 e no hook isolado em Windows. Homologação integrada nos clientes reais pendente |
| H03, isolamento de versão | T-05c e T-11 | Legado em restart sem SQLite e trace v1 registrado após nova invocação. Snapshot compatível mantém revisão, CAS e replay de conclusão histórica | Corrigido nos contratos exercitados. Rollback nos outros hosts pendente |

## Reprodução funcional do fechamento

```powershell
python -B -m pytest -q -n0 tests/operational_flow/test_stop_hook_receipt_validator.py -k "approved_dependency_manifest or rollback_compatible_snapshot or preserves_native_graph_evidence or requires_prepared_technical_context or lifecycle_capacity"
```

A prova Graph-First exige CodeGraph nativo instalado e `node:sqlite`. O teste registra um projeto temporário, produz referências para dois alvos distintos e reinvoca o MCP para verificar o efeito sobre o mesmo trace. Verificar se o teste executou ou foi marcado como skip no ambiente considerado. Para rollback de operação, usar snapshot consistente e compatível com o último estado confirmado, preservar os marcadores de versão e reconciliar tentativas antes de retomar efeitos. A restauração testada conserva a revisão confirmada. Recusar a retomada se não puder comprovar a correspondência do snapshot com essa revisão.

A matriz registra separadamente a implementação e a evidência observada. Os limites de desempenho, paridade de hosts e autorização de cutover continuam definidos no plano aprovado e no [benchmark](governance-receipt-baseline.md#campanha-de-fechamento-do-pr-114).
