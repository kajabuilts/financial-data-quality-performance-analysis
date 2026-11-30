# Financial Database Architecture

## Objective

Create a reproducible SQLite database for
financial reconciliation, data quality controls,
budget variance analysis and profitability reporting.

## Database Overview

- Database engine: SQLite
- Source tables: 9
- Source records: 58,940
- Reporting currency: EUR
- Reporting period: 2025
- Data classification: Synthetic

## Data Preservation Strategy

All original source records are preserved,
including duplicate business identifiers and
unmatched payment references.

Technical identifiers are protected by unique
indexes. Business identifiers remain non-unique
to support exception investigation.

## Logical Relationships

| Source | Target | Relationship key |
|---|---|---|
| General ledger | Invoices | invoice_id |
| Payments | Invoices | invoice_id |
| General ledger | Chart of accounts | account_id |
| Invoices | Cost centers | cost_center_id |
| Invoices | Transport operations | shipment_id |
| Transport operations | Customers | customer_id |
| Transport operations | Suppliers | carrier_id / supplier_id |

## Methodological Limitations

This database represents a raw analytical layer.

Foreign key constraints are intentionally not
enforced at this stage to preserve source
exceptions for financial investigation.

Database integrity does not imply financial accuracy.

The database can be reproduced from the source
CSV files using the Python build script.