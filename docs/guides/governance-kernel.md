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

A mesma coleção de 38 artefatos ativos passa de **5.937 para 5.422 linhas** e de **475.879 para 381.521 bytes UTF-8** com quebras normalizadas em LF. A diferença é de 515 linhas e 94.358 bytes. Foram retirados 38 blocos ativos, cinco projeções de template e os seis arquivos do sincronizador. Nenhum componente de runtime foi adicionado. A razão de referência de quatro bytes por token dá uma estimativa grosseira de cerca de 23,6 mil tokens a menos no corpus inteiro. Esses números são de tamanho estático. Latência, memória, requisições premium, tokens efetivamente consumidos e comportamento por host exigem medição real com o mesmo corpus.

## Evidências de verificação

| Suíte | Baseline | Após a implementação |
| --- | --- | --- |
| Gateway, unitária | 345 aprovados e um timeout CodeGraph aprovado em repetição isolada | 400 aprovados |
| Gateway, integração | 74 aprovados | 79 aprovados |
| Headless | 531 aprovados | 563 aprovados |
| Fluxos operacionais, incluindo Stop | 54 aprovados | 74 aprovados, incluindo 29 casos do Stop |
| Roteamento e auditoria da governança | 1.101 aprovados e 5 falhas esperadas | 1.101 aprovados e 5 falhas esperadas |

Os testes usaram Windows, Python 3.12.4, pytest 9.0.3 e Node 24.15.0. A validação de sintaxe do hook e a sincronização dos 21 artefatos normativos passaram. O teste sintético de integração do Gateway distingue aprovação, recusa, expiração, deriva de alvo e escopo e ausência de capacidade. A suíte comprova a recusa no caminho sem vínculo atômico. Ela não comprova aplicação física com o Copilot SDK instalado.
