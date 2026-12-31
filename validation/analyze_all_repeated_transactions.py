from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_FOLDER = BASE_DIR / "validation" / "reports"

# 1. Load the repeated transaction report
repeated = pd.read_csv(
    REPORT_FOLDER / "repeated_transaction_numbers.csv"
)

# 2. Load the master dataset
master = pd.read_csv(
    BASE_DIR / "data" / "clean" / "master.csv"
)

# 3. Retrieve full transaction details
analysis_data = repeated.merge(
    master,
    on=["SOURCE_FILE", "SOURCE_ROW", "TXN_NO"],
    how="left",
    validate="one_to_one"
)

print(f"Analysis Data: {(analysis_data)}")
print(f"Length of Analysis Data: {len(analysis_data)}")

# 4. Group and analyse all repeated transactions
summary = analysis_data.groupby("TXN_NO").agg(
    RECORD_COUNT=("TXN_NO", "size"),
    UNIQUE_DATES=("TXN_DATE", "nunique"),
    UNIQUE_TYPES=("TYPE", "nunique"),
    UNIQUE_QUANTITIES=("QTY", "nunique"),
    UNIQUE_RATES=("RATE", "nunique"),
    UNIQUE_AMOUNTS=("AMOUNT", "nunique"),
    UNIQUE_MARKETS=("MARKET", "nunique"),
    MISSING_MARKETS=("MARKET", lambda x: x.isna().sum())
).reset_index()

# 5. Save the report
summary.to_csv(
    REPORT_FOLDER / "all_repeated_transaction_analysis.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n========== ALL REPEATED TRANSACTION ANALYSIS ==========")
print("Repeated transaction rows:", len(analysis_data))
print("Distinct transaction numbers:", len(summary))

print("\n", summary.to_string(index=False))

print("\nReport saved successfully.")