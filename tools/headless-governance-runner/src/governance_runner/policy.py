"""Deterministic governance decisions over facts verified by host adapters."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class GovernanceDecision:
    allowed: bool
    reason_code: str
    policy_id: str
    required_gate: str | None = None
    scope: str | None = None
    evidence: tuple[str, ...] = ()


def decide_operation(
    *,
    capability_available: bool = True,
    adapter_available: bool = True,
    mutates: bool = False,
    read_only: bool = False,
    plan_required: bool = False,
    plan_approved: bool = False,
    scope: str | None = None,
) -> GovernanceDecision:
    if not adapter_available:
        return GovernanceDecision(False, "adapter_unavailable", "host_capability", scope=scope)
    if not capability_available:
        return GovernanceDecision(False, "capability_unavailable", "host_capability", scope=scope)
    if mutates and read_only:
        return GovernanceDecision(False, "read_only", "R-025", scope=scope)
    if mutates and plan_required and not plan_approved:
        return GovernanceDecision(False, "plan_required", "R-064", required_gate="approved_plan", scope=scope)

    evidence = ("approved_plan_verified",) if mutates and plan_required else ()
    return GovernanceDecision(True, "allowed", "operation", scope=scope, evidence=evidence)


def decide_path_scope(
    *, contained: bool, in_allowed_files: bool = True, scope: str | None = None
) -> GovernanceDecision:
    if not contained:
        return GovernanceDecision(False, "path_outside_scope", "R-043", scope=scope)
    if not in_allowed_files:
        return GovernanceDecision(False, "outside_allowed_files", "R-064", scope=scope)
    return GovernanceDecision(True, "allowed", "path_scope", scope=scope, evidence=("scope_verified",))


def decide_handoff(
    *,
    actor: str | None,
    claimed_emitter: str | None,
    requested_target: str,
    payload_target: str,
    allowed_targets: Collection[str],
) -> GovernanceDecision:
    if not actor or actor != claimed_emitter:
        return GovernanceDecision(False, "handoff_identity_mismatch", "R-062")
    if not requested_target or requested_target != payload_target or requested_target not in allowed_targets:
        return GovernanceDecision(False, "handoff_target_not_allowed", "R-037")
    return GovernanceDecision(True, "allowed", "handoff", evidence=("actor_and_route_verified",))


def decide_checkpoint(*, expected_project: str | None, actual_project: str | None) -> GovernanceDecision:
    if not expected_project or expected_project != actual_project:
        return GovernanceDecision(False, "checkpoint_project_mismatch", "R-043", required_gate="checkpoint")
    return GovernanceDecision(True, "allowed", "checkpoint", evidence=("project_verified",))


def decide_approval(
    *,
    scope_matches: bool,
    expires_at: datetime | None,
    now: datetime,
    consumed: bool = False,
    granted: bool = True,
    scope: str | None = None,
) -> GovernanceDecision:
    gate = "human_approval"
    if not granted:
        return GovernanceDecision(False, "approval_denied", "R-064", gate, scope)
    if not scope_matches:
        return GovernanceDecision(False, "approval_scope_changed", "R-064", gate, scope)
    if consumed:
        return GovernanceDecision(False, "approval_reused", "R-064", gate, scope)
    if expires_at is None or expires_at.utcoffset() is None or now.utcoffset() is None:
        return GovernanceDecision(False, "approval_missing", "R-064", gate, scope)
    if now >= expires_at:
        return GovernanceDecision(False, "approval_expired", "R-064", gate, scope)
    return GovernanceDecision(
        True, "allowed", "R-064", scope=scope, evidence=("approval_scope_and_lifetime_verified",)
    )
