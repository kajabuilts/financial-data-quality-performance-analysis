-- C07: Tax amount validation

WITH tax_validation AS (
    SELECT
        invoice_row_id,
        invoice_id,
        invoice_type,
        tax_code,
        net_eur,
        tax_eur,
        CASE
            WHEN tax_code = 'SIM0' THEN 0
            WHEN tax_code = 'SIM20'
                THEN ROUND(net_eur * 0.20, 2)
            ELSE NULL
        END AS expected_tax_eur
    FROM invoices
)

SELECT
    *,
    ROUND(tax_eur - expected_tax_eur, 2)
        AS difference_eur
FROM tax_validation
WHERE expected_tax_eur IS NULL
   OR ABS(
       ROUND(tax_eur - expected_tax_eur, 2)
   ) >= 0.01
ORDER BY ABS(difference_eur) DESC;


-- C08: Net amount reconciliation

WITH unique_invoices AS (
    SELECT *
    FROM invoices
    WHERE invoice_id IN (
        SELECT invoice_id
        FROM invoices
        GROUP BY invoice_id
        HAVING COUNT(*) = 1
    )
),

ledger_net AS (
    SELECT
        invoice_id,
        SUM(
            CASE
                WHEN account_id = 4000
                    THEN credit_eur - debit_eur
                WHEN account_id IN (
                    5000, 5100, 5200, 5300
                )
                    THEN debit_eur - credit_eur
                ELSE 0
            END
        ) AS ledger_net_eur
    FROM general_ledger
    GROUP BY invoice_id
)

SELECT
    i.invoice_id,
    i.invoice_type,
    i.category,
    i.net_eur AS invoice_net_eur,
    ROUND(g.ledger_net_eur, 2) AS ledger_net_eur,
    ROUND(i.net_eur - g.ledger_net_eur, 2)
        AS difference_eur
FROM unique_invoices AS i
JOIN ledger_net AS g
    ON i.invoice_id = g.invoice_id
WHERE ABS(
    ROUND(i.net_eur - g.ledger_net_eur, 2)
) >= 0.01
ORDER BY ABS(difference_eur) DESC;


-- C09: Tax reconciliation against ledger

WITH unique_invoices AS (
    SELECT *
    FROM invoices
    WHERE invoice_id IN (
        SELECT invoice_id
        FROM invoices
        GROUP BY invoice_id
        HAVING COUNT(*) = 1
    )
),

ledger_tax AS (
    SELECT
        invoice_id,
        SUM(
            CASE
                WHEN account_id = 1200
                    THEN debit_eur - credit_eur
                WHEN account_id = 2200
                    THEN credit_eur - debit_eur
                ELSE 0
            END
        ) AS ledger_tax_eur
    FROM general_ledger
    GROUP BY invoice_id
)

SELECT
    i.invoice_id,
    i.invoice_type,
    i.tax_code,
    i.tax_eur AS invoice_tax_eur,
    ROUND(g.ledger_tax_eur, 2) AS ledger_tax_eur,
    ROUND(i.tax_eur - g.ledger_tax_eur, 2)
        AS difference_eur
FROM unique_invoices AS i
JOIN ledger_tax AS g
    ON i.invoice_id = g.invoice_id
WHERE ABS(
    ROUND(i.tax_eur - g.ledger_tax_eur, 2)
) >= 0.01
ORDER BY ABS(difference_eur) DESC;


-- C10: Gross amount reconciliation

WITH unique_invoices AS (
    SELECT *
    FROM invoices
    WHERE invoice_id IN (
        SELECT invoice_id
        FROM invoices
        GROUP BY invoice_id
        HAVING COUNT(*) = 1
    )
),

ledger_gross AS (
    SELECT
        invoice_id,
        SUM(
            CASE
                WHEN account_id = 1100
                    THEN debit_eur - credit_eur
                WHEN account_id = 2100
                    THEN credit_eur - debit_eur
                ELSE 0
            END
        ) AS ledger_gross_eur
    FROM general_ledger
    GROUP BY invoice_id
)

SELECT
    i.invoice_id,
    i.invoice_type,
    i.gross_eur AS invoice_gross_eur,
    ROUND(g.ledger_gross_eur, 2)
        AS ledger_gross_eur,
    ROUND(i.gross_eur - g.ledger_gross_eur, 2)
        AS difference_eur
FROM unique_invoices AS i
JOIN ledger_gross AS g
    ON i.invoice_id = g.invoice_id
WHERE ABS(
    ROUND(i.gross_eur - g.ledger_gross_eur, 2)
) >= 0.01
ORDER BY ABS(difference_eur) DESC;


-- C11: Unexpected ledger accounts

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
    i.invoice_id,
    i.invoice_type,
    i.category,
    g.journal_id,
    g.ledger_line_id,
    g.account_id,
    a.account_name,
    g.debit_eur,
    g.credit_eur
FROM unique_invoices AS i
JOIN general_ledger AS g
    ON i.invoice_id = g.invoice_id
LEFT JOIN chart_of_accounts AS a
    ON g.account_id = a.account_id
WHERE NOT (
    (
        i.invoice_type = 'SALES'
        AND g.account_id IN (1100, 2200, 4000)
    )
    OR
    (
        i.invoice_type = 'PURCHASE'
        AND (
            g.account_id IN (1200, 2100)
            OR (
                i.category = 'CARRIER_COST'
                AND g.account_id = 5000
            )
            OR (
                i.category = 'WAREHOUSE'
                AND g.account_id = 5100
            )
            OR (
                i.category = 'IT'
                AND g.account_id = 5200
            )
            OR (
                i.category = 'ADMIN'
                AND g.account_id = 5300
            )
        )
    )
)
ORDER BY i.invoice_id;


-- C12: Invoice and posting period mismatch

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

SELECT DISTINCT
    i.invoice_id,
    i.invoice_type,
    i.invoice_date,
    g.journal_id,
    g.posting_date,
    STRFTIME('%Y-%m', i.invoice_date)
        AS invoice_period,
    STRFTIME('%Y-%m', g.posting_date)
        AS posting_period,
    CAST(
        JULIANDAY(g.posting_date)
        - JULIANDAY(i.invoice_date)
        AS INTEGER
    ) AS posting_delay_days
FROM unique_invoices AS i
JOIN general_ledger AS g
    ON i.invoice_id = g.invoice_id
WHERE STRFTIME('%Y-%m', i.invoice_date)
    <> STRFTIME('%Y-%m', g.posting_date)
ORDER BY ABS(posting_delay_days) DESC;