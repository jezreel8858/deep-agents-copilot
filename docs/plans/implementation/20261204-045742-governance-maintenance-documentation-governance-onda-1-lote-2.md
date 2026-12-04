---
title: Governança documental — Onda 1, Lote 2
status: REVIEW_PENDING
approved: true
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
