"""Compile the existing workflow templates using the current risk assessment."""

from __future__ import annotations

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


def validate_scope(scope):
    if not isinstance(scope, dict) or set(scope) - {"kind", "project", "symbols", "baseline", "allowed_files"}:
        raise ValueError("invalid structural scope")
    kind = scope.get("kind")
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError("unknown structural scope")
    fields = (("project", PROJECT), ("baseline", SHA))
    for key, pattern in fields:
        if key in scope and (not isinstance(scope[key], str) or not pattern.fullmatch(scope[key])):
            raise ValueError("invalid structural scope field")
    for key, pattern in (("symbols", SYMBOL), ("allowed_files", PATH)):
        values = scope.get(key, [])
        if (not isinstance(values, list) or len(values) > 64 or not all(
            isinstance(value, str) and pattern.fullmatch(value) and not value.startswith(("/", "-"))
            and ".." not in value.split("/") for value in values
        )):
            raise ValueError("invalid structural scope list")


def requirement(stage, scope, profile):
    if not stage.get("graph_mode"):
        return None
    kind = scope["kind"]
    rules = stage.get("graph_when", "code")
    if rules == "always" or (rules == "code" and kind in STRUCTURAL) or (
        rules == "target" and kind in STRUCTURAL and scope.get("symbols")
    ) or (rules == "structural" and kind in {"structural", "cross_repo"}):
        mode = stage["graph_mode"]
        if kind == "cross_repo" and mode in {"context_grounding", "impact_analysis", "architecture_analysis"}:
            mode = "cross_repo"
        elif mode in {"context_grounding", "impact_analysis"} and not scope.get("symbols"):
            mode = "architecture_analysis"
        level = "optional" if kind == "local" and profile == "FAST" and rules != "always" else "required"
        fields = ("project", "baseline", "allowed_files") if mode in {"structural_delta", "migration_validation"} else (
            "project", "symbols"
        )
        return {"level": level, "mode": mode, **{key: scope[key] for key in fields if key in scope}}
    return None


def compile_pipeline(templates, workflow, profile, impacts, scope):
    validate_scope(scope)
    stages = templates["workflows"][workflow]["stages"]
    rank = PROFILES.index(profile)
    selected, omitted = [], []
    gated = False
    for stage in stages:
        if stage.get("min_profile") and rank < PROFILES.index(stage["min_profile"]):
            continue
        if stage.get("impacts") and not set(impacts).intersection(stage["impacts"]):
            continue
        graph = requirement(stage, scope, profile)
        if stage.get("graph_mode") and graph is None:
            omitted.append({"nome": stage["nome"], "reason": "graph_not_applicable", "scope_kind": scope["kind"]})
            continue
        gate = "human_explicit" if stage.get("mutates") and not gated else "none"
        gated = gated or bool(stage.get("mutates"))
        entry = {"n": len(selected) + 1, "nome": stage["nome"], "agent": stage["agent"], "gate": gate}
        entry.update({key: stage[key] for key in ("condicao", "alternativas") if key in stage})
        if graph:
            entry["graph_requirement"] = graph
        selected.append(entry)
    return {"pipeline": {"template_version": templates["version"],
                         "ordem_execucao": [entry["n"] for entry in selected], "etapas": selected},
            "graph_skips": omitted}


GRAPH_SKIPS = {"unsupported_capability", "graph_unavailable", "no_identifiable_symbol", "scope_not_applicable"}


def validate_step(root, pipeline, receipts, number, agent, delta, verify=None):
    """Evaluate the structural portion of the same IDE/headless receipt contract."""
    if not isinstance(pipeline, dict) or not isinstance(pipeline.get("etapas"), list):
        return {"reasonCode": "graph_policy_unavailable"}
    stages = pipeline["etapas"]
    stage = next((stage for stage in stages if stage["n"] == number), None)
    if not stage or agent not in [stage["agent"], *stage.get("alternativas", [])]:
        return {"reasonCode": "receipt_dispatch_mismatch"}
    prior = next((item for item in reversed(stages) if item["n"] < number
                  and item.get("graph_requirement", {}).get("level") == "required"), None)
    if prior and str(prior["n"]) not in receipts:
        return {"reasonCode": "graph_prerequisite_missing"}

    def check(claim, requirement):
        if verify is not None:
            return verify(root, claim, requirement)
        sys.path.insert(0, str(root))
        try:
            from tools.bootstrap.graph_evidence import verify as checker
        except ImportError:
            return "graph_evidence_unavailable"
        return checker(root, claim, requirement)

    expected = stage.get("graph_requirement")
    if not expected:
        first_mutation = next((item["n"] for item in stages if item["gate"] == "human_explicit"), len(stages) + 1)
        if prior and (number <= first_mutation or prior["graph_requirement"]["mode"] in {
            "structural_delta", "migration_validation",
        }):
            return {"reasonCode": check(receipts[str(prior["n"])], prior["graph_requirement"])}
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
    verdict = check(claim, {**expected, "replay": True})
    return {"reasonCode": verdict, **({"claim": claim} if verdict == "allowed" else {})}


def main():
    try:
        request = json.load(sys.stdin)
        if request.get("action") == "validate_step":
            result = validate_step(Path.cwd(), request["pipeline"], request["receipts"], request["number"],
                                   request["agent"], request["delta"])
        else:
            result = compile_pipeline(request["templates"], request["workflow"], request["profile"],
                                      request["impacts"], request["scope"])
    except (KeyError, TypeError, ValueError):
        result = {"pipeline": None, "pipeline_error": "graph_policy_invalid"}
    print(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
