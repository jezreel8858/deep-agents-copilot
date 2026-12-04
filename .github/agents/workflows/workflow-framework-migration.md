> **Fonte de verdade operacional:** [`CLAUDE.md`](../../../CLAUDE.md) § R-050, R-041 e R-042.  

> As etapas finas de grounding e delta seguem o [procedimento Graph-First](../../../docs/agent-context/graph-first-evidence.md). O template de pipeline aplica o perfil e o escopo sem alterar os checkpoints canônicos. A política exige inventário antes do blueprint e validação estrutural após a migração, mesmo com `structural` omitido.
> **Índice completo:** [`.github/agents/workflows.md`](../workflows.md).

---

### 3.7 WORKFLOW 7: `WORKFLOW-FRAMEWORK-MIGRATION` (Migração de Framework, Plataforma ou Major Version)

- **Objetivo**: Conduzir elevações estruturais de versão maior de framework ou plataforma (ex.: Angular standalone/signals, Spring Boot 2→3, Java 17→21/25, EJB→Spring, Struts→Spring Boot) em cenários *greenfield* (do zero) ou *brownfield in-flight* (migrações pré-existentes ou inacabadas) de forma determinística em **6 etapas canônicas**, particionada em fases entregáveis orientadas a risco, combinando decomposição exaustiva em 5 dimensões, exaustão mecânica de símbolos (Symbol Exhaustion Gate), matriz de rastreabilidade De-Para, codemods automatizados com validação anti-omissão de AST, testes de paridade funcional (Dual-Verification), checkpoints humanos obrigatórios e uma **camada redundante de pós-migração** (Reverse Orphan Audit, Mutation Parity Resilience e Differential Shadow Replay).
- **Gatilhos**: `"migrar framework"`, `"migração angular"`, `"migrar spring boot"`, `"upgrade major"`, `"modernizar stack"`, `"migrar para standalone"`, `"migrar para signals"`, `"migrar para virtual threads"`, `"migrar ejb"`, `"migrar struts"`, `"modernizar legado"`, `"continuar migração"`, `"gaps de migração"`, `"paridade de migração"`.
- **Política R-041**: **Bypass** caso a meta e a stack estejam claras; se o pedido for ambíguo ("modernize nosso sistema"), aciona `@arch-advisor` (modo `prompt_synthesis`).
- **⚠️ Invariante de Colaboração Dual-Stack (não-negociável)**: Sempre que a migração for **cross-stack** (stack de origem ≠ stack de destino — ex.: `agent-router` → `agent-router`, `agent-router` → `agent-router`, `agent-router` versões AngularJS → Angular moderno), **AMBOS os domain routers participam ativamente de TODAS as etapas do pipeline (1 a 6)**, não apenas da Etapa 1. O router da stack de origem nunca é dispensado após o pre-flight — ele atua como **oráculo de comportamento legado** (via `@docs-engineer` (modo `business_rules:extract`) e `@codegraph-engine`) durante a elaboração do De-Para (Etapa 2), execução do codemod (Etapa 3), validação de paridade (Etapa 4), baseline (Etapa 5) e na camada de auditoria reversa de órfãos pós-migração (Etapa 6). É **proibido** ao `@arch-advisor` (modo `solution`) produzir um blueprint ou bloco de "Pipeline de Execução do Workflow" citando apenas o router de destino — isso é o anti-padrão que motivou este invariante (ver § 5, invariante 8).
- **⚠️ Invariante de Exclusividade do Motor de Grafo (R-045, não-negociável)**: `@codegraph-engine` é **co-agente obrigatório** — não apenas sub-rotina opcional — nas Etapas 1, 3, 4, 5 e 6. Migração de framework é refatoração estrutural em larga escala: blast radius, dependências, ciclos, dead-code e auditoria reversa de símbolos NUNCA são mapeados manualmente por `@arch-advisor` (modo `solution`) ou pelos domain routers. Omitir `@codegraph-engine` de qualquer etapa é a mesma classe de violação tratada em `WORKFLOW-REFACTORING` (Invariante 3, § 5) e em `WORKFLOW-TECHNICAL-ANALYSIS`.
- **⚠️ Invariante da Matriz De-Para e Symbol Exhaustion Gate (não-negociável)**: Nenhuma migração de tecnologia é conduzida sem a **Matriz De-Para de Migração & Rastreabilidade de Gaps** (`docs/migrations/matriz-de-para-<alvo>.md` ou seção explícita no plano canônico). É terminantemente proibido avançar para codemods sem mapear 100% dos elementos do legado nas **5 Dimensões Críticas**. O faseamento de migração (Fases B1..BN) deve ser estritamente derivado dos IDs da Matriz De-Para (`GAP-xx`). **Symbol Exhaustion Gate**: a Matriz De-Para deve cobrir obrigatoriamente 100% dos símbolos, métodos (públicos e privados) e nós condicionais extraídos deterministamente pelo grafo na Etapa 1. Uma migração NUNCA atinge o Quality Gate ou o Pós-Migração se houver qualquer item com status `[⏳ PENDENTE]` ou `[⚠️ DIVERGENTE]`.
- **⚠️ Invariante de Protocolo Brownfield In-Flight (não-negociável)**: Caso o repositório de destino já possua código de migração pré-existente ou incompleto (cenário *brownfield in-flight*), o workflow PROÍBE planejar novas fases ou codificar antes de executar o **Estado 1b (Reconciliação Delta & Auditoria de Gaps Pré-Existentes)**. A comparação cruzada entre a árvore 5D do legado e o código moderno já escrito deve levantar e numerar todos os GAPs de imediato (`GAP-01..GAP-NN`), eliminando o anti-padrão de descoberta tardia e desordenada de gaps em fases avançadas.
- **⚠️ Invariante de Validação e Redundância Pós-Migração (não-negociável)**: É expressamente vedado considerar uma migração concluída apenas pelo sucesso de build e testes da Etapa 5. O workflow exige compulsoriamente a execução do **Estado 6 (Post-Migration Verification & Redundancy Gate)**, constituído pela tríplice camada independente: *(a)* **Reverse Orphan Audit** (varredura reversa do legado contra o moderno buscando métodos, queries e arquivos esquecidos); *(b)* **Mutation Parity Resilience** (injeção de mutantes sintéticos para comprovar que a suíte Golden Master detecta desvios e não possui falsos-verdes); e *(c)* **Differential Shadow Replay** (comparação determinística de payloads, estados de banco e eventos de saída entre legado e moderno).

<!-- workflow-sync:begin workflow-framework-migration-mermaid -->
```mermaid
flowchart TD
    Start(["🚀 Solicitação de Migração de Framework / Major Version"]) --> IdentifyStacks["<b>0. Identificação de Stacks & Detecção de Cenário</b><br/>Agente: @arch-advisor<br/>Classificação: Cross-Stack vs In-Stack | Greenfield vs Brownfield In-Flight"]
    IdentifyStacks --> PreFlight["<b>1. Pre-Flight Assessment, 5D & Symbol Exhaustion</b><br/>Agentes: @arch-advisor + @codegraph-engine (obrigatório, R-045)<br/>Co-agentes: @arch-advisor com contexto de origem + @docs-engineer<br/>Ação: Decomposição 5D + inventário mecânico dos símbolos cobertos pelo índice"]
    PreFlight --> CheckBrownfield{"Cenário é<br/>Brownfield In-Flight<br/>(migração parcial)?"}
    CheckBrownfield -- "Sim (In-Flight)" --> DeltaReconcile["<b>1b. Reconciliação Delta & Auditoria de Gaps</b><br/>Agentes: @arch-advisor + @arch-advisor com contexto de destino<br/>Ação: Cruza código moderno já escrito x árvore 5D do legado; gera matriz De-Para preliminar e cataloga GAP-01..GAP-NN"]
    CheckBrownfield -- "Não (Greenfield)" --> PlanPhasing["<b>2. Migration Phasing & Blueprint com Matriz De-Para</b><br/>Agente: @arch-advisor<br/>Co-agentes: @arch-advisor com contexto de origem + @arch-advisor com contexto de destino<br/>Ação: Matriz De-Para canônica completa + fases autônomas B1..BN ancoradas nos IDs De-Para"]
    DeltaReconcile --> PlanPhasing
    PlanPhasing --> PhaseGate{"<b>2b. Checkpoint Humano de Fases</b><br/>Aprovação obrigatória via ask_questions<br/>Exibe Dashboard Executivo da Matriz De-Para"}
    PhaseGate -- "Revisar" --> PlanPhasing
    PhaseGate -- "Aprovado" --> BatchGrounding["@codegraph-engine registra o blast radius do lote aprovado e sua cobertura"]
    BatchGrounding --> BatchCodemod["<b>3. Codemod & Transformação em Lote com Anti-Omission</b><br/>Agente: @developer (módulo de destino)<br/>Co-agentes: @arch-advisor com contexto de origem (oráculo consultivo) + @codegraph-engine<br/>Ação: Codemods e diffs cirúrgicos com validação de nós AST anti-omissão"]
    BatchCodemod --> BatchDelta["@codegraph-engine compara a working tree com a baseline retida e valida a cobertura do lote"]
    BatchDelta --> ParityRefine["<b>4. Refinamento, Paridade Funcional & Resolução De-Para</b><br/>Agentes: @test-engineer<br/>Co-agentes: @arch-advisor com contexto de origem + @docs-engineer + @codegraph-engine<br/>Ação: Dual-Verification Expandido (Golden Master 100% + De-Para 100% resolvido na fase + verificação estrutural da fase)"]
    ParityRefine --> CheckPhaseItems{"Todos os IDs De-Para<br/>da fase estão [MIGRADO]<br/>ou [DESACOPLADO]?"}
    CheckPhaseItems -- "Não (Gaps Detectados)" --> BatchGrounding
    CheckPhaseItems -- "Sim" --> QualityGateMig["<b>5. Baseline & Quality Gate de Migração</b><br/>Agente: test-engineer + @code-review<br/>Sign-offs: @arch-advisor com contexto de origem (100% De-Para coberto) + @codegraph-engine (delta e limites de cobertura)<br/>Ação: Fechamento formal da Matriz De-Para, build/testes verdes e PR semântico preliminar"]
    QualityGateMig --> CheckMig{"Todas as fases<br/>concluídas?"}
    CheckMig -- "Não (Próxima Fase)" --> BatchGrounding
    CheckMig -- "Sim" --> PostMigRedundancy["<b>6. Post-Migration Verification & Redundancy Gate</b><br/>Agentes: @code-review + @arch-advisor (modo test_strategy) + @docs-engineer + @test-engineer<br/>Ação: Tríplice Redundância: Reverse Orphan Audit + Mutation Parity + Differential Shadow Replay"]
    PostMigRedundancy --> CheckRedundancy{"Discrepâncias,<br/>órfãos ou falhas<br/>de mutação?"}
    CheckRedundancy -- "Sim (Gaps Residuais)" --> RollbackGap["<b>Gera GAP Imediato & Retorna ao Codemod</b><br/>Catalogação do símbolo órfão/divergente na Matriz De-Para"]
    RollbackGap --> BatchGrounding
    CheckRedundancy -- "Zero Gaps (100% Paridade)" --> EndMigDone(["✅ Migração de Framework Concluída com Sucesso & Cutover Certificado (Zero Gaps)"])
    %% --- R-064 PARITY START ---
    RouterHub["<b>Hub Central: @agent-router</b><br/>Flat Delegation (R-037) & Orquestração de Gates"] --> Gate1Mat["<b>Gate 1 & Gate 2: Materialização DRAFT</b><br/>Agente: @docs-engineer (plano_materializacao_pendente)<br/>Plano de Domínio + Plano de Implementação (docs/plans/implementation/)"]
    Gate1Mat --> GateCritic{"<b>Revisão Cética Pré-HITL (@plan-critic)</b><br/>Valida rubrica R-064 nos Gates 1 e 2"}
    GateCritic -- "NEEDS_REVISION (<= 2x/3x)" --> Gate1Mat
    GateCritic -- "PASS / PASS_WITH_NITS / ESCALATED_HITL" --> GateHITL{"<b>Gate Humano Obrigatório (HITL)</b><br/>ask_questions (Duplo Gate R-064)"}
    GateHITL -- "REJECTED / Replanejar" --> GateRejected["<b>Plano REJECTED</b><br/>status: REJECTED / Retorno ao planejador via @agent-router"]
    GateRejected --> RouterHub
    GateHITL -- "APPROVED (status: APPROVED)" --> ExecStack["<b>Execução pelos Especialistas da Stack</b><br/>Despacho mediado por @agent-router"]
    ExecStack --> Sub5a["<b>Subetapa 5a: Testes & Quality Gate</b><br/>Validação determinística da suíte e contratos"]
    Sub5a -- "Falha (Autofix 5a-CB cap rígido R-053)" --> Sub5aCB["<b>Subetapa 5a-CB: Loop de Autofix</b><br/>Retorno via @agent-router ao especialista"]
    Sub5aCB --> ExecStack
    Sub5a -- "Sucesso (status: REVIEW_PENDING)" --> Sub5b["<b>Subetapa 5b: Revisão de Conformidade Pós-Execução</b><br/>Handoff: revisao_conformidade_pos_execucao via @agent-router<br/>Agentes: @code-review + @security-reviewer (R-065)"]
    Sub5b -- "PASS / PASS_WITH_WARNINGS" --> PlanCompleted(["<b>Plano COMPLETED</b><br/>Encerramento via @agent-router"])
```
<!-- workflow-sync:end workflow-framework-migration-mermaid -->

#### A Estratégia de Prevenção de Gaps em 5 Dimensões Críticas:
A causa raiz de migrações incompletas com dezenas de gaps descobertos tardiamente é a inspeção superficial restrita ao "happy path" do ponto de entrada principal. O workflow exige a decomposição exaustiva do artefato legado em 5 dimensões ortogonais e agnósticas a tecnologia:
1. **Dimensão 1: Borda, Contratos de Entrada & Validações Fail-Fast**:
   - Mapeamento de 100% das interfaces de entrada (APIs síncronas, endpoints RPC/REST, listeners de mensageria/eventos, handlers de UI/CLI).
   - Levantamento de todas as validações pré-voo (ex.: pré-condições de estado, validação de payload/parâmetros, regras de bloqueio de entrada, validações de concorrência ou versão).
   - Mapeamento exaustivo de todos os códigos de erro, mensagens descritivas e exceções de domínio disparadas.
2. **Dimensão 2: Regras de Negócio e Ramificações Condicionais**:
   - Todas as decisões de fluxo e bifurcações condicionais (ex.: flags de tipo de cliente/canal, fluxos alternativos de exceção, regras de cálculo e desvios por perfil ou segmento).
   - Mapeamento reverso de regras em formato declarativo (EARS/INVEST) via `@docs-engineer` (modo `business_rules:extract`) (persistido em `docs/plans/requirements/<AAAAMMDD-HHMMSS>-<modulo>.md`; **Nota R-064 § 10.6**: identificadores `REQ-01`, `REQ-02` designam exclusivamente IDs internos de regras EARS na Matriz De-Para e jamais podem ser usados como prefixos `PLAN-` ou `REQ-` em nomes de arquivos dentro de `docs/plans/<tipo>/`).
3. **Dimensão 3: Pegada de Persistência Relacional & Transações (Database/State Touches)**:
   - 100% dos repositórios, entidades e tabelas tocadas:
     - Entidades/tabelas principais ou agregados raiz (ex.: `ENTIDADE_PRINCIPAL_LEGADA`, `ENTIDADE_VERSAO_LEGADA`).
     - Entidades/tabelas filhas e itens em cascata (ex.: `ENTIDADE_ITEM_FILHO`, `ENTIDADE_DETALHE`).
     - Entidades/tabelas de rateio, agregação ou valores consolidados (ex.: `ENTIDADE_TOTAL_RATEIO`, `ENTIDADE_TOTAL_CONSOLIDADO`).
     - Entidades/tabelas de auditoria, histórico de movimentação e snapshots de estado (ex.: `ENTIDADE_HISTORICO_MOVIMENTO`, `ENTIDADE_SNAPSHOT_VALOR`).
     - Entidades/tabelas de anotações técnicas, comentários e regras de visibilidade (ex.: `ENTIDADE_NOTAS_AUDITORIA`, `ENTIDADE_VISIBILIDADE`).
     - Sequências de persistência, chaves primárias compostas, índices e triggers de banco.
   - Demarcações transacionais (escopos de transação autônoma, níveis de isolamento, garantias ACID/consistência eventual, condições de rollback).
4. **Dimensão 4: Efeitos Colaterais & Integrações Downstream**:
   - Clientes legados de integração remota (protocolos legados, chamadas RPC/SOAP, stubs de rede).
   - Clientes modernos de comunicação síncrona e reativa.
   - Publicação/consumo de mensagens e eventos (tópicos, filas, message brokers).
   - Motores de geração de relatórios, binários ou documentos (migração para engines e templates declarativos modernos).
   - Notificações de saída (e-mails, mensagens formatadas, assuntos dinâmicos e anexos).
   - Processos secundários de ingestão/upload de arquivos e documentos.
   - Webhooks de alerta e observabilidade ativa (canais de monitoramento e alertas de incidentes) em caso de falha.
5. **Dimensão 5: Contratos de Saída & DTOs de Resposta**:
   - Código de sucesso explícito e padronizado.
   - Payloads de retorno aos clientes da API/interface.
   - Headers, status codes e formatação padronizada de responses.

#### O Symbol Exhaustion Gate e Anti-Omission AST Validator:
Para erradicar a dependência de inferência humana ou de IA sobre o que foi esquecido, o workflow institui dois mecanismos determinísticos de engenharia de compiladores:
1. **Symbol Exhaustion Gate (Inventário Mecânico de Símbolos — Etapa 1/2)**:
   - O `@codegraph-engine` extrai a contagem exata e a listagem de 100% dos símbolos do módulo legado: `total_simbolos = {classes, metodos_publicos, metodos_privados, queries_sql, rotas_endpoints, campos_dto}`.
   - A Matriz De-Para gerada na Etapa 2 deve mapear obrigatoriamente $100\%$ desses símbolos. É proibido avançar com qualquer símbolo omitido sem status formal (`[MIGRADO]`, `[DESACOPLADO]` ou `[OBSOLETO]`).
2. **Anti-Omission AST Validator (Pós-Codemod — Etapa 3)**:
   - Após a geração do código pelo especialista de destino, um validador no sandbox (`ctx_execute`) analisa a AST do código moderno contra os nós mapeados na Representação Intermediária (IR).
   - Se o modelo sofrer de *truncation* ou *silent omission* (ex.: omitir branches de erro, persistência em tabelas secundárias de auditoria ou rateio), o validador emite a lista de nós faltantes (`Missing AST Nodes`) e força a autocorreção cirúrgica imediata antes dos testes.

#### A Matriz De-Para de Migração & Rastreabilidade de Gaps (Padrão Canônico):
Documentada em `docs/migrations/matriz-de-para-<alvo>.md` (ou incorporada ao blueprint canônico em `docs/`), constitui a **Single Source of Truth** visual e auditável da paridade:

| ID | Dimensão | Elemento Legado (Módulo.Método / Tabela) | Regra / Comportamento Observável | Elemento Destino (Módulo.Método / Tabela) | Status Paridade | Evidência de Paridade | Fase Alvo |
|:---:|---|---|---|---|:---:|---|:---:|
| `GAP-01` | Borda | `ServicoOrigemLegado.atualizarStatusProcesso` | Transição de status legado conforme condição A/B | `StatusEnumDestino` + `PersistirStatusDestinoFunction` | `[✅ MIGRADO]` | `PersistirStatusDestinoFunctionTest` | Fase B2 |
| `GAP-02` | Saída | `ServicoOrigemLegado.processarOperacao` (sucesso) | Retorno de código de sucesso e mensagem canônica | `ContextChainDestino.andFinallyExecute` | `[✅ MIGRADO]` | `OperacaoParityTest` | Fase B1 |
| `GAP-03` | Persistência | `DominioOrigemBusiness.salvarNotasAuditoria` | Gravação sequencial de notas em `ENTIDADE_NOTAS_AUDITORIA` | `NotaAuditoriaRepository` + `PersistirDadosDestinoFunction` | `[✅ MIGRADO]` | `PersistirDadosDestinoFunctionTest` | Fase B2 |
| `GAP-04` | Downstream | `GeradorRelatorioLegado.gerarDocumento` | Relatório corporativo gerado via template moderno | `GerarRelatorioDestinoServiceImpl` | `[✅ MIGRADO]` | `GerarRelatorioDestinoServiceImplTest` | Fase B4 |
| `GAP-05` | Persistência | `DominioOrigemBusiness.calcularRateioDivisao` | Rateio de valores totais em `ENTIDADE_TOTAL_RATEIO` | `DivisaoTotalRepository` + `PersistirDadosDestinoFunction` | `[✅ MIGRADO]` | `PersistirDadosDestinoFunctionTest` | Fase B2 |
| `GAP-06` | Downstream | `ServicoAssincronoLegado.dispararScoreRisco` | Predição assíncrona desacoplada em serviço externo | Microsserviço de Analytics / IA | `[ℹ️ DESACOPLADO]` | Desacoplado no pipeline assíncrono correspondente | Arquitetura |

##### Taxonomia Estrita de Status da Matriz:
- `[✅ MIGRADO]`: Portado com paridade comprovada por teste automatizado verde.
- `[⏳ PENDENTE]`: Inventariado no escopo da migração, aguardando execução na fase alvo.
- `[⚠️ DIVERGENTE]`: Portado parcialmente (ex.: stub com retorno fixo, tratamento incompleto de status ou divergência contratual).
- `[ℹ️ DESACOPLADO]`: Intencionalmente extraído para outro serviço/módulo moderno na arquitetura, com justificativa técnica documentada.
- `[🚫 OBSOLETO]`: Código morto ou descontinuado no legado, com aprovação explícita de descarte.

<a id="cadeia-sequencial-e-papéis-6-estados-canônicos--7-etapas-no-grafo-com-gate-2-r-064"></a>

#### Cadeia Sequencial e Papéis (6 estados no headless, 7 passos no Copilot com Gate 2 R-064):
- **Pré-Estado 0 (Estado 0 — Identificação de Stacks & Detecção de Cenário — `@arch-advisor` (modo `solution`))**:
  - *Ação*: O arquiteto classifica a migração em duas dimensões determinísticas:
    1. **Classificação Tecnológica**: **cross-stack** (stack de origem e de destino distintas — legado→moderno) ou **in-stack** (mesma stack, apenas major version). Determina a obrigatoriedade da colaboração dual-stack.
    2. **Classificação de Cenário**: **greenfield** (projeto do zero, sem código moderno prévio) ou **brownfield_in_flight** (migração já iniciada ou incompleta no repositório moderno).
<!-- workflow-sync:begin workflow-framework-migration-estado-1 -->
1. **Estado 1 (Etapa 1) — Pre-Flight Compatibility Assessment, 5D & Symbol Exhaustion (`@arch-advisor` + `@codegraph-engine` + `@arch-advisor com contexto de origem` + `@docs-engineer`)**:
   <!-- workflow-sync:end workflow-framework-migration-estado-1 -->
   - *Ação*: `@codegraph-engine` (co-agente **obrigatório**, R-045) extrai a árvore completa de chamadas (`callees`/`callers`), referências, ciclos e o inventário completo de símbolos do legado (Symbol Exhaustion Gate). `@arch-advisor` (modo `solution`) lidera a decomposição exaustiva nas **5 Dimensões Críticas** (Borda, Regras, Persistência Relacional, Downstream, Saída), garantindo que tabelas secundárias e efeitos colaterais não passem despercebidos.
   - *Sub-rotina 1a (obrigatória se cross-stack)*: `@arch-advisor com contexto de origem` atua como oráculo legado, validando a semântica da stack legada (gestão transacional, contratos remotos, componentes de sessão/estado, convenções de framework) e extraindo regras de negócio via `@docs-engineer` (modo `business_rules:extract`).
   - *Estado 1b — Reconciliação Delta & Auditoria de Gaps Pré-Existentes (Obrigatório em Cenários `brownfield in-flight`)*: Quando a migração já estiver em andamento (cenário *brownfield in-flight* com código parcial ou inacabado no destino), o arquiteto cruza o inventário 5D do legado contra o código moderno já implementado no repositório de destino, produzindo a **Matriz De-Para Preliminar** (`GAP-01..GAP-NN` com status `[⚠️ DIVERGENTE]` ou `[⏳ PENDENTE]`).
<!-- workflow-sync:begin workflow-framework-migration-estado-2 -->
2. **Estado 2 (Etapa 2) — Migration Phasing & Blueprint com Matriz De-Para (`@arch-advisor` + `@arch-advisor com contexto de origem` + `@arch-advisor com contexto de destino`)**:
   <!-- workflow-sync:end workflow-framework-migration-estado-2 -->
   - *Ação*: Elaboração do Technical Blueprint canônico (persistido como `DRAFT` em `docs/plans/architecture/<AAAAMMDD-HHMMSS>-migracao-<alvo>.md` via `@docs-engineer`, sem prefixos legados `PLAN-`/`REQ-` conforme R-064 § 10.6) e consolidação da **Matriz De-Para de Migração**, garantindo correspondência para 100% dos símbolos extraídos no Symbol Exhaustion Gate.
   - *Phased Architecture Ancorada*: A decomposição em fases autônomas entregáveis (Fases B1..BN — ex.: Fase B1: Validações Pré-Voo, Fase B2: Persistência Relacional Core, Fase B3: Integrações Downstream, Fase B4: Efeitos Colaterais & Relatórios, Fase B5: Paridade & Cutover) vincula expressamente a lista de IDs da Matriz De-Para atribuídos a cada fase.
   - *Revisão Cética Pré-HITL Obrigatória (`@plan-critic` — Two-Tier Hybrid Gate, ref. `invariantes-e-protocolos.md § 10.7`)*: Antes do checkpoint humano, o blueprint/plano `DRAFT` passa compulsoriamente pela revisão cética do `@plan-critic` (Tier 1 determinístico + Tier 2 cético Read-Only, máx. 2 rodadas).
   - *Checkpoint Humano (Estado 2b — Gate 1 R-064)*: Após veredito `PASS` ou `PASS_WITH_WARNINGS` do `@plan-critic` (ou `ESCALATED_HITL`), apresentação da estratégia e aprovação obrigatória do plano via `ask_questions`, exibindo o **Dashboard Executivo da Matriz De-Para**:
     ```
     📊 Dashboard Executivo da Matriz De-Para:
     - Total de Itens: <N> | ✅ Migrados: <N> (<%>)| ⏳ Pendentes: <N> (<%>) | ⚠️ Divergentes: <N> (<%>) | ℹ️ Desacoplados: <N> (<%>)
     ```
   - **Gate Anti-Continuação-Genérica (Invariante 11, § 5)**: Se o Dashboard listar qualquer item `⏳ PENDENTE` ou `⚠️ DIVERGENTE` (stubs, implementações parciais, itens não implementados), o Estado 2b NÃO é considerado satisfeito por uma resposta de continuação genérica do usuário (ex.: clique em sugestão "prossiga para implementar"). O `@arch-advisor` (modo `solution`) DEVE reapresentar cada item pendente com opções explícitas (`ask_questions`: "implementar nesta fase" | "reclassificar [DESACOPLADO] com justificativa" | "adiar para fase futura") e só então avançar com a decisão registrada em `de_para_status` por item. Ao retomar a execução, o developer que assumir a implementação (Estado 3) DEVE reemitir o banner `Agente Ativo: developer` antes da primeira mutação de arquivo (Invariante 12).
2b. **Gate 2 Mandatório (Etapa 3 no Grafo) — Autoria do Plano de Implementação Técnica (R-064) & Revisão Cética Pré-HITL (`@plan-critic` — § 10.7)**:
   - *Autoria e Materialização Física*: O `arch-advisor` com contexto de origem e destino estrutura o Plano de Implementação Técnica e aciona `@docs-engineer` para materializá-lo como `DRAFT` em `docs/plans/implementation/<AAAAMMDD-HHMMSS>-migracao-<alvo>.md` (vedados prefixos `PLAN-` ou `REQ-`).
   - *Revisão Pré-HITL (`@plan-critic` § 10.7) e Aprovação Humana (`ask_questions`)*: O plano `DRAFT` é validado pelo `@plan-critic` (`Two-Tier Hybrid Gate`, máx. 2 rodadas) e submetido a `ask_questions` para promoção a `status: APPROVED` (`approved: true`) antes de qualquer codemod no Estado 3.
<!-- workflow-sync:begin workflow-framework-migration-estado-3 -->
3. **Estado 3 (Etapa 4) — Codemod & Transformação em Lote com Anti-Omission AST Validator (`developer` — requires_plan: true)**:
   <!-- workflow-sync:end workflow-framework-migration-estado-3 -->
   - *Ação*: Execução dos codemods oficiais (`ng update`, OpenRewrite recipes) ou transformações cirúrgicas via sandbox `context-mode` (R-046) estritamente restritas aos IDs De-Para da fase ativa.
   - *Validação Anti-Omission*: Um validador no sandbox (`ctx_execute`) inspeciona o código transformado garantindo que nenhuma branch, exception handler ou persistência secundária mapeada na IR foi omitida. Em caso de omissão (*silent dropping*), o especialista é forçado a corrigir o micro-lote antes dos testes.
   - *Colaboração Contínua*: `@arch-advisor com contexto de origem` permanece ativo como oráculo consultivo validando paridade regra a regra; `@codegraph-engine` recalcula blast radius antes de cada micro-lote.
<!-- workflow-sync:begin workflow-framework-migration-estado-4 -->
4. **Estado 4 (Etapa 5) — Refinamento, Paridade Funcional & Resolução De-Para (`test-engineer`)**:
   <!-- workflow-sync:end workflow-framework-migration-estado-4 -->
   - *Ação*: Ajuste idiomático da nova versão e execução de testes comprovando comportamento idêntico ao baseline.
   - *Gate de Dual-Verification Expandido*: exige **(1)** testes de caracterização (Golden Master) 100% verdes, **(2)** resolução de 100% dos IDs De-Para da fase corrente (zero `PENDENTE` ou `DIVERGENTE`), **(3)** confirmação do `@arch-advisor` (modo `business_rules:analyze`, com contexto de origem) e `@code-review` (modo `business_rules:validate`) de que nenhuma regra ou efeito colateral da fase foi perdido, e **(4)** `@codegraph-engine` validando o delta do lote e registrando a cobertura verificada.
   - Se aprovado, transiciona os itens da fase para `[✅ MIGRADO]` e avança para a próxima fase (loop até a última fase).
<!-- workflow-sync:begin workflow-framework-migration-estado-5 -->
5. **Estado 5 (Etapa 6) — Baseline & Quality Gate de Migração (`test-engineer` + `@code-review` — suporta Loop de Revisão de Qualidade (§ 1.5), máx. 3 iterações)**:
   <!-- workflow-sync:end workflow-framework-migration-estado-5 -->
   - *Ação*: Build limpo, execução de 100% da suíte de testes de ponta a ponta e preparação de PR semântico preliminar pelo `@pr-gatekeeper`.
   - *Auditoria de Fechamento da Matriz De-Para*: Confirmação de que 100% dos itens inventariados no módulo estão em `[✅ MIGRADO]` ou `[ℹ️ DESACOPLADO]` (com link de rastreabilidade). Zero gaps órfãos ou pendentes.
   - *Sign-off Final Conjunto*: `@arch-advisor com contexto de origem` (paridade funcional e ausência de perdas confirmadas) + `@codegraph-engine` (delta final e cobertura demonstrada) + `@arch-advisor com contexto de destino` (conformidade com padrões da stack moderna).
   - *Nota de Avaliador Cético (Governança)*: O avaliador cético confirmado nesta etapa é exclusivamente `@code-review`; `@code-review` (modo `adr`) NÃO participa deste pipeline por padrão (achado de auditoria de governança, 2026-10-02) — evitando inferência futura equivocada de que `code-review` (modo `adr`) estaria cabeado neste fluxo. Se desejado no futuro, a inclusão de `@code-review` (modo `adr`) como co-avaliador em quebras de Matriz De-Para com implicação arquitetural exigiria um novo invariante formal.
<!-- workflow-sync:begin workflow-framework-migration-estado-6 -->
6. **Estado 6 — Post-Migration Verification & Redundancy Gate (Etapa 7) (`@code-review` + `@arch-advisor` (modo `test_strategy`) + `@docs-engineer` + `@test-engineer`)**:
   <!-- workflow-sync:end workflow-framework-migration-estado-6 -->
   - *Ação*: Camada autônoma de redundância e certificação pós-migração para garantir totalidade absoluta e zero código esquecido antes do cutover final para produção:
     - **Sub-rotina 6a: Reverse Orphan Audit (Auditoria Reversa de Órfãos)**: O `@code-review` em conjunto com o `@codegraph-engine` varre todo o código-fonte legado contra o código moderno e a Matriz De-Para. Se existir qualquer método legado, endpoint, query nativa, arquivo de configuração XML/properties ou entidade que não possua mapeamento ativo (`[✅ MIGRADO]` ou `[ℹ️ DESACOPLADO]` / `[🚫 OBSOLETO]`), o gate gera um `GAP-REVERSO` imediato e força o retorno ao Estado 3 (Etapa 4).
     - **Sub-rotina 6b: Mutation Parity Resilience (Testes de Mutação de Paridade)**: O `@arch-advisor` (modo `test_strategy`) orienta a injeção de mutantes sintéticos controlados no código moderno (inversão de operadores booleanos, omissão proposital de escrita em tabelas secundárias de auditoria/histórico, alteração de status codes). A suíte de testes Golden Master DEVE obrigatoriamente quebrar com 100% dos mutantes eliminados. Se qualquer teste continuar verde na presença de uma mutação de regra de negócio, o teste é classificado como falso-positivo / frágil e a aprovação é bloqueada até o reforço das asserções.
     - **Sub-rotina 6c: Differential Shadow Replay & Invariant Comparator**: Execução em paralelo das fixtures canônicas Golden Master nas duas aplicações (legada e moderna), comparando semanticamente via comparador normalizado: *(1)* payload e status de resposta; *(2)* estado final do banco de dados (todas as tabelas filhas, registros de rateio e histórico); *(3)* mensagens disparadas para mensageria. Qualquer discrepância de negócio emite relatório de discrepância de paridade.
   - *Loop de Revisão de Qualidade & Guard de Severidade Arquitetural (R-065 / § 10.2)*: Se o Avaliador Cético reprovar por achados táticos não-bloqueantes (`LOW`/`MEDIUM`), aplica-se o Loop de Revisão de Qualidade (`quality_review_loop`, § 1.5), teto de 3 iterações (máx. 2 iterações táticas com o implementador antes de escalonamento humano). Pelo **Guard de Severidade Arquitetural (R-065 / `invariantes-e-protocolos.md § 10.2`)**, achados `HIGH`/`CRITICAL` (quebra da Matriz De-Para, violação do Symbol Exhaustion Gate ou regressão de paridade arquitetural apontada por `arch-advisor`) bloqueiam o loop tático e forçam retorno ao `arch-advisor` (incl. modo `solution`) com invalidação do Gate 2.
   - *Nota de Avaliador Cético (Governança)*: O avaliador cético confirmado nesta etapa (e no Loop de Revisão de Qualidade) é exclusivamente `@code-review`; `@code-review` (modo `adr`) NÃO participa deste pipeline por padrão (achado de auditoria de governança, 2026-10-02) — evitando inferência futura equivocada de que `code-review` (modo `adr`) estaria cabeado neste fluxo. Se desejado no futuro, a inclusão de `@code-review` (modo `adr`) como co-avaliador em quebras de Matriz De-Para com implicação arquitetural exigiria um novo invariante formal.
   - *Certificado de Paridade Total & Cutover Autorizado*: Emissão do artefato formal de encerramento em `docs/migrations/certificado-paridade-<alvo>.md`, com atesto unânime e autorização definitiva de deploy/cutover.

#### Typed State Bag (`workflow_state`):
```yaml
workflow_state:
  stack_migracao: "angular | spring_boot | java_jdk | ejb_to_spring | struts_to_spring"
  cross_stack: true  # true -> aciona colaboracao_dual_stack obrigatoria (routing-graph.yaml)
  cenario_migracao: "greenfield | brownfield_in_flight"
  stack_origem_router: "agent-router"       # null se in-stack (mesma stack, apenas major version)
  stack_destino_router: "agent-router"
  versao_origem: "17"
  versao_destino: "20"
  fase_atual: 1
  total_fases: 3
  blueprint_migracao: "docs/migrations/plano-migracao-<alvo>.md"
  matriz_de_para_ref: "docs/migrations/matriz-de-para-<alvo>.md"
  symbol_exhaustion_audit:
    total_simbolos_legado: 0
    total_simbolos_mapeados: 0
    cobertura_simbolos_percentual: 100.0  # obrigatorio 100% para avancar
    auditoria_executada_por: "codegraph-engine"
  anti_omission_ast_check:
    nos_ast_verificados: 0
    nos_ast_omitidos: []
    status: "pass | fail"
  de_para_status:
    total_itens: 0
    itens_migrados: 0
    itens_pendentes: 0
    itens_desacoplados: 0
    itens_divergentes: 0
  gaps_criticos_detectados: []
  codemods_executados:
    - "control-flow"
    - "standalone-components"
  regras_negocio_extraidas_origem: "docs/business-rules/regras-legado-<alvo>.md"  # obrigatorio se cross_stack
  grafo_blast_radius_legado:
    total_callers_afetados: 0
    ciclos_detectados_pre_migracao: 0
    consultado_via: "codegraph-engine"  # obrigatorio (R-045), nunca varredura manual
  paridade_funcional_validada: true
  dual_verification_gate: "golden_master_ok + matriz_de_para_100_resolvida + regras_negocio_100_cobertas + zero_ciclos_dead_code_novos"
  sign_off_domain_router_origem: "confirmado | pendente"  # obrigatorio se cross_stack
  sign_off_codegraph_engine: "confirmado | pendente"  # obrigatorio (R-045) — delta validado na cobertura demonstrada
  post_migration_verification:
    reverse_orphan_audit: "confirmado_zero_orfaos | orfaos_detectados"
    mutation_parity_resilience: "confirmado_100_mutantes_eliminados | testes_frageis_detectados"
    differential_shadow_replay: "confirmado_zero_discrepancias | discrepancias_detectadas"
    certificado_paridade_emitido: "docs/migrations/certificado-paridade-<alvo>.md"
    cutover_autorizado: true  # bloqueado se houver qualquer divergencia
  checkpoint_aprovacao_humana: "aprovado | pendente"
```

#### 3.7.1 Sub-Padrão Canônico: Motor Agnóstico de Migração de Tecnologias Legadas (IR-Based, Matriz De-Para & Dual-Verification)
- **Princípio de Zero Acoplamento**: Workflows e processos de migração operam estritamente sobre contratos neutros e a **Representação Intermediária Semântica (Semantic IR)** definida em `docs/schemas/migration-ir.schema.json`. O núcleo do workflow é 100% agnóstico e desconhece sintaxes ou bibliotecas concretas de frameworks.
- **Validação Compulsória de Stacks Envolvidas (Fase 0)**: Confirme evidências de versão, contratos e comandos de validação para os módulos de origem e destino. Use o binding, o adapter e o manifesto de cada stack. Mantenha o parecer do arch-advisor com contexto de origem ao longo das etapas de paridade e revisão.
- **Reconciliação Delta em Migrações Parciais (Fase 1b):** Em cenários brownfield in-flight, a comparação cruzada entre a árvore 5D do legado e os artefatos existentes no destino é pré-requisito mandatório antes de qualquer geração de plano ou emissão de código, produzindo a Matriz De-Para com os GAPs identificados desde o D0.
- **Bootstrapping Interativo de Novo Projeto com Human-in-the-Loop (Fase 3a):** Caso o destino da migração seja um projeto novo (green-field) ou novo módulo autônomo, o especialista da stack alvo é compulsoriamente instruído a consultar o desenvolvedor via `ask_questions` para escolha de ferramentas de build (ex.: Maven vs Gradle), versão de runtime/LTS e formato de empacotamento antes de gerar o esqueleto base oficial (REQ-007 / RNF-005).
- **Dual-Verification Gate com Resolução Integral de De-Para (Fase 4):** A aprovação da migração exige quadruplo critério determinístico: (1) 100% de sucesso em testes de caracterização automatizados (*Golden Master*) executados contra o baseline legado; (2) 100% de resolução dos itens da Matriz De-Para no escopo da fase (`[✅ MIGRADO]` ou `[ℹ️ DESACOPLADO]`); (3) comprovação de cobertura integral da matriz de regras de negócio extraídas via `@docs-engineer` (modo `business_rules:extract`), com `@arch-advisor` (modo `business_rules:analyze`) e contexto técnico de **origem** atestando explicitamente que nenhuma regra ou efeito colateral do inventário 5D foi omitido (REQ-005 / REQ-006); e (4) atesto estrutural do `@codegraph-engine` comprovando zero ciclos e zero código morto novo introduzido.
- **Camada Redundante Pós-Migração (Fase 6):** Nenhuma migração é liberada para cutover em produção sem a execução da Tríplice Auditoria Pós-Migração (Reverse Orphan Audit, Mutation Parity Resilience e Differential Shadow Replay), garantindo que nada do legado foi silenciosamente esquecido ou truncado pelo processo de migração (REQ-008 / REQ-009).
- **Referência Técnica e Contratos:** Especificação de requisitos em [`docs/plans/requirements/20260830-090000-migration-engine.md`](../../../docs/plans/requirements/20260830-090000-migration-engine.md) e Technical Blueprint em [`docs/plans/architecture/20260830-090300-plano-motor-migracao-agnostica.md`](../../../docs/plans/architecture/20260830-090300-plano-motor-migracao-agnostica.md).

> **Diretórios Canônicos de Persistência R-064 (`docs/plans/<tipo>/`)**: Gate 1 (`plan_type: architecture`) em `docs/plans/architecture/` (e `docs/plans/requirements/` para requisitos, `docs/plans/architecture/` para arquitetura, `docs/plans/test-strategy/` para estratégia de testes); Gate 2 (`plan_type: implementation`) em `docs/plans/implementation/`. Agentes planejadores/advisors permanecem 100% Read-Only (com `author` preservando o autor intelectual real do plano e proibição de `@arch-advisor` (modo `solution`) materializar docs no `WORKFLOW-BUG-FIX`), delegando a escrita física do `.md` a `@docs-engineer` antes da aprovação humana (`status: APPROVED`, `approved: true`, `allowed_files`).

- **Quality Gate Pós-Execução de Conformidade com o Plano (`plan-conformance-patterns` N1/N2/N3 — R-064 / `invariantes-e-protocolos.md § 10.9`)**: Na etapa de Revisão / Quality Gate pós-implementação (acionada via handoff `motivo: "revisao_conformidade_pos_execucao"` com o plano em `status: "REVIEW_PENDING"`), o `@code-review` (Read-Only, Agency Score 3 — em conjunto com `@security-reviewer` e `@code-review` (modo `adr`) quando aplicável) DEVE auditar obrigatoriamente o diff implementado contra o `active_plan_ref` nos níveis **N1** (respeito estrito a `allowed_files` e frontmatter R-064), **N2** (completude 1:1 da Matriz De-Para, requisitos EARS `REQ-NN` e tasks) e **N3** (aderência semântica, contratos arquiteturais e R-065). O fluxo só transiciona para `status: "COMPLETED"` mediante registro de `post_exec_review_verdict` (`PASS` ou `PASS_WITH_WARNINGS`), `post_exec_reviewer: "@code-review"` e `post_exec_reviewed_at`; em caso de `FAIL`, retorna ao developer executor via `motivo: "conformidade_reprovada_retorno_execucao"` (teto de 2 rodadas antes de escalonamento HITL via `ask_questions`).
