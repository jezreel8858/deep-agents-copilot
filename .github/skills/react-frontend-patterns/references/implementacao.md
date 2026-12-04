# React Implementation Patterns

**Termos de ativação:** `implementar feature react`, `criar componente react`, `tanstack query zustand`, `tdd react`.

> Esta skill cobre o modo **Implementação**. Para o modo **Advisory**, ver [`react-frontend-patterns`](../SKILL.md).

## Quando NÃO Usar

- Não usar para demandas fora do domínio de `react-implementation-patterns` ou quando outra skill específica cobrir integralmente o escopo.

## Diretrizes e Padrões Canônicos

- Seguir estritamente as regras, invariantes e fluxos descritos nas seções abaixo.

## Quando Usar

- Ao implementar nova feature, componente, hook customizado ou correção de bug em React.
- Ao decidir entre TanStack Query (server state) e Zustand (client/UI state).
- Ao aplicar o workflow TDD estrito (red-green-refactor) em frontend React.

## Como Usar

- Server state: `useQuery`/`useMutation` do TanStack Query; invalide cache com `queryClient.invalidateQueries`.
- Client/UI state: store Zustand leve (`create((set) => ({...}))`), sem boilerplate de actions/reducers.
- Teste vermelho (red) sempre antes da implementação (handoff a test-writer quando aplicável).
- Implemente o mínimo necessário para o teste passar (green); refatore em seguida.
- Rotas novas: registrar no shell de navegação (sidebar/menu) antes de reportar conclusão.

## Checklist

- [ ] Teste vermelho (red) existe e falha antes da implementação.
- [ ] Implementação mínima faz o teste passar (green), sem gold-plating.
- [ ] Server state exclusivamente via TanStack Query; client state exclusivamente via Zustand.
- [ ] Componentes reaproveitam contratos reais de `shared/`/design system (Canonical Sibling First).
- [ ] `get_errors` limpo antes de reportar conclusão.
- [ ] Handoff para `@test-engineer` com contexto React ao final da fase green.

## Referências

- TanStack Query Docs: https://tanstack.com/query/latest
- Zustand Docs: https://zustand.docs.pmnd.rs/
- React Docs — Hooks: https://react.dev/reference/react/hooks
