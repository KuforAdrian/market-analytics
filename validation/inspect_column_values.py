
from pathlib import Path
import pandas as pd

# 1. Define paths
BASE_DIR = Path(__file__).resolve().parent.parent
MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"
REPORT_FOLDER = BASE_DIR / "validation" / "reports"

# 2. Load master data
print("Loading master data...")
df = pd.read_csv(MASTER_FILE)

# 3. Columns we want to inspect
# Personal information columns are deliberately excluded.
columns_to_inspect = [
    "TYPE",
    "VARIETY",
    "GRADE",
    "UNIT",
    "MARKET",
    "REMARKS",
    "MOISTURE",
    "FOREIGN_MATTER"
]

# 4. Collect frequency information
results = []

for column in columns_to_inspect:

    value_counts = (
        df[column]
        .fillna("[MISSING]")
        .astype(str)
        .str.strip()
        .replace("", "[BLANK]")
        .value_counts(dropna=False)
    )

    for value, count in value_counts.items():

        results.append({
            "COLUMN_NAME": column,
            "VALUE": value,
            "RECORD_COUNT": count
        })

# 5. Create report
value_report = pd.DataFrame(results)

# 6. Save report
REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

output_file = REPORT_FOLDER / "master_column_value_inspection.csv"

value_report.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

# 7. Display results
print("\n========== COLUMN VALUE INSPECTION ==========")
print(value_report.to_string(index=False))

print("\nReport saved to:")
print(output_file)

print("\nCOLUMN VALUE INSPECTION COMPLETED")
