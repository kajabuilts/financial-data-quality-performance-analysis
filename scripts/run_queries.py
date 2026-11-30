from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATABASE = ROOT / "database" / "financial.db"
SQL_FILE = ROOT / "sql" / "01_database_exploration.sql"
OUTPUT = ROOT / "outputs" / "sql_exploration"

OUTPUT.mkdir(parents=True, exist_ok=True)

query_names = [
    "database_tables",
    "invoice_overview",
    "duplicate_invoices",
    "duplicate_payments",
    "unmatched_payments",
    "unbalanced_journals"
]

if not DATABASE.exists():
    raise FileNotFoundError(
        "Build the financial database first."
    )

sql_text = SQL_FILE.read_text(encoding="utf-8")

queries = [
    query.strip()
    for query in sql_text.split(";")
    if query.strip()
]

if len(queries) != len(query_names):
    raise ValueError(
        "Unexpected number of SQL queries."
    )

print("=" * 65)
print("FINANCIAL DATABASE - SQL EXPLORATION")
print("=" * 65)

with sqlite3.connect(DATABASE) as conn:

    for name, query in zip(query_names, queries):

        result = pd.read_sql_query(query, conn)

        print(f"\nQUERY: {name}")
        print(f"Result rows: {len(result)}")

        if result.empty:
            print("No matching records.")
        else:
            print(result.head(10).to_string(index=False))

        result.to_csv(
            OUTPUT / f"{name}.csv",
            index=False
        )

        print("-" * 65)

print("\nSQL EXPLORATION COMPLETED")
print(f"Reports saved to: {OUTPUT}")