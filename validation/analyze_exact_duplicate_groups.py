
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. DEFINE PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_FOLDER = BASE_DIR / "validation" / "reports"

# --------------------------------------------------
# 2. LOAD EXACT DUPLICATE CANDIDATES
# --------------------------------------------------

print("Loading exact duplicate candidates...")

df = pd.read_csv(
    REPORT_FOLDER / "exact_duplicate_candidates.csv"
)

# --------------------------------------------------
# 3. CHECK THAT THE REQUIRED COLUMNS EXIST
# --------------------------------------------------

required_columns = [
    "DUPLICATE_GROUP_ID",
    "SOURCE_FILE",
    "SOURCE_ROW",
    "TXN_NO"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# --------------------------------------------------
# 4. ANALYSE EACH DUPLICATE GROUP
# --------------------------------------------------

summary = df.groupby(
    "DUPLICATE_GROUP_ID"
).agg(
    RECORD_COUNT=("DUPLICATE_GROUP_ID", "size"),
    UNIQUE_TXN_NO=("TXN_NO", "nunique"),
    UNIQUE_SOURCE_FILES=("SOURCE_FILE", "nunique"),
    UNIQUE_SOURCE_ROWS=("SOURCE_ROW", "nunique")
).reset_index()


print(f"Summary: {summary}")
print(f"Length of summary: {len(summary)}")

# --------------------------------------------------
# 5. SAVE GROUP SUMMARY
# --------------------------------------------------

summary.to_csv(
    REPORT_FOLDER / "exact_duplicate_group_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 6. DISPLAY RESULTS
# --------------------------------------------------

print("\n========== EXACT DUPLICATE GROUP ANALYSIS ==========")

print("Candidate rows:", len(df))

print("Duplicate groups:", len(summary))

print("\nGroup size distribution:")

print(
    summary["RECORD_COUNT"]
    .value_counts()
    .sort_index()
)

print("\nTotal records represented:", summary["RECORD_COUNT"].sum())

print("\nGroups with different transaction numbers:")

different_txn = summary[
    summary["UNIQUE_TXN_NO"] > 1
]

print(different_txn)

print("\nGroups containing records from multiple source files:")

multiple_files = summary[
    summary["UNIQUE_SOURCE_FILES"] > 1
]

print(multiple_files)

print("\nSummary report saved to:")

print(
    REPORT_FOLDER /
    "exact_duplicate_group_summary.csv"
)

print("\nEXACT DUPLICATE GROUP ANALYSIS COMPLETED")
