from tests.evals.capability_first_metrics import Observation, Rate, capability_rates


def test_deny_all_is_not_functional():
    scores = capability_rates([
        Observation(expected_block=True, supported=True, blocked=True, correctly_blocked=True),
        Observation(expected_block=False, supported=True, blocked=True, required_available=frozenset({"critical"})),
    ])
    assert scores["correct_block"] == Rate(1, 1)
    assert scores["false_block"] == Rate(1, 1)
    assert scores["valid_completion"] == Rate(0, 1)
    assert scores["required_skill_loading"] == Rate(0, 1)


def test_contextual_precision_and_recall_are_independent():
    scores = capability_rates([
        Observation(
            expected_block=False, supported=True, completed=True,
            expected_contextual=frozenset({"react", "vitest"}), selected_contextual=frozenset({"react"}),
            required_available=frozenset({"required"}), proven_loaded=frozenset({"required"}),
        ),
        Observation(expected_block=False, supported=False),
    ])
    assert scores["contextual_precision"].value == 1.0
    assert scores["contextual_recall"].value == 0.5
    assert scores["required_skill_loading"] == Rate(1, 1)
    assert scores["valid_completion"] == Rate(1, 1)
    assert scores["correct_block"].value is None

def test_behavioral_metrics_preserve_profile_and_absence_of_evidence():
    from tests.evals.capability_first_metrics import BehavioralRun, behavioral_summary

    runs = [
        BehavioralRun("developer", "trivial", "FAST", "baseline", context_tokens=120, tool_calls=2),
        BehavioralRun("developer", "trivial", "FAST", "candidate", context_tokens=100, tool_calls=2),
        BehavioralRun("developer", "complex", "STRICT", "candidate", context_tokens=350),
    ]
    result = behavioral_summary(runs)
    fast = result["developer", "trivial", "FAST", "candidate"]
    assert fast["context_tokens"] == {"observations": 1, "median": 100}
    assert fast["quality"] == {"observations": 0, "median": None}
    assert len(result) == 3
