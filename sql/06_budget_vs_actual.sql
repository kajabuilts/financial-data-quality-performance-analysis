-- Financial Budget vs. Actual Analysis
-- Reporting year: 2025
-- Actual source: General Ledger

DROP VIEW IF EXISTS v_budget_vs_actual;
DROP VIEW IF EXISTS v_pnl_ledger;

CREATE VIEW v_pnl_ledger AS

SELECT
    ledger_line_id,
    journal_id,
    invoice_id,
    posting_date,
    substr(posting_date, 1, 7) AS month,
    cost_center_id,
    account_id,

    CASE CAST(account_id AS TEXT)
        WHEN '4000' THEN 'TRANSPORT_REVENUE'
        WHEN '5000' THEN 'CARRIER_COST'
        WHEN '5100' THEN 'WAREHOUSE'
        WHEN '5200' THEN 'IT'
        WHEN '5300' THEN 'ADMIN'
    END AS category,

    CASE
        WHEN CAST(account_id AS TEXT) = '4000'
            THEN credit_eur - debit_eur
        ELSE debit_eur - credit_eur
    END AS actual_eur

FROM general_ledger

WHERE CAST(account_id AS TEXT) IN (
    '4000', '5000', '5100', '5200', '5300'
);


CREATE VIEW v_budget_vs_actual AS

WITH actual AS (

    SELECT
        month,
        cost_center_id,
        category,
        ROUND(SUM(actual_eur), 2) AS actual_eur,
        COUNT(*) AS ledger_lines

    FROM v_pnl_ledger

    WHERE month BETWEEN '2025-01' AND '2025-12'

    GROUP BY
        month,
        cost_center_id,
        category
),

combined AS (

    SELECT
        b.month,
        b.cost_center_id,
        b.category,
        b.budget_eur,
        COALESCE(a.actual_eur, 0) AS actual_eur,
        COALESCE(a.ledger_lines, 0) AS ledger_lines

    FROM budget AS b

    LEFT JOIN actual AS a
        ON b.month = a.month
        AND b.cost_center_id = a.cost_center_id
        AND b.category = a.category

    WHERE b.month BETWEEN '2025-01' AND '2025-12'
)

SELECT
    *,

    ROUND(
        actual_eur - budget_eur, 2
    ) AS variance_eur,

    ROUND(
        100.0 * (actual_eur - budget_eur)
        / NULLIF(budget_eur, 0), 2
    ) AS variance_pct,

    ROUND(
        100.0 * actual_eur
        / NULLIF(budget_eur, 0), 2
    ) AS budget_utilization_pct,

    ROUND(
        CASE
            WHEN category = 'TRANSPORT_REVENUE'
                THEN actual_eur - budget_eur
            ELSE budget_eur - actual_eur
        END, 2
    ) AS favorable_variance_eur,

    CASE
        WHEN ABS(actual_eur - budget_eur) < 0.005
            THEN 'ON_BUDGET'

        WHEN category = 'TRANSPORT_REVENUE'
            AND actual_eur > budget_eur
            THEN 'FAVORABLE'

        WHEN category != 'TRANSPORT_REVENUE'
            AND actual_eur < budget_eur
            THEN 'FAVORABLE'

        ELSE 'UNFAVORABLE'
    END AS variance_status

FROM combined;