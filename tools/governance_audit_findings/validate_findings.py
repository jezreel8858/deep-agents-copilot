"""Validador determinístico (Tier 1) de relatórios Evidence-First do @agent-auditor.

Comprova apenas propriedades mecânicas (schema, existência, rastreabilidade,
correspondência literal, frescor e consistência). Aplicabilidade e validade
semântica continuam sob o Tier 2 e os evals comportamentais.

Uso: python -m tools.governance_audit_findings.validate_findings <relatorio.json> [--repo-root .]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

AUDIT_STATUSES = {"FINDINGS_CONFIRMED", "NO_FINDINGS", "PARTIAL", "INCONCLUSIVE", "BLOCKED"}
FINDING_STATUSES = {"CONFIRMED", "UNKNOWN", "DISMISSED", "OPPORTUNITY"}
SEVERITIES = {"CRITICAL", "HIGH", "MEDIUM", "LOW"}
CONFIRMED_REQUIRED = (
    "finding_id", "severity", "normative_reference", "affected_artifact",
    "evidence_location", "evidence_excerpt", "snapshot_ref",
)
SMELL_HEADING_RE = re.compile(r"^###\s+(2\.\d+)\b", re.MULTILINE)
RULE_RE = re.compile(r"\bR-\d{3}\b")
LOCATION_RE = re.compile(r"^(?P<path>[^:]+):(?P<start>\d+)(?:-(?P<end>\d+))?$")
SKILL_REL = Path(".github/skills/governance-audit-patterns/SKILL.md")
NORMATIVE_SOURCES = (Path("CLAUDE.md"), Path(".github/copilot-instructions.md"))


def discover_smell_ids(repo_root: Path) -> set[str]:
    """Descobre dinamicamente os smells vigentes (IDs não necessariamente consecutivos)."""
    skill = repo_root / SKILL_REL
    return set(SMELL_HEADING_RE.findall(skill.read_text(encoding="utf-8"))) if skill.is_file() else set()


def discover_rules(repo_root: Path) -> set[str]:
    rules: set[str] = set()
    for rel in NORMATIVE_SOURCES:
        f = repo_root / rel
        if f.is_file():
            rules.update(RULE_RE.findall(f.read_text(encoding="utf-8")))
    return rules


def _empty(value: object) -> bool:
    return value is None or (isinstance(value, str) and value.strip() in {"", "UNKNOWN"})


def _resolve_inside(repo_root: Path, rel: str) -> Path | None:
    candidate = (repo_root / rel).resolve()
    root = repo_root.resolve()
    return candidate if candidate == root or root in candidate.parents else None


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(finding: dict) -> tuple[str, str, str]:
    criterion = str(finding.get("smell_id") or finding.get("normative_reference") or "")
    return (criterion, str(finding.get("affected_artifact", "")), str(finding.get("finding_type", "")))


def _check_confirmed(f: dict, fid: str, repo_root: Path, report: dict, smells: set[str], rules: set[str]) -> list[str]:
    errors = [f"{fid}: campo obrigatório ausente para CONFIRMED: {k}" for k in CONFIRMED_REQUIRED if _empty(f.get(k))]
    if errors:
        return errors
    if f["severity"] not in SEVERITIES:
        errors.append(f"{fid}: severidade fora da taxonomia canônica: {f['severity']}")
    smell = f.get("smell_id")
    if smell and not str(smell).startswith("N/A") and smell not in smells:
        errors.append(f"{fid}: smell inexistente no catálogo vigente: {smell}")
    refs = set(RULE_RE.findall(str(f["normative_reference"])))
    missing = refs - rules
    if not refs and not (smell and smell in smells):
        errors.append(f"{fid}: referência normativa sem regra R-xxx nem smell vigente")
    if missing:
        errors.append(f"{fid}: referência normativa inexistente: {sorted(missing)}")
    if _resolve_inside(repo_root, f["affected_artifact"]) is None or not (repo_root / f["affected_artifact"]).exists():
        errors.append(f"{fid}: artefato inexistente ou fora do escopo: {f['affected_artifact']}")
    errors.extend(_check_location(f, fid, repo_root, report))
    executor = f.get("remediation_executor")
    if executor and not str(executor).startswith("N/A"):
        if not (repo_root / ".github" / "agents" / f"{str(executor).lstrip('@')}.agent.md").is_file():
            errors.append(f"{fid}: executor inexistente no catálogo: {executor}")
    return errors


def _check_location(f: dict, fid: str, repo_root: Path, report: dict) -> list[str]:
    m = LOCATION_RE.match(str(f["evidence_location"]))
    if not m:
        return [f"{fid}: localização de evidência inválida: {f['evidence_location']}"]
    target = _resolve_inside(repo_root, m["path"])
    if target is None or not target.is_file():
        return [f"{fid}: arquivo da evidência inexistente: {m['path']}"]
    if f.get("snapshot_ref") != report.get("snapshot_ref"):
        return [f"{fid}: evidência desatualizada (snapshot divergente) — revalidar"]
    expected_hash = f.get("evidence_sha256")
    if expected_hash and expected_hash != file_sha256(target):
        return [f"{fid}: evidência desatualizada (hash divergente) — revalidar"]
    lines = target.read_text(encoding="utf-8").splitlines()
    start, end = int(m["start"]), int(m["end"] or m["start"])
    if not (1 <= start <= end <= len(lines)):
        return [f"{fid}: linha fora do arquivo: {f['evidence_location']}"]
    window = "\n".join(lines[start - 1:end])
    if str(f["evidence_excerpt"]) not in window:
        return [f"{fid}: trecho não corresponde ao snapshot em {f['evidence_location']}"]
    return []


def validate_report(report: dict, repo_root: Path) -> list[str]:
    """Retorna a lista de violações; lista vazia significa relatório mecanicamente válido."""
    errors: list[str] = []
    status = report.get("audit_status")
    if status not in AUDIT_STATUSES:
        errors.append(f"audit_status inválido: {status}")
    smells, rules = discover_smell_ids(repo_root), discover_rules(repo_root)
    findings = report.get("findings", [])
    by_id: dict[str, dict] = {}
    prints: dict[tuple[str, str, str], str] = {}
    for f in findings:
        fid = str(f.get("finding_id", "<sem-id>"))
        if fid in by_id:
            errors.append(f"{fid}: finding_id duplicado")
        by_id[fid] = f
        if f.get("status") not in FINDING_STATUSES:
            errors.append(f"{fid}: status epistemológico inválido: {f.get('status')}")
            continue
        if f["status"] == "CONFIRMED":
            errors.extend(_check_confirmed(f, fid, repo_root, report, smells, rules))
            fp = fingerprint(f)
            if fp in prints:
                errors.append(f"{fid}: finding duplicado de {prints[fp]} (mesma identidade lógica)")
            prints[fp] = fid
        elif f.get("severity") in SEVERITIES and f["status"] == "OPPORTUNITY":
            errors.append(f"{fid}: OPPORTUNITY não recebe severidade de defeito")
    confirmed = [f for f in findings if f.get("status") == "CONFIRMED"]
    errors.extend(_check_status_consistency(report, status, confirmed))
    errors.extend(_check_tasks(report, by_id))
    summary = report.get("summary") or {}
    for key, expected in summary.items():
        actual = sum(1 for f in findings if f.get("status") == key)
        if actual != expected:
            errors.append(f"contagem inconsistente para {key}: resumo={expected}, findings={actual}")
    return errors


def _check_status_consistency(report: dict, status: str | None, confirmed: list[dict]) -> list[str]:
    errors: list[str] = []
    not_verified = (report.get("scope") or {}).get("not_verified") or []
    if status == "NO_FINDINGS":
        if confirmed:
            errors.append("NO_FINDINGS com findings CONFIRMED")
        if not_verified:
            errors.append("NO_FINDINGS com cobertura incompleta — usar PARTIAL")
    if status == "FINDINGS_CONFIRMED" and not confirmed:
        errors.append("FINDINGS_CONFIRMED sem nenhum finding CONFIRMED")
    if status in {"NO_FINDINGS", "PARTIAL", "INCONCLUSIVE", "BLOCKED"} and report.get("plan_ref"):
        errors.append(f"{status} não pode originar plano corretivo")
    return errors


def _check_tasks(report: dict, by_id: dict[str, dict]) -> list[str]:
    errors: list[str] = []
    evolutive = report.get("plan_intent") == "evolutivo"
    seen: set[str] = set()
    for task in report.get("tasks", []):
        ref = str(task.get("finding_id", ""))
        finding = by_id.get(ref)
        if finding is None:
            errors.append(f"tarefa {task.get('id')}: finding inexistente {ref}")
            continue
        allowed = {"CONFIRMED"} | ({"OPPORTUNITY"} if evolutive else set())
        if finding.get("status") not in allowed:
            errors.append(f"tarefa {task.get('id')}: origem {finding.get('status')} não autoriza tarefa corretiva")
        if ref in seen:
            errors.append(f"tarefa {task.get('id')}: tarefa duplicada para {ref}")
        seen.add(ref)
    if report.get("tasks") == [] and report.get("plan_ref"):
        errors.append("plano corretivo vazio")
    return errors


def validate_post_exec(verdict: dict, snapshot_ref: str) -> list[str]:
    """PASS/COMPLETED exigem diff, testes aprovados do mesmo snapshot e sensor Q3."""
    if verdict.get("post_exec_review_verdict") not in {"PASS", "PASS_WITH_WARNINGS"}:
        return []
    errors: list[str] = []
    if _empty(verdict.get("diff_ref")):
        errors.append("PASS sem diff real")
    tests = verdict.get("tests") or []
    if not tests:
        errors.append("PASS sem resultado de testes")
    for t in tests:
        if t.get("state") != "aprovado" or t.get("snapshot_ref") != snapshot_ref:
            errors.append(f"PASS com teste {t.get('name')} não aprovado no snapshot auditado")
    if _empty(verdict.get("q3_sensor")):
        errors.append("PASS sem sensor Q3")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report")
    parser.add_argument("--repo-root", default=".")
    args = parser.parse_args(argv)
    report = json.loads(Path(args.report).read_text(encoding="utf-8"))
    errors = validate_report(report, Path(args.repo_root))
    for e in errors:
        print(f"ERRO: {e}")
    print("OK" if not errors else f"{len(errors)} violação(ões)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
