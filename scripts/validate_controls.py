from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs" / "validation"

OUTPUT.mkdir(parents=True, exist_ok=True)

cases = pd.read_csv(
    ROOT / "validation" / "injected_cases.csv"
)

register = pd.read_csv(
    ROOT / "outputs" / "exception_register"
    / "financial_exception_register.csv"
)

ledger = pd.read_csv(
    ROOT / "data" / "raw" / "general_ledger.csv"
)

payments = pd.read_csv(
    ROOT / "data" / "raw" / "payments.csv"
)

posting = pd.read_csv(
    ROOT / "outputs" / "advanced_reconciliation"
    / "C12_posting_period_mismatch.csv"
)

mapping = {
    "DUPLICATE_INVOICE": "DQ01",
    "MISSING_JOURNAL": "C03",
    "LEDGER_NET_MISMATCH": "C08",
    "UNBALANCED_JOURNAL": "C04",
    "TAX_RULE_MISMATCH": "C07",
    "COST_CENTER_MISMATCH": "C05",
    "OVERPAYMENT": "WC01",
    "LATE_POSTING": "C12",
    "DUPLICATE_PAYMENT": "C13",
    "ORPHAN_PAYMENT": "C14"
}

assert cases["injected_case_id"].is_unique

assert set(cases["issue_type"]) == set(mapping)

cases["expected_control"] = (
    cases["issue_type"].map(mapping)
)

# Build invoice-level detection records

detection_records = []

for issue_type, control_id in mapping.items():

    findings = register[
        register["control_id"] == control_id
    ].copy()

    if control_id == "C04":

        linked = findings.merge(
            ledger[
                ["journal_id", "invoice_id"]
            ].drop_duplicates(),
            left_on="entity_id",
            right_on="journal_id",
            how="left",
            suffixes=("", "_linked")
        )

        invoice_ids = linked["invoice_id_linked"]

    elif control_id == "C13":

        linked = findings.merge(
            payments[
                ["payment_id", "invoice_id"]
            ].drop_duplicates(),
            left_on="entity_id",
            right_on="payment_id",
            how="left",
            suffixes=("", "_linked")
        )

        invoice_ids = linked["invoice_id_linked"]

    else:

        invoice_ids = findings["invoice_id"]

    if invoice_ids.isna().any():

        raise ValueError(
            f"Missing invoice mapping for {control_id}"
        )

    for invoice_id in invoice_ids.unique():

        detection_records.append({
            "issue_type": issue_type,
            "control_id": control_id,
            "invoice_id": invoice_id
        })

detections = pd.DataFrame(
    detection_records
).drop_duplicates()

# Match injected cases with expected controls

results = cases.merge(
    detections.assign(detected=True),
    left_on=[
        "issue_type",
        "expected_control",
        "invoice_id"
    ],
    right_on=[
        "issue_type",
        "control_id",
        "invoice_id"
    ],
    how="left",
    validate="one_to_one"
)

results["detected"] = results["detected"].eq(True)

results["validation_status"] = results[
    "detected"
].map({
    True: "DETECTED",
    False: "MISSED"
})

results = results.drop(columns=["control_id"])

assert len(results) == len(cases)

# Detection summary by issue type

summary = (
    results.groupby(
        ["issue_type", "expected_control"],
        as_index=False
    )
    .agg(
        injected_cases=("injected_case_id", "count"),
        detected_cases=("detected", "sum")
    )
)

summary["missed_cases"] = (
    summary["injected_cases"]
    - summary["detected_cases"]
)

summary["recall_pct"] = (
    summary["detected_cases"]
    / summary["injected_cases"] * 100
).round(2)

# Identify additional findings

additional = detections.merge(
    cases[
        ["issue_type", "invoice_id"]
    ].drop_duplicates(),
    on=["issue_type", "invoice_id"],
    how="left",
    indicator=True
)

additional = additional[
    additional["_merge"] == "left_only"
].drop(columns=["_merge"])

# Check whether additional findings correspond
# to other injected issue types

other_issues = cases[
    ["invoice_id", "issue_type"]
].rename(columns={
    "issue_type": "other_injected_issue"
})

additional = additional.merge(
    other_issues,
    on="invoice_id",
    how="left"
)

additional["assessment_status"] = (
    "REQUIRES_CONTEXTUAL_REVIEW"
)

additional.loc[
    additional["other_injected_issue"].notna(),
    "assessment_status"
] = "OTHER_INJECTED_ISSUE_PRESENT"

# Control effectiveness summary

control_counts = (
    detections.groupby(
        "control_id",
        as_index=False
    )
    .agg(
        detected_invoice_ids=("invoice_id", "nunique")
    )
)

effectiveness = summary.merge(
    control_counts,
    left_on="expected_control",
    right_on="control_id",
    how="left"
)

effectiveness["detected_invoice_ids"] = (
    effectiveness["detected_invoice_ids"]
    .fillna(0)
    .astype(int)
)

effectiveness["additional_findings"] = (
    effectiveness["detected_invoice_ids"]
    - effectiveness["detected_cases"]
)

effectiveness["reference_match_pct"] = (
    effectiveness["detected_cases"]
    / effectiveness["detected_invoice_ids"]
    .replace(0, float("nan")) * 100
).round(2)

effectiveness = effectiveness.drop(
    columns=["control_id"]
)

# Separate late-posting threshold evaluation

late_cases = cases[
    cases["issue_type"] == "LATE_POSTING"
].copy()

significant_posting = posting[
    posting["posting_delay_days"] > 30
].copy()

significant_ids = set(
    significant_posting["invoice_id"]
)

late_cases["detected_above_30_days"] = (
    late_cases["invoice_id"].isin(significant_ids)
)

late_detected = int(
    late_cases["detected_above_30_days"].sum()
)

late_reference_ids = set(late_cases["invoice_id"])

late_additional = (
    significant_ids - late_reference_ids
)

late_summary = pd.DataFrame([{
    "threshold_days": 30,
    "injected_late_posting_cases": len(late_cases),
    "flagged_invoice_ids": len(significant_ids),
    "detected_injected_cases": late_detected,
    "missed_injected_cases": len(late_cases) - late_detected,
    "additional_invoice_ids": len(late_additional),
    "recall_pct": round(
        late_detected / len(late_cases) * 100, 2
    )
}])

# Overall validation KPIs

total_cases = len(results)

detected_cases = int(
    results["detected"].sum()
)

missed_cases = total_cases - detected_cases

kpis = pd.DataFrame([
    {
        "metric": "Total injected cases",
        "value": total_cases
    },
    {
        "metric": "Detected injected cases",
        "value": detected_cases
    },
    {
        "metric": "Missed injected cases",
        "value": missed_cases
    },
    {
        "metric": "Overall recall pct",
        "value": round(
            detected_cases / total_cases * 100, 2
        )
    },
    {
        "metric": "Missed detection rate pct",
        "value": round(
            missed_cases / total_cases * 100, 2
        )
    },
    {
        "metric": "Additional control findings",
        "value": len(additional)
    },
    {
        "metric": "Validated issue types",
        "value": len(mapping)
    }
])

missed = results[
    results["validation_status"] == "MISSED"
].copy()

# Export reports

reports = {
    "case_validation_results": results,
    "detection_summary_by_issue": summary,
    "control_effectiveness_summary": effectiveness,
    "missed_cases": missed,
    "additional_findings": additional,
    "validation_kpis": kpis,
    "late_posting_threshold_validation": late_summary,
    "late_posting_case_results": late_cases
}

for name, report in reports.items():

    report.to_csv(
        OUTPUT / f"{name}.csv",
        index=False
    )

# Display results

print("=" * 75)
print("FINANCIAL CONTROL EFFECTIVENESS VALIDATION")
print("=" * 75)

print("\nDETECTION SUMMARY BY ISSUE TYPE")
print(summary.to_string(index=False))

print("\nCONTROL EFFECTIVENESS")
print(effectiveness.to_string(index=False))

print("\nVALIDATION KPIs")
print(kpis.to_string(index=False))

print("\nLATE POSTING THRESHOLD VALIDATION")
print(late_summary.to_string(index=False))

print("\nADDITIONAL FINDINGS BY CONTROL")

if additional.empty:

    print("No additional findings.")

else:

    print(
        additional.groupby(
            ["control_id", "assessment_status"]
        ).size().to_string()
    )

print("\nADDITIONAL C08 FINDINGS")

print(
    additional[
        additional["control_id"] == "C08"
    ].to_string(index=False)
)

print("\nMISSED CASES")

if missed.empty:

    print("No missed injected cases.")

else:

    print(missed.to_string(index=False))

print("\nVALIDATION COMPLETED")
print(f"Reports saved to: {OUTPUT}")