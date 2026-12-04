# Planos de Implementação Técnica (`docs/plans/implementation/` — R-064)

Diretório canônico para persistência versionada dos **Planos de Implementação Técnica Detalhada** (`plan_type: "implementation"`) gerados no Gate 2 (R-064) imediatamente antes de qualquer mutação de código, respeitando o teto de concisão **R-066** (≤ 300 linhas).

---

## 1. Convenção de Nomenclatura

```text
docs/plans/implementation/<AAAAMMDD-HHMMSS>-<workflow>-<identificador-curto>.md
```

- `<AAAAMMDD-HHMMSS>`: Timestamp de elaboração no formato ISO compacto `AAAAMMDD-HHMMSS` (ex.: `20261113-120000`, regex `^\d{8}-\d{6}-[a-z0-9]+(-[a-z0-9]+)*\.md$`; proibidos prefixos `PLAN-`, `REQ-` ou nomes sem timestamp).
- `<workflow>`: Identificador do workflow canônico em minúsculas sem prefixo `workflow-` (ex.: `feature-development`, `bug-fix`, `code-refactoring`, `governance-maintenance`, `dependency-vulnerability-remediation`, `framework-migration`).
- `<identificador-curto>`: Slug kebab-case correspondente ao Plano de Planejamento aprovado em `docs/plans/<tipo>/`.

---

## 2. Propósito, autoria e materialização

O Gate 2 detalha os arquivos e operações autorizados pelo plano de planejamento. A [matriz R-064](../../../.github/agents/workflows/invariantes-e-protocolos.md#102-matriz-de-responsabilidade-de-autoria-por-workflow) define o autor pelo workflow. A arquitetura Capability-First usa o `arch-advisor` e seus modos ou o especialista analítico previsto pelo fluxo. Skills e contexto técnico especializam a autoria conforme o projeto.

Durante o planejamento, o autor atua em leitura. O orquestrador registra a materialização em `DRAFT` e encaminha a revisão pré-HITL e a aprovação humana conforme o [protocolo R-064](../../../.github/agents/workflows/invariantes-e-protocolos.md#107-quality-gate-universal-de-revisão-cética-pré-hitl-plan-critic--adr-0014).

## 3. Frontmatter YAML Obrigatório (`plan_type: "implementation"`)

```yaml
---
status: DRAFT | APPROVED | IN_PROGRESS | REVIEW_PENDING | COMPLETED | REJECTED
approved: false | true
author: "@<autor-canônico>"
plan_type: "implementation"
created_at: "AAAA-MM-DD"
date: "AAAA-MM-DD"
workflow: "<WORKFLOW-CANONICO-R050>"
related-planning-doc: "docs/plans/<tipo>/<AAAAMMDD-HHMMSS>-<workflow>-<slug>.md"
plan_ref: "docs/plans/implementation/<AAAAMMDD-HHMMSS>-<workflow>-<slug>.md"
reversibility: "T1" | "T2" | "T3"
progress: 0
allowed_files:
  - "<caminho-ou-glob-permitido>"
---
```

---

O [contrato R-064 v2](../../../.github/skills/plan-conformance-patterns/references/plan-frontmatter-r064.md) define linhagem, `workflow_trace_id`, `session_id`, campos de revisão, contadores e preflight. Após executar as tarefas, registrar `REVIEW_PENDING`. A promoção a `COMPLETED` requer o parecer de conformidade aplicável, incluindo `post_exec_review_verdict`, `post_exec_reviewer` e `post_exec_reviewed_at`.

## 4. Template de Plano de Implementação Técnica (Seções Obrigatórias)

1. **Frontmatter YAML de Implementação Canônico**: Incluindo obrigatoriamente `status`, `approved`, `author`, `plan_type: "implementation"`, `created_at`, `workflow`, `related-planning-doc` (apontando para o plano aprovado em `docs/plans/<tipo>/`), `allowed_files`, `reversibility` (`T1|T2|T3`) e `progress`.
2. **Vínculo com o Plano de Planejamento (`related-planning-doc`)**: Referência explícita ao documento aprovado no Gate 1 sob `docs/plans/<tipo>/`.
3. **Decisões de Design & Padrões Aplicados**: Princípios arquiteturais (SOLID, Clean Architecture, DDD, padrões GoF/stack), contratos de interface e invariantes adotadas na solução técnica.
4. **Escopo de Arquivos (`allowed_files`) e Sequência de Execução em Lote (Plan-Then-Batch, R-059)**: Lista exata dos arquivos a serem criados, alterados ou removidos e ordem cronológica de aplicação.
5. **Checklist GFM Unificado de Tarefas**:
   - Formato obrigatório: `- [ ] <descrição> {paralelizavel: bool, responsavel: "<agent>"}` com indicador agregado `Progresso: N/M tarefas concluídas`.
6. **Abordagem Técnica de Baixo Nível e Estratégia TDD**: Contratos de métodos/componentes, diffs conceituais planejados e casos de teste (unitários/integração/E2E) que validarão a implementação.
7. **Riscos de Regressão, Blast Radius e Estratégia de Rollback**: Plano de contingência por etapa (R-031 / R-050.2), coerente com o tier de reversibilidade declarado (`T1`/`T2`/`T3`).

---

## 5. 🔒 Checklist Defensivo Pré-Code-Review

Todo documento de implementação técnica em `docs/plans/implementation/` DEVE incorporar ao final o checklist defensivo com os seguintes itens obrigatórios:
- [ ] **Sanitização & Validação de Borda**: Validação estrita de tipos, tamanhos e formatos em todos os pontos de entrada e parâmetros externos.
- [ ] **Zero Hardcoded Secrets**: Ausência absoluta de credenciais, tokens de API, senhas ou certificados codificados no código ou fixtures.
- [ ] **Logging & Dados Sensíveis**: Mascaramento ou omissão de PII, senhas, tokens e dados sensíveis em logs de depuração e traces.
- [ ] **Controle de Acesso & Autorização**: Validação de escopos, papéis e permissões no nível de serviço/controlador para evitar broken object level authorization (BOLA/IDOR).
- [ ] **Tratamento Seguro de Falhas**: Exceções tratadas sem expor stacktraces ou dados internos ao usuário final, mantendo estado consistente.
- [ ] **Cobertura de Testes Defensivos**: Testes cobrindo fluxos de erro, inputs maliciosos/inválidos e limites de contorno.
