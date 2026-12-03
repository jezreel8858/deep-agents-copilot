"""Aggregate Capability-First outcomes from observed eval records."""
from __future__ import annotations

from dataclasses import dataclass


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
