
from pathlib import Path
import pandas as pd

# 1. Define paths
BASE_DIR = Path(__file__).resolve().parent.parent

MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"
REPORT_FOLDER = BASE_DIR / "validation" / "reports"

# 2. Load master data
print("Loading master data...")

df = pd.read_csv(MASTER_FILE)

# 3. Identify purchase records
purchase_types = ["Kharidi", "PUR", "Purchase"]

purchase_mask = df["TYPE"].isin(purchase_types)

# 4. Identify missing party codes
party_code = df["PARTY_CODE"].astype("string").str.strip()

missing_code_mask = (
    party_code.isna() |
    party_code.eq("")
)

missing_codes = df[
    purchase_mask & missing_code_mask
].copy()

# 5. Check availability of identity fields
identity_columns = [
    "PARTY_NAME",
    "MOBILE",
    "VILLAGE"
]

print("\n========== FARMER INFORMATION AVAILABILITY ==========")

for column in identity_columns:

    values = missing_codes[column].astype("string").str.strip()

    missing = values.isna() | values.eq("")
    available = ~missing

    print(f"\n{column}")
    print("Available records:", int(available.sum()))
    print("Missing or blank records:", int(missing.sum()))

# 6. Check records with all three fields missing
identity_values = missing_codes[identity_columns].astype("string")

all_missing = identity_values.apply(
    lambda col: col.isna() | col.str.strip().eq("")
).all(axis=1)

print("\nRecords with all three identity fields missing:", int(all_missing.sum()))

print(
    "Records with at least one identity field available:",
    int((~all_missing).sum())
)

# 7. Save privacy-safe summary
summary = []

for column in identity_columns:

    values = missing_codes[column].astype("string").str.strip()

    missing = values.isna() | values.eq("")

    summary.append({
        "FIELD": column,
        "AVAILABLE_RECORDS": int((~missing).sum()),
        "MISSING_RECORDS": int(missing.sum())
    })

summary.append({
    "FIELD": "ALL_THREE_FIELDS_MISSING",
    "AVAILABLE_RECORDS": int(all_missing.sum()),
    "MISSING_RECORDS": int((~all_missing).sum())
})

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

output_file = REPORT_FOLDER / "missing_party_code_details_summary.csv"

pd.DataFrame(summary).to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\nReport saved to:")
print(output_file)

print("\nFARMER INFORMATION AVAILABILITY ANALYSIS COMPLETED")
