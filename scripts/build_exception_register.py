from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs" / "exception_register"

OUTPUT.mkdir(parents=True, exist_ok=True)

REPORTING_DATE = "2026-02-28"

rules = [
    (
        "DQ01", "sql_exploration/duplicate_invoices.csv",
        "invoice_id", "Duplicate invoice identifier",
        "HIGH", "Financial Data Quality",
        "Ambiguous invoice identification",
        "Investigate duplicate invoice records",
        None, "NOT_QUANTIFIED"
    ),
    (
        "C01", "invoice_reconciliation/C01_invoice_arithmetic.csv",
        "invoice_id", "Invoice arithmetic mismatch",
        "HIGH", "Financial Accounting",
        "Incorrect invoice calculation",
        "Recalculate invoice amounts",
        "difference_eur", "DISCREPANCY"
    ),
    (
        "C02", "invoice_reconciliation/C02_invalid_due_dates.csv",
        "invoice_id", "Invalid invoice due date",
        "MEDIUM", "Financial Accounting",
        "Incorrect payment scheduling",
        "Validate invoice and due dates",
        "gross_eur", "FLAGGED_DOCUMENT_VALUE"
    ),
    (
        "C03", "invoice_reconciliation/C03_missing_ledger_entries.csv",
        "invoice_id", "Missing ledger entry",
        "HIGH", "General Ledger Accounting",
        "Incomplete financial reporting",
        "Investigate and reconcile missing posting",
        "gross_eur", "FLAGGED_DOCUMENT_VALUE"
    ),
    (
        "C04", "invoice_reconciliation/C04_unbalanced_journals.csv",
        "journal_id", "Unbalanced journal",
        "CRITICAL", "General Ledger Accounting",
        "Violation of double-entry consistency",
        "Reconcile debit and credit entries",
        "difference_eur", "DISCREPANCY"
    ),
    (
        "C05", "invoice_reconciliation/C05_cost_center_mismatch.csv",
        "invoice_id", "Cost center mismatch",
        "MEDIUM", "Controlling",
        "Incorrect cost allocation",
        "Validate assigned cost center",
        None, "NOT_QUANTIFIED"
    ),
    (
        "C07", "advanced_reconciliation/C07_tax_amount_validation.csv",
        "invoice_id", "Incorrect tax amount",
        "HIGH", "Tax Accounting",
        "Incorrect tax calculation",
        "Recalculate expected tax amount",
        "difference_eur", "DISCREPANCY"
    ),
    (
        "C08", "advanced_reconciliation/C08_net_amount_reconciliation.csv",
        "invoice_id", "Net amount mismatch",
        "HIGH", "General Ledger Accounting",
        "Incorrect revenue or expense recognition",
        "Reconcile invoice and ledger net amounts",
        "difference_eur", "DISCREPANCY"
    ),
    (
        "C09", "advanced_reconciliation/C09_tax_ledger_reconciliation.csv",
        "invoice_id", "Tax ledger mismatch",
        "HIGH", "Tax Accounting",
        "Inconsistent tax posting",
        "Reconcile invoice tax and ledger tax",
        "difference_eur", "DISCREPANCY"
    ),
    (
        "C10", "advanced_reconciliation/C10_gross_amount_reconciliation.csv",
        "invoice_id", "Gross amount mismatch",
        "HIGH", "General Ledger Accounting",
        "Incorrect receivable or payable recognition",
        "Reconcile invoice gross amount",
        "difference_eur", "DISCREPANCY"
    ),
    (
        "C11", "advanced_reconciliation/C11_unexpected_ledger_accounts.csv",
        "invoice_id", "Unexpected ledger account",
        "HIGH", "General Ledger Accounting",
        "Incorrect account classification",
        "Validate account assignment",
        None, "NOT_QUANTIFIED"
    ),
    (
        "C12", "advanced_reconciliation/C12_posting_period_mismatch.csv",
        "invoice_id", "Posting period mismatch",
        "LOW", "General Ledger Accounting",
        "Potential accounting cut-off issue",
        "Review posting date and accounting period",
        None, "NOT_QUANTIFIED"
    ),
    (
        "C13", "payment_reconciliation/C13_duplicate_payments.csv",
        "payment_id", "Duplicate payment identifier",
        "HIGH", "Financial Data Quality",
        "Potential duplicate payment processing",
        "Investigate duplicate payment records",
        "combined_amount_eur", "FLAGGED_GROUP_VALUE"
    ),
    (
        "C14", "payment_reconciliation/C14_unmatched_payments.csv",
        "payment_id", "Unmatched payment",
        "HIGH", "Treasury",
        "Unallocated cash transaction",
        "Identify corresponding invoice",
        "amount_eur", "FLAGGED_PAYMENT_VALUE"
    ),
    (
        "C15", "payment_reconciliation/C15_non_positive_payments.csv",
        "payment_id", "Non-positive payment",
        "MEDIUM", "Treasury",
        "Potential invalid payment amount",
        "Validate transaction amount",
        "amount_eur", "FLAGGED_PAYMENT_VALUE"
    ),
    (
        "C16", "payment_reconciliation/C16_payments_before_invoice.csv",
        "payment_id", "Payment before invoice",
        "MEDIUM", "Treasury",
        "Potential chronological inconsistency",
        "Determine whether payment is an advance",
        "amount_eur", "FLAGGED_PAYMENT_VALUE"
    ),
    (
        "C17", "payment_reconciliation/C17_invoices_without_payments.csv",
        "invoice_id", "Invoice without payment",
        "LOW", "Financial Accounting",
        "Potential outstanding balance",
        "Review payment status and due date",
        "gross_eur", "FLAGGED_DOCUMENT_VALUE"
    ),
    (
        "C18", "payment_reconciliation/C18_currency_mismatch.csv",
        "payment_id", "Currency mismatch",
        "HIGH", "Treasury",
        "Incorrect payment currency",
        "Validate invoice and payment currencies",
        "amount_eur", "FLAGGED_PAYMENT_VALUE"
    ),
    (
        "WC01", "working_capital/overpayments.csv",
        "invoice_id", "Invoice overpayment",
        "MEDIUM", "Financial Accounting",
        "Excess allocated payment",
        "Investigate and resolve overpayment",
        "outstanding_eur", "DISCREPANCY"
    )
]

records = []
coverage = []

for rule in rules:

    (
        control_id,
        source,
        entity_column,
        category,
        severity,
        department,
        risk,
        action,
        amount_column,
        amount_basis
    ) = rule

    source_path = ROOT / "outputs" / source

    if not source_path.exists():
        raise FileNotFoundError(source_path)

    df = pd.read_csv(source_path)

    coverage.append({
        "control_id": control_id,
        "source_report": source,
        "source_rows": len(df)
    })

    for _, row in df.iterrows():

        current_severity = severity
        current_department = department
        current_risk = risk
        current_action = action

        invoice_type = row.get("invoice_type", None)

        if control_id in ("C17", "WC01"):

            if invoice_type == "SALES":
                current_department = "Accounts Receivable"

            elif invoice_type == "PURCHASE":
                current_department = "Accounts Payable"

        if control_id == "C12":

            delay = row.get("posting_delay_days", 0)

            if str(row.get("invoice_period", ""))[:4] != str(
                row.get("posting_period", "")
            )[:4]:

                current_severity = "HIGH"
                current_risk = "Potential year-end cut-off issue"

            elif abs(delay) > 30:

                current_severity = "MEDIUM"

        amount = None

        if amount_column and amount_column in df.columns:

            if pd.notna(row[amount_column]):
                amount = round(abs(float(row[amount_column])), 2)

        records.append({
            "exception_id": f"EXC{len(records) + 1:06d}",
            "control_id": control_id,
            "entity_type": entity_column.replace("_id", "").upper(),
            "entity_id": row[entity_column],
            "invoice_id": row.get("invoice_id", None),
            "invoice_row_id": row.get("invoice_row_id", None),
            "payment_row_id": row.get("payment_row_id", None),
            "invoice_type": invoice_type,
            "exception_category": category,
            "severity": current_severity,
            "flagged_amount_eur": amount,
            "amount_basis": amount_basis,
            "risk_description": current_risk,
            "recommended_action": current_action,
            "responsible_department": current_department,
            "resolution_status": "OPEN",
            "reporting_date": REPORTING_DATE,
            "source_report": source
        })

register = pd.DataFrame(records)
coverage_df = pd.DataFrame(coverage)

severity_order = {
    "CRITICAL": 1,
    "HIGH": 2,
    "MEDIUM": 3,
    "LOW": 4
}

register["severity_rank"] = (
    register["severity"].map(severity_order)
)

register = register.sort_values(
    ["severity_rank", "control_id", "entity_id"]
)

register.to_csv(
    OUTPUT / "financial_exception_register.csv",
    index=False
)

coverage_df.to_csv(
    OUTPUT / "control_coverage.csv",
    index=False
)

assert len(register) == coverage_df["source_rows"].sum()
assert register["exception_id"].is_unique

print("=" * 75)
print("FINANCIAL EXCEPTION REGISTER")
print("=" * 75)

print(f"\nTotal findings: {len(register):,}")

print("\nFINDINGS BY SEVERITY")
print(register["severity"].value_counts().to_string())

print("\nFINDINGS BY CONTROL")
print(register["control_id"].value_counts().to_string())

print("\nFINDINGS BY RESPONSIBLE DEPARTMENT")
print(
    register["responsible_department"]
    .value_counts()
    .to_string()
)

print("\nREGISTER PREVIEW")

print(
    register[
        [
            "exception_id",
            "control_id",
            "entity_id",
            "severity",
            "flagged_amount_eur",
            "responsible_department"
        ]
    ].head(15).to_string(index=False)
)

print("\nEXCEPTION REGISTER COMPLETED")
print(f"Reports saved to: {OUTPUT}")