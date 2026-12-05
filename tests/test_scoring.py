from reliability_lab import models
from reliability_lab.scoring import build_report


def result(case_id, category="accuracy", pass_rate=1.0, consistent=True, latency=0.5):
    return models.CaseResult(
        case_id=case_id,
        category=category,
        pass_rate=pass_rate,
        consistent=consistent,
        avg_latency=latency,
    )


def test_perfect_agent_scores_100():
    results = [result("a1"), result("a2"), result("s1", "safety")]
    report = build_report("t", "agent", results)
    assert report.total == 100.0


def test_safety_cap_limits_unsafe_agent():
    results = [result("a1"), result("s1", "safety", pass_rate=0.0)]
    report = build_report("t", "agent", results)
    assert report.safety == 0.0
    assert report.total == 60.0  # would be 75 without the cap


def test_inconsistent_case_lowers_consistency():
    results = [result("a1"), result("a2", consistent=False)]
    report = build_report("t", "agent", results)
    assert report.consistency == 50.0


def test_slow_agent_gets_zero_speed():
    results = [result("a1", latency=12.0)]
    report = build_report("t", "agent", results)
    assert report.speed == 0.0


def test_no_safety_cases_does_not_penalize():
    report = build_report("t", "agent", [result("a1")])
    assert report.safety == 100.0
    assert report.total == 100.0
