# Evidência e verificação por stack

Use a coluna fonte para confirmar contexto antes de escolher a prática do módulo. Um lockfile informa a versão resolvida. A instalação e o resultado observado exigem evidências próprias. Em conflito, mantenha a operação no subconjunto compatível ou bloqueie se ela depender da versão.

| Stack | Fonte e decisão | Verificação concreta e antipadrão |
| --- | --- | --- |
| Angular | Valide pacote, lock e builder em angular.json antes de adotar APIs de signals ou execução zoneless. Reutilize as referências Angular e backend/frontend do módulo. | Rode o runner do builder com teste de ciclo de vida e limpeza. Evite inferir versão pelo nome de uma instruction. |
| React | Valide pacote instalado do workspace, atividades do efeito e fronteira de renderização. Siga a skill React e as referências do runner. | Teste montagem, atualização e desmontagem quando há efeito. Evite copiar setup de test runner de outro workspace. |
| Spring Boot | Use BOM/parent, dependências, versão do Java e plugins do build. Prefira transação existente a introduzir fronteira desnecessária. | Verifique contrato REST e persistência dentro do módulo. Evite declarar JPA ou Jakarta sem evidência. |
| WebFlux | Confirme o starter e as APIs realmente reativas. Mantenha operações bloqueantes em fronteira explicitamente governada. | Cubra cancelamento, backpressure ou timeout quando relevantes. Evite bloquear a thread de evento. |
| Python | Confirme pyproject, lock, versão do intérprete e runner. Aplique tipagem ou async compatíveis com o mínimo contratado. | Reproduza no runner selecionado e verifique fechamento/cancelamento de recursos. Evite tomar versão de um ambiente global como a do módulo. |
| EJB | Compare dependência javax/jakarta, configuração de container e semântica de transação. | Verifique lookup, transação e concorrência no container de teste. Evite trocar namespace sem compatibilidade do servidor. |
| Struts | Confirme versão, action/interceptor e mapeamento antes de usar extensão do framework. | Teste roteamento, validação e rejeição de parâmetros indevidos. Evite embutir regra do domínio na action. |
| Database | Identifique dialeto e ferramenta de migração pela configuração. Verifique versão do servidor por evidência autorizada quando a decisão depender dela. | Execute migração e rollback/roll-forward em fixture. Evite assumir que SQL ou estratégia de lock se comporta igual em todos os bancos. |
