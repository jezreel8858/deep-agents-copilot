"""Compile the existing workflow templates using the current risk assessment."""

from __future__ import annotations

import fnmatch
import json
import re
import sys
from pathlib import Path

PROFILES = ("FAST", "STANDARD", "STRICT")
KINDS = {"local", "structural", "cross_repo", "runtime", "documentary", "cosmetic", "conceptual", "unknown"}
STRUCTURAL = {"local", "structural", "cross_repo"}
PROJECT = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SHA = re.compile(r"[a-f0-9]{40}(?:[a-f0-9]{24})?")
SYMBOL = re.compile(r"[A-Za-z0-9_$.:/@#<>-]{1,200}")
PATH = re.compile(r"[A-Za-z0-9_./?* -]{1,220}")


TARGETS = ("symbols", "target_files", "target_modules", "endpoints", "target_hints")
LISTS = {
    "symbols": SYMBOL, "target_files": re.compile(r"[A-Za-z0-9_./ -]{1,220}"),
    "target_modules": SYMBOL, "endpoints": re.compile(r"[A-Za-z0-9_./:{}?* -]{1,220}"),
    "target_hints": re.compile(r"[A-Za-z0-9_./:@# -]{1,160}"), "allowed_files": PATH,
}
ALWAYS_CODE = {
    "WORKFLOW-REFACTORING", "WORKFLOW-TECHNICAL-ANALYSIS",
    "WORKFLOW-DEPENDENCY-VULNERABILITY-REMEDIATION", "WORKFLOW-FRAMEWORK-MIGRATION",
}
NON_CODE = {
    "runtime": "explicit_runtime_issue", "documentary": "documentation_only",
    "cosmetic": "cosmetic_only", "conceptual": "conceptual_only",
}
DELTA_MODES = {"structural_delta", "migration_validation"}
TEMPLATE_PATH = Path(".github/agents/workflows/pipeline-templates.json")


def compile_for_root(root, workflow, profile, impacts, scope=None, **history):
    templates = json.loads((root / TEMPLATE_PATH).read_text(encoding="utf-8"))
    return compile_pipeline(templates, workflow, profile, impacts, scope, **history)


def validate_scope(scope):
    if not isinstance(scope, dict) or set(scope) - {
        "kind", "project", "baseline", "source", "facts_only", *LISTS,
    }:
        raise ValueError("invalid structural scope")
    if "facts_only" in scope and type(scope["facts_only"]) is not bool:
        raise ValueError("invalid facts_only")
    kind = scope.get("kind", "unknown")
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError("unknown structural scope")
    if scope.get("source", "declared") not in ("declared", "binding", "step_verified", "unknown"):
        raise ValueError("invalid structural source")
    for key, pattern in (("project", PROJECT), ("baseline", SHA)):
        value = scope.get(key)
        if key in scope and not (key == "baseline" and value is None) and (
            not isinstance(value, str) or len(value) > 100 or not pattern.fullmatch(value)
        ):
            raise ValueError("invalid structural scope field")
    for key, pattern in LISTS.items():
        values = scope.get(key, [])
        if (not isinstance(values, list) or len(values) > 64 or not all(
            isinstance(value, str) and pattern.fullmatch(value) and not value.startswith("-")
            and (key == "endpoints" or not value.startswith("/"))
            and ".." not in value.split("/") for value in values
        ) or len(set(values)) != len(values)):
            raise ValueError("invalid structural scope list")
    if kind in {"cosmetic", "documentary", "conceptual"} and any(scope.get(key) for key in TARGETS):
        raise ValueError("contradictory structural scope")


def resolve_scope(workflow, incoming, previous, locked, impacts):
    if incoming is not None:
        validate_scope(incoming)
    scope = {**(previous or {}), **(incoming or {})}
    validate_scope(scope)
    scope = {key: sorted(value) if key in LISTS else value for key, value in scope.items()}
    if previous and previous.get("project") and scope.get("project") != previous["project"]:
        raise PermissionError("structural_project_changed")
    if locked and previous is not None:
        for key in ("project", "baseline", "allowed_files"):
            if previous.get(key) != scope.get(key):
                raise PermissionError("structural_scope_locked")
        kind, prior_kind = scope.get("kind"), previous.get("kind")
        if (prior_kind == "cross_repo") != (kind == "cross_repo") or (
            prior_kind in STRUCTURAL and kind not in STRUCTURAL
        ):
            raise PermissionError("structural_scope_locked")
        for key in TARGETS:
            before, after = set(previous.get(key, [])), set(scope.get(key, []))
            if not before <= after or (after - before and not scope.get("project")):
                raise PermissionError("structural_scope_locked")
        if any(not any(fnmatch.fnmatchcase(file, pattern) for pattern in scope.get("allowed_files", []))
               for file in set(scope.get("target_files", [])) - set(previous.get("target_files", []))):
            raise PermissionError("structural_scope_locked")
        if scope.get("allowed_files") and (
            set(scope.get("symbols", [])) - set(previous.get("symbols", []))
        ) and not any(
            fnmatch.fnmatchcase(file, pattern) for file in scope.get("target_files", [])
            for pattern in scope["allowed_files"]
        ):
            raise PermissionError("structural_symbol_file_required")
        for key in ("target_modules", "endpoints", "target_hints"):
            if scope.get("allowed_files") and scope.get(key, []) != previous.get(key, []):
                raise PermissionError("structural_scope_locked")
    resolved = scope.get("kind", "unknown")
    if workflow in ALWAYS_CODE - {"WORKFLOW-TECHNICAL-ANALYSIS"} and resolved not in STRUCTURAL:
        resolved = "structural"
    if resolved == "unknown" and (
        workflow in ALWAYS_CODE or any(scope.get(key) for key in TARGETS)
        or workflow == "WORKFLOW-BUG-FIX" and scope.get("project") and "kind" not in scope
        or set(impacts) & {"PUBLIC_CONTRACT_BREAK", "MAJOR_MIGRATION", "SCHEMA_MIGRATION", "HIGH_BLAST_RADIUS"}
        or workflow == "WORKFLOW-RELEASE-READINESS" and scope.get("baseline")
    ):
        resolved = "structural"
    return scope, {**scope, "kind": resolved}


def requirement(stage, scope, workflow):
    mode = stage.get("graph_mode")
    if not mode:
        return None
    kind = scope["kind"]
    rule = stage.get("graph_when", "code")
    if rule != "always" and kind not in STRUCTURAL:
        return None
    if rule == "structural" and kind == "local" and workflow != "WORKFLOW-RELEASE-READINESS":
        return None
    if workflow == "WORKFLOW-BUG-FIX" and not (scope.get("project") or any(scope.get(key) for key in TARGETS)):
        return None
    if mode in {"context_grounding", "impact_analysis"} and (
        not scope.get("symbols") or any(scope.get(key) for key in TARGETS[1:])
    ):
        mode = "architecture_analysis"
    fields = ("project", "baseline", "allowed_files") if mode in DELTA_MODES else ("project", *TARGETS)
    graph = {"level": "optional" if stage.get("graph_optional") and kind == "local" else "required", "mode": mode,
             **{key: scope[key] for key in fields if scope.get(key)}}
    if workflow == "WORKFLOW-RELEASE-READINESS" and mode in DELTA_MODES:
        graph["comparison_scope"] = "release"
        graph.pop("allowed_files", None)
    if kind == "cross_repo" and mode not in DELTA_MODES:
        graph["modes"] = [mode, "cross_repo"]
    return graph


def compile_pipeline(templates, workflow, profile, impacts, scope=None, *,
                     previous_scope=None, locked=False, locking=False, completed=None, previous_pipeline=None):
    declared, resolved = resolve_scope(workflow, scope, previous_scope, locked, impacts)
    operational_workflow = (
        "WORKFLOW-UI-LAYOUT" if workflow == "WORKFLOW-BUG-FIX" and resolved["kind"] == "cosmetic" else workflow
    )
    if declared.get("facts_only") and workflow != "WORKFLOW-TECHNICAL-ANALYSIS":
        raise ValueError("facts_only requires technical analysis")
    stages = templates["workflows"][operational_workflow]["stages"]
    rank = PROFILES.index(profile)
    selected, omitted = [], []
    gated = False
    kind = resolved["kind"]
    for stage in stages:
        graph = requirement(stage, resolved, workflow)
        if stage.get("graph_mode") and graph is None:
            omitted.append({"nome": stage["nome"], "reason": NON_CODE.get(kind, "graph_deferred"),
                            "scope_kind": kind, **({"reevaluate_on": "structural_scope_identified"}
                                                  if kind not in NON_CODE else {})})
            continue
        if (not graph or graph["level"] != "required") and stage.get("min_profile") and (
            rank < PROFILES.index(stage["min_profile"])
        ):
            continue
        if stage.get("impacts") and not set(impacts).intersection(stage["impacts"]):
            continue
        if workflow == "WORKFLOW-TECHNICAL-ANALYSIS" and stage["nome"] == "parecer_tecnico" and (
            kind in STRUCTURAL and declared.get("facts_only") and not impacts
        ):
            continue
        gate = "human_explicit" if stage.get("mutates") and not gated else "none"
        gated = gated or bool(stage.get("mutates"))
        entry = {"step_id": stage["nome"], "nome": stage["nome"], "agent": stage["agent"], "gate": gate}
        entry.update({key: stage[key] for key in ("condicao", "alternativas") if key in stage})
        if graph:
            entry["graph_requirement"] = graph
        selected.append(entry)
    current = {item["step_id"]: item for item in selected}
    accepted = {}
    history = []
    if locked and previous_pipeline:
        required_gate = next((item["step_id"] for item in previous_pipeline["etapas"]
                              if item["gate"] == "human_explicit"), None)
        candidate_gate = next((item["step_id"] for item in selected if item["gate"] == "human_explicit"), None)
        if required_gate != candidate_gate:
            raise PermissionError("structural_human_gate_locked")
    for item in (previous_pipeline or {}).get("etapas", []):
        identity = item["step_id"]
        replacement = current.get(identity)
        if identity not in (completed or {}):
            continue
        if not replacement:
            history.append({**item, "historical": True})
        elif item.get("graph_requirement") == replacement.get("graph_requirement") and item["gate"] == replacement["gate"]:
            history.append(replacement)
        else:
            continue
        accepted[identity] = completed[identity]
    selected = history + [item for item in selected if item["step_id"] not in accepted]
    for number, item in enumerate(selected, 1):
        item["n"] = number
    requirements = [item["graph_requirement"] for item in selected
                    if "graph_requirement" in item and not item.get("historical")]
    need = ("required" if any(item["level"] == "required" for item in requirements) else
            "optional" if requirements else "not_applicable" if kind in NON_CODE else "deferred")
    if locking and any(graph["mode"] in DELTA_MODES and graph["level"] == "required"
                       and graph.get("comparison_scope") != "release" and (
                           not graph.get("project") or not graph.get("baseline") or not graph.get("allowed_files")
                       ) for graph in requirements):
        raise PermissionError("graph_baseline_or_allowlist_missing")
    if need == "deferred" and workflow != "WORKFLOW-RELEASE-READINESS":
        checkpoints = {
            "WORKFLOW-FEATURE-DEVELOPMENT": {"blueprint_tecnico", "plano_implementacao"},
            "WORKFLOW-GOVERNANCE-MAINTENANCE": {"plano_materializacao"},
            "WORKFLOW-PROMPT-SYNTHESIS": {"sintese_prompt"},
            "WORKFLOW-UI-LAYOUT": {"plano_ui"},
        }
        boundary = next((item for item in selected if item["step_id"] not in accepted and (
            item["gate"] == "human_explicit" or item["step_id"] in checkpoints.get(workflow, set())
        )), None)
        if boundary:
            boundary["requires_scope_reassessment"] = True
    reason = NON_CODE.get(kind, "structural_grounding_required" if need == "required" else
                          "release_baseline_comparison" if need == "optional" else "structural_scope_unknown")
    pipeline = {"template_version": templates["version"], "ordem_execucao": list(range(1, len(selected) + 1)),
                "etapas": selected, "operational_workflow": operational_workflow}
    scope_changed = previous_scope is not None and declared != previous_scope
    pipeline_changed = previous_pipeline is not None and pipeline != previous_pipeline
    return {"pipeline": pipeline, "pipeline_version": templates["version"], "graph_skips": omitted,
            "normalized_scope": declared, "completed": accepted,
            "completed_step_ids": list(accepted),
            "structural_scope_changed": scope_changed, "pipeline_changed": pipeline_changed,
            "replan_required": scope_changed or pipeline_changed,
            "structural_decision": {"kind": kind, "need": need, "reason": reason,
                                    "target_resolution": "resolved" if resolved.get("project") and any(
                                        resolved.get(key) for key in TARGETS) else "pending",
                                    "source": declared.get("source", "declared" if declared else "workflow_policy")}}


GRAPH_SKIPS = {"unsupported_capability", "graph_unavailable", "no_identifiable_symbol", "scope_not_applicable"}


def validate_step(root, pipeline, receipts, number, agent, delta, verify=None, completed=None):
    """Evaluate the structural portion of the same IDE/headless receipt contract."""
    if not isinstance(pipeline, dict) or not isinstance(pipeline.get("etapas"), list):
        return {"reasonCode": "graph_policy_unavailable"}
    stages = pipeline["etapas"]
    stage = next((stage for stage in stages if stage["n"] == number), None)
    if not stage or agent not in [stage["agent"], *stage.get("alternativas", [])]:
        return {"reasonCode": "receipt_dispatch_mismatch"}
    def identity(item):
        return item.get("step_id") if completed is not None else str(item["n"])

    prior = [item for item in stages if item["n"] < number and not item.get("historical")
             and item.get("graph_requirement", {}).get("level") == "required"]
    if any(identity(item) not in receipts for item in prior):
        return {"reasonCode": "graph_prerequisite_missing"}
    if stage.get("historical") or completed is not None and (
        identity(stage) in completed or any(identity(item) not in completed and not item.get("condicao")
                                            for item in stages if item["n"] < number)
    ):
        return {"reasonCode": "receipt_out_of_order"}

    def check_one(claim, requirement):
        if verify is not None:
            return verify(root, claim, requirement)
        sys.path.insert(0, str(root))
        try:
            from tools.bootstrap.graph_evidence import verify as checker
        except ImportError:
            return "graph_evidence_unavailable"
        return checker(root, claim, requirement)

    def check(claim, requirement):
        modes = requirement.get("modes", [requirement["mode"]])
        claims = claim if isinstance(claim, list) else [claim]
        if len(claims) != len(modes):
            return "graph_evidence_required"
        for part, mode in zip(claims, modes):
            verdict = check_one(part, {**requirement, "mode": mode})
            if verdict != "allowed":
                return verdict
        return "allowed"

    if stage.get("requires_scope_reassessment"):
        return {"reasonCode": "structural_reassessment_required"}
    expected = stage.get("graph_requirement")
    first_mutation = next((item["n"] for item in stages if item["gate"] == "human_explicit"), len(stages) + 1)
    for prerequisite in prior:
        policy = prerequisite["graph_requirement"]
        if number <= first_mutation or policy["mode"] in DELTA_MODES:
            verdict = check(receipts[identity(prerequisite)], policy)
            if verdict != "allowed":
                return {"reasonCode": verdict}
    if not expected:
        return {"reasonCode": "allowed"}
    ref, inline = delta.get("graph_evidence_ref"), delta.get("graph_evidence")
    if ref and inline:
        return {"reasonCode": "graph_evidence_invalid"}
    claim = ref or inline
    if not claim:
        reason = delta.get("graph_skip_reason")
        if expected["level"] == "optional" and isinstance(reason, str) and reason in GRAPH_SKIPS:
            return {"reasonCode": "allowed", "skip": reason}
        return {"reasonCode": "graph_evidence_required"}
    if not expected.get("project"):
        return {"reasonCode": "graph_target_resolution_pending"}
    if expected["mode"] in DELTA_MODES and (
        not expected.get("baseline") or expected.get("comparison_scope") != "release"
        and not expected.get("allowed_files")
    ):
        return {"reasonCode": "graph_baseline_or_allowlist_missing"}
    verdict = check(claim, {**expected, "replay": True})
    return {"reasonCode": verdict, **({"claim": claim} if verdict == "allowed" else {})}


def main():
    try:
        request = json.load(sys.stdin)
        if request.get("action") == "validate_step":
            result = validate_step(Path.cwd(), request["pipeline"], request["receipts"], request["number"],
                                   request["agent"], request["delta"], completed=request.get("completed"))
        else:
            result = compile_pipeline(request["templates"], request["workflow"], request["profile"],
                                      request["impacts"], request.get("scope"),
                                      previous_scope=request.get("previous_scope"), locked=request.get("locked", False),
                                      locking=request.get("locking", False),
                                      completed=request.get("completed"), previous_pipeline=request.get("previous_pipeline"))
    except PermissionError as error:
        result = {"pipeline": None, "pipeline_error": str(error)}
    except (KeyError, TypeError, ValueError):
        result = {"pipeline": None, "pipeline_error": "graph_policy_invalid"}
    print(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
