# Shipment Profitability and Cost Analysis

## Objective

Evaluate direct transport contribution,
customer profitability, carrier cost
efficiency and operational cost drivers.

Assess how financial data quality affects
the reliability of profitability reporting.

## Reporting Scope

- Reporting year: 2025
- Reporting currency: EUR
- Operational population: 5,000 shipments
- Customers: 250
- Carriers: 45
- Cost centers: 6

## Data Sources

- Transport operations
- Sales invoices
- Carrier invoices
- General ledger
- Customer master data
- Supplier master data
- Cost center master data

## Financial Methodology

Shipment profitability is evaluated using
net invoice amounts and shipment service dates.

Direct contribution:

Revenue - Direct carrier cost

Contribution margin:

Direct contribution / Revenue * 100

Revenue per kilometer:

Revenue / Distance

Carrier cost per kilometer:

Direct carrier cost / Distance

Contribution per kilometer:

Direct contribution / Distance

Aggregated ratios are calculated using
aggregated financial amounts and distances,
rather than arithmetic averages of
individual shipment ratios.

## Financial Data Quality

Three analytical statuses are used:

| Status | Description |
|---|---|
| ELIGIBLE | Passed the implemented shipment and selected ledger checks |
| ELIGIBLE_WITH_WARNING | Valid invoice relationships with identified ledger warnings |
| EXCLUDED | Ambiguous or invalid source data |

All source shipments are retained in the
shipment data quality report.

Excluded shipments are not included in
financial profitability calculations.

## Data Quality Inspection Results

| Metric | Shipments |
|---|---:|
| Total shipments | 5000 |
| Eligible without selected ledger warnings | 4940 |
| Eligible with ledger warnings | 45 |
| Excluded | 15 |

Financial data coverage: 99.70%.

Excluded shipments include four ambiguous
sales invoice references and eleven
ambiguous carrier invoice references.

## Ledger Risk Indicators

The implemented ledger warning indicators
include:

- Missing sales ledger entries
- Missing carrier ledger entries
- Sales amount discrepancies
- Carrier cost discrepancies
- Ledger balance discrepancies
- Ledger cost center discrepancies

Multiple warnings may apply to the
same shipment.

Passing these selected checks does not
establish complete accounting accuracy.

## Distance Segmentation

| Distance band | Distance |
|---|---|
| SHORT | Below 250 km |
| MEDIUM_SHORT | 250 to below 500 km |
| MEDIUM | 500 to below 750 km |
| LONG | 750 to below 1000 km |
| VERY_LONG | 1000 km and above |

Distance bands are illustrative
analytical categories.

## Overhead Analysis

Warehouse, IT and administration costs
are evaluated separately using general
ledger postings within the reporting year.

No overhead allocation is performed at
individual shipment level.

Direct contribution must not be interpreted
as fully allocated operating profit.

## Sensitivity Analysis

Profitability is evaluated for the full
eligible population and for shipments
without selected ledger warnings.

The difference represents the contribution
associated with the excluded warning
population, not a confirmed accounting error.

## Reporting Basis Comparison

Shipment profitability uses invoice
amounts and shipment service dates.

General ledger performance uses accounting
posting dates.

Differences may result from reporting
periods, excluded invoice identifiers,
missing postings and accounting anomalies.

The comparison is not a complete
invoice-to-ledger reconciliation bridge.

## Analytical Limitations

Carrier and customer comparisons may
be affected by differences in shipment
volume, distance and operational mix.

Observed relationships do not establish
causal relationships.

The dataset is synthetic and financial
results are not independently audited.

## Analysis Results

### Annual Shipment Profitability

| Metric | Result |
|---|---:|
| Total shipments | 5,000 |
| Eligible shipments | 4,985 |
| Excluded shipments | 15 |
| Financial data coverage | 99.70% |
| Revenue EUR | 3,552,380.39 |
| Carrier costs EUR | 2,758,830.95 |
| Direct contribution EUR | 793,549.44 |
| Contribution margin | 22.34% |
| Average contribution per shipment EUR | 159.19 |
| Revenue per kilometer EUR | 1.0770 |
| Carrier cost per kilometer EUR | 0.8364 |
| Positive contribution shipments | 4,912 |
| Negative contribution shipments | 73 |
| Negative contribution rate | 1.46% |
| Total negative contribution EUR | -762.79 |

### Quarterly Profitability

| Quarter | Shipments | Contribution EUR | Margin | Carrier cost/km |
|---|---:|---:|---:|---:|
| Q1 | 1,212 | 205,325.60 | 23.87% | 0.8136 |
| Q2 | 1,133 | 196,669.29 | 24.31% | 0.8185 |
| Q3 | 1,237 | 210,423.89 | 23.84% | 0.8221 |
| Q4 | 1,403 | 181,130.66 | 18.11% | 0.8832 |

Q4 recorded the highest shipment volume
and revenue but the lowest quarterly
direct contribution.

Compared with Q3:

- Shipment volume increased by 13.42%.
- Revenue increased by 13.31%.
- Carrier costs increased by 21.83%.
- Direct contribution decreased by 13.92%.
- Contribution margin declined by 5.73 percentage points.
- Carrier cost per kilometer increased by approximately 7.43%.

All 73 negative contribution shipments
occurred in October and November.

December contribution margin recovered
to 24.58%.

These findings identify a concentrated
period of margin deterioration but do
not establish its economic root cause.

### Cost Center Profitability

| Cost center | Contribution EUR | Margin | Carrier cost/km |
|---|---:|---:|---:|
| CC01 | 109,338.49 | 22.75% | 0.7376 |
| CC02 | 125,184.90 | 22.91% | 0.7574 |
| CC03 | 126,661.87 | 22.30% | 0.8113 |
| CC04 | 135,079.06 | 22.59% | 0.8422 |
| CC05 | 144,200.33 | 22.18% | 0.9166 |
| CC06 | 153,084.79 | 21.59% | 0.9372 |

CC06 generated the highest absolute
direct contribution but recorded the
lowest contribution margin.

It also recorded the highest carrier
cost per kilometer and negative
contribution rate.

CC02 recorded the highest contribution
margin and lowest negative contribution
rate.

Differences in shipment characteristics
must be considered before evaluating
relative operational efficiency.

### Customer Profitability

The three customers with the highest
absolute direct contribution were:

| Customer | Contribution EUR | Margin |
|---|---:|---:|
| C189 | 5,797.04 | 24.47% |
| C141 | 5,786.34 | 24.23% |
| C085 | 5,337.90 | 23.35% |

Absolute contribution rankings reflect
both shipment volume and unit economics.

### Carrier Performance

The highest observed carrier costs
per kilometer were:

| Carrier | Cost per kilometer EUR |
|---|---:|
| S005 | 0.9691 |
| S002 | 0.9616 |
| S011 | 0.9363 |

The overall carrier cost per kilometer
was EUR 0.8364.

These observations identify candidates
for further review rather than confirmed
supplier inefficiencies.

### Distance Band Analysis

| Distance band | Contribution margin | Carrier cost/km |
|---|---:|---:|
| Short | 22.81% | 3.3108 |
| Medium short | 22.07% | 1.4801 |
| Medium | 22.68% | 0.8812 |
| Long | 22.02% | 0.6326 |
| Very long | 22.27% | 0.4957 |

Carrier cost per kilometer decreased
across longer distance bands.

However, contribution margins remained
within a relatively narrow range.

Lower cost per kilometer does not
automatically imply higher profitability.

### Overhead Coverage

| Metric | EUR |
|---|---:|
| GL transport revenue | 3,527,952.18 |
| GL carrier costs | 2,740,287.15 |
| GL direct contribution | 787,665.03 |
| Warehouse expenses | 461,945.98 |
| IT expenses | 207,576.59 |
| Administration expenses | 285,215.50 |
| Total overhead | 954,738.07 |
| Operating result | -167,073.04 |

Direct contribution covered 82.50%
of overhead expenses.

Under simplified constant-factor
assumptions, operating break-even
would require either:

- A 21.21% increase in direct contribution.
- A 17.50% reduction in overhead.
- A combination of contribution improvement
  and overhead reduction.

These are illustrative financial
scenarios, not operational forecasts.

### Reporting Basis Comparison

| Metric | Invoice-based EUR | GL 2025 EUR | Difference EUR |
|---|---:|---:|---:|
| Revenue | 3,552,380.39 | 3,527,952.18 | 24,428.21 |
| Carrier costs | 2,758,830.95 | 2,740,287.15 | 18,543.80 |
| Direct contribution | 793,549.44 | 787,665.03 | 5,884.41 |

The comparison uses different reporting
populations and date definitions.

Differences are not automatically
classified as accounting errors.

### Financial Data Quality Sensitivity

| Scenario | Shipments | Contribution EUR | Margin |
|---|---:|---:|---:|
| All eligible | 4,985 | 793,549.44 | 22.34% |
| Without selected ledger warnings | 4,940 | 785,629.32 | 22.32% |
| Warning population | 45 | 7,920.12 | 24.76% |

Removing the warning population reduced
reported contribution by approximately
1.00%.

The overall contribution margin changed
by approximately 0.02 percentage points.

The number of negative contribution
shipments remained unchanged.

### Validation Results

All implemented validation checks passed.

Fifteen analytical CSV reports were
generated.

Contribution totals were consistent
across all seven aggregation reports.

## Business Recommendations

### 1. Investigate October and November

Review carrier rates, shipment mix,
customer pricing and operational
conditions during the period of
contribution margin deterioration.

### 2. Review CC06 Performance

Investigate unit costs and shipment
characteristics within CC06.

Compare equivalent shipment groups
before concluding that operational
inefficiencies exist.

### 3. Review Overhead Structure

Assess warehouse, IT and administration
expenses against operational requirements.

Evaluate opportunities to improve
overhead coverage without assuming
that all expenses are avoidable.

### 4. Improve Contribution Monitoring

Monitor contribution margin, contribution
per shipment and negative contribution
rates alongside revenue and shipment volume.

### 5. Introduce Comparable Carrier Benchmarking

Compare carrier performance within
similar distance bands, reporting periods
and operational groups.

Avoid supplier decisions based solely
on unadjusted cost per kilometer.

### 6. Maintain Financial Quality Controls

Investigate ambiguous invoice identifiers
and selected ledger warnings.

Maintain transparent reporting of
excluded records and analytical coverage.

## Conclusion

The analysis demonstrates that increasing
shipment volume and revenue does not
necessarily improve financial performance.

Q4 margin deterioration and insufficient
overhead coverage were key observed
financial challenges.

Financial data quality sensitivity
analysis supported the stability of
the overall contribution findings
under the selected exclusion criteria.

The results are based on a synthetic
financial model and do not establish
independently audited profitability
or confirmed economic root causes.