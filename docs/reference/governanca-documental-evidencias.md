# Evidências de governança documental

Registro parcial do [plano macro](../plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md). A revisão do PR #108 partiu de `9f553b93bcd9255e6187af29a4f68bba41d5b156`. As classificações abaixo descrevem o alcance demonstrado pelo checkout e pelos testes.

| Finding | Evidência inicial | Correção | Teste de regressão e evidência | Status |
|---|---|---|---|---|
| F01 | Remover ambos os marcadores antes desativava a projeção. | Região obrigatória, com erro antes da escrita quando os limites são ambíguos. | Casos de remoção, inversão, duplicação, ID alterado e drift. Testes preservam bytes externos e comparam projeções repetidas. | Implementado no escopo. |
| F02 | Repo Map misturava valores gerados e antigos, além de árvores manuais. | Inventário gerado e mapa orientado por responsabilidades. | Check, dry-run, dois applies idempotentes e regressão contra contagens antigas. | Implementado no escopo. |
| F03 | README e índices continham metadados e autoria desatualizados. | Fonte canônica para papéis, modos, escopo e R-064. | Regressão de CLI, autoria e estado `REVIEW_PENDING`. A avaliação de mercado fica identificada como histórica. | Saneamento parcial. |
| F04 | Relatório retornava somente candidatos. | Gate binário para violações mecânicas e coleta comparável de novos, agravados e resolvidos. | Teste de saída e severidade, cobertura `PARTIAL` e proteção sem tolerância no comando de CI. | Gate ativo no workflow; validação remota e escopo ampliado pendentes. |
| F05 | Detector cobria links Markdown simples. | Detecção adicional de referências de arquivo, destinos fora do checkout, links por referência, âncoras e entidades. | Fora de escopo e caminho do ambiente podem ser confirmados; suspeitas de âncora e referência textual continuam candidatas. | Parcial. |
| F06 | Vigência afetava somente a seleção básica de documentos. | Verificação de `source_of_truth`, com política de arquivos rastreados e proibição de fontes históricas explícitas. | Testes de bypass por metadata, arquivo e template; consulta histórica permanece possível. Ver [consumidores e limites](hosts-e-enforcement.md). | Parcial por host. |
| F07 | Catálogo e skill necessários estão fora da allowlist aprovada do plano macro. | Proposta territorial mínima registrada no Lote 9. | Entrega atômica e testes de paridade dependem de aprovação da extensão. | Pendente. |
| F08 | Lote 2 estava `COMPLETED` sem conformidade pós-execução registrada. | Estado corrigido para `REVIEW_PENDING`, com decisão humana preservada. | Regressão exige evidência de revisão para plano concluído desta missão. | Corrigido no Lote 2; revisão de outros lotes ainda em aberto. |

## Critérios de aceite

| Critério | Evidência e estado |
|---|---|
| CA-01 | Portal, guias e inventário disponíveis. Cobertura completa de documentos e hosts pendente. |
| CA-02 | Gate sem bloqueios no recorte determinístico atual. Candidatos de referência pendentes. |
| CA-03 | Repo Map obrigatório, derivado do checkout e com regressão contra drift. |
| CA-04 | Check/dry-run em leitura, apply idempotente e bytes externos à região preservados. |
| CA-05 | Sete artefatos retirados antes desta revisão. Cinco caminhos legados do Gateway aguardam autorização de retirada; outras disposições no [Repo Map](../repo-map.md). |
| CA-06 | Suítes locais e workflow configurado para Linux e Windows. Homologação remota precisa ser associada ao HEAD do PR. |
| CA-07 | Contrato de findings preservado. Integração do Auditor depende do Lote 9. |
| CA-08 | Este documento é um registro intermediário; relatório de encerramento ainda pendente. |
| CA-09 | Lote 9 sem escrita fora da allowlist. Extensão registrada como proposta. |
| CA-10 | Paridade atômica de agente, catálogo, skill e saída pendente. |
| CA-11 | Governance Sync aplica classificação. Outros consumidores não demonstrados. |
| CA-12 | Responsabilidades, consumidores e decisões de disposição no [Repo Map](../repo-map.md). |
| CA-13 | Descoberta pelo Git e testes de documento novo. Cobertura integral de entidades e renomeações semânticas pendente. |
| CA-14 | Seleção de jobs para caminhos derivados testada localmente. Verificação da execução remota pendente. |
| CA-15 | Testes de bloqueio por classificação, arquivo, exemplo e marcadores. Cobertura global de bypass pendente. |
| CA-16 | Preflight e linhagem verificáveis. Pareceres de conformidade, limites por host e evidência de encerramento pendentes. |

O [catálogo de contratos](contratos.md) identifica produtores e consumidores conhecidos. Campos de política de segurança que dependam de responsáveis, canais ou SLAs aprovados permanecem pendentes. A missão segue aberta enquanto houver critérios sem comprovação.
