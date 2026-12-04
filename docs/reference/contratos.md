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
