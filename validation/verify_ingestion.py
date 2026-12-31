from pathlib import Path
import pandas as pd

#Project paths
RAW_FOLDER = Path(__file__).resolve().parent.parent / "data" / "raw"
print(f"Raw folder: {RAW_FOLDER}")
MASTER_FILE = Path(__file__).resolve().parent.parent / "data" / "clean" / "master.csv"



EXPECTED_TOTAL_ROWS = 4267

# Expected reporting period:
# December 2025 - November 2026
expected_files = [
    "MSP_soybean_2025_12.csv"
]+ [
    f"MSP_soybean_2026_{month:02d}.csv"
    for month in range(1, 12)
]

print(f"Expected files: {expected_files}")

#1. Check expected files
missing_files = [
    name for name in expected_files
    if not (RAW_FOLDER / name).is_file()
]

print(f"Missing files: {missing_files}")

if missing_files:
    raise FileNotFoundError(
        f"Missing files: {missing_files}"
    )

print(f"Expected files found: {len(expected_files)}")



#2. Read every source file and count its rows
source_counts = {}
for filename in expected_files:
    filepath = RAW_FOLDER / filename

    try:
        df = pd.read_csv(
            filepath,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig",
            on_bad_lines="error"
        )
        source_counts[filename] = len(df)
        print(f"{filename}: {len(df)} rows")
    except Exception as e:
        raise RuntimeError(
            f"Error reading {filename}: {e}"
                           ) from e

    #3. Load master file
    master_df = pd.read_csv(
        MASTER_FILE,
        dtype=str,
        keep_default_na=False
    )

    print(f"\nMASTER FILE LOADED")

    #4. Calculate source and master totals
    source_total = sum(source_counts.values())
    master_total = len(master_df)

    
print("\n============== RECONCILIATION ==================")
print(f"Source files: {len(source_counts)}")
print(f"Source total rows: {source_total}")
print(f"Master total rows: {master_total}")
print(f"BRD expected rows: {EXPECTED_TOTAL_ROWS}")


print(master_df)
#5. Compare individual monthly row counts
master_counts = (
    master_df["SOURCE_FILE"]
    .value_counts()
    .to_dict()
)

monthly_results = []

for filename in expected_files:
    source_rows = source_counts[filename]
    master_rows = master_counts.get(filename, 0)

    status = (
        "PASSED"
        if source_rows == master_rows
        else "FAILED"
    )

    monthly_results.append({
        filename: filename,
        "SOURCE_ROWS": source_rows,
        "MASTER_ROWS": master_rows,
        "STATUS": status
    })

    print(
        f"{filename}: "
        f"Source={source_rows}, "
        f"Master={master_rows}, "
        f"Status={status}"
    )

# 6. Final checks
monthly_passed = all(
    item["STATUS"] == "PASSED"
    for item in monthly_results
)

total_passed = (
    source_total == master_total
    and source_total == EXPECTED_TOTAL_ROWS
)

print("\n================ FINAL RESULTS====================")

print("12 FILE CHECK:", "PASSED" if len(source_counts) == 12 else "FAILED")
print("MONTHLY RECONCILIATION:", "PASSED" if monthly_passed else "FAILED")
print("TOTAL RECONCILIATION:", "PASSED" if total_passed else "FAILED")

if not (monthly_passed and total_passed):
    raise SystemExit("INGESTION VERIFICATION FAILED")

print("\nINGESTION VERIFICATION SUCCESSFUL")
