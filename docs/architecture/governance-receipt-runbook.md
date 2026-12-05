# Governance Receipt — Operação e recuperação

O lifecycle 1 está disponível por opt-in na criação do trace via `assess_execution_profile`. A resposta informa as revisões. O host continua responsável por gates e permissões das ferramentas. O banco local depende de `node:sqlite` no Node do servidor. O caminho legado não exige o módulo.

## Diagnosticar uma etapa

1. Consultar `validate_step_receipt` com `dispatch_query: true` e a revisão do pipeline. Conferir trace, versão e revisão retornados, incluindo binding e Graph-First. O retorno consultivo não adquire uma tentativa.
2. Para uma etapa ainda sem tentativa, chamar `prepare_step: true` com a revisão de estado atual. Reservas simultâneas usam CAS. Em `state_revision_mismatch`, reler o estado. Em `step_attempt_active`, localizar o despacho original e reconciliar o resultado.
3. Enviar o recibo original com `step_attempt_id` e `expected_state_revision`. A resposta distingue conclusão registrada e prontidão atual de próximo despacho. A rejeição por revisão, binding, Graph-First ou digest suspende a progressão.
4. Caso uma ferramenta tenha sido executada durante uma interrupção, obter evidência pelo mecanismo existente do host e concluir a tentativa pelo recibo válido. Se o resultado não puder ser confirmado, manter a etapa suspensa e escalar ao dono do trace.

## Estado e retorno

O estado fica em `.context/governance-receipt/state.sqlite3` por padrão. Para laboratório, `DAC_RECEIPT_STATE_DIR` isola o banco. Preservar o banco e seus arquivos auxiliares. Se estiver corrompido, interromper avanço e recuperar somente um snapshot consistente cuja versão e revisão possam ser confirmadas. Não recriar a tentativa a partir de um receipt incompleto ou de um resultado de mutação incerto.

Em rollback, parar a adesão de traces novos, drenar as tentativas conhecidas e preservar o estado e os recibos auditados. Traces já optados exigem servidor que honre o contrato fixado. Manter esses traces sem progressão se for preciso voltar a um binário incompatível. O caminho legado continua atendendo os traces legados. A autorização de escrita do Gateway e os hooks existentes permanecem com suas respectivas fronteiras.
