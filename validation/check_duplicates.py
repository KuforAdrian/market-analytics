import pandas as pd
from pathlib import Path

# 1. Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent

MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"

REPORT_FOLDER = BASE_DIR / "validation" / "reports"
REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

# 2. Load master dataset
df = pd.read_csv(
    MASTER_FILE,
    dtype=str,
    keep_default_na=False
)

print("MASTER DATASET LOADED")
print("Total records:", len(df))

# 3. Identify original transaction columns
# Exclude the two traceability columns.
transaction_columns = [
    col for col in df.columns
    if col not in ["SOURCE_FILE", "SOURCE_ROW"]
]

print(f"Transaction Columns: {transaction_columns}")

trace_columns = ["SOURCE_FILE", "SOURCE_ROW", "TXN_NO"]

print(f"Trace Columns: {trace_columns}")



# 4. Check for exact duplicate records
duplicate_mask = df.duplicated(
    subset=transaction_columns,
    keep=False
)


print(f"Duplicate Mask: {duplicate_mask}")


# Extract all duplicate candidate rows
duplicate_data = df.loc[
    duplicate_mask, transaction_columns
].copy()

print(f"Duplicate data: {duplicate_data}")
print(f"Length of duplicated data: {len(duplicate_data)}")#108

duplicate_rows = df.loc[
    duplicate_mask,
    ["SOURCE_FILE", "SOURCE_ROW", "TXN_NO"]
].copy()

print(f"Duplicate rows: {duplicate_rows}")
print(f"Length of Duplicate Rows: {len(duplicate_rows)}")

if not duplicate_rows.empty:
    # Group identical transactions
    grouped = duplicate_data.groupby(
        transaction_columns,
        dropna=False,
        sort=False
    )


    print(f"Grouped Data: {grouped}")

    # Give each duplicate group a unique ID
    group_ids = grouped.ngroup().to_numpy() + 1

    print(f"Grouped IDs: {group_ids}")

    duplicate_rows["DUPLICATE_GROUP_ID"] = group_ids

    # Count the number of records in each group
    group_counts = pd.Series(group_ids).value_counts()
    print(f"Group Counts: {group_counts}")

    print(f"Number of groups: {len(group_counts)}")

    duplicate_rows["DUPLICATE_COUNT"] = (
        duplicate_rows["DUPLICATE_GROUP_ID"]
        .map(group_counts)
    )

    # Save duplicate candidates
    duplicate_rows.to_csv(
        REPORT_FOLDER / "exact_duplicate_candidates.csv",
        index=False,
        encoding="utf-8-sig"
    )

else:
    print("No exact duplicate candidates found.")


# 5. Check for repeated transaction numbers
valid_txn = df[df["TXN_NO"].str.strip() != ""]

repeated_txn_mask = valid_txn["TXN_NO"].duplicated(keep=False)

repeated_txn_rows = valid_txn.loc[
    repeated_txn_mask, trace_columns
].copy()

print(f"Repeated Transaction Rows: {repeated_txn_rows}")
print(f"Length of repeated transaction rows: {len(repeated_txn_rows)}")

if not repeated_txn_rows.empty:
    repeated_txn_rows["TXN_NO_COUNT"] = (
        repeated_txn_rows.groupby("TXN_NO")["TXN_NO"]
        .transform("size")
    )

    repeated_txn_rows.to_csv(
        REPORT_FOLDER / "repeated_transaction_numbers.csv",
        index=False,
        encoding="utf-8-sig"
    )


# 6. Display results
print("\n========== DUPLICATE CHECK RESULTS ==========")

print("Exact duplicate candidate rows:", len(duplicate_rows))

print(
    "Exact duplicate groups:",
    duplicate_rows["DUPLICATE_GROUP_ID"].nunique()
    if not duplicate_rows.empty else 0
)

print("Rows with repeated transaction numbers:", len(repeated_txn_rows))

print(
    "Distinct repeated transaction numbers:",
    repeated_txn_rows["TXN_NO"].nunique()
    if not repeated_txn_rows.empty else 0
)


print("\nReports saved in:", REPORT_FOLDER)
print("DUPLICATE CHECK COMPLETED")