from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "raw"

print("=" * 60)
print("FINANCIAL DATA QUALITY - INITIAL DATA INSPECTION")
print("=" * 60)

total_rows = 0

for file in sorted(DATA_PATH.glob("*.csv")):
    df = pd.read_csv(file)

    total_rows += len(df)

    print(f"\nDataset: {file.name}")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Missing values: {df.isna().sum().sum():,}")
    print(f"Exact duplicate rows: {df.duplicated().sum():,}")

    print("\nColumn types:")
    print(df.dtypes.to_string())

    print("-" * 60)

print(f"\nTOTAL RECORDS: {total_rows:,}")
print("Initial inspection completed.")