"""Validação e projeção offline dos workflows declarados no grafo canônico."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import yaml
from jsonschema import Draft7Validator

GRAPH_PATH = ".github/agents/routing-graph.yaml"
SCHEMA_PATH = (
    "tools/headless-governance-runner/src/governance_runner/routing/routing-graph.schema.json"
)
AGENTS_PATH = ".github/agents/"
DOCS_PATH = AGENTS_PATH + "workflows/"
_MARKER = re.compile(
    rb"^(?:\xef\xbb\xbf)?[ \t]*<!-- workflow-sync:(begin|end) ([a-zA-Z0-9_-]+) -->"
    rb"[ \t]*(?:\r?\n)?$"
)
_SHAPES = {
    "processo": ('["', '"]'),
    "decisao": ('{"', '"}'),
    "terminal": ('(["', '"])'),
    "hexagono": ('{{"', '"}}'),
    "entrada": ('[/"', '"/]'),
    "circulo": ('(("', '"))'),
}


class WorkflowProjectionError(ValueError):
    """Representação ou região declarada inválida."""


class _UniqueKeyLoader(yaml.SafeLoader):
    """Loader de YAML que impede sobrescrita silenciosa de chaves."""

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict:
        self.flatten_mapping(node)
        keys = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in keys:
                raise WorkflowProjectionError(
                    f"chave YAML duplicada {key!r} na linha {key_node.start_mark.line + 1}"
                )
            keys.add(key)
        return super().construct_mapping(node, deep=deep)


@dataclass(frozen=True)
class WorkflowDocumentation:
    """Entradas do renderizador validadas pelo schema do roteamento."""

    workflows: dict[str, dict]
    workflow_count: int
    blocks: tuple[dict, ...]
    subgraphs: dict[str, dict]
    values: dict[str, str]

    @property
    def mermaid_policy(self) -> dict[str, bool]:
        """Arquivos Mermaid e requisito de revisor pré-HITL por arquivo."""
        policy: dict[str, bool] = {}
        for block in self.blocks:
            if block["tipo"] == "mermaid":
                path = block["arquivo"]
                policy[path] = policy.get(path, False) or block.get("gate_r064", False)
        return policy

    @property
    def mermaid_exemptions(self) -> dict[str, str]:
        """Motivos declarados para diagramas fora do Gate R-064."""
        return {
            block["arquivo"]: block["isencao_r064"]
            for block in self.blocks
            if block["tipo"] == "mermaid" and "isencao_r064" in block
        }


def _documents(repo_root: Path) -> set[str]:
    return {
        AGENTS_PATH + "workflows.md",
        AGENTS_PATH + "agent-router.agent.md",
        DOCS_PATH + "invariantes-e-protocolos.md",
        *(p.relative_to(repo_root).as_posix() for p in (repo_root / DOCS_PATH).glob("workflow-*.md")),
    }


def load_workflow_documentation(repo_root: Path) -> WorkflowDocumentation | None:
    """Carrega a extensão documental sem depender da instalação do runner."""
    try:
        graph = yaml.load(
            (repo_root / GRAPH_PATH).read_text(encoding="utf-8-sig"),
            Loader=_UniqueKeyLoader,
        )
        if not isinstance(graph, dict):
            raise WorkflowProjectionError(f"{GRAPH_PATH}: esperado um objeto YAML")
        if "documentacao_workflows" not in graph:
            for path in sorted(_documents(repo_root)):
                candidate = repo_root / path
                if candidate.is_file() and b"<!-- workflow-sync:" in candidate.read_bytes():
                    raise WorkflowProjectionError(
                        f"{GRAPH_PATH}: extensão documental ausente para o destino {path}"
                    )
            return None

        schema = json.loads((repo_root / SCHEMA_PATH).read_text(encoding="utf-8"))
        issue = next(Draft7Validator(schema).iter_errors(graph), None)
        if issue:
            if issue.validator == "oneOf" and isinstance(issue.instance, dict):
                kind = issue.instance.get("tipo")
                for candidate in issue.context:
                    variant = issue.validator_value[candidate.schema_path[0]]
                    if variant["properties"]["tipo"].get("const") == kind:
                        issue = candidate
                        break
            path = ".".join(str(part) for part in issue.absolute_path)
            raise WorkflowProjectionError(f"{GRAPH_PATH}: {path}: {issue.message}")
        config = graph["documentacao_workflows"]
        workflows = {}
        combined = [*graph["workflows"], *graph.get("workflows_auxiliares", [])]
        for workflow in combined:
            workflow_id = workflow["id"]
            if workflow_id in workflows:
                raise WorkflowProjectionError(f"workflow duplicado: {workflow_id}")
            steps = [state["etapa"] for state in workflow["estados"]]
            names = [state["nome"] for state in workflow["estados"]]
            if steps != list(range(1, len(steps) + 1)) or len(names) != len(set(names)):
                raise WorkflowProjectionError(
                    f"{workflow_id}: IDs de estado duplicados ou etapas não contíguas"
                )
            workflows[workflow_id] = workflow

        return WorkflowDocumentation(
            workflows=workflows,
            workflow_count=len(combined),
            blocks=tuple(config["blocos"]),
            subgraphs=config.get("subgrafos", {}),
            values=config.get("valores", {}),
        )
    except (OSError, UnicodeError, yaml.YAMLError, json.JSONDecodeError, TypeError) as exc:
        raise WorkflowProjectionError(f"{GRAPH_PATH}: {exc}") from exc


def _workflow(documentation: WorkflowDocumentation, key: str) -> dict:
    try:
        return documentation.workflows[key]
    except KeyError as exc:
        raise WorkflowProjectionError(f"workflow inexistente: {key}") from exc


def _state_text(
    documentation: WorkflowDocumentation,
    reference: dict,
    field: str,
    agent_option: int | None = None,
) -> str:
    workflow = _workflow(documentation, reference["workflow"])
    step = reference["etapa"]
    states = workflow["estados"]
    if step < 1 or step > len(states):
        raise WorkflowProjectionError(f"{workflow['id']}: estado inexistente {step}")
    state = states[step - 1]
    value = state.get(field)
    if field == "min_fontes_rca":
        gate = state.get("rca_gate")
        if isinstance(gate, str):
            sources = re.findall(r"\b([1-9][0-9]*)\s+fontes?\s+independentes\b", gate)
            if len(sources) == 1:
                return sources[0]
        raise WorkflowProjectionError(
            f"{workflow['id']}: etapa {step} não define uma contagem única de fontes RCA"
        )
    if field == "max_tentativas_autofix":
        if type(value) is int and value > 0:
            return str(value)
        raise WorkflowProjectionError(
            f"{workflow['id']}: etapa {step} não define um limite positivo de autofix"
        )
    if agent_option is not None:
        options = value.split("|") if field == "agent" and isinstance(value, str) else []
        if agent_option >= len(options):
            raise WorkflowProjectionError(f"opção de agente inválida: {agent_option}")
        return options[agent_option].strip()
    if isinstance(value, bool):
        return str(value).lower()
    if field == "etapa":
        return str(step)
    if not isinstance(value, str):
        raise WorkflowProjectionError(
            f"{workflow['id']}: etapa {step} não define campo textual {field}"
        )
    return value


def _text(documentation: WorkflowDocumentation, item: str | dict) -> str:
    if isinstance(item, str):
        return item
    if "partes" in item:
        value = "".join(_text(documentation, part) for part in item["partes"])
    elif "valor" in item:
        key = item["valor"]
        if key not in documentation.values:
            raise WorkflowProjectionError(f"valor documental inexistente: {key}")
        value = documentation.values[key]
    elif "total_estados" in item:
        value = str(len(_workflow(documentation, item["total_estados"])["estados"]))
    elif "total_passos" in item:
        key = item["total_passos"]
        counts = {
            len(flow["passos"])
            for block in documentation.blocks
            if block["tipo"] == "pipelines"
            for flow in block["fluxos"]
            if flow["workflow"] == key
        }
        if len(counts) != 1:
            raise WorkflowProjectionError(f"{key}: total de passos visuais ausente ou ambíguo")
        value = str(next(iter(counts)))
    else:
        value = _state_text(
            documentation, item["estado"], item.get("campo", "nome"), item.get("opcao_agent")
        )
    return f"{item.get('prefixo', '')}{value}{item.get('sufixo', '')}"


def _label(documentation: WorkflowDocumentation, record: dict, key: str) -> str:
    reference = record.get("estado")
    derived = (
        _state_text(documentation, reference, record.get("campo", "nome"), record.get("opcao_agent"))
        if reference else ""
    )
    value = _text(documentation, record[key]) if key in record else derived
    return f"{record.get('prefixo', '')}{value}{record.get('sufixo', '')}"


def _escape_mermaid(value: str) -> str:
    return re.sub(r"\r\n?|\n", "<br/>", value.replace('"', "#quot;"))


def _interpolate_limit(value: str, limits: set[int], context: str) -> str:
    if "{limite}" not in value:
        return value
    if len(limits) != 1:
        raise WorkflowProjectionError(f"{context}: {{limite}} requer um limite único")
    return value.replace("{limite}", str(next(iter(limits))))


def _mermaid(documentation: WorkflowDocumentation, block: dict) -> str:
    try:
        parts = [block, *(documentation.subgraphs[key] for key in block.get("incluir", []))]
    except KeyError as exc:
        raise WorkflowProjectionError(f"segmento Mermaid inexistente: {exc.args[0]}") from exc

    limits: dict[str, set[int]] = defaultdict(set)
    for part in parts:
        for edge in part["transicoes"]:
            if "limite" in edge:
                limits[edge["de"]].add(edge["limite"])

    nodes = {}
    terminals = set()
    roles = {}
    for part in parts:
        for node_id, payload in part["nos"].items():
            if node_id in nodes:
                raise WorkflowProjectionError(f"nó Mermaid duplicado: {node_id}")
            prefix, suffix = _SHAPES[payload.get("forma", "processo")]
            label = _interpolate_limit(
                _label(documentation, payload, "rotulo"), limits[node_id], node_id
            )
            if role := payload.get("papel_r064"):
                _validate_r064_role(node_id, payload, label)
                roles[node_id] = role
            nodes[node_id] = f"{node_id}{prefix}{_escape_mermaid(label)}{suffix}"
            if payload.get("terminal"):
                terminals.add(node_id)

    declared: set[str] = set()
    edges: set[tuple[str, str, str | None]] = set()
    transitions: dict[str, list[str]] = defaultdict(list)
    uncontrolled: dict[str, list[str]] = defaultdict(list)

    def endpoint(key: str) -> str:
        if key not in nodes:
            raise WorkflowProjectionError(f"destino Mermaid inexistente: {key}")
        if key in declared:
            return key
        declared.add(key)
        return nodes[key]

    lines = ["```mermaid", f"flowchart {block['direcao']}"]
    for part in parts:
        if comment := part.get("comentario"):
            lines.append(f"    %% {comment}")
        for edge in part["transicoes"]:
            origin, target = edge["de"], edge["para"]
            condition = _text(documentation, edge["condicao"]) if "condicao" in edge else None
            if condition is not None:
                edge_limits = {edge["limite"]} if "limite" in edge else set()
                condition = _interpolate_limit(condition, edge_limits, f"{origin} -> {target}")
            if origin in terminals:
                raise WorkflowProjectionError(f"estado terminal tem transição de saída: {origin}")
            transitions[origin].append(target)
            if "limite" not in edge and "excecao_ciclo" not in edge:
                uncontrolled[origin].append(target)
            key = (origin, target, condition)
            if key in edges:
                raise WorkflowProjectionError(f"transição Mermaid duplicada: {origin} -> {target}")
            edges.add(key)
            arrow = f'-- "{_escape_mermaid(condition)}" -->' if condition else "-->"
            if edge.get("tipo") == "pontilhada":
                arrow = f'-. "{_escape_mermaid(condition)}" .->' if condition else "-.->"
            lines.append(f"    {endpoint(origin)} {arrow} {endpoint(target)}")

    entries = _validate_bounded_cycles(nodes, uncontrolled)
    requires_roles = block.get("gate_r064") and block["arquivo"] != AGENTS_PATH + "workflows.md"
    if requires_roles or roles:
        _validate_r064_precedence(roles, transitions, entries)

    # Nós sem arestas continuam visíveis. A ordem documental é a de declaração.
    lines.extend(f"    {nodes[key]}" for key in nodes if key not in declared)
    return "\n".join([*lines, "```"])


def _validate_bounded_cycles(
    nodes: dict[str, str], adjacency: dict[str, list[str]]
) -> list[str]:
    indegree = dict.fromkeys(nodes, 0)
    for targets in adjacency.values():
        for target in targets:
            indegree[target] += 1
    entries = [node_id for node_id, degree in indegree.items() if not degree]
    pending = entries.copy()
    visited = 0
    while pending:
        node_id = pending.pop()
        visited += 1
        for target in adjacency.get(node_id, ()):
            indegree[target] -= 1
            if not indegree[target]:
                pending.append(target)
    if visited != len(nodes):
        blocked = ", ".join(key for key, degree in indegree.items() if degree)
        raise WorkflowProjectionError(f"ciclo Mermaid sem limite ou exceção declarada: {blocked}")
    return entries


def _validate_r064_role(node: str, payload: dict, label: str) -> None:
    if payload["papel_r064"] == "critico":
        if payload.get("gate") != "semantico" or not re.search(
            r"(?<![\w-])@plan-critic(?![\w-])", label
        ):
            raise WorkflowProjectionError(
                f"{node}: crítico R-064 requer gate semântico e @plan-critic no rótulo"
            )
    elif (
        payload.get("gate") != "human_explicit"
        or payload.get("checkpoint") != "ask_questions"
        or not re.search(r"\bask_questions\b", label)
    ):
        raise WorkflowProjectionError(
            f"{node}: HITL R-064 requer gate humano e checkpoint ask_questions visível"
        )


def _validate_r064_precedence(
    roles: dict[str, str], transitions: dict[str, list[str]], entries: list[str]
) -> None:
    critics = {node for node, role in roles.items() if role == "critico"}
    checkpoints = {node for node, role in roles.items() if role == "hitl"}
    if not critics or not checkpoints:
        raise WorkflowProjectionError("diagrama R-064 requer crítico e checkpoint humano")

    pending = entries.copy()
    visited = set(critics)
    while pending:
        node = pending.pop()
        if node in visited:
            continue
        if node in checkpoints:
            raise WorkflowProjectionError(
                f"{node}: caminho de entrada chega ao HITL R-064 sem passar pelo crítico"
            )
        visited.add(node)
        pending.extend(transitions.get(node, ()))


def _table(columns: list[str], rows: list[list[str]], *, escape_cells: bool = True) -> str:
    def row(values: list[str]) -> str:
        if escape_cells:
            values = [cell.replace(r"\|", "|").replace("|", r"\|") for cell in values]
        return "| " + " | ".join(values) + " |"

    if any(len(values) != len(columns) for values in rows):
        raise WorkflowProjectionError("linha de tabela com colunas incompatíveis")
    return "\n".join([row(columns), row([":---"] * len(columns)), *(row(values) for values in rows)])


def _matrix(documentation: WorkflowDocumentation, block: dict) -> str:
    rows = []
    for item in block["linhas"]:
        workflow = _workflow(documentation, item["workflow"])
        fast_path = (
            _text(documentation, item["fast_path"])
            if "fast_path" in item
            else ("⚡ Sim" if workflow.get("fast_path") else "❌ Não (R-041)")
        )
        sequence = " -> ".join(_text(documentation, text) for text in item["passos"])
        rows.append([f"`{workflow['id']}`", f"`{fast_path}`", f"`{sequence}`"])
    return _table(["Workflow", "Fast-Path", "Pipeline Canônico & Quality Gate"], rows)


def _pipelines(documentation: WorkflowDocumentation, block: dict) -> str:
    lines = []
    for index, item in enumerate(block["fluxos"], start=1):
        workflow = _workflow(documentation, item["workflow"])
        steps = item["passos"]
        count = item.get("total", len(steps))
        number = item.get("numero", index)
        title = (
            _text(documentation, item["titulo"])
            if "titulo" in item
            else f"#### WORKFLOW {number}: `{workflow['id']}` ({count} etapas)"
        )
        heading = (
            _text(documentation, item["titulo_pipeline"])
            if "titulo_pipeline" in item
            else f"### 🗺️ Pipeline de Execução: {workflow['id']} ({count} etapas)"
        )
        lines.extend([title, "```markdown", heading])
        for offset, step in enumerate(steps):
            state = step.get("estado")
            label = _label(documentation, step, "titulo")
            number = step.get("numero", offset + 1)
            status = step.get("status", "▶" if offset == 0 else "⏳")
            header = (
                _text(documentation, step["cabecalho"])
                if "cabecalho" in step
                else f"Etapa {number}: {label}"
            )
            line = f"- [{status}] **{header}**"
            if "responsaveis" in step:
                line += f" → {_text(documentation, step['responsaveis'])}"
            elif state:
                workflow_steps = _workflow(documentation, state["workflow"])["estados"]
                workflow_state = workflow_steps[state["etapa"] - 1]
                if responsible := workflow_state.get("agent"):
                    line += f" → `{responsible}`"
            if "detalhe" in step:
                detail = _text(documentation, step["detalhe"])
                line += f" *({detail})*"
            lines.append(line)
        lines.extend(["```", ""])
    return "\n".join(lines).rstrip("\n")


def _render(documentation: WorkflowDocumentation, block: dict) -> str:
    kind = block["tipo"]
    if kind == "mermaid":
        return _mermaid(documentation, block)
    if kind == "matriz":
        return _matrix(documentation, block)
    if kind == "pipelines":
        return _pipelines(documentation, block)
    if kind == "tabela":
        return _table(
            [_text(documentation, cell) for cell in block["colunas"]],
            [[_text(documentation, item) for item in row] for row in block["linhas"]],
        )
    return "\n".join(_text(documentation, item) for item in block["linhas"])


def _replace_regions(original: bytes, replacements: dict[str, str]) -> bytes:
    output: list[bytes] = []
    current = None
    seen: set[str] = set()
    for line in original.splitlines(keepends=True):
        match = _MARKER.fullmatch(line)
        if match is None:
            if b"<!-- workflow-sync:" in line:
                raise WorkflowProjectionError("delimitador inválido")
            if current is None:
                output.append(line)
            continue
        operation, raw_id = match.groups()
        key = raw_id.decode("ascii")
        if key not in replacements:
            raise WorkflowProjectionError(f"delimitador não declarado: {key}")
        if operation == b"begin":
            if current is not None or key in seen:
                raise WorkflowProjectionError(f"delimitador duplicado ou aninhado: {key}")
            current = key
            seen.add(key)
            newline = b"\r\n" if line.endswith(b"\r\n") else b"\n"
            output.append(line)
            content = replacements[key].replace("\r\n", "\n").encode("utf-8")
            output.append(content.replace(b"\n", newline))
            output.append(newline)
        else:
            if current != key:
                raise WorkflowProjectionError(f"delimitador final sem abertura correspondente: {key}")
            output.append(line)
            current = None
    if current is not None:
        raise WorkflowProjectionError(f"delimitador final ausente: {current}")
    if missing := sorted(set(replacements) - seen):
        raise WorkflowProjectionError(f"delimitadores ausentes: {', '.join(missing)}")
    return b"".join(output)


def plan_workflow_changes(
    repo_root: Path, documentation: WorkflowDocumentation
) -> dict[str, tuple[bytes, bytes]]:
    """Calcula originais e projeções no mesmo snapshot de leitura."""
    destinations: dict[str, dict[str, str]] = defaultdict(dict)
    seen = set()
    allowed = _documents(repo_root)
    for block in documentation.blocks:
        key = block["id"]
        path = block["arquivo"]
        if path not in allowed:
            raise WorkflowProjectionError(f"{path}: destino não permitido ou inexistente")
        if key in seen:
            raise WorkflowProjectionError(f"ID de região duplicado: {key}")
        seen.add(key)
        try:
            rendered = _render(documentation, block)
            if "<!-- workflow-sync:" in rendered:
                raise WorkflowProjectionError("conteúdo gerado contém um delimitador reservado")
            destinations[path][key] = rendered
        except WorkflowProjectionError as exc:
            raise WorkflowProjectionError(f"{path} ({key}): {exc}") from exc

    result = {}
    for path in sorted(allowed):
        target = repo_root / path
        if path not in destinations and not target.is_file():
            continue
        try:
            if not target.resolve().is_relative_to(repo_root.resolve()) or target.is_symlink():
                raise WorkflowProjectionError("destino fora do repositório ou link simbólico")
            original = target.read_bytes()
            original.decode("utf-8")
            updated = _replace_regions(original, destinations.get(path, {}))
        except (OSError, UnicodeError, WorkflowProjectionError) as exc:
            raise WorkflowProjectionError(f"{path}: {exc}") from exc
        if path in destinations:
            result[path] = (original, updated)
    return result


def plan_workflow_updates(
    repo_root: Path, documentation: WorkflowDocumentation
) -> dict[str, bytes]:
    """Retorna só o conteúdo projetado, sem escrever os destinos."""
    return {
        path: expected
        for path, (_, expected) in plan_workflow_changes(repo_root, documentation).items()
    }
