# Financial Data Quality & Performance Analysis

Portfolio project in progress: a fictional logistics business, with a focus on financial data reconciliation, budget variance and operational contribution analysis.

## Goals
- Reconcile invoices, journal entries and payments and document exceptions.
- Compare budget and actual P&L by month and cost center.
- Analyze shipment/customer direct-cost contribution and the impact of data quality.
- Build a reproducible SQL/Python workflow, Excel control workbook and Power BI report.

All data is synthetic. See [model assumptions and data dictionary](docs/data_dictionary.md). This is a learning project, not an audit or tax compliance opinion.

## Status
Data prepared; analysis, validation, reporting and documentation are planned, not completed.

## Reproducibility
Raw CSVs are included. `python scripts/generate_data.py` regenerates the same synthetic dataset and validation fixture (overwrites the generated files). Keep detection logic independent of the generator and fixture.
