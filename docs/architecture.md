# Architecture

## Pipeline Overview

```
CSV File ──► Ingestion ──► Schema Validation ──► Claims Profiling
                │                  │                    │
                ▼                  ▼                    ▼
           Metadata DB       Schema DB             (in-memory)
                │
                ├──► Fraud Rule Engine ──► Anomaly Detection ──► Risk Scoring
                │           │                     │                   │
                ▼           ▼                     ▼                   ▼
           Fraud DB    Fraud DB            Anomaly DB            Risk DB
                │
                └──────────────── Lineage JSONL + Audit JSONL ────────────────
```

## Modules

**`ingestion`** — reads a CSV claims file, computes SHA-256 checksum (first 16 hex chars),
assigns a UUID4 dataset ID, and returns a `(DataFrame, metadata)` tuple.

**`schema_validator`** — enforces required column presence, null-column checks, claim_amount
numeric validation, and claim_id uniqueness (advisory). Returns scored results with per-check
detail.

**`claims_profiler`** — computes claim amount statistics, provider/member claim counts,
procedure code frequencies, and duplicate claim detection. Returns a profiling dictionary
used downstream by the risk scorer.

**`fraud_rules`** — reads a YAML rules file and evaluates each rule against the DataFrame.
Supports: `duplicate_claim`, `high_claim_amount`, `frequent_provider_billing`,
`repeated_member_procedure`, `missing_identifier`.

**`anomaly_detector`** — detects statistical outliers in claim amounts using IQR (default)
or Z-score. IQR flags values outside `[Q1 - 1.5×IQR, Q3 + 1.5×IQR]`; Z-score flags
values where `|z| > 3`.

**`risk_score`** — computes a 0–100 fraud risk score as a weighted sum:
```
rule_violations          × 40 %
anomaly_severity         × 25 %
duplicate_indicators     × 20 %
provider_billing_freq    × 10 %
data_quality_issues      ×  5 %
```
Risk levels: LOW (<20), MEDIUM (<50), HIGH (<75), CRITICAL (≥75).

**`audit_logger`** — appends immutable JSONL events with timestamp, actor, action,
dataset_id, status, and reason.

**`lineage_tracker`** — appends JSONL lineage records with dataset_id, step, inputs,
outputs, and metadata per pipeline stage.

**`metadata_store`** — SQLite-backed store with six tables: `datasets`, `schema_results`,
`fraud_results`, `anomaly_results`, `risk_scores`, `pipeline_runs`.

## Design Decisions

- **YAML fraud rules**: declarative, human-readable, easy to extend without code changes.
- **JSONL for lineage and audit**: append-only, zero schema migration, readable with any text tool.
- **SQLite for metadata**: queryable without an external database server.
- **IQR as default anomaly method**: more robust than Z-score for small samples with skewed distributions.
- **Weighted risk score**: each component is independently tunable, making the scoring transparent and auditable.
