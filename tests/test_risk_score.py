import pytest

from hfddf.risk_score import calculate_risk_score


def _fraud(violations=0, rules=5, flagged=0):
    return {
        "violations_found": violations,
        "total_rules_evaluated": rules,
        "flagged_claim_count": flagged,
        "violations": [],
    }


def _anomaly(count=0):
    return {"anomaly_count": count, "anomaly_values": [], "anomaly_indices": []}


def _profile(total=100, dup=0, provider_counts=None):
    return {
        "total_claims": total,
        "duplicate_count": dup,
        "provider_claim_counts": provider_counts or {"P1": 2},
    }


def _validation(score=100.0):
    return {"passed": True, "score": score}


def test_returns_dict():
    result = calculate_risk_score(_fraud(), _anomaly(), _profile(), _validation())
    assert isinstance(result, dict)


def test_score_between_0_and_100():
    result = calculate_risk_score(_fraud(5, 5, 10), _anomaly(20), _profile(50, 10), _validation(50))
    assert 0 <= result["risk_score"] <= 100


def test_risk_level_low_no_fraud():
    result = calculate_risk_score(_fraud(0, 5), _anomaly(0), _profile(100, 0), _validation(100))
    assert result["risk_level"] == "LOW"
    assert result["risk_score"] < 20


def test_risk_level_medium():
    result = calculate_risk_score(_fraud(2, 5), _anomaly(5), _profile(50, 2), _validation(80))
    assert result["risk_level"] in ("MEDIUM", "HIGH")


def test_risk_level_high_all_violations():
    result = calculate_risk_score(_fraud(5, 5, 20), _anomaly(10), _profile(30, 5), _validation(60))
    assert result["risk_score"] > 30


def test_passed_true_when_low_risk():
    result = calculate_risk_score(_fraud(0, 5), _anomaly(0), _profile(100, 0), _validation(100))
    assert result["passed"] is True


def test_passed_false_when_high_risk():
    result = calculate_risk_score(_fraud(5, 5, 20), _anomaly(15), _profile(30, 8), _validation(50))
    assert result["passed"] is False


def test_components_present():
    result = calculate_risk_score(_fraud(), _anomaly(), _profile(), _validation())
    for key in (
        "rule_violations",
        "anomaly_severity",
        "duplicate_indicators",
        "provider_billing_frequency",
        "data_quality_issues",
    ):
        assert key in result["components"]


def test_zero_fraud_zero_anomaly_low_score():
    result = calculate_risk_score(_fraud(0, 5), _anomaly(0), _profile(100, 0), _validation(100))
    assert result["risk_score"] < 10


def test_all_rules_fired_pushes_score_up():
    low = calculate_risk_score(_fraud(0, 5), _anomaly(0), _profile(100, 0), _validation(100))
    high = calculate_risk_score(_fraud(5, 5), _anomaly(0), _profile(100, 0), _validation(100))
    assert high["risk_score"] > low["risk_score"]
