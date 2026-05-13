def calculate_risk_score(
    fraud_result: dict,
    anomaly_result: dict,
    profile: dict,
    validation_result: dict,
) -> dict:
    components: dict = {}
    score = 0.0

    total_claims = max(profile.get("total_claims", 1), 1)

    # Rule violations — 40 % weight
    violations = fraud_result.get("violations_found", 0)
    total_rules = max(fraud_result.get("total_rules_evaluated", 1), 1)
    violation_rate = min(violations / total_rules, 1.0)
    rule_component = round(violation_rate * 40, 2)
    components["rule_violations"] = rule_component
    score += rule_component

    # Anomaly severity — 25 % weight
    anomaly_count = anomaly_result.get("anomaly_count", 0)
    anomaly_rate = min(anomaly_count / total_claims, 1.0)
    anomaly_component = round(anomaly_rate * 25, 2)
    components["anomaly_severity"] = anomaly_component
    score += anomaly_component

    # Duplicate claim indicators — 20 % weight
    dup_count = profile.get("duplicate_count", 0)
    dup_rate = min(dup_count / total_claims, 1.0)
    dup_component = round(dup_rate * 20, 2)
    components["duplicate_indicators"] = dup_component
    score += dup_component

    # Provider billing frequency — 10 % weight
    provider_counts = profile.get("provider_claim_counts", {})
    max_provider = max(provider_counts.values(), default=0)
    provider_rate = min(max_provider / total_claims, 1.0)
    provider_component = round(provider_rate * 10, 2)
    components["provider_billing_frequency"] = provider_component
    score += provider_component

    # Data quality issues — 5 % weight
    schema_score = validation_result.get("score", 100.0)
    quality_component = round((100.0 - schema_score) / 100.0 * 5, 2)
    components["data_quality_issues"] = quality_component
    score += quality_component

    final_score = round(min(score, 100.0), 2)

    return {
        "risk_score": final_score,
        "risk_level": _risk_level(final_score),
        "components": components,
        "passed": final_score < 30.0,
    }


def _risk_level(score: float) -> str:
    if score < 20:
        return "LOW"
    if score < 50:
        return "MEDIUM"
    if score < 75:
        return "HIGH"
    return "CRITICAL"
