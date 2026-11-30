WITH reporting_parameters AS (
    SELECT DATE('2026-02-28') AS reporting_date
),

invoice_duplicates AS (
    SELECT invoice_id
    FROM invoices
    GROUP BY invoice_id
    HAVING COUNT(*) > 1
),

payment_duplicates AS (
    SELECT payment_id
    FROM payments
    GROUP BY payment_id
    HAVING COUNT(*) > 1
),

payment_assessment AS (
    SELECT
        p.payment_row_id,
        p.payment_id,
        p.invoice_id,
        p.amount_eur,
        p.payment_date,
        CASE
            WHEN pd.payment_id IS NOT NULL THEN 0
            WHEN p.amount_eur <= 0 THEN 0
            WHEN p.currency <> i.currency THEN 0
            WHEN DATE(p.payment_date) IS NULL THEN 0
            WHEN DATE(p.payment_date) < DATE(i.invoice_date)
                THEN 0
            WHEN i.invoice_type = 'SALES'
                AND p.direction = 'IN' THEN 1
            WHEN i.invoice_type = 'PURCHASE'
                AND p.direction = 'OUT' THEN 1
            ELSE 0
        END AS is_valid
    FROM payments AS p
    JOIN invoices AS i
        ON p.invoice_id = i.invoice_id
    LEFT JOIN payment_duplicates AS pd
        ON p.payment_id = pd.payment_id
    CROSS JOIN reporting_parameters AS rp
    WHERE i.invoice_id NOT IN (
        SELECT invoice_id
        FROM invoice_duplicates
    )
    AND (
        DATE(p.payment_date) <= rp.reporting_date
        OR DATE(p.payment_date) IS NULL
    )
),

payment_totals AS (
    SELECT
        invoice_id,
        COUNT(*) AS payment_rows,
        SUM(
            CASE WHEN is_valid = 1
                THEN amount_eur ELSE 0 END
        ) AS valid_paid_eur,
        SUM(
            CASE WHEN is_valid = 0
                THEN amount_eur ELSE 0 END
        ) AS flagged_payment_eur,
        SUM(
            CASE WHEN is_valid = 0
                THEN 1 ELSE 0 END
        ) AS invalid_payment_rows
    FROM payment_assessment
    GROUP BY invoice_id
),

invoice_balances AS (
    SELECT
        i.invoice_row_id,
        i.invoice_id,
        i.invoice_type,
        i.counterparty_id,
        i.cost_center_id,
        i.category,
        i.invoice_date,
        i.due_date,
        i.gross_eur,
        rp.reporting_date,

        COALESCE(p.payment_rows, 0)
            AS payment_rows,

        CASE
            WHEN d.invoice_id IS NOT NULL THEN NULL
            ELSE ROUND(COALESCE(p.valid_paid_eur, 0), 2)
        END AS paid_eur,

        ROUND(COALESCE(p.flagged_payment_eur, 0), 2)
            AS flagged_payment_eur,

        COALESCE(p.invalid_payment_rows, 0)
            AS invalid_payment_rows,

        CASE
            WHEN d.invoice_id IS NOT NULL THEN 1
            ELSE 0
        END AS duplicate_invoice_flag,

        CASE
            WHEN d.invoice_id IS NOT NULL THEN NULL
            ELSE ROUND(
                i.gross_eur -
                COALESCE(p.valid_paid_eur, 0),
                2
            )
        END AS outstanding_eur,

        CAST(
            JULIANDAY(rp.reporting_date)
            - JULIANDAY(i.due_date)
            AS INTEGER
        ) AS days_past_due

    FROM invoices AS i
    LEFT JOIN payment_totals AS p
        ON i.invoice_id = p.invoice_id
    LEFT JOIN invoice_duplicates AS d
        ON i.invoice_id = d.invoice_id
    CROSS JOIN reporting_parameters AS rp
    WHERE DATE(i.invoice_date) <= rp.reporting_date
),

classified_balances AS (
    SELECT
        *,
        CASE
            WHEN duplicate_invoice_flag = 1
                THEN 'REVIEW'
            WHEN invalid_payment_rows > 0
                THEN 'REVIEW'
            WHEN outstanding_eur < -0.005
                THEN 'OVERPAID'
            WHEN ABS(outstanding_eur) < 0.005
                THEN 'FULLY_PAID'
            WHEN paid_eur = 0
                THEN 'UNPAID'
            ELSE 'PARTIALLY_PAID'
        END AS payment_status
    FROM invoice_balances
)

SELECT
    *,
    CASE
        WHEN payment_status = 'REVIEW'
            THEN 'REVIEW'
        WHEN payment_status = 'OVERPAID'
            THEN 'OVERPAID'
        WHEN payment_status = 'FULLY_PAID'
            THEN 'CLOSED'
        WHEN days_past_due <= 0
            THEN 'CURRENT'
        WHEN days_past_due <= 30
            THEN '01-30 DAYS'
        WHEN days_past_due <= 60
            THEN '31-60 DAYS'
        WHEN days_past_due <= 90
            THEN '61-90 DAYS'
        WHEN days_past_due <= 180
            THEN '91-180 DAYS'
        ELSE '180+ DAYS'
    END AS aging_bucket
FROM classified_balances
ORDER BY invoice_id;