import pandas as pd
import pytest

from hfddf.fraud_rules import apply_fraud_rules


def _rule(rule_type, **kwargs):
    return {"id": f"FR_{rule_type}", "type": rule_type, **kwargs}


@pytest.fixture()
def clean_df():
    return pd.DataFrame({
        "claim_id": ["C1", "C2", "C3"],
        "provider_id": ["P1", "P2", "P3"],
        "member_id": ["M1", "M2", "M3"],
        "procedure_code": ["99213", "99214", "99215"],
        "claim_amount": [250.0, 375.0, 520.0],
    })


def test_returns_dict(clean_df):
    result = apply_fraud_rules(clean_df, [])
    assert isinstance(result, dict)


def test_no_rules_no_violations(clean_df):
    result = apply_fraud_rules(clean_df, [])
    assert result["violations_found"] == 0


def test_total_rules_evaluated(clean_df):
    rules = [_rule("duplicate_claim"), _rule("high_claim_amount", threshold=1000)]
    result = apply_fraud_rules(clean_df, rules)
    assert result["total_rules_evaluated"] == 2


def test_duplicate_claim_detected():
    df = pd.DataFrame({
        "claim_id": ["C1", "C1", "C2"],
        "provider_id": ["P1", "P1", "P2"],
        "claim_amount": [100.0, 100.0, 200.0],
    })
    result = apply_fraud_rules(df, [_rule("duplicate_claim")])
    assert result["violations_found"] == 1
    assert "C1" in result["violations"][0]["affected_claims"]


def test_no_duplicate_no_violation(clean_df):
    result = apply_fraud_rules(clean_df, [_rule("duplicate_claim")])
    assert result["violations_found"] == 0


def test_high_claim_amount_detected():
    df = pd.DataFrame({
        "claim_id": ["C1", "C2"],
        "claim_amount": [500.0, 15000.0],
    })
    result = apply_fraud_rules(df, [_rule("high_claim_amount", threshold=10000)])
    assert result["violations_found"] == 1
    assert result["violations"][0]["count"] == 1


def test_high_claim_amount_no_trigger(clean_df):
    result = apply_fraud_rules(clean_df, [_rule("high_claim_amount", threshold=10000)])
    assert result["violations_found"] == 0


def test_frequent_provider_billing_detected():
    df = pd.DataFrame({
        "claim_id": [f"C{i}" for i in range(8)],
        "provider_id": ["P1"] * 8,
        "claim_amount": [100.0] * 8,
    })
    result = apply_fraud_rules(df, [_rule("frequent_provider_billing", threshold=5)])
    assert result["violations_found"] == 1
    assert "P1" in result["violations"][0]["affected_providers"]


def test_repeated_member_procedure_detected():
    df = pd.DataFrame({
        "claim_id": ["C1", "C2", "C3"],
        "member_id": ["M1", "M1", "M1"],
        "procedure_code": ["99213", "99213", "99213"],
        "claim_amount": [250.0, 250.0, 250.0],
    })
    result = apply_fraud_rules(df, [_rule("repeated_member_procedure", threshold=2)])
    assert result["violations_found"] == 1


def test_missing_identifier_detected():
    df = pd.DataFrame({
        "claim_id": ["C1", "C2"],
        "provider_id": [None, "P2"],
        "claim_amount": [100.0, 200.0],
    })
    result = apply_fraud_rules(
        df, [_rule("missing_identifier", columns=["provider_id"])]
    )
    assert result["violations_found"] == 1
    assert result["violations"][0]["count"] == 1


def test_flagged_claim_count_sums_violations():
    df = pd.DataFrame({
        "claim_id": ["C1", "C1", "C2"],
        "provider_id": ["P1", "P1", "P2"],
        "claim_amount": [100.0, 100.0, 15000.0],
    })
    rules = [
        _rule("duplicate_claim"),
        _rule("high_claim_amount", threshold=10000),
    ]
    result = apply_fraud_rules(df, rules)
    assert result["flagged_claim_count"] == 2
