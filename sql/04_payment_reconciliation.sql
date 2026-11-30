-- C13: Duplicate payment identifiers

SELECT
    payment_id,
    COUNT(*) AS occurrences,
    ROUND(SUM(amount_eur), 2) AS combined_amount_eur
FROM payments
GROUP BY payment_id
HAVING COUNT(*) > 1
ORDER BY combined_amount_eur DESC;


-- C14: Payments without matching invoices

SELECT
    payment_row_id,
    payment_id,
    invoice_id,
    payment_date,
    direction,
    amount_eur
FROM payments AS p
WHERE NOT EXISTS (
    SELECT 1
    FROM invoices AS i
    WHERE i.invoice_id = p.invoice_id
)
ORDER BY ABS(amount_eur) DESC;


-- C15: Non-positive payment amounts

SELECT
    payment_row_id,
    payment_id,
    invoice_id,
    payment_date,
    direction,
    amount_eur
FROM payments
WHERE amount_eur <= 0
   OR amount_eur IS NULL;


-- C16: Payments before invoice date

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
    p.payment_id,
    p.invoice_id,
    i.invoice_date,
    p.payment_date,
    p.amount_eur,
    CAST(
        JULIANDAY(i.invoice_date)
        - JULIANDAY(p.payment_date)
        AS INTEGER
    ) AS days_before_invoice
FROM payments AS p
JOIN unique_invoices AS i
    ON p.invoice_id = i.invoice_id
WHERE DATE(p.payment_date) < DATE(i.invoice_date)
ORDER BY days_before_invoice DESC;


-- C17: Invoices without payment records

SELECT
    i.invoice_row_id,
    i.invoice_id,
    i.invoice_type,
    i.invoice_date,
    i.due_date,
    i.gross_eur
FROM invoices AS i
WHERE NOT EXISTS (
    SELECT 1
    FROM payments AS p
    WHERE p.invoice_id = i.invoice_id
)
ORDER BY i.gross_eur DESC;


-- C18: Payment and invoice currency mismatch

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
    p.payment_id,
    p.invoice_id,
    i.currency AS invoice_currency,
    p.currency AS payment_currency,
    p.amount_eur
FROM payments AS p
JOIN unique_invoices AS i
    ON p.invoice_id = i.invoice_id
WHERE p.currency <> i.currency;