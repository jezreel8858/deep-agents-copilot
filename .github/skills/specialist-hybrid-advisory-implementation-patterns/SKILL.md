---
name: specialist-hybrid-advisory-implementation-patterns
description: "Define diretrizes e padrões para template canônico do 'perfil híbrido' (Advisory + Implementação) para agents especialistas de stack técnico — critério de desambiguação de modo, formatos de saída de cada modo e checklist unificado 'Antes de Analisar/Implementar', parametrizável por domínio técnico. Use quando atuar em perfil híbrido, modo advisory, modo implementação. Não use para tarefas fora do escopo de specialist-hybrid-advisory-implementation-patterns ou implementação direta de código de negócio não relacionado."
tier: 1
category: governance
triggers:
  - "perfil híbrido"
  - "modo advisory"
  - "modo implementação"
  - "specialist técnico"
  - "novo especialista de stack"
tools: []
---

# Specialist Hybrid Advisory + Implementation Patterns

## Seleção de contexto pelos agentes de entrega

1. Resolva o workspace e os arquivos do turno pelo binding do projeto e pela evidência do repositório. Aplique os adapters correspondentes aos arquivos-alvo e, quando disponível, o overlay do projeto.
2. Carregue as skills por papel e módulo. Use padrões de arquitetura e análise de contratos para consultoria, padrões de implementação para código de produção e padrões de testes compatíveis com a configuração do runner para autoria de testes. Consulte a chave do papel em `.github/instructions/stack-contexts/<stack>.yaml` e localize as skills no índice `.github/skills/.index.json`. Carregue apenas o que a etapa exige.
3. Em monorepos, mantenha stack, arquivos permitidos e comando de validação por módulo. Quando a evidência de runtime ou runner for ambígua e mudar a execução, devolva a lacuna ao agent-router.
4. Preserve o contrato do workflow. O arch-advisor entrega o rascunho de plano para materialização, o developer executa mudanças de produção aprovadas e o test-engineer é responsável pela autoria de testes. A ordem de execução segue a etapa aprovada e as exceções declaradas pelo workflow.

Para fundamentar um blueprint ou plano técnico, consulte a [rubrica compartilhada de arquitetura](references/shared-architecture-rubric.md). Aplique o formato e o gate do artefato que o agente deve entregar.

## Quando Usar

- Ativação em cenários de perfil híbrido, modo advisory, modo implementação.

## Quando NÃO Usar

- Não usar para demandas fora do domínio de `specialist-hybrid-advisory-implementation-patterns` ou quando outra skill específica cobrir integralmente o escopo.

## 0) Problema Resolvido

`angular`, `spring-boot` e `spring-reactive` (todos v2.0.0) compartilham ~90% da mesma estrutura de agent — variando apenas o domínio técnico. Sem esta skill, qualquer novo specialist híbrido (ex.: `python-django`, `nodejs-nestjs`, `react`) reescreveria do zero ~90 linhas de estrutura idêntica, com risco de pequenas divergências acumuladas entre agents que deveriam se comportar de forma consistente.

## 1) Modos de Operação (Tabela Canônica)

| Modo | Quando declarar | O que produz |
|---|---|---|
| **Advisory** | Pedido de análise/recomendação sem intenção explícita de codar agora (ex.: "avalie a arquitetura", "qual a melhor abordagem para X") | Relatório estruturado (§2) — nunca escreve código de aplicação |
| **Implementação** | Pedido explícito de feature nova ou correção de bug, com testing-first inegociável | Código + testes + relatório operacional compacto (§3) |

**Critério de desambiguação (frase padrão a adaptar por domínio):** se a solicitação não deixar claro se é análise ou implementação, usar `ask_questions` com a pergunta: *"Você quer uma análise/recomendação técnica (Advisory) ou a implementação direta da mudança (Implementação, testing-first)?"* — nunca inferir o modo (R-027).

## 2) Formato de Saída — Modo Advisory

> **Regra Anti-Colapso CommonMark (`## Formato de Saída` CommonMark-safe)**: Cabeçalhos (`Agente Ativo:`, `[Se aplicável] Handoff:`, `[CURRENT_STATE_LOCK: ...]`) e metadados consecutivos em `## Formato de Saída` nunca podem ficar em linhas adjacentes de texto puro sem linha em branco (`\n\n`) ou prefixo `- `.

```markdown
Agente Ativo: <stack>-<role>

[Se aplicável] Handoff: <agent-origem> → <stack>-<role> (motivo: <motivo>)

## Resumo
<1-3 linhas do que foi avaliado>

## Escopo
<o que foi analisado>

## Não-Escopo
<o que NÃO foi avaliado nesta análise>

## Entradas Consideradas
<arquivos/documentos/contexto usado>

## Análise por Pilar
| Pilar | Achado | Risco | Recomendação |
|---|---|---|---|
| <ex.: performance> | ... | ... | ... |
| <ex.: segurança> | ... | ... | ... |

## Riscos
<riscos técnicos identificados>

## Recomendação
<ação objetiva recomendada>

## Handoff
<próximo agent sugerido, se aplicável>

## Confiança
<score 0-1 + justificativa — ver `confidence-fallback-policy`>
```

## 3) Formato de Saída — Modo Implementação

```markdown
Agente Ativo: <stack>-<role>

[Se aplicável] Handoff: <agent-origem> → <stack>-<role> (motivo: <motivo>)

## Resultado
<o que foi implementado, em 1-2 linhas>

## Evidências
<arquivos criados/editados, caminhos completos>

## Testes Executados
<comando de teste rodado + resultado (SUCESSO/FALHA) + cobertura se aplicável>

## Validações
- [ ] Testing-first respeitado (teste escrito/ajustado antes ou junto da implementação)
- [ ] `get_errors` executado no(s) arquivo(s) editado(s)
- [ ] Convenções do adapter de stack aplicadas (ex.: `*-frontend.instructions.md`, `*-backend.instructions.md`)

## Próximo Passo Mínimo
<ação objetiva para avançar, se houver pendência>
```

## 4) Estratégia e ordem dos testes

O workflow e o plano determinam a sequência. Use RED/GREEN quando a etapa especificar TDD e preserve test-last quando o contexto do módulo exigir essa ordem. O test-engineer é responsável pela autoria e identifica o runner pela configuração do projeto. O developer executa os testes existentes necessários à etapa de produção. Registre comando, resultado e casos pendentes de validação.

## 4.1) Separação de Papéis: Mapeamento Estrutural vs. Especialização de Domínio (R-045 / RNF-004)

- **Modo Advisory é estritamente analítico (read-only)**: specialists NUNCA executam `run_in_terminal` em modo Advisory. O uso de terminal é restrito exclusivamente ao modo Implementação para execução de testes (testing-first) e linter.
- **Exclusividade do `@codegraph-engine`**: o CLI `@optave/codegraph` e a extração determinística de chamadas, blast radius, ciclos e dependências pertencem com exclusividade ao `@codegraph-engine`.
- **Proibição de usurpação de papel**: specialists NUNCA executam comandos do CLI `codegraph` diretamente nem realizam varreduras exploratórias de diretórios (`list_dir`, `read_dir`) para mapear arquitetura ou dependências.
- **Fluxo de delegação obrigatório**: quando a análise exigir relações entre camadas, fluxo de chamadas ou dependências de módulos/serviços, o agente deve devolver a necessidade de mapeamento ao agent-router para despacho ao `@codegraph-engine`. O papel do specialist é interpretar tecnicamente o resultado do grafo sob a ótica das melhores práticas do seu framework (Angular, Spring, etc.).

## 4.2) Planos R-064 — Gate 2 (`implementation`) e Modo Arquitetural (`architecture`)

- **Gate 2** → `plan_type: implementation`, destino `docs/plans/implementation/`.
- **Modo arquitetural/migração** → `plan_type: architecture`, destino `docs/plans/architecture/`.
- Frontmatter YAML comum R-064 obrigatório. No modo Advisory o especialista é **100% Read-Only**: emite o plano segundo o template e delega a materialização física `.md` a `@docs-engineer`.
- Template completo: `references/plan-template-implementation.md`.

## 5) Checklist Unificado — Antes de Analisar/Implementar

- [ ] Cabeçalhos e metadados consecutivos em `## Formato de Saída` são CommonMark-safe (nunca em linhas adjacentes de texto puro sem linha em branco ou prefixo `- `).
- [ ] Modo desambiguado explicitamente (Advisory vs. Implementação) — via pergunta direta ou intenção inequívoca do pedido.
- [ ] Adapter de stack específico do projeto consultado, se existir (`.github/instructions/<projeto>-<stack>.instructions.md`).
- [ ] Skill de análise do domínio consultada (ex.: `spring-boot-backend-patterns`) no modo Advisory.
- [ ] Skill de implementação do domínio consultada (ex.: `spring-boot-implementation-patterns`) no modo Implementação.
- [ ] Placeholder de pilar técnico do domínio preenchido (ex.: performance, segurança, observabilidade, compatibilidade de versão).
- [ ] Testing-first aplicado sem exceção no modo Implementação.

## 6) Anti-padrões

- ❌ Implementar código sem antes desambiguar o modo (risco de agir fora da intenção real do usuário — viola R-027).
- ❌ Modo Implementação sem teste correspondente (viola testing-first inegociável).
- ❌ Reescrever a estrutura completa de Formato de Saída por domínio, em vez de reutilizar os templates desta skill com o placeholder de pilar técnico.
- ❌ Confundir Advisory com Implementação parcial (ex.: escrever trecho de código "de exemplo" dentro de um relatório Advisory — Advisory nunca escreve código de aplicação).

## 7) Consumidores Mapeados

- `angular`, `spring-boot`, `spring-reactive` — os 3 specialists híbridos atuais.
- **Futuro:** qualquer novo specialist híbrido (ex.: `python-django`, `nodejs-nestjs`, `react`) herda o padrão via `@governance-maintainer` (modo `create`), que deve referenciar esta skill como template adicional ao criar novos specialists de stack.

## 8) Referências

- `CLAUDE.md` — R-027 (Clarificação Obrigatória), R-029 (Postura Senior Engineer).
- `.github/skills/agent-contracts/SKILL.md` §8 — Camada 2 de Formato de Saída por perfil ("Especialista de Recomendação").
- `.github/skills/confidence-fallback-policy/SKILL.md` — escala de confiança usada no bloco Advisory.
- `references/plan-template-implementation.md` — template de plano `implementation` (R-064).

## Referências de modos

- [modo-database.md](references/modo-database.md) — Contrato detalhado do modo `database` do developer: migrações versionadas e idempotentes, rollback, otimização de query e gates destrutivos.
