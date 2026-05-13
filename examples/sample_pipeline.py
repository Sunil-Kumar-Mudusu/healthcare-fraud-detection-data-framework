#!/usr/bin/env python3
"""
End-to-end demonstration of the Healthcare Fraud Detection Data Framework.

Based on: Mudusu, S. K. (2025). Health Insurance Fraud Detection: The Role of
Advanced IT Systems in Preventing and Identifying Fraud.
IJCET — International Journal of Computer Engineering and Technology, Vol. 16, No. 1.
https://iaeme.com/MasterAdmin/Journal_uploads/IJCET/VOLUME_16_ISSUE_1/IJCET_16_01_259.pdf
"""
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hfddf.anomaly_detector import detect_anomalies
from hfddf.audit_logger import log_event
from hfddf.claims_profiler import profile_claims
from hfddf.fraud_rules import apply_fraud_rules, load_rules
from hfddf.ingestion import ingest_claims
from hfddf.lineage_tracker import record_lineage
from hfddf.metadata_store import (
    initialize_store,
    store_anomaly_result,
    store_dataset,
    store_fraud_result,
    store_pipeline_run,
    store_risk_score,
    store_schema_result,
)
from hfddf.risk_score import calculate_risk_score
from hfddf.schema_validator import validate_schema

EXAMPLES_DIR = Path(__file__).parent
CLAIMS_FILE = EXAMPLES_DIR / "sample_claims.csv"
RULES_FILE = EXAMPLES_DIR / "fraud_rules.yaml"
DB_PATH = EXAMPLES_DIR / "pipeline_run.db"
LOG_PATH = EXAMPLES_DIR / "pipeline_audit.jsonl"
LINEAGE_PATH = EXAMPLES_DIR / "pipeline_lineage.jsonl"

for artifact in [DB_PATH, LOG_PATH, LINEAGE_PATH]:
    if artifact.exists():
        artifact.unlink()


def sep(char="="):
    print(char * 60)


def main():
    run_id = str(uuid.uuid4())

    sep()
    print("  Healthcare Fraud Detection Data Framework — Pipeline Run")
    sep()
    print()

    # ── Stage 1: Ingestion ──────────────────────────────────────
    df, metadata = ingest_claims(CLAIMS_FILE)
    dataset_id = metadata["dataset_id"]

    initialize_store(DB_PATH)
    store_dataset(metadata, DB_PATH)
    log_event(
        "ingest", dataset_id, "success",
        f"Loaded {metadata['row_count']} claims from {metadata['source_name']}",
        log_path=LOG_PATH,
    )
    record_lineage(
        dataset_id, "ingestion",
        [str(CLAIMS_FILE)], ["raw_claims"],
        {"row_count": metadata["row_count"]},
        lineage_path=LINEAGE_PATH,
    )

    # ── Stage 2: Schema Validation ──────────────────────────────
    schema_result = validate_schema(df)
    store_schema_result(dataset_id, schema_result, DB_PATH)
    log_event(
        "validate_schema", dataset_id,
        "success" if schema_result["passed"] else "warning",
        f"Schema score: {schema_result['score']}/100",
        log_path=LOG_PATH,
    )
    record_lineage(
        dataset_id, "schema_validation",
        ["raw_claims"], ["validated_claims"],
        {"passed": schema_result["passed"], "score": schema_result["score"]},
        lineage_path=LINEAGE_PATH,
    )

    # ── Stage 3: Claims Profiling ───────────────────────────────
    profile = profile_claims(df)
    log_event(
        "profile_claims", dataset_id, "success",
        f"Profiled {profile['total_claims']} claims; "
        f"{profile.get('duplicate_count', 0)} duplicate row(s) detected",
        log_path=LOG_PATH,
    )
    record_lineage(
        dataset_id, "claims_profiling",
        ["validated_claims"], ["profiled_claims"],
        {
            "total_claims": profile["total_claims"],
            "duplicate_count": profile.get("duplicate_count", 0),
            "unique_providers": profile["total_unique_providers"],
        },
        lineage_path=LINEAGE_PATH,
    )

    # ── Stage 4: Fraud Rule Engine ──────────────────────────────
    rules = load_rules(RULES_FILE)
    fraud_result = apply_fraud_rules(df, rules)
    store_fraud_result(dataset_id, fraud_result, DB_PATH)
    log_event(
        "fraud_rules", dataset_id,
        "warning" if fraud_result["violations_found"] > 0 else "success",
        f"{fraud_result['violations_found']} rule violation(s) found; "
        f"{fraud_result['flagged_claim_count']} flagged claims",
        log_path=LOG_PATH,
    )
    record_lineage(
        dataset_id, "fraud_rules",
        ["profiled_claims"], ["fraud_flagged_claims"],
        {"violations": fraud_result["violations_found"]},
        lineage_path=LINEAGE_PATH,
    )

    # ── Stage 5: Anomaly Detection ──────────────────────────────
    anomaly_result = detect_anomalies(df, method="iqr", column="claim_amount")
    store_anomaly_result(dataset_id, anomaly_result, DB_PATH)
    log_event(
        "anomaly_detection", dataset_id, "success",
        f"{anomaly_result['anomaly_count']} anomalous claim amount(s) detected (IQR)",
        log_path=LOG_PATH,
    )
    record_lineage(
        dataset_id, "anomaly_detection",
        ["fraud_flagged_claims"], ["anomaly_scored_claims"],
        {"method": "iqr", "anomaly_count": anomaly_result["anomaly_count"]},
        lineage_path=LINEAGE_PATH,
    )

    # ── Stage 6: Risk Scoring ────────────────────────────────────
    risk_result = calculate_risk_score(fraud_result, anomaly_result, profile, schema_result)
    store_risk_score(dataset_id, risk_result, DB_PATH)
    log_event(
        "risk_scoring", dataset_id, "success",
        f"Fraud risk score: {risk_result['risk_score']}/100 ({risk_result['risk_level']})",
        log_path=LOG_PATH,
    )
    record_lineage(
        dataset_id, "risk_scoring",
        ["anomaly_scored_claims"], ["risk_scored_claims"],
        {"risk_score": risk_result["risk_score"], "risk_level": risk_result["risk_level"]},
        lineage_path=LINEAGE_PATH,
    )

    # ── Finalise ─────────────────────────────────────────────────
    summary = {
        "run_id": run_id,
        "pipeline_name": "healthcare_fraud_detection",
        "dataset_id": dataset_id,
        "source_name": metadata["source_name"],
        "status": "success",
        "stages": {
            "ingestion": {
                "rows": metadata["row_count"],
                "columns": metadata["column_count"],
                "checksum": metadata["checksum"],
            },
            "schema_validation": {
                "passed": schema_result["passed"],
                "score": schema_result["score"],
                "checks": schema_result["total_checks"],
            },
            "claims_profiling": {
                "total_claims": profile["total_claims"],
                "duplicate_count": profile.get("duplicate_count", 0),
                "unique_providers": profile["total_unique_providers"],
                "unique_members": profile["total_unique_members"],
            },
            "fraud_rules": {
                "rules_evaluated": fraud_result["total_rules_evaluated"],
                "violations_found": fraud_result["violations_found"],
                "flagged_claims": fraud_result["flagged_claim_count"],
            },
            "anomaly_detection": {
                "method": anomaly_result["method"],
                "anomaly_count": anomaly_result["anomaly_count"],
                "upper_bound": anomaly_result["summary"].get("upper_bound", 0),
            },
            "risk_scoring": {
                "score": risk_result["risk_score"],
                "level": risk_result["risk_level"],
                "components": risk_result["components"],
            },
        },
        "lineage_steps": 6,
        "audit_events": 6,
    }
    store_pipeline_run(run_id, summary, DB_PATH)
    log_event(
        "pipeline_complete", dataset_id, "success",
        f"Pipeline complete. Risk: {risk_result['risk_score']}/100 ({risk_result['risk_level']})",
        log_path=LOG_PATH,
    )

    # ── Print report ─────────────────────────────────────────────
    s = summary["stages"]

    print(f"  Pipeline   : {summary['pipeline_name']}")
    print(f"  Run ID     : {summary['run_id']}")
    print(f"  Dataset ID : {summary['dataset_id']}")
    print(f"  Source     : {summary['source_name']}")
    print()

    print("[1] Ingestion")
    ing = s["ingestion"]
    print(f"    rows           : {ing['rows']}")
    print(f"    columns        : {ing['columns']}")
    print(f"    checksum       : {ing['checksum']}...")
    print()

    print("[2] Schema Validation")
    val = s["schema_validation"]
    print(f"    passed         : {val['passed']}")
    print(f"    score          : {val['score']}/100")
    print(f"    checks run     : {val['checks']}")
    print()

    print("[3] Claims Profiling")
    prf = s["claims_profiling"]
    print(f"    total claims   : {prf['total_claims']}")
    print(f"    unique providers: {prf['unique_providers']}")
    print(f"    unique members : {prf['unique_members']}")
    print(f"    duplicate rows : {prf['duplicate_count']}")
    print()

    print("[4] Fraud Rule Engine")
    frd = s["fraud_rules"]
    print(f"    rules evaluated: {frd['rules_evaluated']}")
    print(f"    violations     : {frd['violations_found']}")
    print(f"    flagged claims : {frd['flagged_claims']}")
    for v in fraud_result["violations"]:
        print(f"    • [{v['rule_id']}] {v['description']} (n={v['count']})")
    print()

    print("[5] Anomaly Detection")
    anom = s["anomaly_detection"]
    print(f"    method         : {anom['method'].upper()}")
    print(f"    anomalies found: {anom['anomaly_count']}")
    print(f"    upper bound    : ${anom['upper_bound']:,.2f}")
    print()

    print("[6] Risk Score")
    rsk = s["risk_scoring"]
    print(f"    score          : {rsk['score']}/100")
    print(f"    level          : {rsk['level']}")
    for k, v in rsk["components"].items():
        print(f"    • {k:<30}: {v}")
    print()

    sep()
    print("  VERIFICATION SUMMARY")
    sep()
    print(f"  Pipeline        : {summary['pipeline_name']}")
    print(f"  Status          : {summary['status'].upper()}")
    print(f"  Schema          : {'PASSED' if val['passed'] else 'WARNINGS'} ({val['score']}/100)")
    print(f"  Fraud Violations: {frd['violations_found']} / {frd['rules_evaluated']} rules triggered")
    print(f"  Anomalies       : {anom['anomaly_count']} claim(s) outside normal range")
    print(f"  Risk Score      : {rsk['score']}/100 ({rsk['level']})")
    print(f"  Lineage Steps   : {summary['lineage_steps']}")
    print(f"  Audit Events    : {summary['audit_events'] + 1}")
    sep()


if __name__ == "__main__":
    main()
