# Financial Budget and Variance Analysis

## Objective

Evaluate financial performance against the
annual budget and identify the main drivers
of unfavorable financial results.

## Reporting Scope

- Reporting year: 2025
- Reporting currency: EUR
- Cost centers: 6
- Financial categories: 5
- Budget combinations: 360

## Data Sources

- Budget
- General ledger
- Source invoices
- Chart of accounts
- Cost center master data

## Actual Financial Performance

The general ledger is used as the primary
source of actual financial performance.

Actual amounts are assigned to reporting
periods using the ledger posting date.

Revenue is calculated as credits minus debits.

Expenses are calculated as debits minus credits.

Balance sheet and tax accounts are excluded
from the operating result calculation.

## Variance Methodology

Standard variance:

Actual - Budget

Percentage variance:

(Actual - Budget) / Budget * 100

Favorable revenue variance:

Actual revenue - Budget revenue

Favorable expense variance:

Budget expenses - Actual expenses

Negative favorable variance values indicate
unfavorable financial performance.

## Operating Result

Operating result is calculated as:

Revenue - Expenses

Operating margin is calculated as:

Operating result / Revenue * 100

The result covers the financial categories
available in the synthetic data model.

## Year-to-Date Analysis

Monthly financial results are accumulated
using SQL window functions.

## Accounting Period Considerations

Postings outside the 2025 reporting period
are reported separately.

No automatic accounting period adjustments
are performed.

## Invoice Comparison

Invoice net amounts are compared with
recognized ledger amounts.

All invoice records associated with duplicate
invoice identifiers are excluded from the
invoice comparison.

Differences may reflect timing differences,
missing postings, duplicate identifiers,
or previously identified financial anomalies.

The comparison is not a fully adjusted
invoice-to-ledger reconciliation.

## Data Quality Considerations

Previously identified financial exceptions
remain present in the source ledger.

Reported actual results represent booked
financial performance rather than corrected
or independently audited results.

## Analysis Results

### Annual Financial Performance

| Metric | Budget EUR | Actual EUR | Variance EUR |
|---|---:|---:|---:|
| Revenue | 3,580,500.00 | 3,527,952.18 | -52,547.82 |
| Expenses | 3,620,340.00 | 3,695,025.22 | 74,685.22 |
| Operating result | -39,840.00 | -167,073.04 | -127,233.04 |

The actual operating result was EUR 127,233.04
below the annual budget.

Revenue budget achievement reached 98.53%,
while expense budget utilization reached 102.06%.

The operating margin declined from a planned
-1.11% to an actual -4.74%.

### Category Variance Analysis

| Category | Variance EUR | Variance % |
|---|---:|---:|
| Transport revenue | -52,547.82 | -1.47% |
| Carrier costs | 45,147.15 | 1.68% |
| Warehouse | 10,145.98 | 2.25% |
| IT | 14,976.59 | 7.78% |
| Administration | 4,415.50 | 1.57% |

All five financial categories showed
unfavorable annual variances.

Revenue shortfalls and carrier cost overruns
were the largest contributors to the
deterioration in financial performance.

IT recorded the largest relative expense
budget overrun at 7.78%.

### Cost Center Performance

| Cost center | Actual result EUR | Result variance EUR |
|---|---:|---:|
| CC04 | -35,094.37 | -29,202.37 |
| CC06 | -26,261.20 | -26,561.20 |
| CC01 | -35,717.22 | -23,417.22 |
| CC03 | -27,850.72 | -19,438.72 |
| CC05 | -21,156.95 | -18,168.95 |
| CC02 | -20,992.58 | -10,444.58 |

CC04 recorded the largest unfavorable
budget variance.

CC01 recorded the largest actual operating loss.

CC06 was the only cost center with a planned
positive annual result but failed to achieve it.

CC04, CC06 and CC01 collectively accounted
for approximately 62.23% of the total
unfavorable annual result variance.

### Quarterly Performance

| Quarter | Budget result EUR | Actual result EUR | Variance EUR |
|---|---:|---:|---:|
| Q1 | -22,560.00 | -32,867.82 | -10,307.82 |
| Q2 | -22,560.00 | -48,095.41 | -25,535.41 |
| Q3 | -9,960.00 | -20,117.85 | -10,157.85 |
| Q4 | 15,240.00 | -65,991.96 | -81,231.96 |

Q4 accounted for approximately 63.85%
of the annual unfavorable result variance.

October recorded the largest monthly
operating loss of EUR 36,891.98 and the
largest unfavorable monthly result variance
of EUR 41,971.98.

No profitable months were recorded.

January and August performed better than
their respective budgets despite remaining
loss-making.

### Budget Combination Performance

- Total budget combinations: 360
- Favorable combinations: 163
- Unfavorable combinations: 197
- On-budget combinations: 0

Approximately 54.72% of budget combinations
showed unfavorable variances.

### Accounting Period Considerations

90 P&L ledger lines were posted outside
the 2025 reporting period.

These included:

- Revenue: EUR 30,081.86
- Expenses: EUR 32,250.05
- Net operating result impact: EUR -2,168.19

These postings remain outside the reported
2025 actual financial results.

No automatic accounting period adjustments
were performed.

### Validation Results

All implemented reporting validation
checks passed.

The analysis generated ten CSV reports.

Annual, monthly, cost center and YTD
results were calculated using the
defined reporting methodology.

## Business Recommendations

### 1. Investigate Carrier Cost Overruns

Analyze carrier expenses by shipment,
distance, supplier and cost center.

Investigate whether cost increases are
associated with shipment volumes,
unit costs or operational mix.

### 2. Investigate Revenue Shortfalls

Evaluate shipment revenue, customer
performance and revenue per kilometer.

Distinguish potential operational
performance issues from accounting
period differences.

### 3. Prioritize Q4 Performance Review

Investigate the concentration of
unfavorable financial results in Q4,
particularly October and November.

### 4. Prioritize Cost Center Reviews

Focus initial management review on
CC04, CC06 and CC01.

These cost centers represent the
largest contributors to unfavorable
annual result variance.

### 5. Review IT Budget Utilization

Investigate the 7.78% IT expense
budget overrun and assess whether
the variance reflects recurring
or non-recurring expenses.

### 6. Maintain Financial Data Quality Controls

Continue investigating identified
ledger discrepancies, missing postings
and accounting period exceptions.

Financial performance should be
reassessed after validated corrections.

## Conclusion

The analysis identified unfavorable
financial performance across all five
annual financial categories.

The main contributors were revenue
shortfalls and carrier cost overruns.

The concentration of unfavorable
variances in Q4 provides a clear
priority for further investigation.

The next analytical stage will
evaluate shipment-level profitability
and operational cost drivers.

The reported results represent booked
performance within a synthetic financial
model and do not establish independently
audited financial results or confirmed
economic root causes.