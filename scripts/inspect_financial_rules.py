from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "database" / "financial.db"

queries = {
    "CHART OF ACCOUNTS": """
        SELECT *
        FROM chart_of_accounts
        ORDER BY account_id
    """,

    "TAX CODES": """
        SELECT
            tax_code,
            invoice_type,
            COUNT(*) AS records,
            MIN(net_eur) AS min_net_eur,
            MAX(net_eur) AS max_net_eur
        FROM invoices
        GROUP BY tax_code, invoice_type
    """,

    "INVOICE CATEGORIES": """
        SELECT
            invoice_type,
            category,
            COUNT(*) AS records
        FROM invoices
        GROUP BY invoice_type, category
    """,

    "LEDGER ACCOUNT DISTRIBUTION": """
        SELECT
            g.account_id,
            a.account_name,
            COUNT(*) AS ledger_lines,
            ROUND(SUM(g.debit_eur), 2) AS debit_eur,
            ROUND(SUM(g.credit_eur), 2) AS credit_eur
        FROM general_ledger AS g
        LEFT JOIN chart_of_accounts AS a
            ON g.account_id = a.account_id
        GROUP BY g.account_id, a.account_name
        ORDER BY g.account_id
    """,

    "JOURNALS PER INVOICE": """
        SELECT
            invoice_id,
            COUNT(DISTINCT journal_id) AS journal_count
        FROM general_ledger
        GROUP BY invoice_id
        HAVING COUNT(DISTINCT journal_id) > 1
        ORDER BY journal_count DESC
        LIMIT 20
    """
}

if not DATABASE.exists():
    raise FileNotFoundError(DATABASE)

with sqlite3.connect(DATABASE) as conn:

    for name, query in queries.items():

        print("\n" + "=" * 65)
        print(name)
        print("=" * 65)

        result = pd.read_sql_query(query, conn)

        if result.empty:
            print("No matching records.")
        else:
            print(result.to_string(index=False))

print("\nFINANCIAL RULE INSPECTION COMPLETED")