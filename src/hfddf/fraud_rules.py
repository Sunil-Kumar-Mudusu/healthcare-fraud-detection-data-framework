from pathlib import Path

import pandas as pd

from .config import load_yaml
from .exceptions import FraudRuleError


def load_rules(rules_path: str | Path) -> list[dict]:
    config = load_yaml(rules_path)
    return config.get("rules", [])


def apply_fraud_rules(df: pd.DataFrame, rules: list[dict]) -> dict:
    violations: list[dict] = []

    for rule in rules:
        rule_id = rule.get("id", "UNKNOWN")
        rule_type = rule.get("type")

        if rule_type == "duplicate_claim":
            if "claim_id" in df.columns:
                dup_mask = df.duplicated(subset=["claim_id"], keep=False)
                dup_ids = df.loc[dup_mask, "claim_id"].unique().tolist()
                if dup_ids:
                    violations.append({
                        "rule_id": rule_id,
                        "rule_type": rule_type,
                        "description": rule.get("description", "Duplicate claim detected"),
                        "affected_claims": dup_ids,
                        "count": len(dup_ids),
                    })

        elif rule_type == "high_claim_amount":
            if "claim_amount" in df.columns:
                threshold = float(rule.get("threshold", 10000))
                amounts = pd.to_numeric(df["claim_amount"], errors="coerce")
                high = df[amounts > threshold]
                if len(high) > 0:
                    violations.append({
                        "rule_id": rule_id,
                        "rule_type": rule_type,
                        "description": rule.get("description", f"Claim amount exceeds ${threshold:,.0f}"),
                        "affected_claims": high["claim_id"].tolist() if "claim_id" in high.columns else [],
                        "count": len(high),
                        "threshold": threshold,
                    })

        elif rule_type == "frequent_provider_billing":
            if "provider_id" in df.columns:
                threshold = int(rule.get("threshold", 5))
                provider_counts = df["provider_id"].value_counts()
                frequent = provider_counts[provider_counts > threshold]
                if len(frequent) > 0:
                    violations.append({
                        "rule_id": rule_id,
                        "rule_type": rule_type,
                        "description": rule.get("description", f"Provider billed more than {threshold} claims"),
                        "affected_providers": frequent.index.tolist(),
                        "provider_counts": frequent.to_dict(),
                        "count": len(frequent),
                        "threshold": threshold,
                    })

        elif rule_type == "repeated_member_procedure":
            if "member_id" in df.columns and "procedure_code" in df.columns:
                threshold = int(rule.get("threshold", 3))
                grp = df.groupby(["member_id", "procedure_code"]).size()
                repeated = grp[grp > threshold]
                if len(repeated) > 0:
                    violations.append({
                        "rule_id": rule_id,
                        "rule_type": rule_type,
                        "description": rule.get("description", f"Same member/procedure pair billed more than {threshold} times"),
                        "affected_pairs": [
                            {"member_id": k[0], "procedure_code": k[1], "count": int(v)}
                            for k, v in repeated.items()
                        ],
                        "count": len(repeated),
                        "threshold": threshold,
                    })

        elif rule_type == "missing_identifier":
            check_cols = rule.get("columns", ["provider_id", "member_id"])
            for col in check_cols:
                if col in df.columns:
                    blank_mask = df[col].isna() | (df[col].astype(str).str.strip() == "")
                    missing_rows = df[blank_mask]
                    if len(missing_rows) > 0:
                        violations.append({
                            "rule_id": rule_id,
                            "rule_type": rule_type,
                            "description": rule.get("description", f"Missing required identifier: {col}"),
                            "column": col,
                            "affected_claims": (
                                missing_rows["claim_id"].tolist()
                                if "claim_id" in missing_rows.columns
                                else []
                            ),
                            "count": len(missing_rows),
                        })

    return {
        "total_rules_evaluated": len(rules),
        "violations_found": len(violations),
        "violations": violations,
        "flagged_claim_count": sum(v.get("count", 0) for v in violations),
    }
