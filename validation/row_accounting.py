import pandas as pd
from pathlib import Path

#Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent
print(f"Base directory: {BASE_DIR}")

MASTER_FILE = BASE_DIR/"data/clean/master.csv"

print(f"Master file: {MASTER_FILE}")


OUTPUT_FOLDER = BASE_DIR / "validation" / "reports"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_FOLDER / "row_accounting.csv"

#Load the master dataset
df = pd.read_csv(
    MASTER_FILE,
    dtype=str,
    keep_default_na=False
)

#Create the row accounting register
accounting = df[
    ["SOURCE_FILE", "SOURCE_ROW", "TXN_NO"]
].copy()

#Inititally, every row requires review
accounting["ROW_STATUS"] = "PENDING_REVIEW"

#Fields for documenting decisions
accounting["CORRECTION_DETAILS"] = ""
accounting["SET_ASIDE_REASON"] = ""


# Save the register
accounting.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("ROW ACCOUNTING REGISTER CREATED")
print("Total records:", len(accounting))
print("Pending review:", len(accounting))
print("Output file:", OUTPUT_FILE)
print(f"Row accounting register: {accounting}")
