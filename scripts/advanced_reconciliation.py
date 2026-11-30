from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATABASE = ROOT / "database" / "financial.db"
SQL_FILE = ROOT / "sql" / "03_advanced_financial_controls.sql"
OUTPUT = ROOT / "outputs" / "advanced_reconciliation"

OUTPUT.mkdir(parents=True, exist_ok=True)

controls = [
    ("C07", "tax_amount_validation"),
    ("C08", "net_amount_reconciliation"),
    ("C09", "tax_ledger_reconciliation"),
    ("C10", "gross_amount_reconciliation"),
    ("C11", "unexpected_ledger_accounts"),
    ("C12", "posting_period_mismatch")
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
print("ADVANCED FINANCIAL RECONCILIATION")
print("=" * 75)

with sqlite3.connect(DATABASE) as conn:

    for (control_id, name), query in zip(
        controls, queries
    ):

        result = pd.read_sql_query(query, conn)

        status = "PASS" if result.empty else "REVIEW"

        absolute_difference = None
        net_difference = None

        if "difference_eur" in result.columns:

            absolute_difference = round(
                result["difference_eur"].abs().sum(), 2
            )

            net_difference = round(
                result["difference_eur"].sum(), 2
            )

        result.to_csv(
            OUTPUT / f"{control_id}_{name}.csv",
            index=False
        )

        summary.append({
            "control_id": control_id,
            "control_name": name,
            "result_rows": len(result),
            "absolute_difference_eur": absolute_difference,
            "net_difference_eur": net_difference,
            "status": status
        })

        print(f"\n{control_id} | {name}")
        print(f"Result rows: {len(result)}")
        print(f"Status: {status}")

        if absolute_difference is not None:
            print(
                f"Absolute difference: "
                f"{absolute_difference:,.2f} EUR"
            )
            print(
                f"Net difference: "
                f"{net_difference:,.2f} EUR"
            )

        if not result.empty:
            print(result.head(10).to_string(index=False))

        print("-" * 75)

summary_df = pd.DataFrame(summary)

summary_df.to_csv(
    OUTPUT / "advanced_reconciliation_summary.csv",
    index=False
)

print("\nADVANCED CONTROL SUMMARY")
print(summary_df.to_string(index=False))

print("\nADVANCED RECONCILIATION COMPLETED")
print(f"Reports saved to: {OUTPUT}")