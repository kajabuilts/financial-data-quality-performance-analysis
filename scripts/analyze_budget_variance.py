from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATABASE = ROOT / "database" / "financial.db"

SQL_FILE = (
    ROOT / "sql" / "06_budget_vs_actual.sql"
)

OUTPUT = ROOT / "outputs" / "budget_analysis"

OUTPUT.mkdir(parents=True, exist_ok=True)

if not DATABASE.exists():
    raise FileNotFoundError(DATABASE)

queries = {

    "monthly_budget_vs_actual": """
        SELECT *
        FROM v_budget_vs_actual
        ORDER BY month, cost_center_id, category
    """,

    "annual_budget_vs_actual": """
        SELECT
            category,
            ROUND(SUM(budget_eur), 2) AS budget_eur,
            ROUND(SUM(actual_eur), 2) AS actual_eur,
            ROUND(SUM(variance_eur), 2) AS variance_eur,

            ROUND(
                100.0 * SUM(variance_eur)
                / NULLIF(SUM(budget_eur), 0), 2
            ) AS variance_pct,

            ROUND(
                SUM(favorable_variance_eur), 2
            ) AS favorable_variance_eur

        FROM v_budget_vs_actual

        GROUP BY category

        ORDER BY favorable_variance_eur
    """,

    "cost_center_performance": """
        SELECT
            cost_center_id,

            ROUND(SUM(
                CASE WHEN category = 'TRANSPORT_REVENUE'
                    THEN budget_eur ELSE 0 END
            ), 2) AS budget_revenue_eur,

            ROUND(SUM(
                CASE WHEN category = 'TRANSPORT_REVENUE'
                    THEN actual_eur ELSE 0 END
            ), 2) AS actual_revenue_eur,

            ROUND(SUM(
                CASE WHEN category != 'TRANSPORT_REVENUE'
                    THEN budget_eur ELSE 0 END
            ), 2) AS budget_expenses_eur,

            ROUND(SUM(
                CASE WHEN category != 'TRANSPORT_REVENUE'
                    THEN actual_eur ELSE 0 END
            ), 2) AS actual_expenses_eur,

            ROUND(SUM(
                CASE WHEN category = 'TRANSPORT_REVENUE'
                    THEN budget_eur ELSE -budget_eur END
            ), 2) AS budget_result_eur,

            ROUND(SUM(
                CASE WHEN category = 'TRANSPORT_REVENUE'
                    THEN actual_eur ELSE -actual_eur END
            ), 2) AS actual_result_eur,

            ROUND(
                SUM(favorable_variance_eur), 2
            ) AS result_variance_eur

        FROM v_budget_vs_actual

        GROUP BY cost_center_id

        ORDER BY result_variance_eur
    """,

    "category_variance": """
        SELECT
            month,
            category,

            ROUND(SUM(budget_eur), 2) AS budget_eur,
            ROUND(SUM(actual_eur), 2) AS actual_eur,
            ROUND(SUM(variance_eur), 2) AS variance_eur,

            ROUND(
                100.0 * SUM(variance_eur)
                / NULLIF(SUM(budget_eur), 0), 2
            ) AS variance_pct,

            ROUND(
                SUM(favorable_variance_eur), 2
            ) AS favorable_variance_eur

        FROM v_budget_vs_actual

        GROUP BY month, category

        ORDER BY month, category
    """,

    "monthly_financial_result": """
        WITH monthly AS (

            SELECT
                month,

                SUM(
                    CASE WHEN category = 'TRANSPORT_REVENUE'
                        THEN budget_eur ELSE 0 END
                ) AS budget_revenue_eur,

                SUM(
                    CASE WHEN category = 'TRANSPORT_REVENUE'
                        THEN actual_eur ELSE 0 END
                ) AS actual_revenue_eur,

                SUM(
                    CASE WHEN category != 'TRANSPORT_REVENUE'
                        THEN budget_eur ELSE 0 END
                ) AS budget_expenses_eur,

                SUM(
                    CASE WHEN category != 'TRANSPORT_REVENUE'
                        THEN actual_eur ELSE 0 END
                ) AS actual_expenses_eur

            FROM v_budget_vs_actual

            GROUP BY month
        )

        SELECT
            month,

            ROUND(budget_revenue_eur, 2)
                AS budget_revenue_eur,

            ROUND(actual_revenue_eur, 2)
                AS actual_revenue_eur,

            ROUND(budget_expenses_eur, 2)
                AS budget_expenses_eur,

            ROUND(actual_expenses_eur, 2)
                AS actual_expenses_eur,

            ROUND(
                budget_revenue_eur - budget_expenses_eur, 2
            ) AS budget_result_eur,

            ROUND(
                actual_revenue_eur - actual_expenses_eur, 2
            ) AS actual_result_eur,

            ROUND(
                (actual_revenue_eur - actual_expenses_eur)
                - (budget_revenue_eur - budget_expenses_eur),
                2
            ) AS result_variance_eur,

            ROUND(
                100.0 *
                (actual_revenue_eur - actual_expenses_eur)
                / NULLIF(actual_revenue_eur, 0), 2
            ) AS actual_margin_pct

        FROM monthly

        ORDER BY month
    """,

    "ytd_performance": """
        WITH monthly AS (

            SELECT
                month,

                SUM(
                    CASE WHEN category = 'TRANSPORT_REVENUE'
                        THEN budget_eur ELSE -budget_eur END
                ) AS budget_result_eur,

                SUM(
                    CASE WHEN category = 'TRANSPORT_REVENUE'
                        THEN actual_eur ELSE -actual_eur END
                ) AS actual_result_eur

            FROM v_budget_vs_actual

            GROUP BY month
        )

        SELECT
            month,

            ROUND(
                SUM(budget_result_eur) OVER (
                    ORDER BY month
                    ROWS BETWEEN UNBOUNDED PRECEDING
                    AND CURRENT ROW
                ), 2
            ) AS ytd_budget_result_eur,

            ROUND(
                SUM(actual_result_eur) OVER (
                    ORDER BY month
                    ROWS BETWEEN UNBOUNDED PRECEDING
                    AND CURRENT ROW
                ), 2
            ) AS ytd_actual_result_eur,

            ROUND(
                SUM(actual_result_eur - budget_result_eur)
                OVER (
                    ORDER BY month
                    ROWS BETWEEN UNBOUNDED PRECEDING
                    AND CURRENT ROW
                ), 2
            ) AS ytd_variance_eur

        FROM monthly

        ORDER BY month
    """,

    "unfavorable_variances": """
        SELECT *
        FROM v_budget_vs_actual
        WHERE variance_status = 'UNFAVORABLE'
        ORDER BY favorable_variance_eur ASC
    """,

    "postings_outside_reporting_year": """
        SELECT
            month,
            category,
            COUNT(*) AS ledger_lines,
            ROUND(SUM(actual_eur), 2) AS actual_eur

        FROM v_pnl_ledger

        WHERE month NOT BETWEEN '2025-01' AND '2025-12'

        GROUP BY month, category

        ORDER BY month, category
    """,

    "ledger_invoice_comparison": """
        WITH duplicate_ids AS (

            SELECT invoice_id

            FROM invoices

            GROUP BY invoice_id

            HAVING COUNT(*) > 1
        ),

        invoice_totals AS (

            SELECT
                category,
                SUM(net_eur) AS invoice_net_eur

            FROM invoices

            WHERE substr(invoice_date, 1, 4) = '2025'

            AND invoice_id NOT IN (
                SELECT invoice_id
                FROM duplicate_ids
            )

            GROUP BY category
        ),

        ledger_totals AS (

            SELECT
                category,
                SUM(actual_eur) AS ledger_actual_eur

            FROM v_pnl_ledger

            WHERE month BETWEEN '2025-01' AND '2025-12'

            GROUP BY category
        )

        SELECT
            i.category,

            ROUND(i.invoice_net_eur, 2)
                AS invoice_net_eur,

            ROUND(COALESCE(l.ledger_actual_eur, 0), 2)
                AS ledger_actual_eur,

            ROUND(
                i.invoice_net_eur
                - COALESCE(l.ledger_actual_eur, 0), 2
            ) AS difference_eur

        FROM invoice_totals AS i

        LEFT JOIN ledger_totals AS l
            ON i.category = l.category

        ORDER BY i.category
    """
}

reports = {}

with sqlite3.connect(DATABASE) as conn:

    conn.executescript(
        SQL_FILE.read_text(encoding="utf-8")
    )

    for name, query in queries.items():

        reports[name] = pd.read_sql_query(
            query, conn
        )

    ledger_totals = pd.read_sql_query(
        """
        SELECT
            category,
            ROUND(SUM(actual_eur), 2) AS actual_eur
        FROM v_pnl_ledger
        WHERE month BETWEEN '2025-01' AND '2025-12'
        GROUP BY category
        """,
        conn
    )

monthly = reports["monthly_budget_vs_actual"]

annual = reports["annual_budget_vs_actual"]

financial = reports["monthly_financial_result"]

revenue = annual[
    annual["category"] == "TRANSPORT_REVENUE"
]

expenses = annual[
    annual["category"] != "TRANSPORT_REVENUE"
]

budget_revenue = revenue["budget_eur"].sum()
actual_revenue = revenue["actual_eur"].sum()

budget_expenses = expenses["budget_eur"].sum()
actual_expenses = expenses["actual_eur"].sum()

budget_result = budget_revenue - budget_expenses
actual_result = actual_revenue - actual_expenses

result_variance = actual_result - budget_result

budget_margin = budget_result / budget_revenue * 100
actual_margin = actual_result / actual_revenue * 100

# Validate reporting completeness

assert len(monthly) == 360

assert not monthly.duplicated(
    ["month", "cost_center_id", "category"]
).any()

assert len(annual) == 5

assert len(financial) == 12

assert len(
    reports["cost_center_performance"]
) == 6

assert len(
    reports["category_variance"]
) == 60

assert len(
    reports["ytd_performance"]
) == 12

assert round(
    monthly["actual_eur"].sum(), 2
) == round(
    ledger_totals["actual_eur"].sum(), 2
)

assert round(
    annual["favorable_variance_eur"].sum(), 2
) == round(result_variance, 2)

assert round(
    financial["actual_result_eur"].sum(), 2
) == round(actual_result, 2)

assert round(
    reports["ytd_performance"]
    .iloc[-1]["ytd_actual_result_eur"], 2
) == round(actual_result, 2)

# Financial KPIs

kpis = {
    "Budget revenue EUR": budget_revenue,
    "Actual revenue EUR": actual_revenue,
    "Revenue variance EUR": (
        actual_revenue - budget_revenue
    ),

    "Budget expenses EUR": budget_expenses,
    "Actual expenses EUR": actual_expenses,
    "Expense variance EUR": (
        actual_expenses - budget_expenses
    ),

    "Budget result EUR": budget_result,
    "Actual result EUR": actual_result,
    "Result variance EUR": result_variance,

    "Budget margin pct": budget_margin,
    "Actual margin pct": actual_margin,
    "Margin variance pp": (
        actual_margin - budget_margin
    ),

    "Revenue budget achievement pct": (
        actual_revenue / budget_revenue * 100
    ),

    "Expense budget utilization pct": (
        actual_expenses / budget_expenses * 100
    ),

    "Favorable budget combinations": (
        monthly["variance_status"] == "FAVORABLE"
    ).sum(),

    "Unfavorable budget combinations": (
        monthly["variance_status"] == "UNFAVORABLE"
    ).sum(),

    "On-budget combinations": (
        monthly["variance_status"] == "ON_BUDGET"
    ).sum(),

    "Profitable months": (
        financial["actual_result_eur"] > 0
    ).sum(),

    "Loss-making months": (
        financial["actual_result_eur"] < 0
    ).sum()
}

reports["budget_kpis"] = pd.DataFrame([
    {
        "metric": metric,
        "value": round(float(value), 2)
    }
    for metric, value in kpis.items()
])

# Export all reports

for name, report in reports.items():

    report.to_csv(
        OUTPUT / f"{name}.csv",
        index=False
    )

# Display results

print("=" * 75)
print("FINANCIAL BUDGET VARIANCE ANALYSIS")
print("=" * 75)

sections = {

    "ANNUAL BUDGET VS ACTUAL":
        "annual_budget_vs_actual",

    "COST CENTER PERFORMANCE":
        "cost_center_performance",

    "MONTHLY FINANCIAL RESULT":
        "monthly_financial_result",

    "YTD PERFORMANCE":
        "ytd_performance",

    "TOP 10 UNFAVORABLE VARIANCES":
        "unfavorable_variances",

    "LEDGER VS INVOICE COMPARISON":
        "ledger_invoice_comparison",

    "POSTINGS OUTSIDE REPORTING YEAR":
        "postings_outside_reporting_year",

    "BUDGET KPIs":
        "budget_kpis"
}

for title, report_name in sections.items():

    print(f"\n{title}")

    report = reports[report_name]

    if report_name == "unfavorable_variances":
        report = report.head(10)

    print(report.to_string(index=False))

print("\nALL VALIDATION CHECKS PASSED")

print("\nGENERATED REPORTS")

for name, report in reports.items():

    print(f"{name}.csv: {len(report)} rows")

print("\nBUDGET VARIANCE ANALYSIS COMPLETED")
print(f"Reports saved to: {OUTPUT}")