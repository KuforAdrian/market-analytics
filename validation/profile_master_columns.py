
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. DEFINE PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"

REPORT_FOLDER = BASE_DIR / "validation" / "reports"


# --------------------------------------------------
# 2. LOAD MASTER DATA
# --------------------------------------------------

print("Loading master data...")

df = pd.read_csv(MASTER_FILE)

print("Master data loaded successfully.")
print("Total records:", len(df))
print("Total columns:", len(df.columns))


# --------------------------------------------------
# 3. PROFILE EACH COLUMN
# --------------------------------------------------

column_profiles = []

for column in df.columns:

    # Select the current column
    series = df[column]

    # Count actual missing values (NaN)
    null_count = series.isna().sum()

    # Count blank strings and strings containing only spaces
    blank_count = (
        series.astype("string")
        .str.strip()
        .eq("")
        .fillna(False)
        .sum()
    )

    # Count records containing actual values
    non_missing_count = (
        len(series) - null_count - blank_count
    )

    # Count distinct non-missing values
    non_blank_values = series[
        series.notna() &
        series.astype("string").str.strip().ne("").fillna(False)
    ]

    unique_count = non_blank_values.nunique()

    # Store the results
    column_profiles.append({
        "COLUMN_NAME": column,
        "DATA_TYPE": str(series.dtype),
        "TOTAL_RECORDS": len(series),
        "NULL_COUNT": null_count,
        "BLANK_COUNT": blank_count,
        "NON_MISSING_COUNT": non_missing_count,
        "UNIQUE_VALUES": unique_count
    })


# --------------------------------------------------
# 4. CONVERT RESULTS INTO A DATAFRAME
# --------------------------------------------------

profile_report = pd.DataFrame(column_profiles)


# --------------------------------------------------
# 5. SAVE THE PROFILE REPORT
# --------------------------------------------------

output_file = (
    REPORT_FOLDER / "master_column_profile.csv"
)

profile_report.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)


# --------------------------------------------------
# 6. DISPLAY RESULTS
# --------------------------------------------------

print("\n========== MASTER COLUMN PROFILE ==========")

print(
    profile_report.to_string(index=False)
)

print("\nTotal columns profiled:", len(profile_report))

print("\nProfile report saved to:")
print(output_file)

print("\nCOLUMN PROFILING COMPLETED")
