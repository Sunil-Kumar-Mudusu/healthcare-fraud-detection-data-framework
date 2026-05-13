# Fraud Detection Model

## Overview

Fraud detection in this framework operates through two complementary layers:
a **rule-based engine** for known fraud patterns and a **statistical anomaly detector**
for unusual claim behaviour that rules alone may miss.

## Rule-Based Engine

Rules are declared in `examples/fraud_rules.yaml` and evaluated by `fraud_rules.apply_fraud_rules()`.

### Rule Types

#### `duplicate_claim`
Detects claim IDs that appear more than once in the dataset batch.
```yaml
- id: FR001
  type: duplicate_claim
  description: "Claim ID appears more than once in the dataset"
```
**Detection logic:** `df.duplicated(subset=["claim_id"], keep=False)`

#### `high_claim_amount`
Flags claims whose amount exceeds a configurable threshold.
```yaml
- id: FR002
  type: high_claim_amount
  threshold: 10000
```
**Detection logic:** `claim_amount > threshold` after numeric coercion

#### `frequent_provider_billing`
Flags providers who submitted more than `threshold` claims in the dataset batch.
```yaml
- id: FR003
  type: frequent_provider_billing
  threshold: 5
```
**Detection logic:** `provider_id.value_counts() > threshold`

#### `repeated_member_procedure`
Detects member/procedure combinations that exceed a frequency threshold.
```yaml
- id: FR004
  type: repeated_member_procedure
  threshold: 2
```
**Detection logic:** `groupby(["member_id","procedure_code"]).size() > threshold`

#### `missing_identifier`
Flags rows with a blank or null `provider_id` or `member_id`.
```yaml
- id: FR005
  type: missing_identifier
  columns: [provider_id, member_id]
```
**Detection logic:** `isna() | str.strip() == ""`

## Anomaly Detector

The anomaly detector (`anomaly_detector.detect_anomalies()`) operates on claim amounts
independently of the rule engine.

### IQR Method (default)

```
Q1 = 25th percentile
Q3 = 75th percentile
IQR = Q3 - Q1
lower = Q1 - 1.5 × IQR
upper = Q3 + 1.5 × IQR
anomaly = claim_amount < lower OR claim_amount > upper
```

IQR is preferred for small samples with skewed distributions because it is not distorted
by the outliers it is trying to detect.

### Z-Score Method

```
z = (claim_amount - mean) / std
anomaly = |z| > 3
```

Z-score is effective for larger, normally distributed datasets but can underperform
when a small number of extreme outliers inflate the mean and standard deviation.

## Sample Dataset Results

Applied to `examples/sample_claims.csv` (30 claims):

| Rule | ID | Triggered | Affected |
|---|---|---|---|
| Duplicate claim | FR001 | Yes | CLM028 (×2) |
| High claim amount | FR002 | Yes | CLM009, CLM013, CLM023 (>$10K) |
| Frequent provider | FR003 | Yes | PRV100 (8 claims) |
| Repeated member/procedure | FR004 | Yes | MBR003 + 99213 (3×) |
| Missing identifier | FR005 | Yes | CLM025 (blank provider_id) |

IQR upper bound: **$1,750** — claims above this threshold (4200, 15000, 18500, 22000, 4200)
are flagged as statistical anomalies.
