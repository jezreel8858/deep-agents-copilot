# Capacidades por host e pontos de enforcement

Os estados abaixo descrevem a evidência no repositório. Onde há apenas instrução, blueprint ou testes unitários, a homologação real continua pendente.

| Capacidade | Copilot IDE | Headless SDK | Local Chat Gateway |
|---|---|---|---|
| Descoberta, skills e contexto | Instruções e adapters documentados; homologação por host pendente. | Adapter SDK e testes de routing no Runner; cobertura parcial. | Cobertura integral de descoberta e skills pendente. |
| Workflow, handoff e aprovação | Regras declarativas e checkpoint humano. | Handoff e execução com testes do Runner. Revisar gates por etapa. | Paridade com os workflows do Runner pendente. |
| Receipts, perfis e kernel | Contrato de receipts e [perfis IDE](../../.github/skills/handoff-governance/references/perfis-execucao-ide.md). | Evidência de runtime e testes do Runner. | Instrumentação e cobertura de execução a verificar por fluxo. |
| Checkpoint e retomada | Orientações de operação. | Consulte o [blueprint do Runner](../architecture/BLUEPRINT_COPILOT_SDK_HEADLESS_RUNNER.md) para limites. | [Implementação](../../deploy/local-chat-gateway/src/local_chat_gateway/checkpoint_engine.py) e testes unitários. |
| Segurança e observabilidade | Limites pelas ferramentas e permissões do host. | Controles e telemetria conforme o Runner. | Blueprint e configurações próprias do Gateway. |

| Controle | Ponto de enforcement | Tipo e limite |
|---|---|---|
| Workflow e guardas | [Grafo](../../.github/agents/routing-graph.yaml) e adaptador do host | Estado e guardas quando implementados. A interpretação do restante depende do host. |
| R-064 | [Invariantes §10](../../.github/agents/workflows/invariantes-e-protocolos.md) e [preflight](../../tools/plan_lineage_query/preflight.py) | Preflight é determinístico. Revisão semântica e aprovação humana são etapas distintas. |
| Governança de documentação | [Governance Sync](../../tools/governance_sync/README.md) e [quality gate](../../.github/workflows/routing-quality-gate.yml) | Validadores determinísticos apenas no escopo efetivamente integrado. |
| Permissões e falha fechada | [Governance Kernel](../guides/governance-kernel.md) | Verificar os controles disponíveis no host e as capacidades exigidas pelo fluxo. |
