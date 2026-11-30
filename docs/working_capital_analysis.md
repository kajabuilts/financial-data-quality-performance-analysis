# Outstanding Balances and Working Capital Analysis

## Objective

Calculate outstanding accounts receivable and
accounts payable using validated invoice and
payment records.

## Reporting Parameters

- Reporting date: 2026-02-28
- Reporting currency: EUR
- Dataset classification: Synthetic
- Monetary precision: Two decimal places

## Payment Allocation Rules

- Sales invoices require incoming payments.
- Purchase invoices require outgoing payments.
- Payments must match the invoice currency.
- Duplicate payment identifiers require review.
- Duplicate invoice identifiers require review.
- Payments after the reporting date are excluded.

## Payment Status Classification

| Status | Definition |
|---|---|
| UNPAID | No valid allocated payments |
| PARTIALLY_PAID | Payments below invoice value |
| FULLY_PAID | Invoice balance equals zero |
| OVERPAID | Payments exceed invoice value |
| REVIEW | Ambiguous or invalid source records |

## Aging Buckets

- Current
- 01-30 days
- 31-60 days
- 61-90 days
- 91-180 days
- 180+ days

## Financial KPIs

- Open accounts receivable
- Open accounts payable
- Overdue receivables
- Overdue payables
- Overdue balance ratios
- Net open AR/AP position
- Overpayments

## Methodological Limitations

Ambiguous invoices are excluded from the
reported open receivable and payable balances.

Source records are preserved for investigation.

Duplicate payment records are not automatically
deleted or assumed to be confirmed overpayments.

The calculated AR/AP position does not represent
the company's complete net working capital.

Invoice-level balances are provisional and
have not been certified against bank statements
or a complete accounting subledger.

## Analysis Results

### Financial KPI Summary

Reporting date: 2026-02-28

| Metric | Value |
|---|---:|
| Invoice records | 10663 |
| Eligible invoice records | 10623 |
| Invoice records requiring review | 40 |
| Open receivable count | 518 |
| Open payable count | 610 |
| Open receivables (EUR) | 305346.12 |
| Open payables (EUR) | 327545.68 |
| Overdue receivables (EUR) | 305346.12 |
| Overdue payables (EUR) | 327545.68 |
| Overdue receivables (%) | 100.00 |
| Overdue payables (%) | 100.00 |
| Net open AR/AP position (EUR) | -22199.56 |
| Overpaid invoices | 15 |
| Total overpayments (EUR) | 375.00 |
| Gross amount requiring review (EUR) | 29744.77 |

### Payment Status Distribution

| Status | Sales | Purchases | Total |
|---|---:|---:|---:|
| Fully paid | 4467 | 5013 | 9480 |
| Partially paid | 304 | 362 | 666 |
| Unpaid | 214 | 248 | 462 |
| Overpaid | 4 | 11 | 15 |
| Review | 15 | 25 | 40 |
| Total | 5004 | 5659 | 10663 |

### Aging Analysis

| Aging bucket | Receivables (EUR) | Payables (EUR) |
|---|---:|---:|
| 01-30 days | 3705.71 | 277.83 |
| 31-60 days | 25484.50 | 20737.57 |
| 61-90 days | 28803.48 | 28838.03 |
| 91-180 days | 82485.18 | 81672.08 |
| Over 180 days | 164867.25 | 196020.17 |
| Total | 305346.12 | 327545.68 |

### Key Business Findings

- 53.99% of open receivables are more than
  180 days overdue.
- 59.85% of open payables are more than
  180 days overdue.
- Open payables exceed open receivables
  by EUR 22199.56.
- Fifteen invoices have identified overpayments
  totaling EUR 375.00.
- Forty invoice records require further investigation.

### Reporting Date Interpretation

All open balances are overdue because the selected
reporting date is later than the latest invoice
due date in the dataset.

The 100% overdue ratio is therefore consistent
with the reporting parameters.

### Recommended Business Actions

1. Prioritize collection of long-overdue receivables.
2. Investigate long-outstanding supplier obligations.
3. Review duplicate payment identifiers.
4. Investigate unmatched outgoing payments.
5. Resolve identified overpayments.
6. Review ambiguous invoice records before
   including them in financial reporting.
7. Assess the impact of ledger and tax discrepancies
   on reported balances.