---
name: technical-context-resolution
description: "Resolver contexto por módulo, aplicar skills por fase e reidratar evidências em runtimes interativos e headless. Use quando o papel precisa confirmar módulo, fase ou reidratação. Não use quando o pedido não depende de contexto técnico."
triggers: ["Resolver contexto por módulo"]
---

# technical-context-resolution

## Quando Usar

- Use quando o papel precisa confirmar módulo, fase ou reidratação.

## Quando NÃO Usar

- Não use quando o pedido não depende de contexto técnico.

## Diretrizes — Resolução e ativação


1. Confirme raiz, binding, módulo e escopo aprovado. Consuma o handoff e a evidência Graph-First fornecida pela rota autorizada.
2. Consulte o manifesto da stack, lockfile, build e configuração de testes do módulo. Diferencie requisito declarado de versão instalada; não use extensão de arquivo como evidência de framework. Resolva conflitos ou encaminhe ao router.
3. Carregue as skills obrigatórias da fase em `skill_phases` do catálogo. As skills de modo e stack devem ser selecionadas pela necessidade demonstrada. Use as instructions do manifesto aplicável; carregue referências sob demanda.
4. Confirme a entrega ao destinatário pela leitura autorizada ou pelo evento observável do host. Registre referência e escopo no handoff/receipt existente. Uma seleção ainda pode estar sem carga. Compare execução e verificação separadamente.
5. Em mudança de módulo, versão, runner, retomada ou compactação, revalide o escopo antes de reaproveitar provas. Siga Context Hydration e seu circuit breaker. Em host interativo sem runner, use leitura explícita dos arquivos canônicos. Bloqueie ação dependente sem requisito, evidência ou capacidade autorizada.

[Segurança](../agent-safety-guardrails/SKILL.md) · [Contratos](../agent-contracts/SKILL.md) · [Templates históricos](../specialist-hybrid-advisory-implementation-patterns/references/plan-template-implementation.md)

## Checklist

- [ ] Confirme a prova de entrega e o escopo da fase.

## Referências

- [Procedimento detalhado](references/verificacao-por-stack.md)

- [Procedimento relacionado](../agent-contracts/SKILL.md)

Para carga explícita no MCP, o consumidor pode usar `load_required: true` na fase corrente. O resultado retorna artefatos L1 e L2 obrigatórios para a operação e instructions do módulo, com conteúdo e SHA-256 dentro do limite de fase. Use o evento de entrega no consumidor como evidência e registre apenas referências e hashes na trilha. Quando a leitura ultrapassar o limite, aplique o fallback canônico proporcional ou bloqueie a dependência.
