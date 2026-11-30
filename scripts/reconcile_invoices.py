from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATABASE = ROOT / "database" / "financial.db"

SQL_FILE = (
    ROOT / "sql" / "02_invoice_ledger_reconciliation.sql"
)

OUTPUT = ROOT / "outputs" / "invoice_reconciliation"

OUTPUT.mkdir(parents=True, exist_ok=True)

controls = [
    ("C01", "invoice_arithmetic", "EXCEPTION"),
    ("C02", "invalid_due_dates", "EXCEPTION"),
    ("C03", "missing_ledger_entries", "EXCEPTION"),
    ("C04", "unbalanced_journals", "EXCEPTION"),
    ("C05", "cost_center_mismatch", "EXCEPTION"),
    ("C06", "observed_tax_rates", "PROFILE")
]

if not DATABASE.exists():
    raise FileNotFoundError(DATABASE)

sql_text = SQL_FILE.read_text(encoding="utf-8")

queries = [
    query.strip()
    for query in sql_text.split(";")
    if query.strip()
]

if len(queries) != len(controls):
    raise ValueError("Unexpected number of SQL controls.")

summary = []

print("=" * 70)
print("FINANCIAL INVOICE & LEDGER RECONCILIATION")
print("=" * 70)

with sqlite3.connect(DATABASE) as conn:

    for (control_id, name, control_type), query in zip(
        controls, queries
    ):

        result = pd.read_sql_query(query, conn)

        if control_type == "PROFILE":
            status = "INFORMATIONAL"
        elif result.empty:
            status = "PASS"
        else:
            status = "REVIEW"

        result.to_csv(
            OUTPUT / f"{control_id}_{name}.csv",
            index=False
        )

        summary.append({
            "control_id": control_id,
            "control_name": name,
            "control_type": control_type,
            "result_rows": len(result),
            "status": status
        })

        print(f"\n{control_id} | {name}")
        print(f"Result rows: {len(result)}")
        print(f"Status: {status}")

        if not result.empty:
            print(result.head(5).to_string(index=False))

        print("-" * 70)

summary_df = pd.DataFrame(summary)

summary_df.to_csv(
    OUTPUT / "reconciliation_summary.csv",
    index=False
)

print("\nCONTROL SUMMARY")
print(summary_df.to_string(index=False))

print("\nRECONCILIATION CONTROLS COMPLETED")
print(f"Reports saved to: {OUTPUT}")