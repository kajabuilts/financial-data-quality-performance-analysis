from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "outputs" / "exception_register"

register = pd.read_csv(
    OUTPUT / "financial_exception_register.csv"
)

severity_summary = (
    register
    .groupby(
        ["severity", "severity_rank"],
        as_index=False
    )
    .agg(
        findings=("exception_id", "count")
    )
    .sort_values("severity_rank")
)

severity_summary["share_pct"] = (
    severity_summary["findings"]
    / len(register) * 100
).round(2)

department_summary = (
    register
    .groupby(
        "responsible_department",
        as_index=False
    )
    .agg(
        findings=("exception_id", "count"),
        critical_findings=(
            "severity",
            lambda x: (x == "CRITICAL").sum()
        ),
        high_findings=(
            "severity",
            lambda x: (x == "HIGH").sum()
        )
    )
    .sort_values("findings", ascending=False)
)

control_summary = (
    register
    .groupby(
        [
            "control_id",
            "exception_category",
            "amount_basis"
        ],
        as_index=False
    )
    .agg(
        findings=("exception_id", "count"),
        quantified_findings=(
            "flagged_amount_eur", "count"
        ),
        flagged_amount_eur=(
            "flagged_amount_eur",
            lambda x: x.sum(min_count=1)
        )
    )
)

control_summary["flagged_amount_eur"] = (
    control_summary["flagged_amount_eur"].round(2)
)

priority_queue = register[
    register["severity"].isin(["CRITICAL", "HIGH"])
].copy()

priority_queue = priority_queue.sort_values(
    ["severity_rank", "flagged_amount_eur"],
    ascending=[True, False]
)

invoice_findings = register[
    register["invoice_id"].notna()
].copy()

invoice_risk_summary = (
    invoice_findings
    .groupby("invoice_id", as_index=False)
    .agg(
        findings=("exception_id", "count"),
        affected_controls=("control_id", "nunique"),
        highest_severity_rank=("severity_rank", "min"),
        controls=(
            "control_id",
            lambda x: ", ".join(sorted(set(x)))
        )
    )
)

invoice_risk_summary = invoice_risk_summary.sort_values(
    ["affected_controls", "highest_severity_rank"],
    ascending=[False, True]
)

multi_control_invoices = invoice_risk_summary[
    invoice_risk_summary["affected_controls"] > 1
]

reports = {
    "severity_summary": severity_summary,
    "department_summary": department_summary,
    "control_summary": control_summary,
    "priority_review_queue": priority_queue,
    "invoice_risk_summary": invoice_risk_summary,
    "multi_control_invoices": multi_control_invoices
}

for name, report in reports.items():

    report.to_csv(
        OUTPUT / f"{name}.csv",
        index=False
    )

print("=" * 75)
print("FINANCIAL EXCEPTION ANALYSIS")
print("=" * 75)

print("\nSEVERITY SUMMARY")
print(severity_summary.to_string(index=False))

print("\nDEPARTMENT SUMMARY")
print(department_summary.to_string(index=False))

print("\nCONTROL SUMMARY")
print(control_summary.to_string(index=False))

print("\nRISK MANAGEMENT KPIs")

print(f"Total findings: {len(register):,}")

print(
    f"Critical findings: "
    f"{(register['severity'] == 'CRITICAL').sum():,}"
)

print(
    f"High findings: "
    f"{(register['severity'] == 'HIGH').sum():,}"
)

print(
    f"Priority review queue: "
    f"{len(priority_queue):,}"
)

print(
    f"Unique linked invoice identifiers: "
    f"{len(invoice_risk_summary):,}"
)

print(
    f"Invoices flagged by multiple controls: "
    f"{len(multi_control_invoices):,}"
)

print("\nTOP 10 MULTI-CONTROL INVOICES")

print(
    multi_control_invoices
    .head(10)
    .to_string(index=False)
)

print("\nEXCEPTION ANALYSIS COMPLETED")
print(f"Reports saved to: {OUTPUT}")