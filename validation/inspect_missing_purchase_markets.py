
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. Define project paths
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"

REPORT_FOLDER = BASE_DIR / "validation" / "reports"


# --------------------------------------------------
# 2. Load master data
# --------------------------------------------------

print("Loading master data...")

df = pd.read_csv(MASTER_FILE)

print("Master data loaded successfully.")
print("Total records:", len(df))


# --------------------------------------------------
# 3. Identify purchase records
# --------------------------------------------------

purchase_types = ["Kharidi", "PUR", "Purchase"]

purchase_mask = df["TYPE"].isin(purchase_types)


# --------------------------------------------------
# 4. Identify missing market values
# --------------------------------------------------

market = df["MARKET"].astype("string").str.strip()

missing_market_mask = market.isna() | market.eq("")

missing_markets = df[
    purchase_mask & missing_market_mask
].copy()


# --------------------------------------------------
# 5. General summary
# --------------------------------------------------

print("\n========== MISSING PURCHASE MARKET ANALYSIS ==========")

print("Total purchase records:", purchase_mask.sum())

print("Missing market values:", len(missing_markets))

print(
    "Percentage of purchase records with missing markets:",
    round(
        len(missing_markets) / purchase_mask.sum() * 100,
        2
    ),
    "%"
)


# --------------------------------------------------
# 6. Missing markets by transaction type
# --------------------------------------------------

print("\nMissing markets by transaction type:")

print(
    missing_markets["TYPE"]
    .value_counts()
    .to_string()
)


# --------------------------------------------------
# 7. Missing markets by source file
# --------------------------------------------------

print("\nMissing markets by source file:")

print(
    missing_markets.groupby("SOURCE_FILE")
    .size()
    .to_string()
)


# --------------------------------------------------
# 8. Missing markets by soybean variety
# --------------------------------------------------

print("\nVariety distribution:")

print(
    missing_markets["VARIETY"]
    .value_counts(dropna=False)
    .to_string()
)


# --------------------------------------------------
# 9. Missing markets by grade
# --------------------------------------------------

print("\nGrade distribution:")

print(
    missing_markets["GRADE"]
    .value_counts(dropna=False)
    .to_string()
)


# --------------------------------------------------
# 10. Save detailed report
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

report = missing_markets[report_columns].copy()

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

output_file = REPORT_FOLDER / "missing_purchase_markets.csv"

report.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)


# --------------------------------------------------
# 11. Completion message
# --------------------------------------------------

print("\nReport saved to:")
print(output_file)

print("\nMISSING PURCHASE MARKET ANALYSIS COMPLETED")
