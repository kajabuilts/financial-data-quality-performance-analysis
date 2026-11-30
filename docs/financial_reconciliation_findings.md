# Financial Reconciliation Findings

## Objective

Assess the completeness, accuracy and consistency
of financial records through reproducible
SQL-based financial controls.

## Initial Control Results

| Control | Exceptions | Status |
|---|---:|---|
| Invoice arithmetic | 0 | PASS |
| Invalid due dates | 0 | PASS |
| Missing ledger entries | 15 | REVIEW |
| Unbalanced journals | 10 | REVIEW |
| Cost center mismatches | 15 | REVIEW |

## Preliminary Financial Findings

- Unmatched payments: EUR 1,500.00
- Absolute journal imbalance: EUR 125.00
- Net journal imbalance: EUR 100.00

## Advanced Reconciliation

The advanced control framework includes:

- Tax amount validation
- Net amount reconciliation
- Tax ledger reconciliation
- Gross amount reconciliation
- Account classification review
- Posting period review

## Methodological Limitations

All financial and tax rules are simplified
assumptions for a synthetic case study.

Duplicate invoice identifiers are excluded
from controls requiring unambiguous joins.

Missing ledger entries are investigated
separately as completeness exceptions.

Control findings may overlap and must not
be aggregated into a single financial loss.

Posting period differences require contextual
review and do not automatically indicate errors.

## Advanced Control Results

| Control | Exceptions | Absolute difference (EUR) | Status |
|---|---:|---:|---|
| C07 Tax amount validation | 15 | 149.85 | REVIEW |
| C08 Net amount reconciliation | 25 | 687.50 | REVIEW |
| C09 Tax ledger reconciliation | 15 | 149.85 | REVIEW |
| C10 Gross amount reconciliation | 30 | 712.35 | REVIEW |
| C11 Unexpected ledger accounts | 0 | N/A | PASS |
| C12 Posting period mismatch | 903 | N/A | REVIEW |

## Key Findings

- Tax discrepancies follow a recurring EUR 9.99 pattern.
- Net ledger amounts exceed corresponding invoice
  amounts by EUR 687.50 across flagged records.
- Gross amount discrepancies require further investigation.
- No unexpected ledger accounts were identified
  within the evaluated population.
- Posting period differences include delays of
  up to 65 days and cross-year postings.

## Risk Interpretation

Posting period differences require contextual
assessment before classification as accounting errors.

Overlapping control findings must not be added
together as independent financial losses.

The results demonstrate exception identification
rather than confirmed financial misstatement.