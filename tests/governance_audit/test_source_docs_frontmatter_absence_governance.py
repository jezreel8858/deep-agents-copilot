"""
Sensor deterministico de ausencia para chaves legadas de documentacao em frontmatter,
clausulas/consumidores residuais de carregamento preguicoso e artefatos satelites
descontinuados.

Todos os identificadores banidos sao compostos programaticamente em tempo de execucao
para impedir auto-deteccao literal neste proprio modulo de auditoria.
"""
from __future__ import annotations

from pathlib import Path
import re
import shutil
import subprocess

import pytest
import yaml

from tests.governance_audit._helpers import FRONTMATTER_REGEX, remediation

REPO_ROOT = Path(__file__).resolve().parents[2]
THIS_SENSOR_FILE = Path(__file__).resolve()

# Composicao programatica estrita (zero literais proibidos no codigo-fonte)
_LEGACY_FIELD_BASE = "".join(("source", "_docs"))
_LEGACY_FIELD_LAZY = "".join((_LEGACY_FIELD_BASE, "_lazy"))
_LEGACY_FIELD_CONSUMERS = "".join((_LEGACY_FIELD_BASE, "_consumidores"))
_LEGACY_FRONTMATTER_KEYS = frozenset(
    {
        _LEGACY_FIELD_BASE,
        _LEGACY_FIELD_LAZY,
        _LEGACY_FIELD_CONSUMERS,
    }
)

_LEGACY_LAZY_CLAUSE = "".join(("CLAUSE", "_LAZY", "_DOCS"))
_LEGACY_GATEWAY_CONSUMER = "".join(("_SKILL", "_TERMINAL", "_GOVERNANCE"))
_LEGACY_RULE_UPPER = "".join(("R-", "066"))
_LEGACY_RULE_LOWER = "".join(("r", "066"))
_LEGACY_SMELL_DOT = "".join(("2", ".", "31"))
_LEGACY_SMELL_ESCAPED = "".join(("2", r"\.", "31"))
_PD_HYPHEN_SUFFIX = "".join(("-progressive", "-disclosure"))
_PD_UNDERSCORE_SLUG = "_".join(("progressive", "disclosure"))
_PD_HEADER_PREFIX = "".join(("Progressive", " Disclosure"))

_PD_SKILL_TARGETS: tuple[tuple[str, str], ...] = (
    ("structured-intake-patterns", "bug-triage"),
    ("handoff-governance", "adapter-generator"),
    ("business-rules-governance", "business-rules-extractor"),
    ("project-context-builder", "binding-initializer"),
    ("prompt-engineering-patterns", "governance-maintainer"),
    ("documentation-writing-patterns", "tech-solution-architect"),
)

_EXPECTED_ABSENT_PD_REFS: tuple[str, ...] = tuple(
    f".github/skills/{skill_dir}/references/{prefix}{_PD_HYPHEN_SUFFIX}.md"
    for skill_dir, prefix in _PD_SKILL_TARGETS
)

_EXPECTED_ABSENT_BUDGET_TEST = (
    f"tests/governance_audit/test_{_LEGACY_RULE_LOWER}_{_PD_UNDERSCORE_SLUG}_budget.py"
)


def _build_banned_token_regex() -> re.Pattern[str]:
    """Compila a expressao contextual restrita cobrindo chaves, clausula, regra, smell e consumidores."""
    field_pattern = "".join(("[sS]", "ource", "_docs", "(?:_lazy|_consumidores)?"))
    clause_pattern = rf"\b{re.escape(_LEGACY_LAZY_CLAUSE)}\b"
    consumer_pattern = rf"\b{re.escape(_LEGACY_GATEWAY_CONSUMER)}\b"
    rule_upper_pattern = rf"\b{re.escape(_LEGACY_RULE_UPPER)}\b"
    rule_lower_pattern = rf"\b{re.escape(_LEGACY_RULE_LOWER)}\b"

    smell_context_pattern = (
        rf"(?:\bSmell\s+{_LEGACY_SMELL_ESCAPED}\b"
        rf"|###\s*{_LEGACY_SMELL_ESCAPED}\b"
        rf"|\|\s*`?{_LEGACY_SMELL_ESCAPED}`?\s*\|"
        rf"|{_LEGACY_SMELL_ESCAPED}[^\n]{{0,80}}\b{re.escape(_LEGACY_RULE_UPPER)}\b"
        rf"|\b{re.escape(_LEGACY_RULE_UPPER)}\b[^\n]{{0,80}}{_LEGACY_SMELL_ESCAPED})"
    )

    pd_prefixes_alt = "|".join(re.escape(prefix) for _, prefix in _PD_SKILL_TARGETS)
    pd_context_pattern = (
        rf"(?:(?:{pd_prefixes_alt}){re.escape(_PD_HYPHEN_SUFFIX)}(?:\.md)?"
        rf"|{re.escape(_PD_HEADER_PREFIX)}\s*\(?{re.escape(_LEGACY_RULE_UPPER)}\)?)"
    )

    combined = "|".join(
        (
            field_pattern,
            clause_pattern,
            consumer_pattern,
            rule_upper_pattern,
            rule_lower_pattern,
            smell_context_pattern,
            pd_context_pattern,
        )
    )
    return re.compile(combined)


BANNED_TOKEN_REGEX = _build_banned_token_regex()
_TOP_LEVEL_YAML_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+)\s*:", re.MULTILINE)


def _is_exempt_historical_path(rel_posix: str) -> bool:
    """Exclui exclusivamente CHANGELOG.md e documentos sob docs/plans/**."""
    return rel_posix == "CHANGELOG.md" or rel_posix.startswith("docs/plans/")


def _collect_tracked_existing_files(repo_root: Path) -> list[Path]:
    """Retorna arquivos rastreados em git ls-files existentes em disco (exceto escopo historico)."""
    git_bin = shutil.which("git")
    if not git_bin:
        pytest.skip("git ausente no PATH; impossivel executar varredura deterministica via git ls-files.")

    try:
        proc = subprocess.run(
            [git_bin, "ls-files", "-z"],
            cwd=repo_root,
            capture_output=True,
            check=False,
            timeout=60,
        )
    except FileNotFoundError:
        pytest.skip("Executavel git indisponivel ao invocar subprocesso; pulando sensor dependente de git.")

    if proc.returncode != 0:
        stderr_txt = proc.stderr.decode("utf-8", errors="replace").strip()
        pytest.skip(f"Repositorio git indisponivel para git ls-files (rc={proc.returncode}): {stderr_txt}")

    raw_entries = proc.stdout.decode("utf-8", errors="surrogateescape").split("\0")
    selected: list[Path] = []
    for entry in sorted(filter(None, raw_entries)):
        rel_posix = entry.replace("\\", "/")
        if _is_exempt_historical_path(rel_posix):
            continue
        candidate = repo_root / rel_posix
        if candidate.is_file():
            selected.append(candidate)
    return selected


def _extract_frontmatter_keys(markdown_text: str) -> set[str]:
    """Extrai chaves de topo do frontmatter YAML inicial tolerando BOM/CRLF e falhas de parser."""
    normalized = markdown_text.lstrip("\ufeff")
    match = FRONTMATTER_REGEX.match(normalized)
    if not match:
        return set()

    raw_yaml = match.group(1)
    keys = {k.lower() for k in _TOP_LEVEL_YAML_KEY_RE.findall(raw_yaml)}
    try:
        loaded = yaml.safe_load(raw_yaml)
    except yaml.YAMLError:
        loaded = None

    if isinstance(loaded, dict):
        keys.update(str(k).lower() for k in loaded.keys())
    return keys


def test_github_frontmatter_excludes_legacy_doc_fields() -> None:
    """(1) Nenhum frontmatter em .github/** pode declarar os campos legados de fontes."""
    github_root = REPO_ROOT / ".github"
    violations: list[str] = []

    for md_file in sorted(github_root.rglob("*.md")):
        content = md_file.read_text(encoding="utf-8", errors="replace")
        present_keys = _extract_frontmatter_keys(content) & _LEGACY_FRONTMATTER_KEYS
        if present_keys:
            rel_posix = md_file.relative_to(REPO_ROOT).as_posix()
            joined = ", ".join(sorted(present_keys))
            violations.append(f"{rel_posix} (chaves: {joined})")

    assert not violations, remediation(
        "Frontmatters em .github/** ainda contem chaves legadas descontinuadas:\n  - "
        + "\n  - ".join(violations),
        fix_hint=(
            "Remova os blocos de chaves legadas do frontmatter YAML nos arquivos listados "
            "em .github/** e mantenha referencias apenas sob demanda no corpo/skills."
        ),
    )


def test_tracked_files_contain_zero_legacy_tokens() -> None:
    """(2) Zero ocorrencias dos tokens banidos em git ls-files existentes (exceto docs/plans/** e CHANGELOG.md)."""
    tracked_files = _collect_tracked_existing_files(REPO_ROOT)
    file_hits: dict[str, list[str]] = {}

    for file_path in tracked_files:
        raw_bytes = file_path.read_bytes()
        if b"\x00" in raw_bytes:
            continue
        text = raw_bytes.decode("utf-8", errors="replace")
        rel_posix = file_path.relative_to(REPO_ROOT).as_posix()

        for line_no, line in enumerate(text.splitlines(), start=1):
            found = BANNED_TOKEN_REGEX.search(line)
            if found:
                file_hits.setdefault(rel_posix, []).append(
                    f"{rel_posix}:{line_no} -> {found.group(0)!r}"
                )

    hit_paths = sorted(file_hits.keys())
    detailed_lines = [item for rel in hit_paths for item in file_hits[rel]]

    assert not hit_paths, remediation(
        f"Encontrados {len(detailed_lines)} hit(s) de tokens legados em {len(hit_paths)} arquivo(s) "
        f"rastreado(s) fora de docs/plans/** e CHANGELOG.md "
        f"(arquivos={hit_paths}):\n  - " + "\n  - ".join(detailed_lines),
        fix_hint=(
            "Remova ou reconcilie todas as referencias residuais aos campos legados, clausula lazy, "
            "consumidores, regra de orcamento descontinuada e smell associado nos caminhos listados."
        ),
    )


def test_legacy_progressive_disclosure_references_and_budget_test_absent() -> None:
    """(3) Inexistencia fisica das 6 references *-progressive-disclosure.md e do teste de orcamento legado."""
    existing_forbidden: set[str] = set()

    for rel_ref in _EXPECTED_ABSENT_PD_REFS:
        if (REPO_ROOT / rel_ref).exists():
            existing_forbidden.add(rel_ref)

    skills_root = REPO_ROOT / ".github" / "skills"
    if skills_root.is_dir():
        for stray in skills_root.rglob(f"*{_PD_HYPHEN_SUFFIX}.md"):
            existing_forbidden.add(stray.relative_to(REPO_ROOT).as_posix())

    if (REPO_ROOT / _EXPECTED_ABSENT_BUDGET_TEST).exists():
        existing_forbidden.add(_EXPECTED_ABSENT_BUDGET_TEST)

    sorted_existing = sorted(existing_forbidden)
    assert not sorted_existing, remediation(
        "Artefatos legados descontinuados ainda existem em disco:\n  - "
        + "\n  - ".join(sorted_existing),
        fix_hint=(
            "Remova via git rm as 6 referencias satelites descontinuadas sob .github/skills/**/references/ "
            "e o arquivo de teste de orcamento legado correspondente em tests/governance_audit/."
        ),
    )


def test_sensor_self_hygiene_and_contracts(monkeypatch: pytest.MonkeyPatch) -> None:
    """Valida ausencia de auto-hit neste modulo, filtros de fronteira e skip explicito sem git."""
    self_text = THIS_SENSOR_FILE.read_text(encoding="utf-8")
    self_matches = [
        f"L{idx}: {m.group(0)!r}"
        for idx, line in enumerate(self_text.splitlines(), start=1)
        if (m := BANNED_TOKEN_REGEX.search(line)) is not None
    ]
    assert not self_matches, remediation(
        "Auto-hit detectado no proprio arquivo do sensor:\n  - " + "\n  - ".join(self_matches),
        fix_hint="Construa todos os tokens proibidos via concatenacao programatica sem literais adjacentes.",
    )

    assert _is_exempt_historical_path("CHANGELOG.md") is True
    assert _is_exempt_historical_path("docs/plans/governance/plano.md") is True
    assert _is_exempt_historical_path("docs/plans/README.md") is True
    assert _is_exempt_historical_path("docs/plans_extra/arquivo.md") is False
    assert _is_exempt_historical_path(".github/skills/exemplo/SKILL.md") is False

    synthetic_samples = (
        _LEGACY_FIELD_BASE,
        _LEGACY_FIELD_LAZY,
        _LEGACY_FIELD_CONSUMERS,
        f"required_{_LEGACY_FIELD_BASE}_rules.json",
        _LEGACY_LAZY_CLAUSE,
        _LEGACY_GATEWAY_CONSUMER,
        _LEGACY_RULE_UPPER,
        _LEGACY_RULE_LOWER,
        f"Smell {_LEGACY_SMELL_DOT}",
        f"bug-triage{_PD_HYPHEN_SUFFIX}.md",
    )
    for sample in synthetic_samples:
        assert BANNED_TOKEN_REGEX.search(sample) is not None, remediation(
            f"Padrao compilado falhou ao detectar amostra sintetica obrigatoria: {sample!r}",
            fix_hint="Preserve todos os ramos de deteccao em _build_banned_token_regex().",
        )
    assert BANNED_TOKEN_REGEX.search("versao 2.31.0 estavel") is None

    monkeypatch.setattr(shutil, "which", lambda _name: None)
    with pytest.raises(pytest.skip.Exception):
        _collect_tracked_existing_files(REPO_ROOT)
