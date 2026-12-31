from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"
REPORT_FOLDER = BASE_DIR / "validation" / "reports"

print("Loading master data...")
df = pd.read_csv(MASTER_FILE)

# Use the same provisional purchase classification
purchase_types = ["Kharidi", "PUR", "Purchase"]
purchase_mask = df["TYPE"].isin(purchase_types)

# Parse dates using mixed-format support
df["TXN_DATE_PARSED"] = pd.to_datetime(
    df["TXN_DATE"],
    errors="coerce",
    dayfirst=True,
    format="mixed"
)

df["PAY_DATE_PARSED"] = pd.to_datetime(
    df["PAY_DATE"],
    errors="coerce",
    dayfirst=True,
    format="mixed"
)

# Find payment dates earlier than transaction dates
anomalies = df[
    purchase_mask
    & df["TXN_DATE_PARSED"].notna()
    & df["PAY_DATE_PARSED"].notna()
    & (df["PAY_DATE_PARSED"] < df["TXN_DATE_PARSED"])
].copy()

anomalies["DAYS_PAYMENT_BEFORE_TXN"] = (
    anomalies["TXN_DATE_PARSED"] - anomalies["PAY_DATE_PARSED"]
).dt.days

# Keep only non-personal fields
report_columns = [
    "SOURCE_FILE",
    "SOURCE_ROW",
    "TXN_NO",
    "TYPE",
    "TXN_DATE",
    "PAY_DATE",
    "TXN_DATE_PARSED",
    "PAY_DATE_PARSED",
    "PARTY_CODE",
    "VARIETY",
    "QTY",
    "UNIT",
    "RATE",
    "AMOUNT",
    "MARKET"
]

report = anomalies[report_columns].copy()

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

output_file = REPORT_FOLDER / "payment_date_anomalies.csv"
report.to_csv(output_file, index=False, encoding="utf-8-sig")

print("\n========== PAYMENT DATE ANOMALIES ==========")
print("Total anomalous records:", len(report))

print("\nRecords by transaction type:")
print(report["TYPE"].value_counts().to_string())


print("\nDifference in days:")
print(
    anomalies["DAYS_PAYMENT_BEFORE_TXN"]
    .value_counts()
    .sort_index()
    .to_string()
)

print("\nAverage days between payment and transaction:")
print(
    anomalies["DAYS_PAYMENT_BEFORE_TXN"].mean()
)

print("\nAnomalies by source file:")
print(
    anomalies.groupby("SOURCE_FILE").size().to_string()
)


print("\nAnomaly details:")
print(
    report[
        ["TXN_NO", "TXN_DATE", "PAY_DATE", "SOURCE_FILE", "SOURCE_ROW"]
    ].to_string(index=False)
)

print("\nReport saved to:")
print(output_file)