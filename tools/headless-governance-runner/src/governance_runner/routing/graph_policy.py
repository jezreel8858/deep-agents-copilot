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
PLAN_REF = re.compile(r"docs/plans/(?:implementation|governance)/[A-Za-z0-9._-]+[.]md")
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
    result = compile_pipeline(templates, workflow, profile, impacts, scope, **history)
    if history.get("locking"):
        prepare_baselines(root, result["pipeline"])
    return result


def validate_scope(scope):
    if not isinstance(scope, dict) or set(scope) - {
        "kind", "project", "baseline", "source", "facts_only", "plan_ref",
        "affected_projects", "migration_batches", *LISTS,
    }:
        raise ValueError("invalid structural scope")
    if "facts_only" in scope and type(scope["facts_only"]) is not bool:
        raise ValueError("invalid facts_only")
    kind = scope.get("kind", "unknown")
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError("unknown structural scope")
    if scope.get("source", "declared") not in ("declared", "binding", "step_verified", "unknown"):
        raise ValueError("invalid structural source")
    for key, pattern in (("project", PROJECT), ("baseline", SHA), ("plan_ref", PLAN_REF)):
        value = scope.get(key)
        if key in scope and not (key == "baseline" and value is None) and (
            not isinstance(value, str) or len(value) > (240 if key == "plan_ref" else 100) or not pattern.fullmatch(value)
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


    peers = scope.get("affected_projects", {})
    if not isinstance(peers, dict) or len(peers) > 8 or (peers and kind not in {"unknown", "cross_repo"}):
        raise ValueError("invalid affected projects")
    for project, bounds in peers.items():
        if not isinstance(bounds, dict) or set(bounds) != {"baseline", "allowed_files"} or not (
            bounds["baseline"] and bounds["allowed_files"]
        ):
            raise ValueError("invalid participant bounds")
        validate_scope({"project": project, **bounds})
    batches = scope.get("migration_batches", [])
    if not isinstance(batches, list) or len(batches) > 8:
        raise ValueError("invalid migration batches")
    seen = set()
    for batch in batches:
        if not isinstance(batch, dict) or set(batch) != {"id", "target_files"} or not (
            isinstance(batch["id"], str) and PROJECT.fullmatch(batch["id"]) and len(batch["id"]) <= 48
            and batch["id"] not in seen and batch["target_files"]
        ):
            raise ValueError("invalid migration batch")
        validate_scope({"target_files": batch["target_files"]})
        seen.add(batch["id"])


def resolve_scope(workflow, incoming, previous, locked, impacts):
    if incoming is not None:
        validate_scope(incoming)
    scope = {**(previous or {}), **(incoming or {})}
    validate_scope(scope)
    scope = {key: sorted(value) if key in LISTS else value for key, value in scope.items()}
    if previous and previous.get("project") and scope.get("project") != previous["project"]:
        raise PermissionError("structural_project_changed")
    if locked and previous is not None:
        for key in ("project", "baseline", "allowed_files", "plan_ref", "affected_projects", "migration_batches"):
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
    resolved = "cross_repo" if scope.get("affected_projects") else scope.get("kind", "unknown")
    if workflow in ALWAYS_CODE - {"WORKFLOW-TECHNICAL-ANALYSIS"} and resolved not in STRUCTURAL:
        resolved = "structural"
    if resolved == "unknown" and (
        workflow in ALWAYS_CODE or any(scope.get(key) for key in TARGETS)
        or workflow == "WORKFLOW-BUG-FIX" and scope.get("project")
        or set(impacts) & {"PUBLIC_CONTRACT_BREAK", "MAJOR_MIGRATION", "SCHEMA_MIGRATION", "HIGH_BLAST_RADIUS"}
        or workflow == "WORKFLOW-RELEASE-READINESS" and scope.get("baseline")
    ):
        resolved = "structural"
    high_impact = set(impacts) & {"PUBLIC_CONTRACT_BREAK", "HIGH_BLAST_RADIUS", "SCHEMA_MIGRATION", "MAJOR_MIGRATION"}
    if resolved == "local" and high_impact:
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
    fields = ("project", "baseline", "allowed_files", "plan_ref") if mode in DELTA_MODES else ("project", *TARGETS)
    graph = {"level": "optional" if stage.get("graph_optional") and kind == "local" else "required", "mode": mode,
             **{key: scope[key] for key in fields if scope.get(key)}}
    if workflow == "WORKFLOW-RELEASE-READINESS" and mode in DELTA_MODES:
        graph["comparison_scope"] = "release"
        graph.pop("allowed_files", None)
    if workflow == "WORKFLOW-BUG-FIX" and stage["nome"] == "graph_grounding":
        graph["read_only_contingency"] = ["triagem_rca"]
    if kind == "cross_repo":
        if mode in DELTA_MODES:
            if scope.get("affected_projects"):
                graph["affected_projects"] = scope["affected_projects"]
                graph["federated_endpoints"] = scope.get("endpoints", [])
        else:
            graph["modes"] = [mode, "cross_repo"]
    return graph


def expand_migration(stages, batches):
    if not batches:
        return stages
    first = next(index for index, stage in enumerate(stages) if stage["nome"] == "blast_radius_lote")
    last = next(index for index, stage in enumerate(stages) if stage["nome"] == "validacao_incremental_lote")
    expanded = [{**stage, "nome": f'{stage["nome"]}.{batch["id"]}', "batch": batch}
                for batch in batches for stage in stages[first:last + 1]]
    return stages[:first] + expanded + stages[last + 1:]


def compile_pipeline(templates, workflow, profile, impacts, scope=None, *,
                     previous_scope=None, locked=False, locking=False, completed=None, previous_pipeline=None,
                     workflow_trace_id=None):
    if previous_pipeline and (locked or locking):
        impacts = sorted(set(impacts) | set(previous_pipeline.get("verified_impacts", [])))
    declared, resolved = resolve_scope(workflow, scope, previous_scope, locked, impacts)
    operational_workflow = (
        "WORKFLOW-UI-LAYOUT" if workflow == "WORKFLOW-BUG-FIX" and resolved["kind"] == "cosmetic" else workflow
    )
    if declared.get("facts_only") and workflow != "WORKFLOW-TECHNICAL-ANALYSIS":
        raise ValueError("facts_only requires technical analysis")
    stages = templates["workflows"][operational_workflow]["stages"]
    if workflow == "WORKFLOW-FRAMEWORK-MIGRATION":
        batches = declared.get("migration_batches", [])
        allowlist = declared.get("allowed_files", [])
        if allowlist and any(not any(fnmatch.fnmatchcase(file, mask) for mask in allowlist)
                             for batch in batches for file in batch["target_files"]):
            raise PermissionError("migration_batch_outside_plan")
        stages = expand_migration(stages, batches)
    elif declared.get("migration_batches"):
        raise ValueError("batches require framework migration")
    rank = PROFILES.index(profile)
    selected, omitted = [], []
    gated = False
    kind = resolved["kind"]
    for stage in stages:
        bound = {**resolved, "target_files": stage["batch"]["target_files"]} if stage.get("batch") else resolved
        graph = requirement(stage, bound, workflow)
        if graph and graph["mode"] in DELTA_MODES:
            graph["workflow"] = workflow
            if stage.get("batch"):
                graph["batch_id"] = stage["batch"]["id"]
                graph["allowed_files"] = stage["batch"]["target_files"]
                if graph.get("affected_projects"):
                    graph["affected_projects"] = {name: {**bounds, "allowed_files": graph["allowed_files"]}
                                                 for name, bounds in graph["affected_projects"].items()}
        if graph and workflow_trace_id:
            graph["workflow_trace_id"] = workflow_trace_id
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
        entry = {"step_id": stage["nome"], "nome": stage["nome"], "agent": stage["agent"], "gate": gate, **({"mutates": True} if stage.get("mutates") else {})}
        entry.update({key: stage[key] for key in ("condicao", "alternativas") if key in stage})
        if stage.get("batch"):
            entry["migration_batch"] = stage["batch"]
        if graph:
            if previous_pipeline and graph.get("affected_projects"):
                initial = next((item["graph_requirement"].get("federation_start") for item in previous_pipeline["etapas"]
                                if item.get("step_id") == entry["step_id"] and item.get("graph_requirement")), None)
                if initial is not None:
                    graph["federation_start"] = initial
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
    if locking and kind == "cross_repo" and any(
        graph["mode"] in DELTA_MODES and graph["level"] == "required"
        and not graph.get("affected_projects") for graph in requirements
    ):
        raise PermissionError("federated_delta_scope_required")
    if locking and any(graph["mode"] in DELTA_MODES and graph["level"] == "required"
                       and graph.get("comparison_scope") != "release" and (
                           not graph.get("project") or not graph.get("affected_projects") and (
                               not graph.get("baseline") or not graph.get("allowed_files"))

                           or workflow_trace_id and not graph.get("plan_ref")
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
                "etapas": selected, "operational_workflow": operational_workflow, "verified_impacts": sorted(set(impacts)),
                **({"workflow_trace_id": workflow_trace_id} if workflow_trace_id else {})}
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


def prepare_baselines(root, pipeline, *, roots=(), stage=None, receipt=False):
    requirements = [item["graph_requirement"] for item in pipeline["etapas"]
                    if item.get("graph_requirement", {}).get("mode") in DELTA_MODES
                    and item["graph_requirement"]["level"] == "required"
                    and item["graph_requirement"].get("comparison_scope") != "release"]
    if not requirements:
        return
    try:
        provider = load_evidence_provider(root)
    except ImportError as error:
        raise PermissionError("graph_evidence_unavailable") from error
    checked = set()
    checkpoints = {}
    try:
        for requirement in requirements:
            batch = requirement.get("batch_id")
            if batch and (stage is None or stage.get("migration_batch", {}).get("id") != batch):
                continue
            members = requirement.get("affected_projects")
            if members:
                key = (requirement["project"], tuple(requirement.get("federated_endpoints", [])))
                if not requirement.get("federation_start"):
                    if key not in checkpoints:
                        checkpoints[key] = provider.federation_checkpoint(root, key[0], roots, key[1])
                    requirement["federation_start"] = checkpoints[key]
                if not set(members) <= set(requirement["federation_start"]):
                    raise PermissionError("graph_federated_project_not_authorized")
            for project, scope in (members or {requirement["project"]: requirement}).items():
                expected = {**requirement, **scope, "project": project}
                if not expected.get("workflow_trace_id") or not expected.get("plan_ref"):
                    raise PermissionError("graph_baseline_or_allowlist_missing")
                key = (project, expected["baseline"], expected["workflow_trace_id"], expected["plan_ref"],
                       batch, tuple(sorted(expected.get("allowed_files", []))))
                if key in checked:
                    continue
                snapshot, context = (provider.snapshot_state(root, project, roots) if batch else
                                     provider.published_snapshot(root, project, roots, allow_worktree=True))
                pin = provider.baseline_database(root, context, snapshot, expected)
                if batch and stage.get("mutates") and not receipt and not provider.batch_pin_current(root, context, snapshot, expected, pin):
                    raise PermissionError("graph_batch_baseline_not_current")
                if batch and receipt:
                    paths = provider.changed_paths(context[1], expected["baseline"], snapshot, pin, expected)
                    if not set(paths) <= set(expected["allowed_files"]):
                        raise PermissionError("migration_batch_outside_plan")
                checked.add(key)
    except PermissionError:
        raise
    except provider.EvidenceUnavailable as error:
        raise PermissionError(str(error).lower()) from error
    except (OSError, KeyError, TypeError, ValueError, provider.KnowledgeRefreshError, provider.OverlayError) as error:
        raise PermissionError("graph_baseline_unavailable") from error


def load_evidence_provider(root):
    location = str(root.resolve())
    if location not in sys.path:
        sys.path.insert(0, location)
    from tools.bootstrap import graph_evidence

    return graph_evidence


GRAPH_CONTEXT_BUDGET = 4800
GRAPH_EVIDENCE_PAGE_SIZE = 2048
GRAPH_CONSUMERS = {"@debugger", "@arch-advisor", "@agent-auditor", "@code-review"}


def graph_dispatch_context(pipeline, completed, stage, trace, budget=GRAPH_CONTEXT_BUDGET):
    """Project accepted data only. A later mutation makes earlier snapshots historical."""
    identity = stage.get("step_id")
    if not identity or identity in completed:
        return None, {}
    earlier = [item for item in pipeline["etapas"] if item["n"] < stage["n"]]
    last_mutation = max((item["n"] for item in earlier
                         if item.get("mutates") and completed.get(item.get("step_id"), {}).get("agent")), default=0)
    consumers = {stage["agent"], *stage.get("alternativas", [])} & GRAPH_CONSUMERS
    review = "@code-review" in consumers
    entries = []
    seen = set()
    for item in reversed(earlier):
        receipt = completed.get(item.get("step_id"), {})
        value = receipt.get("claim")
        policy = item.get("graph_requirement") or {}
        for claim in value if isinstance(value, list) else [value]:
            if not isinstance(claim, dict):
                continue
            eid, scope = claim.get("evidence_id"), claim.get("scope", {})
            project, mode = scope.get("project"), claim.get("mode")
            projects = policy.get("affected_projects") or {policy.get("project")}
            if not eid or eid in seen or scope.get("workflow_trace_id") != trace or project not in projects:
                continue
            seen.add(eid)
            historical = item.get("historical", False) or item["n"] < last_mutation
            inconclusive = claim.get("status") == "partial" or (
                receipt.get("inconclusive", False) and not claim.get("status"))
            summary = {
                "evidence_id": eid, "step_id": item["step_id"], "project": project, "mode": mode,
                "historical": historical, "inconclusive": inconclusive,
                "snapshot": claim.get("snapshot"), "coverage": claim.get("coverage"),
                "provenance": claim.get("provenance"), "ref": claim.get("evidence_ref"),
                "facts": claim.get("facts"),
            }
            entries.append((summary, claim, policy.get("level") == "required"))

    entries.sort(key=lambda entry: (
        entry[0]["inconclusive"], not entry[2], (entry[0]["mode"] in DELTA_MODES) != review,
        entry[0]["historical"],
    ))
    context = {"required_evidence_ids": [], "evidence": []}
    selected, groups = {}, set()
    remaining = budget - len(json.dumps(context, ensure_ascii=True))
    for summary, claim, required_source in entries:
        eid = summary["evidence_id"]
        group = (summary["project"], summary["mode"])
        required = (consumers and required_source and not summary["inconclusive"]
                    and group not in groups and (summary["mode"] not in DELTA_MODES or not summary["historical"]))
        if required:
            groups.add(group)
            context["required_evidence_ids"].append(eid)
        base = {key: summary[key] for key in ("evidence_id", "step_id", "project", "mode", "historical", "inconclusive")}
        base["truncated"] = True
        reserve = len(json.dumps(base, ensure_ascii=True)) + len(eid) + 8
        if reserve > remaining:
            if required:
                return {"step_id": identity, "reasonCode": "graph_context_budget_exceeded"}, {}
            continue
        # Reserve capacity for the metadata of subsequent relevant entries.
        limit = max(reserve, remaining // max(1, min(len(entries) - len(selected), 8)))
        full_size = len(json.dumps(summary, ensure_ascii=True)) + len(eid) + 8
        if full_size > limit:
            for key in ("ref", "snapshot", "coverage", "provenance"):
                candidate = {**base, key: summary[key]}
                if len(json.dumps(candidate, ensure_ascii=True)) + len(eid) + 8 <= limit:
                    base = candidate
            facts = summary["facts"]
            for key, value in facts.items() if isinstance(facts, dict) else []:
                candidate = {**base, "facts": {**base.get("facts", {}), key: value}}
                if len(json.dumps(candidate, ensure_ascii=True)) + len(eid) + 8 <= limit:
                    base = candidate
            summary = base
        remaining -= len(json.dumps(summary, ensure_ascii=True)) + len(eid) + 8
        context["evidence"].append(summary)
        selected[eid] = claim
    return {"step_id": identity, "n": stage["n"], "agent": stage["agent"],
            "gate": stage.get("gate"), "alternativas": stage.get("alternativas", []), "structural_context": context}, selected


def graph_evidence_page(selected, evidence_id, offset):
    claim = selected.get(evidence_id)
    if claim is None:
        return {"reasonCode": "graph_evidence_not_dispatched"}
    payload = json.dumps(claim, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    if type(offset) is not int or not 0 <= offset < len(payload):
        return {"reasonCode": "graph_evidence_offset_invalid"}
    end = offset + GRAPH_EVIDENCE_PAGE_SIZE
    return {"evidence_id": evidence_id, "offset": offset, "json_fragment": payload[offset:end],
            "next_offset": end if end < len(payload) else None}


def validate_step(root, pipeline, receipts, number, agent, delta, verify=None, completed=None, *,
                  trusted_collector=False, preflight=False):
    from contextlib import nullcontext

    provider = None
    if verify is None:
        try:
            provider = load_evidence_provider(root)
        except ImportError:
            pass
    budget = provider.verification_budget() if provider is not None else nullcontext()
    with budget:
        return _validate_step(root, pipeline, receipts, number, agent, delta, verify, completed,
                              trusted_collector, preflight)


def _validate_step(root, pipeline, receipts, number, agent, delta, verify, completed, trusted_collector, preflight):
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

    if not trusted_collector and completed is not None:
        trace = pipeline.get("workflow_trace_id")
        dispatch, _ = graph_dispatch_context(pipeline, completed, stage, trace)
        if dispatch and dispatch.get("reasonCode"):
            return {"reasonCode": dispatch["reasonCode"]}
        required = (dispatch or {}).get("structural_context", {}).get("required_evidence_ids", [])
        selected = {item["evidence_id"] for item in (dispatch or {}).get("structural_context", {}).get("evidence", [])}
        ack = delta.get("consumed_graph_evidence_ids", [])
        if (not isinstance(ack, list) or len(ack) > 64 or any(not isinstance(eid, str) or eid not in selected for eid in ack)
                or len(set(ack)) != len(ack)):
            return {"reasonCode": "graph_evidence_ack_invalid"}
        if not preflight and not set(required).issubset(ack):
            return {"reasonCode": "graph_evidence_ack_required"}

    snapshots = {}

    def check_one(claim, requirement):
        if verify is not None:
            return verify(root, claim, requirement)
        try:
            provider = load_evidence_provider(root)
        except ImportError:
            return "graph_evidence_unavailable"
        return provider.verify(root, claim, requirement, snapshots=snapshots)

    def check(claim, requirement):
        members = requirement.get("affected_projects")
        if members:
            claims = claim if isinstance(claim, list) else [claim]
            if len(claims) != len(members):
                return "graph_evidence_required"
            for part, name in zip(claims, sorted(members)):
                verdict = check_one(part, {**requirement, **members[name], "project": name,
                                           "origin_project": requirement["project"]})
                if verdict != "allowed":
                    return verdict
            return "allowed"
        modes = requirement.get("modes", [requirement["mode"]])
        claims = claim if isinstance(claim, list) else [claim]
        if len(claims) != len(modes):
            return "graph_evidence_required"
        inconclusive = False
        for part, mode in zip(claims, modes):
            verdict = check_one(part, {**requirement, "mode": mode})
            if verdict == "graph_attempt_verified" and requirement.get("allow_inconclusive"):
                inconclusive = True
            elif verdict != "allowed":
                return verdict
        return "graph_attempt_verified" if inconclusive else "allowed"

    if stage.get("requires_scope_reassessment"):
        return {"reasonCode": "structural_reassessment_required"}
    expected = stage.get("graph_requirement")
    if stage.get("mutates") and stage.get("migration_batch") and verify is None:
        try:
            prepare_baselines(root, pipeline, stage=stage, receipt=True)
        except PermissionError as error:
            return {"reasonCode": str(error)}
    first_mutation = next((item["n"] for item in stages if item["gate"] == "human_explicit"), len(stages) + 1)
    for prerequisite in prior:
        policy = prerequisite["graph_requirement"]
        trusted = (completed or {}).get(identity(prerequisite), {})
        if trusted.get("inconclusive"):
            if stage.get("mutates") or stage["nome"] not in policy.get("read_only_contingency", []):
                return {"reasonCode": "graph_evidence_inconclusive"}
            continue
        changed_after = any(item.get("mutates") and prerequisite["n"] < item["n"] <= number for item in stages)
        if number < first_mutation or policy["mode"] in DELTA_MODES and not changed_after:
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
    if expected["mode"] in DELTA_MODES and not expected.get("affected_projects") and (
        not expected.get("baseline") or expected.get("comparison_scope") != "release"
        and not expected.get("allowed_files")
    ):
        return {"reasonCode": "graph_baseline_or_allowlist_missing"}
    claims = claim if isinstance(claim, list) else [claim]
    if verify is None and any(isinstance(item, str) for item in claims):
        try:
            provider = load_evidence_provider(root)
            resolved = [provider.open_claim(root, item) if isinstance(item, str) else item for item in claims]
            claim = resolved if isinstance(claim, list) else resolved[0]
        except (ImportError, OSError, TypeError, ValueError):
            return {"reasonCode": "graph_evidence_unavailable"}
    attempt = bool(expected.get("read_only_contingency"))
    verdict = check(claim, {**expected, "replay": not trusted_collector, "allow_inconclusive": attempt})
    if attempt and verdict == "graph_attempt_verified":
        return {"reasonCode": "allowed", "claim": claim, "inconclusive": True}
    return {"reasonCode": verdict, **({"claim": claim} if verdict == "allowed" else {})}


def main():
    try:
        request = json.load(sys.stdin)
        if request.get("action") == "validate_step":
            result = validate_step(Path.cwd(), request["pipeline"], request["receipts"], request["number"],
                                   request["agent"], request["delta"], completed=request.get("completed"))
        elif request.get("action") == "dispatch_context":
            dispatch, selected = graph_dispatch_context(
                request["pipeline"], request["completed"], request["stage"], request.get("trace"),
            )
            if "evidence_id" in request:
                result = graph_evidence_page(selected, request["evidence_id"], request["offset"])
            else:
                result = {"next_dispatch": dispatch}
        else:
            result = compile_pipeline(request["templates"], request["workflow"], request["profile"],
                                      request["impacts"], request.get("scope"),
                                      previous_scope=request.get("previous_scope"), locked=request.get("locked", False),
                                      locking=request.get("locking", False),
                                      completed=request.get("completed"), previous_pipeline=request.get("previous_pipeline"),
                                      workflow_trace_id=request.get("workflow_trace_id"))
            if request.get("preflight"):
                done = result["completed"]
                pipeline = result["pipeline"]
                pending = next((step for step in pipeline["etapas"] if step["step_id"] not in done), None)
                prepare_baselines(Path.cwd(), pipeline, stage=pending)
    except PermissionError as error:
        result = {"pipeline": None, "pipeline_error": str(error)}
    except (KeyError, TypeError, ValueError):
        result = {"pipeline": None, "pipeline_error": "graph_policy_invalid"}
    print(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
