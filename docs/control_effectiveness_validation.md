# Financial Control Effectiveness Validation

## Objective

Evaluate the effectiveness of financial data
quality controls against a known reference
dataset of deliberately injected issues.

## Reference Dataset

The validation dataset contains 135 injected
cases across 10 issue categories.

Each case has a unique identifier and an
associated invoice reference.

The dataset contains no missing values or
duplicate case identifiers.

## Validation Methodology

Each injected issue category is mapped to
its primary detection control.

Detection is evaluated using both the issue
category and the associated invoice identifier.

Journal-level findings are linked to invoice
identifiers through the general ledger.

Duplicate payment findings are linked to
invoice identifiers through payment records.

The original financial control outputs are
preserved during validation.

## Evaluation Metrics

### Recall

Recall measures the proportion of injected
cases detected by their expected control.

Recall = Detected cases / Total injected cases

### Missed Detection Rate

Missed detection rate measures the proportion
of injected cases not detected.

### Reference Match Rate

Reference match rate measures the proportion
of control-level invoice findings matching
the expected injected issue category.

It must not automatically be interpreted
as statistical precision.

## Additional Findings

Findings not matching the expected injected
issue category are investigated separately.

An additional finding may represent:

- A secondary effect of another injected issue
- A legitimate operational condition
- A potential false positive
- An issue requiring further investigation

Additional findings are not automatically
classified as false positives.

## Late Posting Evaluation

Posting period differences are evaluated
separately from significant posting delays.

A posting delay exceeding 30 days is used
as an illustrative review threshold.

The threshold is not a formal accounting
or regulatory requirement.

## Methodological Limitations

The reference dataset is synthetic.

Detection performance does not establish
effectiveness in a production environment.

Precision and F1 score require reliable
classification of additional findings.

The validation evaluates invoice-level
detection rather than complete record-level
diagnostic accuracy.

## Validation Results

### Overall Detection Performance

| Metric | Result |
|---|---:|
| Injected reference cases | 135 |
| Detected cases | 135 |
| Missed cases | 0 |
| Overall recall | 100% |
| Missed detection rate | 0% |
| Validated issue categories | 10 |
| Additional control findings | 898 |

All injected reference cases were successfully
detected by their expected primary controls.

### Detection Performance by Issue Type

| Issue type | Control | Detected | Recall |
|---|---|---:|---:|
| DUPLICATE_INVOICE | DQ01 | 15/15 | 100% |
| MISSING_JOURNAL | C03 | 15/15 | 100% |
| LEDGER_NET_MISMATCH | C08 | 15/15 | 100% |
| UNBALANCED_JOURNAL | C04 | 10/10 | 100% |
| TAX_RULE_MISMATCH | C07 | 15/15 | 100% |
| COST_CENTER_MISMATCH | C05 | 15/15 | 100% |
| OVERPAYMENT | WC01 | 15/15 | 100% |
| LATE_POSTING | C12 | 15/15 | 100% |
| DUPLICATE_PAYMENT | C13 | 10/10 | 100% |
| ORPHAN_PAYMENT | C14 | 10/10 | 100% |

### Cross-Control Findings

Control C08 identified 25 invoice-level
net amount discrepancies.

15 findings matched the injected ledger
net mismatch cases.

The remaining 10 findings corresponded
to injected unbalanced journal cases.

This demonstrates that a single underlying
financial issue can trigger multiple
valid financial controls.

### Posting Delay Threshold Evaluation

| Metric | Original | Threshold > 30 days |
|---|---:|---:|
| Flagged invoice identifiers | 903 | 15 |
| Detected injected cases | 15 | 15 |
| Missed injected cases | 0 | 0 |
| Additional findings | 888 | 0 |
| Recall | 100% | 100% |

Applying the illustrative 30-day threshold
reduced the number of flagged invoice
identifiers by 98.34% while maintaining
100% recall on the reference dataset.

This demonstrates the potential operational
value of risk-based control prioritization.

The original control output remains
available for broader accounting period
and cut-off review.

### Additional Findings Assessment

A total of 898 additional findings were
identified across the validated controls.

These consisted of:

- 10 C08 findings associated with
  unbalanced journal cases.
- 5 C12 findings associated with
  other injected issue categories.
- 883 C12 findings requiring
  contextual review.

Additional findings are not automatically
classified as false positives.

### Validation Conclusion

The financial control framework achieved
100% recall across 135 synthetic reference
cases and 10 injected issue categories.

The results demonstrate successful
invoice-level detection within the
defined synthetic testing environment.

The posting delay threshold evaluation
also demonstrates a potential reduction
in operational review workload.

These results do not establish production
accuracy, universal control effectiveness,
or formal audit assurance.