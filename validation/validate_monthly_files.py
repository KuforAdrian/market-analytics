
from pathlib import Path
import re
import sys

import pandas as pd



RECOGNIZED_MARKETS = {
    "plant gate",
    "indore mandi",
    "dewas mandi"
}

MARKET_ALIASES = {
    "indore": "indore mandi"
}


# =====================================================
# 1. PROJECT PATHS AND EXPECTED FILES
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FOLDER = BASE_DIR / "data" / "raw"
VALIDATION_FOLDER = BASE_DIR / "validation"
REPORT_FOLDER = VALIDATION_FOLDER / "reports"

RULES_FILE = VALIDATION_FOLDER / "validation_rules.csv"

MONTHLY_REPORT = REPORT_FOLDER / "monthly_validation_results.csv"
DUPLICATE_REPORT = REPORT_FOLDER / "duplicate_and_test_rows.csv"
ISSUE_REPORT = REPORT_FOLDER / "validation_issue_details.csv"
ACCOUNTING_REPORT = REPORT_FOLDER / "row_accounting.csv"


# =====================================================
# 2. EXPECTED SOURCE COLUMNS
# =====================================================

EXPECTED_COLUMNS = [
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

EXPECTED_RULE_COLUMNS = EXPECTED_COLUMNS + [
    "SOURCE_FILE",
    "SOURCE_ROW"
]

EXPECTED_MONTHLY_FILES = 12

VALID_UNITS = {"QTL", "BAG", "KG"}

PURCHASE_TYPES = {
    "PUR",
    "PURCHASE",
    "KHARIDI"
}

RECOGNIZED_MARKETS = {
    "plant gate",
    "indore mandi",
    "dewas mandi"
}

# Approved alias:
# "Indore" is treated as "Indore mandi".
MARKET_ALIASES = {
    "indore": "indore mandi"
}

# These values are not automatically mapped.
# They remain flagged for business confirmation.


# =====================================================
# 3. DATE PARSING
# =====================================================

def parse_mixed_date(value):

    if pd.isna(value) or str(value).strip() == "":
        return pd.NaT

    value = str(value).strip()

    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):

        return pd.to_datetime(
            value,
            format="%Y-%m-%d",
            errors="coerce"
        )

    return pd.to_datetime(
        value,
        dayfirst=True,
        errors="coerce"
    )


# =====================================================
# 4. VALIDATION RULES CHECK
# =====================================================

def load_validation_rules():

    print("Loading validation rules...")

    if not RULES_FILE.exists():
        print(f"ERROR: Validation rules file not found: {RULES_FILE}")
        sys.exit(1)

    rules = pd.read_csv(RULES_FILE, dtype=str)

    if "COLUMN_NAME" not in rules.columns:
        print("ERROR: validation_rules.csv must contain COLUMN_NAME.")
        sys.exit(1)

    rules["COLUMN_NAME"] = (
        rules["COLUMN_NAME"]
        .astype(str)
        .str.strip()
    )

    missing_rules = [
        column
        for column in EXPECTED_RULE_COLUMNS
        if column not in rules["COLUMN_NAME"].values
    ]

    if missing_rules:
        print("ERROR: Validation rules are missing for:")
        for column in missing_rules:
            print(f" - {column}")

        sys.exit(1)

    print(f"{len(rules)} validation rules loaded successfully.")

    return rules


# =====================================================
# 5. COLUMN VALIDATION
# =====================================================

def validate_column(df, column):

    values = df[column]

    text_values = values.fillna("").astype(str).str.strip()

    populated = text_values.ne("")

    invalid = pd.Series(False, index=df.index)
    review = pd.Series(False, index=df.index)

    failure_reason = pd.Series("", index=df.index, dtype="object")
    review_reason = pd.Series("", index=df.index, dtype="object")

    # -------------------------------------------------
    # TXN_NO
    # -------------------------------------------------

    if column == "TXN_NO":

        invalid = ~populated

        failure_reason.loc[invalid] = (
            "Transaction number is missing."
        )

    # -------------------------------------------------
    # TXN_DATE
    # -------------------------------------------------

    elif column == "TXN_DATE":

        parsed_dates = values.apply(parse_mixed_date)

        invalid = (
            parsed_dates.isna()
            | (parsed_dates < pd.Timestamp("2025-12-01"))
            | (parsed_dates > pd.Timestamp("2026-11-30"))
        )

        failure_reason.loc[invalid] = (
            "Transaction date is invalid or outside the required date range."
        )

    # -------------------------------------------------
    # TYPE
    # -------------------------------------------------

    elif column == "TYPE":

        invalid = ~populated

        failure_reason.loc[invalid] = (
            "Transaction type is missing."
        )

    # -------------------------------------------------
    # VARIETY
    # -------------------------------------------------

    elif column == "VARIETY":

        invalid = ~populated

        failure_reason.loc[invalid] = (
            "Variety is missing."
        )

    # -------------------------------------------------
    # PARTY_CODE
    # -------------------------------------------------

    elif column == "PARTY_CODE":

        transaction_types = (
            df["TYPE"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.upper()
        )

        purchase_mask = transaction_types.isin(PURCHASE_TYPES)

        review = purchase_mask & ~populated

        review_reason.loc[review] = (
            "Purchase record has a missing party code. "
            "Farmer mapping requires confirmation."
        )

    # -------------------------------------------------
    # OPTIONAL TEXT COLUMNS
    # -------------------------------------------------

    elif column in [
        "PARTY_NAME",
        "VILLAGE",
        "GRADE",
        "REMARKS",
        "MOBILE"
    ]:

        pass

    # -------------------------------------------------
    # QTY
    # -------------------------------------------------

    elif column == "QTY":

        transaction_types = (
            df["TYPE"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.upper()
        )

        purchase_mask = transaction_types.isin(PURCHASE_TYPES)

        numeric_values = pd.to_numeric(
            values,
            errors="coerce"
        )

        invalid = purchase_mask & (
            ~populated
            | numeric_values.isna()
            | (numeric_values <= 0)
        )

        failure_reason.loc[invalid] = (
            "Purchase quantity must be numeric and greater than zero."
        )

    # -------------------------------------------------
    # UNIT
    # -------------------------------------------------

    elif column == "UNIT":

        normalized_units = text_values.str.upper()

        invalid = (
            ~populated
            | ~normalized_units.isin(VALID_UNITS)
        )

        failure_reason.loc[invalid] = (
            "Unit must be Qtl, Bag, or Kg."
        )

    # -------------------------------------------------
    # RATE
    # -------------------------------------------------

    elif column == "RATE":

        transaction_types = (
            df["TYPE"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.upper()
        )

        purchase_mask = transaction_types.isin(PURCHASE_TYPES)

        numeric_values = pd.to_numeric(
            values,
            errors="coerce"
        )

        invalid = purchase_mask & (
            ~populated
            | numeric_values.isna()
            | (numeric_values <= 0)
        )

        failure_reason.loc[invalid] = (
            "Purchase rate must be numeric and greater than zero."
        )

    # -------------------------------------------------
    # AMOUNT
    # -------------------------------------------------

    elif column == "AMOUNT":

        transaction_types = (
            df["TYPE"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.upper()
        )

        purchase_mask = transaction_types.isin(PURCHASE_TYPES)

        numeric_values = pd.to_numeric(
            values,
            errors="coerce"
        )

        invalid = purchase_mask & (
            ~populated
            | numeric_values.isna()
            | (numeric_values < 0)
        )

        failure_reason.loc[invalid] = (
            "Purchase amount must be numeric and greater than or equal to zero."
        )

    # -------------------------------------------------
    # MARKET
    # -------------------------------------------------

    elif column == "MARKET":

         market_values = text_values.str.lower()

         valid_market_values = (
            market_values.isin(RECOGNIZED_MARKETS)
            | market_values.isin(MARKET_ALIASES.keys())
         )

         review = populated & ~valid_market_values

         review_reason.loc[review] = (
            "Market value requires mapping or confirmation."
         )

    # -------------------------------------------------
    # PAY_DATE
    # -------------------------------------------------

    elif column == "PAY_DATE":

        parsed_dates = values.apply(parse_mixed_date)

        invalid = populated & parsed_dates.isna()

        failure_reason.loc[invalid] = (
            "Payment date is invalid."
        )

    # -------------------------------------------------
    # MOISTURE
    # -------------------------------------------------

    elif column == "MOISTURE":

        normalized_values = text_values.str.lower()

        numeric_values = pd.to_numeric(
            normalized_values.str.replace("%", "", regex=False),
            errors="coerce"
        )

        recognized_text = normalized_values.eq("wet")

        invalid = (
            populated
            & numeric_values.isna()
            & ~recognized_text
        )

        failure_reason.loc[invalid] = (
            "Moisture value is not numeric or a recognized text value."
        )

    # -------------------------------------------------
    # FOREIGN_MATTER
    # -------------------------------------------------

    elif column == "FOREIGN_MATTER":

        normalized_values = text_values.str.lower()

        numeric_values = pd.to_numeric(
            normalized_values,
            errors="coerce"
        )

        # Recognized but ambiguous values require review.
        review = populated & (
            normalized_values.eq("high")
            | normalized_values.str.endswith("%")
        )

        # Other nonnumeric values are validation failures.
        invalid = (
            populated
            & numeric_values.isna()
            & ~review
        )

        review_reason.loc[review] = (
            "Foreign matter value requires business interpretation."
        )

        failure_reason.loc[invalid] = (
            "Foreign matter value is not numeric or a recognized review value."
        )

    # -------------------------------------------------
    # BUILD ISSUE DETAILS
    # -------------------------------------------------

    issue_details = []

    for index in df.index[invalid]:

        issue_details.append({
            "SOURCE_FILE": df.at[index, "SOURCE_FILE"],
            "SOURCE_ROW": df.at[index, "SOURCE_ROW"],
            "COLUMN_NAME": column,
            "STATUS": "FAIL",
            "REASON": failure_reason.at[index]
        })

    for index in df.index[review]:

        issue_details.append({
            "SOURCE_FILE": df.at[index, "SOURCE_FILE"],
            "SOURCE_ROW": df.at[index, "SOURCE_ROW"],
            "COLUMN_NAME": column,
            "STATUS": "REVIEW",
            "REASON": review_reason.at[index]
        })

    fail_count = int(invalid.sum())
    review_count = int(review.sum())

    if fail_count > 0:
        status = "FAIL"

    elif review_count > 0:
        status = "REVIEW"

    else:
        status = "PASS"

    return {
        "COLUMN_NAME": column,
        "STATUS": status,
        "FAILURES": fail_count,
        "REVIEWS": review_count,
        "ISSUES": issue_details
    }


# =====================================================
# 6. MAIN VALIDATION PROCESS
# =====================================================

def main():

    REPORT_FOLDER.mkdir(
        parents=True,
        exist_ok=True
    )

    # Load rules
    rules = load_validation_rules()

    # Find monthly files
    monthly_files = sorted(
        RAW_FOLDER.glob("MSP_soybean_*.csv")
    )

    print(f"{len(monthly_files)} monthly files found.")

    if len(monthly_files) != EXPECTED_MONTHLY_FILES:

        print(
            f"ERROR: Expected {EXPECTED_MONTHLY_FILES} monthly files, "
            f"but found {len(monthly_files)}."
        )

        sys.exit(1)

    all_monthly_data = []

    monthly_results = []
    all_issue_details = []

    # -------------------------------------------------
    # PROCESS EACH MONTHLY FILE
    # -------------------------------------------------

    for file_path in monthly_files:

        print("\n" + "=" * 55)
        print(f"VALIDATING: {file_path.name}")
        print("=" * 55)

        try:
            df = pd.read_csv(
                file_path,
                dtype=str
            )

        except Exception as error:

            print(f"ERROR reading {file_path.name}: {error}")
            sys.exit(1)

        # Check required columns
        missing_columns = [
            column
            for column in EXPECTED_COLUMNS
            if column not in df.columns
        ]

        if missing_columns:

            print("ERROR: Missing required columns:")

            for column in missing_columns:
                print(f" - {column}")

            sys.exit(1)

        # Keep only expected source columns
        df = df[EXPECTED_COLUMNS].copy()

        # Preserve original source row number.
        # CSV header is row 1, so first data row is row 2.
        df["SOURCE_ROW"] = range(2, len(df) + 2)

        df["SOURCE_FILE"] = file_path.name

        file_issue_details = []

        # Validate every source column
        for column in EXPECTED_COLUMNS:

            result = validate_column(
                df,
                column
            )

            print(
                f"{column:<20} "
                f"{result['STATUS']:<10} "
                f"Failures: {result['FAILURES']:<5} "
                f"Reviews: {result['REVIEWS']}"
            )

            monthly_results.append({
                "SOURCE_FILE": file_path.name,
                "COLUMN_NAME": column,
                "STATUS": result["STATUS"],
                "FAILURES": result["FAILURES"],
                "REVIEWS": result["REVIEWS"]
            })

            file_issue_details.extend(
                result["ISSUES"]
            )

        all_issue_details.extend(
            file_issue_details
        )

        all_monthly_data.append(df)

    # -------------------------------------------------
    # COMBINE ALL MONTHLY FILES
    # -------------------------------------------------

    combined_df = pd.concat(
        all_monthly_data,
        ignore_index=True
    )

    total_source_rows = len(combined_df)

    # -------------------------------------------------
    # GLOBAL EXACT DUPLICATE DETECTION
    # -------------------------------------------------

    print("\nLoading validation data for duplicate checks...")

    duplicate_mask = combined_df.duplicated(
        subset=EXPECTED_COLUMNS,
        keep="first"
    )

    duplicate_rows = combined_df.loc[
        duplicate_mask
    ].copy()

    duplicate_rows["EXCLUSION_TYPE"] = "EXACT_DUPLICATE"

    duplicate_rows["REASON"] = (
        "Exact duplicate of an earlier source record."
    )

    duplicate_report_columns = [
        "SOURCE_FILE",
        "SOURCE_ROW",
        "TXN_NO",
        "EXCLUSION_TYPE",
        "REASON"
    ]

    duplicate_report = duplicate_rows[
        duplicate_report_columns
    ].copy()

    # -------------------------------------------------
    # ROW-LEVEL REVIEW AND FAILURE TRACKING
    # -------------------------------------------------

    review_keys = {
        (item["SOURCE_FILE"], item["SOURCE_ROW"])
        for item in all_issue_details
        if item["STATUS"] == "REVIEW"
    }

    failure_keys = {
        (item["SOURCE_FILE"], item["SOURCE_ROW"])
        for item in all_issue_details
        if item["STATUS"] == "FAIL"
    }

    duplicate_keys = {
        (row["SOURCE_FILE"], row["SOURCE_ROW"])
        for _, row in duplicate_rows.iterrows()
    }

    # -------------------------------------------------
    # ROW ACCOUNTING
    # -------------------------------------------------

    row_accounting = []

    mandatory_failure_count = len(failure_keys)

    for _, row in combined_df.iterrows():

        key = (
            row["SOURCE_FILE"],
            row["SOURCE_ROW"]
        )

        if key in duplicate_keys:

            row_status = "SET_ASIDE_EXACT_DUPLICATE"

        elif mandatory_failure_count > 0:

            row_status = "NOT_LOADED_RUN_BLOCKED"

        elif key in review_keys:

            row_status = "ELIGIBLE_WITH_REVIEW"

        else:

            row_status = "ELIGIBLE_FOR_LOADING"

        row_accounting.append({
            "SOURCE_FILE": row["SOURCE_FILE"],
            "SOURCE_ROW": row["SOURCE_ROW"],
            "TXN_NO": row["TXN_NO"],
            "ROW_STATUS": row_status
        })

    row_accounting_df = pd.DataFrame(
        row_accounting
    )

    # -------------------------------------------------
    # SAVE REPORTS
    # -------------------------------------------------

    monthly_results_df = pd.DataFrame(
        monthly_results
    )

    issue_details_df = pd.DataFrame(
        all_issue_details,
        columns=[
            "SOURCE_FILE",
            "SOURCE_ROW",
            "COLUMN_NAME",
            "STATUS",
            "REASON"
        ]
    )

    monthly_results_df.to_csv(
        MONTHLY_REPORT,
        index=False
    )

    duplicate_report.to_csv(
        DUPLICATE_REPORT,
        index=False
    )

    issue_details_df.to_csv(
        ISSUE_REPORT,
        index=False
    )

    row_accounting_df.to_csv(
        ACCOUNTING_REPORT,
        index=False
    )

    # -------------------------------------------------
    # SUMMARY
    # -------------------------------------------------

    print("\n" + "=" * 55)
    print("VALIDATION SUMMARY")
    print("=" * 55)

    print(f"Monthly files processed: {len(monthly_files)}")
    print(f"Source rows processed: {total_source_rows}")

    print(
        f"Column checks executed: {len(monthly_results_df)}"
    )

    print("\nColumn status totals:")

    print(
        monthly_results_df["STATUS"]
        .value_counts()
        .to_string()
    )

    print("\nRow-level validation results:")

    if issue_details_df.empty:

        print("No row-level issues identified.")

    else:

        print(
            issue_details_df["STATUS"]
            .value_counts()
            .to_string()
        )

    print(
        f"\nExact duplicate rows identified: "
        f"{len(duplicate_rows)}"
    )

    print("\nRow accounting totals:")

    print(
        row_accounting_df["ROW_STATUS"]
        .value_counts()
        .to_string()
    )

    print("\nReports saved:")

    print(MONTHLY_REPORT)
    print(DUPLICATE_REPORT)
    print(ISSUE_REPORT)
    print(ACCOUNTING_REPORT)

    # -------------------------------------------------
    # FINAL VALIDATION STATUS
    # -------------------------------------------------

    total_failures = int(
        monthly_results_df["FAILURES"].sum()
    )

    print("\n" + "=" * 55)

    if total_failures > 0:

        print("VALIDATION FAILED")
        print("=" * 55)

        print(
            f"Mandatory validation failures identified: "
            f"{total_failures}"
        )

        print(
            "The loading process must remain blocked "
            "until the failures are resolved."
        )

        sys.exit(1)

    else:

        print("VALIDATION COMPLETED SUCCESSFULLY")
        print("=" * 55)

        print(
            "No mandatory validation failures were identified."
        )

        print(
            "Records requiring business review remain flagged."
        )

        print(
            "Eligible records can proceed to the next pipeline "
            "stage after required reviews."
        )


# =====================================================
# 7. EXECUTION
# =====================================================

if __name__ == "__main__":
    main()
