# Operação do Governance Kernel

O pacote `governance_runner` concentra as decisões determinísticas comuns de autorização. Cada host ainda responde pela procedência dos dados, pelo estado local e pela comunicação com o SDK, sessão ou Git. As decisões registram um código de motivo, a política aplicável, o gate necessário e referências mínimas de escopo e evidência.

O [plano aprovado](../plans/implementation/20261130-181000-governance-maintenance-governance-kernel.md) define os controles e a sequência de migração. [R-064 nos invariantes de workflow](../../.github/agents/workflows/invariantes-e-protocolos.md#10-r-064--duplo-gate-documental-de-planejamento-e-implementação-universal) define a aprovação do plano.

## Onde o controle atua

| Host | Controle | Evidência e limite |
| --- | --- | --- |
| Gateway AG-UI | Prevenção antes da aplicação | O Copilot SDK instalado não oferece vínculo atômico entre a decisão e o efeito. O Gateway recusa aplicação com o motivo `capability_unavailable`. O caminho condicionado a um adapter capaz tem cobertura sintética. |
| Gateway compatível com OpenAI | Prevenção antes do efeito | Permissões e escopo da rota. Aplicação permanece indisponível nessa interface. |
| Headless SDK | Prevenção na auditoria read-only | Permissões restritas, escopo de diff e delegado selecionado. O estado de capacidade SDK faz parte da evidência. O caso de uso de auditoria não executa mutações. |
| Copilot Stop hook | Detecção após o turno | Recibo físico, plano e observações de Git, quando disponíveis. A verificação pode apontar deriva depois do efeito. A ausência do Node ou do script impede o wrapper de executar a checagem. |

## Perfis de execução

A [política compartilhada](../../tools/headless-governance-runner/src/governance_runner/execution_profile.py)
classifica evidências estruturadas fornecidas por um chamador confiável em `FAST`, `STANDARD`
ou `STRICT`. O perfil define a profundidade do pipeline: não seleciona o workflow, não atribui
um tier de plano e não seleciona o modelo. Ele não comprova escopo, não aprova plano e não
concede escrita. A política não tem configuração obrigatória nem faz descoberta no router.

O motor de roteamento anexa a avaliação depois de escolher a rota. O score lexical não
prova baixo risco. Evidência ausente gera `STRICT / UNKNOWN / PROVISIONAL`; `impacts=None`
é diferente de um conjunto de impactos verificado e vazio. O classificador consome o
resultado da verificação de elegibilidade light fornecido pelo host, não o deduz pelo
tamanho do diff ou pela presença de um plano. Uma preferência tipada pode elevar, nunca
reduzir, o perfil; texto do chat não é uma preferência configurada.

| Integração | Capacidade desta fase |
| --- | --- |
| Motor de roteamento compartilhado | Consultiva: recebe evidência tipada opcional e retorna a avaliação na decisão de rota. |
| Gateway AG-UI e compatível com OpenAI, no fluxo que prepara a governança | Detectiva: anexa a avaliação ao span `governance.route`; não coleta evidência adicional nem altera permissões ou resposta HTTP. |
| Copilot na IDE | Aplicada pelo router: o MCP local `governance-receipt/assess_execution_profile` executa a política sem Gateway e registra o perfil por trace; o router monta `ordem_execucao` conforme `invariantes-e-protocolos.md` § 4.4, a raiz confere o perfil, propaga o `profile_note` e reavalia com lock monotônico; `validate_advisory_receipt` exige a nota registrada no recibo consultivo. A aplicação depende de o modelo seguir as instruções; o host não intercepta chamadas. Veja o [roteiro de homologação](roteiro-teste-host-agent-root.md#7-homologação-de-perfis-no-agent-mode). |
| Stop hook e aplicação web | Não projetam ou aplicam perfis nesta fase. Os controles existentes permanecem. |

Para investigar uma decisão, filtre o span por `governance.execution.profile`,
`governance.risk.assessment_status` e `governance.policy.version`. Os reason codes indicam
o fato observado (`VERIFIED_READ_ONLY`, `BOUNDED_MUTATION` ou o valor do gatilho de impacto),
a lacuna (`INSUFFICIENT_EVIDENCE`, `UNRESOLVED_ROUTE`) ou a inconsistência
(`INVALID_EVIDENCE`, `CONFLICTING_EVIDENCE`). A lista completa está na fonte executável.
Não são enviados fatos brutos do classificador. Métricas do span permitem contar avaliações
observadas, mas não provam redução de custo, latência ou handoffs.

`reassess_execution` preserva o maior risco confirmado após o lock da mesma operação.
Na IDE, a reavaliação está ligada ao MCP (estado em memória do processo por trace; `locked` após plano aprovado ou etapa mutativa). No gateway, ainda não está ligada à persistência, aos checkpoints ou aos handoffs. Nenhum perfil dispensa gate humano, plano R-064, testes ou quality gate. Para reverter, retire a
integração de perfil com um revert de seu diff; não reverta permissões, dados, atestações
ou recibos.

## Requisitos para aplicação no Gateway AG-UI

1. Provisionar a fonte apontada por `GATEWAY_APPROVED_PLAN_ATTESTATIONS_PATH` em um mount POSIX somente leitura, fora de todas as raízes canônicas dos projetos. Executar o Gateway como usuário sem privilégios. Os ancestrais fora de mounts somente leitura devem pertencer ao root e impedir escrita por grupo e outros. O SDK e os usuários do workspace ficam sem autoridade de administração da fonte.
2. Provisionar uma única atestação ativa para o par projeto e raiz canônica, workflow e agente esperados. Vincular a revisão, o autorizador e a validade à identidade do plano físico e ao escopo atestado. Ajuste ou revogação deve chegar à fonte controlada antes de permitir nova autorização.
3. Usar `GATEWAY_OPERATOR_APPROVAL_TOKEN` somente em implantação com uma autoridade de operador identificada. Provisionar o segredo separadamente do bearer geral e fora do contexto do projeto e do SDK. O proxy de operador deve autenticar o operador, remover valores recebidos do cliente para `X-Gateway-Operator-Approval` e inserir o valor gerenciado somente na solicitação autorizada da rota de resposta de edição. Preservar a proteção de transporte e impedir que o segredo apareça em logs, traces ou respostas.
4. Quando houver transporte SDK capaz de vincular a operação ao efeito, confirmar em teste controlado que o operador pode aprovar um diff no escopo. O bearer geral não autoriza a aprovação. Uma prova incorreta deixa o identificador pendente disponível para nova tentativa dentro da validade. Rotação ou revogação invalida a autorização anterior.
5. Operar em modo reduzido quando faltar atestação válida, prova de operador, vínculo de sessão ou capacidade verificável do SDK. Leitura e proposta de edição seguem as permissões anteriores. A configuração de operador único pressupõe isolamento e autoria verificável no proxy ou na borda configurada.

A prova de operador autentica o ato de aceitar o diff na implantação configurada. A atestação do plano vincula a autorização de planejamento ao projeto e ao escopo. Após a espera humana, o Gateway precisa revalidar essas provas, a identidade da operação e o estado de sessão/projeto antes de conceder a permissão SDK para aquela operação.

### Contrato da fonte de atestações

A fonte é um arquivo JSON com `version: 1` e a lista `attestations`. Use os campos do exemplo e os valores do ambiente. A identidade do registro usa exatamente o ID do projeto, a raiz absoluta canônica vista pelo Gateway, o workflow ativo e o ID do agente ativo. Deve haver uma única entrada vigente para essa identidade. Use timestamp ISO 8601 com fuso em `expires_at` e altere `revision` ao substituir a autorização.

```json
{
  "version": 1,
  "attestations": [
    {
      "project_id": "projeto-exemplo",
      "project_root": "/workspaces/projeto-exemplo",
      "workflow": "WORKFLOW-GOVERNANCE-MAINTENANCE",
      "agent": "developer",
      "authorizer": "autoridade-de-planejamento",
      "revision": "rev-001",
      "expires_at": "2027-01-01T00:00:00Z",
      "plan_ref": "docs/plans/implementation/20261130-181000-governance-maintenance-projeto-exemplo.md",
      "plan_sha256": "<sha256-do-arquivo>",
      "allowed_files_sha256": "<sha256-do-escopo>"
    }
  ]
}
```

Calcule `plan_sha256` sobre os bytes exatos do arquivo físico, incluindo as quebras de linha. Calcule `allowed_files_sha256` sobre a lista do frontmatter, na ordem original, codificada como JSON UTF-8 compacto. Preencha ambos como 64 caracteres hexadecimais minúsculos.

```python
import hashlib
import json
from pathlib import Path

import yaml

content = Path("caminho-do-plano-de-implementacao.md").read_bytes()
lines = content.decode("utf-8").splitlines()
metadata = yaml.safe_load("\n".join(lines[1:lines.index("---", 1)]))
scope = json.dumps(metadata["allowed_files"], ensure_ascii=False, separators=(",", ":"))
print("plan_sha256", hashlib.sha256(content).hexdigest())
print("allowed_files_sha256", hashlib.sha256(scope.encode("utf-8")).hexdigest())
```

O plano precisa estar no caminho canônico de implementação, com `plan_ref` autorreferencial, `plan_type: implementation`, `approved: true`, status `APPROVED` ou `IN_PROGRESS`, escopo válido e workflow compatível. O arquivo-fonte e o plano têm limite de 1 MiB cada. O Gateway relê ambos antes da autorização final. Alterar bytes, ordem do escopo, estado do plano, revisão ou validade exige nova evidência coerente.

Os padrões de escopo usam caminhos relativos com `/`, correspondências exatas, diretórios com barra final, `*` no segmento e `**` como segmento de globstar. O provedor recusa links e aliases físicos nos caminhos avaliados. O provedor verifica no descriptor aberto que o mount é somente leitura e compara sua identidade com o caminho atual. Em Windows e ambientes sem essa capacidade POSIX, a atestação permanece indisponível.

### Limites da aplicação nativa

O modo `apply` precisa de `GATEWAY_GOVERNANCE_PERMISSIONS`, atestação e credencial válidas, projeto e workflow ativos, e papel de executor `developer`, `test-engineer`, `docs-engineer` ou `governance-maintainer`. O header de operador acompanha o `POST /v1/file-edit/{request_id}/respond` com o corpo existente `{"action":"approve"}`. Ausência ou erro de prova retorna HTTP 403 e preserva o identificador pendente enquanto vigente. O Gateway remove `GATEWAY_API_KEY`, `GATEWAY_OPERATOR_APPROVAL_TOKEN` e `GATEWAY_APPROVED_PLAN_ATTESTATIONS_PATH` do ambiente herdado pelo SDK. A implantação também precisa isolar arquivos e credenciais do processo filho e do workspace.

A aplicação elegível cria ou substitui um único arquivo de texto UTF-8. A solicitação SDK deve provar o alvo canônico e fornecer o texto final completo. O Gateway lê o conteúdo anterior completo, registra a identidade do destino ou do diretório pai e compara a prova após a espera humana. O limite é 2 MiB para cada snapshot de texto. Remoção, rename, múltiplos alvos, aprovação gerenciada pelo SDK, concessão extra de caminho e bypass de sandbox são recusados. Evidência incompleta ou alterada também resulta em recusa.

A CAS consome a concessão depois das verificações de estado. Um adapter de escrita precisa vincular a decisão ao alvo e ao conteúdo no momento da aplicação. O `ApproveOnce` do Copilot SDK instalado não carrega esse vínculo, então a rota de produção recusa a operação. A pré-autorização e a execução física permanecem evidências distintas.

## Investigar uma decisão

Correlacionar o código de decisão com projeto, operação, gate e referências de evidência autorizadas. Para uma recusa na aplicação, verificar a procedência e vigência da atestação, a identidade da operação, o escopo do plano e o estado do checkpoint antes de repetir. Identificadores de aprovação são de uso único e não devem ser reutilizados após consumo ou expiração.

Para um alerta no Stop, distinguir um diff Git vazio de observação indisponível. Conferir a disponibilidade do runtime e do baseline, o recibo e o plano físicos e a cobertura de escopo das mudanças que o hook observou.

No Gateway, o span de chat pode incluir `deep_agents.chat.reported_tool_names` com até 16 rótulos distintos do catálogo global, na ordem da primeira ocorrência. O Gateway descarta relatos sem correspondência antes da serialização OTLP. O atributo escalar mantém a camada de sanitização existente do Collector. O campo registra informação reportada, sem estabelecer identidade de invocação, duração, sucesso, autorização ou efeito. Use eventos observados do SDK ou do runtime para comprovar execução e os registros autoritativos para comprovar consumo ou progressão. Quando essas fontes não trouxerem o fato, registre a lacuna na timeline. Painéis e métricas baseados nos antigos spans filhos podem apresentar menos execuções ou deixar de exibir latência e sucesso dessa fonte. Use spans observados pelo SDK ou runtime para essas métricas.

## Reverter uma mudança do kernel

Capturar o estado pré-lote e restaurar apenas o patch da tarefa afetada. Preservar as alterações locais anteriores e os registros de auditoria. Manter aplicação desabilitada se a reversão retirar uma garantia de autorização crítica. Reexecutar os casos de autorização, recusa e isolamento do host afetado e o teste de sincronização de governança antes de reativar.

## Arquitetura e complexidade observada

Na base `9b4e0ee`, Gateway e Headless já reutilizavam o motor de roteamento. Os callbacks do Gateway repetiam a classificação nativa e as guardas de entrada, e as evidências de plano, concessão e recibo ficavam em pontos distintos. Após a consolidação, o Python compartilha os predicados determinísticos em `governance_runner.policy` e mantém os validadores de roteamento. Os adapters Gateway, Headless e Stop permanecem donos das provas de sessão, SDK ou Git. O Stop continua em JavaScript e reutiliza as fixtures na interseção detectiva.

A contagem segue o recorte congelado no [Gate 2](../plans/implementation/20261130-181000-governance-maintenance-governance-kernel.md#7-aceite-testes-e-medidas-congeladas). Python conta `If`, `IfExp`, `ExceptHandler`, `Match` e os operadores extras em `BoolOp`, atribuindo funções aninhadas ao seu próprio escopo. JavaScript conta `if`, `catch` e ternários explícitos. As duas medidas têm unidades diferentes.

| Recorte | Base | Após | Composição |
| --- | ---: | ---: | --- |
| Gateway, mesmos símbolos Python | 158 | 166 | Rotas 52→62, política 37→35, SDK 56→56, store 6→6 e checkpoint 7→7. |
| Gateway, auxiliares novos | 0 | 172 | Normalização SDK 10, prova de efeito e ambiente 33, autorização de rota 20, CAS 3, credencial 7 e provedor e plano físico 99. |
| Headless, recorte Python | 33 | 35 | Ponte de permissão, delegação e capacidade. |
| Roteamento compartilhado, recorte Python | 18 | 18 | Validação de agente, checkpoint e transições. |
| Núcleo de decisões novo, Python | 0 | 25 | Decisões compartilhadas, incluindo escopo, agência, aprovação e identidade. |
| **Recorte Python total** | **209** | **416** | Inclui a lógica deslocada e as verificações novas. |
| Stop, recorte JS | 33 | 60 | Símbolos comparáveis passam a 52, com mais 8 ramos auxiliares. |

Os dois callbacks SDK tinham 30 ramos em conjunto. Agora somam 19 ramos nos callbacks e 10 nos três auxiliares compartilhados de caminho, recusa e leitura, totalizando 29 nesse recorte. A complexidade total medida cresceu com a verificação da autoridade, plano físico, ciclo de aprovação, estado e efeito SDK, além da classificação da evidência Git. A redução líquida global não foi atingida no recorte medido.


## Distribuição da governança de execução

Agents e prompts retêm responsabilidades, contratos e referências às skills aplicáveis por papel. As regras de lote e limite de turnos vivem em `.github/skills/context-mode/SKILL.md`. Validação agrupada e escopo de escrita usam `efficient-batch-code-modification`. O formato e o ciclo de receipts usam `agent-contracts` e o MCP `governance-receipt`. Handoffs e correlação usam `handoff-governance`. O Gate de Roteamento executa as auditorias que rejeitam reinjeção em artefatos ativos e consumidores de CI. O pacote de sincronização legado foi retirado, junto com o fragmento, o mapa de papéis e as entradas de geração.

```mermaid
flowchart LR
    W["Workflow, perfil e contrato"] --> A["Adapter e capacidades do host"]
    A --> K["Governance Kernel existente"]
    K --> E["Efeito vinculado ou bloqueio"]
    E --> M["Validação e receipt"]
    M --> T["Telemetria e evidências"]
    S["Skills por operação"] --> A
```

| Caminho | Nível e evidência | Fallback ou limite |
| --- | --- | --- |
| Headless Runner | Política territorial, orçamento premium e validação de etapas nas interfaces existentes. | Contagem de turnos do IDE e premium requests permanecem unidades distintas. |
| Gateway e SDK | Autorização preventiva para efeitos no executor escopado e comprovado, incluindo plano e sandbox. Validação posterior para receipts e evidência observada. | Sem prova de autorização, o caminho governado bloqueia. O gateway é opcional na IDE. |
| Copilot JetBrains e VS Code | Guidance de batching, turnos e retry. O hook mecânico nega sequência quando recebe eventos suficientes; sua cobertura por sessão e delegação requer homologação. | Falha ou ausência do hook de eficiência preserva as instruções mínimas e a validação disponível. Esse hook não concede autorização de escrita. |
| Copilot CLI e outros bundles | Skills e contratos projetados pelos mecanismos existentes. | Capabilities sem prova permanecem não homologadas. Mutação nativa de Codex e Claude continua degradada. |

A equivalência exige observar efeito permitido e bloqueado por host e caminho. Fixtures do MCP e SDK comprovam integração, mas não a homologação nativa. Comparar previamente carga de skills, contexto e efeitos nas mesmas versões e cenários. Reter proteção específica onde não houver prova de equivalência. O rollback restaura a revisão anterior com fragmento, templates e consumidores juntos. A validação de R-064 e o sandbox permanecem nas rotas existentes.

### Rastreabilidade e tamanho das instruções

| Regra | Destino atual | Prova e condição |
| --- | --- | --- |
| R-059/R-060 | Context Mode e o guard PreToolUse existente, com budget premium separado no Runner | Fixture do hook cobre sequência, negação e reset por lote; instruções cobrem timeout, troca de estratégia e corte do ciclo onde o evento não é observável. |
| R-051/R-064 | Validação agrupada no procedimento de batch e autorização territorial no kernel/Gateway | Casos de plano adulterado, sandbox, effect scope e receipts do MCP validam os caminhos instrumentados. |
| R-068 | Schema de step delta, Agent Root, atestação e MCP | Testes de despacho, identidade, modelo de recibo e escopo de alteração. Prompts utility preservam o contrato sem molde. |
| R-042 e OTEL | Contrato de handoff e infraestrutura de telemetria | Validar correlação e idempotência no caminho observável; não atribuir a um hook um evento não observado. |
| R-027/R-020 | Intake e terminal | Formato canônico e diagnóstico compacto. Quando necessário, manter clarificação em separado da aprovação R-064. |
| Warm Start/hidratação | CodeGraph e sessão/linhagem já existentes | Regras especializadas de build-if-missing, batch query e dados inertes permanecem nos destinos correspondentes. |

A mesma coleção de 38 artefatos ativos passa de **5.937 para 5.422 linhas** e de **475.879 para 382.460 bytes UTF-8** com quebras normalizadas em LF. A diferença é de 515 linhas e 93.419 bytes. Não foram adicionados componentes de runtime. Essa é uma métrica estática do corpus.

## Evidências de verificação

| Suíte | Baseline | Após a implementação |
| --- | --- | --- |
| Gateway, unitária | 345 aprovados e um timeout CodeGraph aprovado em repetição isolada | 400 aprovados |
| Gateway, integração | 74 aprovados | 79 aprovados |
| Headless | 531 aprovados | 563 aprovados |
| Fluxos operacionais, incluindo Stop | 54 aprovados | 74 aprovados, incluindo 29 casos do Stop |
| Roteamento e auditoria da governança | 1.101 aprovados e 5 falhas esperadas | 1.101 aprovados e 5 falhas esperadas |

Os testes usaram Windows, Python 3.12.4, pytest 9.0.3 e Node 24.15.0. A validação de sintaxe do hook e a sincronização dos 21 artefatos normativos passaram. O teste sintético de integração do Gateway distingue aprovação, recusa, expiração, deriva de alvo e escopo e ausência de capacidade. A suíte comprova a recusa no caminho sem vínculo atômico. Ela não comprova aplicação física com o Copilot SDK instalado.

## Verificação complementar por host e caminho

**Veredito de homologação: PARTIAL.** A migração estrutural e os caminhos observáveis têm regressões reproduzíveis. A promoção exige homologação indispensável no host. O guia original e o plano executivo distinguem a evidência da baseline (A), a equivalência do candidato (B) e a validação final (C). Os resultados abaixo são obtidos no checkout, com fixtures e scripts identificados. Não constituem recibos retroativos de ondas.

| Prova | Caminho | Evidência e limite |
| --- | --- | --- |
| A — Baseline | Checkout `747dd3c485e6ba1b3c7141ba8db99ca7c0238f2d` | Inventário do corpus e verificação dos contratos. O fixture de bug fix preexistente submete RED sem preparar o contexto técnico e recebe `technical_delivery_required`. |
| B — Candidato | Guard Bash/PowerShell, MCP stdio, SDK/Gateway com fixture e exportação Codex em cópia | Regressões permitem sequência válida e negam sequência inválida, preservam identidade, contrato de despacho, rejeição por fronteira territorial, e detectam reinjeção. A carga e o uso reais das skills nos hosts nativos continuam pendentes. |
| C — Sistêmica | Suítes do repositório e Actions do PR #101 | O resultado é associado ao SHA publicado pelo PR. Há testes de contrato e execução de componentes. Não usar contagens estáticas para inferir comportamento nativo. |

### Checkpoint do operador para homologação real

| Host | Hoje | Roteiro de comparação A/B |
| --- | --- | --- |
| IntelliJ Copilot | Pendente em sessão principal, prompt slash e chamada delegada | Testar primeiro em instalação e workspace descartáveis, com IDE/plugin/modelo fixados. Executar o mesmo corpus na baseline e no SHA final sem depender de Gateway ou runner headless. Incluir um único alvo e dois alvos, tarefa curta, falha por timeout e retomada. |
| VS Code e Copilot CLI | Pendente de execução nativa | Usar a mesma matriz e registrar quais eventos chegam ao hook, quais ferramentas constam no despacho e quais efeitos foram observados. |
| Runner/SDK, Gateway e MCP | Prova de componente e integração com o código vigente | Distinguir fixturas do SDK, subprocesso real do MCP, autorização territorial antes do efeito e teste de progressão depois do receipt. Nenhum resultado se transfere para uma IDE. |
| Codex/Claude e demais bundles | Geração, identidade e restrições testadas na exportação. Paridade comportamental não homologada. | Conferir a apresentação e ativação das skills fora da fixture. Mutação nativa permanece degradada onde o executor não vincula o efeito ao território. |

1. Registrar os SHAs, versões, prompts, capabilities declaradas, política efetiva, alvo e resultado esperado antes de executar. Usar o mesmo corpus, configuração e condições de falha nos dois SHAs.
2. Observar carga e utilização das skills, tool calls e tool turns discriminados, seleção de ferramenta, limiar de lote, Warm Start, um retry com estratégia distinta, corte no segundo timeout e no quarto turno sem conclusão. Testar a indisponibilidade de Context Mode e verificar o fallback permitido.
3. Em uma operação R-064 autorizada, verificar um efeito dentro do território, a recusa ou detecção do efeito fora da allowlist, a validação agrupada e o receipt original. Em caso negativo, verificar se o bloqueio foi antes do efeito ou se houve somente detecção, e se a etapa permaneceu pendente.
4. Em chamada delegada autorizada e observável, confirmar um evento por despacho, identidade do responsável, ordem por sessão, correlação e ausência de duplicação após replay. Comparar reidratação legítima com dados de entrada inertes, sem interceptar conteúdo de outra sessão.
5. Guardar resultados sanitizados com origem do evento e o SHA. Se uma capacidade que suporta a retirada não puder ser demonstrada, manter o guardrail local aplicável e manter a promoção bloqueada. A ausência de observação é uma lacuna, sem criar eventos nem homologar por simulação.

No caminho em que o host não fornece a skill em tempo útil, o prompt de implementação mantém limiar, orçamento, corte, retry limitado e escopo no texto local. Prompts analíticos preservam leitura, e o registro de handoff permanece obrigatório no ponto apto. A validação do plugin e a equivalência do candidato dependem de operador autorizado. Revisão independente N1/N2 não foi executada nesta sessão. A verificação de território por diff é evidência auxiliar de N1.

### Decisão T-16 por cláusula

"REUSE_VERIFIED" se aplica somente à interface e ao nível de prova indicado. "GUIDANCE_REQUIRED" preserva orientação quando o mecanismo não vê o efeito. "BLOCKED" identifica capacidade indispensável sem prova. Uma extensão só recebe "EXTEND_REQUIRED" ou "EXTEND_BENEFICIAL" quando houver lacuna ou benefício mensurável no caminho aplicável e a aprovação R-064 correspondente. Em C14, o estado do hook por diretório é uma lacuna se for exigido isolamento mecânico entre sessões concorrentes no mesmo workspace. Antes de ampliar o escopo, comprovar que o host entrega ID estável para separar as sessões. Nenhuma extensão produtiva fora da allowlist foi realizada.

| Cláusula | Semântica original e preservada | Mecanismo e caminho | Decisão no nível demonstrado | Prova, limite, fallback e custo |
| --- | --- | --- | --- | --- |
| C01 | Batch ≥2 antes de tool calls | Hook de sequência Bash/PowerShell e skill Context Mode | REUSE_VERIFIED no hook isolado; GUIDANCE_REQUIRED quando o host não expõe evento | Aceita lote/nega segunda chamada. Hook não conta os alvos de toda tool. Sem novo subprocesso no produto. |
| C02 | JavaScript para I/O e shell restrito | Context Mode § Política Anti-Timeout e ferramentas do perfil | GUIDANCE_REQUIRED para escolha do runtime no IDE | Regressão de norma detecta JavaScript opcional; app de host não observado. Recarregar orientação mínima ou suspender a operação incompatível. |
| C03 | Um retry com estratégia diferente e corte no segundo timeout | Context Mode; fallback explícito em implement e batch | GUIDANCE_REQUIRED quando timeout não é observável; BLOCKED para alegar prevenção nativa | Testes de norma detectam repetição e continuação. Sem política concorrente ou chamadas extras. |
| C04 | Cinco tool turns, separados de premium requests | Context Mode; runner/budget.py Budget | REUSE_VERIFIED para requisições no Runner; GUIDANCE_REQUIRED para turnos da IDE | Tests de Budget e limites normativos. Não converter premium requests em tool turns. |
| C05 | Breaker no quarto turno sem conclusão | Context Mode + ctx_index quando disponível | GUIDANCE_REQUIRED para corte de ciclo; REUSE_VERIFIED para a negação de sequência no script | O hook de sequência não impõe o ciclo inteiro. Checkpoint sem evidência não autoriza avanço. |
| C06 | Warm Start e retomada limitada | Context Mode, CodeGraph e sessão existente | REUSE_VERIFIED para contrato de sessão/Graph-First; GUIDANCE_REQUIRED para comportamento de IDE | Testes de replan e entrega de contexto. Preservar build-if-missing no escopo e guardar as evidências. |
| C07 | Validação agrupada após o lote | efficient-batch-code-modification, MCP receipt_mcp.js checkStepReceipt | REUSE_VERIFIED para validação detectiva do recibo; GUIDANCE_REQUIRED para agrupamento na IDE | Estrutura exige get_errors uma vez; integração bloqueia receipt sem dados. Fallback de diagnóstico autorizado, sem novo claim preventivo. |
| C08 | Escopo, plano, sandbox e HITL | Gateway plan_attestation.py load_plan_attestation e permission_policy.py | REUSE_VERIFIED nos caminhos instrumentados; BLOCKED para alegar escopo preventivo de IDE | Testes de SHA/temporalidade, módulo, alvo, sandbox e etapa. Sem autorização, interromper. |
| C09 | Um receipt de etapa apenas com molde | Schema R-068, Agent Root e MCP checkStepReceipt | REUSE_VERIFIED em contrato e progressão do MCP | Rejeita estado incompatível, identidade divergente e etapa errada. Sem molde, fora do pipeline. |
| C10 | Profile note, risco, evidência e conformance | agent-contracts, MCP checkStepReceipt e Graph-First | REUSE_VERIFIED em fixtures do contrato | Recusa omissão de preparação técnica ou escopo. Preservar regra original de arquivo e decisão. |
| C11 | Evento observado obrigatório, sem duplicação | handoff-governance §2.4, Runner criar_delegar_tool e telemetria existente | REUSE_VERIFIED para contrato/identidade no adapter; BLOCKED para emissão nativa ponta a ponta | Despacho permitido e identidade incorreta exercitados. Arts declarativos exigem evento real, sessão/ordem e reuse. Sem observação, registrar lacuna e não fabricar. |
| C12 | Correlação intacta, pré-plano e limites | handoff-governance e tools/plan_lineage_query/schema.py validate_handoff_summary_asi06 | REUSE_VERIFIED em contrato de correlação | Execução de limites/negativas de cinco linhas, 500 caracteres e instrução injetada. Router sem Context Mode. |
| C13 | Uma hidratação com dados inertes | handoff-governance, Graph-First e sessão | REUSE_VERIFIED para Graph-First; GUIDANCE_REQUIRED no host para a quantidade de tentativas | Teste de replan sem replay e ASI06. Lacuna é devolvida ao receptor/orquestrador. |
| C14 | Identidade e estado por sessão e ciclo | SessionStore.persist_graph_receipt e tools/audit_log_query.py load_audit_entries | REUSE_VERIFIED no isolamento dos contratos testados; BLOCKED para alegar isolamento do script em sessões simultâneas na mesma pasta | Positivo/negativo de sessão/trace e receipt concorrente. O script usa um arquivo de sequência por pasta; isolamento de workspace não prova isolamento de sessão. |
| C15 | Clarificação com opções reais apartada de HITL | structured-intake-patterns; gate canônico R-064 | GUIDANCE_REQUIRED na UX; REUSE_VERIFIED para bloqueio por plano DRAFT | Tests verificam estrutura e o gate independente. Conversa livre não aprova mutação. |
| C16 | Erro compacto sem ocultar bloqueio | Context Mode § timeout; terminal-governance | GUIDANCE_REQUIRED, preservando reason codes existentes | Segundo timeout e ausência de evidência têm saída definida. Sem telemetria fabricada. |
| C17 | CodeGraph só no território, batch query e build-if-missing | codegraph-engine, codegraph-optave-usage e Graph-First | REUSE_VERIFIED para fluxo Graph-First de componente; GUIDANCE_REQUIRED para invocação nativa | Casos de pré-requisito e delta de migração. Warm Start autorizado apenas no caminho aplicável. |
| C18 | Artefatos, templates e consumidores sem reinjeção | Routing Quality Gate, Toolsmith, export_bundle e auditoria existente | REUSE_VERIFIED nos artefatos e na geração observada em fixture | Negativas incluem fragmento, papéis, hook e bloco agrupado sob título novo. Revisão semântica e comportamento de host continuam separados. |

### Pendências P-01 a P-08

| ID | Resultado no candidato | Pendência |
| --- | --- | --- |
| P-01 | Provas A/B/C separadas e fallback local mínimo em operação governada | Checkpoint nativo do IntelliJ, inclusive prompts e delegação, sem Gateway obrigatório. |
| P-02 | Obrigação de emissão por despacho observado, reutilização do evento existente e Router sem Context Mode, com testes do contrato | Traço nativo ponta a ponta de emissão, correlação e não duplicação. |
| P-03 | Regras de limiar, runtime, retry, corte e ciclo exercitadas com variantes negativas. Scripts, autorização e receipts exercitados nos caminhos observáveis | Guidance não é prova de prevenção nem de comportamento real. |
| P-04 | Referências ativas removidas. Context Mode concentra runtime/retry, batch mantém validação da mutação, terminal mantém execução de terminal | Documentação histórica preservada. |
| P-05 | Audita fontes ativas, arquivos e comandos legados, e agrupamento transversal com título diferente. Bundle Codex gerado em fixture | Pesquisa semântica e execução no host permanecem verificações separadas. |
| P-06 | Frontmatters dos 38 artefatos conferidos byte a byte após normalizar quebras. O prompt do Router mantém R-054 sem orientar o uso de ferramentas de Context Mode. Orientação de escrita retirada de prompts analíticos, e handoff local no caminho aplicável | Observação de carga das skills por host. |
| P-07 | Matriz C01–C18, alvos já cobertos ou preservados, tarefas e critérios reconciliados | Sem conclusão retroativa de receipts ou de gates formais. |
| P-08 | Provas referenciadas no SHA do PR. Falha preexistente reproduzida e isolada no relatório | N1/N2 independente, medições operacionais e homologação nativa. |

### Reconciliação da allowlist e microtarefas

Allowlist: **87 caminhos**. O PR anterior alterava **79**. O diff acumulado altera **80** e preserva **7**. Nesta rodada, **24** caminhos receberam correção dentro da mesma allowlist.
| Alvo autorizado preservado | Motivo |
| --- | --- |
| `.github/hooks/README.md` | Monitorado como parte do contrato ou das auditorias vigentes. Nenhuma substituição necessária para esta lacuna. |
| `.github/skills/terminal-governance/SKILL.md` | Execução terminal escopada já tem instruções próprias. O retry de Context Mode foi consolidado no destino específico. |
| `tests/governance_audit/test_session_lifecycle_governance.py` | Monitorado como parte do contrato ou das auditorias vigentes. Nenhuma substituição necessária para esta lacuna. |
| `tests/governance_audit/test_toolsmith_verify.py` | Monitorado como parte do contrato ou das auditorias vigentes. Nenhuma substituição necessária para esta lacuna. |
| `tests/operational_flow/test_stop_hook_receipt_validator.py` | Monitorado como parte do contrato ou das auditorias vigentes. Nenhuma substituição necessária para esta lacuna. |
| `tools/headless-governance-runner/tests/runner_unit/test_governance_policy.py` | Monitorado como parte do contrato ou das auditorias vigentes. Nenhuma substituição necessária para esta lacuna. |
| `tools/headless-governance-runner/tests/synth_unit/test_budget_gate.py` | Monitorado como parte do contrato ou das auditorias vigentes. Nenhuma substituição necessária para esta lacuna. |

| Arquivo nesta rodada | Justificativa |
| --- | --- |
| `.github/agents/templates/agent-template.md` | Propagar regra de handoff no papel apto, sem injetar um bloco genérico. |
| `.github/prompts/agent-router.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/prompts/craft-prompt.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/prompts/deep-search.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/prompts/eval-workflows.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/prompts/health.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/prompts/implement.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/prompts/plan-lessons-harvester.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/prompts/plan.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/prompts/review.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/prompts/strategic-review.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/prompts/validate.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/prompts/visualize-graph.prompt.md` | R-042, fallback e/ou orientação compatível com o papel. |
| `.github/skills/context-mode/SKILL.md` | Fonte normativa e limite sem duplicar o procedimento. |
| `.github/skills/efficient-batch-code-modification/SKILL.md` | Fonte normativa e limite sem duplicar o procedimento. |
| `.github/skills/handoff-governance/SKILL.md` | Fonte normativa e limite sem duplicar o procedimento. |
| `docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md` | Validação, rastreabilidade e limites. |
| `docs/guides/governance-kernel.md` | Validação, rastreabilidade e limites. |
| `tests/governance_audit/test_context_mode_precedence_governance.py` | Regressão de norma, escopo, contratos, geração ou comportamento observável. |
| `tests/governance_audit/test_ctx_execute_capability_profile.py` | Regressão de norma, escopo, contratos, geração ou comportamento observável. |
| `tests/governance_audit/test_otel_handoff_hydration_governance.py` | Regressão de norma, escopo, contratos, geração ou comportamento observável. |
| `tests/governance_audit/test_sync_execution_protocol_invariants.py` | Regressão de norma, escopo, contratos, geração ou comportamento observável. |
| `tests/governance_audit/test_telemetry_emission_governance.py` | Regressão de norma, escopo, contratos, geração ou comportamento observável. |
| `tests/governance_audit/test_turn_budget_and_warm_start_governance.py` | Regressão de norma, escopo, contratos, geração ou comportamento observável. |

| Microtarefa | Evidência atual da revisão |
| --- | --- |
| T-10 — Fixar inventário e corpus basal | Baseline fixada e medição estática disponível. Medição operacional pendente. |
| T-11 — Fechar equivalência e escopo pré-Gate 2 | Escopo e matriz conferidos por diff. Parecer independente não emitido. |
| T-12 — Provar autorização e unidade de orçamento | 0/2 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-13 — Testar sequência, timeout e Warm Start | 3/3 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-14 — Provar validação de etapa e escopo no MCP | 0/1 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-15 — Provar correlação e isolamento na sessão | 3/4 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-16 — Avaliar arquitetura e destinos candidatos antes da caracterização | Matriz T-16 registra prova por mecanismo e lacunas por host. |
| T-17 — Consolidar escolha de ferramenta, retry e validação | 2/3 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-18 — Consolidar contratos e orientação indispensável | 3/3 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-19 — Trocar exigência de bloco por contrato verificável | 5/5 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-20 — Construir prova de transição e retirada | Negativas de comportamento legado representadas em fixtures. Sem atribuir receipt retroativo à transição. |
| T-21 — Desacoplar auditorias do fragmento textual | 8/9 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-22 — Preservar seleção do legado por onda | Seletor já retirado antes desta revisão. Estado final e cenários negativos exercitados, sem prova retroativa de execução por onda. |
| T-23 — Manter CI normativo na transição | 1/1 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-24 — Checkpoint IntelliJ prioritário | Integração disponível. Homologação do host e execução nativa pendentes. |
| T-25 — Checkpoint Copilot VS Code e CLI | Integração disponível. Homologação do host e execução nativa pendentes. |
| T-26 — Checkpoint SDK, gateway, runner e adapters exportados | Integração disponível. Homologação do host e execução nativa pendentes. |
| T-27 — Migrar routers e revisores read-only | 4/4 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-28 — Migrar executores com território | 4/4 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-29 — Migrar especialistas de coleta e CodeGraph | 3/3 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-30 — Migrar revisão, segurança e PR | 3/3 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-31 — Preparar e verificar a seleção antes da onda de agents | Seletor já retirado antes desta revisão. Estado final e cenários negativos exercitados, sem prova retroativa de execução por onda. |
| T-32 — Migrar prompts de fluxo e execução | 8/8 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-33 — Migrar prompts de Context Mode | 7/7 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-34 — Migrar prompts de integração e contexto | 4/4 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-35 — Migrar prompts utilitários e avaliações | 5/5 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-36 — Preparar e verificar a seleção antes da onda de prompts | Seletor já retirado antes desta revisão. Estado final e cenários negativos exercitados, sem prova retroativa de execução por onda. |
| T-37 — Migrar templates e contratos de geração | 5/5 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-38 — Validar geração e ausência de reinjeção nas ondas | Bundle real gerado em fixture. Sem execução no host nativo. |
| T-39 — Remover chamada do sync no toolsmith | 1/1 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-40 — Ativar invariantes de sistema após a última onda | 1/2 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-41 — Eliminar o módulo e o seletor transitório | 3/3 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-42 — Trocar o gate e remover fragmento e configuração | 2/2 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-43 — Remover instruções operacionais legadas | 4/4 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-44 — Excluir fragmento e mapa de papéis inertes | 2/2 alvos com diff acumulado. Evidência por domínio na matriz C01–C18. Arquivos sem necessidade de alteração permanecem preservados. |
| T-45 — Validar sistema e Routing Quality Gate | Suítes e atualização do PR seguem vinculadas ao SHA em GitHub. Liberação para promoção depende dos checkpoints. |
| T-46 — Fechar documentação e comparar simplificação | Documentação e contagens estáticas atualizadas. Medição operacional pendente. |
| T-47 — Conformidade N1 e N2 | Escopo e matriz conferidos por diff. Parecer independente não emitido. |
| T-48 — Preparar e solicitar PR quando concluído | Suítes e atualização do PR seguem vinculadas ao SHA em GitHub. Liberação para promoção depende dos checkpoints. |

### Aceites do plano raiz e complementos

| Critério | Evidência | Status |
| --- | --- | --- |
| 01 — Zero blocos ativos | T-27–T-38, T-40–T-45 | Evidência estrutural ou de integração disponível |
| 02 — Zero cabeçalhos ativos | T-27–T-38, T-40–T-45 | Evidência estrutural ou de integração disponível |
| 03 — Sincronizador removido | T-39–T-45 | Evidência estrutural ou de integração disponível |
| 04 — Templates e geradores não reinjetam | T-20, T-22, T-37, T-38, T-40, T-45 | Evidência estrutural ou de integração disponível |
| 05 — Rastreabilidade integral | T-10–T-21, T-45, T-47 | Evidência estrutural ou de integração disponível |
| 06 — Workflows sem regressão | T-14, T-15, T-23, T-38, T-45 | Evidência estrutural ou de integração disponível |
| 07 — Receipts e handoffs funcionais | T-14, T-15, T-18, T-21, T-45 | Evidência estrutural ou de integração disponível |
| 08 — Políticas executáveis testadas | T-12–T-16, T-20, T-45 | Evidência estrutural ou de integração disponível |
| 09 — Fonte normativa única | T-17–T-19, T-21, T-40, T-44, T-47 | Evidência estrutural ou de integração disponível |
| 10 — Limites documentados por host | T-16, T-24–T-26, T-46 | Parcial, com limites e checkpoints registrados |
| 11 — Copilot direto na IDE | T-24, T-25, T-38, T-45 | Parcial, com limites e checkpoints registrados |
| 12 — Prevenção com prova de efeito | T-12, T-14, T-16, T-24–T-26, T-47 | Parcial, com limites e checkpoints registrados |
| 13 — Fallback explícito e seguro | T-16–T-19, T-24–T-26, T-45 | Parcial, com limites e checkpoints registrados |
| 14 — Agents e prompts mais enxutos | T-10, T-27–T-38, T-46 | Evidência estrutural ou de integração disponível |
| 15 — Complexidade reduzida com prova | T-10, T-11, T-20, T-39–T-46 | Parcial, com limites e checkpoints registrados |
| 16 — Testes e quality gates aprovados | T-12–T-16, T-20, T-23, T-38, T-40, T-45 | Parcial, com limites e checkpoints registrados |
| 17 — Capacidades não homologadas identificadas | T-16, T-24–T-26, T-46, T-47 | Parcial, com limites e checkpoints registrados |
| 18 — Guardrails permanecem até equivalência | T-16–T-26, T-27–T-38, T-45, T-47 | Parcial, com limites e checkpoints registrados |
| M-01 — Minimalismo e justificativa | T-10, T-11, T-16, T-37, T-39–T-47 | Evidência estrutural ou de integração disponível |
| M-02 — Estratégia individual por cláusula | T-11–T-21, T-45, T-47 | Evidência estrutural ou de integração disponível |
| M-03 — Equivalência normativa | T-10–T-19, T-27–T-38, T-45, T-47 | Parcial, com limites e checkpoints registrados |
| M-04 — Sem bloco textual equivalente | T-17–T-21, T-27–T-38, T-40, T-44 | Evidência estrutural ou de integração disponível |
| M-05 — Transição segura antes da retirada | T-20–T-23, T-27–T-44 | Parcial, com limites e checkpoints registrados |
| M-06 — Governança transparente e custo operacional | T-10, T-16, T-17, T-45, T-46 | Parcial, com limites e checkpoints registrados |
| M-07 — Cobertura por host e veredito | T-16, T-24–T-26, T-38, T-45–T-47 | Parcial, com limites e checkpoints registrados |
| M-08 — Gates, dependências, papel e allowlist | T-11, T-17–T-19, T-22, T-23, T-31, T-36, T-47, T-48 | Parcial, com limites e checkpoints registrados |

O corpus estático foi medido com os mesmos 38 arquivos ativos, UTF-8 e LF. Essas contagens podem estimar volume, mas tokens observados, tool calls, tool turns, requisições premium, latência, subprocessos e memória não foram medidos em sessão real. O roteiro acima requer esse registro do operador e compara as mesmas condições. Nenhum agente foi invocado nesta revisão.

### Saneamento residual de capabilities

A validação pós-mutação usa uma chamada de diagnóstico para todo o lote autorizado. O Warm Start inicializa apenas os recursos necessários no lote inicial, reutiliza estado válido e separa o contexto da sessão, do projeto e do plano. A geração de base derivada do CodeGraph continua condicionada à capability e ao território autorizados.

No teste sintético do hook PowerShell, duas chamadas alternadas na mesma pasta com IDs de sessão distintos tiveram decisões `allow` e `deny`, respectivamente. O script atual compartilha o contador por pasta. Isso não homologa o IntelliJ nem confirma que o plugin envia identificador estável. No checkpoint real, verificar duas sessões concorrentes, o ID que o host fornece, e se lote ou reset de uma sessão interfere na outra. Sem ID estável ou sem prova de isolamento, registrar a limitação e manter a homologação pendente. O hook e as permissões não foram ampliados.
