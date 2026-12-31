from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_FOLDER = BASE_DIR / "validation" / "reports"

# Load the detailed repeated transaction report
df = pd.read_csv(
    REPORT_FOLDER / "repeated_transactions_not_exact_duplicates.csv"
)

# Group records by transaction number
summary = df.groupby("TXN_NO").agg(
    RECORD_COUNT=("TXN_NO", "size"),
    UNIQUE_DATES=("TXN_DATE", "nunique"),
    UNIQUE_TYPES=("TYPE", "nunique"),
    UNIQUE_QUANTITIES=("QTY", "nunique"),
    UNIQUE_RATES=("RATE", "nunique"),
    UNIQUE_AMOUNTS=("AMOUNT", "nunique"),
    UNIQUE_MARKETS=("MARKET", "nunique")
).reset_index()

# Save investigation summary
summary.to_csv(
    REPORT_FOLDER / "repeated_transaction_analysis.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n========== REPEATED TRANSACTION ANALYSIS ==========")

print("Distinct transaction numbers:", len(summary))

print("\nSummary:")
print(summary.to_string(index=False))

print("\nAnalysis report saved successfully.")