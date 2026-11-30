from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "database" / "financial.db"

queries = {
    "PAYMENT DIRECTIONS": """
        SELECT
            direction,
            COUNT(*) AS payment_rows,
            ROUND(SUM(amount_eur), 2) AS total_amount_eur
        FROM payments
        GROUP BY direction
    """,

    "PAYMENT DATE RANGE": """
        SELECT
            MIN(payment_date) AS first_payment,
            MAX(payment_date) AS last_payment
        FROM payments
    """,

    "INVOICE DATE RANGE": """
        SELECT
            MIN(invoice_date) AS first_invoice,
            MAX(invoice_date) AS last_invoice,
            MAX(due_date) AS last_due_date
        FROM invoices
    """,

    "PAYMENT AMOUNT DISTRIBUTION": """
        SELECT
            MIN(amount_eur) AS min_amount,
            MAX(amount_eur) AS max_amount,
            ROUND(AVG(amount_eur), 2) AS avg_amount,
            SUM(
                CASE WHEN amount_eur <= 0
                THEN 1 ELSE 0 END
            ) AS non_positive_payments
        FROM payments
    """,

    "PAYMENTS PER INVOICE": """
        WITH payment_counts AS (
            SELECT
                invoice_id,
                COUNT(DISTINCT payment_id) AS payment_count
            FROM payments
            GROUP BY invoice_id
        )
        SELECT
            payment_count,
            COUNT(*) AS invoice_references
        FROM payment_counts
        GROUP BY payment_count
        ORDER BY payment_count
    """,

    "INVOICE TYPE AND PAYMENT DIRECTION": """
        WITH unique_invoices AS (
            SELECT *
            FROM invoices
            WHERE invoice_id IN (
                SELECT invoice_id
                FROM invoices
                GROUP BY invoice_id
                HAVING COUNT(*) = 1
            )
        )
        SELECT
            i.invoice_type,
            p.direction,
            COUNT(*) AS payment_rows
        FROM unique_invoices AS i
        JOIN payments AS p
            ON i.invoice_id = p.invoice_id
        GROUP BY i.invoice_type, p.direction
    """
}

if not DATABASE.exists():
    raise FileNotFoundError(DATABASE)

with sqlite3.connect(DATABASE) as conn:

    for name, query in queries.items():

        print("\n" + "=" * 70)
        print(name)
        print("=" * 70)

        result = pd.read_sql_query(query, conn)

        print(result.to_string(index=False))

print("\nPAYMENT RULE INSPECTION COMPLETED")