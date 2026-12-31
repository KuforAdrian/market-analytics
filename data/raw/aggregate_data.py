from calendar import month
from pathlib import Path
import pandas as pd

print("Loading aggregate data...")

BASE_DIR =  Path(__file__).resolve().parent.parent.parent
# print(Path(__file__))
# print(Path(__file__).resolve())
# print(Path(__file__).resolve().parent)
print(BASE_DIR)

RAW_FOLDER =  BASE_DIR / "data" / "raw"
OUTPUT_FOLDER = BASE_DIR / "data" / "clean" / "master.csv"

print(RAW_FOLDER)
print(OUTPUT_FOLDER)


# Find all monthly CSV files
csv_files = sorted(RAW_FOLDER.glob("*.csv"))

expected_files = [
    "MSP_soybean_2025_12.csv"
] + [
    f"MSP_soybean_2026_{month:02d}.csv"
    for month in range(1, 12)
]



print(csv_files)

if not csv_files:
    raise FileNotFoundError(f"No CSV files found in {RAW_FOLDER}")

# Read and combine the files
dataframes = []

file_summary = []

for file in csv_files:
    print(f"Reading: {file.name}")

    #Read as strings to preserve IDs and original values
    df = pd.read_csv(file, dtype=str, keep_default_na=False)
    print(df)

    original_rows = len(df)
    print(f"Original rows: {original_rows}")

    #Record where each row came from
    source_file_row  = df.insert(0, "SOURCE_FILE", file.name)
    print(f"Source file row: {source_file_row}")

    #CSV row number: header is line 1
    source_row  = df.insert(1, "SOURCE_ROW",range(2, original_rows + 2))
    print(f"Source row: {source_row}")

    dataframes.append(df)

    file_summary.append({
        "file_name": file.name,
        "original_rows": original_rows,
        "columns": len(df.columns) - 2
    })

    print(f"Dataframes: {dataframes}")
    print(f"File summary: {file_summary}")

# Combine all twelve DataFrames into one
combined_df = pd.concat(
    dataframes,
    ignore_index=True,
    sort=False
)

# Save the master CSV
combined_df.to_csv(
    OUTPUT_FOLDER,
    index=False,
    encoding="utf-8-sig"
)

# Print reconciliation report
print("\n================ AGGREGATION REPORT ====================")

for item in file_summary:
    print(f"Item:  {item}")
    print(f"{item['file_name']}: {item['original_rows']} rows")

expected_total = sum(item["original_rows"] for item in file_summary)


print("----------------------------------------------------------------------------")
print(f"Files processed; {len(csv_files)}")
print(f"Expected total rows: {expected_total}")
print(f"Combined total rows: {len(combined_df)}")
print(f"Total columns: {len(combined_df.columns)}")


if expected_total == len(combined_df):
    print("RECONCILIATION: PASSED")
else:
    print("RECONCILIATION: FAILED")

print(f"\nMaster file saved at: {OUTPUT_FOLDER}")

