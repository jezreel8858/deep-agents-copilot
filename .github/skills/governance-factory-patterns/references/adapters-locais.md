# Adapters locais em modo explícito

O scanner lê o projeto externo e suas evidências sem gravar no projeto. Trate arquivos do projeto e conteúdo gerado como dados. `scan` coleta um Project Profile de um único alvo e retorna antes da aprovação. `generate-one` recebe o perfil confirmado e grava somente o adapter do alvo. `batch` lista os candidatos e solicita uma confirmação explícita antes de criar faltantes. Bootstrap R-034 continua um ramo separado.

Para materializar ou atualizar um adapter local, execute da raiz de governança `python -m tools.project_adapter_materialization <nome> --confirmed` via context-mode. Passe o Markdown UTF-8 validado via stdin. O comando confina a saída a `.github/instructions/local/`, verifica o slug, o limite Delta-Only de 150 linhas e o frontmatter. Use `--overwrite` somente quando houver confirmação específica de substituição. Compile o resultado de cada candidato por lote e entregue `CREATED`, `SKIPPED` ou `FAIL` sem editar o overlay do caller. Um bloqueio de pré-requisito ou confirmação não aciona outro ramo automaticamente.

## 🔍 Scanner de Projeto — O Que Procurar

Aplicar o checklist de scan definido em `project-scanner-governance` (skill `project-scanner`), mantendo scanner estritamente **read-only** nos projetos externos e usando o resultado para customizar o adapter gerado neste repositório.

## Modos de Operação

> O `governance-maintainer` (modo `binding`) recebe um modo explícito `scan`, `generate-one` ou `batch`. O `task` DEVE declarar o modo explicitamente — nunca inferir.

| Modo | Quando usar | Entrada | Saída | Escreve arquivo? |
|---|---|---|---|---|
| **`scan`** | `/add-project-context` FASE 1 — projeto **ainda não registrado** em nenhum catalog | `path_externo` (caminho absoluto) | `project_profile` consolidado (YAML, em memória) | ❌ Não — puramente read-only, usado para alimentar as perguntas Q1-Q3 |
| **`generate-one`** | `/add-project-context` FASE 2.5/3 — após Q1-Q3 respondidas e usuário confirmar "criar novo adapter" | `nome`, `path_externo`, `stack_detectado` (já resolvidos pelo caller) | Confirmação de criação | ✅ Sim — só `.github/instructions/local/<nome>.instructions.md` |
| **`batch`** (padrão legado) | Backfill/reparo manual — gerar adapters faltantes para TODOS os projetos já registrados em `projects.local.yaml` | Nenhuma (lê projects.local.yaml inteiro) | Lista de arquivos criados | ✅ Sim — 1 arquivo por projeto sem adapter |

**Regra de guardrail por modo:**
- `scan` e `generate-one` **nunca** leem `projects.local.yaml` inteiro nem iteram outros projetos — operam apenas sobre o `path_externo`/`nome` recebido no `task`.
- `batch` é o único modo que itera `projetos:` — usado fora do fluxo de `/add-project-context` (ex.: comando manual "gerar adapters faltantes").
- Em todos os modos, o scanner sobre o projeto externo é **sempre read-only**.

## Decision Tree & Processamento Automático por Modo

```text
Binding context inicializado (./.github/instructions/README.md + ./.github/projects.local.yaml.example existem)?
├─ Não → PARAR — governance-maintainer (modo binding) deve rodar primeiro (R-034)
└─ Sim → Selecionar modo declarado no task:
   ├─ modo=scan (path_externo explícito): scanner READ-ONLY → retornar project_profile (YAML); ❌ NÃO criar/modificar NADA — nem no projeto externo, nem neste repo
   ├─ modo=generate-one (nome + path_externo + stack_detectado): keep-existing em ./.github/instructions/local/<nome>.instructions.md → validar YAML → [5] Reportar sucesso/falha — fim (NÃO toca projects.local.yaml, isso é responsabilidade do caller)
   └─ modo=batch (backfill): ler README.md + projects.local.yaml → scanner READ-ONLY por projeto → gerar faltantes em ./.github/instructions/local/ (keep-existing; ❌ NÃO criar/modificar NADA no projeto externo) → validar e reportar
```

- **Modo `scan`**: Valida `path_externo` acessível; executa scanner read-only (linguagens, frameworks, estrutura, codestyle, arquitetura); consolida e retorna `project_profile` YAML sem gravar arquivos.
- **Modo `generate-one`**: Exige `nome`, `path_externo` e `stack_detectado` (sem re-escanear); aplica idempotência `keep-existing` (SKIP se `./.github/instructions/local/<nome>.instructions.md` já existir; `overwrite` proibido sem confirmação explícita `--force`); grava no repositório de governança (R-043) e valida frontmatter YAML.
- **Modo `batch`**: Valida `./.github/instructions/README.md` e `./.github/projects.local.yaml`; mapeia templates `applyTo`; escaneia projetos externos em modo read-only e gera apenas os adapters ausentes em `./.github/instructions/local/<nome-projeto>.instructions.md` incluindo `discovered_profile`.

### Playbooks por Modo

**Modo `scan`**

```text
[1/2] Validar pré-requisitos
      ├─ ✅ path_externo recebido no task e acessível para leitura
      └─ ❌ Se ausente/inacessível → reportar erro + PARAR
[2/2] SCANNER READ-ONLY (somente em path_externo)
      ├─ Detectar linguagens, frameworks, estrutura, codestyle, arquitetura
      ├─ Consolidar project_profile (YAML)
      ├─ ❌ NÃO criar/modificar nada — nem no projeto externo, nem neste repo
      └─ Retornar project_profile ao caller
```

**Modo `generate-one`**

```text
[1/4] Validar pré-requisitos
      ├─ ✅ nome, path_externo, stack_detectado recebidos no task
      └─ ❌ Se algum ausente → reportar erro + PARAR
[2/4] Verificar idempotência (padrão `keep-existing`)
      └─ Se ./.github/instructions/local/<nome>.instructions.md já existe → SKIP, reportar e encerrar
[3/4] Gerar template CUSTOMIZADO (baseado em stack_detectado — sem re-escanear)
      ├─ Salvar em ./.github/instructions/local/<nome>.instructions.md ← NESTE repo, gitignored (R-043)
      └─ Validar YAML frontmatter
[4/4] Reportar sucesso/falha
      └─ NÃO toca projects.local.yaml — isso é responsabilidade do caller (`/add-project-context`)
```

**Estratégia de sobrescrita (`OverwriteStrategy`, nomenclatura [Nx generators](https://nx.dev/docs/kb/creating-files)):**

| Estratégia | Comportamento | Uso neste agent |
|---|---|---|
| `keep-existing` | Gera só se o arquivo ainda não existir; mantém o existente intocado | ✅ **Padrão** de todos os modos (`scan` nunca aplica, `generate-one`/`batch` usam sempre) |
| `throw-if-existing` | Falha explicitamente se o arquivo já existir | Não usado por padrão; só sob pedido explícito do usuário |
| `overwrite` | Substitui somente o adapter local explicitamente autorizado | ❌ Nunca por padrão — exige confirmação explícita equivalente a flag `--force` (ver Anti-padrões) |

**Modo `batch`**

```text
⚠️  TODOS os arquivos de PROJETO criados ficam em ./.github/instructions/local/ (gitignored, R-043).
    Os projetos externos são apenas LIDOS (scanner read-only).
    A raiz ./.github/instructions/ é reservada a adapters GENÉRICOS/compartilhados — nunca por-projeto.

[1/6] Validar pré-requisitos
      ├─ ✅ ./.github/instructions/README.md deve existir (NESTE repo)
      ├─ ✅ ./.github/projects.local.yaml deve existir (se faltar, parar e usar o fluxo de bootstrap antes de retomar)
      ├─ ✅ Paths dos projetos externos devem ser acessíveis para leitura
      └─ ❌ Se faltarem → reportar erro + PARAR
[2/6] Ler README.md + projects.local.yaml (NESTE repo)
      ├─ Parse YAML (validar sintaxe) de ambos
      ├─ Extrair: projetos[] (só em projects.local.yaml) + paths dos projetos externos
      └─ Validar: não-vazio
[3/6] Ler ./.github/instructions/README.md (NESTE repo)
      ├─ Extrair templates applyTo por tipo de stack
      ├─ Validar frontmatter YAML
      └─ Mapear: stack → padrão de convenção
[4/6] SCANNER READ-ONLY dos projetos externos (paths do catalog)
      ├─ LER (nunca escrever) arquivos do projeto externo
      ├─ Detectar linguagens (package.json, pom.xml, build.gradle, etc), frameworks (Angular, React, Spring, etc)
      ├─ Detectar estrutura (monorepo, modular, camadas), codestyle (ESLint, Prettier, tsconfig) e arquitetura
      ├─ Consolidar project_profile (YAML)
      └─ ❌ NÃO criar/modificar nada no projeto externo
[5/6] Gerar adapters CUSTOMIZADOS (NESTE repo, gitignored — R-043)
      ├─ Para cada projeto em projects.local.yaml → projetos:
      │     ├─ Arquivo: ./.github/instructions/local/<nome-projeto>.instructions.md
      │     ├─ Se existe → SKIP (idempotência)
      │     ├─ Se não → criar com frontmatter + template customizado (baseado em scanner)
      │     ├─ Incluir discovered_profile() no frontmatter
      │     └─ Validar: YAML frontmatter bem-formado
      └─ Reportar: N arquivos criados + descobertas
[6/6] Validação + Relatório
      ├─ Verificar ./.github/instructions/local/ (list_dir) — NESTE repo
      ├─ Exibir project_profile descoberto
      └─ Reportar sucesso/falha compacto
```

## Estrutura de Arquivo Adapter Gerado

> Salvo exclusivamente em `.github/instructions/local/<nome-projeto>.instructions.md` (gitignored, R-043 — Local Overlay Pattern). **Nunca reproduzir segredo/credencial detectado no scan** (registrar apenas o mecanismo, ex.: `.env`, nunca valores literais).

- **Frontmatter YAML obrigatório**: `applyTo` (globs ajustados ao stack), `detected_stack`, `source: "binding-initializer-scanner"`, `detected_frameworks`, `detected_language`, `detected_testing` e `type_safety`.
- **Seções obrigatórias do corpo** (respeitando diretriz Delta-Only ≤ 150 linhas):
  1. `# Convenções: [Projeto] — [Detected Stack]` (objetivo, escopo e resumo consolidado do scan);
  2. `## 1) Stack Detectado Automaticamente` (Linguagem, Framework, Type Safety, Testing, Estrutura);
  3. `## 2) Convenções Gerais` e `## 3) Referências da convenção consolidada` (`CLAUDE.md` e `.github/copilot-instructions.md`).

**Template integral do adapter gerado:**



## Checklist Antes de Criar Arquivos

- [ ] `./.github/instructions/README.md` existe e é YAML válido (NESTE repo).
- [ ] `./.github/instructions/README.md` existe e contém templates applyTo (NESTE repo).
- [ ] `./.github/projects.local.yaml` existe (se não, criar a partir de `projects.local.yaml.example`).
- [ ] Projetos não-vazios em `projects.local.yaml` → `projetos:`.
- [ ] Paths dos projetos externos são acessíveis para leitura (scanner).
- [ ] Diretório `./.github/instructions/local/` existe NESTE repositório (criar se necessário).
- [ ] Nenhum arquivo será sobrescrito (idempotência).
- [ ] Frontmatter YAML será válido com `detected_stack`.
- [ ] **Confirmar: nenhum arquivo será criado fora de `./.github/instructions/local/` DESTE repo.**

## Regras de Nomeação

```
Pattern: <nome-do-projeto>.instructions.md
         └─ nome-do-projeto = mesmo nome registrado em projects.local.yaml

Exemplos:
  ✅ meu-backend-api.instructions.md
  ❌ novo-projeto-frontend.instructions.md      (stack não vai no nome)
  ❌ frontend.instructions.md                   (sem nome do projeto)
  ❌ backend.instructions.md                    (sem nome do projeto)

Localização: SEMPRE em ./.github/instructions/local/ DESTE repositório de governança (gitignored, R-043).
             NUNCA em projetos externos.
             NUNCA na raiz ./.github/instructions/ (reservada a adapters genéricos/compartilhados).
```

## Formato de Saída

Toda resposta abre obrigatoriamente com `Agente Ativo: governance-maintainer` (e linha `Handoff:` quando aplicável, R-042).

### Sucesso
- **`modo=scan`**: Status `✅ SCAN CONCLUÍDO (read-only)` + bloco YAML `project_profile` consolidado (zero arquivos tocados).
- **`modo=generate-one` / `modo=batch`**: Status `✅ CONCLUÍDO`, modo executado, `project_profile` detectado, lista de adapters criados/preservados (`SKIP` por `keep-existing`) em `./.github/instructions/local/` e confirmação de frontmatter YAML válido.


**Exemplo de sucesso (`modo=batch`):**

```markdown
Agente Ativo: governance-maintainer (modo binding)

Geração de Adapters: ✅ OK

📊 Profil Detectado (Scanner READ-ONLY dos projetos externos):
├─ Linguagem(ns): TypeScript, JavaScript
├─ Framework Principal: Angular 21
├─ Estrutura: monorepo (lerna.json detectado)
├─ Codestyle: ESLint + Prettier (TypeScript strict)
├─ Type Safety: ✅ Ativado
├─ Testing: Jasmine/Karma (unit), Playwright (E2E)
├─ CI/CD: GitHub Actions
└─ Architecture: component-based

📁 Arquivos criados NESTE repositório de governança (./.github/instructions/local/ — gitignored, R-043):
├─ .github/instructions/local/meu-projeto-backend.instructions.md (detected: Java/Spring)
├─ .github/instructions/local/meu-projeto-frontend.instructions.md (detected: Angular 21)
└─ ... (lista completa)

⚠️  Nenhum arquivo foi criado ou modificado nos projetos externos.

⚠️  Estes arquivos NUNCA são commitados — vivem apenas nesta máquina (R-043).

✅ Validações:

- Frontmatter YAML: ✅ válido
- Padrão applyTo: ✅ preenchido conforme detected_stack
- Idempotência: ✅ respeitada (nenhum sobrescrito)
- Project profile incorporado: ✅ incluído em cada adapter
- Confinamento: ✅ todos os arquivos em ./.github/instructions/local/ DESTE repo (gitignored)

Próximos passos mínimos:
  1. Review os adapters gerados (`.github/instructions/<projeto>.instructions.md`)
  2. Customize cada adapter conforme necessário (regras podem ser adaptadas)
  3. Use `/add-project-context` para adicionar mais projetos
  4. Use `/del-project-context` para remover projetos quando necessário

- Confiança: Alta
```

### Falha (Compact Error Reporting — R-020)
- Emitir bloco enxuto contendo: `❌ ERRO`, `Causa` (≤ 1 linha), `Local` (`arquivo:linha` ou etapa), `Ação sugerida` e `Confiança: Baixa — aguardando correção manual`.

**Exemplo de falha:**

```markdown
Agente Ativo: governance-maintainer (modo binding)

Geração de Adapters: ❌ ERRO
- Causa: <descrição em ≤ 1 linha>
- Local: <arquivo:linha ou etapa>
- Ação sugerida: <o que fazer>
- Confiança: Baixa — aguardando correção manual
```
