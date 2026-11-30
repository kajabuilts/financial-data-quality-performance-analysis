# Data dictionary and model assumptions

All records are synthetic, fictional, and generated with seed 20261130. The fictional logistics business operates in EUR. The dataset is not a real company's accounts, not a financial statement audit and not a tax compliance exercise.

## Grain and keys

| File | Grain | Keys / links |
|---|---|---|
| invoices.csv | One source invoice row (duplicates intentionally possible) | invoice_row_id unique; invoice_id business key; counterparty_id links to customers or suppliers according to invoice_type; cost_center_id; shipment_id optional for overhead |
| general_ledger.csv | One debit/credit line in an invoice journal | ledger_line_id unique; journal_id groups lines; invoice_id links source; account_id; cost_center_id |
| payments.csv | One recorded settlement row; splits and duplicate records possible | payment_row_id unique; payment_id business key; invoice_id link |
| budget.csv | One month × cost center × P&L category | composite key (month, cost_center_id, category) |
| transport_operations.csv | One shipment | shipment_id; customer_id; carrier_id; cost_center_id; sales_invoice_id; carrier_invoice_id |
| customers.csv | One fictional customer | customer_id |
| suppliers.csv | One fictional supplier | supplier_id |
| cost_centers.csv | One regional cost center | cost_center_id |
| chart_of_accounts.csv | One account | account_id |

## Financial rules (simulation only)

- SIM20 = 20% of net, SIM0 = 0%. These are invented model codes, not a representation of Polish, German or EU VAT law. Round to two decimals. Gross = net + tax. VAT/tax is excluded from revenue and expense calculations.
- Sales journal: debit accounts receivable 1100 (gross), credit revenue 4000 (net), credit output tax 2200 (tax, if nonzero). Purchase journal: debit expense account (net), debit input tax 1200 (tax, if nonzero), credit accounts payable 2100 (gross). Amounts are positive in the debit or credit field, never both. Each journal should balance. Account 5000 = carrier; 5100 = warehouse; 5200 = IT; 5300 = admin.
- Payments are a separate settlement register, not cash journal lines. This is a deliberately incomplete ledger, not a full general ledger or balance sheet. IN = sales receipt; OUT = purchase settlement. Partial, split, unpaid and early/late payments may be legitimate. Compare cumulative settlements to gross after duplicate checks; use payment_date cutoff if doing an as-of report.
- Invoice dates cover 2025; posting and payment dates can extend into 2026. A lag of 0–5 days (including month/year crossover) is normal in this simulation. A lag over 30 days is a review flag, not proof of error.
- Cost centers represent operating regions. For this simulation, all invoice journal lines use the source invoice cost center. Not a general accounting rule.
- Budget is an independently specified synthetic plan, not calculated from observed actuals. It contains positive amounts for revenue and expenses. Compare P&L by posting month for ledger-basis reporting; invoice-date basis is a separate reconciliation view. Use net amounts, not gross, and exclude balance sheet accounts. Variance = actual minus budget; positive cost variance is adverse, positive revenue variance is favorable. Zero budget needs a separate rule.
- Shipment contribution = sales net minus linked carrier net. This is direct-cost contribution, not fully allocated profit. Overheads are not assigned to individual shipments or customers. Company operating result = revenues minus modeled expenses; not statutory profit.
- Reconcile at invoice/journal grain before joins to payments; otherwise one-to-many joins inflate totals. Do not silently drop records or treat flags as corrections. Quantify raw vs. reviewed totals and document decisions. Use integer cents/decimal arithmetic or explicit cent rounding.

## Injected cases

The fixture `validation/injected_cases.csv` identifies intentionally seeded root causes for later testing. Do not use it as input to detection logic. One root cause can create several observed flags; legitimate cases may also require review. The data intentionally contains no genuine business explanations for variances, so report hypotheses as such.

## Row counts (raw, including seeded issues)

- `budget.csv`: 360
- `chart_of_accounts.csv`: 9
- `cost_centers.csv`: 6
- `customers.csv`: 250
- `general_ledger.csv`: 31,036
- `invoices.csv`: 10,663
- `payments.csv`: 11,556
- `suppliers.csv`: 60
- `transport_operations.csv`: 5,000
