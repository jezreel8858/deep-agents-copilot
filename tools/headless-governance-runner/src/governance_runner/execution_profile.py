"""Política de profundidade proporcional ao risco, sem autoridade para executar efeitos.

O perfil orienta a montagem do pipeline pelo router; não aprova plano, escopo ou escrita.
"""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass, fields, replace
from enum import StrEnum
from typing import Final


POLICY_VERSION: Final = "2"


class ExecutionProfile(StrEnum):
    FAST = "FAST"
    STANDARD = "STANDARD"
    STRICT = "STRICT"


class RiskLevel(StrEnum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"
    UNKNOWN = "UNKNOWN"


class AssessmentStatus(StrEnum):
    CONFIRMED = "CONFIRMED"
    PROVISIONAL = "PROVISIONAL"


class Impact(StrEnum):
    SECURITY = "SECURITY"
    SENSITIVE_DATA = "SENSITIVE_DATA"
    DATA_INTEGRITY = "DATA_INTEGRITY"
    SCHEMA_MIGRATION = "SCHEMA_MIGRATION"
    PUBLIC_CONTRACT_BREAK = "PUBLIC_CONTRACT_BREAK"
    TRANSACTIONS_OR_CONCURRENCY = "TRANSACTIONS_OR_CONCURRENCY"
    CRITICAL_BUSINESS_RULE = "CRITICAL_BUSINESS_RULE"
    PRODUCTION_OPERATIONS = "PRODUCTION_OPERATIONS"
    GOVERNANCE_CONTROLS = "GOVERNANCE_CONTROLS"
    MAJOR_MIGRATION = "MAJOR_MIGRATION"
    HIGH_BLAST_RADIUS = "HIGH_BLAST_RADIUS"
    DESTRUCTIVE_OPERATION = "DESTRUCTIVE_OPERATION"
    CRITICAL_INCIDENT = "CRITICAL_INCIDENT"


_CRITICAL = frozenset({Impact.DESTRUCTIVE_OPERATION, Impact.CRITICAL_INCIDENT})
_PROFILE_BY_RISK = {
    RiskLevel.LOW: ExecutionProfile.FAST,
    RiskLevel.MODERATE: ExecutionProfile.STANDARD,
    RiskLevel.HIGH: ExecutionProfile.STRICT,
    RiskLevel.CRITICAL: ExecutionProfile.STRICT,
    RiskLevel.UNKNOWN: ExecutionProfile.STRICT,
}
_PROFILE_ORDER = tuple(ExecutionProfile)
_CONFIRMED_RISK_ORDER = tuple(risk for risk in RiskLevel if risk is not RiskLevel.UNKNOWN)


@dataclass(frozen=True, slots=True)
class RiskEvidence:
    """Fatos do host, nunca extraídos de alegações de perfil em texto ou handoff.

    `impacts=None` significa não avaliado; uma coleção vazia significa que
    o host avaliou os gatilhos no escopo e não encontrou nenhum. `light_eligible`
    é o resultado da verificação existente de tier, não a aprovação de um plano.
    """

    mutates: bool | None = None
    scope_verified: bool | None = None
    impacts: frozenset[Impact] | None = None
    high_confidence: bool | None = None
    light_eligible: bool | None = None
    docs_exemption_verified: bool | None = None
    conflicting: bool = False
    scope_drift: bool = False


@dataclass(frozen=True, slots=True)
class RiskAssessment:
    """Decisão descritiva: não substitui plano, escopo ou autorização do host."""

    execution_profile: ExecutionProfile
    risk_level: RiskLevel
    assessment_status: AssessmentStatus
    reason_codes: tuple[str, ...]
    requested_profile: ExecutionProfile | None = None
    policy_version: str = POLICY_VERSION
    # Estado interno da operação, não um recibo nem prova de autorização.
    confirmed_floor: RiskLevel | None = None

    def telemetry_attributes(self) -> dict[str, str]:
        """Exporta apenas valores de cardinalidade limitada, sem evidência bruta."""
        return {
            "governance.execution.profile": self.execution_profile.value,
            "governance.risk.level": self.risk_level.value,
            "governance.risk.assessment_status": self.assessment_status.value,
            "governance.risk.reason_codes": ",".join(self.reason_codes),
            "governance.policy.version": self.policy_version,
        }


def _evidence_valid(evidence: RiskEvidence) -> bool:
    signals = (
        evidence.mutates, evidence.scope_verified, evidence.high_confidence,
        evidence.light_eligible, evidence.docs_exemption_verified,
    )
    impacts = evidence.impacts
    return (
        all(value is None or type(value) is bool for value in signals)
        and type(evidence.conflicting) is bool
        and type(evidence.scope_drift) is bool
        and (impacts is None or (
            isinstance(impacts, frozenset) and all(isinstance(item, Impact) for item in impacts)
        ))
        and not (evidence.mutates is False and (
            evidence.light_eligible is True or evidence.docs_exemption_verified is True
        ))
    )


def _classify(evidence: RiskEvidence) -> tuple[RiskLevel, AssessmentStatus, tuple[str, ...]]:
    confirmed, provisional = AssessmentStatus.CONFIRMED, AssessmentStatus.PROVISIONAL
    if not isinstance(evidence, RiskEvidence) or not _evidence_valid(evidence):
        return RiskLevel.UNKNOWN, provisional, ("INVALID_EVIDENCE",)
    if evidence.impacts:
        level = RiskLevel.CRITICAL if evidence.impacts & _CRITICAL else RiskLevel.HIGH
        reasons = tuple(sorted(impact.value for impact in evidence.impacts))
        if evidence.scope_drift:
            reasons += ("SCOPE_DRIFT",)
        if evidence.conflicting:
            return level, provisional, (*reasons, "CONFLICTING_EVIDENCE")
        # O impacto já fixa o nível; escopo ou confiança não verificados só rebaixam o status.
        if (evidence.mutates is None or evidence.scope_verified is not True
                or evidence.high_confidence is not True):
            return level, provisional, (*reasons, "UNVERIFIED_EVIDENCE")
        return level, confirmed, reasons
    if evidence.scope_drift or evidence.conflicting:
        reason = "SCOPE_DRIFT" if evidence.scope_drift else "CONFLICTING_EVIDENCE"
        return RiskLevel.UNKNOWN, provisional, (reason,)
    if (evidence.mutates is None or evidence.scope_verified is not True
            or evidence.high_confidence is not True or evidence.impacts is None):
        return RiskLevel.UNKNOWN, provisional, ("INSUFFICIENT_EVIDENCE",)
    if not evidence.mutates:
        return RiskLevel.LOW, confirmed, ("VERIFIED_READ_ONLY",)
    if evidence.docs_exemption_verified is True:
        return RiskLevel.LOW, confirmed, ("VERIFIED_DOCS_EXEMPTION",)
    if evidence.light_eligible is True:
        return RiskLevel.LOW, confirmed, ("VERIFIED_LIGHT_ELIGIBILITY",)
    return RiskLevel.MODERATE, confirmed, ("BOUNDED_MUTATION",)


def assess_execution(
    evidence: RiskEvidence,
    *,
    requested_profile: ExecutionProfile | None = None,
) -> RiskAssessment:
    """Classifica os fatos verificados sem dispensar nem aprovar controles."""
    risk, status, reasons = _classify(evidence)
    profile = _PROFILE_BY_RISK[risk]
    if requested_profile is not None and not isinstance(requested_profile, ExecutionProfile):
        return RiskAssessment(
            ExecutionProfile.STRICT, risk, status, (*reasons, "INVALID_PREFERENCE")
        )
    if requested_profile is not None:
        difference = _PROFILE_ORDER.index(requested_profile) - _PROFILE_ORDER.index(profile)
        if difference > 0:
            profile = requested_profile
            reasons += ("REQUESTED_HIGHER_ASSURANCE",)
        elif difference < 0:
            reasons += ("REQUESTED_PROFILE_BELOW_MINIMUM",)
    return RiskAssessment(profile, risk, status, reasons, requested_profile)


def reassess_execution(
    previous: RiskAssessment,
    evidence: RiskEvidence,
    *,
    operation_locked: bool,
) -> RiskAssessment:
    """Reavalia a mesma operação; preserva o maior risco conhecido após o lock.

    O host fornece estado interno e informa se já aprovou ou iniciou a operação.
    Uma redefinição de escopo é outra operação, não uma redução deste histórico.
    """
    if previous.policy_version != POLICY_VERSION:
        return RiskAssessment(ExecutionProfile.STRICT, RiskLevel.UNKNOWN,
                              AssessmentStatus.PROVISIONAL, ("POLICY_VERSION_MISMATCH",))
    current = assess_execution(evidence, requested_profile=previous.requested_profile)
    floor = previous.confirmed_floor
    if not operation_locked and floor is None:
        return current
    # Nível conhecido (confirmado ou fixado por impacto declarado) vira piso; UNKNOWN não.
    if previous.risk_level is not RiskLevel.UNKNOWN:
        floor = _max_confirmed(floor, previous.risk_level)
    if current.risk_level is not RiskLevel.UNKNOWN:
        floor = _max_confirmed(floor, current.risk_level)
    if floor is None:
        return current
    minimum = _PROFILE_BY_RISK[floor]
    profile = max(minimum, current.execution_profile, key=_PROFILE_ORDER.index)
    if current.risk_level is not RiskLevel.UNKNOWN and floor is not current.risk_level:
        if _CONFIRMED_RISK_ORDER.index(floor) > _CONFIRMED_RISK_ORDER.index(current.risk_level):
            return replace(
                current, execution_profile=profile, risk_level=floor, confirmed_floor=floor,
                reason_codes=(*current.reason_codes, "CONFIRMED_RISK_FLOOR"),
            )
    return replace(current, execution_profile=profile, confirmed_floor=floor)


def _max_confirmed(previous: RiskLevel | None, current: RiskLevel) -> RiskLevel:
    if previous is None:
        return current
    return max(previous, current, key=_CONFIRMED_RISK_ORDER.index)


def _decode_evidence(payload: object) -> RiskEvidence:
    if not isinstance(payload, dict) or set(payload) - {field.name for field in fields(RiskEvidence)}:
        raise ValueError("Campos de evidência inválidos")
    data = dict(payload)
    impacts = data.get("impacts")
    if impacts is not None:
        if not isinstance(impacts, list) or not all(isinstance(item, str) for item in impacts):
            raise ValueError("Impactos devem ser uma lista de códigos")
        data["impacts"] = frozenset(Impact(item) for item in impacts)
    return RiskEvidence(**data)


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("Campos de evidência duplicados")
    return data


_ENVELOPE_FIELDS: Final = frozenset({"evidence", "previous", "operation_locked"})


def _decode_assessment(payload: object) -> RiskAssessment:
    """Reconstrói a avaliação anterior emitida por esta CLI, sem aceitar campos extras."""
    names = {field.name for field in fields(RiskAssessment)}
    if not isinstance(payload, dict) or set(payload) != names:
        raise ValueError("Avaliação anterior inválida")
    reasons = payload["reason_codes"]
    if not isinstance(reasons, list) or not all(isinstance(item, str) for item in reasons):
        raise ValueError("Códigos de motivo inválidos")
    if not isinstance(payload["policy_version"], str):
        raise ValueError("Versão de política inválida")
    optional = {
        key: None if payload[key] is None else enum(payload[key])
        for key, enum in (("requested_profile", ExecutionProfile), ("confirmed_floor", RiskLevel))
    }
    return RiskAssessment(
        ExecutionProfile(payload["execution_profile"]),
        RiskLevel(payload["risk_level"]),
        AssessmentStatus(payload["assessment_status"]),
        tuple(reasons),
        optional["requested_profile"],
        payload["policy_version"],
        optional["confirmed_floor"],
    )


def _assess_payload(payload: object) -> RiskAssessment:
    """Aceita a evidência pura ou o envelope de reavaliação da mesma operação."""
    if not isinstance(payload, dict) or "evidence" not in payload:
        return assess_execution(_decode_evidence(payload))
    if set(payload) - _ENVELOPE_FIELDS:
        raise ValueError("Envelope de reavaliação inválido")
    evidence = _decode_evidence(payload["evidence"])
    previous = payload.get("previous")
    locked = payload.get("operation_locked", False)
    if type(locked) is not bool:
        raise ValueError("operation_locked deve ser booleano")
    if previous is None:
        return assess_execution(evidence)
    return reassess_execution(_decode_assessment(previous), evidence, operation_locked=locked)


def main() -> int:
    """Classifica JSON local de tamanho limitado; a saída é apenas consultiva."""
    try:
        raw = sys.stdin.buffer.read(8193)
        if len(raw) > 8192:
            raise ValueError("Evidência excede o limite")
        assessment = _assess_payload(json.loads(raw, object_pairs_hook=_unique_pairs))
    except (ValueError, RecursionError):
        assessment = RiskAssessment(
            ExecutionProfile.STRICT, RiskLevel.UNKNOWN, AssessmentStatus.PROVISIONAL,
            ("INVALID_EVIDENCE",),
        )
    print(json.dumps(asdict(assessment)))
    return int("INVALID_EVIDENCE" in assessment.reason_codes)


if __name__ == "__main__":
    raise SystemExit(main())
