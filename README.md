# Healthcare Fraud Detection Data Framework

A reference implementation of the healthcare insurance fraud detection methodology described in:

> Mudusu, S. K. (2025). Health Insurance Fraud Detection: The Role of Advanced IT Systems in
> Preventing and Identifying Fraud. *IJCET — International Journal of Computer Engineering and
> Technology*, Vol. 16, No. 1.
> https://iaeme.com/MasterAdmin/Journal_uploads/IJCET/VOLUME_16_ISSUE_1/IJCET_16_01_259.pdf

**Transparency note:** This framework was originally conceptualized around February 20, 2025
and later formalized as a GitHub reference implementation based on the published article.

---

## Overview

Healthcare insurance fraud costs payers billions of dollars annually. This framework provides a
modular, six-stage data pipeline that combines rule-based fraud detection with statistical
anomaly identification and transparent risk scoring — operationalizing the multi-layer
detection approach described in the article.

### Six-Stage Pipeline

| Stage | Module | Purpose |
|---|---|---|
| 1. Ingestion | `ingestion` | Load CSV claims, compute checksum, assign UUID dataset ID |
| 2. Schema Validation | `schema_validator` | Enforce required fields, numeric types, claim_id uniqueness |
| 3. Claims Profiling | `claims_profiler` | Distribution stats, provider/member behaviour, duplicate detection |
| 4. Fraud Rule Engine | `fraud_rules` | YAML-driven: duplicate claims, high amounts, frequent billing, repeated procedures, missing identifiers |
| 5. Anomaly Detection | `anomaly_detector` | IQR / Z-score outlier detection on claim amounts |
| 6. Risk Scoring | `risk_score` | Weighted 0–100 fraud risk score with five components |

Supporting services — **audit logging**, **lineage tracking**, and **SQLite metadata storage**
— operate transparently across every stage.

---

## Architecture

```
CSV Claims ──► Ingestion ──► Schema Validation ──► Claims Profiling
                                                          │
                                        ┌─────────────────┘
                                        ▼
                              Fraud Rule Engine ──► Anomaly Detector ──► Risk Score
                                        │
                          ┌─────────────┴───────────────────────────────────────┐
                          ▼                                                     ▼
                  Audit Log (JSONL)                               Lineage Log (JSONL)
                          │
                          ▼
                  SQLite Metadata Store
```

---

## Project Structure

```
healthcare-fraud-detection-data-framework/
├── src/hfddf/
│   ├── __init__.py
│   ├── exceptions.py         # Domain exception hierarchy
│   ├── config.py             # YAML loader
│   ├── ingestion.py          # CSV ingestion + metadata
│   ├── schema_validator.py   # Required fields, type checks
│   ├── claims_profiler.py    # Statistical profiling
│   ├── fraud_rules.py        # Rule engine (YAML-driven)
│   ├── anomaly_detector.py   # IQR / Z-score detection
│   ├── risk_score.py         # 0–100 weighted risk score
│   ├── audit_logger.py       # Immutable JSONL audit events
│   ├── lineage_tracker.py    # JSONL lineage records
│   └── metadata_store.py     # SQLite persistence
├── tests/                    # 94 pytest tests
├── examples/
│   ├── sample_pipeline.py    # End-to-end demonstration
│   ├── sample_claims.csv     # 30-claim dataset with fraud patterns
│   └── fraud_rules.yaml      # Declarative fraud rule configuration
├── docs/
│   ├── architecture.md
│   ├── article_mapping.md
│   ├── fraud_detection_model.md
│   ├── data_quality_model.md
│   ├── verification_checklist.md
│   └── test_results.md
├── .github/workflows/ci.yml
├── Dockerfile
└── pyproject.toml
```

---

## Installation

```bash
git clone https://github.com/Sunil-Kumar-Mudusu/healthcare-fraud-detection-data-framework
cd healthcare-fraud-detection-data-framework
pip install -e ".[dev]"
```

---

## Quick Start

```bash
# Run all tests
pytest -q

# Run the end-to-end pipeline demo
python examples/sample_pipeline.py
```

---

## Fraud Rules Configuration

Fraud rules are declared in `examples/fraud_rules.yaml` — no code changes required to add
or modify detection logic:

```yaml
rules:
  - id: FR001
    type: duplicate_claim
    description: "Claim ID appears more than once in the dataset"

  - id: FR002
    type: high_claim_amount
    threshold: 10000
    description: "Claim amount exceeds $10,000"

  - id: FR003
    type: frequent_provider_billing
    threshold: 5
    description: "Provider submitted more than 5 claims in this batch"

  - id: FR004
    type: repeated_member_procedure
    threshold: 2
    description: "Same member/procedure pair billed more than twice"

  - id: FR005
    type: missing_identifier
    columns: [provider_id, member_id]
    description: "Required claim identifier is blank"
```

### Supported rule types

| Type | Key Parameters |
|---|---|
| `duplicate_claim` | — |
| `high_claim_amount` | `threshold` (float) |
| `frequent_provider_billing` | `threshold` (int) |
| `repeated_member_procedure` | `threshold` (int) |
| `missing_identifier` | `columns` (list) |

---

## Example Output

```
============================================================
  Healthcare Fraud Detection Data Framework — Pipeline Run
============================================================

  Pipeline   : healthcare_fraud_detection
  Source     : sample_claims.csv

[4] Fraud Rule Engine
    rules evaluated: 5
    violations     : 5
    flagged claims : 7
    • [FR001] Claim ID appears more than once (n=1)
    • [FR002] Claim amount exceeds $10,000 (n=3)
    • [FR003] Provider submitted more than 5 claims (n=1)
    • [FR004] Same member received same procedure >2× (n=1)
    • [FR005] Required identifier is blank (n=1)

[6] Risk Score
    score          : 49.42/100
    level          : MEDIUM

============================================================
  VERIFICATION SUMMARY
============================================================
  Schema          : WARNINGS (75.0/100)
  Fraud Violations: 5 / 5 rules triggered
  Anomalies       : 5 claim(s) outside normal range
  Risk Score      : 49.42/100 (MEDIUM)
  Lineage Steps   : 6
  Audit Events    : 7
============================================================
```

---

## Risk Score Formula

```
risk_score = (rule_violations / total_rules) × 40
           + (anomalies / total_claims)       × 25
           + (duplicates / total_claims)      × 20
           + (max_provider / total_claims)    × 10
           + ((100 - schema_score) / 100)     ×  5
```

Risk levels: **LOW** (<20) · **MEDIUM** (<50) · **HIGH** (<75) · **CRITICAL** (≥75)

---

## Tests

```bash
pytest -q
# 94 passed in 0.91s
```

---

## Verification Checklist

- [x] 94 tests pass across 9 test modules
- [x] End-to-end pipeline runs on sample_claims.csv
- [x] All 5 fraud rules triggered on sample dataset
- [x] 5 IQR anomalies detected
- [x] Risk score 49.42/100 (MEDIUM)
- [x] SQLite metadata store populated with 6 tables
- [x] JSONL audit log and lineage file written
- [x] GitHub Actions CI configured for Python 3.11 and 3.12

---

## License

MIT — see [LICENSE](LICENSE).

---

## Citation

```bibtex
@article{mudusu2025fraud,
  author  = {Mudusu, Sunil Kumar},
  title   = {Health Insurance Fraud Detection: The Role of Advanced IT Systems
             in Preventing and Identifying Fraud},
  journal = {International Journal of Computer Engineering and Technology (IJCET)},
  volume  = {16},
  number  = {1},
  year    = {2025},
  url     = {https://iaeme.com/MasterAdmin/Journal_uploads/IJCET/VOLUME_16_ISSUE_1/IJCET_16_01_259.pdf}
}
```
