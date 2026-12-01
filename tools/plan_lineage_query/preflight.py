"""Portão determinístico do frontmatter R-064 para submissão à revisão."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path, PurePosixPath, PureWindowsPath

import yaml

from .schema import is_v2_eligible, validate_plan_v2_frontmatter

CATEGORIES = {
    "architecture", "bug-triage", "feature", "governance",
    "implementation", "refactor", "requirements", "test-strategy",
}
PLAN_NAME = re.compile(r"[0-9]{8}-[0-9]{6}-[a-z0-9]+(?:-[a-z0-9]+)*\.md")
AUTHOR = re.compile(r"@[a-z0-9]+(?:-[a-z0-9]+)*")
FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)^---[ \t]*\r?$", re.MULTILINE | re.DOTALL)
PLACEHOLDER = re.compile(r"\b(?:TODO|TBD|FIXME|TBA)\b|<[^<>\r\n]+>|^\s*\.\.\.\s*$", re.MULTILINE)
REVIEWED = {"PASS", "PASS_WITH_NITS", "NEEDS_REVISION", "ESCALATED_HITL"}


class UniqueKeyLoader(yaml.SafeLoader):
    """Rejeita duplicatas que o carregador YAML normalmente sobrescreve."""

    def construct_mapping(self, node, deep=False):
        self.flatten_mapping(node)
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in seen:
                raise yaml.constructor.ConstructorError(
                    None, None, "chave YAML duplicada ou não textual", key_node.start_mark,
                )
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


def canonical_plan_path(path: str) -> bool:
    parts = path.split("/")
    return (
        len(parts) == 4
        and parts[:2] == ["docs", "plans"]
        and parts[2] in CATEGORIES
        and bool(PLAN_NAME.fullmatch(parts[3]))
    )


def is_relative_path(path: object) -> bool:
    return (
        isinstance(path, str)
        and bool(path)
        and path == path.strip()
        and "\\" not in path
        and not PureWindowsPath(path).drive
        and not ({"", ".", ".."} & set(path.split("/")))
        and not any(ord(char) < 32 for char in path)
    )


def existing_plan(path: object, root: Path, current: str) -> bool:
    if not isinstance(path, str) or path == current or not canonical_plan_path(path):
        return False
    target = (root / PurePosixPath(path)).resolve()
    return target.is_relative_to(root) and target.is_file()


def review_metadata_errors(fm: dict, *, v2: bool, expected_rounds: int | None) -> list[str]:
    if not v2 and expected_rounds is None and not any(
        key in fm for key in ("review_rounds", "review_verdict", "review_tier1", "reviewer")
    ):
        return []

    rounds = fm.get("review_rounds")
    verdict = fm.get("review_verdict")
    tier1 = fm.get("review_tier1")
    reviewer = fm.get("reviewer")
    summary = fm.get("critic_findings_summary")
    if type(rounds) is not int or not 0 <= rounds <= (3 if fm.get("tier") == "full" else 2):
        return ["R064-REVIEW review_rounds fora do intervalo aplicável"]
    if rounds == 0:
        if verdict != "PENDING" or tier1 != "PENDING" or "reviewer" not in fm or reviewer is not None:
            return ["R064-REVIEW primeira submissão exige PENDING/PENDING e reviewer: null"]
        if v2 and (
            not isinstance(summary, dict)
            or summary.get("last_verdict") is not None
            or any(summary.get(key) != 0 for key in ("blockers", "majors", "minors", "nits"))
            or fm.get("critic_rubric_gaps") != []
        ):
            return ["R064-REVIEW primeira submissão exige telemetria zerada e last_verdict: null"]
    elif (
        not isinstance(verdict, str) or verdict not in REVIEWED
        or reviewer != "@plan-critic" or reviewer == fm.get("author")
        or tier1 not in ("PASS", "FAIL")
        or (tier1 == "FAIL" and verdict in ("PASS", "PASS_WITH_NITS"))
    ):
        return ["R064-REVIEW parecer exige veredito coerente com Tier 1 e reviewer independente"]
    if v2 and (
        not isinstance(summary, dict)
        or summary.get("rounds") != rounds
        or (rounds > 0 and summary.get("last_verdict") != verdict)
    ):
        return ["R064-REVIEW resumo do parecer diverge de review_rounds ou review_verdict"]
    return []


def rollback_is_filled(value: object) -> bool:
    def filled_text(text: object) -> bool:
        return isinstance(text, str) and bool(text.strip()) and not PLACEHOLDER.search(text)

    fields = list(value.values()) if isinstance(value, dict) else [value]
    return bool(fields) and all(
        (bool(field) and all(filled_text(item) for item in field))
        if isinstance(field, list) else filled_text(field)
        for field in fields
    )


def validate_draft(
    payload: bytes, plan_path: str, root: Path, *, expected_rounds: int | None = None,
) -> list[str]:
    """Valida somente metadados e referências de um DRAFT, inclusive antes de existir."""
    root = root.resolve()
    if not canonical_plan_path(plan_path) or not (root / plan_path).resolve().is_relative_to(root):
        return ["T1-1 caminho fora das oito pastas canônicas ou nome de plano inválido"]
    try:
        match = FRONTMATTER.match(payload.decode("utf-8-sig"))
        if not match:
            return ["T1-2 frontmatter YAML ausente ou delimitador inválido"]
        fm = yaml.load(match.group(1), Loader=UniqueKeyLoader)
    except (UnicodeError, yaml.YAMLError, RecursionError) as exc:
        mark = getattr(exc, "problem_mark", None)
        location = f" na linha {mark.line + 2}, coluna {mark.column + 1}" if mark else ""
        reason = getattr(exc, "problem", None) or "codificação ou estrutura inválida"
        return [f"T1-2 YAML inválido{location}: {reason}"]
    if not isinstance(fm, dict):
        return ["T1-2 frontmatter deve ser um mapa YAML"]

    errors = []
    if fm.get("status") != "DRAFT" or fm.get("approved") is not False:
        errors.append("T1-2 a submissão exige status: DRAFT e approved: false")
    v2 = is_v2_eligible(fm)
    author = fm.get("author")
    normalized_author = "@" + author if isinstance(author, str) and not v2 and not author.startswith("@") else author
    if not isinstance(normalized_author, str) or not AUTHOR.fullmatch(normalized_author) or normalized_author == "@plan-critic":
        errors.append("T1-2 author deve identificar o agente autor e ser diferente de @plan-critic")
    if fm.get("plan_type") != plan_path.split("/")[2]:
        errors.append("T1-3 plan_type deve corresponder à subpasta")
    created = str(fm.get("created_at", ""))
    try:
        if date.fromisoformat(created).isoformat() != created:
            raise ValueError
    except ValueError:
        errors.append("T1-2 created_at deve ser uma data válida no formato YYYY-MM-DD")
    related = fm.get("related-planning-doc")
    is_root = isinstance(related, str) and (related == "N/A" or related.startswith("N/A — "))
    if not is_root and not existing_plan(related, root, plan_path):
        errors.append("T1-2 related-planning-doc deve ser N/A ou apontar a outro plano existente")
    allowed = fm.get("allowed_files")
    if not isinstance(allowed, list) or not all(is_relative_path(item) for item in allowed):
        errors.append("T1-2 allowed_files deve listar caminhos/globs relativos POSIX")
    else:
        for item in allowed:
            if item.casefold().startswith(".github/instructions/local/") or any(
                ".local." in part.casefold() for part in item.split("/")
            ):
                errors.append(f"C10 allowed_files: referência local restrita {item!r}")
    if plan_path.startswith("docs/plans/implementation/"):
        if fm.get("tier") not in ("light", "full"):
            errors.append("T1-4 tier deve ser light ou full")
        if fm.get("plan_ref") != plan_path:
            errors.append("T1-4 plan_ref deve apontar ao próprio plano de implementação; use parent_plan_ref para linhagem")
        rollback = fm.get("rollback_plan")
        if not rollback_is_filled(rollback):
            errors.append("T1-4 rollback_plan deve ser preenchido e sem placeholders")

    if v2:
        parent = fm.get("parent_plan_ref")
        if parent != "N/A — plano raiz" and not existing_plan(parent, root, plan_path):
            errors.append("T1-8 parent_plan_ref deve apontar a outro plano canônico existente ou usar N/A — plano raiz")
        errors.extend(validate_plan_v2_frontmatter(fm, plan_path, root))
    errors.extend(review_metadata_errors(fm, v2=v2, expected_rounds=expected_rounds))
    if expected_rounds is not None and fm.get("review_rounds") != expected_rounds:
        errors.append("R064-REVIEW review_rounds diverge da contagem de pareceres do workflow")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan_path", help="caminho POSIX relativo à raiz do repositório")
    parser.add_argument("--stdin", action="store_true", help="validar os bytes candidatos antes da gravação")
    parser.add_argument("--expect-sha256", help="exigir os mesmos bytes já validados após gravação")
    parser.add_argument("--expect-rounds", type=int, choices=range(4), help="contagem de pareceres registrada pelo workflow")
    parser.add_argument("--snapshot", action="store_true", help="emitir os bytes do Markdown validado em caso de PASS")
    args = parser.parse_args()
    if args.snapshot and (args.stdin or args.expect_sha256 is None):
        parser.error("--snapshot exige arquivo persistido e --expect-sha256")
    root = Path.cwd().resolve()
    errors = []
    digest = None
    try:
        if not canonical_plan_path(args.plan_path) or not (root / args.plan_path).resolve().is_relative_to(root):
            errors.append("T1-1 caminho fora das oito pastas canônicas ou nome de plano inválido")
        else:
            payload = sys.stdin.buffer.read() if args.stdin else (root / args.plan_path).read_bytes()
            errors = validate_draft(payload, args.plan_path, root, expected_rounds=args.expect_rounds)
            digest = hashlib.sha256(payload).hexdigest()
            if args.expect_sha256 is not None and digest != args.expect_sha256:
                errors.append("R064-SHA256 o plano mudou desde a validação anterior")
    except (OSError, ValueError, RuntimeError):
        errors.append("R064-IO falha ao ler o plano ou resolver suas referências")
    result = {
        "status": "FAIL" if errors else "PASS",
        "plan_path": args.plan_path,
        "sha256": digest if not errors else None,
        "errors": errors,
    }
    if args.snapshot and not errors:
        sys.stdout.buffer.write(payload)
    else:
        print(json.dumps(result, ensure_ascii=True))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
