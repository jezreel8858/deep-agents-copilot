# Evidence Gate — Auditoria de Governança Evidence-First

> Referência detalhada (lazy) da skill `governance-audit-patterns`. Consumida pelo `@agent-auditor` (Tier 2) e validada mecanicamente por `tests/governance_audit/test_auditor_evidence_contract.py`.

Princípio: **Evidence before conclusion.** Não existe obrigação de encontrar problemas; existe obrigação de reportar somente problemas sustentados por evidência suficiente.

## 1. Portão de Admissibilidade (E1–E9, fail-closed)

| Item | Pergunta | Exigido para |
|---|---|---|
| E1 Existência | O artefato, regra ou comportamento citado existe? | finding |
| E2 Rastreabilidade | Há localização verificável (`arquivo:linha`) no snapshot? | finding |
| E3 Correspondência | O trecho citado sustenta a afirmação? | finding |
| E4 Aplicabilidade | A regra se aplica ao perfil, contexto e artefato? | finding |
| E5 Vigência | A regra é canônica e vigente? | finding |
| E6 Contraprova | Exceções e mitigadores pertinentes foram verificados? | finding |
| E7 Impacto | Há consequência concreta ou mecanismo causal demonstrável? | finding |
| E8 Necessidade | Há remediação necessária e proporcional? | recomendação |
| E9 Atualidade | A evidência corresponde ao snapshot auditado? | finding |

- Falha em E1–E7/E9 → `UNKNOWN` (plausível, sem prova) ou `DISMISSED` (refutado); nunca tarefa corretiva.
- Defeito confirmado sem remediação conhecida é reportado como `CONFIRMED` com `remediation: "investigação pendente"`.
- Falha de ferramenta não é evidência de defeito no artefato (→ `PARTIAL`/`BLOCKED`).

## 2. Classificação Epistemológica e Status da Auditoria

| Status do finding | Gera tarefa? | Observação |
|---|---|---|
| `CONFIRMED` | Sim, se E8 | Violação comprovada |
| `UNKNOWN` | Não | Explicar a limitação objetivamente |
| `DISMISSED` | Não | Não reaparece sem nova evidência |
| `OPPORTUNITY` | Só em plano evolutivo solicitado | Nunca contada como defeito |

`audit_status`: `FINDINGS_CONFIRMED` · `NO_FINDINGS` (escopo suficientemente inspecionado, sem findings confirmados) · `PARTIAL` (cobertura incompleta) · `INCONCLUSIVE` (evidência contraditória/insuficiente) · `BLOCKED` (infraestrutura ou acesso). Somente `FINDINGS_CONFIRMED` com E8 origina plano corretivo.

## 3. Contrato do Finding

Campos semânticos (representados em tabela ou YAML; overflow por referência `ctx_index` — R-068). Condicionais aceitam `N/A — <motivo>` ou `UNKNOWN`; nunca valores fictícios.

`finding_id`, `finding_type`, `status`, `severity`, `smell_id` (ou `N/A — fora da taxonomia`), `normative_reference`, `normative_source`, `affected_artifact`, `evidence_location`, `evidence_excerpt` (curto), `evidence_source_type` (`deterministic | normative | semantic | external`), `snapshot_ref`, `expected_behavior`, `observed_behavior`, `applicability_reason`, `counterevidence_checked`, `applicable_exceptions`, `observed_impact`, `potential_impact`, `root_cause`, `root_cause_status` (`proven | hypothesis | unknown`), `remediation`, `remediation_necessity` (`mandatory | optional | N/A`), `remediation_executor`, `validation_criteria`, `systemic_reuse`.

Cadeia obrigatória: **Evidência → Critério → Violação → Impacto → Remediação**. Evidência decorativa (verdadeira, mas sem relação causal/normativa) é inadmissível.

## 4. Hierarquia de Evidências

1. **Determinística**: teste reprodutível reprovado, sensor estrutural, diff real, schema, divergência de catálogo, comando efetivamente executado.
2. **Normativa direta**: cláusula vigente contraditória, frontmatter incompatível, seção obrigatória ausente.
3. **Semântica corroborada**: sobreposição real, conflito de instruções aplicáveis; corroboração proporcional ao risco.
4. **Externa**: documentação oficial com URL, versão/data e aplicabilidade; recomendação externa não é obrigação interna.
5. **Inadmissível isoladamente**: intuição, preferência, "prática de mercado" sem fonte, memória não validada, saída de outro agente sem confirmação, similaridade superficial. Quantidade de fontes não é independência probatória.

## 5. Contraprova (proporcional; limitar às fontes pertinentes)

Exceção normativa aplicável? · skill que já atende? · herança/template? · responsabilidade de outro agente? · sensor que já cobre? · ausência intencional pelo perfil? · decisão arquitetural (ADR)? · proteção equivalente em outra camada? · evidência desatualizada? · leitura fora de contexto? — Contraprova válida → `DISMISSED`; contradição material não resolvida → `UNKNOWN`.

## 6. Gate de Necessidade (N1–N8)

N1 resolve problema comprovado? · N2 há solução mais simples? · N3 reutiliza estrutura existente? · N4 benefício supera complexidade? · N5 risco de regressão? · N6 precisa ser agora? · N7 qual evidência provará o efeito? · N8 a alternativa de não alterar foi considerada? — Prioridade: remover contradição → reutilizar → consolidar → simplificar → corrigir causa raiz → estender contrato → criar artefato só se indispensável. Benefício não medido é hipótese; não inventar percentuais.

## 7. Severidade

`CRITICAL | HIGH | MEDIUM | LOW` (SKILL.md § 3). Severidade ≠ certeza ≠ prioridade ≠ obrigatoriedade. Nunca ajustar severidade para satisfazer quantidade, convergência ou aprovação.

## 8. Freshness e Estados de Validação

Snapshot = commit SHA + hash/diff dos arquivos pertinentes quando houver working tree sujo (+ `workflow_trace_id`, `session_id`, `active_plan_ref`). Estados de teste: `aprovado` · `reprovado` · `recibo anterior validado` · `não executado` · `indisponível` · `desatualizado` · `parcial` · `erro de infraestrutura`. Arquivo alterado entre coleta e confirmação invalida a evidência afetada.

## 9. Convergência

Identidade lógica (fingerprint) = critério + artefato/componente + natureza da violação; o snapshot identifica a ocorrência. Reabrir somente com regressão comprovada, nova evidência material, mudança normativa ou de contexto. Decisões históricas não são verdade absoluta. Respeitar os tetos de revisão vigentes (R-065).

## 10. Vieses Controlados

Confirmação (buscar contraprova) · Negatividade (auditoria não implica defeito) · Recência (novo ≠ melhor) · Autoridade (afirmação de agente/modelo exige confirmação) · Complexidade (complexo ≠ maduro) · Ancoragem (relatório anterior não é conclusão) · Ação (não intervir só para agir) · Rubber-stamping (`NO_FINDINGS` demonstra o que foi validado). Sem quotas mínimas de findings.

## 11. Níveis de Enforcement (declarar sempre)

| Nível | Mecanismo atual |
|---|---|
| Determinístico | Frontmatter sem tools de edição; validação de ferramentas, escopo e contratos por perfil; testes de `tests/governance_audit/` |
| Restrição técnica | Ferramentas expostas pelo host; o sandbox de `ctx_execute` não é tecnicamente read-only |
| Guardrail instrucional | Corpo do agent e esta referência |
| Validação comportamental | `.github/agents/evals/auditor-evidence-cases.yaml` (protocolo manual na IDE) |
| Limitação residual | Escrita via `ctx_execute` só é impedida por instrução; validador mecânico não comprova aplicabilidade semântica |
