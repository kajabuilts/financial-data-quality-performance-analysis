from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
OUTPUT = ROOT / "outputs" / "data_quality"

OUTPUT.mkdir(parents=True, exist_ok=True)

tables = {
    file.stem: pd.read_csv(file)
    for file in sorted(DATA.glob("*.csv"))
}

print("=" * 65)
print("FINANCIAL DATA PROFILING & QUALITY ASSESSMENT")
print("=" * 65)

# 1. COLUMN PROFILING

profile = []

for table_name, df in tables.items():
    for column in df.columns:
        missing = int(df[column].isna().sum())

        profile.append({
            "dataset": table_name,
            "column": column,
            "data_type": str(df[column].dtype),
            "total_rows": len(df),
            "missing_values": missing,
            "missing_pct": round(
                missing / len(df) * 100, 2
            ) if len(df) else 0,
            "unique_values": df[column].nunique()
        })

profile_df = pd.DataFrame(profile)

profile_df.to_csv(
    OUTPUT / "column_profile.csv",
    index=False
)

print("\nCOLUMN PROFILING COMPLETED")

# 2. KEY UNIQUENESS

keys = [
    ("invoices", ["invoice_row_id"], "Technical"),
    ("invoices", ["invoice_id"], "Business"),
    ("payments", ["payment_row_id"], "Technical"),
    ("payments", ["payment_id"], "Business"),
    ("general_ledger", ["ledger_line_id"], "Technical"),
    ("transport_operations", ["shipment_id"], "Business"),
    ("customers", ["customer_id"], "Reference"),
    ("suppliers", ["supplier_id"], "Reference"),
    ("cost_centers", ["cost_center_id"], "Reference"),
    ("chart_of_accounts", ["account_id"], "Reference"),
    (
        "budget",
        ["month", "cost_center_id", "category"],
        "Composite"
    )
]

key_results = []

print("\nKEY UNIQUENESS CHECK")

for table_name, columns, key_type in keys:
    df = tables[table_name]

    duplicate_excess = int(
        df.duplicated(subset=columns).sum()
    )

    affected_rows = int(
        df.duplicated(
            subset=columns,
            keep=False
        ).sum()
    )

    missing_keys = int(
        df[columns].isna().any(axis=1).sum()
    )

    status = (
        "PASS"
        if duplicate_excess == 0 and missing_keys == 0
        else "REVIEW"
    )

    key_results.append({
        "dataset": table_name,
        "key": " + ".join(columns),
        "key_type": key_type,
        "duplicate_excess": duplicate_excess,
        "affected_rows": affected_rows,
        "missing_keys": missing_keys,
        "status": status
    })

    print(
        f"{table_name} | {' + '.join(columns)} "
        f"| Duplicates: {duplicate_excess} "
        f"| Status: {status}"
    )

pd.DataFrame(key_results).to_csv(
    OUTPUT / "key_quality_report.csv",
    index=False
)

# 3. MISSING VALUES CLASSIFICATION

invoices = tables["invoices"]

optional_categories = [
    "WAREHOUSE",
    "IT",
    "ADMIN"
]

missing_shipments = invoices[
    invoices["shipment_id"].isna()
].copy()

expected_missing = missing_shipments[
    (missing_shipments["invoice_type"] == "PURCHASE")
    & missing_shipments["category"].isin(optional_categories)
]

unexpected_missing = missing_shipments.drop(
    expected_missing.index
)

missing_summary = pd.DataFrame([
    {
        "field": "shipment_id",
        "classification": "Expected missing",
        "count": len(expected_missing)
    },
    {
        "field": "shipment_id",
        "classification": "Unexpected missing",
        "count": len(unexpected_missing)
    }
])

missing_summary.to_csv(
    OUTPUT / "missing_values_assessment.csv",
    index=False
)

print("\nMISSING VALUES ASSESSMENT")

print(
    f"Expected missing shipment IDs: "
    f"{len(expected_missing)}"
)

print(
    f"Unexpected missing shipment IDs: "
    f"{len(unexpected_missing)}"
)

# 4. REFERENTIAL INTEGRITY

reference_results = []


def check_reference(
    check_name,
    source,
    source_column,
    target,
    target_column
):
    invalid = source[
        source[source_column].notna()
        & ~source[source_column].isin(target[target_column])
    ]

    reference_results.append({
        "check_name": check_name,
        "invalid_references": len(invalid),
        "status": "PASS" if invalid.empty else "REVIEW"
    })

    print(
        f"{check_name}: "
        f"{len(invalid)} invalid references"
    )


print("\nREFERENTIAL INTEGRITY CHECK")

check_reference(
    "Invoice cost center",
    invoices,
    "cost_center_id",
    tables["cost_centers"],
    "cost_center_id"
)

check_reference(
    "Ledger cost center",
    tables["general_ledger"],
    "cost_center_id",
    tables["cost_centers"],
    "cost_center_id"
)

check_reference(
    "Ledger invoice",
    tables["general_ledger"],
    "invoice_id",
    invoices,
    "invoice_id"
)

check_reference(
    "Ledger account",
    tables["general_ledger"],
    "account_id",
    tables["chart_of_accounts"],
    "account_id"
)

check_reference(
    "Payment invoice",
    tables["payments"],
    "invoice_id",
    invoices,
    "invoice_id"
)

check_reference(
    "Invoice shipment",
    invoices,
    "shipment_id",
    tables["transport_operations"],
    "shipment_id"
)

check_reference(
    "Sales customer",
    invoices[invoices["invoice_type"] == "SALES"],
    "counterparty_id",
    tables["customers"],
    "customer_id"
)

check_reference(
    "Purchase supplier",
    invoices[invoices["invoice_type"] == "PURCHASE"],
    "counterparty_id",
    tables["suppliers"],
    "supplier_id"
)

pd.DataFrame(reference_results).to_csv(
    OUTPUT / "referential_integrity_report.csv",
    index=False
)

print("\n" + "=" * 65)
print("DATA QUALITY ASSESSMENT COMPLETED")
print(f"Reports saved to: {OUTPUT}")
print("=" * 65)