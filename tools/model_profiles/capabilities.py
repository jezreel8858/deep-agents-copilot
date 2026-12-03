"""Catálogo de capacidades e verificação local de elegibilidade de modelos."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any

from tools.model_profiles import config
from tools.model_profiles.errors import RefusalError
from tools.model_profiles.findings import ERROR, WARN, Finding

CATALOG_FILE = "model-capabilities.yaml"
RISKS = ("low", "medium", "high")
STATES = {"pending", "qualified", "rejected", "reassessment_required"}
EVIDENCE_TYPES = {"external", "operational", "approval"}
COMMIT = re.compile(r"[0-9a-f]{40}")
SHA256 = re.compile(r"[0-9a-f]{64}")


def _require(valid: bool, detail: str) -> None:
    if not valid:
        raise RefusalError(detail, "MODEL_CAPABILITIES")


def _mapping(raw: object, field: str) -> dict[str, Any]:
    _require(isinstance(raw, dict), f"{field}: esperado mapeamento")
    _require(all(isinstance(key, str) and key for key in raw), f"{field}: chave inválida")
    return raw


def _strings(raw: object, field: str) -> list[str]:
    _require(isinstance(raw, list), f"{field}: esperada lista")
    _require(all(isinstance(value, str) and value for value in raw), f"{field}: valor inválido")
    _require(len(set(raw)) == len(raw), f"{field}: valores duplicados")
    return raw


def _date(raw: object, field: str) -> date:
    try:
        return date.fromisoformat(str(raw))
    except ValueError as exc:
        raise RefusalError(f"{field}: data ISO inválida", "MODEL_CAPABILITIES") from exc


def _verify_receipt(repo: Path, record: dict, evidence_id: str) -> None:
    relative = record.get("receipt")
    digest = record.get("sha256")
    _require(isinstance(relative, str) and bool(relative), f"{evidence_id}: recibo ausente")
    _require(isinstance(digest, str) and bool(SHA256.fullmatch(digest)),
             f"{evidence_id}: SHA-256 inválido")
    path = (repo / relative).resolve()
    _require(not Path(relative).is_absolute() and path.is_relative_to(repo.resolve()),
             f"{evidence_id}: recibo fora do repositório")
    try:
        content = path.read_bytes()
    except OSError as exc:
        raise RefusalError(f"{evidence_id}: recibo inacessível", "MODEL_CAPABILITIES") from exc
    _require(sha256(content).hexdigest() == digest, f"{evidence_id}: integridade do recibo inválida")
    try:
        payload = json.loads(content)
    except (UnicodeError, ValueError) as exc:
        raise RefusalError(f"{evidence_id}: conteúdo do recibo não é JSON", "MODEL_CAPABILITIES") from exc
    claims = {key: val for key, val in record.items() if key not in ("receipt", "sha256")}
    _require(isinstance(payload, dict) and all(payload.get(key) == val for key, val in claims.items()),
             f"{evidence_id}: conteúdo do recibo diverge da evidência catalogada")


@dataclass(frozen=True)
class Catalog:
    artifacts: dict
    qualifications: dict
    evidence: dict
    legacy_profiles: dict
    legacy_review_by: date
    environments: dict
    execution_environments: dict
    alternatives: dict
    delegations: dict

    def legacy_match(self, profile: str, artifact: str, model: str, today: date) -> bool:
        return (today < self.legacy_review_by
                and self.legacy_profiles.get(profile, {}).get(artifact) == model)

    def qualified(self, profile: str, artifact: str, model: str, today: date) -> bool:
        environments = self.environments.get(profile, [])
        if not environments:
            return False
        policy = self.artifacts[artifact]
        responsibilities = {policy["responsibility"], *policy.get("mode_responsibilities", {}).values()}
        return all(
            any(
                decision["state"] == "qualified"
                and decision["model"] == model
                and decision["responsibility"] == responsibility
                and decision["risk"] == policy["risk"]
                and decision["environment"] == environment
                and decision["configuration"] == self.execution_environments[environment]["configuration"]
                and decision["variant"] == self.execution_environments[environment]["variants"].get(model)
                and _date(decision["approved_at"], ident) <= today
                < _date(decision["review_by"], ident)
                for ident, decision in self.qualifications.items()
            )
            for environment in environments
            for responsibility in responsibilities
        )

    def select(self, profile: str, legacy_profile: str, artifact: str, model: str,
               eligible, today: date, *, allow_legacy: bool = True) -> tuple[str, Finding | None]:
        if allow_legacy and self.legacy_match(legacy_profile, artifact, model, today):
            return model, None
        if eligible(model) and self.qualified(profile, artifact, model, today):
            return model, None
        for alternate in self.alternatives.get(profile, {}).get(artifact, []):
            if eligible(alternate) and self.qualified(profile, artifact, alternate, today):
                return alternate, Finding("MODEL_ALTERNATIVE",
                                          f"{artifact}: {model} substituído por {alternate}", WARN)
        return model, Finding("MODEL_NOT_QUALIFIED",
                              f"{artifact}: {model} sem homologação aplicável e vigente", ERROR)

    def is_candidate(self, profile: str, artifact: str, model: str) -> bool:
        policy = self.artifacts[artifact]
        return model in (policy["candidate"], policy.get("candidate_profiles", {}).get(profile))

    def permits_premium(self, profile: str, parent: str, child: str, model: str,
                        today: date) -> bool:
        return self.qualified(profile, child, model, today) and any(
            edge["profile"] == profile and edge["parent"] == parent
            and edge["child"] == child and edge["model"] == model
            for edge in self.delegations.values()
        )


def _validate_evidence(repo: Path, evidence: dict) -> None:
    for ident, raw in evidence.items():
        record = _mapping(raw, ident)
        kind = record.get("kind")
        _require(kind in EVIDENCE_TYPES, f"{ident}: tipo de evidência inválido")
        _date(record.get("recorded_at"), ident)
        if kind == "external":
            _require(all(record.get(field) for field in ("source", "methodology", "limitations")),
                     f"{ident}: benchmark externo incompleto")
        else:
            _verify_receipt(repo, record, ident)


def _validate_decisions(decisions: dict, evidence: dict, responsibilities: dict,
                        models: set[str]) -> None:
    scopes = set()
    for ident, raw in decisions.items():
        decision = _mapping(raw, ident)
        state = decision.get("state")
        _require(state in STATES, f"{ident}: estado inválido")
        fields = ("model", "variant", "responsibility", "risk", "environment", "configuration")
        _require(all(isinstance(decision.get(field), str) and decision[field] for field in fields),
                 f"{ident}: escopo da homologação incompleto")
        scope = tuple(decision[field] for field in fields)
        _require(scope not in scopes, f"{ident}: homologação duplicada para o mesmo escopo")
        scopes.add(scope)
        _require(decision["model"] in models and decision["responsibility"] in responsibilities
                 and decision["risk"] in RISKS, f"{ident}: escopo da homologação inválido")
        refs = _strings(decision.get("evidence_refs", []), ident)
        _require(set(refs) <= evidence.keys(), f"{ident}: referência de evidência desconhecida")
        if state != "qualified":
            continue
        approved = _date(decision.get("approved_at"), ident)
        review_by = _date(decision.get("review_by"), ident)
        _require(approved < review_by, f"{ident}: validade da homologação inválida")
        required = set(responsibilities[decision["responsibility"]]["required_capabilities"])
        operational = [
            evidence[ref] for ref in refs
            if evidence[ref]["kind"] == "operational"
            and all(evidence[ref].get(field) == decision[field] for field in fields)
            and evidence[ref].get("identity") == "confirmed"
            and evidence[ref].get("effective_model") == decision["model"]
            and evidence[ref].get("critical_violations") == 0
            and evidence[ref].get("passed") is True
            and _date(evidence[ref]["recorded_at"], ref) <= approved
        ]
        covered = {capability for record in operational
                   for capability in _strings(record.get("capabilities", []), ident)}
        _require(bool(operational) and required <= covered,
                 f"{ident}: evidência operacional insuficiente para as capacidades requeridas")
        _require(any(evidence[ref]["kind"] == "approval"
                     and evidence[ref].get("decision") == ident
                     and evidence[ref].get("approved") is True
                     and _date(evidence[ref]["recorded_at"], ref) == approved
                     for ref in refs), f"{ident}: aprovação rastreável ausente")


def load(repo: Path, artifacts: set[str], models: set[str]) -> Catalog | None:
    path = repo / CATALOG_FILE
    if not path.exists():
        return None
    raw = config.load_yaml(path)
    _require(type(raw.get("schema_version")) is int and raw["schema_version"] == 1,
             "schema_version do catálogo não suportada")
    definitions = _mapping(raw.get("capabilities"), "capabilities")
    responsibilities = _mapping(raw.get("responsibilities"), "responsibilities")
    for ident, responsibility in responsibilities.items():
        required = _strings(_mapping(responsibility, ident).get("required_capabilities"), ident)
        _require(bool(required) and set(required) <= definitions.keys(),
                 f"{ident}: capacidades obrigatórias inválidas")
    agent_catalog_path = repo / ".github" / "agents" / "catalog.yaml"
    agent_entries = (_mapping(config.load_yaml(agent_catalog_path).get("agents"), "agents")
                     if agent_catalog_path.is_file() else {})
    policies = _mapping(raw.get("artifacts"), "artifacts")
    _require(policies.keys() == artifacts, "artifacts: cobertura difere dos alvos ativos")
    for ident, policy in policies.items():
        entry = _mapping(policy, ident)
        _require(entry.get("responsibility") in responsibilities and entry.get("risk") in RISKS,
                 f"{ident}: responsabilidade ou risco inválido")
        by_mode = _mapping(entry.get("mode_responsibilities", {}), ident)
        _require(all(isinstance(r, str) and r in responsibilities for r in by_mode.values()),
                 f"{ident}: responsabilidade de modo inválida")
        if ident in agent_entries:
            agent = _mapping(agent_entries[ident], ident)
            modes = _mapping(agent.get("modes", {}), ident)
            _require(modes.keys() == by_mode.keys(),
                     f"{ident}: modos sem política {sorted(modes.keys() - by_mode.keys())}; "
                     f"políticas órfãs {sorted(by_mode.keys() - modes.keys())}")
            default = agent.get("default_mode")
            _require(isinstance(default, str) and bool(default.strip()),
                     f"{ident}: modo padrão sem identidade")
        hypotheses = _mapping(entry.get("candidate_profiles", {}), ident)
        _require(all(isinstance(name, str) and name for name in
                     [entry.get("candidate"), *hypotheses.values()]),
                 f"{ident}: hipótese candidata sem identidade")
    evidence = _mapping(raw.get("evidence"), "evidence")
    qualifications = _mapping(raw.get("qualifications"), "qualifications")
    _validate_evidence(repo, evidence)
    _validate_decisions(qualifications, evidence, responsibilities, models)
    legacy = _mapping(raw.get("legacy_baselines"), "legacy_baselines")
    _require(isinstance(legacy.get("commit"), str) and bool(COMMIT.fullmatch(legacy["commit"])),
             "legacy_baselines: commit inválido")
    profiles = _mapping(legacy.get("profiles"), "legacy_baselines.profiles")
    for ident, selection in profiles.items():
        _require(_mapping(selection, ident).keys() <= artifacts, f"{ident}: alvo legado inválido")
        _require(all(isinstance(model, str) and model for model in selection.values()),
                 f"{ident}: modelo legado inválido")
    execution = _mapping(raw.get("execution_environments", {}), "execution_environments")
    for ident, raw_env in execution.items():
        env = _mapping(raw_env, ident)
        for field in ("client", "client_version", "harness", "harness_version", "configuration"):
            _require(isinstance(env.get(field), str) and bool(env[field]), f"{ident}: {field} ausente")
        variants = _mapping(env.get("variants"), ident)
        _require(variants.keys() <= models and all(isinstance(v, str) and v for v in variants.values()),
                 f"{ident}: variantes inválidas")
    environments = _mapping(raw.get("environments", {}), "environments")
    for profile, entries in environments.items():
        _require(set(_strings(entries, profile)) <= execution.keys(),
                 f"{profile}: ambiente de execução desconhecido")
    alternatives = _mapping(raw.get("alternatives", {}), "alternatives")
    for profile, entries in alternatives.items():
        for ident, fallback in _mapping(entries, profile).items():
            _require(ident in artifacts and set(_strings(fallback, ident)) <= models,
                     f"{ident}: alternativa inválida")
    delegations = _mapping(raw.get("delegations", {}), "delegations")
    for ident, fields in delegations.items():
        edge = _mapping(fields, ident)
        _require(edge.get("parent") in artifacts and edge.get("child") in artifacts
                 and edge.get("profile") in environments and edge.get("model") in models
                 and isinstance(edge.get("reason"), str) and bool(edge["reason"].strip()),
                 f"{ident}: delegação premium inválida")
    return Catalog(policies, qualifications, evidence, profiles,
                   _date(legacy.get("review_by"), "legacy_baselines"), environments, execution,
                   alternatives, delegations)
