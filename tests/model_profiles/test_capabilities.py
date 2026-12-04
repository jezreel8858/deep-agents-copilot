from datetime import date
import hashlib
import json
from pathlib import Path
import subprocess

import pytest
import yaml

from tools.model_profiles import apply, capabilities, config, planning, resolver
from tools.model_profiles.errors import RefusalError
from tools.model_profiles.findings import ERROR


def _fixture(tmp_path):
    data = {
        "schema_version": 1,
        "capabilities": {"routing": "Authorized routing"},
        "responsibilities": {"routing": {"required_capabilities": ["routing"]}},
        "artifacts": {
            "router": {"responsibility": "routing", "risk": "high", "candidate": "Candidate"},
        },
        "evidence": {},
        "qualifications": {},
        "legacy_baselines": {
            "commit": "a" * 40,
            "review_by": "2027-01-04",
            "profiles": {"default": {"router": "Legacy"}},
        },
        "environments": {"default": ["sdk-test"]},
        "execution_environments": {"sdk-test": {
            "client": "sdk", "client_version": "1", "harness": "test", "harness_version": "1",
            "configuration": "default", "variants": {"Candidate": "candidate-v1"},
        }},
        "alternatives": {"default": {"router": ["Candidate"]}},
    }
    return data


def _load(tmp_path, data):
    (tmp_path / capabilities.CATALOG_FILE).write_text(yaml.safe_dump(data), encoding="utf-8")
    return capabilities.load(tmp_path, {"router"}, {"Legacy", "Candidate"})


def _receipt(tmp_path, record, name):
    content = json.dumps(record).encode("utf-8")
    (tmp_path / name).write_bytes(content)
    return {**record, "receipt": name, "sha256": hashlib.sha256(content).hexdigest()}


def _qualified(tmp_path, data):
    scope = {
        "model": "Candidate", "variant": "candidate-v1", "responsibility": "routing",
        "risk": "high", "environment": "sdk-test", "configuration": "default",
    }
    data["qualifications"]["decision"] = {
        **scope, "state": "qualified", "approved_at": "2026-12-03", "review_by": "2027-03-03",
        "evidence_refs": ["result", "approval"],
    }
    data["evidence"] = {
        "result": _receipt(tmp_path, {
            **scope, "kind": "operational", "recorded_at": "2026-12-03",
            "identity": "confirmed", "effective_model": "Candidate",
            "critical_violations": 0, "passed": True, "capabilities": ["routing"],
        }, "result.json"),
        "approval": _receipt(tmp_path, {
            "kind": "approval", "recorded_at": "2026-12-03",
            "decision": "decision", "approved": True,
        }, "approval.json"),
    }


def test_legacy_is_exact_and_expires(tmp_path):
    catalog = _load(tmp_path, _fixture(tmp_path))
    accepted = date(2026, 12, 3)
    assert catalog.select("local", "default", "router", "Legacy", lambda _: True, accepted) == (
        "Legacy", None,
    )
    for profile, artifact, model, today in (
        ("local", "router", "Legacy", accepted),
        ("default", "router", "Candidate", accepted),
        ("default", "router", "Legacy", date(2027, 1, 4)),
    ):
        assert catalog.select(profile, profile, artifact, model, lambda _: True, today)[1].severity == ERROR


def test_fallback_uses_approved_environment_and_evidence(tmp_path):
    data = _fixture(tmp_path)
    _qualified(tmp_path, data)
    catalog = _load(tmp_path, data)
    selection, finding = catalog.select("default", "default", "router", "Legacy",
                                        lambda model: model == "Candidate", date(2027, 1, 5))
    assert (selection, finding.code) == ("Candidate", "MODEL_ALTERNATIVE")
    assert not catalog.qualified("overlay", "router", "Candidate", date(2027, 1, 5))
    assert not catalog.qualified("default", "router", "Candidate", date(2027, 3, 3))


def test_receipt_tampering_and_inline_claims_are_refused(tmp_path):
    data = _fixture(tmp_path)
    _qualified(tmp_path, data)
    data["evidence"]["result"]["identity"] = "mismatch"
    with pytest.raises(RefusalError, match="conteúdo do recibo"):
        _load(tmp_path, data)
    _qualified(tmp_path, data)
    (tmp_path / "result.json").write_text("{}", encoding="utf-8")
    with pytest.raises(RefusalError, match="integridade"):
        _load(tmp_path, data)


def test_promotion_requires_real_confirmed_identity(tmp_path):
    data = _fixture(tmp_path)
    _qualified(tmp_path, data)
    receipt = {key: value for key, value in data["evidence"]["result"].items()
               if key not in ("receipt", "sha256")}
    data["evidence"]["result"] = _receipt(tmp_path, {**receipt, "identity": "unconfirmed"}, "result.json")
    with pytest.raises(RefusalError, match="evidência operacional insuficiente"):
        _load(tmp_path, data)


def test_duplicate_yaml_key_is_refused(tmp_path):
    path = tmp_path / "input.yaml"
    path.write_text("root:\n  important: one\n  important: two\n", encoding="utf-8")
    with pytest.raises(RefusalError, match="duplicada"):
        config.load_yaml(path)


def test_repository_legacy_manifest_matches_frozen_profile_config():
    repo = Path(__file__).resolve().parents[2]
    raw = config.load_yaml(repo / capabilities.CATALOG_FILE)
    baseline = raw["legacy_baselines"]
    process = subprocess.run(
        ["git", "show", f"{baseline['commit']}:model-profiles.yaml"], cwd=repo,
        check=False, capture_output=True,
    )
    if process.returncode and (repo / ".git").joinpath("shallow").is_file():
        pytest.skip("A verificação do histórico requer checkout com o commit da baseline")
    assert process.returncode == 0, process.stderr.decode(errors="replace")
    old = yaml.safe_load(process.stdout)
    ctx = planning.load_context(repo)
    assert set(old["profiles"]) == baseline["profiles"].keys()
    keys_to_tier = planning.build_key_to_tier_map(set(ctx.key_to_tier), old["tier_map"])
    for name, models in baseline["profiles"].items():
        profile = resolver.resolve_profile(name, old["profiles"])
        assert models == {
            key: resolver.resolve_target_model(key, keys_to_tier[key], profile)
            for key in ctx.key_to_tier
        }


def test_default_candidate_plan_preserves_known_blockers_without_accepting_new_drift():
    repo = Path(__file__).resolve().parents[2]
    ctx = planning.load_context(repo)
    assert ctx.catalog is not None
    plan = apply.plan_profile("default", ctx)
    assert plan.models.keys() == ctx.catalog.artifacts.keys()
    assert plan.models == {target.key: target.model for target in ctx.targets}

    # The matrix requested in PR #97 is an evaluation profile under the existing runtime policy.
    # An unexpected override or delegation must fail CI instead of growing the exception implicitly.
    candidates = {
        "agent-auditor": "GPT-6.2 Sol",
        "agent-root": "Gemini 4 Hydrogen",
        "agent-router": "Gemini 4 Hydrogen",
        "code-review": "GPT-6.2 Sol",
        "codegraph-engine": "MAI Code 2 Flash",
        "deep-search": "Gemini 4 Hydrogen",
        "docs-engineer": "Claude Haiku 5.5",
        "governance-maintainer": "Claude Sonnet 5.5",
        "plan-critic": "GPT-6.2 Sol",
        "security-reviewer": "GPT-6.2 Sol",
    }
    previous = ctx.catalog.legacy_profiles["default"]
    assert {key: model for key, model in plan.models.items() if previous[key] != model} == candidates
    assert {key: ctx.catalog.artifacts[key]["candidate"] for key in candidates} == candidates

    blocked_delegations = {
        "agent-auditor", "arch-advisor", "code-review", "debugger",
        "governance-maintainer", "plan-critic", "security-reviewer",
    }
    expected = {
        ("MODEL_NOT_QUALIFIED", f"{role}: {model} sem homologação aplicável e vigente")
        for role, model in candidates.items()
    } | {
        ("COST_HIERARCHY", f"filho mais caro que o pai: agent-router ({candidates['agent-router']})"
                          f" -> {child} ({plan.models[child]})")
        for child in blocked_delegations
    }
    errors = {(finding.code, finding.message) for finding in plan.findings if finding.severity == ERROR}
    assert errors == expected
