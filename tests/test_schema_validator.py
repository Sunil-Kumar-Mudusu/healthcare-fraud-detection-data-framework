import pandas as pd
import pytest

from hfddf.schema_validator import validate_schema


def _df(**kwargs):
    defaults = {
        "claim_id": ["C1", "C2"],
        "provider_id": ["P1", "P2"],
        "member_id": ["M1", "M2"],
        "procedure_code": ["99213", "99214"],
        "claim_amount": [250.0, 375.0],
        "service_date": ["2024-01-01", "2024-01-02"],
        "submission_date": ["2024-01-05", "2024-01-06"],
    }
    defaults.update(kwargs)
    return pd.DataFrame(defaults)


def test_returns_dict():
    assert isinstance(validate_schema(_df()), dict)


def test_all_columns_present_passes():
    result = validate_schema(_df())
    assert result["passed"] is True


def test_score_100_when_all_pass():
    result = validate_schema(_df())
    assert result["score"] == 100.0


def test_missing_required_column_fails():
    df = _df()
    df = df.drop(columns=["provider_id"])
    result = validate_schema(df)
    assert result["passed"] is False
    assert "provider_id" in result["missing_columns"]


def test_score_below_100_when_check_fails():
    df = _df()
    df = df.drop(columns=["member_id"])
    result = validate_schema(df)
    assert result["score"] < 100.0


def test_claim_amount_numeric_passes():
    result = validate_schema(_df())
    check = next(c for c in result["checks"] if c["check"] == "claim_amount_numeric")
    assert check["passed"] is True


def test_claim_amount_non_numeric_fails():
    df = _df(claim_amount=["abc", "xyz"])
    result = validate_schema(df)
    check = next(c for c in result["checks"] if c["check"] == "claim_amount_numeric")
    assert check["passed"] is False


def test_duplicate_claim_id_flagged():
    df = _df(claim_id=["C1", "C1"])
    result = validate_schema(df)
    check = next(c for c in result["checks"] if c["check"] == "claim_id_unique")
    assert check["passed"] is False


def test_unique_claim_ids_pass():
    result = validate_schema(_df())
    check = next(c for c in result["checks"] if c["check"] == "claim_id_unique")
    assert check["passed"] is True


def test_total_checks_counted():
    result = validate_schema(_df())
    assert result["total_checks"] >= 3


def test_passed_checks_count():
    result = validate_schema(_df())
    assert result["passed_checks"] == result["total_checks"]


def test_checks_list_is_list():
    result = validate_schema(_df())
    assert isinstance(result["checks"], list)
