import pandas as pd


def profile_claims(df: pd.DataFrame) -> dict:
    profile: dict = {}
    profile["total_claims"] = len(df)

    # Claim amount distribution
    if "claim_amount" in df.columns:
        amounts = pd.to_numeric(df["claim_amount"], errors="coerce").dropna()
        profile["claim_amount_stats"] = {
            "count": int(len(amounts)),
            "mean": round(float(amounts.mean()), 2),
            "median": round(float(amounts.median()), 2),
            "std": round(float(amounts.std()), 2),
            "min": round(float(amounts.min()), 2),
            "max": round(float(amounts.max()), 2),
            "p25": round(float(amounts.quantile(0.25)), 2),
            "p75": round(float(amounts.quantile(0.75)), 2),
            "p95": round(float(amounts.quantile(0.95)), 2),
        }

    # Provider-level claim counts
    if "provider_id" in df.columns:
        provider_counts = df["provider_id"].value_counts()
        profile["provider_claim_counts"] = provider_counts.to_dict()
        profile["top_providers"] = provider_counts.head(5).to_dict()
        profile["total_unique_providers"] = int(df["provider_id"].nunique())
    else:
        profile["total_unique_providers"] = 0

    # Member-level claim counts
    if "member_id" in df.columns:
        member_counts = df["member_id"].value_counts()
        profile["member_claim_counts"] = member_counts.to_dict()
        profile["top_members"] = member_counts.head(5).to_dict()
        profile["total_unique_members"] = int(df["member_id"].nunique())
    else:
        profile["total_unique_members"] = 0

    # Procedure code frequency
    if "procedure_code" in df.columns:
        proc_counts = df["procedure_code"].value_counts()
        profile["procedure_code_frequency"] = proc_counts.to_dict()
        profile["top_procedures"] = proc_counts.head(5).to_dict()

    # Duplicate claim detection
    if "claim_id" in df.columns:
        dup_mask = df.duplicated(subset=["claim_id"], keep=False)
        dup_ids = df.loc[dup_mask, "claim_id"].unique().tolist()
        profile["duplicate_claim_ids"] = dup_ids
        profile["duplicate_count"] = int(dup_mask.sum())
    else:
        profile["duplicate_claim_ids"] = []
        profile["duplicate_count"] = 0

    return profile
