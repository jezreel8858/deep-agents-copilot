---
title: Governança documental — Onda 1, Lote 2
status: COMPLETED
approved: true
post_exec_review_verdict: PASS_WITH_WARNINGS
post_exec_reviewer: '@code-review'
post_exec_reviewed_at: '2026-12-04'
author: '@codex'
plan_type: implementation
tier: full
created_at: '2026-12-04'
date: '2026-12-04'
workflow: WORKFLOW-GOVERNANCE-MAINTENANCE
workflow_id: WORKFLOW-GOVERNANCE-MAINTENANCE
plan_ref: docs/plans/implementation/20261204-045742-governance-maintenance-documentation-governance-onda-1-lote-2.md
parent_plan_ref: docs/plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md
related-planning-doc: docs/plans/governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md
session_id: sess-01a23ff7-e0f7-7a71-8748-512e001d8a13
workflow_trace_id: wf-20261204-043801-documentation-governance
baseline_commit: 91173ec8710d6f92188db483c4252424b349b59b
review_verdict: PASS_WITH_NITS
review_tier1: PASS
review_rounds: 2
reviewer: '@plan-critic'
critic_rubric_gaps: []
critic_findings_summary:
  rounds: 2
  blockers: 0
  majors: 0
  minors: 0
  nits: 1
  last_verdict: PASS_WITH_NITS
  author_ref: '@codex'
reversibility: T1
progress: 100
rollback_plan: Inverter apenas as alterações aprovadas nas seções 5 e 6.1 do guia.
allowed_files:
  - docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md
---

# Governança documental — Onda 1, Lote 2: guia de arquitetura

## 1. Vínculo e autorização

Este lote executa parte de T-00 e T-01 do [plano macro aprovado](../governance/20261204-043801-governance-maintenance-documentation-governance-repository-hygiene.md). O [Lote 1](20261204-044910-governance-maintenance-documentation-governance-onda-1-lote-1.md) está concluído. Este plano está em `DRAFT` e será submetido ao Gate 2 antes de qualquer escrita no guia.

## 2. Baseline e findings

Alvo em checkout limpo no Git durante o discovery, SHA-256 `c5013cbd20c07cb06ee18b9a562622801c8b383243c23ea3bfc591416f569088`. As fontes de arquitetura são as definições de agentes, catálogo, grafo, workflows e configurações de contexto técnico observados no worktree. Registrar no relatório do lote as revisões ou hashes das fontes consultadas e indicar quando a evidência depender de alterações preexistentes ainda fora do HEAD.

| Finding | Evidência atual | Resultado esperado |
|---|---|---|
| DG-003 | [Guia §5 e §5.1](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L107) apresenta oito roteadores de domínio no diagrama e agentes por stack na tabela como componentes vigentes. Os roteadores citados carecem de definição física. | Representar as capacidades de arquitetura, desenvolvimento e testes do catálogo e mostrar onde o contexto técnico, os adapters e as skills especializam o fluxo. Manter os papéis transversais e distinções de perfis sustentados pelas fontes. |
| DG-004 | [Guia §6.1](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L180) contém referências vigentes a executores por stack, incluindo `@angular-developer`, e ao roteador de origem. | Conferir as descrições dos workflows citados diretamente nas definições canônicas e reconciliar toda a seção, incluindo a diferença entre dez workflows no título e oito entradas na lista, e editar somente divergências comprovadas. Registrar falsos positivos com sua evidência. |

## 3. Design e limites

Usar as fontes canônicas para descrever o roteamento e as capacidades vigentes. Usar o Mermaid e a tabela existentes como superfícies de documentação. Vincular o texto ao catálogo e às instruções correspondentes, com exemplos limitados ao que as fontes sustentam. Menções históricas claramente contextualizadas permanecem elegíveis.

O único alvo de escrita é `docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md`, coberto por `docs/architecture/**` no plano macro. Catálogo, grafo, workflows, definições dos agentes, adapters, skills e configurações de contexto são dependências somente leitura. A edição não altera runtime, rotas, CI, validadores, arquitetura por host ou suas declarações de suporte. Qualquer extensão de alvo reabre o Gate 2. DG-002 permanece para T-03.

### 3.1. Invariantes Capability-First (F03)

O diagrama e a tabela devem mostrar `agent-root` executando o pipeline em delegação plana e `agent-router` fazendo a triagem e resolvendo o pipeline a partir do grafo e dos workflows canônicos. Representar `arch-advisor` como planejamento, `developer` como implementação e `test-engineer` como testes, com perfis read-only ou mutantes conforme agente e modo. Explicitar capacidades transversais, quality gates, checkpoints humanos e handoffs autorizados conforme as fontes.

Representar o contexto técnico, adapters e skills existentes como dados e mecanismos consumidos pelas capacidades, sem nó de agente ou roteador intermediário. Rotular relações como seleção, dependência, consumo de contexto ou execução. Para cada aresta relevante, registrar origem, destino, tipo e evidência `arquivo:linha` do grafo, workflow, catálogo, agente ou configuração vigente. Conferir a mesma responsabilidade e relação na tabela e no texto. Delegações hierárquicas sem evidência reprovam o lote.

## 4. Lote e checklist

Progresso: 2/2 tarefas concluídas.

- [x] IMP-02 — Corrigir o diagrama e o catálogo de papéis da visão de blocos {paralelizavel: false, responsavel: "@codex"}
  - `finding_id`: DG-003.
  - `target_files` e `allowed_files`: `docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md`.
  - Dependências: Gate 2 e confronto de catálogo, grafo, agentes e contexto técnico com o hash do alvo confirmado.
  - `verification_command`: executar os estágios `scope` e `entities` da §4.2 e a checagem Mermaid da §4.1 nos checkpoints IMP-02a a IMP-02c.
  - DoD e evidência: cumprir L2-CA-01, L2-CA-02 e os controles de escopo de L2-CA-04, com matriz de arestas e evidências das fontes.
  - Rollback: inverter apenas o patch de §5–5.1 após conferir edições concorrentes.

- [x] IMP-03 — Corrigir descrições de execução com referências comprovadamente obsoletas {paralelizavel: false, responsavel: "@codex"}
  - `finding_id`: DG-004.
  - `target_files` e `allowed_files`: `docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md`.
  - Dependências: IMP-02 e leitura das definições canônicas dos workflows candidatos.
  - `verification_command`: executar `workflows` antes e depois da escrita, rodar `scope`, `entities` e `workflows` no resultado e executar `git diff --check` e `python -m tools.governance_sync --check`, conforme §4.2.
  - DoD e evidência: cumprir L2-CA-01, L2-CA-03 e L2-CA-04 para todo o §6.1, com matriz e prova da divergência inicial e do resultado.
  - Rollback: inverter apenas o patch de §6.1 após conferir edições concorrentes.

### 4.1. Validação de entidades, arquitetura e workflows (F01–F05)

Executar a coleta no baseline e no resultado com os mesmos comandos na raiz do checkout. Usar Python, PyYAML e `rg` já disponíveis. Fazer comparações em memória ou em saídas temporárias, sem deixar validador no repositório.

| Verificação | Comandos e evidência exigida |
|---|---|
| Inventário de entidades | `rg --files .github/agents -g "*.agent.md"` localiza arquivos; o script da §4.2 valida os limites. Com `python -c "import yaml, json; from pathlib import Path; print(list(yaml.safe_load(Path('.github/agents/catalog.yaml').read_text(encoding='utf-8-sig'))['agents'])); print(list(yaml.safe_load(Path('.github/agents/routing-graph.yaml').read_text(encoding='utf-8-sig')))); print(len(json.loads(Path('.github/skills/.index.json').read_text(encoding='utf-8-sig'))['skills']))"`, conferir a leitura das fontes estruturadas. Usar `yaml.safe_load` e `json.loads` para extrair IDs, modos por agente e IDs de skills, conferindo as definições físicas, os modos declarados, o grafo e os workflows. |
| Classificação e referências | Nos três trechos autorizados, levantar menções em prosa, tabela e Mermaid a agentes, papéis, modos e skills por seus formatos, incluindo nomes simples de especialistas antigos, variantes `<stack>-developer`, `<stack>-test-engineer` e `<stack>-arch-advisor`, domain routers, especialistas antigos de banco de dados e papéis sem definição. Comparar os candidatos ao inventário vigente e registrar referência, classe (normativa, histórica, conceitual ou placeholder legítimo), fonte e decisão. O resultado esperado é zero referência normativa sem correspondência ou justificativa canônica. Para toda busca com `rg`, código 0 significa correspondência, 1 significa ausência de correspondência e 2 ou outro código de erro exige diagnóstico. |
| Paridade de §6.1 | `rg -n "WORKFLOW-" .github/agents/routing-graph.yaml .github/agents/workflows.md .github/agents/workflows` localiza as fontes. Usar as entradas estruturadas do grafo, o índice e as definições para reconciliar o conjunto e o total de workflows, distinguindo canônicos de auxiliares. Produzir matriz por ID com agentes e modos, ordem de etapas, handoffs, gates, aprovações, preflight, revisão pré-HITL, conformidade pós-execução e diferenças comprovadas por host. Conferir especialmente BUG-FIX, REFACTORING, FEATURE-DEVELOPMENT, GOVERNANCE-MAINTENANCE e FRAMEWORK-MIGRATION e aplicar a mesma conferência aos demais. Registrar a divergência inicial entre título de dez e oito entradas; não fixar o total antes da reconciliação. No guia, preferir descrições concisas com links canônicos, preservando distinções por host sustentadas. |
| Mermaid e coerência | `mmdc --version` quando o CLI já estiver disponível; nesse caso, extrair o bloco de §5 e executar `mmdc -i <entrada-temporaria.mmd> -o <saida-temporaria.svg>`. Usar outro parser ou renderer Mermaid já disponível no checkout se aplicável. Se nenhum estiver disponível, registrar a limitação e executar a checagem estrutural: fences balanceadas, IDs de nós e subgrafos válidos e únicos, arestas com origem e destino declarados e comparação das entidades e relações com catálogo, tabela, texto e matriz de evidências. Qualquer delegação sem fonte é divergência, ainda que o grafo renderize. |
| Links e escopo binário | `git diff --check -- docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md` e `git diff --unified=0 -- docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md`. Com `pathlib`, validar links relativos a partir do diretório de cada documento, incluindo âncoras relevantes. Com `Path.read_bytes()` e `hashlib.sha256()`, registrar baseline e resultado, verificar encoding e BOM, estilo de EOL e newline final, e comparar byte a byte todos os intervalos fora de §5, §5.1 e §6.1. Capturar `git status --porcelain=v1` e o estado dos diffs antes e depois para separar alterações preexistentes de escritas do lote. |
| Regressão e aceite | `python -m tools.governance_sync --check` é a checagem complementar de regressão no escopo atual. Demonstrar falha no baseline e sucesso no resultado para os checks pertinentes de entidades e paridade da seção 6.1. Registrar resultados dos controles de escopo e renderização separados, com comandos, saídas e limitações. |

### 4.2. Comandos não interativos e checkpoints da revisão

Salvar o bloco abaixo como `verify-lote-2.py` em diretório temporário e executar na raiz do checkout. Antes de editar, copiar os bytes do guia para `baseline.md` e guardar a saída de `git status --porcelain=v1`. Registrar os candidatos de §5, §5.1 e §6.1 em `referencias.json`, um array de objetos com `kind` (`agent`, `mode`, `skill` ou `role`), `id`, `class` (`normativa`, `histórica`, `conceitual` ou `placeholder`) e `source` (`arquivo:linha` verificável). Usar `agente:modo` para modos. A matriz humana registra também a cobertura de cada linha, os candidatos sem arroba, a classificação de placeholders e as relações e etapas discutidas na seção 4.1.

Documentar um item por workflow em §6.1, com o ID no rótulo do link canônico. O auxiliar deve ser identificado como tal se for documentado em §6.1. Discordâncias entre a matriz humana e a análise automatizada exigem revisão da evidência antes do aceite.

```python
import argparse
import hashlib
import json
import re
from pathlib import Path

import yaml

parser = argparse.ArgumentParser()
parser.add_argument("stage", choices=("scope", "entities", "workflows"))
parser.add_argument("baseline", type=Path)
parser.add_argument("guide", type=Path)
parser.add_argument("references", type=Path, nargs="?")
args = parser.parse_args()

def require(condition, message):
    if not condition:
        raise SystemExit(message)

def sections(data):
    markers = [
        rb"(?m)^## 5\. ",
        rb"(?m)^## 6\. ",
        rb"(?m)^### 6\.1 ",
        rb"(?m)^### 6\.2 ",
    ]
    offsets = []
    for marker in markers:
        matches = list(re.finditer(marker, data))
        require(len(matches) == 1, f"Limite ausente ou duplicado: {marker!r}")
        offsets.append(matches[0].start())
    require(offsets == sorted(set(offsets)), "Ordem dos limites inválida")
    a, b, c, d = offsets
    return (data[:a], data[b:c], data[d:]), data[a:b], data[c:d]

def format_of(data):
    data.decode("utf-8-sig", errors="strict")
    return (data.startswith(b"\xef\xbb\xbf"),
            set(re.findall(rb"\r\n|(?<!\r)\n|\r(?!\n)", data)),
            data.endswith((b"\r\n", b"\n", b"\r")))

def load_yaml(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8-sig"))

before, after = args.baseline.read_bytes(), args.guide.read_bytes()
previous_outside, _, _ = sections(before)
outside, architecture, workflows = sections(after)
require(previous_outside == outside, "Bytes fora do escopo foram alterados")
require(format_of(before) == format_of(after), "Encoding, EOL ou newline final mudou")
print("baseline", hashlib.sha256(before).hexdigest())
print("resultado", hashlib.sha256(after).hexdigest())

if args.stage == "entities":
    catalog = load_yaml(".github/agents/catalog.yaml")["agents"]
    files = {p.name.removesuffix(".agent.md")
             for p in Path(".github/agents").rglob("*.agent.md")}
    skills = json.loads(Path(".github/skills/.index.json").read_text(
        encoding="utf-8-sig"))["skills"]
    skill_ids = {item["name"] for item in skills}
    require(args.references is not None, "Informe a matriz JSON de referências")
    rows = json.loads(args.references.read_text(encoding="utf-8"))
    observed = set(re.findall(r"(?<![\w@])@([a-z][a-z0-9-]*)",
                              (architecture + workflows).decode("utf-8")))
    covered = {row["id"] for row in rows if row["kind"] == "agent"}
    require(observed <= covered, f"Agentes sem classificação: {sorted(observed - covered)}")
    for row in rows:
        kind, entity, cls = row["kind"], row["id"], row["class"]
        require(cls in {"normativa", "histórica", "conceitual", "placeholder"},
                f"Classe inválida: {entity}")
        source, sep, number = row["source"].rpartition(":")
        source_path = Path(source).resolve()
        require(sep and number.isdigit() and source_path.is_relative_to(Path.cwd())
                and source_path.is_file(), f"Fonte inválida: {entity}")
        require(1 <= int(number) <= len(source_path.read_bytes().splitlines()),
                f"Linha de evidência inválida: {entity}")
        if cls != "normativa":
            continue
        agent, colon, mode = entity.partition(":")
        resolved = {
            "agent": entity in catalog and entity in files,
            "role": entity in catalog and entity in files,
            "mode": bool(colon) and agent in files
                    and mode in (catalog.get(agent, {}).get("modes") or {}),
            "skill": entity in skill_ids,
        }
        require(resolved.get(kind, False), f"Referência normativa sem definição: {kind} {entity}")

if args.stage == "workflows":
    graph = load_yaml(".github/agents/routing-graph.yaml")
    expected = {item["id"] for item in graph["workflows"]}
    auxiliary = {item["id"] for item in graph.get("workflows_auxiliares", [])}
    text = workflows.decode("utf-8")
    listed = re.findall(r"\[?`?(WORKFLOW-[A-Z-]+)`?\]?\(", text)
    require(len(listed) == len(set(listed)), "Workflow documentado mais de uma vez")
    require(expected <= set(listed) <= expected | auxiliary,
            f"Workflows faltantes: {sorted(expected - set(listed))}; "
            f"extras: {sorted(set(listed) - expected - auxiliary)}")
    for wf in set(listed) & auxiliary:
        require(any(wf in line and "auxiliar" in line.lower()
                    for line in text.splitlines()), f"Auxiliar sem identificação: {wf}")
    heading = re.sub(r"^### 6\.1\s+", "", text.splitlines()[0])
    for value in re.findall(r"(?i)\b(\d+)\s+workflows?\b", heading):
        require(int(value) == len(expected), f"Total canônico incorreto no título: {value}")

print(f"PASS {args.stage}")
```

Executar em PowerShell na raiz do checkout. Cada comando Python retorna código diferente de zero quando a condição testada falha. Os arquivos `baseline.md`, `referencias-baseline.json`, `referencias-final.json` e o script ficam no mesmo diretório temporário.

```powershell
$checkDir = Join-Path ([System.IO.Path]::GetTempPath()) 'gov-docs-lote-2'
$guide = 'docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md'
$verify = Join-Path $checkDir 'verify-lote-2.py'
$baseline = Join-Path $checkDir 'baseline.md'
# Antes da edição, registrar as reprovações de entidades/paridade com a matriz inicial.
python $verify entities $baseline $baseline (Join-Path $checkDir 'referencias-baseline.json')
python $verify workflows $baseline $baseline
# Depois da edição, exigir saída zero em cada linha.
python $verify scope $baseline $guide
python $verify entities $baseline $guide (Join-Path $checkDir 'referencias-final.json')
python $verify workflows $baseline $guide
git diff --check -- $guide
python -m tools.governance_sync --check
```

- IMP-02a — Capturar baseline e classificar referências. Confirmar que o verificador de entidades acusa os nomes obsoletos registrados no baseline.
- IMP-02b — Atualizar apenas o diagrama e conferir cada relação com a matriz de fontes, o Mermaid e o verificador de escopo.
- IMP-02c — Atualizar apenas a tabela e a prosa de §5/§5.1, conferir coerência com o diagrama e rodar o verificador de entidades. Se a reprovação restante pertencer a §6.1, registrá-la para IMP-03.
- IMP-03a — Montar a matriz de §6.1 e reproduzir a falha do verificador de workflows antes da escrita nessa seção.
- IMP-03b — Alterar exclusivamente §6.1, repetir os três veredictos locais e conferir o diff e a regressão. O resultado final exige sucesso em escopo, entidades e workflows.

## 5. Dependências de ativação e critérios

Corrigir os findings a partir de fontes canônicas e checagens locais, com independência em relação aos futuros validadores. Os lotes de validação registrarão o baseline de findings preexistentes em modo de relatório, bloquearão novas violações ou agravamentos e retirarão a tolerância transitória antes de exigir zero findings determinísticos bloqueantes no fechamento.

O lote fornece evidência parcial para CA-01, CA-02, CA-06, CA-09 e CA-16. Não cobre a homologação dos hosts nem o inventário integral. A validação posterior precisa distinguir o alcance do Governance Sync atual das checagens locais do guia.

### 5.1. Registro de pendências fora do escopo (F06)

| ID | Evidência e seção do guia | Fonte para confirmação ou correção | Lote esperado |
|---|---|---|---|
| DG-005 | §1 e §3, linhas 22 e 62: contagens de agentes mantidas em texto e Mermaid. | Catálogo e arquivos `.agent.md`. | T-02, geração e validação de inventários. |
| DG-006 | §3, linha 63: total e distribuição de skills mantidos manualmente. | Índice de skills e arquivos físicos. | T-02, geração e validação de inventários. |
| DG-007 | §3, linhas 57–79: topologia antiga no diagrama de contexto. | Definições de Agent Root, Agent Router, grafo, workflows e contexto técnico. | Lote posterior de T-01 ou T-05 para contexto e fronteiras. |
| DG-008 | §3 e §4, linhas 61 e 95: quantidade de workflows repetida manualmente fora do trecho de §6.1. | Grafo, índice canônico e definições de workflows. | T-02, derivação do inventário. |
| DG-009 | §1, linha 29: alegação de 100% de previsibilidade. | Evidências de implementação, testes e limitações por host. | T-05, matriz de enforcement e capacidades por host. |
| DG-010 | Frontmatter, linhas 1–8: versão, data e status atuais exigem avaliação da vigência. | Contrato de ciclo de vida, responsável e evidência de supersessão quando aplicável. | T-03, classificação e vigência documental. |

Acrescentar divergências externas comprovadas ao mesmo registro, com fonte, seção e destino. O aceite deste lote cobre os três trechos aprovados do guia.

### 5.2. Critérios de aceite e etapas formais

| Critério do lote | Evidência de saída | Cobertura macro |
|---|---|---|
| L2-CA-01 | Links do plano e do patch relativos e válidos; matriz de referências resolvidas ou classificadas, sem uso normativo obsoleto. | CA-01, CA-02 |
| L2-CA-02 | Diagrama, tabela e prosa coerentes com fontes por relação; resultado do parser ou checagem estrutural com limitação explícita. | CA-01, CA-02 |
| L2-CA-03 | Matriz completa de §6.1, conjunto e quantidade reconciliados, etapas e controles conferidos e diferenças por host evidenciadas. | CA-01, CA-02, CA-06 |
| L2-CA-04 | Hashes, comparação binária fora do escopo, diff, encoding/EOL, saída do Governance Sync e prova antes/depois dos checks pertinentes. | CA-09, CA-16 |
| L2-CA-05 | Pendências externas registradas e evidências reais de preflight, revisão pré-HITL, Gate 2 e conformidade pós-execução. | CA-16 |

1. Confirmado no discovery de 2026-12-04: plano pai `APPROVED` com `approved: true`; Lote 1 `COMPLETED`, com parecer pós-execução `PASS`. Reconfirmar os estados antes da escrita.
2. Executar `python -m tools.plan_lineage_query.preflight <plan_ref> --expect-rounds 0` na versão `DRAFT` e revalidar com a contagem observada quando houver parecer. Registrar retorno, SHA-256 e rodada. Submeter essa versão à revisão pré-HITL exigida e registrar seu parecer efetivo.
3. Solicitar aprovação explícita do Gate 2 após a etapa pré-HITL. Preservar o estado `DRAFT` até a aprovação registrada. Nenhum recibo, parecer ou aprovação pode ser presumido ou simulado.
4. Após a execução autorizada, registrar `REVIEW_PENDING` e encaminhar para a revisão de conformidade read-only N1/N2/N3. Registrar o parecer real antes de promover a `COMPLETED`. O aceite do lote não encerra o saneamento integral do guia.

## Parecer Pré-HITL

Rodada 1 de 3, `NEEDS_REVISION`, Tier 1 `PASS`, revisor `@plan-critic`. Snapshot revisado: `01c13929a87c964fb2a9183e40b7c93e900c7a0271cbceca1545844746092ba9`. O parecer apontou um bloqueio nas rubricas T2-MICRO-TASKS e T2-TEST: os comandos anteriores coletavam insumos, mas não decidiam referências, paridade e escopo binário. Os checkpoints e o verificador em §4.2 foram preparados para a rodada seguinte. A rodada 2 reavaliou o bloqueio.

Rodada 2 de 3, `PASS_WITH_NITS`, Tier 1 `PASS`, revisor `@plan-critic`. Snapshot revisado: `ea7bdc4f1241b6bf19c95eec41fc9953636d32521ade5c69d293db04aea2b64c`. O revisor confirmou os veredictos não interativos de escopo, entidades e workflows e os checkpoints de IMP-02 e IMP-03. Zero achados bloqueantes, altos ou médios. A observação editorial sobre a duplicação do título §4.2 foi tratada ao registrar o parecer.

## Gate 2 — Aprovado

Aprovação explícita do solicitante em 2026-12-04, depois do parecer pré-HITL e para os lotes já materializados. Este plano aplica a autorização apenas ao próprio alvo e às seções 5, 5.1 e 6.1.

## Parecer de Conformidade Pós-Execução (R-064)

O solicitante declarou ter revisado e aprovado o lote no chat em 2026-12-04. Preserva-se esse registro humano. O parecer de conformidade R-064 pós-execução segue pendente, pois não houve parecer de revisor canônico nem registro dos campos pós-execução.

- Baseline SHA-256 `c5013cbd20c07cb06ee18b9a562622801c8b383243c23ea3bfc591416f569088`; resultado SHA-256 `1f799229107869d7fa353ea09cd217f07f2816b343cfbeee7be9ffdbd4c2a68f`.
- `verify-lote-2.py`: entidades e workflows falharam no baseline, respectivamente por referência normativa inválida e falta de paridade com o grafo. Escopo, entidades e workflows passaram para o candidato, reproduzido byte a byte no alvo.
- O Mermaid passou na checagem estrutural do Governance Sync. Conferidas 11 arestas com destinos declarados e 27 referências de link relativas. A ferramenta de renderização Mermaid não estava disponível.
- Seção 6.1 reconciliada com nove workflows canônicos e o auxiliar identificado. Agentes e especialização permanecem vinculados ao catálogo, às definições e ao contexto técnico canônicos.
- `git diff --check -- docs/architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md` e `python -m tools.governance_sync --check` passaram após a escrita.
- A revisão de conformidade N1/N2/N3 ainda não foi emitida. Os findings DG-005 e seguintes mantêm o tratamento previsto, sem aceite integral do guia.

### Revisão independente em 2026-12-04

`PENDENTE` para o SHA `70d56d43316a3f24c74b4d7967615f92a109d772`. Revisão read-only executada em 2026-12-04 por `@agent-auditor`, instância `/root/post_exec_auditor`, com autorização explícita do solicitante.

N1 compatível com o alvo literal e os recibos. N2 ficou sem comprovação integral: os recibos de `verify-lote-2.py` cobrem escopo, entidades e paridade dos workflows, mas as matrizes de L2-CA-01 e L2-CA-03 por referência, modo, ordem, handoff, gate e host não foram localizadas. N3 tem evidência estrutural e CI; o parecer continua pendente.

## Matrizes L2-CA-01 e L2-CA-03

Reconstituição documental no baseline `4040e6b`. O recibo deste plano comprova a divergência inicial e os resultados do verificador de escopo, entidades e workflows.

| Referência | Entidade | Evidência | Resultado |
|---|---|---|---|
| [Guia L110](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L110) | grafo de roteamento | `.github/agents/routing-graph.yaml` | Destino local existente |
| [Guia L110](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L110) | definições de workflows | `.github/agents/workflows.md` | Destino local existente |
| [Guia L141](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L141) | Definição do Agent Root | `.github/agents/agent-root.agent.md` | Destino local existente |
| [Guia L141](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L141) | invariantes de execução | `.github/agents/workflows/invariantes-e-protocolos.md` | Destino local existente |
| [Guia L142](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L142) | Definição do Agent Router | `.github/agents/agent-router.agent.md` | Destino local existente |
| [Guia L142](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L142) | grafo de roteamento | `.github/agents/routing-graph.yaml` | Destino local existente |
| [Guia L143](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L143) | Definição do Arch Advisor | `.github/agents/arch-advisor.agent.md` | Destino local existente |
| [Guia L144](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L144) | Definição do Developer | `.github/agents/developer.agent.md` | Destino local existente |
| [Guia L145](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L145) | Definição do Test Engineer | `.github/agents/test-engineer.agent.md` | Destino local existente |
| [Guia L146](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L146) | Instruções de binding e adapters | `.github/instructions/README.md` | Destino local existente |
| [Guia L146](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L146) | índice de skills | `.github/skills/.index.json` | Destino local existente |
| [Guia L147](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L147) | Catálogo de agentes | `.github/agents/catalog.yaml` | Destino local existente |
| [Guia L147](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L147) | workflows | `.github/agents/workflows.md` | Destino local existente |
| [Guia L148](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L148) | Invariantes e protocolos | `.github/agents/workflows/invariantes-e-protocolos.md` | Destino local existente |
| [Guia L156](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L156) | workflows canônicos | `.github/agents/workflows.md` | Destino local existente |
| [Guia L156](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L156) | grafo de roteamento | `.github/agents/routing-graph.yaml` | Destino local existente |
| [Guia L156](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L156) | regra dos gates | `.github/agents/workflows/invariantes-e-protocolos.md` | Destino local existente |
| [Guia L158](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L158) | `WORKFLOW-BUG-FIX` | `.github/agents/workflows/workflow-bug-fix.md` | Destino local existente |
| [Guia L159](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L159) | `WORKFLOW-REFACTORING` | `.github/agents/workflows/workflow-refactoring.md` | Destino local existente |
| [Guia L160](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L160) | `WORKFLOW-TECHNICAL-ANALYSIS` | `.github/agents/workflows/workflow-technical-analysis.md` | Destino local existente |
| [Guia L161](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L161) | `WORKFLOW-FEATURE-DEVELOPMENT` | `.github/agents/workflows/workflow-feature-development.md` | Destino local existente |
| [Guia L162](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L162) | `WORKFLOW-GOVERNANCE-MAINTENANCE` | `.github/agents/workflows/workflow-governance-maintenance.md` | Destino local existente |
| [Guia L163](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L163) | `WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION` | `.github/agents/workflows/workflow-dependency-vulnerability-remediation.md` | Destino local existente |
| [Guia L164](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L164) | `WORKFLOW-FRAMEWORK-MIGRATION` | `.github/agents/workflows/workflow-framework-migration.md` | Destino local existente |
| [Guia L165](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L165) | `WORKFLOW-RELEASE-READINESS` | `.github/agents/workflows/workflow-release-readiness.md` | Destino local existente |
| [Guia L166](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L166) | `WORKFLOW-PROMPT-SYNTHESIS` | `.github/agents/workflows/workflow-prompt-synthesis.md` | Destino local existente |
| [Guia L168](../../architecture/ARCHITECTURE_AND_GOVERNANCE_GUIDE.md#L168) | `WORKFLOW-UI-LAYOUT` | `.github/agents/workflows/workflow-ui-layout.md` | Destino local existente |

| Entidade | Ordem de agentes e modos no Headless | Ordem e gates no grafo | Handoff, host e resultado |
|---|---|---|---|
| [WORKFLOW-BUG-FIX](../../../.github/agents/workflows/workflow-bug-fix.md) | 1.graph_grounding (@codegraph-engine/context_grounding); 2.triagem_rca (@debugger/triage); 3.plano_materializacao (@docs-engineer/author); 4.revisao_plano (@plan-critic/default); 5.red_test_caracterizacao (@test-engineer/default); 6.migracao_schema (@developer/database); 7.correcao_minima (@developer/default); 8.validacao_green (@test-engineer/default); 9.structural_impact_gate (@codegraph-engine/structural_delta); 10.revisao_codigo (@code-review/geral); 11.revisao_seguranca (@security-reviewer/default) | 1.triage_and_root_cause (none); 2.red_test_and_layout_reproduction (none); 3.implementation_plan_authoring (none); 4.surgical_bug_fix (none); 5.green_test_and_linter_validation (none); 6.quality_gate_and_pr (none) | Copilot IDE: definição vinculada e handoff R-064 quando aplicável. Headless: despacho e receipt conforme template. Gateway: paridade não demonstrada. Vínculo documental conferido. |
| [WORKFLOW-REFACTORING](../../../.github/agents/workflows/workflow-refactoring.md) | 1.dependency_blast_radius (@codegraph-engine/impact_analysis); 2.ground_truth_rules_extraction (@docs-engineer/business_rules:extract); 3.refactor_plan (@arch-advisor/refactoring_planning); 4.security_checkpoint (@security-reviewer/default); 5.plan_materialization (@docs-engineer/author); 6.plan_review (@plan-critic/default); 7.characterization_tests (@test-engineer/default); 8.schema_expand_contract (@developer/database); 9.refactor_execution (@developer/default); 10.ground_truth_validation (@code-review/business_rules:validate); 11.structural_impact_gate (@codegraph-engine/structural_delta); 12.code_review (@code-review/geral); 13.security_review (@security-reviewer/default) | 1.ground_truth_rules_extraction (none); 2.blast_radius_and_graph_mapping (none); 3.refactor_plan_and_safety_net (none); 4.implementation_plan_authoring (none); 5.incremental_batch_execution (none); 6.ground_truth_validation_and_review (none) | Copilot IDE: definição vinculada e handoff R-064 quando aplicável. Headless: despacho e receipt conforme template. Gateway: paridade não demonstrada. Vínculo documental conferido. |
| [WORKFLOW-TECHNICAL-ANALYSIS](../../../.github/agents/workflows/workflow-technical-analysis.md) | 1.mapeamento_estrutural (@codegraph-engine/architecture_analysis); 2.parecer_tecnico (@arch-advisor/solution); 3.analise_seguranca (@security-reviewer/default) | 1.specialist_analyst_dispatch (none); 2.deterministic_read_only_collection (none); 3.synthesis_and_next_step (none) | Copilot IDE: definição vinculada e handoff R-064 quando aplicável. Headless: despacho e receipt conforme template. Gateway: paridade não demonstrada. Vínculo documental conferido. |
| [WORKFLOW-FEATURE-DEVELOPMENT](../../../.github/agents/workflows/workflow-feature-development.md) | 1.estruturacao_prompt (@arch-advisor/prompt_synthesis); 2.elicitacao_requisitos (@arch-advisor/requirements); 3.graph_grounding (@codegraph-engine/context_grounding); 4.blueprint_tecnico (@arch-advisor/solution); 5.estrategia_testes (@arch-advisor/test_strategy); 6.checkpoint_seguranca (@security-reviewer/default); 7.plano_implementacao (@arch-advisor/feature_planning); 8.plano_materializacao (@docs-engineer/author); 9.revisao_plano (@plan-critic/default); 10.testes_red (@test-engineer/default); 11.migracao_schema (@developer/database); 12.implementacao (@developer/default); 13.testes_pos_implementacao (@test-engineer/default); 14.validacao_runtime (@test-engineer/default); 15.structural_impact_gate (@codegraph-engine/structural_delta); 16.revisao_codigo (@code-review/geral); 17.revisao_seguranca (@security-reviewer/default); 18.preparacao_pr (@pr-gatekeeper/default) | 1.prompt_structuring_refinement (none); 2.requirements_elicitation (none); 3.technical_blueprint_and_contracts (human_explicit); 4.test_strategy_and_risk_matrix (none); 5.implementation_plan_authoring (none); 6.red_test_authoring (none); 7.green_implementation (none); 8.e2e_journey_validation (none); 9.quality_gate_and_pr_preparation (none) | Copilot IDE: definição vinculada e handoff R-064 quando aplicável. Headless: despacho e receipt conforme template. Gateway: paridade não demonstrada. Vínculo documental conferido. |
| [WORKFLOW-GOVERNANCE-MAINTENANCE](../../../.github/agents/workflows/workflow-governance-maintenance.md) | 1.graph_grounding (@codegraph-engine/architecture_analysis); 2.diagnostico_readonly (@agent-auditor/default); 3.plano_materializacao (@docs-engineer/author); 4.revisao_plano (@plan-critic/default); 5.execucao_governada (@governance-maintainer/default); 6.structural_impact_gate (@codegraph-engine/structural_delta); 7.quality_gate_governanca (@agent-auditor/default) | 1.read_only_audit_and_diagnosis (none); 2.governance_plan_materialization_and_implementation_plan_authoring (none); 3.human_approval_checkpoint (human_explicit); 4.governed_batch_execution (none); 5.tier1_governance_quality_gate (none) | Copilot IDE: definição vinculada e handoff R-064 quando aplicável. Headless: despacho e receipt conforme template. Gateway: paridade não demonstrada. Vínculo documental conferido. |
| [WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION](../../../.github/agents/workflows/workflow-dependency-vulnerability-remediation.md) | 1.triagem_vulnerabilidade (@security-reviewer/default); 2.blast_radius_dependencia (@codegraph-engine/impact_analysis); 3.plano_implementacao (@arch-advisor/feature_planning); 4.plano_materializacao (@docs-engineer/author); 5.revisao_plano (@plan-critic/default); 6.bump_manifesto (@developer/default); 7.adaptacao_breaking_changes (@developer/default); 8.validacao_regressao (@test-engineer/default); 9.structural_impact_gate (@codegraph-engine/structural_delta); 10.revisao_codigo (@code-review/geral); 11.gate_sca (@security-reviewer/default) | 1.vulnerability_scan_and_advisory_triage (none); 2.dependency_blast_radius_mapping (none); 3.implementation_plan_authoring (none); 4.manifest_bump_and_lockfile_sync (none); 5.breaking_change_adaptation_and_compilation (none); 6.regression_verification_and_sca_gate (none) | Copilot IDE: definição vinculada e handoff R-064 quando aplicável. Headless: despacho e receipt conforme template. Gateway: paridade não demonstrada. Vínculo documental conferido. |
| [WORKFLOW-FRAMEWORK-MIGRATION](../../../.github/agents/workflows/workflow-framework-migration.md) | 1.avaliacao_compatibilidade (@arch-advisor/solution); 2.inventario_dependencias (@codegraph-engine/architecture_analysis); 3.extracao_regras (@docs-engineer/business_rules:extract); 4.blueprint_migracao (@arch-advisor/solution); 5.plano_materializacao (@docs-engineer/author); 6.revisao_plano (@plan-critic/default); 7.testes_caracterizacao (@test-engineer/default); 8.migracao_schema (@developer/database); 9.blast_radius_lote (@codegraph-engine/impact_analysis); 10.reescrita_codemod (@developer/default); 11.validacao_incremental_lote (@codegraph-engine/migration_validation); 12.testes_paridade (@test-engineer/default); 13.structural_impact_gate (@codegraph-engine/migration_validation); 14.validacao_regras (@code-review/business_rules:validate); 15.auditoria_reversa (@docs-engineer/author); 16.validacao_runtime (@test-engineer/default); 17.revisao_codigo (@code-review/geral); 18.revisao_seguranca (@security-reviewer/default) | 1.pre_flight_compatibility_assessment (none); 2.migration_blueprint_and_phasing (human_explicit); 3.implementation_plan_authoring (none); 4.codemod_and_batch_rewrite (none); 5.refinement_and_parity_testing (dual_verification_gate (golden_master_100 + matriz_de_para_100_resolvida + regras_de_negocio_100_cobertas + zero_ciclos_dead_code_novos, ver .github/agents/workflows/workflow-framework-migration.md § 3.7.1)); 6.baseline_and_quality_gate (none) | Copilot IDE: definição vinculada e handoff R-064 quando aplicável. Headless: despacho e receipt conforme template. Gateway: paridade não demonstrada. Vínculo documental conferido. |
| [WORKFLOW-RELEASE-READINESS](../../../.github/agents/workflows/workflow-release-readiness.md) | 1.structural_impact_gate (@codegraph-engine/structural_delta); 2.compatibilidade_contratos (@arch-advisor/solution); 3.preflight_banco (@code-review/geral); 4.varredura_seguranca (@security-reviewer/default); 5.higiene_repositorio (@agent-auditor/repo_hygiene); 6.changelog_semver (@pr-gatekeeper/default); 7.documentacao_release (@docs-engineer/author); 8.veredito_release (@code-review/geral) | 1.contract_and_api_compatibility_audit (none); 2.database_rollout_pre_flight (none); 3.security_secrets_and_hygiene_scan (none); 4.changelog_semver_and_packaging (none); 5.release_verdict_and_executive_summary (human_explicit) | Copilot IDE: definição vinculada e handoff R-064 quando aplicável. Headless: despacho e receipt conforme template. Gateway: paridade não demonstrada. Vínculo documental conferido. |
| [WORKFLOW-PROMPT-SYNTHESIS](../../../.github/agents/workflows/workflow-prompt-synthesis.md) | 1.elicitacao (@arch-advisor/requirements); 2.grounding_codebase (@codegraph-engine/architecture_analysis); 3.pesquisa_contexto (@deep-search/default); 4.sintese_prompt (@arch-advisor/prompt_synthesis) | 1.elicitation_and_problem_space (none); 2.codebase_context_grounding (none); 3.constraint_and_boundary_mapping (none); 4.structured_prompt_synthesis (none); 5.quality_gate_and_emission (none) | Copilot IDE: definição vinculada e handoff R-064 quando aplicável. Headless: despacho e receipt conforme template. Gateway: paridade não demonstrada. Vínculo documental conferido. |
| [WORKFLOW-UI-LAYOUT](../../../.github/agents/workflows/workflow-ui-layout.md) | 1.graph_grounding (@codegraph-engine/architecture_analysis); 2.plano_ui (@arch-advisor/solution); 3.plano_materializacao (@docs-engineer/author); 4.revisao_plano (@plan-critic/default); 5.setup_auth (@test-engineer/default); 6.loop_vfl (@developer/default); 7.structural_impact_gate (@codegraph-engine/structural_delta); 8.revisao_codigo (@code-review/geral) | Auxiliar de UI, fora do conjunto canônico. | Copilot IDE: definição vinculada e handoff R-064 quando aplicável. Headless: despacho e receipt conforme template. Gateway: paridade não demonstrada. Vínculo documental conferido. |

Fontes comuns: [Routing Graph](../../../.github/agents/routing-graph.yaml), [templates Headless](../../../.github/agents/workflows/pipeline-templates.json), [gates e handoffs](../../../.github/agents/workflows/invariantes-e-protocolos.md) e [matriz de hosts](../../reference/hosts-e-enforcement.md). A revisão pré-HITL, o preflight, a aprovação humana e a conformidade pós-execução aplicam-se conforme o contrato de cada fluxo; a presença no Markdown não comprova execução por host.

### Parecer canônico F23 em 2026-12-04

`@code-review`, instância independente `/root/canonical_code_review`, emitiu `PASS_WITH_WARNINGS` sobre `c4a42a46b882f8547bd9117e4c8bee9e5048c9aa`. N1: guia como único alvo operacional e matrizes no registro do plano. N2: 41 destinos relativos válidos, 27 referências e dez workflows conferidos, nove canônicos e um auxiliar. N3: vínculo documental de Copilot IDE e Headless, sem paridade do Gateway demonstrada.
