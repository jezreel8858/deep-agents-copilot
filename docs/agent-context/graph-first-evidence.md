# Evidências estruturais no pipeline

O CodeGraph Engine consulta as gerações publicadas pelo bootstrap. O workflow usa o resultado para decidir se pode avançar. RCA, decisão arquitetural, revisão de segurança e aprovação humana continuam nas etapas correspondentes.

## Seleção e contingência

O grafo de roteamento declara intenções e fases. O template v3 declara etapas e gates. `graph_policy.py` compila o pipeline dos dez workflows a partir do escopo estrutural e do perfil de risco. O MCP usa esse compilador com ou sem `structural`. Chamadas de perfil sem workflow continuam sendo consultivas.

| Workflow | Antes | Ordem operacional v3 e CodeGraph | Gates mantidos |
| --- | --- | --- | --- |
| Bug Fix | Debugger sem símbolo, mesmo com projeto conhecido | CodeGraph antes do debugger para código identificado. Runtime ou alvo desconhecido inicia pelo debugger. | RCA, plano, Red/Green, revisão |
| Feature Development | Grounding omitido pelo fallback | Elicitação, CodeGraph para código existente e blueprint quando previsto. | Aprovação, TDD/Test-Last, revisão |
| Technical Analysis | FAST removia mapeamento | CodeGraph em qualquer perfil para fatos estruturais. Use `facts_only` para encerrar a consulta de mapeamento no grafo; análise conceitual segue para especialista. | Parecer e segurança quando aplicáveis |
| Refactoring | Regras extraídas antes do grafo | CodeGraph, extração de regras e plano. Delta antes da revisão. | Caracterização, plano, revisão |
| Governance Maintenance | Auditor antes de CodeGraph | CodeGraph antes do auditor para código executável. Auditor primeiro para trabalho documental. | Plano e quality gate |
| Dependency Vulnerability | Triagem e mapeamento genérico | Segurança primeiro, CodeGraph sobre a dependência e delta após upgrade. | Triagem, regressão, SCA |
| Framework Migration | Fallback omitindo delta | Compatibilidade, inventário CodeGraph, blueprint e validação após migração. | Plano, paridade, regras e runtime |
| Release Readiness | Fallback omitindo comparativo | CodeGraph inicialmente para release estrutural. Comparação consultiva com baseline publicado. | Preflight, segurança, veredito |
| Prompt Synthesis | Grounding removido em FAST | Elicitação, CodeGraph para código e síntese, inclusive em FAST. | Elicitação e síntese |
| UI Layout | Fallback omitindo etapa estrutural | CodeGraph antes do plano para mudança compartilhada. VFL para ajuste cosmético. | Plano, VFL/Playwright, revisão |

A necessidade pode ser `required`, `optional`, `not_applicable` ou `deferred`. FAST mantém grounding requerido. Etapas opcionais aceitam `graph_skip_reason`. Etapas diferidas indicam quando reavaliar. O recibo impede decisões dependentes e mutações enquanto a classificação estrutural estiver pendente.

## Respostas observadas via stdio

O checkout executou os casos abaixo com `scope_verified: true`, `high_confidence: true` e `impacts: []`. Apenas Feature enviou `mutates: true`. Os identificadores são dados de exemplo.

| Workflow e caso | Campo `structural` enviado | Perfil e necessidade | Ordem inicial e modo |
| --- | --- | --- | --- |
| Bug Fix com símbolo | `{"kind":"structural","project":"orders-api","symbols":["OrderService.saveOrder"]}` | FAST, required | CodeGraph → debugger → docs-engineer. `context_grounding` |
| Bug Fix sem símbolo | `{"kind":"structural","project":"orders-api"}` | FAST, required | CodeGraph → debugger → docs-engineer. `architecture_analysis` |
| Bug Fix sem escopo | Campo omitido | FAST, deferred | debugger → docs-engineer → plan-critic |
| Bug de ambiente | `{"kind":"runtime","project":"orders-api"}` | FAST, not_applicable | debugger → docs-engineer → plan-critic |
| Feature Development | `{"kind":"local","project":"orders-api","target_files":["src/orders.ts"]}` | STANDARD, required | arch-advisor (estruturação e elicitação) → CodeGraph. `architecture_analysis` |
| Technical Analysis | `{"kind":"local","project":"orders-api","target_modules":["orders"],"facts_only":true}` | FAST, required | CodeGraph. `architecture_analysis` |
| Prompt Synthesis | `{"kind":"local","project":"orders-api","symbols":["OrderService"]}` | FAST, required | arch-advisor → CodeGraph → arch-advisor. `architecture_analysis` |

## Replanejamento

`tools/list` publica origem, projeto, seletores, baseline e allowlist em `structural`. O retorno traz `structural_decision`, `graph_skips`, `pipeline_version` e `runtime_fingerprint`. Um especialista pode informar `step_delta.structural_observation` para registrar um alvo preliminar para verificação. `replan_required` exige nova avaliação com o mesmo trace mesmo se o perfil permanecer igual. A raiz preserva recibos e inicia na primeira etapa pendente. O compilador retém passos compatíveis por `step_id`. Após o lock, alterações de projeto, baseline, allowlist e gate humano são rejeitadas.

No headless, o evento de roteamento com `workflow_root` compila um `GraphDispatch` pela mesma política. Cada avanço exige `GraphCompletion`. `REPLANEJAMENTO_ESTRUTURAL` recompila o escopo da sessão. O construtor sem checkout continua disponível para consumidores da projeção canônica de fases.

## Coleta e consentimento

```sh
python -m tools.bootstrap.graph_evidence collect --project api --allow-root "/repos" --mode context_grounding --mode impact_analysis --symbol getOrder
python -m tools.bootstrap.graph_evidence collect --project api --allow-root "/repos" --mode architecture_analysis --target-file src/orders.ts
python -m tools.bootstrap.graph_evidence collect --project api --allow-root "/repos" --mode structural_delta --baseline SHA_GIT_COMPLETO --allowed-file "src/**"
python -m tools.bootstrap.graph_evidence collect --project api --allow-root "/repos" --mode structural_delta --baseline SHA_GIT_COMPLETO --comparison-scope release
```

| Modo | Entrada adicional | Fatos e limites |
| --- | --- | --- |
| `context_grounding` | Símbolos | Ocorrências publicadas e chamadas relacionadas via `query`. |
| `impact_analysis` | Símbolos | Blast radius do `fn-impact` no limite de profundidade usado. |
| `call_chain` | Símbolos | Relacionamentos de chamadas retornados por `query`. |
| `dataflow` | Símbolos | Informações que `dataflow` consegue produzir para a geração. |
| `architecture_analysis` | Projeto | Visão de `map`, dependências de arquivos via `deps` e cobertura parcial para alvos fora do índice. |
| `cross_repo` | Projeto e raízes autorizadas dos participantes | Integrações dos participantes no escopo. Use junto do modo local quando `graph_requirement.modes` indicar ambos. |
| `structural_delta` | SHA anterior e allowlist do plano | Comparação de dependências e símbolos conectados, ciclo introduzido e arquivo fora do plano. |
| `migration_validation` | SHA anterior e allowlist do plano | Mesmo delta estrutural da publicação, complementado pelos testes de paridade existentes. |
| `index_health` | Projeto | Publicação, saúde e contagens do índice existente. |

A consulta é de leitura. Use `step_delta.graph_evidence` para transportar uma prova individual ou uma lista na ordem de `graph_requirement.modes`. `--persist` é opt-in e exige consentimento R-009 anterior para o escopo. Com consentimento, prefira `step_delta.graph_evidence_ref` e reaproveite o mecanismo existente de overflow. A persistência no Context Mode também exige consentimento explícito. O cache só lê evidência compatível com identidade do projeto, commit, conteúdo e confinamento dos arquivos indexáveis, geração, runtime, configuração, escopo e revisões federadas. O limite é 128 arquivos de evidência. A coleta continua em leitura quando o cache está cheio. Um SHA no recibo permite verificar integridade e vincular o snapshot. Ele não autentica o autor.

## Working tree e baseline retida

A coleta reutiliza a publicação quando a revisão corresponde e a árvore está limpa. Uma branch local de desenvolvimento pode produzir um snapshot isolado quando seu HEAD descende da revisão publicada do mesmo repositório autorizado. Em desenvolvimento ativo, enumera arquivos rastreados e novos não ignorados, aplica o filtro do bootstrap e deriva a identidade do conteúdo indexável. O CodeGraph constrói a cópia em staging temporário. Remoções, renomes e mudanças de configuração acionam rebuild completo da cópia isolada. O provedor confere a identidade antes e depois da consulta. `--published-only` restringe a consulta ao snapshot publicado.

Use os comandos `pin` e `release` com `--persist` após consentimento R-009. Em workflows mutativos, o plano aprovado no checkout vincula a cópia do índice ao workflow, trace, projeto, revisão e allowlist autorizados no frontmatter do plano. Declare `project` e `baseline` ao lado de `workflow_id`, `workflow_trace_id` e `allowed_files`. O assessment com `locked: true` verifica o pin físico e seu checksum antes de liberar mutação. Pins anteriores a esse contrato precisam ser recriados com consentimento. Em releases consultivos, o binding usa `--comparison-scope release`. Os pins sobrevivem à rotação das publicações. O armazenamento aceita até 32 pins ou 512 MiB e rejeita novas retenções ao atingir o limite.

```sh
python -m tools.bootstrap.graph_evidence pin --project api --allow-root "/repos" --baseline SHA --workflow-trace-id TRACE --plan-ref docs/plans/implementation/PLANO.md --persist
python -m tools.bootstrap.graph_evidence collect --project api --allow-root "/repos" --mode structural_delta --baseline SHA --workflow-trace-id TRACE --plan-ref docs/plans/implementation/PLANO.md --allowed-file "src/**"
python -m tools.bootstrap.graph_evidence release --project api --allow-root "/repos" --baseline SHA --workflow-trace-id TRACE --plan-ref docs/plans/implementation/PLANO.md --persist
```

## Structural Impact Gate

O delta compara a baseline retida com o snapshot atual. A allowlist aprovada vale para mutação. Em release consultivo, a baseline define o comparativo. Mudanças fora da allowlist, ciclos introduzidos e remoção de um símbolo com consumidor ainda presente exigem replanejamento. O critério de ciclos só vale quando o motor fornece cobertura. O grounding aceito continua válido como histórico após a escrita do Red Test. O gate pós-alteração exige a identidade atual.

Uma tentativa inicial de grounding com alvo inconclusivo só libera o RCA read-only do Bug Fix quando o validador consegue reproduzi-la. Todos os modos da etapa precisam ser verificados, incluindo a federação quando solicitada. A decisão seguinte exige nova evidência conclusiva. Em federação, o catálogo seleciona participantes e cada grafo registra evidências, revisão e limites próprios. O lock conserva a identidade inicial do HEAD e das alterações locais de cada participante selecionado. O delta usa `affected_projects` e provas na ordem alfabética dos projetos modificados. Alterações em participantes fora desse mapa bloqueiam a validação, inclusive depois de publicar novas revisões. Em migração, `migration_batches` identifica os arquivos de cada lote antes de compilar blast radius, codemod e delta incremental. Antes do despacho mutativo, retenha o snapshot atual com `pin --batch-id ID --persist` usando o SHA original do plano. Reavalie com `locked: true` no MCP para autorizar o lote pendente. Colete o delta com o mesmo `--batch-id` e apenas os arquivos daquele lote. O gate final continua comparando com o pin original, sem ID de lote. Paridade funcional e revisão continuam como gates independentes.

## Runtime e distribuição

IntelliJ IDEA usa `{WORKSPACE_ROOT}/tools/hooks/receipt_mcp.js` e VS Code usa `${workspaceFolder}/tools/hooks/receipt_mcp.js`. Ambos iniciam `node`. O servidor resolve templates e política em relação ao script. O subprocesso Python usa a raiz da governança como diretório de trabalho. `DAC_PYTHON` seleciona o interpretador. Os defaults são `python` no Windows e `python3` nos demais sistemas. O bundle Copilot inclui a política, o coletor, o parser e os templates. O ambiente fornece Git, Node.js, Python e CodeGraph.

O MCP limita a verificação nativa a 145 segundos dentro da janela de 180 segundos para recibos. Os modos da mesma verificação reutilizam o índice temporário isolado. No Gateway, a prova gerada pelo próprio servidor dispensa o replay duplicado e o especialista recebe fatos e referências aceitos dentro do orçamento do trace.

Após atualizar o checkout ou o bundle, reinicie `governance-receipt` na configuração MCP da IDE. Confira `serverInfo.version` e `runtimeFingerprint` no `initialize`, o contrato em `tools/list` e `pipeline_version: 3` na primeira avaliação. Compare o fingerprint com o do checkout esperado. Templates e traces vivem em memória por processo. Reiniciar encerra o trace em curso.

A falha original ocorria em `tools/hooks/receipt_mcp.js` nas linhas 280 e 292, na bifurcação de `buildPipeline`, e na linha 390, no retorno antecipado de `validateGraphReceipt`. Sem `structural`, o compilador JavaScript eliminava etapas marcadas `graph_new` e o validador ignorava os requisitos estruturais. Reproduza com `assess_execution_profile` para Refactoring ou Technical Analysis omitindo `structural`. O template v3 mantém as etapas obrigatórias nessas duas entradas.

## Evidências no despacho do especialista

A IDE recebe `next_dispatch.structural_context` do Governance Receipt, o
headless expõe `Sessao.next_dispatch` e o Gateway injeta a mesma projeção no
prompt. Os dados incluem ID, modo, projeto, etapa de origem, cobertura,
proveniência e snapshot dentro do orçamento. Revisão prioriza o delta posterior
à última mutação. O campo `historical` identifica snapshots de antes da mutação
ou etapas preservadas como históricas em um replanejamento.

A projeção usa até 4.800 bytes de JSON. As entradas truncadas continuam
disponíveis em páginas de 2.048 caracteres, com `validate_step_receipt` e
`evidence_page` no MCP, com `Sessao.read_graph_evidence_page` no headless ou com
`/graph-evidence <step_id> <evidence_id> <offset>` na sessão Gateway.
A recuperação usa a etapa pendente e a seleção atual do trace. A recuperação de provas inline depende da
memória do processo. O banco de sessões do Gateway registra IDs, e provas
evictadas ou perdidas após reinício exigem uma nova execução do workflow.

As dependências são definidas por etapa no molde e resolvidas depois de
filtrar perfil, impactos e escopo. Cada codemod recebe o blast radius do lote
ativo. A paridade recebe os deltas individuais pertinentes, e o Structural
Impact Gate mantém a comparação acumulada. Um mínimo factual insuficiente
bloqueia a etapa dependente antes da entrega nos transportes que fazem essa
verificação. O Gateway e o transporte SDK headless incorporam os fatos
indispensáveis diretamente ao payload.

O especialista devolve `step_delta.consumed_graph_evidence_ids` e
`step_delta.graph_delivery_digest`. O digest vincula a confirmação declarada ao
trace, etapa, agente efetivo, sequência, provas e conteúdo da entrega vigente.
A projeção reutiliza as provas aceitas e prioriza os fatos indispensáveis dentro
do limite. Atualidade, escopo e aprovação permanecem sob seus próprios gates.

O contrato MCP fornece ao orquestrador a entrega a copiar para o task de
`run_subagent`. A confirmação pelo servidor verifica o recibo. O comportamento
pré-execução do host exige validação direta da IDE. No headless,
`SDKRequest.graph_session` integra o despacho ao transporte SDK de leitura
existente, com as permissões do caso de uso preservadas.

## Binding e replanejamento de Bug Fix

Na primeira avaliação, passe `trace` e `project_binding` do objeto devolvido por `resolve_target_project(id)`. O token vale por dez minutos, é consumido quando a pipeline é criada e nunca entra no log. A avaliação verifica o registro de projeto e conserva o binding do trace nas chamadas seguintes. Se o alvo for desconhecido, informe `structural: {kind: unknown}`. No Gateway o projeto vem do vínculo validado para a sessão. Um evento headless pode carregar `authorized_project` fora do escopo declarado. Em ambos, `structural.kind: unknown` sem projeto conserva o projeto que o host conhece. O MCP stdio nativo só pode correlacionar chamadas com seu binding explícito. Quando ambos os identificadores são omitidos, a triagem limitada pode começar, mas a primeira etapa dependente fica bloqueada com `structural_reassessment_required`.

| Primeiro despacho | Condição |
| --- | --- |
| `graph_grounding` em `architecture_analysis` | Projeto conhecido e símbolo ausente, ou seletor por arquivo, módulo ou endpoint |
| `graph_grounding` em `context_grounding` | Símbolo conhecido sem outro seletor |
| `triagem_rca` | Alvo desconhecido ou escopo comprovadamente não estrutural |
| VFL | Escopo exclusivamente visual conforme o contrato |

Em Bug Fix, `non_code_basis` declara uma intenção. Sem confirmação do host, um projeto conhecido exige grounding, mesmo quando não há seletores. O diagnóstico expõe `scope_reason: non_code_scope_unverified`. Símbolos, módulos, endpoints, pistas, arquivos incompatíveis ou impacto estrutural impedem a exceção. No Gateway, uma declaração compatível em `X-Graph-Structural` pode solicitar confirmação da pessoa no checkpoint da sessão. Aceitar a opção 1 confirma o escopo armazenado e a revisão publicada, quando houver. Recusar usa a pipeline conservadora. No headless, somente o chamador confiável pode preencher `verified_non_code_basis` no evento. O MCP stdio nativo não recebe confirmação autenticada da exceção e mantém a política conservadora. Os workflows canônicos de documentação, análise conceitual e layout mantêm seus próprios critérios.

O recibo de triagem pode introduzir `structural_observation`. O novo escopo aparece como `step_observed` e os seletores ficam em `pending_graph_confirmation`. O provedor Graph-First existente confirma a presença dos alvos na revisão e verifica a evidência entregue. Uma busca que só encontra correspondências aproximadas produz tentativa inconclusiva, sem fatos sobre o símbolo. Na contingência de leitura, o debugger pode informar um seletor corrigido. A recompilação substitui apenas os símbolos marcados como ausentes na tentativa validada, preserva os demais seletores e exige nova prova e nova triagem no mesmo trace. Tentativas inconclusivas permitem somente a contingência de leitura autorizada. Planejamento e mutação continuam bloqueados até que recebam evidência suficiente. O recibo preliminar fica sob `triagem_rca.pre_grounding` e a triagem volta a ficar pendente após grounding. Operações federadas preservam os modos de evidência adicionais.

### Homologação no Copilot IntelliJ

1. Instale o bundle Copilot do PR, reinicie o servidor e compare `initialize.serverInfo.runtimeFingerprint` com `runtime_fingerprint` da avaliação. Registre versões da IDE e do plugin, commit do bundle e fingerprint.
2. Selecione um projeto publicado e solicite um Bug Fix delimitado com mutação, escopo verificável e confiança alta. Capture os campos do caso `STANDARD / MODERATE / CONFIRMED / BOUNDED_MUTATION`, o mesmo trace no MCP e a sequência do despacho. Omita `structural.project`, preservando `trace` e `project_binding` devolvidos. Sem símbolo, verifique `graph_grounding` em `architecture_analysis` antes de `triagem_rca`.
3. Em execuções separadas, repita omitindo ambos os identificadores e indicando `structural: {kind: unknown}`, depois faça o mesmo com um alvo genuinamente desconhecido. No stdio nativo os casos são indistinguíveis. Registre a triagem preliminar e o bloqueio de avanço sem evidência de escopo. No Gateway e no headless, repita com o projeto fornecido pela identidade do host e confira que o grounding continua obrigatório.
4. Envie uma declaração de ambiente exclusiva sem confirmação do host. Verifique que o projeto conhecido mantém grounding. No Gateway, teste confirmação e recusa no checkpoint da sessão, incluindo resposta em outra sessão. Exercite um alvo descoberto verdadeiro e um falso, preserve o trace e registre se o provedor verificou ou recusou o alvo antes de uma decisão dependente.
5. Guarde as evidências de `next_dispatch`, do recibo, da validação Graph-First e dos gates. O teste do bundle via stdio é validação de contrato. Os testes de host com coletores simulados são simulações. Registre homologação real somente após executar o plugin na IDE.
