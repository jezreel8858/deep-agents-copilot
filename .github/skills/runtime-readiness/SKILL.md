---
name: runtime-readiness
description: "Use quando verificar pré-requisitos locais antes de testes, SCA ou migração. Emite recibo de arquivos, executáveis e portas em loopback. Não use para instalar dependências, iniciar serviços ou aprovar a execução."
tier: 2
category: testing
triggers:
  - prontidão do ambiente
  - validar runtime antes de testar
  - verificar pré-requisitos locais
tools: []
---
# Prontidão do ambiente de execução

## Quando Usar

O workflow ou adapter declara um requisito local para reprodução, testes, SCA ou migração.

## Quando NÃO Usar

Instalação, limpeza, montagem de serviços e mudanças de ambiente exigem a etapa e a autorização próprias.

## Diretrizes

Identifique no adapter, manifesto e workflow quais pré-requisitos são necessários para o módulo. Use a etapa autorizada para chamar `python -m tools.runtime_readiness --root <modulo> --file <manifesto> --executable <runner> --listen-local <porta>` via context-mode. Inclua cada argumento somente quando o requisito estiver comprovado no projeto. Portas são TCP em loopback IPv4.

O comando devolve um recibo JSON com status, verificações e hash do conjunto de resultados. `PASS` confirma somente os pré-requisitos declarados. Porta aberta confirma conectividade, sem identificar protocolo ou saúde da aplicação. `FAIL` registra requisito indisponível. `INVALID` indica que a coleta precisa ser corrigida. Inclua o recibo no parecer e aplique a regra de bloqueio do workflow. Nenhum resultado substitui testes, SCA, build, verificação de integridade de dependências ou aprovação humana.

## Checklist

- [ ] O módulo e cada pré-requisito vieram do workflow, do manifesto ou do adapter.
- [ ] O parecer inclui o recibo e a regra de avanço da etapa.
- [ ] Os testes, a SCA e as aprovações continuam nas suas etapas.

## Referências

- [Contrato do verificador](../../agents/runtime-verifier.agent.md)
- [Receitas de execução](../embedded-runtime-governance/SKILL.md)
