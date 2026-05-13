# Article Mapping

Source: Mudusu, S. K. (2025). Health Insurance Fraud Detection: The Role of Advanced IT
Systems in Preventing and Identifying Fraud. *IJCET — International Journal of Computer
Engineering and Technology*, Vol. 16, No. 1.
https://iaeme.com/MasterAdmin/Journal_uploads/IJCET/VOLUME_16_ISSUE_1/IJCET_16_01_259.pdf

**Transparency note:** This framework was originally conceptualized around February 20, 2025
and later formalized as a GitHub reference implementation based on the published article.

---

## Concept → Implementation

| Article Concept | Module | Implementation Detail |
|---|---|---|
| Claims data ingestion with integrity verification | `ingestion.py` | SHA-256 checksum, UUID4 dataset ID, row/column metadata |
| Schema validation and constraint enforcement | `schema_validator.py` | Required columns, numeric types, claim_id uniqueness |
| Provider and beneficiary behavior profiling | `claims_profiler.py` | Provider/member counts, procedure frequency, duplicate detection |
| Rule-based fraud indicator detection | `fraud_rules.py` | YAML-driven engine: duplicate, high amount, frequent billing, repeated procedure, missing ID |
| Statistical anomaly identification | `anomaly_detector.py` | IQR and Z-score outlier detection on claim amounts |
| Risk stratification and scoring | `risk_score.py` | Weighted 0–100 score with five components |
| Audit trail for compliance | `audit_logger.py` | Immutable JSONL events with actor, action, status |
| Data lineage tracking | `lineage_tracker.py` | Per-stage JSONL records with inputs, outputs, metadata |
| Metadata persistence | `metadata_store.py` | SQLite with six purpose-specific tables |

## Fraud Categories Covered

| Category (Article) | Rule ID | Implementation |
|---|---|---|
| Duplicate claim submission | FR001 | `duplicate_claim` rule |
| Inflated claim amounts | FR002 | `high_claim_amount` rule + IQR anomaly |
| Phantom billing / excessive provider activity | FR003 | `frequent_provider_billing` rule |
| Unnecessary repeated procedures | FR004 | `repeated_member_procedure` rule |
| Missing/false identifiers | FR005 | `missing_identifier` rule |

## Risk Score Formula

```
risk_score = (violations / total_rules) × 40
           + (anomalies / total_claims) × 25
           + (duplicates / total_claims) × 20
           + (max_provider_claims / total_claims) × 10
           + ((100 - schema_score) / 100) × 5
```

Directly derived from the article's multi-factor risk stratification methodology.
