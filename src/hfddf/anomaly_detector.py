import pandas as pd


def detect_anomalies(
    df: pd.DataFrame,
    method: str = "iqr",
    column: str = "claim_amount",
) -> dict:
    if column not in df.columns:
        return {
            "method": method,
            "column": column,
            "anomaly_count": 0,
            "anomaly_indices": [],
            "anomaly_values": [],
            "summary": {},
        }

    series = pd.to_numeric(df[column], errors="coerce").dropna()

    if len(series) == 0:
        return {
            "method": method,
            "column": column,
            "anomaly_count": 0,
            "anomaly_indices": [],
            "anomaly_values": [],
            "summary": {},
        }

    mean = float(series.mean())
    std = float(series.std()) if len(series) > 1 else 0.0

    if method == "iqr":
        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        anomaly_mask = (series < lower) | (series > upper)

    elif method == "zscore":
        if std == 0:
            anomaly_mask = pd.Series(False, index=series.index)
            lower = mean
            upper = mean
        else:
            z_scores = (series - mean) / std
            anomaly_mask = z_scores.abs() > 3
            lower = mean - 3 * std
            upper = mean + 3 * std

    else:
        anomaly_mask = pd.Series(False, index=series.index)
        lower = float(series.min())
        upper = float(series.max())

    anomaly_indices = series[anomaly_mask].index.tolist()
    anomaly_values = [round(v, 2) for v in series[anomaly_mask].tolist()]

    return {
        "method": method,
        "column": column,
        "anomaly_count": int(anomaly_mask.sum()),
        "anomaly_indices": anomaly_indices,
        "anomaly_values": anomaly_values,
        "summary": {
            "mean": round(mean, 2),
            "std": round(std, 2),
            "min": round(float(series.min()), 2),
            "max": round(float(series.max()), 2),
            "lower_bound": round(lower, 2),
            "upper_bound": round(upper, 2),
        },
    }
