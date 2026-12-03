# Guia de Uso — Perfis de Modelos (model-profiles) e Allowlist

Este guia orienta desenvolvedores sobre como alternar o consumo de modelos LLM em agents (`.agent.md`) e prompts (`.prompt.md`) entre perfis pré-definidos (`default`, `economico`, `balanceado`) ou customizados, mantendo a governança do repositório íntegra e sem risco de vazamento de dados locais ou edições indesejadas em commits.

---

## 1. Visão Geral e Conceitos

- **Fonte Canônica Única:** `model-profiles.yaml` define os tiers e os perfis pré-definidos versionados no repositório.
- **Overlay Local (R-043):** `model-profiles.local.yaml` (gitignored) permite definir perfis personalizados sem poluir o repositório compartilhado. Arquivo ausente não é erro: valem só os perfis built-in de `model-profiles.yaml`.
- **Mesclagem:** se o arquivo local existir, a seção `profiles` é mesclada aos built-in. Precedência de resolução (D2): `agents` / `prompts` > `tiers` > `extends` > `default`.
- **Limites do overlay:** um perfil local não pode repetir o nome de um built-in; `tier_map` local não pode criar nem mover chaves (o mapa canônico permanece só em `model-profiles.yaml`). `apply` aplica as mesmas regras dos built-in: allowlist/`pinnable`, hierarquia de custo D6, chave `prompt:<nome>` e recusa de path traversal.
- **Marcação:** `list` e `status` identificam perfis vindos do arquivo local com o sufixo `(local)`.
- **In-Place Seguro (Decisão D4'):** As variantes são aplicadas diretamente no clone local, alterando **exclusivamente a linha `model:`** no frontmatter dos arquivos alvo. O corpo, instruções e metadados de governança permanecem intactos.
- **Allowlist Governada:** Todo modelo deve constar em `model-allowlist.yaml` com status `pinnable: true`. Modelos com mais de 30 dias de verificação emitem alertas de frescor.

---

## 2. Perfis Disponíveis

| Perfil | Objetivo | Principais Modelos Mapeados |
|---|---|---|
| `default` | Padrão do repositório | Claude Opus 5.5 para arquitetura e diagnóstico complexo, Claude Sonnet 5.5 para planejamento e MAI Code 2 para execução. GPT-6.1 Terra revisa planos, Gemini 4 Hydrogen revisa código e Grok 4.7 revisa segurança. |
| `balanceado` | Economia em arquitetura e diagnóstico | Segue as escolhas de execução e revisão do default, usa Claude Sonnet 5.5 no tier premium e Gemini 4 Hydrogen na triagem de bugs. |
| `economico` | Redução máxima de consumo/créditos | Gemini 4 Hydrogen na orquestração, Claude Sonnet 5.5 no tier premium e Claude Haiku 5.5 nos demais tiers e nas revisões |

> ⚠️ **Aviso de Perda de Qualidade (D5):** Perfis rebaixados (`balanceado`, `economico`) reduzem significativamente a capacidade de raciocínio lógico em decomposições arquiteturais complexas, refatorações multi-arquivo e diagnósticos de erros sutis. Ao aplicar um perfil econômico, esteja ciente de que agents de arquitetura e planejamento operarão com capacidade analítica reduzida.

---

O catálogo registra os modelos do seletor e as opções adicionais da referência pública. As opções sem confirmação no seletor ficam com pinning desabilitado. Os preços em créditos por milhão de tokens usam a tarifa-base oficial no campo `cost`, com tarifas de contexto longo e de promoções nos campos correspondentes. Onde há divergência, `picker_cost` registra a tarifa exibida na conta. O `cost_rank` ordena entrada, saída e nome para a regra D6. O rank não estima o custo total de uma execução nem mede a qualidade do modelo.

## 3. Comandos Principais (`tools.model_profiles`)

O gerador opera via CLI em módulo Python:

```bash
# 1. Listar perfis disponíveis (built-in e locais; locais saem com sufixo (local))
python -m tools.model_profiles list

# 2. Verificar status atual (perfil ativo, (local) se o ativo for overlay, drift)
python -m tools.model_profiles status

# 3. Aplicar um perfil no clone local
python -m tools.model_profiles apply economico
# (exibe resumo, aviso de qualidade e requer confirmação antes de gravar)

# 4. Restaurar o perfil padrão canônico (default)
python -m tools.model_profiles restore

# 5. Inicializar overlay local: copia model-profiles.local.yaml.example para
#    model-profiles.local.yaml sem sobrescrever arquivo já existente.
#    Também garante o diretório .model-profiles/ (estado) ignorado pelo git.
python -m tools.model_profiles init

# 6. Diagnóstico de integridade, lock, hooks e permissões
python -m tools.model_profiles doctor
```

---

## 4. Limitações de IDE e Passo Obrigatório pós-Troca (D7)

O Copilot e a IDE realizam cache em memória dos frontmatters de agents e prompts carregados no início da sessão.

Ao executar `apply` ou `restore`:
1. **VS Code:** Abra a Command Palette (`Ctrl+Shift+P` / `Cmd+Shift+P`) e execute:
   ```text
   Developer: Reload Window
   ```
   Ou inicie uma nova janela / thread de Chat.
2. **JetBrains:** Feche e reabra o painel do GitHub Copilot Chat (ou reinicie a IDE se o modelo não atualizar no seletor).
3. **Copilot CLI (Risco Residual RR2):** O Copilot CLI executado dentro do mesmo clone utilizará a variante configurada no arquivo enquanto o perfil estiver ativo.

---

## 5. Fluxo de Git Seguro (`suspend → pull → resume`)

Como as variantes são gravadas in-place no clone local, o Git impedirá `git pull`, `git merge` ou `git rebase` se os arquivos estiverem modificados no working tree.

**Fluxo recomendado:**
```bash
# 1. Suspender temporariamente o perfil ativo (reverte working tree para HEAD)
python -m tools.model_profiles suspend

# 2. Atualizar o repositório
git pull --rebase origin main

# 3. Reativar o perfil que estava em uso
python -m tools.model_profiles resume
```

---

## 6. Proibição Estrita de `skip-worktree`

É **estritamente proibido** utilizar `git update-index --skip-worktree` ou `--assume-unchanged` para ocultar alterações de `model:`.
- **Motivo:** O `skip-worktree` mascara drifts, é ignorado por `git stash`, gera conflitos opacos de sobrescrita silenciosa durante rebase e deixa o repositório em estado inconsistente em caso de crash.
- O projeto adota **in-place visível com restore garantido** via `.model-profiles/state.json` e journal write-ahead.

---

## 7. Rollback de Emergência

Caso ocorra interrupção de processo, crash da máquina ou estado inconsistente:
```bash
# Opção A (Automática via ferramenta):
python -m tools.model_profiles doctor --repair

# Opção B (Garantia do Git para arquivos de governança):
git checkout -- .github/agents .github/prompts
python -m tools.model_profiles restore --force
```

---

## 8. Defesa Contra Vazamento em Commits (Pre-Commit e CI)

Para evitar que variantes locais sejam commitadas por acidente no repositório compartilhado:
1. **Guard de Pre-Commit (`.githooks/pre-commit`):**
   - Aborta o commit se `.model-profiles/state.json` indicar perfil ativo e houver alterações em `model:`.
   - Bloqueia qualquer alteração em `model:` que não inclua a atualização correspondente de `model-profiles.yaml` no mesmo commit.
2. **Escape Controlado:**
   - Para mudanças canônicas intencionais nos modelos do repositório, faça o commit conjunto alterando `model-profiles.yaml`.
   - Em caso de necessidade emergencial, o bypass do hook pode ser feito via `git commit --no-verify`.
3. **Guard de CI (`routing-quality-gate.yml`):**
   - O CI executa a checagem de paridade e allowlist (`test_model_profiles_parity.py` e `test_model_allowlist_governance.py`). Se qualquer variante in-place ou modelo fora da allowlist vazar para o PR, o pipeline falhará imediatamente.


## Avaliação isolada de candidatos

Use um clone descartável. Instale o pre-commit versionado e vincule a avaliação
ao HEAD desse clone com `git config --local core.hooksPath .githooks` e
`git config --local modelprofiles.evaluationBaseline <SHA-do-HEAD>`. Crie um
perfil com nome exclusivo em `model-profiles.local.yaml`, estendendo o perfil
canônico comparado. Use o ID de exibição cadastrado na allowlist e limite o
overlay aos candidatos já registrados em `model-capabilities.yaml`.

```bash
python -m tools.model_profiles doctor
python -m tools.model_profiles apply candidatos-local --evaluation --dry-run
python -m tools.model_profiles apply candidatos-local --evaluation
python -m tools.model_profiles restore
git status --short
```

O modo de avaliação preserva a allowlist e os controles D6. Registre cliente,
versão, configuração, cenário e identidade observada antes de atribuir o
resultado ao candidato. O pre-commit impede a inclusão das linhas de modelo
alteradas enquanto o perfil aplicado estiver ativo. Confira o índice após o
restore. A aplicação comum exige política aplicável mesmo para overlays locais.

Uma sessão recusada pelo SDK registra erro de execução. Uma sessão concluída
sem telemetria de identidade continua sem confirmação. O runner armazena
a identidade e o uso observados junto da avaliação sintética. Uma execução
headless cobre somente a combinação de cliente e configuração comprovada.
