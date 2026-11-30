-- Control 1: Invoice arithmetic validation

SELECT
    invoice_row_id,
    invoice_id,
    invoice_type,
    net_eur,
    tax_eur,
    gross_eur,
    ROUND(net_eur + tax_eur, 2) AS expected_gross_eur,
    ROUND(gross_eur - net_eur - tax_eur, 2)
        AS difference_eur
FROM invoices
WHERE ABS(
    ROUND(gross_eur - net_eur - tax_eur, 2)
) >= 0.01
ORDER BY ABS(difference_eur) DESC;


-- Control 2: Invalid invoice due dates

SELECT
    invoice_row_id,
    invoice_id,
    invoice_date,
    due_date,
    gross_eur
FROM invoices
WHERE DATE(due_date) < DATE(invoice_date)
   OR DATE(due_date) IS NULL
   OR DATE(invoice_date) IS NULL;


-- Control 3: Invoices without ledger entries

SELECT
    i.invoice_row_id,
    i.invoice_id,
    i.invoice_type,
    i.invoice_date,
    i.net_eur,
    i.gross_eur
FROM invoices AS i
WHERE NOT EXISTS (
    SELECT 1
    FROM general_ledger AS g
    WHERE g.invoice_id = i.invoice_id
)
ORDER BY ABS(i.gross_eur) DESC;


-- Control 4: Journal balance validation

SELECT
    journal_id,
    ROUND(SUM(debit_eur), 2) AS debit_eur,
    ROUND(SUM(credit_eur), 2) AS credit_eur,
    ROUND(
        SUM(debit_eur) - SUM(credit_eur), 2
    ) AS difference_eur
FROM general_ledger
GROUP BY journal_id
HAVING ABS(
    ROUND(SUM(debit_eur) - SUM(credit_eur), 2)
) >= 0.01
ORDER BY ABS(difference_eur) DESC;


-- Control 5: Ledger and invoice cost center mismatch

SELECT DISTINCT
    g.invoice_id,
    g.journal_id,
    g.cost_center_id AS ledger_cost_center,
    i.cost_center_id AS invoice_cost_center
FROM general_ledger AS g
JOIN invoices AS i
    ON g.invoice_id = i.invoice_id
WHERE g.cost_center_id <> i.cost_center_id
AND i.invoice_id NOT IN (
    SELECT invoice_id
    FROM invoices
    GROUP BY invoice_id
    HAVING COUNT(*) > 1
);


-- Control 6: Observed tax rates

SELECT
    invoice_row_id,
    invoice_id,
    invoice_type,
    tax_code,
    net_eur,
    tax_eur,
    CASE
        WHEN net_eur <> 0
        THEN ROUND(tax_eur / net_eur * 100, 4)
        ELSE NULL
    END AS observed_tax_rate_pct
FROM invoices
ORDER BY tax_code, invoice_id;