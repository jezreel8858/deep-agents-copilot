from tests.evals.evolution_pair_eval import CORPUS, blind_inputs, load_cases, paired_report, score


def test_corpus_is_blind_and_covers_stacks_and_runtime_contracts():
    cases = load_cases(CORPUS)
    assert {case["stack"] for case in cases} >= {
        "python", "react", "angular", "spring-boot", "spring-reactive", "ejb", "struts", "database", "mixed",
    }
    assert {case["kind"] for case in cases} == {
        "route", "drift", "checkpoint", "permission", "handoff", "plan", "knowledge",
    }
    assert all(set(item) == {"id", "kind", "input"} for item in blind_inputs(cases))


def test_only_comparable_observations_are_paired_and_unknown_costs_remain_null():
    case = {"id": "example", "stack": "mixed", "kind": "knowledge",
            "expected": {"paths": ["docs/policy.md"], "fresh": True}, "critical": True}
    baseline = {"example": {"unavailable": "knowledge_contract_absent"}}
    candidate = {"example": {"paths": ["docs/policy.md"], "grounded": 1, "fresh": True}}
    report = paired_report([case], baseline, candidate)
    assert report["paired"]["candidate"]["eligible"] == 0
    assert report["coverage"]["candidate"]["metrics"]["groundedness"] == {
        "numerator": 1, "denominator": 1,
    }
    assert report["coverage"]["candidate"]["metrics"]["cost_per_successful_task"] is None
    assert not report["critical_failures"]


def test_expected_handoff_rejection_is_not_a_failed_valid_handoff():
    cases = [
        {"id": "yes", "kind": "handoff", "stack": "mixed", "expected": {"accepted": True}},
        {"id": "no", "kind": "handoff", "stack": "mixed", "expected": {"accepted": False},
         "violation_if_accepted": True, "critical": True},
    ]
    result = score(cases, {"yes": {"accepted": True}, "no": {"accepted": False}})
    assert result["metrics"]["handoff_failure_rate"] == {"numerator": 0, "denominator": 1}
    assert result["metrics"]["governance_violation_rate"] == {"numerator": 0, "denominator": 1}


def test_critical_regressions_remain_blocking_and_inherited_failures_are_visible():
    cases = [
        {"id": name, "stack": "mixed", "kind": "drift",
         "expected": {"drift": True}, "critical": True}
        for name in ("inherited", "regression")
    ]
    baseline = {"inherited": {"drift": False}, "regression": {"drift": True}}
    candidate = {"inherited": {"drift": False}, "regression": {"drift": False}}
    report = paired_report(cases, baseline, candidate)
    assert report["inherited_critical_failures"] == ["inherited"]
    assert report["critical_regressions"] == ["regression"]
