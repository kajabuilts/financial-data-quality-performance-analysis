from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATABASE = ROOT / "database" / "financial.db"
SQL_FILE = ROOT / "sql" / "05_outstanding_balances.sql"
OUTPUT = ROOT / "outputs" / "working_capital"

OUTPUT.mkdir(parents=True, exist_ok=True)

if not DATABASE.exists():
    raise FileNotFoundError(DATABASE)

print("=" * 75)
print("OUTSTANDING BALANCES & WORKING CAPITAL ANALYSIS")
print("=" * 75)

with sqlite3.connect(DATABASE) as conn:

    balances = pd.read_sql_query(
        SQL_FILE.read_text(encoding="utf-8"),
        conn
    )

balances.to_csv(
    OUTPUT / "invoice_balances.csv",
    index=False
)

# Separate ambiguous transactions

review = balances[
    balances["payment_status"] == "REVIEW"
].copy()

valid = balances[
    balances["payment_status"] != "REVIEW"
].copy()

# Payment status summary

status_summary = (
    balances
    .groupby(
        ["invoice_type", "payment_status"],
        as_index=False
    )
    .agg(
        invoice_rows=("invoice_row_id", "count"),
        gross_eur=("gross_eur", "sum")
    )
)

# Open receivables and payables

open_balances = valid[
    valid["outstanding_eur"] > 0
].copy()

receivables = open_balances[
    open_balances["invoice_type"] == "SALES"
].copy()

payables = open_balances[
    open_balances["invoice_type"] == "PURCHASE"
].copy()

overpayments = valid[
    valid["payment_status"] == "OVERPAID"
].copy()

# Aging analysis

aging_summary = (
    open_balances
    .groupby(
        ["invoice_type", "aging_bucket"],
        as_index=False
    )
    .agg(
        invoice_count=("invoice_id", "count"),
        outstanding_eur=("outstanding_eur", "sum")
    )
)

aging_summary["outstanding_eur"] = (
    aging_summary["outstanding_eur"].round(2)
)

# Overdue balances

overdue_receivables = receivables[
    receivables["days_past_due"] > 0
]

overdue_payables = payables[
    payables["days_past_due"] > 0
]

total_ar = receivables["outstanding_eur"].sum()
total_ap = payables["outstanding_eur"].sum()

overdue_ar = overdue_receivables["outstanding_eur"].sum()
overdue_ap = overdue_payables["outstanding_eur"].sum()

# Financial KPIs

kpis = {
    "invoice_rows": len(balances),
    "review_invoice_rows": len(review),
    "eligible_invoice_rows": len(valid),
    "open_receivable_count": len(receivables),
    "open_payable_count": len(payables),
    "open_receivables_eur": total_ar,
    "open_payables_eur": total_ap,
    "overdue_receivables_eur": overdue_ar,
    "overdue_payables_eur": overdue_ap,
    "overdue_receivables_pct": (
        overdue_ar / total_ar * 100
        if total_ar else 0
    ),
    "overdue_payables_pct": (
        overdue_ap / total_ap * 100
        if total_ap else 0
    ),
    "net_open_ar_ap_position_eur": total_ar - total_ap,
    "overpaid_invoice_count": len(overpayments),
    "overpayment_eur": (
        -overpayments["outstanding_eur"].sum()
    ),
    "review_gross_amount_eur": review["gross_eur"].sum()
}

kpi_df = pd.DataFrame(
    [
        {"metric": name, "value": round(value, 2)}
        for name, value in kpis.items()
    ]
)

# Export reports

reports = {
    "payment_status_summary": status_summary,
    "accounts_receivable": receivables,
    "accounts_payable": payables,
    "aging_summary": aging_summary,
    "overpayments": overpayments,
    "balances_requiring_review": review,
    "working_capital_kpis": kpi_df
}

for name, report in reports.items():
    report.to_csv(
        OUTPUT / f"{name}.csv",
        index=False
    )

# Terminal output

print("\nPAYMENT STATUS SUMMARY")
print(status_summary.to_string(index=False))

print("\nAGING ANALYSIS")
print(aging_summary.to_string(index=False))

print("\nFINANCIAL KPIs")

for name, value in kpis.items():
    print(f"{name:38} {value:,.2f}")

print("\nTOP 10 OUTSTANDING RECEIVABLES")

print(
    receivables
    .nlargest(10, "outstanding_eur")[
        [
            "invoice_id",
            "counterparty_id",
            "outstanding_eur",
            "days_past_due",
            "aging_bucket"
        ]
    ]
    .to_string(index=False)
)

print("\nTOP 10 OUTSTANDING PAYABLES")

print(
    payables
    .nlargest(10, "outstanding_eur")[
        [
            "invoice_id",
            "counterparty_id",
            "outstanding_eur",
            "days_past_due",
            "aging_bucket"
        ]
    ]
    .to_string(index=False)
)

print("\n" + "=" * 75)
print("WORKING CAPITAL ANALYSIS COMPLETED")
print(f"Reports saved to: {OUTPUT}")
print("=" * 75)