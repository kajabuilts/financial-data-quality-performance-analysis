-- Query 1: Database tables

SELECT name AS table_name
FROM sqlite_master
WHERE type = 'table'
ORDER BY name;


-- Query 2: Invoice overview

SELECT
    invoice_type,
    COUNT(*) AS invoice_rows,
    ROUND(SUM(net_eur), 2) AS total_net_eur,
    ROUND(SUM(tax_eur), 2) AS total_tax_eur,
    ROUND(SUM(gross_eur), 2) AS total_gross_eur
FROM invoices
GROUP BY invoice_type;


-- Query 3: Duplicate invoice identifiers

SELECT
    invoice_id,
    COUNT(*) AS occurrences,
    ROUND(SUM(gross_eur), 2) AS combined_gross_eur
FROM invoices
GROUP BY invoice_id
HAVING COUNT(*) > 1
ORDER BY combined_gross_eur DESC;


-- Query 4: Duplicate payment identifiers

SELECT
    payment_id,
    COUNT(*) AS occurrences,
    ROUND(SUM(amount_eur), 2) AS combined_amount_eur
FROM payments
GROUP BY payment_id
HAVING COUNT(*) > 1
ORDER BY combined_amount_eur DESC;


-- Query 5: Payments without matching invoices

SELECT
    p.payment_row_id,
    p.payment_id,
    p.invoice_id,
    p.payment_date,
    p.amount_eur
FROM payments AS p
WHERE NOT EXISTS (
    SELECT 1
    FROM invoices AS i
    WHERE i.invoice_id = p.invoice_id
)
ORDER BY p.amount_eur DESC;


-- Query 6: Journal balance control

SELECT
    journal_id,
    ROUND(SUM(debit_eur), 2) AS total_debit_eur,
    ROUND(SUM(credit_eur), 2) AS total_credit_eur,
    ROUND(
        SUM(debit_eur) - SUM(credit_eur), 2
    ) AS difference_eur
FROM general_ledger
GROUP BY journal_id
HAVING ABS(
    ROUND(SUM(debit_eur) - SUM(credit_eur), 2)
) > 0.01
ORDER BY ABS(difference_eur) DESC;