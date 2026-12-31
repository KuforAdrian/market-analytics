
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. DEFINE PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"
REPORT_FOLDER = BASE_DIR / "validation" / "reports"


# --------------------------------------------------
# 2. LOAD MASTER DATA
# --------------------------------------------------

print("Loading master data...")

df = pd.read_csv(MASTER_FILE)

print("Master data loaded successfully.")
print("Total records:", len(df))


# --------------------------------------------------
# 3. IDENTIFY PURCHASE RECORDS
# --------------------------------------------------

purchase_types = ["Kharidi", "PUR", "Purchase"]

purchase_mask = df["TYPE"].isin(purchase_types)


# --------------------------------------------------
# 4. IDENTIFY MISSING PARTY CODES
# --------------------------------------------------

party_code = df["PARTY_CODE"].astype("string").str.strip()

missing_code_mask = (
    party_code.isna() |
    party_code.eq("")
)

missing_codes = df[
    purchase_mask & missing_code_mask
].copy()


# --------------------------------------------------
# 5. DISPLAY SUMMARY
# --------------------------------------------------

print("\n========== MISSING PARTY CODE ANALYSIS ==========")

total_purchases = purchase_mask.sum()

print("Total purchase records:", total_purchases)
print("Missing party codes:", len(missing_codes))

percentage = (
    len(missing_codes) / total_purchases * 100
    if total_purchases > 0 else 0
)

print(
    "Percentage of purchases with missing party codes:",
    round(percentage, 2),
    "%"
)


# --------------------------------------------------
# 6. ANALYSE MISSING CODES BY TRANSACTION TYPE
# --------------------------------------------------

print("\nMissing party codes by transaction type:")

print(
    missing_codes["TYPE"]
    .value_counts()
    .to_string()
)


# --------------------------------------------------
# 7. ANALYSE MISSING CODES BY SOURCE FILE
# --------------------------------------------------

print("\nMissing party codes by source file:")

print(
    missing_codes.groupby("SOURCE_FILE")
    .size()
    .to_string()
)


# --------------------------------------------------
# 8. ANALYSE MISSING CODES BY MARKET
# --------------------------------------------------

print("\nMissing party codes by market:")

print(
    missing_codes["MARKET"]
    .fillna("[MISSING]")
    .value_counts()
    .to_string()
)


# --------------------------------------------------
# 9. CREATE A REPORT WITHOUT PERSONAL DATA
# --------------------------------------------------

report_columns = [
    "SOURCE_FILE",
    "SOURCE_ROW",
    "TXN_NO",
    "TYPE",
    "TXN_DATE",
    "VARIETY",
    "GRADE",
    "QTY",
    "UNIT",
    "RATE",
    "AMOUNT",
    "MARKET"
]

report = missing_codes[report_columns].copy()


# --------------------------------------------------
# 10. SAVE REPORT
# --------------------------------------------------

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

output_file = REPORT_FOLDER / "missing_party_codes.csv"

report.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\nReport saved to:")
print(output_file)

print("\nMISSING PARTY CODE ANALYSIS COMPLETED")
