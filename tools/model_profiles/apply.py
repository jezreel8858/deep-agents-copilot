"""apply: resolve o perfil (resolver.py), valida allowlist + D6, journal write-ahead e escrita."""
from __future__ import annotations

from datetime import date
import hashlib
import logging
from pathlib import Path
from typing import Any

from tools.model_profiles import (console, git, hierarchy, resolver, restore, state, summary,
                                  targets, writer)
from tools.model_profiles.errors import RefusalError
from tools.model_profiles.findings import CONFIRM, ERROR, WARN, Finding, has_errors
from tools.model_profiles.planning import Change, Context, ProfilePlan, load_context

logger = logging.getLogger(__name__)


def _resolve(name: str, ctx: Context) -> tuple[dict[str, Any], dict[str, str]]:
    try:
        resolved = resolver.resolve_profile(name, ctx.cfg.get("profiles") or {})
        models: dict[str, str] = {}
        for target in ctx.targets:
            tier = resolver.get_tier_for_key(target.key, ctx.key_to_tier)
            models[target.key] = resolver.resolve_target_model(target.key, tier, resolved)
    except (KeyError, ValueError, TypeError) as exc:
        raise RefusalError(str(exc.args[0]) if exc.args else str(exc), "PROFILE") from exc
    return resolved, models


def _allowlist_findings(models: dict[str, str], ctx: Context) -> list[Finding]:
    return [f for model in sorted(set(models.values())) for f in ctx.allow.check(model)]


def _legacy_profile(name: str, ctx: Context) -> str:
    profiles = ctx.cfg["profiles"]
    while name in ctx.local_names:
        parent = profiles[name].get("extends")
        if parent is None:
            return ""
        name = parent
    return name


def _hierarchy_findings(plan: ProfilePlan, ctx: Context, legacy_profile: str,
                        today: date) -> list[Finding]:
    models = plan.models
    exceptions = {target.key for target in ctx.targets if target.exception}
    found = hierarchy.find_violations(ctx.edges, models, ctx.allow.rank_by_model(), set())
    out = []
    for v in found:
        if v.child in exceptions:
            if ctx.catalog is None or (
                ctx.catalog.legacy_match(legacy_profile, v.parent, models[v.parent], today)
                and ctx.catalog.legacy_match(legacy_profile, v.child, models[v.child], today)
            ):
                continue
            if v.kind == hierarchy.COST_HIERARCHY and ctx.catalog.permits_premium(
                plan.name, v.parent, v.child, models[v.child], today
            ):
                continue
        detail = f"{v.parent} ({models[v.parent]}) -> {v.child} ({models[v.child]})"
        if v.kind == hierarchy.COST_HIERARCHY:
            out.append(Finding("COST_HIERARCHY", f"filho mais caro que o pai: {detail}", ERROR))
        else:
            out.append(Finding("COST_RANK_NULL", f"hierarquia nao verificavel: {detail}", CONFIRM))
    return out


def plan_profile(name: str, ctx: Context, *, evaluation: bool = False) -> ProfilePlan:
    resolved, models = _resolve(name, ctx)
    plan = ProfilePlan(name, resolved, models)
    legacy_profile = _legacy_profile(name, ctx)
    today = date.today()
    if ctx.catalog is not None:
        def eligible(model: str) -> bool:
            entry = ctx.allow.models.get(model)
            return bool(entry and entry.status != "deprecated"
                        and not has_errors(ctx.allow.check(model, today)))

        for key, model in models.items():
            if evaluation and eligible(model) and ctx.catalog.is_candidate(legacy_profile, key, model):
                if not ctx.catalog.legacy_match(legacy_profile, key, model, today):
                    plan.findings.append(Finding("MODEL_EVALUATION",
                                                 f"{key}: {model} em avaliação isolada", WARN))
                continue
            selection, finding = ctx.catalog.select(name, legacy_profile, key, model,
                                                    eligible, today, allow_legacy=not has_errors(
                                                        ctx.allow.check(model, today)))
            models[key] = selection
            if finding is not None:
                plan.findings.append(finding)
    for target in ctx.targets:
        new = models[target.key]
        if new != target.model:
            plan.changes.append(Change(target, new, writer.set_model(target.data, new)))
    plan.findings.extend(_allowlist_findings(models, ctx))
    plan.findings.extend(_hierarchy_findings(plan, ctx, legacy_profile, today))
    return plan


def _guard_state(repo: Path) -> None:
    st = state.load_state(repo)
    if state.is_orphan(st):
        raise RefusalError("journal orfao (apply interrompido); rode doctor --repair", "ORPHAN_JOURNAL")
    if st and st.get("phase") == state.SUSPENDED:
        raise RefusalError(f"perfil '{st.get('profile')}' suspenso; rode resume ou restore antes",
                           "SUSPENDED")
    if st and st.get("phase") == state.APPLIED:
        raise RefusalError(f"perfil '{st.get('profile')}' ativo; rode restore antes", "ACTIVE_PROFILE")


def _guard_git(repo: Path, ctx: Context) -> None:
    busy = git.in_progress(repo)
    if busy:
        raise RefusalError(f"operacao git em andamento: {', '.join(busy)}", "IN_PROGRESS")
    dirty = git.dirty_paths(repo, [t.rel for t in ctx.targets])
    if dirty:
        raise RefusalError(f"alvos com alteracoes locais: {', '.join(dirty)}", "DIRTY")


def _entry(change: Change, heads: dict[str, str]) -> dict[str, Any]:
    rel = change.target.rel
    if rel not in heads:
        raise RefusalError(f"{rel} nao esta versionado em HEAD", "UNTRACKED")
    return {"path": rel, "head_blob": heads[rel], "original_model": change.target.model,
            "variant_model": change.new_model,
            "eol": "crlf" if b"\r\n" in change.target.data else "lf",
            "sha256_after": hashlib.sha256(change.new_data).hexdigest()}


def _rollback(repo: Path, journal: dict[str, Any], exc: Exception) -> int:
    logger.exception("falha durante apply")
    console.fail(f"[APPLY_FAILED] {exc}; revertendo arquivos ja escritos")
    try:
        result = restore.restore_state(repo, journal, False)
        if not result.conflicts:
            restore.mark_restored(repo, journal)
            return 1
    except Exception:  # noqa: BLE001 - journal pendente permite doctor --repair
        logger.exception("rollback falhou")
    console.fail("[ORPHAN_JOURNAL] rollback incompleto; rode doctor --repair")
    return 1


def _planned_sha(change: Change) -> str:
    return hashlib.sha256(change.target.data).hexdigest()


def _verify_plan_unchanged(repo: Path, plan: ProfilePlan) -> None:
    """Pre-flight: nenhum alvo mudou/virou link desde o planejamento (senao [CONFLICT])."""
    for change in plan.changes:
        targets.ensure_confined(repo, change.target.path)
        writer.check_unchanged(change.target.path, _planned_sha(change))


def _execute(repo: Path, plan: ProfilePlan) -> int:
    _verify_plan_unchanged(repo, plan)
    heads = git.head_blobs(repo, [c.target.rel for c in plan.changes])
    files = [_entry(c, heads) for c in plan.changes]
    journal = state.new_state(plan.name, state.profile_hash(plan.resolved),
                              git.head_commit(repo), files)
    state.save_state(repo, journal)  # write-ahead: lista completa antes da 1a escrita
    try:
        for change in plan.changes:
            writer.atomic_write(change.target.path, change.new_data,
                                expected_sha=_planned_sha(change))
    except Exception as exc:  # noqa: BLE001 - BaseException (crash) propaga
        return _rollback(repo, journal, exc)
    state.save_state(repo, state.with_phase(journal, state.APPLIED))
    console.say(f"perfil '{plan.name}' aplicado em {len(plan.changes)} arquivos. "
                "Nao commitar; reverta com `restore`.")
    return 0


def _guard_evaluation(repo: Path, profile: str, ctx: Context) -> None:
    if ctx.catalog is None or profile not in ctx.local_names:
        raise RefusalError("avaliação exige catálogo e perfil local", "MODEL_EVALUATION")
    baseline = git.config_get(repo, "modelprofiles.evaluationbaseline")
    if baseline != git.head_commit(repo):
        raise RefusalError("configure modelprofiles.evaluationBaseline no clone descartável",
                           "MODEL_EVALUATION")
    if (git.config_get(repo, "core.hooksPath") != ".githooks"
            or not (repo / ".githooks/pre-commit").is_file()):
        raise RefusalError("avaliação exige o pre-commit versionado em .githooks", "MODEL_EVALUATION")


def run_apply(repo: Path, profile: str, dry_run: bool, assume_yes: bool,
              *, evaluation: bool = False) -> int:
    ctx = load_context(repo)
    if evaluation:
        _guard_evaluation(repo, profile, ctx)
    plan = plan_profile(profile, ctx, evaluation=evaluation)
    _guard_state(repo)
    _guard_git(repo, ctx)
    console.report(plan.findings)
    if has_errors(plan.findings):
        return 1
    if not plan.changes:
        console.say(f"perfil '{profile}' ja esta refletido nos arquivos; nada a alterar")
        return 0
    summary.print_summary(plan)
    if dry_run:
        return 0
    if not summary.confirm(plan.findings, assume_yes):
        console.say("operacao cancelada; nada foi gravado")
        return 1
    return _execute(repo, plan)


# API reutilizada por suspend.py (resume reaplica sem duplicar a logica)
resolve_profile_models = _resolve
guard_git = _guard_git
execute_plan = _execute
