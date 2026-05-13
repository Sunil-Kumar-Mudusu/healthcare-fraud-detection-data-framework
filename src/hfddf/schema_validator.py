from pathlib import Path

import pandas as pd

DEFAULT_REQUIRED_COLUMNS = [
    "claim_id",
    "provider_id",
    "member_id",
    "procedure_code",
    "claim_amount",
    "service_date",
    "submission_date",
]


def validate_schema(df: pd.DataFrame, config: dict | None = None) -> dict:
    required = (
        (config or {}).get("schema", {}).get("required_columns", DEFAULT_REQUIRED_COLUMNS)
    )
    checks: list[dict] = []

    # 1 — Required column presence
    missing_cols = [c for c in required if c not in df.columns]
    checks.append({
        "check": "required_columns_present",
        "passed": len(missing_cols) == 0,
        "detail": "All required columns present"
              if not missing_cols
              else f"Missing columns: {missing_cols}",
    })

    # 2 — No completely null required columns
    null_cols = [
        c for c in required
        if c in df.columns and df[c].isna().all()
    ]
    checks.append({
        "check": "no_fully_null_required_columns",
        "passed": len(null_cols) == 0,
        "detail": "No required column is entirely null"
              if not null_cols
              else f"Fully null columns: {null_cols}",
    })

    # 3 — claim_amount is numeric
    if "claim_amount" in df.columns:
        coerced = pd.to_numeric(df["claim_amount"], errors="coerce")
        non_numeric = int(coerced.isna().sum()) - int(df["claim_amount"].isna().sum())
        amount_ok = non_numeric == 0
        checks.append({
            "check": "claim_amount_numeric",
            "passed": amount_ok,
            "detail": "claim_amount is numeric"
                  if amount_ok
                  else f"claim_amount has {non_numeric} non-numeric value(s)",
        })

    # 4 — claim_id uniqueness (advisory; does not fail schema)
    if "claim_id" in df.columns:
        dup_count = int(df.duplicated(subset=["claim_id"]).sum())
        checks.append({
            "check": "claim_id_unique",
            "passed": dup_count == 0,
            "detail": "All claim IDs are unique"
                  if dup_count == 0
                  else f"{dup_count} duplicate claim ID(s) detected",
        })

    passed_count = sum(1 for c in checks if c["passed"])
    total = len(checks)
    score = round(passed_count / total * 100, 2) if total else 100.0

    return {
        "passed": all(c["passed"] for c in checks),
        "score": score,
        "total_checks": total,
        "passed_checks": passed_count,
        "missing_columns": missing_cols,
        "checks": checks,
    }
