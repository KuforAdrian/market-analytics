
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"
REPORT_FOLDER = BASE_DIR / "validation" / "reports"

print("Loading master data...")
df = pd.read_csv(MASTER_FILE)

purchase_types = ["Kharidi", "PUR", "Purchase"]
purchase_mask = df["TYPE"].isin(purchase_types)

pay_date = df["PAY_DATE"].astype("string").str.strip()

missing_mask = pay_date.isna() | pay_date.eq("")

missing_payments = df[
    purchase_mask & missing_mask
].copy()

print("\n========== MISSING PAYMENT DATE ANALYSIS ==========")
print("Total purchase records:", purchase_mask.sum())
print("Missing payment dates:", len(missing_payments))

print("\nMissing payment dates by transaction type:")
print(missing_payments["TYPE"].value_counts().to_string())

print("\nMissing payment dates by source file:")
print(
    missing_payments.groupby("SOURCE_FILE")
    .size()
    .to_string()
)

print("\nMissing payment dates by market:")
print(
    missing_payments["MARKET"]
    .fillna("[MISSING]")
    .value_counts()
    .to_string()
)

# Exclude personal information from the report
report_columns = [
    "SOURCE_FILE",
    "SOURCE_ROW",
    "TXN_NO",
    "TYPE",
    "TXN_DATE",
    "PAY_DATE",
    "PARTY_CODE",
    "VARIETY",
    "QTY",
    "UNIT",
    "RATE",
    "AMOUNT",
    "MARKET"
]

report = missing_payments[report_columns]

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

output_file = REPORT_FOLDER / "missing_payment_dates.csv"

report.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\nReport saved to:")
print(output_file)

print("\nMISSING PAYMENT DATE ANALYSIS COMPLETED")
