from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

cases = pd.read_csv(
    ROOT / "validation" / "injected_cases.csv"
)

print("=" * 75)
print("VALIDATION DATASET INSPECTION")
print("=" * 75)

print(f"\nTotal injected cases: {len(cases)}")

print(
    f"Unique case IDs: "
    f"{cases['injected_case_id'].nunique()}"
)

print(
    f"Unique issue types: "
    f"{cases['issue_type'].nunique()}"
)

print(
    f"Unique invoice IDs: "
    f"{cases['invoice_id'].nunique()}"
)

print("\nMISSING VALUES")
print(cases.isna().sum().to_string())

print("\nDUPLICATE CASE IDS")
print(cases["injected_case_id"].duplicated().sum())

print("\nISSUE TYPE DISTRIBUTION")
print(cases["issue_type"].value_counts().to_string())

print("\nEXAMPLES BY ISSUE TYPE")

for issue_type, group in cases.groupby("issue_type"):

    print("\n" + "-" * 75)
    print(f"ISSUE TYPE: {issue_type}")
    print(f"Number of cases: {len(group)}")

    print(
        group.head(5).to_string(index=False)
    )

print("\nINVOICES WITH MULTIPLE INJECTED ISSUES")

multiple_issues = (
    cases.groupby("invoice_id")
    .agg(
        injected_cases=("injected_case_id", "count"),
        issue_types=("issue_type", "nunique")
    )
    .reset_index()
)

multiple_issues = multiple_issues[
    multiple_issues["injected_cases"] > 1
]

print(
    f"Affected invoice identifiers: "
    f"{len(multiple_issues)}"
)

print(
    multiple_issues.head(15).to_string(index=False)
)

print("\nVALIDATION DATASET INSPECTION COMPLETED")