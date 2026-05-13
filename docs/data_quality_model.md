# Data Quality Model

## Schema Validation

`schema_validator.validate_schema()` runs four checks against every claims DataFrame:

| Check | ID | Failure Condition |
|---|---|---|
| Required column presence | `required_columns_present` | Any required column missing from DataFrame |
| No fully-null required columns | `no_fully_null_required_columns` | A required column is entirely null |
| Numeric claim amounts | `claim_amount_numeric` | `claim_amount` contains non-numeric values |
| Unique claim IDs | `claim_id_unique` | Duplicate claim_id values detected |

**Score formula:** `passed_checks / total_checks × 100`

The claim_id uniqueness check is advisory — it flags duplicates in the schema report
but also surfaces them independently in the fraud rule engine (FR001).

## Claims Profiling

`claims_profiler.profile_claims()` computes the following statistics for downstream
use by the risk scorer and reporting:

### Claim Amount Distribution
- count, mean, median, std
- min, max
- 25th, 75th, 95th percentiles

### Provider Behaviour
- Per-provider claim counts
- Top 5 providers by volume

### Member Behaviour
- Per-member claim counts
- Top 5 members by volume

### Procedure Frequency
- Per-procedure-code counts
- Top 5 most billed procedure codes

### Duplicate Detection
- List of claim IDs that appear more than once
- Total count of duplicate rows

## Quality Contribution to Risk Score

The schema score feeds directly into the risk score via the **data quality issues** component:

```
quality_component = (100 - schema_score) / 100 × 5
```

A perfect schema score (100/100) contributes 0 points of risk.
A completely failed schema (0/100) contributes 5 points.

## Sample Dataset

`examples/sample_claims.csv` — 30 rows, 10 columns:
- `claim_id`, `provider_id`, `member_id`, `procedure_code`, `diagnosis_code`
- `claim_amount`, `service_date`, `submission_date`, `claim_status`, `claim_type`

Embedded quality issues (intentional, for demonstration):
- CLM028 appears twice (duplicate claim_id → schema score 75/100)
- CLM025 has a blank `provider_id`
- CLM009, CLM013, CLM023 have amounts > $10,000
- MBR003 + procedure 99213 appears three times
