---
title: Deterministic Runtime Enforcement
status: APPROVED
approved: true
author: '@codex'
plan_type: governance
created_at: '2026-12-03'
date: '2026-12-03'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
session_id: sess-deterministic-runtime-enforcement
workflow_trace_id: wf-20261203-235423-deterministic-runtime-enforcement
plan_ref: docs/plans/governance/20261203-233325-deterministic-runtime-enforcement.md
parent_plan_ref: N/A — plano raiz
related-planning-doc: N/A — evolução independente
baseline_commit: 422ed95803e67f5f57b1c2f9effb52a3944b54c1
intencao_plano: evolutivo
review_verdict: PENDING
review_tier1: PENDING
review_rounds: 0
reviewer: null
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 0
  blockers: 0
  majors: 0
  minors: 0
  nits: 0
  last_verdict: null
  author_ref: '@codex'
---

# Deterministic Runtime Enforcement

## 1. Objetivo e base de trabalho

Evoluir os controles já existentes para que uma regra seja classificada como determinística somente quando houver evidência da decisão e de sua aplicação no caminho real de execução. Preservar os 15 agentes, contratos públicos, Graph-First, Flat Delegation, R-064, HITL, sandbox e uso nativo do Copilot no IntelliJ. O trabalho começa por caracterização somente leitura. Cada mudança produtiva será justificada por uma lacuna reproduzível e terá seu território aprovado antes da execução.

### M-01 — Baseline e situação do plano anterior

Em 2026-12-03, `git ls-remote origin refs/heads/develop refs/pull/101/head` confirmou `develop` em `422ed95803e67f5f57b1c2f9effb52a3944b54c1` e o HEAD do PR #101 em `19c2e664d6a717b3c670d6506afa28eb367af072`. A leitura do commit no clone descartável confirmou o HEAD do PR como segundo pai e `git merge-base --is-ancestor` retornou 0. O primeiro pai é `747dd3c485e6ba1b3c7141ba8db99ca7c0238f2d`, merge do PR #100. A árvore fixada é `ba3ad0c28eeba541413468e76292ae19f53cff2f`. Para reproduzir, obtenha o commit exato em clone isolado e verifique a árvore com `git rev-parse HEAD^{tree}`. [PR #101](https://github.com/jezreel8858/deep-agents-copilot/pull/101), [PR #100](https://github.com/jezreel8858/deep-agents-copilot/pull/100)

A matriz abaixo foi revalidada com arquivos versionados lidos via `git show <baseline>:<caminho>`. Uma fixture PowerShell executou cópias exatas dos scripts desse commit em diretório descartável, com telemetria externa desabilitada no ambiente do teste. Chamadas sintéticas de A e B produziram `allow → deny`. O reset sintético de B entre chamadas de A removeu o estado compartilhado e permitiu a segunda chamada de A. Uma ferramenta intermediária reiniciou a contagem, JSON inválido retornou `allow` e o marcador sintético apareceu no log. O trecho de leitura/incremento/gravação segue sem sincronização explícita. Perda de atualização sob concorrência e comportamento real no host seguem para sondagem. A fixture comprova comportamento do script com essas entradas. A disponibilidade nativa de IDs e eventos exige prova própria.

Os dois planos anteriores, de governança (`20261203-202236`) e implementação (`20261203-203901`), estão presentes somente como arquivos locais não rastreados e ausentes na árvore fixada. Ambos registram `DRAFT`, `approved: false`, revisão prévia pendente e veredito pós-execução vazio. As pendências locais abrangem IntelliJ por origem de chamada, VS Code/CLI e verificação de efeito em SDK, Gateway, Runner e adapters. O merge confirma integração de código. A equivalência operacional por host permanece sujeita às evidências de homologação. As alterações locais preexistentes foram preservadas e consultadas exclusivamente para verificar a situação declarada dos planos. Esta evolução mantém aprovação própria.

## 2. Diagnóstico inicial e decisões de reúso

| Controle | Evidência no checkout | Lacuna e ação proposta |
|---|---|---|
| Escopo e concorrência | `.github/hooks/ctx-sequence-guard.{ps1,sh}` usam um arquivo de sequência por diretório. No PowerShell, leitura, incremento e gravação estão nas linhas 75–88. Os resets são scripts separados e registrados em `.github/hooks/context-mode.json`. | A leitura confirma a ausência de sincronização explícita. A fixture PowerShell reproduziu interferência e reset cruzado. Caracterizar a corrida com chamadas paralelas e provar atualização segura no candidato. `EXTEND_REQUIRED` onde o host entregar identidade confiável. |
| Sequência e lote, R-046/R-059 | No PowerShell, linhas 60–94, o guard reconhece nomes exatos de `ctx_execute` e ferramentas intermediárias removem o estado. | A fixture confirma que uma ferramenta intermediária reinicia a contagem. Caracterizar nomes qualificados e lote em ambos os shells e distinguir alvos, chamadas, lote e turnos. Qualquer extensão depende do contrato normativo e do risco de falsos positivos. |
| Budget, retry e breaker, R-060 | `runner/budget.py:25–27,65–77` define cinco turnos e registra premium requests em contador próprio. O excedente é sinalizado após incremento. | Inspecionar chamadores e testar se a decisão chega antes de qualquer efeito no sexto turno. Caracterizar checkpoint no quarto, timeout real e retomada. `REUSE_EXISTING` para Budget e ciclo base, com extensão apenas onde houver falha comprovada. |
| Falhas e exposição de logs | `context-mode.json` emite `allow` quando falta o script na entrada Bash. `ctx-sequence-guard.ps1:41–44,54–65,99–101` grava preview do payload e emite `allow` em falhas. | Eliminar o preview nas duas variantes. Ausência de script e entrada malformada exigem degradação observável conforme a matriz M-03. A autorização crítica exige prova positiva no ponto que controla o efeito. `EXTEND_REQUIRED`. |
| Capabilities, território e autorização | `governance_runner/policy.py:20–50,74–95` oferece decisões de operação, escopo e aprovação. `runner/sdk_adapter.py:366–368` consulta escopo. O Gateway tem `permission_policy.py` e `plan_attestation.py`. | Mapear quem resolve e aplica catálogo, frontmatter, modo, despacho, host, territórios, ferramentas e `skill_phases`. Comprovar bypass ou divergência antes de alterar. `REUSE_EXISTING`. |
| Receipts, efeito e progressão | `tools/hooks/validate_step_receipt.js:506,634–683` já verifica território, arquivos e conformidade. `tools/hooks/receipt_mcp.js` provê o contrato existente. O validador também extrai correlação do texto (linhas 247–255). | Verificar se entradas de texto podem servir como identidade decisória, como arquivos são atribuídos com worktree suja ou concorrente e em que ponto o resultado impede progressão. `REUSE_EXISTING`, com extensão se o teste demonstrar insuficiência. |
| Estado, contratos e telemetria | Gateway mantém `session_store.py`, `checkpoint_engine.py`, `event_mapper.py` e `telemetry.py`. A descoberta passa por Agent Root, catálogo, grafo, contratos de skills e bundles. | Verificar pontos de leitura e escrita, escopo de retomada, gates de progressão, sintomas de duplicação e trabalho já entregue. Reusar SessionStore dentro do Gateway, preservando a independência da IDE. Ganhos opcionais comprovados são `EXTEND_BENEFICIAL`. |

Na caracterização, cada linha será detalhada por regra e superfície com fonte normativa, implementação, estado e chave, evento e confiança dos campos, decisão, aplicação e efeito, teste existente, lacuna reproduzida, custo e classificação. Use `GUIDANCE_REQUIRED` para regras que dependem de interpretação sem evento confiável, `NOT_JUSTIFIED` para mudanças sem benefício demonstrado e `BLOCKED` quando uma pré-condição necessária estiver indisponível.

## 3. Arquitetura e decisões a validar

**Antes.** Hooks Bash/PowerShell decidem uma sequência local e compartilham estado de diretório. Runner e Gateway têm pontos próprios de autorização e orçamento. O MCP de receipts e o Stop hook validam entregas. O vínculo entre decisão, efeito e progressão deve ser conferido em cada adapter.

**Depois.** Agents, prompts, skills e workflows continuam definindo responsabilidades, conhecimento e gates. Hooks e adapters extraem fatos confiáveis conforme o host. O Kernel e os componentes de governança existentes decidem nos caminhos aplicáveis. O adapter preventivo aplica a decisão antes do executor. O receipt correlaciona o efeito verificável e condiciona a progressão. OpenTelemetry e o log estruturado existente registram a decisão e o resultado observável.

| Árvore existente | Destino proposto |
|---|---|
| `.github/hooks/context-mode.json`, `ctx-sequence-guard.sh`, `ctx-sequence-guard.ps1`, `ctx-sequence-reset.sh`, `ctx-sequence-reset.ps1` | Estender entradas existentes, isolar o estado quando a identidade permitir, eliminar preview de payload. Manter paridade com os mesmos casos. |
| `tools/headless-governance-runner/src/governance_runner/` → `policy.py`, `runner/budget.py`, `runner/sdk_adapter.py`, `telemetry/` | Preservar as fronteiras. Alterar apenas o proprietário da decisão ou seu ponto de aplicação quando os testes mostrarem a lacuna. |
| `deploy/local-chat-gateway/src/local_chat_gateway/` → `session_store.py`, `sdk_session.py`, `permission_policy.py`, `plan_attestation.py`, `checkpoint_engine.py`, `telemetry.py` | Reusar no Gateway. Extensão condicionada a regressão reproduzida nesse caminho. |
| `tools/hooks/receipt_mcp.js` e `tools/hooks/validate_step_receipt.js` | Preservar o serviço e o schema. Reforçar correlação e provas através dos pontos existentes, com teste de compatibilidade. |
| `.github/agents/`, catálogo, grafo, skills, `tools/export_bundle.py` e adapters gerados | Usar como fontes e alvos de verificação de paridade. Qualquer divergência comprovada exige escopo próprio na fase executiva. |

### Estado, sequência e retry

#### M-02 — Transições de sequência

A norma R-046/R-059 exige consolidação dos alvos conhecidos e admite lote via `ctx_batch` ou script iterativo consolidado. A skill `.github/skills/context-mode/SKILL.md` §§ 4–4.1 descreve o corte comportamental de chamadas unitárias consecutivas. O guard versionado, que tem seu próprio limiar preventivo, incrementa ao reconhecer `ctx_execute`/`ctx_execute_file` exatos, nega a segunda chamada consecutiva reconhecida e apaga o contador em outra ferramenta. Caracterizar norma e aplicação separadamente, incluindo a diferença entre a segunda chamada negada no hook e a terceira proibida no guidance após duas chamadas executadas.

| Transição | Tratamento a preservar ou verificar |
|---|---|
| Chamadas unitárias consecutivas no mesmo plano observável | Preservam a sequência do guard enquanto reconhecidas. Fragmentação é observável quando há evidência de múltiplos alvos já conhecidos e decomposição por alvo sem dependência. Testar a fronteira atual e isolar a identificação do fornecedor e da ferramenta. |
| Ferramenta intermediária | Encerra a sequência mecânica vigente. A obrigação de lote continua na tarefa. Determinar se a chamada foi dependência técnica ou fragmentação requer contexto quando os eventos não fornecem a relação. |
| Batch consolidado | Encerra a sequência unitária. Validar o agrupamento quando os alvos conhecidos forem observáveis, incluindo o script iterativo em uma única chamada permitido pela norma. |
| Operação independente ou dependência legítima | Permitir quando a independência ou a dependência é comprovável. Exemplo de dependência legítima é uma leitura de alvo revelado pelo resultado anterior. Duas chamadas a `ctx_execute` por si sós são evidência insuficiente de fragmentação. Registrar falsos positivos do guard atual e manter a decisão semântica em guidance quando faltarem fatos. |
| Mudança legítima de estratégia | Distinguir de repetição e de operação independente usando a estratégia observável e o contexto do timeout. A ausência desses fatos exige decisão semântica. Mudança de estratégia, por si, não redefine ciclo nem orçamento. |

Se um ajuste dessa fronteira exigir mudança de R-046, R-059, R-060 ou de seu contrato operacional, documentar semântica vigente e candidata, justificativa, cenários positivos e negativos, impacto por host e falsos positivos. Exigir aprovação explícita antes da alteração. Preservar a semântica vigente durante a caracterização. Usar apenas alvos conhecidos no momento da decisão.

- Derivar o escopo da identidade de workspace, sessão, workflow e ciclo que o runtime consegue atestar. Incluir despacho onde houver identidade própria e vínculo com o ciclo pai. Um reset só pode afetar o escopo comprovado. Com identidade insuficiente, degradar o controle de eficiência explicitamente. Estado legado, ausente ou corrompido exige recuperação verificável ou degradação, sem adivinhar contadores. Estado do hook, se necessário, usa raiz controlada, atualização atômica e coordenação por chave com tempo limitado. Deduplicar por evento confiável e tratar fora de ordem sem retroceder estado.
#### M-05 — Ciclo, Budget e recuperação

Uma sessão pode conter vários ciclos autorizados. Ciclo é a unidade de orçamento do runtime. Tool turn é a oportunidade de ferramentas reconhecida pelo runtime, com zero ou mais tool calls no fan-out observado. Tool call é uma invocação individual. Premium request é unidade de custo obtida da fonte existente. Despacho é atribuição de responsabilidade vinculada ao ciclo. Retry é repetição controlada da mesma operação ou etapa sob a política aplicável.

| Fronteira | Regra de contabilização e efeito |
|---|---|
| Abertura | Criar saldo a partir da transição de ciclo reconhecida pelo lifecycle existente. Retomadas, resets de sequência, erros e despachos não abrem novo ciclo por si. |
| Reserva e execução | Reservar uma vez por fronteira confiável antes do primeiro efeito. Fan-out paralelo compartilha a reserva quando pertence ao mesmo turno. Deduplicar pelo identificador atestado. `PreToolUse` isolado serve para observar chamadas, e a contagem de turnos depende da fronteira do runtime. |
| Negação e conclusão | Registrar chamadas negadas separadamente. Uma negação dentro de turno já aberto não cria reserva extra nem devolve a anterior. Tentativa rejeitada antes da abertura não cria turno contabilizado. Conclusão encerra o trabalho ou entrega ao lifecycle a próxima transição. |
| Quarto turno e checkpoint | Se ainda houver trabalho ao concluir o quarto turno, acionar checkpoint/breaker de ciclo conforme R-060, preservar a evidência e finalizar ou pedir esclarecimento conforme R-027. Verificar nos chamadores o instante do fechamento e a persistência. |
| Quinto e sexto turnos | Somente usar o quinto quando a política vigente e o checkpoint permitirem fechamento, validação conclusiva ou recuperação autorizada ainda dentro do escopo. Trabalho novo, breaker ativo, aprovação ausente ou checkpoint pendente impedem esse uso. A interpretação de elegibilidade será caracterizada antes de qualquer mecanização e diferenças normativas exigem aprovação. Negar o sexto antes do efeito nos caminhos com interceptação comprovada. |
| Retomada, delegação e encerramento | Recarregar o saldo, o breaker e as evidências anteriores. Despachos e retries vinculados ao mesmo ciclo usam a contabilização desse ciclo, sem duplicar eventos. Encerramento é explícito no lifecycle. Se faltar vínculo ou evento confiável, preservar guidance e declarar a fronteira não observável. |

A regra de **um retry com troca de estratégia** aplica-se ao timeout de ferramenta no contexto normativo de `ctx_execute`/`ctx_batch`. Correlacionar a tentativa com a operação, exigir diferença material observável (como uso de mecanismo de execução distinto ou consolidação diferente demonstrável) e rejeitar diferenças cosméticas de argumentos. Com efeito incerto, reconciliar antes de repetir. No segundo timeout, abrir o breaker aplicável, guardar evidências e impedir novos despachos onde o mecanismo controle esse efeito. Falha comum não se classifica como timeout. Retry de etapa, retry de build/testes e recuperação de infraestrutura seguem seus contratos existentes e serão caracterizados separadamente. Retomada autorizada restaura o estado anterior, e nova operação legítima tem identidade própria. Reusar Budget, lifecycle e mecanismos de recuperação existentes.

### Autorização, receipts e telemetria

- Aplicar menor privilégio usando modo, papel, ferramenta disponível, entrega de skill na fase e território resolvidos por fonte confiável. Registrar separadamente skill disponível, descoberta, entregue, utilizada e comportamento observado. Exigir aprovação vigente e plano da revisão correta antes de operação abrangida. Aplicar a matriz de falhas M-03 no ponto responsável.
- Vincular receipt a sessão, despacho, executor, etapa e revisão/hash do plano. Usar observação atribuível de arquivos criados e alterados, comandos e validações. Confrontar com `allowed_files` e efeito exigido. Sem atribuição suficiente, ou com replay, divergência, validação falha ou efeito obrigatório ausente, reter progressão. Verificar efeitos de concorrência, árvore suja e caminhos físicos.
- Registrar somente campos permitidos como identificador opaco, evento, ferramenta normalizada, política, reason code, capacidade, decisão, efeito verificável, duração e referências de evidência. Correlacionar retry, orçamento, breaker, degradação e receipt. Separar decisão de efeito observado. Testar ausência de conteúdo, tokens, credenciais, dados pessoais, caminhos e argumentos sensíveis com marcadores sintéticos. Usar a infraestrutura existente e deduplicar no ponto proprietário.

### M-03 — Matriz de falhas por responsabilidade

| Responsabilidade | Resposta e evidência exigida |
|---|---|
| Autorização e segurança | Fail-closed no ponto que controla o efeito. Sem prova obrigatória, impedir a mutação e preservar R-064, sandbox e HITL. Se o hook puder falhar sem negar, exigir o gate no executor que controla o efeito ou restringir a operação a caminho já protegido. |
| Eficiência operacional | Degradar explicitamente, preservar guidance e usar a resposta de continuidade ou ausência de decisão documentada pelo host. Um `allow` desse hook significa somente que o controle de eficiência não barrou a chamada. Os gates de segurança continuam responsáveis pela autorização. |
| Telemetria | Best-effort quando aplicável. Registrar indisponibilidade em canal existente independente quando disponível e testar falha simultânea dos canais. Sem meio observável, registrar a limitação na homologação. A decisão e os dados indispensáveis para comprová-la continuam sob responsabilidade do executor. |
| Validação detectiva | Registrar validação indisponível e tratar o efeito como não verificado. Preservar evidência existente para reconciliação. |
| Progressão de etapas | Reter progressão se receipt, correlação, evidência do efeito ou validação indispensável estiver ausente ou inválida. Retomar pelo mecanismo existente depois de reconciliar. |

Usar somente respostas aceitas pelo host e registrar degradação no canal apropriado. As classificações do plano não são novos estados de hook, execução ou receipt. Testar dependência ausente, erro de estado, payload incompatível, falha de logging, script ausente e timeout. Provar continuidade da IDE para falha exclusiva de eficiência e ausência de efeito para falha de autorização.

## 4. Matriz de homologação por host

### M-04 — Provas antes das extensões

| Marco por host | Evidência e momento |
|---|---|
| A. Caracterização da baseline | Capturar SHA, host, SO, versão, configuração, fluxo e comportamento atual. Distinguir fixture do script de observação nativa. |
| B. Sondagem de viabilidade | Antes de autorizar a implementação dependente, comprovar estabilidade e origem de IDs de sessão, chamada e ciclo quando disponíveis, eventos de início/fim, ferramenta e delegação, argumentos/resultados, fronteiras de tool turn, timeout e interceptação preventiva com ausência de efeito. |
| C. Validação automatizada | Executar testes de componente, fixtures de contrato e regressões, mantendo identificável o que foi simulado. |
| D. Homologação do candidato | Repetir os cenários nativos da baseline e da sondagem, com aprovação e negação observáveis e versão comparável. |
| E. Validação sistêmica | Consolidar matriz de efetividade antes/depois, compatibilidade, custos e riscos remanescentes. |

Priorizar Copilot nativo no IntelliJ em Windows em A e B, separando sessão principal, slash prompt e subagent. Se a evidência depender de operador, B funciona como checkpoint humano antes da extensão afetada. Fixtures podem testar parsing e comportamento do script. IDs, eventos e limites observados somente em fixtures não comprovam capacidade nativa. Se o host não expuser uma capacidade, preservar guidance e bloquear apenas a extensão dependente, desde que os demais caminhos possam prosseguir com segurança. Rodar o cenário nativo sem Gateway ou runner headless.

Até medir cada combinação de host e controle, o estado inicial é `UNVERIFIED`. Documentação e testes de contrato orientam a sonda. Homologação registra versão, SO, configuração, evento e formato real, origem da identidade de sessão/chamada, argumentos e resultado observáveis, interceptação nativa/MCP/delegada, fronteira de turno, timeout, possibilidade de negação e evidência do efeito.

| Host | Verificação prioritária |
|---|---|
| Copilot IntelliJ nativo | Primeira sondagem real e primeira homologação do candidato. Confirmar o carregamento dos hooks, SessionStart, Pre/PostToolUse, erros, Stop e eventos delegados disponíveis. Rodar duas sessões simultâneas, retomada, negação sem efeito e ausência de dependência sem bloquear a IDE indiscriminadamente. |
| Copilot VS Code e CLI | Validar os dois hosts separadamente, incluindo formato e versão do harness, negação, IDs opcionais, cobertura MCP e comportamento distinto de erro e timeout. [VS Code](https://code.visualstudio.com/docs/agent-customization/hooks), [GitHub Copilot Hooks](https://docs.github.com/en/copilot/reference/hooks-reference) |
| Copilot SDK e Headless Runner | Testar SDK real e harness automatizado separadamente. Medir callbacks, identidade, gate antes do efeito, turno, timeout e ferramentas que passam fora de cada callback. [Copilot SDK Hooks](https://docs.github.com/en/copilot/how-tos/copilot-sdk/features/hooks) |
| Local Chat Gateway | Testar autorização, política, persistência, despacho, progressão, restart e sessões concorrentes pelo fluxo normal. |
| Codex, Claude e demais adapters/bundles suportados | Inventariar o contrato exportado e os eventos reais por versão. Executar sondas inofensivas em workspaces descartáveis e registrar capacidades ausentes ou indisponibilidade de acesso. |

Marcar `PREVENTIVE_VERIFIED` com teste de decisão antes da invocação e prova de ausência de efeito. Marcar `DETECTIVE_VERIFIED` com detecção atribuível e evidência do efeito já ocorrido. `CONTRACT_VERIFIED` indica testes de contrato apenas. `GUIDANCE_REQUIRED` identifica dependência comprovada de comportamento. `UNSUPPORTED` requer evidência de ausência de capacidade no host, e `UNVERIFIED` cobre validação pendente. Aplicar a classificação por controle e caminho, inclusive para eventos que o host não expõe.

## 5. Fases, arquivos e critérios de avanço

### M-06 — Escopo proporcional

| Classe | Tratamento |
|---|---|
| A. Núcleo obrigatório | Eliminar logging de payload bruto. Garantir atualização concorrente segura, isolamento quando houver identidade confiável, reset e lifecycle corretos, degradação observável dos hooks e preservação dos controles existentes. |
| B. Extensões condicionadas | Budget, retry, Circuit Breaker, capabilities, receipts, autorização e telemetria produtiva só mudam por lacuna reproduzida ou benefício demonstrado e proporcional, com viabilidade comprovada no host aplicável. A caracterização e a proteção contra regressão continuam obrigatórias. |
| C. Oportunidades opcionais sem justificativa | Registrar como `NOT_JUSTIFIED` e manter fora do território executivo enquanto não houver evidência proporcional. |
| D. Capacidades ausentes | Classificar por host com evidência, preservar guidance indispensável e manter o caminho crítico protegido. |

Para cada oportunidade, registrar problema, evidência, impacto, mecanismo existente, decisão de reutilização/extensão, custo, teste, aceite e limitação por host. Aplicar **eliminar → reutilizar → estender → criar somente quando indispensável**. Preferir correção local quando a necessidade é de um único adapter. Preservar a arquitetura e os contratos dos PRs #100 e #101, inclusive o Kernel, o motor de políticas, a persistência, o MCP, os 15 agentes, a orquestração, os receipts e a telemetria existentes. Manter desativados os protocolos embarcados e o sincronizador retirados pelo PR #101. Permissões e território permanecem limitados ao escopo formal aprovado.

O responsável pela execução a partir deste planejamento será o Codex atuando diretamente, com revisão individual e aprovação do usuário nos gates aplicáveis. Os caminhos da árvore da seção 3 são candidatos, sujeitos à evidência e ao plano executivo com `allowed_files` exatos por etapa. As suítes existentes orientam o território de testes. Cada fase depende da evidência e do gate da anterior.

| Fase | Entrega e aceite | Rollback |
|---|---|---|
| 0. Caracterização | Reproduzir a baseline fixada em ambiente descartável e inventariar Agent Root, Graph-First, adapters, callbacks, SessionStore, Kernel, Budget, catálogo, skills, receipts e OTel. Caracterizar lacunas e métricas. Após revisão e aprovação formal deste plano no Gate 1, elaborar o plano executivo vinculado. A sondagem nativa e, quando aplicável, o checkpoint de operador antecedem a autorização de cada extensão dependente. | Descartar fixtures temporárias. |
| 1. Hooks e estado | Cobrir dois workspaces e duas sessões no mesmo workspace, chamadas concorrentes, reset, duplicação, eventos invertidos, checkpoint, reinício, estado obsoleto/corrompido, JSON ausente/inválido e script/dependência indisponível. Verificar Windows/PowerShell e Linux/Bash. | Reverter a fase por adapter e isolar estado incompatível. Manter autorização crítica no executor que a aplica. |
| 2. Sequência, budget e retry | Caracterizar lote válido, fragmentação indevida, ferramenta intermediária, operações independentes, dependências legítimas, nomes qualificados, quarto/quinto/sexto turno, fan-out, delegação, negação sem efeito e retry. Verificar timeout inicial, mesma estratégia negada, estratégia diferente apta, efeito incerto, falha comum, segundo timeout e retomada autorizada. | Reverter a alteração de controle sob teste e reclassificar cobertura. Preservar checkpoints validados e manter o caminho crítico fechado quando faltar prova. |
| 3. Autorizações, receipts e telemetria | Exercitar plano ausente, adulterado e obsoleto, escopo físico e lógico inválido, modo/capability/skill incompatíveis, identidade falsa, receipt válido, replay, falta de evidência, falsa alegação de sucesso, falha diagnóstica e progressão indevida. Provar autorização nos caminhos suportados e sanitização/deduplicação. | Reverter a extensão compatível por caminho, preservando gates existentes. Suspender o caminho de mutação se sua autorização deixar de ser verificável. |
| 4. Homologação e fechamento | Rodar regressões, Routing Quality Gate, auditorias e suítes de hooks, runner, Gateway, receipts e exportação afetadas. Homologar IntelliJ primeiro e completar matriz dos demais hosts. Comparar a árvore real antes/depois, decisões reutilizadas, limitações, custos e evidências N1/N2 aplicáveis. | Reverter somente a fase regressiva, atualizar a matriz e repetir a sonda afetada. |

### M-07 — Aceite, métricas e veredito

Comparar baseline e revisão candidata com cenários iguais, versões fixadas, chamadas sequenciais e concorrentes, aquecimento e amostra documentados. Medir contagem de tool calls, tool turns, premium requests, tokens de entrada/saída, latência de hook e decisão (p50/p95), subprocessos, memória, contenção, falsos positivos/negativos e operações dependentes de guidance. Para cada métrica indisponível, guardar motivo e host. Verificar que a solução evita chamadas extras ao LLM, dependências obrigatórias na IDE, locks globais, leituras e telemetria redundantes. Justificar qualquer custo novo com a lacuna que resolve.

#### Critérios verificáveis de aceite

| Área | Evidência obrigatória |
|---|---|
| Baseline e diagnóstico | SHA e árvore reproduzíveis em clone isolado, revalidação dos achados e distinção entre código commitado, alterações locais, fixtures e prova nativa. |
| Hooks e estado | Sem payload bruto nos hooks afetados. Testes positivos, negativos e concorrentes provam atualização segura, isolamento onde há identidade confiável, reset sem interferência e degradação observável de eficiência. |
| Autorização, sequência e orçamento | Falhas de segurança sem efeito indevido, semântica preservada ou mudança normativa explicitamente aprovada, budget e retry sem regressões e ausência de efeito além do limite quando há interceptação preventiva comprovada. |
| Receipts e progressão | Compatibilidade demonstrada, correlação atribuível ao despacho e efeito, progressão retida se faltar prova indispensável e ausência de identificadores ou eventos fabricados. |
| Arquitetura e governança | Um motor de governança, nenhuma dependência obrigatória adicional para IntelliJ nativo, 15 agentes preservados e evidências de Graph-First, Flat Delegation, R-064, R-054, HITL e sandbox. Registrar N1/N2 aplicável. |
| Homologação e custo | Matriz de efetividade antes/depois por host e controle, distinguidos os cinco marcos. Overhead proporcional e documentado com métrica ou motivo de indisponibilidade. |

A comparação antes/depois identifica quais controles migraram de guidance para enforcement, fortaleceram enforcement existente, foram corrigidos sem mudança de nível, permaneceram como guidance, seguem sem homologação ou são tecnicamente inviáveis. Relatar evidência por controle. Qualquer agregação quantitativa requer metodologia válida.

| Veredito da evolução | Condição |
|---|---|
| `COMPLETE` | Todos os critérios obrigatórios satisfeitos com evidência compatível com cada garantia. Limitações de host explicitamente aceitas, sem substituir critério obrigatório. |
| `PARTIAL` | Há entregas comprovadas e critérios obrigatórios pendentes. Identificar evidência faltante, impacto e o que ainda pode avançar. |
| `BLOCKED` | Uma dependência concreta impede avanço seguro no caminho afetado. Registrar condição de desbloqueio e continuar entregas independentes quando viável. |

**Prontidão para Gate 1** — Gate 1 aprovado pelo usuário; a execução segue o plano executivo vinculado. Baseline e diagnóstico estático foram confirmados, com sonda PowerShell de componente. A homologação nativa no IntelliJ/Windows, o operador para cenários delegados e a disponibilidade de IDs, fronteiras de turno, timeout e bloqueio por host são dependências das extensões correspondentes. O usuário aprovou o planejamento e autorizou a implementação nesta conversa. O plano executivo vinculado registra o território e as pendências de homologação. A execução produtiva requer o Gate 2 aplicável de R-064.
