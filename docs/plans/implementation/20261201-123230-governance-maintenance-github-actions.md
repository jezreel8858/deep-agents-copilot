---
title: "GitHub Actions — cobertura, simplificação e proteção de merge"
status: APPROVED
approved: true
approved_at: "2026-12-01"
author: "@codex"
plan_type: implementation
created_at: "2026-12-01"
tier: full
plan_ref: "docs/plans/implementation/20261201-123230-governance-maintenance-github-actions.md"
related-planning-doc: "N/A"
parent_plan_ref: "N/A — plano raiz"
session_id: "sess-20261201-github-actions"
workflow_id: "WORKFLOW-GOVERNANCE-MAINTENANCE"
workflow_trace_id: "wf-20261201-github-actions"
review_verdict: PENDING
review_rounds: 0
reviewer: null
review_tier1: PENDING
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: "@codex"
rollback_plan: "Antes do merge, reverter somente o commit da etapa no branch do PR. Após o merge, abrir PR de reversão. Se o ruleset já estiver ativo, voltar somente o requisito de checks ao modo anterior antes de reverter seus produtores."
allowed_files:
  - ".github/workflows/routing-quality-gate.yml"
  - ".github/workflows/ci-subprojects.yml"
  - ".github/workflows/governance-agent-audit.yml"
  - ".github/workflows/model-allowlist-refresh.yml"
  - ".github/dependabot.yml"
  - "tools/ci/resolve_scope.py"
  - "tests/governance_audit/test_ci_scope.py"
  - "tests/governance_audit/test_ci_subprojects_coverage.py"
  - "docs/guides/github-actions.md"
  - "docs/plans/implementation/20261201-123230-governance-maintenance-github-actions.md"
---

# GitHub Actions — plano de implementação até a abertura do PR

## 1. Escopo e evidência

Auditoria em 1º de dezembro de 2026 sobre os quatro YAMLs versionados de GitHub Actions em `develop` no commit `83f97999076b5555d22aa79bd5db2067c4b456b6`. O inventário da API também inclui dois workflows gerenciados pelo GitHub, **Copilot** e **Copilot cloud agent**. Os YAMLs deste projeto controlam os quatro workflows versionados. O plano trata do CI do repositório e do caminho até o PR, incluindo uma etapa administrativa posterior para proteção de branches.

Nas últimas 100 execuções visíveis, de 14/11 a 01/12, o Routing teve 22 sucessos e 42 falhas, das quais 34 foram em eventos `push`. A CI de subprojetos teve 18 sucessos e 14 falhas, das quais nove foram em `push`. As medianas de duração aproximada em execuções bem-sucedidas foram 70,5 s e 263 s, respectivamente, calculadas entre `createdAt` e `updatedAt`. Esses números incluem fila e perfis diferentes de mudança. Servem como referência histórica, com comparação por tipo de mudança na fase de implantação. A auditoria teve quatro execuções puladas na amostra, sua variável de ativação estava ausente e a consulta específica do refresh retornou zero execuções. [Histórico do Actions](https://github.com/jezreel8858/deep-agents-copilot/actions)

O `develop` mais recente passou. Nos casos examinados, houve falhas de contrato entre testes e configuração, como os modelos do PR #79, referências antigas a agentes removidos em um merge em `develop` e uma regressão de avaliação em `plan-read-only`. A amostra não justifica classificar as falhas como instabilidade de runner. [Develop após o PR #79](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46678295175) · [PR #79](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46676488519) · [Merge anterior em develop](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46372815184) · [Avaliação do kernel](https://github.com/jezreel8858/deep-agents-copilot/actions/runs/46553596873)

## 2. Diagnóstico priorizado

| Prioridade | Área | Evidência e impacto | Decisão proposta |
| --- | --- | --- | --- |
| P0 | Proteção de `develop` e `main` | Ambos retornaram `protected: false`, sem regras efetivas nas consultas da API. Há merges históricos cujo gate falhou no push seguinte. | Criar dois checks estáveis de PR. Após validar sua publicação nos dois branches, exigir esses checks e fluxo via PR por ruleset, com aprovação administrativa separada. |
| P0 | Routing Quality Gate | Os filtros das linhas 4–32 omitem o próprio YAML, `tests/requirements.txt`, `pytest.ini`, `AGENTS.md`, instruções do Copilot, `.a2a/**` e outros arquivos consumidos pelos testes. A paridade de modelos volta a rodar dentro da suíte Linux. A lógica da allowlist e dos perfis tem suítes próprias fora da seleção atual. | Ampliar o gatilho de PR, decidir escopo dentro do workflow, manter os quatro checks de sincronização e os testes Linux/Windows e rodar a paridade uma vez por plataforma. Incluir as suítes próprias de configuração quando o domínio de modelos for afetado. |
| P0 | CI de subprojetos | A lista das linhas 5–34 agrupa quatro jobs para qualquer caminho previsto. Ela omite `tools/otel-langfuse/**`, que entra no `pythonpath` dos testes. O conjunto de arquivos consumido pela avaliação pareada também deve determinar quando ela roda. | Selecionar web, gateway e runner/avaliações por dependência real. Alterações transversais acionam todos os jobs relevantes. Preservar a avaliação pareada nos dois sistemas quando selecionada. |
| P1 | Segurança e previsibilidade | As quatro definições referenciam Actions por tags mutáveis. Checkouts nos subprojetos, em Windows no Routing e no Audit conservam a credencial por padrão. O collector do Audit usa imagem sem tag ou digest explícito. Os jobs não definem tempo limite próprio. | Fixar Actions em SHAs verificadas, usar manutenção automatizada das referências, desabilitar a persistência de credenciais e definir timeouts com margem. Fixar o collector por digest e manter as permissões privilegiadas no job que precisa delas. |
| P1 | Governance Agent Audit | O job exige PR interno `develop → main` pronto para revisão. O gatilho padrão não inclui `ready_for_review`. O comentário promete conclusão neutra, mas a neutralidade é do check publicado pelo reporter. Instalação, gate mecânico ou autenticação podem falhar no job. O CLI exige `COPILOT_SDK_TOKEN` e executa com orçamento de 15 pedidos. | Incluir transição para pronto, documentar a diferença entre job e check, validar guardas antes do runtime e preservar o modo opt-in. Testar com fixtures e token simulado. |
| P1 | Model Allowlist Refresh | O nome diz “Scheduled”, mas há apenas disparo manual. O input `dry_run` é ignorado. O comando gera relatório e retorna sucesso para divergência válida, sem publicar o arquivo como artefato. A fiscalização atual observa disponibilidade, status e aposentadoria. | Renomear como auditoria, eliminar o input sem efeito, publicar relatório e resumo, distinguir falha técnica de divergência e provar a operação manual. Avaliar agendamento semanal somente após o canário em `main`. |
| P2 | Diagnóstico e custo | Scripts comuns de subprojetos foram duplicados entre sistemas e o SHA da baseline está escrito duas vezes. Uma execução obsoleta de PR continua usando runner. | Consolidar os passos equivalentes em matrizes pequenas, centralizar a baseline e cancelar apenas execuções substituídas do mesmo PR. Registrar escopo, versão de runtime e resultados de avaliação no resumo do workflow. |

Arquivos revisados no SHA auditado. [Routing](https://github.com/jezreel8858/deep-agents-copilot/blob/83f97999076b5555d22aa79bd5db2067c4b456b6/.github/workflows/routing-quality-gate.yml) · [Subprojetos](https://github.com/jezreel8858/deep-agents-copilot/blob/83f97999076b5555d22aa79bd5db2067c4b456b6/.github/workflows/ci-subprojects.yml) · [Audit](https://github.com/jezreel8858/deep-agents-copilot/blob/83f97999076b5555d22aa79bd5db2067c4b456b6/.github/workflows/governance-agent-audit.yml) · [Allowlist](https://github.com/jezreel8858/deep-agents-copilot/blob/83f97999076b5555d22aa79bd5db2067c4b456b6/.github/workflows/model-allowlist-refresh.yml)

## 3. Arquitetura proposta e decisões de qualidade

- **Checks de merge.** Routing e Subprojetos preservam os destinos atuais de PR, incluindo PRs empilhados, e iniciam para todo PR nesses destinos. Cada workflow produz sempre um check agregado com nome único e estável. O agregador avalia o resultado explícito do seletor e dos jobs esperados. Job aplicável sem sucesso, falha de seleção ou cancelamento nunca contam como sucesso. Domínio fora do diff encerra com sucesso explícito e justificativa. Essa estrutura evita um check pendente quando o workflow inteiro seria pulado pelo filtro de paths. [Checks obrigatórios e jobs pulados](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)
- **Classificação de mudanças.** Usar um seletor local pequeno, compartilhado, sem credenciais e com nomes de arquivos como dados. Em PR usar base e head com diff de três pontos. Em push usar before e after. Incluir remoções e os dois caminhos de renames. Quando o Git não puder determinar o escopo, rodar todos os jobs daquele workflow. Ignorar somente domínios sabidamente independentes e documentação comprovadamente fora das suítes, pois parte de `docs/**` é inspecionada pela governança. Em PR de fork, manter `pull_request`, checkout sem credencial persistida e permissões de leitura. [Sintaxe de workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [Uso seguro](https://docs.github.com/en/actions/reference/security/secure-use)
- **Preservação de cobertura.** Manter os quatro comandos de sincronização, suites Routing/Governance/Operational Flow com testes `slow`, frontend lint, tipos, unitários e build, além de gateway, runner, Evals, OpenTelemetry, os dois visualizadores e avaliação pareada nas plataformas atualmente cobertas. Manter Python 3.12 no Routing Linux, 3.11 no Routing Windows e Node 22 onde exigido. Validar as diferenças de seleção e de versão antes de qualquer troca de runtime. Remover somente invocações duplicadas comprovadas e preservar o exit code da avaliação pareada mesmo quando o JSON for arquivado.
- **Operação.** Definir concorrência por workflow e número de PR, com cancelamento de commits substituídos. Preservar evidência das execuções em `push` para `main/develop`. Ajustar cache aos arquivos reais de dependência e usar histórico completo nos jobs que precisam da baseline fixa ou de diff entre commits. Definir timeouts iniciais por job a partir do histórico, com margem explícita para um cache frio. Registrar escopo, resultado e SHA da baseline, disponibilizando JUnit e relatório de avaliação quando aplicável. [Controle de concorrência e timeouts](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- **Processos opt-in.** Audit segue informativo, com teto de 15 pedidos e a variável desligada durante a validação do PR. Validar a autenticação dedicada usada pelo CLI e remover `copilot-requests: write` do token do job se o modo efetivamente usado não precisar dele. O refresh fica em modo leitura e operação verificável. A primeira execução agendada depende do YAML em `main`, branch padrão. Preços têm fonte e validade próprias, e a criação de um coletor de preços fica para uma evolução independente. [Eventos do Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) · [Agendamento no branch padrão](https://docs.github.com/en/actions/how-tos/troubleshoot-workflows)

## 4. Sequência de execução

| Tarefa | Depende de | Arquivos e trabalho | Verificação e saída |
| --- | --- | --- | --- |
| T-01 | Aprovação do plano | Reconfirmar SHA de `develop`, inventariar jobs, caminhos, comandos e branches. Criar `codex/github-actions-quality-gates` a partir do último `origin/develop`. Registrar a situação dos rulesets e o inventário no guia. | `git status --short`, `git rev-parse HEAD`, `gh workflow list --all` e consultas de regras e proteção. |
| T-02 | T-01 | Criar `tools/ci/resolve_scope.py` e `tests/governance_audit/test_ci_scope.py`. Cobrir o inventário de dependências entre Routing, modelos, web, gateway, runner, avaliações e visualizadores. | `python -m pytest tests/governance_audit/test_ci_scope.py -q`. Exercitar diff grande, histórico incompleto, renames, deleções, arquivos de controle, independência e falha de seleção. |
| T-03 | T-02 | Atualizar `routing-quality-gate.yml` e `ci-subprojects.yml` com os agregadores, a matriz necessária e a avaliação preservada. Atualizar o teste existente de cobertura do CI para validar as matrizes e os agregadores. Acionar validação de workflow quando um YAML de Actions mudar. Mapear a baseline pareada para uma única variável com SHA fixo. | Lint sintático e semântico dos YAMLs com actionlint. Validar comandos das duas plataformas e a matriz da seção 5. Rodar o Routing e as suites de modelos quando o plano tocar nesse domínio. |
| T-04 | T-01 | Atualizar `governance-agent-audit.yml` com `ready_for_review`, validação de pré-condições, verificação de prontidão do collector e documentação de conclusão. Atualizar `model-allowlist-refresh.yml` com relatório em artefato, resumo e erro técnico visível. | Lint dos dois YAMLs, teste local do Audit com fixtures, testes da ferramenta de refresh e validação das saídas com fixtures. Despacho manual controlado no branch do PR se elegível. |
| T-05 | T-03, T-04 | Aplicar pins e limites nos quatro YAMLs, criar `.github/dependabot.yml` para `github-actions` e fechar `docs/guides/github-actions.md` com dependências, troubleshooting, rollback e operação. | Conferir origem de cada SHA/digest, permissões de cada job, cache frio e quente e nenhuma credencial persistida em checkout. Conferir que relatórios estejam livres de tokens. |
| T-06 | T-05 | Comparar o branch com `develop`, rodar as suítes do workflow, verificar diff e publicar o branch. Abrir PR inicialmente em rascunho para `develop`, com evidência por plataforma, checklist de cobertura, métricas e ressalvas do Audit/refresh. Acompanhar os dois agregadores no SHA publicado. | `git diff --check origin/develop...HEAD`, `gh pr create --draft --base develop --body-file` com texto completo, `gh pr checks` e links dos runs. Marcar pronto após o sucesso dos checks e a conferência do comparativo. |

## 5. Casos de aceite e lançamento

| Mudança ou evento | Resultado exigido |
| --- | --- |
| Somente `apps/web/**` | Web em Linux e Windows, incluindo lint, tipos, unitários e build. Jobs Python só quando um arquivo compartilhado também os afetar. |
| Gateway, runner, telemetria ou arquivos consumidos pelas avaliações | Jobs afetados em Linux e Windows. Alterações do runner acionam gateway se compartilharem dependência. Mudar a baseline ou os arquivos consumidos pela comparação aciona avaliação pareada. |
| Allowlist, profiles, instruções, AgentCards ou YAML de Routing | Governança acionada na extensão pertinente. Os arquivos de modelo acionam suas suítes próprias. Alterar workflow aciona lint e valida os domínios do workflow alterado. |
| PR com documentação comprovadamente independente | Checks agregados presentes com motivo de exclusão explícito. Uma mudança documental lida pelos testes deve acionar a validação correspondente. |
| Diff indisponível ou arquivo de controle compartilhado | Todas as verificações potencialmente afetadas são selecionadas. |
| Falha deliberada, cancelamento ou job obrigatório pulado | O agregado nunca indica sucesso para um job selecionado sem sucesso. Validar a falha deliberada em simulação ou branch de teste temporário, sem adicioná-la ao PR final. |
| Draft convertido em pronto, PR de fork ou audit desligado | Pronto é elegível somente com a flag e demais guardas. Fork e flag ausente encerram antes de runtime ou credenciais. |
| Refresh com diferença ou fonte indisponível | Diferença válida aparece no resumo e no relatório. Falha técnica retorna erro e disponibiliza diagnóstico. Confirmar que os arquivos versionados seguem sem alterações. |

Para o Routing, reproduzir o comando de CI com `python -m pytest tests/routing_gate/ tests/governance_audit/ tests/operational_flow/ -m "slow or not slow"` e executar `tests/model_profiles/` e `tests/model_allowlist/` na cobertura condicional de modelos. Para subprojetos, preservar os comandos atuais dos quatro jobs e conferir nas evidências do Actions as validações por plataforma. Validar também os quatro comandos de sincronização da etapa mecânica e comprovar o comportamento de falha do relatório da avaliação pareada.

Antes de solicitar revisão, exigir zero perda de validações no mapa de casos e checks verdes no SHA do PR em Linux e Windows. Durante a adoção, comparar pelo menos dez execuções bem-sucedidas com mudanças equivalentes por workflow, observando mediana e p95 de duração e minutos de runner. Tratar economia como resultado medido. O ganho imediato verificável é que um PR somente de frontend deixa de iniciar os jobs Python sem dependência com o diff.

Após o merge e quando os mesmos checks estiverem publicados em `main` e `develop`, propor ao mantenedor ativar regras que exijam PR e os dois checks com GitHub Actions como origem. Validar um PR pequeno para cada base. Manter Governance · Agent Audit e Model Allowlist Audit fora dos checks obrigatórios, pois dependem de opt-in ou de fonte externa. Se a ativação prender PRs em status pendente, suspender somente a exigência afetada, restaurar o produtor e só então restabelecer a regra. [Regras disponíveis para rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)

**Aprovação humana em 01/12/2026.** O escopo aprovado vai até o PR com checks verdes. A ativação do Audit, o agendamento do refresh e as alterações de ruleset são decisões de implantação após o PR.
