# GitHub Actions do repositório

Os workflows Routing e Subprojetos publicam os checks agregados **CI / Routing** e **CI / Subprojetos**. Cada check exige sucesso dos jobs selecionados pelo diff do evento e descreve no resumo os domínios que ficaram fora do escopo. Uma falha, um cancelamento ou um job selecionado que foi pulado faz o agregado falhar.

| Mudança | Validações |
| --- | --- |
| `apps/web/**` | Lint, tipos, testes e build em Linux e Windows. |
| Gateway e runner | Testes dos projetos em Linux e Windows, incluindo o conjunto compartilhado de avaliações aplicável. |
| Telemetria, visualizadores e corpus | Runner, Evals, OpenTelemetry, visualizadores e avaliação pareada em Linux e Windows. As entradas compartilhadas também acionam a governança. |
| Configuração de modelos e ferramentas de perfil | Routing e suítes de Model Profiles e Allowlist nas duas plataformas. |
| Configuração de CI | Lint de Actions e os domínios do workflow alterado. Mudanças no seletor acionam todas as validações. |
| Diff indisponível | Todas as validações dos dois workflows. |

O seletor usa as duas revisões do evento, inclui arquivos excluídos e considera os dois caminhos de um rename. Consulte `tools/ci/resolve_scope.py` para regras e `tests/governance_audit/test_ci_scope.py` para casos de regressão. A avaliação pareada mantém uma baseline fixa, definida em `ci-subprojects.yml`; o SHA aparece no resumo. Os jobs Python publicam JUnit, e as avaliações publicam o relatório pareado quando produzido.

## Diagnóstico

1. Use `gh pr checks <numero>` para identificar o check e `gh run view <run> --log-failed` para inspecionar a falha no SHA do PR.
2. Abra o resumo do seletor e confirme o domínio selecionado. Se o diff esperado ficou fora, adicione um caso que reproduza a configuração ausente.
3. Para Routing, rode `python -m pytest tests/routing_gate/ tests/governance_audit/ tests/operational_flow/ -m "slow or not slow"`. Para modelos, rode `python -m pytest tests/model_profiles tests/model_allowlist -m "slow or not slow"`.
4. Para alterações nos YAMLs, rode `actionlint` na raiz. O workflow usa a mesma versão declarada em `routing-quality-gate.yml`.

## Auditorias manuais e opt-in

- **Model Allowlist Audit.** Execute `gh workflow run model-allowlist-refresh.yml --ref main` depois que a versão estiver em `main`. O relatório pode indicar diferenças de disponibilidade e aposentadoria mesmo quando o job passa. Falhas de origem ou de parsing aparecem no log e no artefato de diagnóstico. A auditoria usa leitura e a comparação de status, sem gravar o catálogo ou revalidar preços. Antes de propor agendamento, confirme um despacho manual em `main` com relatório baixável.
- **Governance · Agent Audit.** Um PR interno de `develop` para `main`, pronto para revisão e com caminhos relevantes, é elegível quando `GOVERNANCE_AGENT_AUDIT_ENABLED=true`. O job exige o secret `COPILOT_SDK_TOKEN` e limita a execução a 15 pedidos. O check publicado pela auditoria é informativo. O job ainda pode falhar por credenciais, infraestrutura ou validação determinística. A ativação que consome créditos deve ser decidida separadamente.

## Proteção de branches e reversão

Após os checks agregados estarem publicados em `develop` e `main`, confirme seus nomes e origem em um PR pequeno para cada base. O mantenedor pode então configurar o ruleset para exigir PR e os dois checks do GitHub Actions. Se um produtor de check precisar ser revertido durante a implantação, suspenda a exigência correspondente antes de reverter o commit do workflow por PR. Restaure o requisito quando o produtor estiver disponível novamente. Compare duração e minutos de runner por tipo de alteração após acumular execuções comparáveis.

[Documentação de checks obrigatórios](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks) · [Uso seguro de GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use)
