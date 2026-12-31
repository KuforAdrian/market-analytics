
from pathlib import Path
import pandas as pd

# =====================================================
# 1. DEFINE PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MASTER_FILE = BASE_DIR / "data" / "clean" / "master.csv"

REPORT_FOLDER = BASE_DIR / "validation" / "reports"

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)


# =====================================================
# 2. LOAD MASTER DATA
# =====================================================

print("Loading master data...")

df = pd.read_csv(MASTER_FILE)

print("Master data loaded successfully.")
print("Total records:", len(df))


# =====================================================
# 3. DEFINE EXPECTED SOURCE FILES
# =====================================================

EXPECTED_FILES = [
    "MSP_soybean_2025_12.csv",
    "MSP_soybean_2026_01.csv",
    "MSP_soybean_2026_02.csv",
    "MSP_soybean_2026_03.csv",
    "MSP_soybean_2026_04.csv",
    "MSP_soybean_2026_05.csv",
    "MSP_soybean_2026_06.csv",
    "MSP_soybean_2026_07.csv",
    "MSP_soybean_2026_08.csv",
    "MSP_soybean_2026_09.csv",
    "MSP_soybean_2026_10.csv",
    "MSP_soybean_2026_11.csv"
]


# =====================================================
# 4. DEFINE PROVISIONAL TRANSACTION CLASSIFICATION
# =====================================================

PURCHASE_TYPES = [
    "kharidi",
    "pur",
    "purchase"
]

CONTEXTUAL_SALE_TYPES = [
    "oil sale",
    "meal sale"
]

UNRESOLVED_TYPES = [
    "sale"
]

type_values = (
    df["TYPE"]
    .fillna("")
    .astype("string")
    .str.strip()
    .str.lower()
)

purchase_mask = type_values.isin(PURCHASE_TYPES)

contextual_sale_mask = type_values.isin(CONTEXTUAL_SALE_TYPES)

unresolved_type_mask = type_values.isin(UNRESOLVED_TYPES)

unknown_type_mask = ~(
    purchase_mask |
    contextual_sale_mask |
    unresolved_type_mask
)


# =====================================================
# 5. CREATE A VALIDATION RESULT FUNCTION
# =====================================================

validation_results = []


def add_result(check_name, column, status, count, details):

    validation_results.append({
        "CHECK_NAME": check_name,
        "COLUMN_NAME": column,
        "STATUS": status,
        "RECORD_COUNT": int(count),
        "DETAILS": details
    })


# =====================================================
# 6. SOURCE FILE VALIDATION
# =====================================================

source_values = set(
    df["SOURCE_FILE"]
    .dropna()
    .astype(str)
    .str.strip()
)

missing_source_files = set(EXPECTED_FILES) - source_values

unexpected_source_files = source_values - set(EXPECTED_FILES)

missing_source_rows = df["SOURCE_FILE"].isna().sum()

source_file_errors = (
    len(missing_source_files)
    + len(unexpected_source_files)
    + missing_source_rows
)

add_result(
    "SOURCE_FILE_VALIDITY",
    "SOURCE_FILE",
    "PASS" if source_file_errors == 0 else "FAIL",
    source_file_errors,
    "All expected source files are represented."
    if source_file_errors == 0
    else "Missing, unexpected or blank source-file references found."
)


# =====================================================
# 7. SOURCE ROW VALIDATION
# =====================================================

source_row_numeric = pd.to_numeric(
    df["SOURCE_ROW"],
    errors="coerce"
)

invalid_source_rows = (
    source_row_numeric.isna() |
    source_row_numeric.le(0) |
    source_row_numeric.mod(1).ne(0)
)

duplicate_source_rows = df.duplicated(
    subset=["SOURCE_FILE", "SOURCE_ROW"],
    keep=False
)

source_row_errors = (
    invalid_source_rows |
    duplicate_source_rows
).sum()

add_result(
    "SOURCE_ROW_VALIDITY",
    "SOURCE_ROW",
    "PASS" if source_row_errors == 0 else "FAIL",
    source_row_errors,
    "Source-row references are valid and unique within each file."
    if source_row_errors == 0
    else "Invalid or repeated source-row references found."
)


# =====================================================
# 8. TRANSACTION NUMBER VALIDATION
# =====================================================

missing_txn_no = (
    df["TXN_NO"]
    .isna() |
    df["TXN_NO"].astype("string").str.strip().eq("")
)

add_result(
    "TRANSACTION_NUMBER_COMPLETENESS",
    "TXN_NO",
    "PASS" if missing_txn_no.sum() == 0 else "FAIL",
    missing_txn_no.sum(),
    "All records have transaction numbers."
    if missing_txn_no.sum() == 0
    else "Some records have missing transaction numbers."
)


# =====================================================
# 9. TRANSACTION TYPE VALIDATION
# =====================================================

missing_types = type_values.eq("")

add_result(
    "TRANSACTION_TYPE_COMPLETENESS",
    "TYPE",
    "PASS" if missing_types.sum() == 0 else "FAIL",
    missing_types.sum(),
    "All transaction types are populated."
    if missing_types.sum() == 0
    else "Some transaction types are missing."
)

add_result(
    "TRANSACTION_TYPE_CLASSIFICATION",
    "TYPE",
    "REVIEW" if (
        unresolved_type_mask.sum() + unknown_type_mask.sum()
    ) > 0 else "PASS",
    unresolved_type_mask.sum() + unknown_type_mask.sum(),
    (
        f"{unresolved_type_mask.sum()} records have the generic "
        "transaction type 'Sale'. The client cannot confirm "
        "their purpose. Do not assume they are soybean sales "
        "or internal transfers. Preserve the original TYPE "
        "values, retain the records, and leave them unclassified "
        "until further clarification is received. "
        f"Other unmapped transaction types: {unknown_type_mask.sum()}."
    )
    if (
        unresolved_type_mask.sum() + unknown_type_mask.sum()
    ) > 0
    else "All transaction types have a provisional classification."
)



# =====================================================
# 10. DATE VALIDATION
# =====================================================

txn_dates = pd.to_datetime(
    df["TXN_DATE"],
    errors="coerce",
    dayfirst=True,
    format="mixed"
)

invalid_txn_dates = txn_dates.isna()

add_result(
    "TRANSACTION_DATE_VALIDITY",
    "TXN_DATE",
    "PASS" if invalid_txn_dates.sum() == 0 else "FAIL",
    invalid_txn_dates.sum(),
    "All transaction dates are parseable."
    if invalid_txn_dates.sum() == 0
    else "Missing or invalid transaction dates found."
)



# =====================================================
# 11. PARTY CODE VALIDATION
# =====================================================

missing_party_codes = (
    df["PARTY_CODE"].isna() |
    df["PARTY_CODE"].astype("string").str.strip().eq("")
)

missing_purchase_party_codes = (
    missing_party_codes & purchase_mask
)

missing_party_count = missing_purchase_party_codes.sum()

add_result(
    "PURCHASE_PARTY_CODE_COMPLETENESS",
    "PARTY_CODE",
    "REVIEW" if missing_party_count > 0 else "PASS",
    missing_party_count,
    (
        "149 purchase records have missing party codes. "
        "Client confirmed that no farmer master list was "
        "provided and its existence cannot be assumed. "
        "Retain these records with their original PARTY_CODE "
        "status. Do not generate or infer replacement codes."
    )
    if missing_party_count > 0
    else "All purchase records have party codes."
)

# =====================================================
# 12. VARIETY AND GRADE COMPLETENESS
# =====================================================

for column in ["VARIETY", "GRADE"]:

    missing_values = (
        df[column].isna() |
        df[column].astype("string").str.strip().eq("")
    )

    missing_purchase_values = missing_values & purchase_mask

    add_result(
        f"{column}_COMPLETENESS",
        column,
        "REVIEW" if missing_purchase_values.sum() > 0 else "PASS",
        missing_purchase_values.sum(),
        f"Purchase records with missing {column} values."
    )


# =====================================================
# 13. QUANTITY VALIDATION
# =====================================================

quantity_values = pd.to_numeric(
    df["QTY"],
    errors="coerce"
)

invalid_quantities = (
    quantity_values.isna() |
    quantity_values.le(0)
) & purchase_mask

add_result(
    "PURCHASE_QUANTITY_VALIDITY",
    "QTY",
    "PASS" if invalid_quantities.sum() == 0 else "FAIL",
    invalid_quantities.sum(),
    "Purchase quantities must be numeric and greater than zero."
)


# =====================================================
# 14. UNIT VALIDATION
# =====================================================

approved_units = ["qtl", "bag", "kg"]

unit_values = (
    df["UNIT"]
    .fillna("")
    .astype("string")
    .str.strip()
    .str.lower()
)

invalid_units = (
    ~unit_values.isin(approved_units)
) & purchase_mask

add_result(
    "PURCHASE_UNIT_VALIDITY",
    "UNIT",
    "PASS" if invalid_units.sum() == 0 else "FAIL",
    invalid_units.sum(),
    "Purchase units must be Qtl, Bag or Kg."
)


# =====================================================
# 15. RATE VALIDATION
# =====================================================

rate_values = pd.to_numeric(
    df["RATE"],
    errors="coerce"
)

invalid_rates = (
    rate_values.isna() |
    rate_values.le(0)
) & purchase_mask

add_result(
    "PURCHASE_RATE_VALIDITY",
    "RATE",
    "PASS" if invalid_rates.sum() == 0 else "FAIL",
    invalid_rates.sum(),
    "Purchase rates must be numeric and greater than zero."
)


# =====================================================
# 16. AMOUNT VALIDATION
# =====================================================

amount_values = pd.to_numeric(
    df["AMOUNT"],
    errors="coerce"
)

invalid_amounts = (
    amount_values.isna() |
    amount_values.le(0)
) & purchase_mask

add_result(
    "PURCHASE_AMOUNT_VALIDITY",
    "AMOUNT",
    "PASS" if invalid_amounts.sum() == 0 else "FAIL",
    invalid_amounts.sum(),
    "Purchase amounts must be numeric and greater than zero."
)


# =====================================================
# 17. MARKET VALIDATION
# =====================================================

market_values = (
    df["MARKET"]
    .fillna("")
    .astype("string")
    .str.strip()
    .str.lower()
)

missing_markets = market_values.eq("") & purchase_mask

ambiguous_markets = market_values.isin([
    "direct",
    "indore",
    "export",
    "own plant"
]) & purchase_mask

add_result(
    "PURCHASE_MARKET_COMPLETENESS",
    "MARKET",
    "REVIEW" if missing_markets.sum() > 0 else "PASS",
    missing_markets.sum(),
    "Purchase records with missing market values require review."
)

add_result(
    "PURCHASE_MARKET_CLASSIFICATION",
    "MARKET",
    "REVIEW" if ambiguous_markets.sum() > 0 else "PASS",
    ambiguous_markets.sum(),
    "Direct, Indore, Export and Own plant require approved classification."
)


# =====================================================
# 18. PAYMENT DATE VALIDATION
# =====================================================

payment_dates = pd.to_datetime(
    df["PAY_DATE"],
    errors="coerce",
    dayfirst=True, 
    format = "mixed"
)

missing_payment_dates = (
    payment_dates.isna() & purchase_mask
)

payment_before_purchase = (
    payment_dates.notna() &
    txn_dates.notna() &
    payment_dates.lt(txn_dates) &
    purchase_mask
)

add_result(
    "PURCHASE_PAYMENT_DATE_COMPLETENESS",
    "PAY_DATE",
    "REVIEW" if missing_payment_dates.sum() > 0 else "PASS",
    missing_payment_dates.sum(),
    "Purchase records with missing or unparseable payment dates."
)

add_result(
    "PAYMENT_DATE_ORDER",
    "PAY_DATE",
    "REVIEW" if payment_before_purchase.sum() > 0 else "PASS",
    payment_before_purchase.sum(),
    "Payment dates earlier than purchase dates require investigation."
)


# =====================================================
# 19. MOISTURE VALIDATION
# =====================================================

moisture_original = (
    df["MOISTURE"]
    .astype("string")
    .str.strip()
)

moisture_numeric = pd.to_numeric(
    moisture_original.str.replace("%", "", regex=False),
    errors="coerce"
)

wet_mask = (
    moisture_original
    .str.lower()
    .eq("wet")
    .fillna(False)
)

missing_moisture = (
    moisture_original.isna() |
    moisture_original.eq("")
) & purchase_mask

invalid_moisture = (
    moisture_numeric.isna() &
    ~wet_mask &
    ~missing_moisture
) & purchase_mask

above_moisture_basis = (
    moisture_numeric.gt(14) & purchase_mask
)

add_result(
    "PURCHASE_MOISTURE_COMPLETENESS",
    "MOISTURE",
    "REVIEW" if missing_moisture.sum() > 0 else "PASS",
    missing_moisture.sum(),
    "Purchase records with missing moisture values."
)

add_result(
    "PURCHASE_MOISTURE_TEXT_VALUES",
    "MOISTURE",
    "REVIEW" if (
        invalid_moisture.sum() + wet_mask.sum()
    ) > 0 else "PASS",
    invalid_moisture.sum() + wet_mask.sum(),
    "Non-numeric values require review; wet is assigned 14% under the client-approved assumption."
)

add_result(
    "PURCHASE_MOISTURE_ABOVE_14",
    "MOISTURE",
    "REVIEW" if above_moisture_basis.sum() > 0 else "PASS",
    above_moisture_basis.sum(),
    "Purchase records above the approved 14% moisture basis must be flagged."
)


# =====================================================
# 20. FOREIGN MATTER VALIDATION
# =====================================================

foreign_original = (
    df["FOREIGN_MATTER"]
    .astype("string")
    .str.strip()
)

foreign_numeric = pd.to_numeric(
    foreign_original.str.replace("%", "", regex=False),
    errors="coerce"
)

missing_foreign = (
    foreign_original.isna() |
    foreign_original.eq("")
) & purchase_mask

invalid_foreign = (
    foreign_numeric.isna() 
    & ~missing_foreign
    & purchase_mask
)

add_result(
    "PURCHASE_FOREIGN_MATTER_COMPLETENESS",
    "FOREIGN_MATTER",
    "REVIEW" if missing_foreign.sum() > 0 else "PASS",
    missing_foreign.sum(),
    "Purchase records with missing foreign-matter values."
)

add_result(
    "PURCHASE_FOREIGN_MATTER_TEXT_VALUES",
    "FOREIGN_MATTER",
    "REVIEW" if invalid_foreign.sum() > 0 else "PASS",
    invalid_foreign.sum(),
    "Non-numeric foreign-matter values require investigation."
)


# =====================================================
# 21. REMARKS COMPLETENESS
# =====================================================

missing_remarks = (
    df["REMARKS"].isna() |
    df["REMARKS"].astype("string").str.strip().eq("")
)

add_result(
    "REMARKS_COMPLETENESS",
    "REMARKS",
    "PASS",
    missing_remarks.sum(),
    "Remarks are optional; missing values are recorded for information."
)


# =====================================================
# 22. CREATE AND SAVE VALIDATION REPORT
# =====================================================

validation_report = pd.DataFrame(validation_results)

output_file = (
    REPORT_FOLDER /
    "master_column_value_validation.csv"
)

validation_report.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)


# =====================================================
# 23. DISPLAY SUMMARY
# =====================================================

print("\n========== COLUMN VALUE VALIDATION ==========")

print(
    validation_report[
        ["CHECK_NAME", "COLUMN_NAME", "STATUS",
         "RECORD_COUNT", "DETAILS"]
    ].to_string(index=False)
)

print("\n========== VALIDATION SUMMARY ==========")

print(
    validation_report["STATUS"]
    .value_counts()
    .to_string()
)

print("\nTotal checks:", len(validation_report))

print("\nReport saved to:")
print(output_file)

if (validation_report["STATUS"] == "FAIL").any():

    print("\nCOLUMN VALUE VALIDATION FAILED")

    raise ValueError(
        "Mandatory column validation checks failed. "
        "Review the validation report."
    )

print("\nCOLUMN VALUE VALIDATION COMPLETED")
