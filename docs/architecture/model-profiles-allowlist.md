# Arquitetura Técnica — Perfis de Modelos e Allowlist (D4')

Este documento descreve as decisões de arquitetura e o modelo formal de dados para o sistema de controle de custo de modelos de LLM em agents e prompts.

---

## 1. Contexto e Decisão Central (D4')

O repositório padroniza modelos nos frontmatters de `.github/agents/**/*.agent.md` e `.github/prompts/**/*.prompt.md`. Para suportar o controle de custo em ambientes locais sem degradar a estabilidade nem criar dependência de extensões exclusivas de uma única IDE:
- **Decisão D4':** Modificação **in-place visível no clone local**, restrita estritamente à linha `model:`.
- **Reversibilidade:** T2 com restore determinístico por linha baseado no hash do blob de HEAD (`git show HEAD:<path>`).
- **Alternativas descartadas:**
  - *skip-worktree:* Rejeitada por mascarar drifts, quebrar o `git stash` e inviabilizar pulls limpos.
  - *Diretórios de usuário exclusivos:* Rejeitada por falta de paridade entre VS Code, JetBrains e Copilot CLI.

---

## 2. Camadas de Resolução de Modelo (D2 e Precedência)

A resolução de modelo para qualquer agent ou prompt obedece à seguinte ordem estrita de precedência:
```text
agents / prompts (override explícito)
        │
        ▼
tiers (tier_map de model-profiles.yaml)
        │
        ▼
extends (herança de perfil base)
        │
        ▼
default (perfil padrão canônico)
```

- **Detecção de Ciclos:** Qualquer herança circular em `extends` é detectada de forma determinística antes de qualquer aplicação.
- **Validação de Chaves:** Chaves duplicadas em arquivos YAML disparam erro imediato no loader (`safe_load_yaml_unique`).

---

## 3. Hierarquia de Custo (D6)

- Em qualquer grafo de delegação derivado de `routing-graph.yaml`, um subagente não pode utilizar um modelo com custo superior ao do agente pai.
- Rebaixamentos nos perfis `balanceado` ou `economico` propagam-se em cascata para os roteadores e orquestradores quando aplicável, respeitando `model_exception_reason`.

---

## 4. Allowlist de Modelos em 3 Camadas (D8)

1. **Allowlist Estática Versionada (`model-allowlist.yaml`):** Fonte canônica declarativa contendo o catálogo de modelos homologados, provedores, faixas de custo (`cost_rank`) e flag `pinnable`.
2. **Job Agendado de Atualização (`.github/workflows/model-allowlist-refresh.yml`):** Execução periódica (cron semanal / dispatch manual) para verificar aposentadorias (`retirement_date`) e atualizações de catálogo.
3. **Auditoria de Frescor:** Modelos cujo `verified_at` exceda 30 dias acionam avisos na suíte de testes de governança, garantindo manutenção contínua sem quebrar builds.

---

## 5. Garantias de Integridade e Proteção contra Vazamento

- **Proteção do Catálogo Canônico:** `catalog.yaml` e `routing-graph.yaml` nunca são modificados pelo sistema de perfis locais.
- **Pre-commit Guard:** `.githooks/pre-commit` impede commits de arquivos staged contendo linhas `model:` divergentes do default ou com perfil ativo.
- **CI Parity Guard:** O workflow `routing-quality-gate.yml` executa os testes de paridade (`test_model_profiles_parity.py`) e allowlist (`test_model_allowlist_governance.py`) em todo PR e push.

---

## 6. Estrutura de Tiers e Catálogo de Perfis

O mapeamento de agentes e prompts para tiers de custo (`tier_map` em `model-profiles.yaml`) é estruturado em 7 camadas funcionais:

| Tier | Finalidade / Escopo | Modelo no Perfil `default` |
|---|---|---|
| `premium` | Raciocínio profundo, arquitetura e debug complexo (`arch-advisor` (modo `solution`), `debugger`) | `Claude Opus 5.5` |
| `orchestration` | Roteamento transversal, orquestração e implementação (`*-router`, `prompt:implement`) | `Claude Sonnet 5.5` |
| `standard` | Planejamento, especialistas de domínio e pesquisa profunda | `Claude Sonnet 5.5` |
| `execution` | Implementação, testes, documentação e operação | `MAI Code 2` |
| `light` | Revisão e validação leves, templates de agent e prompts analíticos | `Gemini 4 Hydrogen` |
| `utility` | Automações mecânicas, gestão de contexto de sessão e templates de prompt | `Gemini 4 Hydrogen` |
| `stack-arch` | Consultores de arquitetura especializados por stack (`*-arch-advisor`) | `Claude Sonnet 5.5` |
| `stack-squad` | Desenvolvedores e engenheiros de teste por stack (`*-developer`, `*-test-engineer`) | `Gemini 4 Carbon` |

### Perfis Canônicos Homologados
- **`default`:** Perfil canônico de máxima fidelidade técnica, espelhado diretamente nos frontmatters de todos os agents e prompts.
- **`balanceado`:** Otimização intermediária (`extends: default`), substituindo `Claude Opus 5.5` por `Claude Sonnet 5.5` no tier `premium`, usando `Gemini 4 Hydrogen` em `debugger` (modo `triage`) e herdando execução e revisão do `default`.
- **`economico`:** Modo de baixo consumo (`extends: balanceado`), rebaixando `orchestration` e `stack-arch` para `Gemini 4 Hydrogen`, e padronizando `standard`, `light`, `utility` e `stack-squad` em `Claude Haiku 5.5`. Mantém conformidade estrita com a Regra D6 (custo do pai >= custo do filho no grafo de roteamento).



## Capacidades e evidência operacional

`model-capabilities.yaml` complementa a allowlist e os perfis. A fotografia
legada liga cada chave aos modelos resolvidos no commit registrado e tem data
de revisão. Ela preserva temporariamente as atribuições existentes, inclusive
quando um overlay herda o mesmo valor no mesmo perfil. A allowlist continua
prioritária para modelos desconhecidos, retirados ou incompatíveis com fixação.

O resolvedor valida o resultado após herança, tier e override. Para novas
seleções, o catálogo exige homologação por responsabilidade, risco, modelo,
variante, ambiente e configuração. Recibos JSON referenciados devem estar no
repositório, com SHA-256 e conteúdo compatíveis com o registro. O receipt de
aprovação vincula a decisão e o fluxo de revisão controla a inclusão desses
artefatos no Git. Benchmarks externos servem à triagem de candidatos.
A atualização da allowlist não altera homologações.

Alternativas de um perfil têm ordem explícita e passam pela mesma verificação.
A delegação premium estática exige uma aresta existente no grafo, motivo no
frontmatter, autorização para o par e homologação do modelo do especialista.
A configuração estática valida os escopos declarados. Compatibilidade real,
telemetria e enforcement em execução são verificações separadas por cliente.
