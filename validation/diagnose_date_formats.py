
from pathlib import Path
import pandas as pd

# 1. Define paths
BASE_DIR = Path(__file__).resolve().parent.parent
MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"
REPORT_FOLDER = BASE_DIR / "validation" / "reports"

# 2. Load master data
print("Loading master data...")
df = pd.read_csv(MASTER_FILE)

# 3. Inspect both date columns
date_columns = ["TXN_DATE", "PAY_DATE"]

diagnostic_results = []

for column in date_columns:

    print(f"\n========== {column} ANALYSIS ==========")

    # Preserve the original date strings
    original = df[column].astype("string").str.strip()

    # Identify truly missing values
    missing_mask = original.isna() | original.eq("")

    # Try the original parsing approach
    default_parsed = pd.to_datetime(
        original,
        errors="coerce",
        dayfirst=True
    )

    # Try mixed-format parsing
    mixed_parsed = pd.to_datetime(
        original,
        errors="coerce",
        dayfirst=True,
        format="mixed"
    )

    # Identify values that failed mixed-format parsing
    invalid_mask = (
        ~missing_mask &
        mixed_parsed.isna()
    )

    print("Total records:", len(original))
    print("Truly missing values:", missing_mask.sum())
    print("Default parser failures:", default_parsed.isna().sum())
    print("Mixed-format parser failures:", invalid_mask.sum())

    # Compare parser results
    print(
        "Records successfully parsed by mixed format:",
        mixed_parsed.notna().sum()
    )

    # Show examples of values that still fail
    print("\nMost common unparseable values:")

    invalid_values = (
        original[invalid_mask]
        .value_counts()
        .head(20)
    )

    if invalid_values.empty:
        print("No unparseable non-missing values found.")
    else:
        print(invalid_values.to_string())

    # Save diagnostic results
    for value, count in invalid_values.items():

        diagnostic_results.append({
            "COLUMN_NAME": column,
            "UNPARSEABLE_VALUE": value,
            "RECORD_COUNT": count
        })


# 4. Save report
REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

report = pd.DataFrame(diagnostic_results)

output_file = (
    REPORT_FOLDER / "date_format_diagnostic.csv"
)

report.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\nDiagnostic report saved to:")
print(output_file)

print("\nDATE FORMAT DIAGNOSTIC COMPLETED")
