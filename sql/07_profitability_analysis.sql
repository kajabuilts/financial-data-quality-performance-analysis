-- Shipment Profitability Analysis
-- Reporting basis: service date and net invoice amounts

DROP VIEW IF EXISTS v_shipment_profitability;
DROP VIEW IF EXISTS v_shipment_financial_risk;
DROP VIEW IF EXISTS v_shipment_quality_flags;
DROP VIEW IF EXISTS v_shipment_financial_data;
DROP VIEW IF EXISTS v_profitability_ledger;
DROP VIEW IF EXISTS v_profitability_invoice_counts;
DROP VIEW IF EXISTS v_unique_invoices;


CREATE VIEW v_profitability_invoice_counts AS

SELECT
    invoice_id,
    COUNT(*) AS invoice_count
FROM invoices
GROUP BY invoice_id;


CREATE VIEW v_unique_invoices AS

SELECT i.*

FROM invoices AS i

INNER JOIN v_profitability_invoice_counts AS c
    ON i.invoice_id = c.invoice_id

WHERE c.invoice_count = 1;


CREATE VIEW v_profitability_ledger AS

SELECT
    invoice_id,

    COUNT(*) AS ledger_lines,

    ROUND(SUM(
        CASE
            WHEN CAST(account_id AS TEXT) = '4000'
                THEN credit_eur - debit_eur
            ELSE 0
        END
    ), 2) AS ledger_revenue_eur,

    ROUND(SUM(
        CASE
            WHEN CAST(account_id AS TEXT) = '5000'
                THEN debit_eur - credit_eur
            ELSE 0
        END
    ), 2) AS ledger_carrier_cost_eur,

    ROUND(
        SUM(debit_eur) - SUM(credit_eur), 2
    ) AS ledger_balance_difference_eur

FROM general_ledger

GROUP BY invoice_id;


CREATE VIEW v_shipment_financial_data AS

SELECT
    t.*,

    substr(t.service_date, 1, 7) AS month,

    c.customer_name,
    c.segment AS customer_segment,

    s.supplier_name AS carrier_name,

    cc.region,

    COALESCE(sc.invoice_count, 0)
        AS sales_invoice_count,

    COALESCE(pc.invoice_count, 0)
        AS carrier_invoice_count,

    si.invoice_type AS sales_invoice_type,
    pi.invoice_type AS carrier_invoice_type,

    si.category AS sales_category,
    pi.category AS carrier_category,

    si.counterparty_id AS sales_customer_id,
    pi.counterparty_id AS carrier_supplier_id,

    si.shipment_id AS sales_shipment_id,
    pi.shipment_id AS carrier_shipment_id,

    si.cost_center_id AS sales_cost_center_id,
    pi.cost_center_id AS carrier_cost_center_id,

    si.currency AS sales_currency,
    pi.currency AS carrier_currency,

    si.net_eur AS revenue_eur,
    pi.net_eur AS carrier_cost_eur,

    COALESCE(sl.ledger_lines, 0)
        AS sales_ledger_lines,

    COALESCE(pl.ledger_lines, 0)
        AS carrier_ledger_lines,

    sl.ledger_revenue_eur,
    pl.ledger_carrier_cost_eur,

    sl.ledger_balance_difference_eur
        AS sales_ledger_balance_difference_eur,

    pl.ledger_balance_difference_eur
        AS carrier_ledger_balance_difference_eur,

    CASE
        WHEN EXISTS (
            SELECT 1
            FROM general_ledger AS gl
            WHERE gl.invoice_id IN (
                t.sales_invoice_id,
                t.carrier_invoice_id
            )
            AND gl.cost_center_id IS NOT t.cost_center_id
        )
        THEN 1 ELSE 0
    END AS ledger_cost_center_mismatch

FROM transport_operations AS t

LEFT JOIN customers AS c
    ON t.customer_id = c.customer_id

LEFT JOIN suppliers AS s
    ON t.carrier_id = s.supplier_id

LEFT JOIN cost_centers AS cc
    ON t.cost_center_id = cc.cost_center_id

LEFT JOIN v_profitability_invoice_counts AS sc
    ON t.sales_invoice_id = sc.invoice_id

LEFT JOIN v_profitability_invoice_counts AS pc
    ON t.carrier_invoice_id = pc.invoice_id

LEFT JOIN v_unique_invoices AS si
    ON t.sales_invoice_id = si.invoice_id

LEFT JOIN v_unique_invoices AS pi
    ON t.carrier_invoice_id = pi.invoice_id

LEFT JOIN v_profitability_ledger AS sl
    ON t.sales_invoice_id = sl.invoice_id

LEFT JOIN v_profitability_ledger AS pl
    ON t.carrier_invoice_id = pl.invoice_id;


CREATE VIEW v_shipment_quality_flags AS

SELECT
    *,

    CASE
        WHEN sales_invoice_count = 0
            THEN 'MISSING_SALES_INVOICE'

        WHEN carrier_invoice_count = 0
            THEN 'MISSING_CARRIER_INVOICE'

        WHEN sales_invoice_count > 1
            THEN 'AMBIGUOUS_SALES_INVOICE'

        WHEN carrier_invoice_count > 1
            THEN 'AMBIGUOUS_CARRIER_INVOICE'

        WHEN sales_invoice_id = carrier_invoice_id
            THEN 'SHARED_INVOICE_REFERENCE'

        WHEN sales_invoice_type IS NOT 'SALES'
            THEN 'INVALID_SALES_TYPE'

        WHEN carrier_invoice_type IS NOT 'PURCHASE'
            THEN 'INVALID_CARRIER_TYPE'

        WHEN sales_category IS NOT 'TRANSPORT_REVENUE'
            THEN 'INVALID_SALES_CATEGORY'

        WHEN carrier_category IS NOT 'CARRIER_COST'
            THEN 'INVALID_CARRIER_CATEGORY'

        WHEN sales_customer_id IS NOT customer_id
            THEN 'CUSTOMER_MISMATCH'

        WHEN carrier_supplier_id IS NOT carrier_id
            THEN 'CARRIER_MISMATCH'

        WHEN sales_shipment_id IS NOT shipment_id
            THEN 'SALES_SHIPMENT_MISMATCH'

        WHEN carrier_shipment_id IS NOT shipment_id
            THEN 'CARRIER_SHIPMENT_MISMATCH'

        WHEN sales_cost_center_id IS NOT cost_center_id
            THEN 'SALES_COST_CENTER_MISMATCH'

        WHEN carrier_cost_center_id IS NOT cost_center_id
            THEN 'CARRIER_COST_CENTER_MISMATCH'

        WHEN sales_currency IS NOT 'EUR'
            OR carrier_currency IS NOT 'EUR'
            THEN 'INVALID_CURRENCY'

        WHEN revenue_eur IS NULL
            OR revenue_eur <= 0
            THEN 'INVALID_REVENUE'

        WHEN carrier_cost_eur IS NULL
            OR carrier_cost_eur <= 0
            THEN 'INVALID_CARRIER_COST'

        WHEN distance_km IS NULL
            OR distance_km <= 0
            THEN 'INVALID_DISTANCE'

        WHEN customer_name IS NULL
            OR carrier_name IS NULL
            OR region IS NULL
            THEN 'INVALID_MASTER_DATA'

        ELSE 'NONE'

    END AS exclusion_reason

FROM v_shipment_financial_data;


CREATE VIEW v_shipment_financial_risk AS

SELECT
    *,

    CASE
        WHEN sales_ledger_lines = 0
        THEN 1 ELSE 0
    END AS missing_sales_ledger,

    CASE
        WHEN carrier_ledger_lines = 0
        THEN 1 ELSE 0
    END AS missing_carrier_ledger,

    CASE
        WHEN sales_ledger_lines > 0
        AND ABS(
            revenue_eur - ledger_revenue_eur
        ) > 0.005
        THEN 1 ELSE 0
    END AS sales_ledger_mismatch,

    CASE
        WHEN carrier_ledger_lines > 0
        AND ABS(
            carrier_cost_eur - ledger_carrier_cost_eur
        ) > 0.005
        THEN 1 ELSE 0
    END AS carrier_ledger_mismatch,

    CASE
        WHEN ABS(
            COALESCE(
                sales_ledger_balance_difference_eur, 0
            )
        ) > 0.005
        OR ABS(
            COALESCE(
                carrier_ledger_balance_difference_eur, 0
            )
        ) > 0.005
        THEN 1 ELSE 0
    END AS ledger_balance_mismatch

FROM v_shipment_quality_flags;


CREATE VIEW v_shipment_profitability AS

WITH classified AS (

    SELECT
        *,

        CASE
            WHEN exclusion_reason != 'NONE'
                THEN 'EXCLUDED'

            WHEN missing_sales_ledger = 1
                OR missing_carrier_ledger = 1
                OR sales_ledger_mismatch = 1
                OR carrier_ledger_mismatch = 1
                OR ledger_balance_mismatch = 1
                OR ledger_cost_center_mismatch = 1

                THEN 'ELIGIBLE_WITH_WARNING'

            ELSE 'ELIGIBLE'

        END AS data_quality_status

    FROM v_shipment_financial_risk
)

SELECT
    *,

    CASE
        WHEN data_quality_status != 'EXCLUDED'
        THEN ROUND(
            revenue_eur - carrier_cost_eur, 2
        )
    END AS contribution_eur,

    CASE
        WHEN data_quality_status != 'EXCLUDED'
        THEN ROUND(
            100.0 * (revenue_eur - carrier_cost_eur)
            / NULLIF(revenue_eur, 0), 2
        )
    END AS contribution_margin_pct,

    CASE
        WHEN data_quality_status != 'EXCLUDED'
        THEN ROUND(
            revenue_eur / NULLIF(distance_km, 0), 4
        )
    END AS revenue_per_km,

    CASE
        WHEN data_quality_status != 'EXCLUDED'
        THEN ROUND(
            carrier_cost_eur / NULLIF(distance_km, 0), 4
        )
    END AS carrier_cost_per_km,

    CASE
        WHEN data_quality_status != 'EXCLUDED'
        THEN ROUND(
            (revenue_eur - carrier_cost_eur)
            / NULLIF(distance_km, 0), 4
        )
    END AS contribution_per_km,

    CASE
        WHEN distance_km < 250 THEN '01_SHORT'
        WHEN distance_km < 500 THEN '02_MEDIUM_SHORT'
        WHEN distance_km < 750 THEN '03_MEDIUM'
        WHEN distance_km < 1000 THEN '04_LONG'
        ELSE '05_VERY_LONG'
    END AS distance_band,

    CASE
        WHEN data_quality_status = 'EXCLUDED'
            THEN 'NOT_ASSESSED'

        WHEN ROUND(
            revenue_eur - carrier_cost_eur, 2
        ) < 0
            THEN 'NEGATIVE'

        WHEN ROUND(
            revenue_eur - carrier_cost_eur, 2
        ) > 0
            THEN 'POSITIVE'

        ELSE 'BREAK_EVEN'

    END AS contribution_status

FROM classified;