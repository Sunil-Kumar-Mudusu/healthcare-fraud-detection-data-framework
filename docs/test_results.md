# Test Results

Verified on: 2026-05-12
Platform: Windows 11, Python 3.14
Command: `pytest -q`

## pytest output

```
94 passed in 0.91s
```

## Pipeline demo output

Command: `python examples/sample_pipeline.py`

```
============================================================
  Healthcare Fraud Detection Data Framework — Pipeline Run
============================================================

  Pipeline   : healthcare_fraud_detection
  Run ID     : 3f68286e-26ea-43d7-9289-c3a75baf0359
  Dataset ID : 7b6108ac-d9dd-45da-85ad-f11dadbc19cf
  Source     : sample_claims.csv

[1] Ingestion
    rows           : 30
    columns        : 10
    checksum       : c894f7b342b3bcc0...

[2] Schema Validation
    passed         : False
    score          : 75.0/100
    checks run     : 4

[3] Claims Profiling
    total claims   : 30
    unique providers: 11
    unique members : 25
    duplicate rows : 2

[4] Fraud Rule Engine
    rules evaluated: 5
    violations     : 5
    flagged claims : 7
    • [FR001] Claim ID appears more than once in the dataset (n=1)
    • [FR002] Claim amount exceeds $10,000 — requires manual review (n=3)
    • [FR003] Provider submitted more than 5 claims in this dataset batch (n=1)
    • [FR004] Same member received the same procedure more than twice (n=1)
    • [FR005] Required claim identifier (provider_id or member_id) is blank (n=1)

[5] Anomaly Detection
    method         : IQR
    anomalies found: 5
    upper bound    : $1,750.00

[6] Risk Score
    score          : 49.42/100
    level          : MEDIUM
    • rule_violations               : 40.0
    • anomaly_severity              : 4.17
    • duplicate_indicators          : 1.33
    • provider_billing_frequency    : 2.67
    • data_quality_issues           : 1.25

============================================================
  VERIFICATION SUMMARY
============================================================
  Pipeline        : healthcare_fraud_detection
  Status          : SUCCESS
  Schema          : WARNINGS (75.0/100)
  Fraud Violations: 5 / 5 rules triggered
  Anomalies       : 5 claim(s) outside normal range
  Risk Score      : 49.42/100 (MEDIUM)
  Lineage Steps   : 6
  Audit Events    : 7
============================================================
```

## Notes

- Schema score 75/100 because CLM028 appears twice (claim_id_unique check fails).
- All 5 fraud rules trigger: duplicate claim (CLM028), high amounts (CLM009/CLM013/CLM023),
  frequent provider (PRV100: 8 claims), repeated member/procedure (MBR003+99213×3),
  missing provider_id (CLM025).
- IQR upper bound $1,750; claims of $4,200, $15,000, $18,500, $22,000, $4,200 flagged.
- Risk score 49.42/100 (MEDIUM): borderline case warranting investigator review.
- Run ID and Dataset ID are UUID4-generated and differ between runs.
