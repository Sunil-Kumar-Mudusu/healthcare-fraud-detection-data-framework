import pandas as pd
import pytest

from hfddf.anomaly_detector import detect_anomalies


@pytest.fixture()
def normal_df():
    return pd.DataFrame({"claim_amount": [100.0, 110.0, 95.0, 105.0, 100.0, 98.0, 102.0]})


@pytest.fixture()
def outlier_df():
    return pd.DataFrame({"claim_amount": [100.0, 110.0, 95.0, 105.0, 50000.0]})


@pytest.fixture()
def zscore_outlier_df():
    # 20 values near 100, one extreme outlier — z-score clearly exceeds 3
    data = [100.0] * 20 + [10000.0]
    return pd.DataFrame({"claim_amount": data})


def test_returns_dict(normal_df):
    result = detect_anomalies(normal_df)
    assert isinstance(result, dict)


def test_iqr_no_anomalies_clean_data(normal_df):
    result = detect_anomalies(normal_df, method="iqr")
    assert result["anomaly_count"] == 0


def test_iqr_detects_outlier(outlier_df):
    result = detect_anomalies(outlier_df, method="iqr")
    assert result["anomaly_count"] >= 1
    assert 50000.0 in result["anomaly_values"]


def test_zscore_detects_outlier(zscore_outlier_df):
    result = detect_anomalies(zscore_outlier_df, method="zscore")
    assert result["anomaly_count"] >= 1


def test_zscore_no_anomalies_clean(normal_df):
    result = detect_anomalies(normal_df, method="zscore")
    assert result["anomaly_count"] == 0


def test_anomaly_indices_type(outlier_df):
    result = detect_anomalies(outlier_df, method="iqr")
    assert isinstance(result["anomaly_indices"], list)


def test_missing_column_returns_empty():
    df = pd.DataFrame({"other_col": [1, 2, 3]})
    result = detect_anomalies(df, column="claim_amount")
    assert result["anomaly_count"] == 0
    assert result["anomaly_indices"] == []


def test_summary_keys_present(normal_df):
    result = detect_anomalies(normal_df)
    for key in ("mean", "std", "min", "max", "lower_bound", "upper_bound"):
        assert key in result["summary"]


def test_method_recorded(normal_df):
    result = detect_anomalies(normal_df, method="zscore")
    assert result["method"] == "zscore"


def test_column_recorded(normal_df):
    result = detect_anomalies(normal_df, column="claim_amount")
    assert result["column"] == "claim_amount"
