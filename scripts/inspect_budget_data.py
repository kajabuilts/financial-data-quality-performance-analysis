from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

budget = pd.read_csv(
    ROOT / "data" / "raw" / "budget.csv"
)

ledger = pd.read_csv(
    ROOT / "data" / "raw" / "general_ledger.csv",
    dtype={"account_id": str}
)

invoices = pd.read_csv(
    ROOT / "data" / "raw" / "invoices.csv"
)

accounts = pd.read_csv(
    ROOT / "data" / "raw" / "chart_of_accounts.csv",
    dtype={"account_id": str}
)

cost_centers = pd.read_csv(
    ROOT / "data" / "raw" / "cost_centers.csv"
)

account_mapping = {
    "4000": "TRANSPORT_REVENUE",
    "5000": "CARRIER_COST",
    "5100": "WAREHOUSE",
    "5200": "IT",
    "5300": "ADMIN"
}

print("=" * 75)
print("BUDGET AND ACTUAL DATA INSPECTION")
print("=" * 75)

# Budget integrity

print("\nBUDGET DATA QUALITY")

budget_keys = [
    "month",
    "cost_center_id",
    "category"
]

print(f"Budget rows: {len(budget)}")

print(
    f"Duplicate budget keys: "
    f"{budget.duplicated(budget_keys).sum()}"
)

print(
    f"Missing budget values: "
    f"{budget.isna().sum().sum()}"
)

print(
    f"Non-positive budget amounts: "
    f"{(budget['budget_eur'] <= 0).sum()}"
)

print(
    f"Unique months: "
    f"{budget['month'].nunique()}"
)

print(
    f"Unique cost centers: "
    f"{budget['cost_center_id'].nunique()}"
)

print(
    f"Unique categories: "
    f"{budget['category'].nunique()}"
)

expected_rows = (
    budget["month"].nunique()
    * budget["cost_center_id"].nunique()
    * budget["category"].nunique()
)

print(f"Expected combinations: {expected_rows}")

expected_keys = pd.MultiIndex.from_product(
    [
        budget["month"].unique(),
        budget["cost_center_id"].unique(),
        budget["category"].unique()
    ],
    names=budget_keys
)

actual_keys = pd.MultiIndex.from_frame(
    budget[budget_keys]
)

print(
    f"Missing budget combinations: "
    f"{len(expected_keys.difference(actual_keys))}"
)

print("\nBUDGET COST CENTER VALIDATION")

unknown_budget_centers = (
    set(budget["cost_center_id"])
    - set(cost_centers["cost_center_id"])
)

print(
    f"Unknown cost centers: "
    f"{unknown_budget_centers}"
)

# Ledger preparation

ledger["posting_date"] = pd.to_datetime(
    ledger["posting_date"]
)

ledger["month"] = (
    ledger["posting_date"]
    .dt.to_period("M")
    .astype(str)
)

pnl = ledger[
    ledger["account_id"].isin(account_mapping)
].copy()

pnl["category"] = (
    pnl["account_id"].map(account_mapping)
)

pnl["actual_eur"] = (
    pnl["debit_eur"] - pnl["credit_eur"]
)

revenue_mask = (
    pnl["category"] == "TRANSPORT_REVENUE"
)

pnl.loc[revenue_mask, "actual_eur"] = (
    pnl.loc[revenue_mask, "credit_eur"]
    - pnl.loc[revenue_mask, "debit_eur"]
)

print("\nP&L ACCOUNT MAPPING")

print(
    accounts[
        accounts["account_id"].isin(account_mapping)
    ].to_string(index=False)
)

print("\nLEDGER POSTING DATE RANGE")

print(f"First posting: {pnl['posting_date'].min()}")
print(f"Last posting: {pnl['posting_date'].max()}")

print("\nP&L POSTINGS BY YEAR")

print(
    pnl.groupby(
        pnl["posting_date"].dt.year
    )
    .agg(
        ledger_lines=("ledger_line_id", "count"),
        actual_eur=("actual_eur", "sum")
    )
    .round(2)
    .to_string()
)

# Reporting period

pnl_2025 = pnl[
    pnl["posting_date"].dt.year == 2025
].copy()

pnl_outside_2025 = pnl[
    pnl["posting_date"].dt.year != 2025
].copy()

print("\n2025 ACTUAL BY CATEGORY")

print(
    pnl_2025.groupby("category")
    .agg(
        ledger_lines=("ledger_line_id", "count"),
        actual_eur=("actual_eur", "sum")
    )
    .round(2)
    .to_string()
)

print("\nP&L POSTINGS OUTSIDE 2025")

print(
    pnl_outside_2025.groupby(
        ["month", "category"]
    )
    .agg(
        ledger_lines=("ledger_line_id", "count"),
        actual_eur=("actual_eur", "sum")
    )
    .round(2)
    .to_string()
)

# Check actual dimensions

print("\nACTUAL DIMENSION VALIDATION")

actual_keys = pd.MultiIndex.from_frame(
    pnl_2025[budget_keys].drop_duplicates()
)

budget_index = pd.MultiIndex.from_frame(
    budget[budget_keys]
)

unbudgeted = actual_keys.difference(
    budget_index
)

print(
    f"Actual combinations without budget: "
    f"{len(unbudgeted)}"
)

print(unbudgeted.tolist())

# Invoice comparison

invoices["invoice_date"] = pd.to_datetime(
    invoices["invoice_date"]
)

invoices_2025 = invoices[
    invoices["invoice_date"].dt.year == 2025
].copy()

duplicate_mask = (
    invoices_2025["invoice_id"]
    .duplicated(keep=False)
)

unique_invoices = invoices_2025[
    ~duplicate_mask
].copy()

print("\nINVOICE NET AMOUNTS BY CATEGORY")

print(
    unique_invoices.groupby("category")
    .agg(
        invoice_rows=("invoice_row_id", "count"),
        net_eur=("net_eur", "sum")
    )
    .round(2)
    .to_string()
)

print(
    f"\nExcluded ambiguous invoice rows: "
    f"{duplicate_mask.sum()}"
)

# Budget result

budget_revenue = budget.loc[
    budget["category"] == "TRANSPORT_REVENUE",
    "budget_eur"
].sum()

budget_expenses = budget.loc[
    budget["category"] != "TRANSPORT_REVENUE",
    "budget_eur"
].sum()

budget_result = (
    budget_revenue - budget_expenses
)

actual_revenue = pnl_2025.loc[
    pnl_2025["category"] == "TRANSPORT_REVENUE",
    "actual_eur"
].sum()

actual_expenses = pnl_2025.loc[
    pnl_2025["category"] != "TRANSPORT_REVENUE",
    "actual_eur"
].sum()

actual_result = (
    actual_revenue - actual_expenses
)

print("\nPRELIMINARY FINANCIAL OVERVIEW")

print(f"Budget revenue:  {budget_revenue:,.2f}")
print(f"Budget expenses: {budget_expenses:,.2f}")
print(f"Budget result:   {budget_result:,.2f}")

print(f"\nActual revenue:  {actual_revenue:,.2f}")
print(f"Actual expenses: {actual_expenses:,.2f}")
print(f"Actual result:   {actual_result:,.2f}")

print(
    f"\nResult variance: "
    f"{actual_result - budget_result:,.2f}"
)

print("\nBUDGET DATA INSPECTION COMPLETED")