
from pathlib import Path
import pandas as pd
import csv

# --------------------------------------------------
# 1. DEFINE PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"

REPORT_FOLDER = BASE_DIR / "validation" / "reports"

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. DEFINE EXPECTED COLUMNS
# --------------------------------------------------

EXPECTED_COLUMNS = [
    "SOURCE_FILE",
    "SOURCE_ROW",
    "TXN_NO",
    "TXN_DATE",
    "TYPE",
    "PARTY_CODE",
    "PARTY_NAME",
    "MOBILE",
    "VILLAGE",
    "VARIETY",
    "GRADE",
    "QTY",
    "UNIT",
    "RATE",
    "AMOUNT",
    "MARKET",
    "PAY_DATE",
    "REMARKS",
    "MOISTURE",
    "FOREIGN_MATTER"
]


# --------------------------------------------------
# 3. CHECK WHETHER MASTER FILE EXISTS
# --------------------------------------------------

print("Starting master data validation...")

if not MASTER_FILE.exists():
    raise FileNotFoundError(
        f"Master file not found: {MASTER_FILE}"
    )


# --------------------------------------------------
# 4. CHECK ORIGINAL CSV COLUMN HEADERS
# --------------------------------------------------

with open(
    MASTER_FILE,
    mode="r",
    encoding="utf-8-sig",
    newline=""
) as file:

    reader = csv.reader(file)

    actual_columns = next(reader)


# --------------------------------------------------
# 5. CHECK FOR DUPLICATED COLUMN NAMES
# --------------------------------------------------

duplicate_columns = [
    column
    for column in set(actual_columns)
    if actual_columns.count(column) > 1
]


# --------------------------------------------------
# 6. LOAD MASTER DATA
# --------------------------------------------------

df = pd.read_csv(MASTER_FILE)


# --------------------------------------------------
# 7. IDENTIFY MISSING AND UNEXPECTED COLUMNS
# --------------------------------------------------

missing_columns = [
    column
    for column in EXPECTED_COLUMNS
    if column not in actual_columns
]

unexpected_columns = [
    column
    for column in actual_columns
    if column not in EXPECTED_COLUMNS
]


# --------------------------------------------------
# 8. BUILD STRUCTURAL VALIDATION REPORT
# --------------------------------------------------

validation_results = []

validation_results.append({
    "CHECK": "MASTER_FILE_EXISTS",
    "STATUS": "PASS",
    "DETAILS": "Master file exists."
})

validation_results.append({
    "CHECK": "RECORDS_PRESENT",
    "STATUS": "PASS" if len(df) > 0 else "FAIL",
    "DETAILS": f"Records found: {len(df)}"
})

validation_results.append({
    "CHECK": "EXPECTED_COLUMNS",
    "STATUS": "PASS" if not missing_columns else "FAIL",
    "DETAILS": (
        "All expected columns are present."
        if not missing_columns
        else f"Missing columns: {missing_columns}"
    )
})

validation_results.append({
    "CHECK": "UNEXPECTED_COLUMNS",
    "STATUS": "PASS" if not unexpected_columns else "FAIL",
    "DETAILS": (
        "No unexpected columns."
        if not unexpected_columns
        else f"Unexpected columns: {unexpected_columns}"
    )
})

validation_results.append({
    "CHECK": "DUPLICATE_COLUMN_NAMES",
    "STATUS": "PASS" if not duplicate_columns else "FAIL",
    "DETAILS": (
        "No duplicate column names."
        if not duplicate_columns
        else f"Duplicate columns: {duplicate_columns}"
    )
})


# --------------------------------------------------
# 9. SAVE VALIDATION REPORT
# --------------------------------------------------

report = pd.DataFrame(validation_results)

report_file = (
    REPORT_FOLDER / "master_structural_validation.csv"
)

report.to_csv(
    report_file,
    index=False,
    encoding="utf-8-sig"
)


# --------------------------------------------------
# 10. DISPLAY RESULTS
# --------------------------------------------------

print("\n========== STRUCTURAL VALIDATION RESULTS ==========")

print(report.to_string(index=False))

print("\nReport saved to:")
print(report_file)


# --------------------------------------------------
# 11. STOP IF ANY CHECK FAILED
# --------------------------------------------------

failed_checks = report[
    report["STATUS"] == "FAIL"
]

if not failed_checks.empty:

    raise ValueError(
        "STRUCTURAL VALIDATION FAILED. "
        "Please investigate the failed checks."
    )

print("\nSTRUCTURAL VALIDATION PASSED")
