# Catálogo de contratos compartilhados

| Contrato | Fonte canônica | Produtor e consumidor | Validação ou compatibilidade |
|---|---|---|---|
| Receipt e step delta | [Schema YAML](../../.github/skills/agent-contracts/references/receipt-step-delta-schema.yaml) | Etapas do workflow e raiz/Runner | Versão e campos declarados no schema. |
| Handoff | [Skill e referências](../../.github/skills/handoff-governance/SKILL.md) | Agentes do fluxo, adaptadores e raiz | Testes de handoff no Runner. Capacidade depende do host. |
| Findings | [Validador do contrato](../../tools/governance_audit_findings/validate_findings.py) | Auditor e coletores; entrada do processo de governança | Estados, fingerprints, conteúdo e snapshot da evidência. |
| Lineage de planos | [Convenções R-064](../plans/README.md) | Autor do plano, revisores, executores e preflight | [Schema e CLI](../../tools/plan_lineage_query/). |
| AgentCard | [JSON Schema](../schemas/agentcard.schema.json) | Exportador e consumidores A2A | Schema e [exportador](../../tools/agentcard_exporter/). |
| Migration IR | [JSON Schema](../schemas/migration-ir.schema.json) | Workflow de migração e implementações que usam o IR | Versão e requisitos descritos no schema. |

Os mantenedores dos arquivos canônicos registram mudanças de versão e compatibilidade junto às definições. Schemas privados permanecem no componente responsável.

## Matriz de organização documental e do repositório

Unidades homogêneas conforme a [disposição do Repo Map](../repo-map.md). A coluna de proprietário indica somente atribuições comprovadas. Em `4040e6b` não foi localizado CODEOWNERS versionado nem designação nominal nestas evidências para as unidades abaixo. Responsabilidade funcional e consumo foram registrados separadamente. A matriz descreve decisões existentes e não autoriza deslocamentos.

| Caminho ou unidade | Responsabilidade | Proprietário comprovado | Consumidores | Problema | Decisão | Destino | Justificativa | Blast radius | Dependências | Validação | Rollback |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Guias de contexto, setup e IA | Orientação de ferramenta e instalação | Não demonstrado | Portal e IDEs | Sobreposição aparente de assunto | Manter | Pastas atuais | Escopos distintos nos índices | Links, onboarding e adaptação de IDE | Índices e docs por host | Conferir links e classificação | Reverter apenas a edição do índice ou guia |
| Guias, arquitetura, schemas e ADRs | Operação, decisões e contratos | Não demonstrado | Usuários, agentes e validadores | Unificar ocultaria a vigência e o papel | Manter | Pastas atuais | Contratos e decisões têm ciclo de vida próprio | Referências normativas e validação de schemas | Portal, índice ADR e contratos | Links, schemas e vigência | Reverter a edição e restaurar o vínculo |
| Templates e ferramentas | Autoria, bootstrap e CLIs | Não demonstrado | Agentes, operadores e CI | Mudanças de caminho afetariam comandos e descoberta | Manter | Pastas atuais | Entrypoints e consumidores versionados | Comandos e workflows | Repo Map, manifests e scripts | Conferir inventário e CI | Reverter a alteração dos caminhos e referências |
| Web e Gateway | Aplicação e implantação | Não demonstrado | Docker, Compose, CI e operadores | Migração do Gateway sem paridade comprovada | Manter | Pastas atuais | Paridade e rollback não demonstrados para uma migração | Empacotamento e execução | Dockerfiles, workflows e compose | Build e testes Web/Gateway | Reverter a migração e os consumidores juntos caso aprovada |
| Dois HTMLs CodeGraph | Visualizações com variantes distintas | Não demonstrado | Guia e template CodeGraph | Nomes semelhantes com hashes diferentes | Manter ambas | Caminhos atuais de Web e Gateway | Diferença de conteúdo e vínculos observados | Visualização e carregamento de assets | Guia CodeGraph e template | Conferir hashes e uso de cada variante | Restaurar blobs e referências anteriores |
| Registros de consolidação na raiz | Histórico e rastreabilidade | Não demonstrado | Versão resumida e consulta humana | Reclassificação pode quebrar referência histórica | Preservar | Caminhos atuais | A versão resumida referencia a integral | Trilha histórica e links | Documentos de consolidação | Validar referência entre as versões | Restaurar os caminhos e a classificação |
| Temporários e saídas regeneráveis do Lote 7 | Saídas de geração e cobertura | Não demonstrado | Ferramentas que os regeneram | Artefatos derivados no índice | Retirados do índice | Saída regenerada ou checkout local | Recibos de regeneração e hashes no Lote 7 | Build e diagnóstico local | Geradores e ignore | Conferir índice e bytes locais | Reintroduzir apenas os blobs históricos autorizados |
| Metadados legados Gateway | Resíduo de empacotamento | Não demonstrado | Nenhum consumidor textual encontrado | Manifest atual gera outro nome de pacote | Retirados do índice | Metadado atual gerado pelo build | Validação do manifest e recibos do Lote 7 | Packaging do Gateway | Manifest do Gateway e índice | Conferir índice e build | Restaurar as entradas de índice anteriores mediante autorização |
