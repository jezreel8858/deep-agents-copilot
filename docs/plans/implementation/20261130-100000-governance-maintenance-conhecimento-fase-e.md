---
status: COMPLETED
approved: true
approved_by: usuário
approved_at: "2026-11-30"
completed_at: "2026-11-30"
implementation_verification: passed_with_warnings
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_review_mode: direct
author: Codex
author_ref: Codex
plan_type: implementation
tier: full
created_at: "2026-11-30"
session_id: sess-evolucao-estabilizacao-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-evolucao-estabilizacao-20261130
parent_plan_ref: docs/plans/governance/20261130-100000-governance-maintenance-conhecimento-fase-e.md
related-planning-doc: docs/plans/governance/20261130-100000-governance-maintenance-conhecimento-fase-e.md
plan_ref: docs/plans/implementation/20261130-100000-governance-maintenance-conhecimento-fase-e.md
reviewer: null
reviewed_directly_by: Codex
review_mode: direct_review_approved_by_user
review_tier1: PASS
review_rounds: 1
review_verdict: PASS_WITH_NITS
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: Codex
rollback_plan: "Preservar o ponteiro publicado anterior e as cópias dos arquivos alterados. Restaurar somente esses alvos no lote e validar novamente o projeto, a revisão e a consulta."
allowed_files:
  - docs/plans/implementation/20261130-100000-governance-maintenance-conhecimento-fase-e.md
  - docs/plans/governance/20261130-100000-governance-maintenance-conhecimento-fase-e.md
  - deploy/local-chat-gateway/src/local_chat_gateway/projects_catalog.py
  - deploy/local-chat-gateway/tests/unit/test_projects_catalog.py
  - deploy/local-chat-gateway/src/local_chat_gateway/knowledge_refresh.py
  - deploy/local-chat-gateway/tests/unit/test_knowledge_refresh.py
  - deploy/local-chat-gateway/src/local_chat_gateway/knowledge.py
  - deploy/local-chat-gateway/tests/unit/test_knowledge.py
  - deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py
  - deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py
  - deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py
  - deploy/local-chat-gateway/tests/integration/test_governance_phase5.py
  - docs/agent-context/codegraph-guia-uso.md
  - docs/agent-context/context-mode.md
create_files:
  - deploy/local-chat-gateway/src/local_chat_gateway/knowledge.py
  - deploy/local-chat-gateway/src/local_chat_gateway/knowledge_refresh.py
  - deploy/local-chat-gateway/tests/unit/test_knowledge.py
  - deploy/local-chat-gateway/tests/unit/test_knowledge_refresh.py
---

# Fase E — plano técnico de recuperação e atualização incremental

O [Gate 1](../governance/20261130-100000-governance-maintenance-conhecimento-fase-e.md) aprovou o planejamento das melhorias 10 e 11. O [recibo da Fase D](20261130-090000-governance-maintenance-runtime-fase-d.md) estabelece a autorização e o vínculo por projeto usados como entrada para a recuperação.

## Diagnóstico e linha de base

- O catálogo do gateway já delimita projetos registrados e resolve seus módulos. A recuperação entra como contexto opcional depois das regras centrais e do contexto de stack, dentro do orçamento do compilador.
- O CodeGraph suporta `build --db` com atualização incremental por hash. Em dados descartáveis, foi possível copiar a geração anterior com backup SQLite, construir numa árvore separada e consultar a nova localização de um símbolo. A atualização reportou um arquivo alterado e um removido, preservou o arquivo estável e deixou a geração anterior disponível.
- No mesmo tipo de fixture, `git diff --name-status -z --find-renames` distinguiu adição, remoção e renome com espaços. A mesma revisão gerou delta vazio. O utilitário visual existente cobre casos básicos e continua como consumidor de diagnóstico.
- O Context Mode instalado oferece servidor MCP stdio. A busca do worktree também pode retornar memória agregada ou trechos sem arquivo verificável. Esse material serve como pista para localizar evidência. Para entrar no compilador, o resultado precisa resolver para uma fonte permitida na revisão local.
- A base focada passou em 120 testes do gateway e um teste do utilitário Git do visualizador.

## Contrato de recuperação

**Identidade e autorização.** A consulta recebe o projeto resolvido pelo gateway, a revisão publicada e termos delimitados do pedido. Reaproveita a autorização aos arquivos do projeto e as fontes canônicas já permitidas. A chave inclui ID do projeto e raiz canônica para impedir que um nome reaproveitado receba dados de outro repositório. Conservar o fluxo do gateway quando o projeto, a fonte ou a geração estiverem indisponíveis.

**Registro.** Representar ID, projeto, repositório, branch, commit, arquivo, símbolo, categoria, trecho, evidência, confiança, validação e atualidade. A evidência informa fonte da descoberta e faixa ou referência no arquivo. Validar o trecho em conteúdo rastreado na revisão antes de declará-lo verificado. Resultados de impacto ou de busca sem evidência suficiente permanecem como inferência ou como ainda não verificados. Se a revisão mudar, a datação distingue material obsoleto e substituído.

**Fontes.** Usar o CodeGraph para símbolos e relações. Usar o Context Mode já disponível no host para localizar referências de projeto, com consulta escopada e aceitação apenas de caminhos e trechos revalidados. Quando acesso ao Context Mode estiver indisponível ou o resultado não trouxer origem, registrar essa condição e continuar com fontes verificáveis. Reusar bindings, scanner, documentação, registros de ADRs, DDD, contratos de integração e saídas de extração de regras já materializadas como fontes. Regras de negócio, decisões e padrões só recebem esse rótulo com evidência explícita. Legado tolerado e antipadrões ficam identificados.

**Contexto.** Ordenar por relevância, verificação e atualidade, deduplicar por origem e aplicar o orçamento já existente. Exibir o trecho como dado com citação, preservando as regras do compilador. Tratar texto recuperado como evidência e descartar registros incompatíveis com o projeto ou a revisão. A ausência de fonte adequada aparece na observabilidade do turno sem bloquear o fluxo existente.

## Atualização e publicação

1. Expor `python -m local_chat_gateway.knowledge_refresh --project ID`. Usar o registro de projetos como fonte do caminho e da branch configurada. Para bindings anteriores, usar a branch simbólica local quando identificável. Uma branch ausente ou HEAD destacado exige uma ref configurada antes da atualização.
2. Ler a ref local e comparar o SHA com o manifesto do projeto. Em commit igual, retornar sem copiar árvore ou chamar o indexador. Quando o SHA anterior for ancestral, classificar adições, mudanças, renomes e remoções. Em branch diferente, histórico divergente ou base ausente, prever reconstrução. A árvore preparada contém apenas arquivos rastreados do commit escolhido, com rejeição de entradas que escapem do diretório. O comando mantém a branch e a árvore de trabalho de origem.
3. Preparar uma geração fora do checkout, no armazenamento local do gateway. Fazer backup consistente do SQLite do CodeGraph para o estágio incremental. Consultar o impacto pelo CodeGraph e usar o delta confirmado pelo Git para os caminhos removidos ou renomeados. A geração ativa continua disponível para leitores durante o preparo. O Context Mode continua sendo consultado na fonte existente, e seus resultados passam pelo filtro de revisão.
4. Validar o arquivo do índice, os metadados de revisão e os resultados mínimos antes de substituir atomicamente o manifesto que aponta para a nova geração. Serializar a publicação por projeto e verificar a revisão publicada esperada para que uma execução atrasada não sobrescreva uma mais nova. Falha ou interrupção conserva a publicação anterior. Manter o último estado publicado necessário ao rollback e permitir reexecução a partir da fonte Git. Registrar contagens do delta, motivo da estratégia, SHA e resultado, sem incluir conteúdo.
5. Executar o comando manual por projeto. Um agendador externo pode usar a mesma entrada. Serviços, índices e arquivos de outros projetos seguem o mesmo limite de autorização do gateway.

## Microtarefas e verificação incremental

Rodar da raiz do repositório com os caminhos dos pacotes locais.

```powershell
$env:PYTHONPATH = "$(Resolve-Path 'tools/headless-governance-runner/src');$(Resolve-Path 'deploy/local-chat-gateway/src')"
$env:PYTHONDONTWRITEBYTECODE = '1'
```

- [x] **T-01** Acrescentar branch opcional ao projeto registrado e validar seleção de projeto, raiz e ref. Preservar os bindings anteriores.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/projects_catalog.py`, `deploy/local-chat-gateway/tests/unit/test_projects_catalog.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_projects_catalog.py`.
- [x] **T-02** Classificar um diff NUL-delimitado entre revisões, com renomes, remoções, histórico divergente e ausência de alterações. Fixar os casos em repositórios temporários.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/knowledge_refresh.py`, `deploy/local-chat-gateway/tests/unit/test_knowledge_refresh.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_knowledge_refresh.py -k git`.
- [x] **T-03** Preparar o índice incremental com SQLite backup do CodeGraph, validar a geração e publicar atomicamente o ponteiro. Exercitar recuperação, concorrência e rollback.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/knowledge_refresh.py`, `deploy/local-chat-gateway/tests/unit/test_knowledge_refresh.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_knowledge_refresh.py`.
- [x] **T-04** Normalizar resultados e revalidar origem, ref, arquivo, linhas e escopo. Separar categoria, status de validação e atualidade. Cobrir fontes locais, CodeGraph e a consulta ao Context Mode quando disponível.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/knowledge.py`, `deploy/local-chat-gateway/tests/unit/test_knowledge.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_knowledge.py`.
- [x] **T-05** Encaminhar resultados relevantes ao compilador com limite de bytes, ordenação determinística e escopo do projeto ativo. Cobrir ausência de índice, indisponibilidade de provedor e isolamento no ponto de entrada.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/knowledge.py`, `deploy/local-chat-gateway/tests/unit/test_knowledge.py`, `deploy/local-chat-gateway/src/local_chat_gateway/governance_pipeline.py`, `deploy/local-chat-gateway/src/local_chat_gateway/api/routes.py`, `deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py`, `deploy/local-chat-gateway/tests/integration/test_governance_phase5.py`.
  - `verification_command` `.\deploy\local-chat-gateway\.venv\Scripts\python.exe -m pytest -c deploy/local-chat-gateway/pyproject.toml -q deploy/local-chat-gateway/tests/unit/test_knowledge.py deploy/local-chat-gateway/tests/unit/test_governance_pipeline.py deploy/local-chat-gateway/tests/integration/test_governance_phase5.py`.
- [x] **T-06** Registrar comando manual, fontes usadas, métricas da publicação e instrução de devolução ao ponteiro anterior. Anexar evidências ao plano.
  - `responsavel` Codex. `paralelizavel` false.
  - `target_files` `deploy/local-chat-gateway/src/local_chat_gateway/knowledge_refresh.py`, `deploy/local-chat-gateway/tests/unit/test_knowledge_refresh.py`, `docs/agent-context/codegraph-guia-uso.md`, `docs/agent-context/context-mode.md`, `docs/plans/governance/20261130-100000-governance-maintenance-conhecimento-fase-e.md`, `docs/plans/implementation/20261130-100000-governance-maintenance-conhecimento-fase-e.md`.
  - `verification_command` `.\.venv\Scripts\python.exe -m tools.governance_sync --check`.

## Critérios de aceitação e regressão

- Comprovar recuperação de símbolo e de trecho com caminho, faixa e commit, filtragem por projeto, separação entre regra e inferência e rejeição de resultado de revisão anterior. Exercitar alteração de configuração e fontes indisponíveis.
- Usar Git real em repositórios temporários para SHA idêntico, commit novo, renome, remoção, mudança de branch, histórico divergente, falha e retomada, refrescamento integral e publicação concorrente. Uma falha depois de preparar a geração conserva o estado publicado.
- Validar o caminho normal do compilador e do gateway. Rodar a suíte completa do gateway, os testes do visualizador Git e o gate canônico `tests/routing_gate`, `tests/governance_audit` e `tests/operational_flow`. Executar `python -m tools.governance_sync --check`. Identificar provas com ferramentas reais e dublês, com limites do host verificados.
- Examinar o patch em relação aos alvos aprovados. Qualquer necessidade de escrever outro arquivo ou alterar a interface de um provedor exige revisão do Gate 2.

## Blast radius e reversão

Somente os projetos habilitados no catálogo são elegíveis. O maior risco é publicar um índice parcial ou deixar uma evidência circular fora do projeto. Preservar o manifesto anterior e o artefato por ele referenciado até validar a revisão sucessora. Reverter o ponteiro por projeto, desfazer somente o patch do lote e rodar a consulta com validação de escopo e revisão. As entradas da memória externa permanecem no armazenamento do provedor.

## Parecer do Revisor Cético Pré-HITL (R-064)

Revisão direta do Codex, conforme a instrução de trabalhar sem subagentes. A independência é a ressalva registrada. A revisão considerou mistura de projetos, resposta sem origem, concorrência na publicação e queda antes da promoção. Os casos correspondem às microtarefas de teste. As consultas reais ao Context Mode no gateway dependem do transporte e da identidade de fonte disponíveis e serão verificadas na implementação.

## Aprovação humana (R-064)

Gate 2 aprovado pelo usuário em 2026-11-30.


## Recibo de execução da Fase E

- **Recuperação.** O gateway usa o projeto vinculado para localizar o manifesto correspondente. Os resultados do CodeGraph, do Context Mode e dos documentos Git são relidos do blob no commit publicado. Cada trecho elegível leva projeto, commit, caminho, faixa e fonte de descoberta. O compilador acrescenta esses dados depois das regras centrais e da stack, dentro do orçamento.
- **Context Mode.** A consulta stdio usa o escopo do worktree e pode completar em segundo plano. Consultas equivalentes para a mesma raiz e revisão reaproveitam candidatos por até 45 segundos, com revalidação pelo Git. A prova nativa confirmou uma consulta vazia em um repositório descartável. Candidatos positivos e resultados fora do projeto foram verificados com uma resposta MCP simulada e blobs Git reais.
- **Atualização.** O comando `python -m local_chat_gateway.knowledge_refresh --project ID` lê a ref local, calcula deltas com nomes NUL-delimitados, prepara o CodeGraph e publica um manifesto atômico por projeto. O resultado inclui estratégia, motivo, revisão e contagens. A opção `--rollback` alterna para a geração anterior disponível. Se a ref atual estiver adiante, o gateway omite essa geração antiga até que a revisão volte a corresponder.
- **Falha e isolamento.** O teste nativo do CodeGraph reconstruiu um símbolo com outro nome de arquivo sem alterar o checkout. Fixtures Git comprovam adição, remoção, divergência, troca de branch, execução repetida sem reindexar, falha seguida de retomada e comparação concorrente do estado publicado. As provas de leitura cobrem travessia, outro projeto com o mesmo ID, arquivo local alterado e versão fora da revisão publicada.

### Verificação final

- Gate canônico de CI, **1.153 testes passaram e 5 falhas esperadas**. Visualizador CodeGraph, **9 passaram**. Sincronização, **21 artefatos e zero divergências**.
- Gateway, **415 passaram em cada uma das duas rodadas finais**. Em ambas falhou `test_caracterizacao_emit_chat_trace_sem_trace_id_gera_ids_distintos`, caso já intermitente em fases anteriores. O teste espera 10 ms pelo despacho assíncrono e passou quando executado isoladamente. A estabilização desse teste está registrada para a Fase F.
- Revisão direta do Codex sobre o diff da Fase E, comparado à lista aprovada. `git diff --check` passou. A documentação de uso e os testes permanecem no checkout.
