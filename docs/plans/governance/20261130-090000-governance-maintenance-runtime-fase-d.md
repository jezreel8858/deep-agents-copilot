---
status: APPROVED
approved: true
approved_by: usuário
approved_at: "2026-11-30"
author: Codex
author_ref: Codex
plan_type: governance
created_at: "2026-11-30"
session_id: sess-evolucao-estabilizacao-20261130
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_trace_id: wf-evolucao-estabilizacao-20261130
parent_plan_ref: docs/plans/governance/20261130-050000-governance-maintenance-evolucao-estabilizacao.md
related-planning-doc: docs/plans/implementation/20261130-080000-governance-maintenance-orquestracao-fase-c.md
reviewer: null
reviewed_directly_by: Codex
review_mode: direct_review_approved_by_user
review_rounds: 1
review_verdict: PASS_WITH_NITS
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 1
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: Codex
intencao_plano: hibrido
allowed_files:
  - docs/plans/governance/20261130-090000-governance-maintenance-runtime-fase-d.md
  - docs/plans/implementation/20261130-090000-governance-maintenance-runtime-fase-d.md
---

# Fase D — SDK, contrato de runtime e ciclo de vida de sessões

Este Gate 1 delimita as melhorias 08, 09 e 13 do [plano de evolução](20261130-050000-governance-maintenance-evolucao-estabilizacao.md). O [recibo da Fase C](../implementation/20261130-080000-governance-maintenance-orquestracao-fase-c.md) estabelece os controles observados e os pontos de integração a investigar. A aprovação do Gate 1 autoriza a preparação do plano técnico. O Gate 2 delimitará o patch de implementação.

## Diagnóstico e ponto de partida

- **Origem Upstream.** `sdk_session.py` concentra cerca de 2.500 linhas e reúne as entradas `stream_chat` e `stream_chat_ag_ui`. O runner expõe o protocolo `CopilotSDKClient`, e o gateway possui módulos próprios para checkpoints, persistência SQLite, gravação de turnos e telemetria.
- **Análise de Escape.** Cobertura isolada de um helper pode passar mesmo quando o adaptador real deixa de registrá-lo. No runner, o callback de `criar_delegar_tool` é validado em testes de contrato e a criação da sessão SDK usa o bridge de permissões. Ainda falta caracterizar o caminho entre a ferramenta declarada e o callback efetivamente registrado. A validação de plano físico e recibo pelo hook do host tem alcance diferente dos checkpoints e da autorização de escrita do gateway.
- **Neutralização na Fonte.** Caracterizar os dois caminhos de streaming e o protocolo do runner pelas entradas atuais. Reusar os componentes de sessão, checkpoints, permissão e telemetria. Extrair somente responsabilidades cuja equivalência esteja demonstrada, mantendo as diferenças dos protocolos de saída.

## Entregas propostas

| Melhoria | Evidência a exigir no Gate 2 |
| --- | --- |
| 08 · Simplificação do SDK | Identificar duplicação em autenticação, inicialização, ciclo de vida, permissões, mapeamento de eventos, heartbeat, timeout e cleanup. Caracterizar SSE OpenAI-compatible e AG-UI, incluindo HITL, elicitação, aprovação de edição e cancelamento. Consolidar trechos equivalentes e preservar os eventos esperados pela interface. |
| 09 · Contrato de runtime | Derivar o contrato mínimo dos adaptadores existentes para resolução de agentes e modelos, contexto, tools, despacho, handoff, eventos, aprovação, recibos e encerramento. Medir capacidades do SDK headless, IDE e Codex quando aplicável, com fallback explícito e seguro. Verificar o registro do validador de handoff no caminho do SDK e o alcance de cada guarda, sem ampliar permissões. |
| 13 · Ciclo de vida | Testar reinício, retomada, mudança de intenção, de agente ou de projeto, conclusão, checkpoint e expiração, timeout, cancelamento, interrupção, duplicatas, concorrência, eventos fora de ordem e estado persistido incompatível. Validar idempotência, transações, TTL, invalidação de permissões, migrações, cleanup e recuperação com SQLite. |

## Conversão em plano técnico e verificação

1. Inventariar contratos por entrada e localizar a propriedade de sessão, estado pendente e callbacks. Mapear as diferenças de protocolo e capacidade do host usando os consumidores que já existem.
2. Fixar testes de caracterização para sequências de eventos, duas respostas ao mesmo checkpoint, cancelamento e isolamento de sessões/projetos. Distinguir o que foi exercitado com SDK simulado de qualquer ensaio com host real.
3. Propor um lote de extrações pequenas e reversíveis, com arquivos exatos, critérios por interface e preservação das permissões existentes. Incluir provas de recuperação de dados anteriores e do caminho válido e inválido de handoff. Registrar cortes explícitos de escopo conforme as capacidades verificadas do host.
4. Validar as suítes do gateway, runner e governança e os contratos de streaming usados pela UI. Como rollback, reverter somente o patch de cada lote e verificar o acesso às sessões persistidas.

## Parecer do Revisor Cético Pré-HITL (R-064)

Revisão direta do Codex conforme instrução do usuário. A independência é a ressalva registrada. O recorte identifica passos mensuráveis, preserva os contratos públicos e exige uma lista de arquivos concreta e evidência de equivalência no Gate 2.

## Aprovação humana (R-064)

Gate 1 da Fase D aprovado pelo usuário em 2026-11-30. O [plano técnico da Fase D](../implementation/20261130-090000-governance-maintenance-runtime-fase-d.md) registra a implementação aprovada no Gate 2 e as evidências da fase.
