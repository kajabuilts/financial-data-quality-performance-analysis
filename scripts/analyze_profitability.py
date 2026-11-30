from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATABASE = ROOT / "database" / "financial.db"

SQL_FILE = ROOT / "sql" / "07_profitability_analysis.sql"

OUTPUT = ROOT / "outputs" / "profitability_analysis"

OUTPUT.mkdir(parents=True, exist_ok=True)

if not DATABASE.exists():
    raise FileNotFoundError(DATABASE)

# Load financial and operational data

with sqlite3.connect(DATABASE) as conn:

    conn.executescript(
        SQL_FILE.read_text(encoding="utf-8")
    )

    shipments = pd.read_sql_query(
        """
        SELECT *
        FROM v_shipment_profitability
        ORDER BY shipment_id
        """,
        conn
    )

    ledger = pd.read_sql_query(
        """
        SELECT
            invoice_id,
            posting_date,
            CAST(account_id AS TEXT) AS account_id,
            cost_center_id,
            debit_eur,
            credit_eur
        FROM general_ledger
        """,
        conn
    )

# Define analytical populations

eligible = shipments[
    shipments["data_quality_status"] != "EXCLUDED"
].copy()

clean = shipments[
    shipments["data_quality_status"] == "ELIGIBLE"
].copy()

warning = shipments[
    shipments["data_quality_status"]
    == "ELIGIBLE_WITH_WARNING"
].copy()

excluded = shipments[
    shipments["data_quality_status"] == "EXCLUDED"
].copy()

eligible["negative_contribution_flag"] = (
    eligible["contribution_eur"] < 0
).astype(int)

eligible["positive_contribution_flag"] = (
    eligible["contribution_eur"] > 0
).astype(int)

eligible["warning_flag"] = (
    eligible["data_quality_status"]
    == "ELIGIBLE_WITH_WARNING"
).astype(int)

eligible["quarter"] = (
    pd.PeriodIndex(
        eligible["month"], freq="M"
    )
    .asfreq("Q")
    .astype(str)
)

# Safe division

def safe_divide(numerator, denominator):

    return numerator.div(
        denominator.where(denominator != 0)
    )


# Reusable profitability aggregation

def aggregate_profitability(group_columns):

    result = (
        eligible.groupby(
            group_columns,
            dropna=False
        )
        .agg(
            shipments=("shipment_id", "count"),
            distance_km=("distance_km", "sum"),
            revenue_eur=("revenue_eur", "sum"),
            carrier_cost_eur=("carrier_cost_eur", "sum"),
            contribution_eur=("contribution_eur", "sum"),
            negative_shipments=(
                "negative_contribution_flag", "sum"
            ),
            positive_shipments=(
                "positive_contribution_flag", "sum"
            ),
            warning_shipments=("warning_flag", "sum")
        )
        .reset_index()
    )

    population = (
        shipments.groupby(
            group_columns,
            dropna=False
        )
        .size()
        .reset_index(name="total_shipments")
    )

    result = population.merge(
        result,
        on=group_columns,
        how="left",
        validate="one_to_one"
    )

    count_columns = [
        "shipments",
        "distance_km",
        "negative_shipments",
        "positive_shipments",
        "warning_shipments"
    ]

    result[count_columns] = (
        result[count_columns]
        .fillna(0)
        .astype(int)
    )

    result["excluded_shipments"] = (
        result["total_shipments"]
        - result["shipments"]
    )

    result["coverage_pct"] = (
        safe_divide(
            result["shipments"],
            result["total_shipments"]
        ) * 100
    )

    result["contribution_margin_pct"] = (
        safe_divide(
            result["contribution_eur"],
            result["revenue_eur"]
        ) * 100
    )

    result["revenue_per_km"] = safe_divide(
        result["revenue_eur"],
        result["distance_km"]
    )

    result["carrier_cost_per_km"] = safe_divide(
        result["carrier_cost_eur"],
        result["distance_km"]
    )

    result["contribution_per_km"] = safe_divide(
        result["contribution_eur"],
        result["distance_km"]
    )

    result["average_revenue_per_shipment"] = (
        safe_divide(
            result["revenue_eur"],
            result["shipments"]
        )
    )

    result["average_cost_per_shipment"] = (
        safe_divide(
            result["carrier_cost_eur"],
            result["shipments"]
        )
    )

    result["average_contribution_per_shipment"] = (
        safe_divide(
            result["contribution_eur"],
            result["shipments"]
        )
    )

    result["average_distance_km"] = safe_divide(
        result["distance_km"],
        result["shipments"]
    )

    result["negative_contribution_rate_pct"] = (
        safe_divide(
            result["negative_shipments"],
            result["shipments"]
        ) * 100
    )

    return result.round(4)


# Add quarter to full population

shipments["quarter"] = (
    pd.PeriodIndex(
        shipments["month"], freq="M"
    )
    .asfreq("Q")
    .astype(str)
)

# Main analytical reports

reports = {}

reports["shipment_profitability"] = eligible.copy()

quality_columns = [
    "shipment_id",
    "sales_invoice_id",
    "carrier_invoice_id",
    "customer_id",
    "carrier_id",
    "cost_center_id",
    "data_quality_status",
    "exclusion_reason",
    "missing_sales_ledger",
    "missing_carrier_ledger",
    "sales_ledger_mismatch",
    "carrier_ledger_mismatch",
    "ledger_balance_mismatch",
    "ledger_cost_center_mismatch"
]

reports["shipment_data_quality"] = (
    shipments[quality_columns].copy()
)

reports["excluded_shipments"] = excluded.copy()

reports["customer_profitability"] = (
    aggregate_profitability(
        [
            "customer_id",
            "customer_name",
            "customer_segment"
        ]
    )
    .sort_values(
        "contribution_eur",
        ascending=False
    )
)

reports["carrier_performance"] = (
    aggregate_profitability(
        ["carrier_id", "carrier_name"]
    )
    .sort_values(
        "carrier_cost_per_km",
        ascending=False
    )
)

reports["cost_center_profitability"] = (
    aggregate_profitability(
        ["cost_center_id", "region"]
    )
    .sort_values(
        "contribution_margin_pct"
    )
)

reports["monthly_profitability"] = (
    aggregate_profitability(["month"])
    .sort_values("month")
)

reports["distance_band_profitability"] = (
    aggregate_profitability(["distance_band"])
    .sort_values("distance_band")
)

reports["negative_contribution_shipments"] = (
    eligible[
        eligible["contribution_eur"] < 0
    ]
    .sort_values("contribution_eur")
)

reports["operational_cost_drivers"] = (
    aggregate_profitability(
        ["quarter", "cost_center_id"]
    )
    .sort_values(
        ["quarter", "cost_center_id"]
    )
)

reports["quarterly_profitability"] = (
    aggregate_profitability(["quarter"])
    .sort_values("quarter")
)

# General ledger overhead analysis

account_mapping = {
    "4000": "TRANSPORT_REVENUE",
    "5000": "CARRIER_COST",
    "5100": "WAREHOUSE",
    "5200": "IT",
    "5300": "ADMIN"
}

pnl = ledger[
    ledger["account_id"].isin(account_mapping)
].copy()

pnl["category"] = (
    pnl["account_id"].map(account_mapping)
)

pnl["posting_date"] = pd.to_datetime(
    pnl["posting_date"]
)

pnl["amount_eur"] = (
    pnl["debit_eur"] - pnl["credit_eur"]
)

revenue_mask = (
    pnl["category"] == "TRANSPORT_REVENUE"
)

pnl.loc[revenue_mask, "amount_eur"] = (
    pnl.loc[revenue_mask, "credit_eur"]
    - pnl.loc[revenue_mask, "debit_eur"]
)

pnl_2025 = pnl[
    pnl["posting_date"].dt.year == 2025
].copy()

overhead_categories = [
    "WAREHOUSE",
    "IT",
    "ADMIN"
]

overhead = (
    pnl_2025[
        pnl_2025["category"].isin(
            overhead_categories
        )
    ]
    .groupby("category")
    .agg(
        ledger_lines=("invoice_id", "count"),
        overhead_eur=("amount_eur", "sum")
    )
    .reset_index()
)

total_overhead = overhead["overhead_eur"].sum()

overhead["share_of_overhead_pct"] = (
    overhead["overhead_eur"]
    / total_overhead * 100
)

reports["overhead_analysis"] = (
    overhead.round(2)
)

# Ledger financial performance

gl_revenue = pnl_2025.loc[
    pnl_2025["category"] == "TRANSPORT_REVENUE",
    "amount_eur"
].sum()

gl_carrier_cost = pnl_2025.loc[
    pnl_2025["category"] == "CARRIER_COST",
    "amount_eur"
].sum()

gl_contribution = gl_revenue - gl_carrier_cost

gl_operating_result = (
    gl_contribution - total_overhead
)

# Invoice-based shipment performance

invoice_revenue = eligible["revenue_eur"].sum()

invoice_carrier_cost = (
    eligible["carrier_cost_eur"].sum()
)

invoice_contribution = (
    eligible["contribution_eur"].sum()
)

# Compare different reporting populations

reports["profitability_reconciliation"] = (
    pd.DataFrame([
        {
            "metric": "Revenue",
            "invoice_based_eur": invoice_revenue,
            "ledger_2025_eur": gl_revenue,
            "difference_eur": (
                invoice_revenue - gl_revenue
            )
        },
        {
            "metric": "Carrier cost",
            "invoice_based_eur": invoice_carrier_cost,
            "ledger_2025_eur": gl_carrier_cost,
            "difference_eur": (
                invoice_carrier_cost - gl_carrier_cost
            )
        },
        {
            "metric": "Direct contribution",
            "invoice_based_eur": invoice_contribution,
            "ledger_2025_eur": gl_contribution,
            "difference_eur": (
                invoice_contribution - gl_contribution
            )
        }
    ]).round(2)
)

# Sensitivity analysis

scenarios = []

for name, data in [
    ("ALL_ELIGIBLE", eligible),
    ("WITHOUT_SELECTED_LEDGER_WARNINGS", clean),
    ("WARNING_POPULATION", warning)
]:

    revenue = data["revenue_eur"].sum()

    contribution = data["contribution_eur"].sum()

    scenarios.append({
        "scenario": name,
        "shipments": len(data),
        "revenue_eur": revenue,
        "carrier_cost_eur": (
            data["carrier_cost_eur"].sum()
        ),
        "contribution_eur": contribution,
        "contribution_margin_pct": (
            contribution / revenue * 100
            if revenue else None
        ),
        "negative_shipments": (
            data["contribution_eur"] < 0
        ).sum(),
        "coverage_pct": (
            len(data) / len(shipments) * 100
        )
    })

reports["profitability_sensitivity"] = (
    pd.DataFrame(scenarios).round(2)
)

# Financial KPIs

distance = eligible["distance_km"].sum()

negative_shipments = (
    eligible["contribution_eur"] < 0
).sum()

positive_shipments = (
    eligible["contribution_eur"] > 0
).sum()

kpis = {
    "Total shipments": len(shipments),
    "Eligible shipments": len(eligible),
    "Shipments without selected ledger warnings": len(clean),
    "Shipments with ledger warnings": len(warning),
    "Excluded shipments": len(excluded),

    "Financial data coverage pct": (
        len(eligible) / len(shipments) * 100
    ),

    "Eligible distance km": distance,

    "Invoice revenue EUR": invoice_revenue,

    "Invoice carrier cost EUR": invoice_carrier_cost,

    "Invoice direct contribution EUR": invoice_contribution,

    "Invoice contribution margin pct": (
        invoice_contribution / invoice_revenue * 100
    ),

    "Revenue per km": invoice_revenue / distance,

    "Carrier cost per km": invoice_carrier_cost / distance,

    "Contribution per km": invoice_contribution / distance,

    "Average contribution per shipment EUR": (
        invoice_contribution / len(eligible)
    ),

    "Positive contribution shipments": positive_shipments,

    "Negative contribution shipments": negative_shipments,

    "Break-even shipments": (
        eligible["contribution_eur"] == 0
    ).sum(),

    "Negative contribution rate pct": (
        negative_shipments / len(eligible) * 100
    ),

    "Total negative contribution EUR": (
        eligible.loc[
            eligible["contribution_eur"] < 0,
            "contribution_eur"
        ].sum()
    ),

    "GL direct contribution EUR": gl_contribution,

    "GL overhead EUR": total_overhead,

    "GL operating result EUR": gl_operating_result,

    "GL overhead coverage pct": (
        gl_contribution / total_overhead * 100
    ),

    "GL contribution shortfall EUR": (
        total_overhead - gl_contribution
    ),

    "Warning population contribution EUR": (
        warning["contribution_eur"].sum()
    )
}

reports["profitability_kpis"] = pd.DataFrame([
    {
        "metric": name,
        "value": round(float(value), 4)
    }
    for name, value in kpis.items()
])

# Validation checks

assert len(shipments) == 5000

assert shipments["shipment_id"].is_unique

assert len(eligible) == 4985

assert len(excluded) == 15

assert len(clean) + len(warning) == len(eligible)

assert len(eligible) + len(excluded) == len(shipments)

assert eligible["contribution_eur"].notna().all()

assert excluded["contribution_eur"].isna().all()

assert round(
    invoice_revenue - invoice_carrier_cost, 2
) == round(invoice_contribution, 2)

assert round(
    invoice_contribution, 2
) == 793549.44

assert round(
    gl_operating_result, 2
) == -167073.04

assert negative_shipments == 73

aggregation_reports = [
    "customer_profitability",
    "carrier_performance",
    "cost_center_profitability",
    "monthly_profitability",
    "distance_band_profitability",
    "quarterly_profitability",
    "operational_cost_drivers"
]

for report_name in aggregation_reports:

    report = reports[report_name]

    assert report["shipments"].sum() == len(eligible)

    assert report["total_shipments"].sum() == len(shipments)

    assert report["excluded_shipments"].sum() == len(excluded)

    assert round(
        report["contribution_eur"].sum(), 2
    ) == round(invoice_contribution, 2)

    assert round(
        report["revenue_eur"].sum(), 2
    ) == round(invoice_revenue, 2)

    assert round(
        report["carrier_cost_eur"].sum(), 2
    ) == round(invoice_carrier_cost, 2)

# Export reports

for name, report in reports.items():

    report.to_csv(
        OUTPUT / f"{name}.csv",
        index=False
    )

# Display results

print("=" * 75)
print("SHIPMENT PROFITABILITY AND COST ANALYSIS")
print("=" * 75)

print("\nDATA QUALITY STATUS")

print(
    shipments["data_quality_status"]
    .value_counts()
    .to_string()
)

print("\nPROFITABILITY KPIs")

print(
    reports["profitability_kpis"]
    .to_string(index=False)
)

summary_columns = [
    "shipments",
    "revenue_eur",
    "carrier_cost_eur",
    "contribution_eur",
    "contribution_margin_pct",
    "carrier_cost_per_km",
    "negative_shipments",
    "negative_contribution_rate_pct"
]

print("\nCOST CENTER PROFITABILITY")

print(
    reports["cost_center_profitability"][
        ["cost_center_id"] + summary_columns
    ]
    .to_string(index=False)
)

print("\nQUARTERLY PROFITABILITY")

print(
    reports["quarterly_profitability"][
        ["quarter"] + summary_columns
    ]
    .to_string(index=False)
)

print("\nMONTHLY PROFITABILITY")

print(
    reports["monthly_profitability"][
        ["month"] + summary_columns
    ]
    .to_string(index=False)
)

print("\nDISTANCE BAND PROFITABILITY")

print(
    reports["distance_band_profitability"][
        ["distance_band"] + summary_columns
    ]
    .to_string(index=False)
)

print("\nTOP 10 CUSTOMERS BY CONTRIBUTION")

print(
    reports["customer_profitability"][
        ["customer_id"] + summary_columns
    ]
    .head(10)
    .to_string(index=False)
)

print("\nTOP 10 CARRIERS BY COST PER KM")

print(
    reports["carrier_performance"][
        ["carrier_id"] + summary_columns
    ]
    .head(10)
    .to_string(index=False)
)

print("\nOVERHEAD ANALYSIS")

print(
    reports["overhead_analysis"]
    .to_string(index=False)
)

print("\nPROFITABILITY RECONCILIATION")

print(
    reports["profitability_reconciliation"]
    .to_string(index=False)
)

print("\nSENSITIVITY ANALYSIS")

print(
    reports["profitability_sensitivity"]
    .to_string(index=False)
)

print("\nALL VALIDATION CHECKS PASSED")

print("\nGENERATED REPORTS")

for name, report in reports.items():

    print(f"{name}.csv: {len(report)} rows")

print("\nPROFITABILITY ANALYSIS COMPLETED")

print(f"Reports saved to: {OUTPUT}")