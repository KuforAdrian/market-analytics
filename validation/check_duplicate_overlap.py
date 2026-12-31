from pathlib import Path
import pandas as pd

# 1. Define project directories
BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_FOLDER = BASE_DIR / "validation" / "reports"

# 2. Load the two reports
exact_duplicates = pd.read_csv(
    REPORT_FOLDER / "exact_duplicate_candidates.csv" #108
)

repeated_transactions = pd.read_csv(
    REPORT_FOLDER / "repeated_transaction_numbers.csv" #143
)


# 3. Identify unique source rows
exact_rows = exact_duplicates[
    ["SOURCE_FILE", "SOURCE_ROW"]
].drop_duplicates()

print(f"Length of exact rows: {len(exact_rows)}")#108

repeated_rows = repeated_transactions[
    ["SOURCE_FILE", "SOURCE_ROW"]
].drop_duplicates()

print(f"Length of repeated rows: {len(repeated_rows)}")#143

# 4. Compare the two reports
comparison = exact_rows.merge(
    repeated_rows,
    on=["SOURCE_FILE", "SOURCE_ROW"],
    how="outer",
    indicator=True
)

# 5. Count the different categories
print("\n========== DUPLICATE OVERLAP ANALYSIS ==========")

print("Unique exact duplicate candidate rows:", len(exact_rows))
print("Unique repeated transaction rows:", len(repeated_rows))


print(
    "Rows appearing in both reports:",
    (comparison["_merge"] == "both").sum()
)


print(
    "Rows appearing only in exact duplicate report:",
    (comparison["_merge"] == "left_only").sum()
)


print(
    "Rows appearing only in repeated transaction report:",
    (comparison["_merge"] == "right_only").sum()
)

print("\nOVERLAP ANALYSIS COMPLETED")


# 6. Extract rows appearing only in repeated transaction report

repeated_only_keys = comparison.loc[
    comparison["_merge"] == "right_only",
    ["SOURCE_FILE", "SOURCE_ROW"]
]

# 7. Load the original master dataset
master = pd.read_csv(
    BASE_DIR / "data" / "clean" / "master.csv"
)

# 8. Select useful transaction columns
detail_columns = [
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

# Keep only columns that exist in the master dataset
available_columns = [
    col for col in detail_columns
    if col in master.columns
]

master_details = master[
    ["SOURCE_FILE", "SOURCE_ROW"] + available_columns
].copy()

print(f"Master details: {master_details}")
print(f"Master Details Length; {len(master_details)}")

# 9. Retrieve the 35 transaction records
repeated_only_details = repeated_only_keys.merge(
    master_details,
    on=["SOURCE_FILE", "SOURCE_ROW"],
    how="left",
    validate="one_to_one"
)

print(f"Master details2: {repeated_only_details}")
print(f"Master Details Length2; {len(repeated_only_details)}")

# 10. Add transaction number occurrence counts
repeated_only_details = repeated_only_details.merge(
    repeated_transactions[
        ["SOURCE_FILE", "SOURCE_ROW", "TXN_NO_COUNT"]
    ],
    on=["SOURCE_FILE", "SOURCE_ROW"],
    how="left",
    validate="one_to_one"
)


print(f"Master details3: {repeated_only_details}")
print(f"Master Details Length3; {len(repeated_only_details)}")


# 11. Save the detailed investigation report
repeated_only_details.to_csv(
    REPORT_FOLDER / "repeated_transactions_not_exact_duplicates.csv",
    index=False,
    encoding="utf-8-sig"
)

print(
    "\nRows with repeated transaction numbers but not exact duplicates:",
    len(repeated_only_details)
)

print("Detailed investigation report saved successfully.")