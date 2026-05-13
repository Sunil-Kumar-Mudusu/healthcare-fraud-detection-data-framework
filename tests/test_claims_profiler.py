import pandas as pd
import pytest

from hfddf.claims_profiler import profile_claims


@pytest.fixture()
def base_df():
    return pd.DataFrame({
        "claim_id": ["C1", "C2", "C3", "C4", "C4"],
        "provider_id": ["P1", "P1", "P2", "P3", "P3"],
        "member_id": ["M1", "M2", "M1", "M3", "M3"],
        "procedure_code": ["99213", "99214", "99213", "99215", "99215"],
        "claim_amount": [250.0, 375.0, 250.0, 520.0, 520.0],
    })


def test_returns_dict(base_df):
    assert isinstance(profile_claims(base_df), dict)


def test_total_claims(base_df):
    profile = profile_claims(base_df)
    assert profile["total_claims"] == 5


def test_claim_amount_stats_present(base_df):
    profile = profile_claims(base_df)
    stats = profile["claim_amount_stats"]
    for key in ("count", "mean", "median", "std", "min", "max", "p25", "p75", "p95"):
        assert key in stats


def test_claim_amount_mean(base_df):
    profile = profile_claims(base_df)
    assert profile["claim_amount_stats"]["mean"] == round(
        (250 + 375 + 250 + 520 + 520) / 5, 2
    )


def test_provider_claim_counts(base_df):
    profile = profile_claims(base_df)
    counts = profile["provider_claim_counts"]
    assert counts["P1"] == 2
    assert counts["P3"] == 2


def test_total_unique_providers(base_df):
    profile = profile_claims(base_df)
    assert profile["total_unique_providers"] == 3


def test_member_claim_counts(base_df):
    profile = profile_claims(base_df)
    assert profile["member_claim_counts"]["M1"] == 2


def test_total_unique_members(base_df):
    profile = profile_claims(base_df)
    assert profile["total_unique_members"] == 3


def test_procedure_code_frequency(base_df):
    profile = profile_claims(base_df)
    assert profile["procedure_code_frequency"]["99213"] == 2


def test_duplicate_detection(base_df):
    profile = profile_claims(base_df)
    assert profile["duplicate_count"] == 2
    assert "C4" in profile["duplicate_claim_ids"]


def test_no_duplicates():
    df = pd.DataFrame({
        "claim_id": ["A1", "A2", "A3"],
        "claim_amount": [100.0, 200.0, 300.0],
    })
    profile = profile_claims(df)
    assert profile["duplicate_count"] == 0
    assert profile["duplicate_claim_ids"] == []


def test_top_providers(base_df):
    profile = profile_claims(base_df)
    assert "top_providers" in profile
    assert isinstance(profile["top_providers"], dict)
