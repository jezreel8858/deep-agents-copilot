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

## Rastreabilidade da revisão do PR #114

Os testes abaixo são evidência de comportamento nos caminhos exercitados. Os itens parciais mantêm os critérios do plano aprovado.

| Requisito | Microtarefa | Implementação | Teste ou evidência | Estado |
| --- | --- | --- | --- | --- |
| Saída sanitizada | T-01 | `tools/benchmarks/governance_receipt.py`, schema numérico de amostras | `test_benchmark_record_keeps_only_sanitized_metrics` | Implementada |
| Referência, corpus e tempo total | T-02 | Harness stdio e lifecycle, fixtures de perfil, registry, módulo, fases, concorrência, replanejamento e retomada | Relatório de benchmark e smoke stdio | Parcial. Faltam o custo isolado de hooks, tokens observáveis por host e a cobertura de um ciclo estrutural Graph-First com prova positiva em todos os ambientes. |
| Candidato inicial e molde | T-03 | `receipt_mcp.js`, avaliação com opt-in e reserva quando elegível | `test_initial_handoff_and_complete_omit_intermediate_preparation` | Implementada |
| Próximo despacho | T-04 | `receipt_mcp.js`, conclusão original devolve preparo ou candidato | O mesmo teste verifica a segunda etapa sem consulta intermediária. | Implementada |
| Negociação e identidade | T-05a | Ferramentas existentes do MCP, envelope versionado e documentação do Router | `test_lifecycle_negotiation`, `test_lifecycle_uses_same_public_tools_without_sqlite` | Implementada |
| Pré-condições e riscos | T-05b | Graph-First, binding, fase, lock de risco preservado após deriva e gate do host | Testes Graph-First e `test_lifecycle_drift_replan_preserves_completed_steps_and_uses_cas` | Parcial. A homologação v1 de todos os perfis e caminhos mutativos permanece pendente. |
| Migração e wrappers | T-05c | Serde por versão em `receipt_mcp.js`; v1 exige tentativa e revisão | Testes de legado sem SQLite, downgrade, replay, capacidade e restart | Parcial. Falta ensaio de rollback com recuperação de snapshot em todas as plataformas. |
| Conclusão, deriva e reconciliação | T-06 | CAS, suspensão/reconciliação e histórico separado de projeção | Testes lifecycle de deriva, bloqueio, falha, CAS concorrente e replay | Implementada |
| Gateway e autorização de escrita | T-07 | `session_store.py` rejeita dispatch obsoleto, trace ou workflow trocado. Guarda write revision por sessão e invalida autorização da etapa encerrada. `governance_pipeline.py` continua compilando e revalidando a sessão local sem usar a autoridade MCP. | `test_graph_receipt_can_only_consume_the_current_dispatch_once`, `test_write_revision_is_single_use_bound_to_project_and_checkpoint`, reabertura do store e suíte do pipeline | Implementada |
| Comparar A e B | T-08a | Ferramentas de benchmark, probe de subprocessos/SQLite, comparação de revisão | Relatório de benchmark e `test_runtime_bundles_initial_lifecycle_assessment` | Parcial. Amostras direcionadas, sem confirmação de metas em toda a matriz. |
| Worker | T-08b | ADR mantém worker condicionado a evidência adicional | Nenhum worker selecionado | Condicional não selecionada |
| ADR quantitativa | T-08c | ADR de runtime e benchmark de referência | Relatório local, com limitações da amostra | Parcial. Seleção definitiva para rollout depende do corpus integral. |
| Cache e invalidação | T-09 | Projeção pura e cache técnico por tentativa/módulo/fase, manifesto v1 com dependências locais e revalidação de conteúdo | Teste de contexto preparado com mudança e restauração do lockfile; resumo do benchmark | Parcial. A revalidação por fase e tentativa foi provada no recorte testado; falta medir reutilização e invalidação na matriz integral. |
| Entrega de skills | T-10 | `stack_context.py` e `receipt_mcp.js` vinculam digests à tentativa; o SDK registra submissão efetiva ao SDK separada de consumo pelo especialista | Teste parametrizado de fases v1, revisão anterior ao preparo técnico e manifesto alterado; suíte do SDK | Parcial. Em IDE o MCP prova preparação, e o SDK prova submissão à sessão; consumo do especialista não é afirmado. Falta homologação de todas as fases nos hosts. |
| Persistência e CAS | T-11a | SQLite local e envelope persistido; restauração de tentativa e suspensão | Testes de banco inválido, contenção, restart e preservação de etapas concluídas | Parcial. Sem ensaio de perda de energia e verificação de durabilidade nos filesystems de todos os hosts. |
| Retenção e saturação | T-11b | Limites por banco, quantidade de traces e registro; expiração só para concluídos | `test_lifecycle_capacity_preserves_active_state_and_expired_trace_stays_closed`, `test_lifecycle_rejects_write_above_per_trace_budget` | Parcial. A medição de crescimento sob carga prolongada segue pendente. |
| Superfície e legado | T-11c | Novas variantes nas mesmas ferramentas MCP; opt-in explícito | Tools/list via `_mcp`, testes de fallback, contrato root/router e suíte antiga | Implementada |
| Relatório, matriz e CI | T-12 | Benchmark, ADR, runbook e esta matriz | Governance Sync, Actions do PR e evidências descritas nos itens acima | Parcial enquanto o corpus e os requisitos obrigatórios sem evidência estiverem pendentes. |

## Complemento do commit 5169c51

Em FAST mutativo, `profile_recheck_required` impede reserva automática e prepara a reconferência no trace e revisão atuais, inclusive quando a primeira etapa é somente leitura. `prepare_step` também rejeita enquanto a reconferência estiver pendente. Uma tentativa ativa continua impedindo reavaliação irrestrita. Reconcilie antes de recalcular perfil ou replanejar diante de fato novo.

Trace nativo v1 tem prefixo próprio; o v1 originado por binding registrado conserva sua identidade e recebe um marcador v1 separado. Marcador antigo de início, sem identificação de versão, continua suficiente para recusar reabertura, mas a leitura legada ignora o SQLite. Para recuperar um binding v1 antigo sem marcador específico, faça uma operação explicitamente v1: o MCP só registra a versão após verificar a linha persistida. Banco indisponível ou corrompido mantém o trace v1 bloqueado sem fallback para legado.

Se o lockfile ou manifesto mudou dentro da etapa, revalide os manifests. Reidrate as fases afetadas na mesma tentativa e use no receipt o digest atual já conferido. Os digests superados permanecem como histórico; o MCP não autoriza repetir efeitos da etapa. Se binding, plano, gate ou escopo deixarem de ser válidos, use a reconciliação e o replanejamento existentes.

| Finding residual | Microtarefa | Evidência | Estado |
| --- | --- | --- | --- |
| B01, reserva FAST | T-03, T-05a/b e T-10 | `test_fast_mutative_profile_is_rechecked_before_initial_reservation`, parametrização FAST consultivo, STANDARD e STRICT; promoção com risco novo | Corrigido no contrato e nos testes |
| H01, latência de conclusão | T-02, T-06 e T-08 | A/B com a referência original e o commit revisado, medição de subprocessos e decomposição instrumentada, smoke das transições | Parcial: budgets e corpus integral de produção ainda sem evidência |
| H02, alteração sem reversão | T-09 e T-10 | O teste de contexto vinculado mantém o lockfile alterado, descarta o digest antigo, reidrata na mesma tentativa e conclui com revisão coerente | Correção testada no fixture v1; faltam evidências de uma mudança aprovada em etapa mutativa nos hosts reais |
| H03, isolamento de versão | T-05c e T-11 | Restart e eviction do legado sem carregar SQLite; consulta de trace v1 vinculado a projeto a partir de outro processo; casos de corrupção, indisponibilidade e downgrade | Corrigido no recorte testado |
