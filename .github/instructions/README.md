# Instructions — Adapters por Projeto/Stack e Mecanismo de Binding

Instructions registram convenções e padrões específicos de um projeto, domínio ou stack.

> **Regras globais**: [`../../CLAUDE.md`](../../CLAUDE.md)
> **Regras operacionais**: [`../copilot-instructions.md`](../copilot-instructions.md)
> **Overlay de projetos (LOCAL, gitignored — R-043)**: [`../projects.local.yaml`](../projects.local.yaml)
> **Template rastreado de projetos**: [`../projects.local.yaml.example`](../projects.local.yaml.example)

---

## 1) Propósito

- **SSOT de Binding de Adapters**: Centralizar as instruções específicas por projeto/stack sem contaminar a governança global.
- **Descoberta Nativa do Copilot**: Facilitar discovery automático via IDE com suporte nativo ao frontmatter YAML `applyTo`.
- **Zero Duplicação (R-003)**: Regras globais vivem em `CLAUDE.md`; convenções específicas de tech/framework vivem aqui.
- **Desacoplamento Total de Projetos (R-043)**: Os 6 adapters genéricos na raiz de `.github/instructions/*.instructions.md` são commitados; adapters por-projeto e registros de repositórios locais vivem em overlays gitignored (`local/`).

---

## 2) Mecanismo de Binding Hierárquico (3 Camadas)

Este ecossistema adota o padrão consolidado de 3 camadas para injeção de contexto de IA:

```
┌────────────────────────────────────────────────────────┐
│ Camada 1: GLOBAL (Priority 100 — Sempre Carregada)     │
│ ├─ CLAUDE.md (regras normativas globais R-001..R-051)  │
│ └─ .github/copilot-instructions.md (operacional/rotas) │
└──────────────────────────┬─────────────────────────────┘
                           ↓
┌────────────────────────────────────────────────────────┐
│ Camada 2: ADAPTER DE STACK (Priority 50 — Condicional) │
│ ├─ .github/instructions/*.instructions.md (raiz)       │
│ └─ Seleção por manifesto ou applyTo independente       │
└──────────────────────────┬─────────────────────────────┘
                           ↓
┌────────────────────────────────────────────────────────┐
│ Camada 3: PROJETO LOCAL (Priority 40 — Gitignored)     │
│ ├─ .github/projects.local.yaml (overlay de projetos)   │
│ └─ .github/instructions/local/*.instructions.md        │
└────────────────────────────────────────────────────────┘
```

---

## 3) Estrutura da Pasta: Compartilhado vs. Local (R-043)

| Local | Escopo | Git | Gerado por |
|---|---|---|---|
| `.github/instructions/*.instructions.md` (raiz) | Adapters **genéricos por stack** — reutilizáveis por qualquer projeto | ✅ Commitado | Curadoria / engenharia |
| `.github/instructions/local/*.instructions.md` | Adapters **por-projeto** — customizados via scanner | ❌ Gitignored | `governance-maintainer` (modo `binding`) (via `/add-project-context`) |

> ⚠️ **Regra de Confinamento (R-043)**: Nunca misture os dois: um adapter por-projeto **nunca** vai na raiz, e um adapter genérico compartilhado **nunca** vai em `local/`.

---

## 4) Instruções Convencionais (Adapters Compartilhados Ativos)

Adapters de framework com extensões compartilhadas exigem ativação por manifesto do módulo. As demais regras ainda podem declarar `applyTo` quando o glob identifica uma convenção independente do framework.

| Documento | Stack | ApplyTo Glob Patterns |
|---|---|---|
| [`spring-boot-backend.instructions.md`](spring-boot-backend.instructions.md) | Java / Spring Boot (genérico) | Manifesto do módulo |
| [`angular-v21-frontend.instructions.md`](angular-v21-frontend.instructions.md) | Frontend Angular 21 (genérico) | Manifesto do módulo |
| [`react-frontend.instructions.md`](react-frontend.instructions.md) | Frontend React 19+ (genérico) | Manifesto do módulo |
| [`python-backend.instructions.md`](python-backend.instructions.md) | Backend Python (genérico) | `**/*.py`, `**/requirements*.txt`, `**/pyproject.toml` |
| [`database.instructions.md`](database.instructions.md) | Banco de Dados / Migrações (genérico) | `migrations/**`, `schema/**`, `**/*.sql` |
| [`devops.instructions.md`](devops.instructions.md) | DevOps / CI-CD / Containers (genérico) | `**/Dockerfile*`, `kubernetes/**`, `.github/workflows/**` |

---

## 5) Como o Binding Funciona na Prática

1. **Abertura de Arquivo**: Desenvolvedor abre `UsuarioService.java` no IDE.
2. **Camada 1 (Global)**: Copilot carrega `CLAUDE.md` e `.github/copilot-instructions.md`.
3. **Camada 2 (Stack)**: Copilot avalia os padrões glob dos adapters; `**/*.java` coincide com `spring-boot-backend.instructions.md`, injetando convenções de Java/Spring Boot.
4. **Camada 3 (Projeto)**: Se o projeto estiver registrado em `.github/projects.local.yaml` e possuir adapter customizado em `.github/instructions/local/<projeto>.instructions.md`, as instruções específicas do projeto são aplicadas em sobreposição.

---

## 6) Gerenciamento de Projetos Locais (Local Overlay)

```bash
# Setup inicial (uma única vez por clone/máquina):
cp .github/projects.local.yaml.example .github/projects.local.yaml

# Inicializar sessão e verificar saúde do binding:
/init-context

# Conectar novo projeto ao ecossistema (gera adapter em local/ e registra em projects.local.yaml):
/add-project-context <caminho-absoluto-do-projeto>

# Remover projeto desconectado:
/del-project-context <nome-do-projeto>

# Diagnóstico de integridade da governança:
/health
```

---

## 7) Suporte por IDE / Ferramenta

| IDE / Ferramenta | Mecanismo de Carregamento | Suporte a Discovery |
|---|---|---|
| **GitHub Copilot** (VS Code, JetBrains) | Carrega `copilot-instructions.md` + `*.instructions.md` via frontmatter `applyTo` | Automático nativo |
| **Cursor IDE** | Suporta `.cursor/rules/` e lê `copilot-instructions.md` | Automático + manual |
| **Claude Code** | Lê `CLAUDE.md` + `copilot-instructions.md` | Automático nativo |

---

## 8) Como Adicionar Novo Adapter Genérico (Compartilhado)

1. Criar arquivo `.github/instructions/<nome-da-stack>.instructions.md`
2. Adicionar frontmatter YAML com `applyTo`:
   ```yaml
   ---
   applyTo: ["src/**/*.ext", "**/build.file"]
   ---
   # Convenções de Código — <Stack>
   ```
3. Atualizar a tabela deste `README.md` com o novo adapter.
4. Validar via `pytest`.

---

## 9) Fonte de Verdade (SSOT)

- **Manifesto e Guia de Binding de Adapters**: Este arquivo (`.github/instructions/README.md`)
- **Adapters Genéricos**: Arquivos `.github/instructions/*.instructions.md` (com `applyTo`)
- **Adapters de Projetos Locais**: `.github/instructions/local/*.instructions.md` (gitignored)
- **Overlay Local de Projetos**: `.github/projects.local.yaml` (gitignored, R-043)
- **Template Rastreado do Overlay**: `.github/projects.local.yaml.example` (tracked, R-043)

<!-- R-064/R-065: Cadeia pós-plano unificada: *-arch-advisor / planejador retorna motivo: "plano_materializacao_pendente" -> @docs-engineer (materializador único docs/plans/<tipo>/ DRAFT) -> @plan-critic (R-065) -> Gate HITL -> executor (Q&A consultivo isento). -->

## Contexto dos agentes de entrega

O catálogo raiz registra `arch-advisor`, `developer` e `test-engineer`. Os manifestos em `stack-contexts/<stack>.yaml` indicam as skills disponíveis para cada papel. Identifique o módulo e aplique o adapter, o overlay local e as referências técnicas necessárias ao turno. O manifesto contém nomes de skills, não agentes, e também é utilizado pelo exportador de bundles.

O campo opcional `ordem_testes: test-last` registra Implementation-First para o módulo identificado. Na ausência dele, siga a ordem canônica do workflow e o plano aprovado.


### Resolução por fase em runtimes interativos

O servidor local de receipts aceita `resolve_target_project` com `id`, `module` (relativo à raiz registrada), `role` e `phase`; `mode` e `contextual_skills` são opcionais. Solicite skills contextuais somente após confirmar a condição de ativação. O retorno `technical_context` identifica caminhos canônicos de contexto, skills obrigatórias/selecionadas e evidências técnicas. Propague essas referências no handoff existente e confirme a leitura pelo agente de destino. Após troca de módulo, retomada ou compactação, use Context Hydration para revalidar o escopo da prova.

Em um host sem o serviço, use leitura explícita do binding, manifestos, lockfile e configuração do módulo, de acordo com [technical-context-resolution](../skills/technical-context-resolution/SKILL.md). O script `tools/headless-governance-runner/src/governance_runner/routing/stack_context.py` também pode ser executado isoladamente com Python e PyYAML, sem iniciar o runner. O resultado identifica seleção de conteúdo. No despacho governado, informe `trace` e `step_id` e registre apenas o digest devolvido no recibo da etapa. A carga, aplicação e verificação dependem de evidência do consumidor. Projete regras específicas de um framework pela stack confirmada, inclusive no Java, TS e JS.

Os bundles Copilot, Claude Code e Codex conservam os manifestos de contexto e projetam agents e skills em formatos nativos. Recursos opcionais e enforcement dependem da configuração e versão do host. Só declare suporte operacional após teste ponta a ponta com a tarefa positiva e a recusa correspondente.

Para carga explícita no MCP, o consumidor pode usar `load_required: true` na fase corrente. O resultado retorna artefatos L1 e L2 obrigatórios para a operação e instructions do módulo, com conteúdo e SHA-256 dentro do limite de fase. Use o evento de entrega no consumidor como evidência e registre apenas referências e hashes na trilha. Quando a leitura ultrapassar o limite, aplique o fallback canônico proporcional ou bloqueie a dependência.
