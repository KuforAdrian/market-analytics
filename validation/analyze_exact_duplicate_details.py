
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. DEFINE PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_FOLDER = BASE_DIR / "validation" / "reports"

MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading duplicate candidates and master data...")

duplicates = pd.read_csv(
    REPORT_FOLDER / "exact_duplicate_candidates.csv"
)

master = pd.read_csv(MASTER_FILE)

# --------------------------------------------------
# 3. SELECT SAFE TRANSACTION COLUMNS
# --------------------------------------------------

columns_to_show = [
    "SOURCE_FILE",
    "SOURCE_ROW",
    "TXN_NO",
    "TXN_DATE",
    "TYPE",
    "VARIETY",
    "GRADE",
    "QTY",
    "UNIT",
    "RATE",
    "AMOUNT",
    "MARKET",
    "MOISTURE",
    "FOREIGN_MATTER"
]

# --------------------------------------------------
# 4. RETRIEVE FULL TRANSACTION DETAILS
# --------------------------------------------------

details = duplicates[
    ["DUPLICATE_GROUP_ID", "SOURCE_FILE", "SOURCE_ROW"]
].merge(
    master,
    on=["SOURCE_FILE", "SOURCE_ROW"],
    how="left",
    validate="one_to_one"
)

print(f"Details: {details}")
print(f"Length of details: {len(details)}")
# Keep only the approved columns
details = details[
    ["DUPLICATE_GROUP_ID"] + columns_to_show
]

print(f"Details 2: {details}")
print(f"Length of details 2: {len(details)}")

# --------------------------------------------------
# 5. SORT RECORDS
# --------------------------------------------------

details = details.sort_values(
    by=["DUPLICATE_GROUP_ID", "SOURCE_ROW"]
)

print(f"Details 3: {details}")
print(f"Length of details 3: {len(details)}")

# --------------------------------------------------
# 6. SAVE INVESTIGATION REPORT
# --------------------------------------------------

output_file = (
    REPORT_FOLDER /
    "exact_duplicate_detailed_investigation.csv"
)

details.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 7. DISPLAY SUMMARY
# --------------------------------------------------

print("\n========== DUPLICATE DETAIL INVESTIGATION ==========")

print("Candidate rows:", len(details))

print(
    "Unique duplicate groups:",
    details["DUPLICATE_GROUP_ID"].nunique()
)

print("\nFirst 10 records:")

print(details.head(10).to_string(index=False))

print("\nReport saved to:")

print(output_file)

print("\nDUPLICATE DETAIL INVESTIGATION COMPLETED")
