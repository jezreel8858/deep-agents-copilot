# Decisões e verificação de uma mudança de produção

1. Extraia o contrato observável e uma tabela de entrada → saída → efeito. Inclua o caminho normal, estados inválidos e falhas de dependência. Identifique quem observa cada efeito antes de mudar API, persistência ou comportamento.
2. Escolha a menor superfície que satisfaça os casos. Aplique SRP quando a mesma unidade tem motivos independentes para mudar. Extraia uma interface apenas se houver dois usos concretos, um limite externo ou um teste que precise de isolamento. Prefira composição de comportamentos independentes a herança que altera invariantes. Elimine duplicação quando as duas regras devem evoluir juntas.
3. Modele nulabilidade e validação na fronteira. Use tipos distintos para estados que o consumidor precisa distinguir. Preserve causa de exceções e autorização. Evite devolver sucesso quando um efeito falhar ou logar dados confidenciais. Use a política de segurança vigente para mudanças no limite de confiança.
4. Para concorrência, escreva a invariante antes do lock, transação ou retry. Verifique corrida entre duas operações e o que ocorre se o processo cair após persistir e antes de responder. Defina idempotência no limite que aceita repetição. Feche conexões, streams e tarefas canceladas. Meça antes de otimizar hot paths.
5. Caracterize o comportamento existente antes de refatorar e divida mudanças por unidade reversível. Compare a compatibilidade da versão instalada com as APIs usadas. Se só existir requisito declarado, mantenha o código no denominador comum ou peça evidência da versão. Observe consumidores antigos.
6. Leia o diff procurando branches sem chamada real, helpers sem segundo uso, comentários que apenas repetem código, fallbacks silenciosos, cópia de antipadrão e APIs não confirmadas. Para cada arquivo alterado, relacione um requisito e uma verificação.

**Exemplo.** Ao adicionar retry a uma gravação, use a chave de idempotência que o serviço já aceita e verifique duas requisições com a mesma chave. Repetir a chamada inteira após timeout sem verificar o contrato pode duplicar a gravação. Teste a exceção e o efeito persistido em uma fixture.

Para riscos específicos, consulte [segurança](../../security-review-patterns/SKILL.md), [performance](../../performance-engineering-patterns/SKILL.md) e [verificação](../../verification-before-completion/SKILL.md).
