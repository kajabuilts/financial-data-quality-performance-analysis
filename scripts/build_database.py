from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
DATABASE = ROOT / "database" / "financial.db"

DATABASE.parent.mkdir(parents=True, exist_ok=True)

EXPECTED_ROWS = {
    "budget": 360,
    "chart_of_accounts": 9,
    "cost_centers": 6,
    "customers": 250,
    "general_ledger": 31036,
    "invoices": 10663,
    "payments": 11556,
    "suppliers": 60,
    "transport_operations": 5000
}

print("=" * 65)
print("FINANCIAL DATABASE - BUILD PROCESS")
print("=" * 65)

# Validate source datasets before importing

tables = {}

for table_name, expected_count in EXPECTED_ROWS.items():
    file = DATA / f"{table_name}.csv"

    df = pd.read_csv(file)

    if len(df) != expected_count:
        raise ValueError(
            f"{table_name}: expected {expected_count}, "
            f"received {len(df)}"
        )

    tables[table_name] = df

print("\nSource dataset validation: PASS")

# Create database and import raw data

with sqlite3.connect(DATABASE) as conn:

    for table_name, df in tables.items():

        df.to_sql(
            table_name,
            conn,
            if_exists="replace",
            index=False
        )

        print(
            f"Imported: {table_name:<25} "
            f"{len(df):>7,} rows"
        )

    # Create unique indexes for validated technical keys

    unique_keys = {
        "invoices": "invoice_row_id",
        "payments": "payment_row_id",
        "general_ledger": "ledger_line_id",
        "customers": "customer_id",
        "suppliers": "supplier_id",
        "cost_centers": "cost_center_id",
        "chart_of_accounts": "account_id",
        "transport_operations": "shipment_id"
    }

    for table, column in unique_keys.items():

        conn.execute(
            f"""
            CREATE UNIQUE INDEX IF NOT EXISTS
            ux_{table}_{column}
            ON {table} ({column})
            """
        )

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        ux_budget_composite
        ON budget (month, cost_center_id, category)
    """)

    # Create non-unique indexes for reconciliation

    indexes = [
        ("invoices", "invoice_id"),
        ("invoices", "cost_center_id"),
        ("invoices", "shipment_id"),
        ("general_ledger", "invoice_id"),
        ("general_ledger", "journal_id"),
        ("general_ledger", "account_id"),
        ("payments", "invoice_id"),
        ("payments", "payment_id"),
        ("transport_operations", "customer_id")
    ]

    for table, column in indexes:

        conn.execute(
            f"""
            CREATE INDEX IF NOT EXISTS
            idx_{table}_{column}
            ON {table} ({column})
            """
        )

    conn.commit()

    print("\nDatabase indexes created successfully.")

    # Verify imported row counts

    total_rows = 0

    print("\nDATABASE VALIDATION")

    for table_name, expected_count in EXPECTED_ROWS.items():

        actual_count = conn.execute(
            f"SELECT COUNT(*) FROM {table_name}"
        ).fetchone()[0]

        if actual_count != expected_count:
            raise ValueError(
                f"Row count mismatch: {table_name}"
            )

        total_rows += actual_count

        print(
            f"{table_name:<25} "
            f"{actual_count:>7,} | PASS"
        )

    integrity = conn.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    if integrity != "ok":
        raise RuntimeError(integrity)

print("\n" + "=" * 65)
print(f"TOTAL DATABASE RECORDS: {total_rows:,}")
print(f"Database integrity: {integrity}")
print(f"Database location: {DATABASE}")
print("DATABASE BUILD COMPLETED")
print("=" * 65)