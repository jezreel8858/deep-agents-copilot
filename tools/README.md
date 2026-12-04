# Ferramentas do repositório

| Área | Entrada | Uso e evidência |
|---|---|---|
| Sincronização documental | [Governance Sync](governance_sync/README.md) | Verificação, relatório em leitura e geração de inventário. |
| Contratos | [Validador de findings](governance_audit_findings/validate_findings.py) | Confere estrutura, evidência, fingerprint e estados do relatório. |
| Rastreabilidade | [Plan Lineage Query](plan_lineage_query/) | Consulta planos, valida esquema e executa preflight. |
| CI | [Resolvedor de escopo](ci/resolve_scope.py) | Classifica caminhos do diff e seleciona jobs. |
| Runtime | [Headless Governance Runner](headless-governance-runner/) e [readiness](runtime_readiness.py) | Execução via SDK e inspeção de capacidade declarada. |
| Modelos | [Perfis](model_profiles/) e [allowlist](model_allowlist/) | Valida configurações de roteamento e catálogo. |
| Integração | [AgentCard Exporter](agentcard_exporter/) e [Export Bundle](export_bundle.py) | Projeta definições para consumidores externos. |
| Observabilidade | [MCP OTel Proxy](mcp-otel-proxy/) e [OTel Langfuse](otel-langfuse/) | Integração de telemetria e rastreamento. |
| Visualização | [CodeGraph](codegraph-visualizer/) e [Context Insight](context-insight-visualizer/) | Inspeção de grafo e contexto. |

Consulte os entrypoints e manifests de cada componente para dependências, entradas e saídas. Os [testes de governança](../tests/README.md) verificam os contratos compartilhados.
