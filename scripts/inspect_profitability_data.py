from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

shipments = pd.read_csv(
    RAW / "transport_operations.csv"
)

invoices = pd.read_csv(
    RAW / "invoices.csv"
)

ledger = pd.read_csv(
    RAW / "general_ledger.csv",
    dtype={"account_id": str}
)

customers = pd.read_csv(
    RAW / "customers.csv"
)

suppliers = pd.read_csv(
    RAW / "suppliers.csv"
)

cost_centers = pd.read_csv(
    RAW / "cost_centers.csv"
)

print("=" * 75)
print("PROFITABILITY DATA INSPECTION")
print("=" * 75)

# Operational data validation

print("\nOPERATIONAL DATA QUALITY")

print(f"Shipments: {len(shipments)}")

print(
    "Duplicate shipment IDs:",
    shipments["shipment_id"].duplicated().sum()
)

print(
    "Non-positive distances:",
    (shipments["distance_km"] <= 0).sum()
)

print(
    "Missing values:",
    shipments.isna().sum().sum()
)

# Master data validation

print("\nMASTER DATA VALIDATION")

print(
    "Unknown customers:",
    len(
        set(shipments["customer_id"])
        - set(customers["customer_id"])
    )
)

print(
    "Unknown carriers:",
    len(
        set(shipments["carrier_id"])
        - set(suppliers["supplier_id"])
    )
)

print(
    "Unknown cost centers:",
    len(
        set(shipments["cost_center_id"])
        - set(cost_centers["cost_center_id"])
    )
)

# Invoice identifier quality

invoice_counts = invoices["invoice_id"].value_counts()

duplicate_ids = set(
    invoice_counts[invoice_counts > 1].index
)

known_ids = set(invoices["invoice_id"])

sales_ids = set(shipments["sales_invoice_id"])
carrier_ids = set(shipments["carrier_invoice_id"])

print("\nINVOICE REFERENCE VALIDATION")

print(
    "Missing sales invoice references:",
    len(sales_ids - known_ids)
)

print(
    "Missing carrier invoice references:",
    len(carrier_ids - known_ids)
)

print(
    "Ambiguous sales invoice references:",
    len(sales_ids & duplicate_ids)
)

print(
    "Ambiguous carrier invoice references:",
    len(carrier_ids & duplicate_ids)
)

print(
    "Shared sales and carrier references:",
    len(sales_ids & carrier_ids)
)

# Exclude ambiguous invoice identifiers

unique_invoices = invoices[
    ~invoices["invoice_id"].isin(duplicate_ids)
].copy()

invoice_columns = [
    "invoice_id",
    "invoice_type",
    "category",
    "counterparty_id",
    "cost_center_id",
    "shipment_id",
    "net_eur",
    "currency"
]

sales = unique_invoices[invoice_columns].copy()

sales = sales.add_prefix("sales_")

carrier = unique_invoices[invoice_columns].copy()

carrier = carrier.add_prefix("carrier_")

# Safe joins

merged = shipments.merge(
    sales,
    left_on="sales_invoice_id",
    right_on="sales_invoice_id",
    how="left",
    validate="many_to_one"
)

merged = merged.merge(
    carrier,
    left_on="carrier_invoice_id",
    right_on="carrier_invoice_id",
    how="left",
    validate="many_to_one"
)

assert len(merged) == len(shipments)

assert merged["shipment_id"].is_unique

print("\nJOIN VALIDATION")

print(f"Original shipment rows: {len(shipments)}")
print(f"Joined shipment rows: {len(merged)}")

# Identify invoice availability

sales_available = merged["sales_net_eur"].notna()

carrier_available = merged["carrier_net_eur"].notna()

both_available = sales_available & carrier_available

print("\nFINANCIAL DATA AVAILABILITY")

print(
    "Shipments with sales invoice:",
    sales_available.sum()
)

print(
    "Shipments with carrier invoice:",
    carrier_available.sum()
)

print(
    "Shipments with both invoices:",
    both_available.sum()
)

# Business rule validation

checks = {
    "Invalid sales invoice type":
        merged["sales_invoice_type"] != "SALES",

    "Invalid carrier invoice type":
        merged["carrier_invoice_type"] != "PURCHASE",

    "Invalid sales category":
        merged["sales_category"] != "TRANSPORT_REVENUE",

    "Invalid carrier category":
        merged["carrier_category"] != "CARRIER_COST",

    "Sales customer mismatch":
        merged["sales_counterparty_id"]
        != merged["customer_id"],

    "Carrier supplier mismatch":
        merged["carrier_counterparty_id"]
        != merged["carrier_id"],

    "Sales shipment mismatch":
        merged["sales_shipment_id"]
        != merged["shipment_id"],

    "Carrier shipment mismatch":
        merged["carrier_shipment_id"]
        != merged["shipment_id"],

    "Sales cost center mismatch":
        merged["sales_cost_center_id"]
        != merged["cost_center_id"],

    "Carrier cost center mismatch":
        merged["carrier_cost_center_id"]
        != merged["cost_center_id"],

    "Invalid sales currency":
        merged["sales_currency"] != "EUR",

    "Invalid carrier currency":
        merged["carrier_currency"] != "EUR",

    "Non-positive sales amount":
        merged["sales_net_eur"] <= 0,

    "Non-positive carrier amount":
        merged["carrier_net_eur"] <= 0
}

print("\nFINANCIAL BUSINESS RULE VALIDATION")

invalid_rules = pd.Series(
    False,
    index=merged.index
)

for name, mask in checks.items():

    affected = mask & both_available

    invalid_rules = invalid_rules | affected

    print(f"{name}: {affected.sum()}")

# Preliminary eligible shipment population

eligible = merged[
    both_available
    & ~invalid_rules
    & (merged["distance_km"] > 0)
].copy()

print("\nPROFITABILITY COVERAGE")

print(f"Total shipments: {len(merged)}")

print(f"Eligible shipments: {len(eligible)}")

print(
    "Excluded shipments:",
    len(merged) - len(eligible)
)

print(
    "Coverage pct:",
    round(len(eligible) / len(merged) * 100, 2)
)

# Preliminary direct contribution

eligible["contribution_eur"] = (
    eligible["sales_net_eur"]
    - eligible["carrier_net_eur"]
)

eligible["contribution_margin_pct"] = (
    eligible["contribution_eur"]
    / eligible["sales_net_eur"]
    * 100
)

eligible["revenue_per_km"] = (
    eligible["sales_net_eur"]
    / eligible["distance_km"]
)

eligible["carrier_cost_per_km"] = (
    eligible["carrier_net_eur"]
    / eligible["distance_km"]
)

eligible["contribution_per_km"] = (
    eligible["contribution_eur"]
    / eligible["distance_km"]
)

revenue = eligible["sales_net_eur"].sum()

carrier_cost = eligible["carrier_net_eur"].sum()

contribution = revenue - carrier_cost

distance = eligible["distance_km"].sum()

negative = (
    eligible["contribution_eur"] < 0
).sum()

positive = (
    eligible["contribution_eur"] > 0
).sum()

zero = (
    eligible["contribution_eur"] == 0
).sum()

print("\nPRELIMINARY DIRECT CONTRIBUTION")

print(f"Revenue EUR: {revenue:,.2f}")

print(f"Carrier cost EUR: {carrier_cost:,.2f}")

print(f"Contribution EUR: {contribution:,.2f}")

if revenue > 0:

    print(
        f"Contribution margin pct: "
        f"{contribution / revenue * 100:.2f}"
    )

if distance > 0:

    print(
        f"Revenue per km: "
        f"{revenue / distance:.4f}"
    )

    print(
        f"Carrier cost per km: "
        f"{carrier_cost / distance:.4f}"
    )

    print(
        f"Contribution per km: "
        f"{contribution / distance:.4f}"
    )

print(f"Positive contribution shipments: {positive}")

print(f"Negative contribution shipments: {negative}")

print(f"Zero contribution shipments: {zero}")

if len(eligible) > 0:

    print(
        f"Negative contribution rate pct: "
        f"{negative / len(eligible) * 100:.2f}"
    )

# Ledger availability

ledger_ids = set(ledger["invoice_id"])

print("\nLEDGER AVAILABILITY")

print(
    "Eligible shipments without sales ledger:",
    (~eligible["sales_invoice_id"].isin(ledger_ids)).sum()
)

print(
    "Eligible shipments without carrier ledger:",
    (~eligible["carrier_invoice_id"].isin(ledger_ids)).sum()
)

# Preliminary shipment examples

print("\nTOP 10 NEGATIVE CONTRIBUTION SHIPMENTS")

columns = [
    "shipment_id",
    "customer_id",
    "carrier_id",
    "cost_center_id",
    "distance_km",
    "sales_net_eur",
    "carrier_net_eur",
    "contribution_eur",
    "contribution_margin_pct"
]

print(
    eligible[
        eligible["contribution_eur"] < 0
    ]
    .sort_values("contribution_eur")
    .head(10)[columns]
    .round(2)
    .to_string(index=False)
)

print("\nPROFITABILITY DATA INSPECTION COMPLETED")