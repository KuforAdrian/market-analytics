
from pathlib import Path
import pandas as pd

# =====================================================
# 1. DEFINE PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"

REPORT_FOLDER = BASE_DIR / "validation" / "reports"

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)


# =====================================================
# 2. LOAD MASTER DATA
# =====================================================

print("Loading master data...")

df = pd.read_csv(MASTER_FILE)

print("Master data loaded successfully.")
print("Total records:", len(df))


# =====================================================
# 3. IDENTIFY GENERIC SALE RECORDS
# =====================================================

type_values = (
    df["TYPE"]
    .fillna("")
    .astype("string")
    .str.strip()
    .str.lower()
)

sale_mask = type_values.eq("sale")

sale_records = df[sale_mask].copy()

print("\n========== GENERIC SALE ANALYSIS ==========")

print("Total generic Sale records:", len(sale_records))


# =====================================================
# 4. ANALYSE BY SOURCE FILE
# =====================================================

print("\nRecords by source file:")

print(
    sale_records["SOURCE_FILE"]
    .value_counts()
    .sort_index()
    .to_string()
)


# =====================================================
# 5. ANALYSE BY VARIETY
# =====================================================

print("\nRecords by variety:")

print(
    sale_records["VARIETY"]
    .fillna("[MISSING]")
    .value_counts()
    .to_string()
)


# =====================================================
# 6. ANALYSE BY GRADE
# =====================================================

print("\nRecords by grade:")

print(
    sale_records["GRADE"]
    .fillna("[MISSING]")
    .value_counts()
    .to_string()
)


# =====================================================
# 7. ANALYSE BY MARKET
# =====================================================

print("\nRecords by market:")

print(
    sale_records["MARKET"]
    .fillna("[MISSING]")
    .value_counts()
    .to_string()
)


# =====================================================
# 8. ANALYSE BY UNIT
# =====================================================

print("\nRecords by unit:")

print(
    sale_records["UNIT"]
    .fillna("[MISSING]")
    .value_counts()
    .to_string()
)


# =====================================================
# 9. CHECK QUANTITY, RATE AND AMOUNT
# =====================================================

for column in ["QTY", "RATE", "AMOUNT"]:

    values = pd.to_numeric(
        sale_records[column],
        errors="coerce"
    )

    print(f"\n{column} summary:")

    print(values.describe().to_string())

    print("Missing or non-numeric:", int(values.isna().sum()))


# =====================================================
# 10. CHECK MARKET AND VARIETY COMBINATIONS
# =====================================================

print("\nMarket and variety combinations:")

print(
    sale_records.groupby(
        ["MARKET", "VARIETY"],
        dropna=False
    )
    .size()
    .to_string()
)


# =====================================================
# 11. SAVE PRIVACY-SAFE REPORT
# =====================================================

report_columns = [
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
    "MARKET"
]

report = sale_records[report_columns].copy()

output_file = REPORT_FOLDER / "generic_sale_transactions.csv"

report.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\nReport saved to:")
print(output_file)

print("\nGENERIC SALE ANALYSIS COMPLETED")
