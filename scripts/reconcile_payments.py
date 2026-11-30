from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATABASE = ROOT / "database" / "financial.db"
SQL_FILE = ROOT / "sql" / "04_payment_reconciliation.sql"
OUTPUT = ROOT / "outputs" / "payment_reconciliation"

OUTPUT.mkdir(parents=True, exist_ok=True)

controls = [
    ("C13", "duplicate_payments"),
    ("C14", "unmatched_payments"),
    ("C15", "non_positive_payments"),
    ("C16", "payments_before_invoice"),
    ("C17", "invoices_without_payments"),
    ("C18", "currency_mismatch")
]

if not DATABASE.exists():
    raise FileNotFoundError(DATABASE)

queries = [
    query.strip()
    for query in SQL_FILE.read_text(
        encoding="utf-8"
    ).split(";")
    if query.strip()
]

if len(queries) != len(controls):
    raise ValueError("Unexpected number of SQL controls.")

summary = []

print("=" * 75)
print("PAYMENT RECONCILIATION")
print("=" * 75)

with sqlite3.connect(DATABASE) as conn:

    for (control_id, name), query in zip(
        controls, queries
    ):

        result = pd.read_sql_query(query, conn)

        status = "PASS" if result.empty else "REVIEW"

        amount_column = next(
            (
                column for column in [
                    "amount_eur",
                    "gross_eur",
                    "combined_amount_eur"
                ]
                if column in result.columns
            ),
            None
        )

        absolute_flagged_amount = None

        if amount_column is not None:
            absolute_flagged_amount = round(
                result[amount_column].abs().sum(), 2
            )

        result.to_csv(
            OUTPUT / f"{control_id}_{name}.csv",
            index=False
        )

        summary.append({
            "control_id": control_id,
            "control_name": name,
            "result_rows": len(result),
            "absolute_flagged_amount_eur":
                absolute_flagged_amount,
            "status": status
        })

        print(f"\n{control_id} | {name}")
        print(f"Result rows: {len(result)}")
        print(f"Status: {status}")

        if absolute_flagged_amount is not None:
            print(
                f"Flagged amount: "
                f"{absolute_flagged_amount:,.2f} EUR"
            )

        if not result.empty:
            print(result.head(10).to_string(index=False))

        print("-" * 75)

summary_df = pd.DataFrame(summary)

summary_df.to_csv(
    OUTPUT / "payment_reconciliation_summary.csv",
    index=False
)

print("\nPAYMENT CONTROL SUMMARY")
print(summary_df.to_string(index=False))

print("\nPAYMENT RECONCILIATION COMPLETED")
print(f"Reports saved to: {OUTPUT}")