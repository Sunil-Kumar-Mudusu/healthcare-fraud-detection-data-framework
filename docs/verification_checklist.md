# Verification Checklist

## Test Coverage

- [x] `test_ingestion.py` — 12 tests: file loading, UUID, checksum, source name, error handling
- [x] `test_schema_validator.py` — 12 tests: column presence, types, uniqueness, scoring
- [x] `test_claims_profiler.py` — 12 tests: amount stats, provider/member counts, duplicates
- [x] `test_fraud_rules.py` — 11 tests: each rule type positive/negative, flagged count
- [x] `test_anomaly_detector.py` — 10 tests: IQR, Z-score, missing column, summary fields
- [x] `test_risk_score.py` — 10 tests: score range, level thresholds, component keys, passed
- [x] `test_audit_logger.py` — 9 tests: log/read, field presence, filtering, actor, empty
- [x] `test_lineage_tracker.py` — 8 tests: record/retrieve, fields, filtering, metadata
- [x] `test_metadata_store.py` — 10 tests: initialize, store all types, query, empty states

**Total: 94 tests — all passing**

## Pipeline Verification

Verified with `python examples/sample_pipeline.py` on 2026-05-12:

| Stage | Result |
|---|---|
| Ingestion | 30 rows, 10 columns loaded from sample_claims.csv |
| Schema Validation | Score 75/100 (CLM028 duplicate claim_id detected) |
| Claims Profiling | 30 claims, 11 unique providers, 25 unique members, 2 duplicate rows |
| Fraud Rule Engine | 5/5 rules triggered, 7 flagged claims |
| Anomaly Detection | 5 anomalies (IQR upper bound $1,750) |
| Risk Scoring | 49.42/100, MEDIUM risk |
| Lineage | 6 steps recorded |
| Audit Log | 7 events written |
| SQLite DB | 6 tables populated |

## Fraud Rules Triggered

| Rule | ID | Count |
|---|---|---|
| Duplicate claim (CLM028×2) | FR001 | 1 unique ID |
| High claim amount (>$10K) | FR002 | 3 claims |
| Frequent provider billing (PRV100: 8 claims) | FR003 | 1 provider |
| Repeated member/procedure (MBR003+99213: 3×) | FR004 | 1 pair |
| Missing provider_id (CLM025) | FR005 | 1 claim |

## Risk Score Breakdown

| Component | Weight | Score |
|---|---|---|
| Rule violations (5/5) | 40% | 40.00 |
| Anomaly severity (5/30) | 25% | 4.17 |
| Duplicate indicators (2/30) | 20% | 1.33 |
| Provider billing frequency (8/30) | 10% | 2.67 |
| Data quality issues (score 75/100) | 5% | 1.25 |
| **Total** | | **49.42 / MEDIUM** |

## CI

- [x] GitHub Actions workflow configured for Python 3.11 and 3.12
- [x] Dockerfile present for containerised test runs
