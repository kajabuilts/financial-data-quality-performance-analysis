# Payment Reconciliation and Working Capital Analysis

## Objective

Assess payment completeness, consistency and
allocation accuracy before calculating outstanding
receivables and payables.

## Control Framework

| ID | Control |
|---|---|
| C13 | Duplicate payment identifiers |
| C14 | Payments without matching invoices |
| C15 | Non-positive payment amounts |
| C16 | Payments before invoice date |
| C17 | Invoices without payment records |
| C18 | Currency mismatch |

## Financial Risk Areas

- Duplicate payment processing
- Unallocated payments
- Outstanding receivables
- Outstanding payables
- Incorrect payment allocation
- Currency inconsistencies

## Methodological Limitations

Flagged transaction amounts do not represent
confirmed financial losses.

Payments before invoice dates may represent
legitimate advance payments.

Invoices without payments are not automatically
overdue.

Duplicate business identifiers require separate
investigation before balance calculation.

## Next Analytical Layer

- Invoice-level payment allocation
- Outstanding balance calculation
- Payment status classification
- Accounts receivable aging
- Accounts payable aging
- Working capital indicators

## Control Results

| ID | Control | Result rows | Flagged amount (EUR) | Status |
|---|---|---:|---:|---|
| C13 | Duplicate payment identifiers | 10 | 12915.84 | REVIEW |
| C14 | Payments without matching invoices | 10 | 1500.00 | REVIEW |
| C15 | Non-positive payment amounts | 0 | 0.00 | PASS |
| C16 | Payments before invoice date | 0 | 0.00 | PASS |
| C17 | Invoices without payment records | 464 | 370797.30 | REVIEW |
| C18 | Currency mismatch | 0 | 0.00 | PASS |

## Payment Overview

| Metric | Value |
|---|---:|
| Payment records | 11556 |
| Incoming payments (EUR) | 3921433.12 |
| Outgoing payments (EUR) | 4089878.48 |
| Recorded net payment flow (EUR) | -168445.36 |
| Average payment amount (EUR) | 693.26 |
| Maximum payment amount (EUR) | 3653.48 |

## Key Findings

- Ten duplicate payment identifier groups were identified.
- Ten outgoing payments could not be matched to invoices.
- Unmatched payments amount to EUR 1500.00.
- 464 invoice records have no associated payment records.
- No non-positive payments, premature payments or
  currency mismatches were identified within the
  evaluated populations.

## Financial Interpretation

Duplicate payment group amounts represent the combined
value of flagged records, not confirmed duplicate losses.

Recorded net payment flow is based on the raw payment
register and includes potentially invalid transactions.

Invoices without payment records require further
assessment before financial conclusions can be drawn.

Outstanding balances are evaluated separately using
validated payment allocation rules.