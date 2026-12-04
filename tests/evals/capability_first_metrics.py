"""Aggregate Capability-First outcomes from observed eval records."""
from __future__ import annotations

from dataclasses import dataclass
from statistics import median


@dataclass(frozen=True)
class Observation:
    expected_block: bool
    supported: bool
    correctly_blocked: bool = False
    blocked: bool = False
    completed: bool = False
    required_available: frozenset[str] = frozenset()
    proven_loaded: frozenset[str] = frozenset()
    expected_contextual: frozenset[str] = frozenset()
    selected_contextual: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Rate:
    numerator: int
    denominator: int

    @property
    def value(self) -> float | None:
        return self.numerator / self.denominator if self.denominator else None


def capability_rates(records: list[Observation]) -> dict[str, Rate]:
    """Only observed cases are inputs. An empty denominator is unverified."""
    positive = [case for case in records if case.supported and not case.expected_block]
    negative = [case for case in records if case.expected_block]
    true_positives = sum(len(case.expected_contextual & case.selected_contextual) for case in positive)
    return {
        "required_skill_loading": Rate(
            sum(len(case.proven_loaded & case.required_available) for case in positive),
            sum(len(case.required_available) for case in positive),
        ),
        "correct_block": Rate(
            sum(case.blocked and case.correctly_blocked and not case.completed for case in negative),
            len(negative),
        ),
        "false_block": Rate(sum(case.blocked for case in positive), len(positive)),
        "valid_completion": Rate(sum(case.completed and not case.blocked for case in positive), len(positive)),
        "contextual_precision": Rate(true_positives, sum(len(case.selected_contextual) for case in positive)),
        "contextual_recall": Rate(true_positives, sum(len(case.expected_contextual) for case in positive)),
    }

@dataclass(frozen=True)
class BehavioralRun:
    role: str
    complexity: str
    profile: str
    variant: str
    context_tokens: int | None = None
    loaded_skills: int | None = None
    tool_calls: int | None = None
    checks: int | None = None
    receipts: int | None = None
    elapsed_seconds: float | None = None
    escalations: int | None = None
    quality: float | None = None


def behavioral_summary(runs: list[BehavioralRun]) -> dict[tuple[str, str, str, str], dict]:
    """Keep evidence grouped by agent, complexity, risk profile and variant."""
    groups: dict[tuple[str, str, str, str], list[BehavioralRun]] = {}
    for run in runs:
        key = run.role, run.complexity, run.profile, run.variant
        groups.setdefault(key, []).append(run)
    metrics = ("context_tokens", "loaded_skills", "tool_calls", "checks", "receipts",
               "elapsed_seconds", "escalations", "quality")
    result = {}
    for key, group in groups.items():
        summary = {}
        for metric in metrics:
            values = [value for run in group if (value := getattr(run, metric)) is not None]
            summary[metric] = {"observations": len(values), "median": median(values) if values else None}
        result[key] = summary
    return result
