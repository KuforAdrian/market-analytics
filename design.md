HarvestIQ – Market Analytics Design Document

1. Project Overview

The objective of this project is to analyse soybean purchase transactions and compare Plant Gate purchase prices with Indore and Dewas Mandi prices.

The main goal is to determine whether Plant Gate purchases are more cost-effective than Mandi purchases on a fair and consistent basis.

2. Data Flow

Input Files

- Twelve monthly soybean purchase Excel files.
- Agmarknet Mandi price data.
- Business Requirements Document (BRD).
- Existing Daily Soybean Purchase Register.
### Data Cleaning and Standardization

- Combine all twelve monthly purchase files.
- Convert all purchase quantities into quintals using the agreed conversion rules (1 bag = 60kg).
- Standardize column names, dates, quantities and rate units.
- Identify duplicate records and handle missing or invalid values.
- Standardize quality fields such as moisture and foreign matter.
- Match purchase transactions with the Match purchase transactions with the corresponding daily Indore and Dewas Mandi modal prices, wherever applicable.

### Final Analytical Output

- Cleaned Purchase Transactions.
- Standardized Mandi Price Data.
- Quality Adjustment Analysis.
- Plant Gate vs Mandi Price Comparison.
- Purchase and Price Summary Reports.
- Below-MSP Purchase Analysis.
- Landed Cost Analysis including applicable mandi fees and transport.
- Farmer Payment Days Analysis.
- Deduction Validation Report.
- Missing Market Dates Report.
Data Processing

- Load all twelve monthly purchase files.
- Combine monthly transaction records.
- Standardise column names and formats.
- Clean transaction types, varieties and grades.
- Identify duplicate transaction records.
- Handle missing and invalid values.
- Validate quantity, rate and amount.
- Match purchase dates with corresponding Mandi prices.

Output

- Cleaned Purchase Transactions.
- Mandi Market Price Data.
- Quality Adjustment Data.
- Purchase Cost Comparison.
- Analytical Summary.

3. Database Tables

Proposed tables:

1. Purchase_Transactions
### Purchase_Transactions - Source Columns

- TXN_NO
- TXN_DATE
- TYPE
- PARTY_CODE
- PARTY_NAME
- MOBILE
- VILLAGE
- VARIETY
- GRADE
- QTY
- UNIT
- RATE
- AMOUNT
- MARKET
- PAY_DATE
- REMARKS
- MOISTURE
- FOREIGN_MATTER
3. Mandi_Prices
4. Quality_Adjustments
5. Market_Comparison
6. Decision_Log
### BRD Required Clean Tables

1. Purchases
   - Cleaned purchase transaction records.
   - Includes purchase date, transaction type, variety, quantity, rate and buy point.

2. Farmers
   - Farmer identification using codes only.
   - Farmer names and phone numbers must not appear in analytical outputs.

3. Agents
   - Agent identification using codes only.

4. Buy_Points
   - Plant Gate, Indore Mandi and Dewas Mandi purchase locations.

5. Calendar
   - Date-based calendar for daily, weekly and monthly analysis.

6. Daily_Public_Prices
   - Daily soybean modal prices and arrivals for Indore and Dewas.
   - Includes source details and missing-date information.
### Standard Quality Benchmarks

- Standard Moisture: 10%.
- Standard Foreign Matter: 2%.
- Use these benchmarks for quality-adjusted price calculations.
- Records marked as "wet" with 14% moisture must be flagged separately, based on client confirmation.     
4. Business Measures

- Total Purchase Quantity.
- Total Purchase Amount.
- Average Purchase Rate.
- Plant Gate Average Rate.
- Mandi Average Rate.
- Mandi Landed Cost.
- Agent Commission.
- Price Difference.
- Quality-Adjusted Purchase Rate.
- MSP Comparison.

5. Client Confirmed Decisions

1. Use the same day's Indore Mandi modal price for comparison.
2. Use 14% moisture for records marked as "wet" and flag those records.
3. Analyse Black Soybean separately without comparing it against Yellow Soybean.
4. Include agent commission of Rs. 15 per quintal in Mandi purchase cost.

6. Validation Checks

- Check duplicate transaction records.
- Check missing and invalid values.
- Validate purchase dates.
- Verify quantity and rate calculations.
- Verify transaction amounts.
- Check consistency across monthly files.
- Validate Mandi price matching.
- Flag records with missing or estimated quality values.
- Validate quantity conversion into quintals (1 bag = 60 kg).
- Validate moisture and foreign matter values against standard quality benchmarks (10% moisture and 2% foreign matter).
- Verify mandi fee (1.5%) and applicable transport charges for mandi purchases.
- Check that every source row is accounted for as loaded, corrected, or set aside with a recorded reason.
- Validate daily Mandi price records and track missing dates separately for Indore and Dewas.
- Verify that farmer names and mobile numbers are excluded from analytical outputs.

### Detailed Data Validation Rules

1. Transaction Uniqueness:
   Identify repeated transaction numbers and distinguish exact duplicates from genuine separate transactions.

2. Quantity Validation:
   Check for zero, negative and invalid purchase quantities.

3. Rate Validation:
   Verify purchase rates and standardise per kg and per quintal units.

4. Amount Validation:
   Compare recorded transaction amounts with calculated amounts and flag differences.

5. Date Validation:
   Identify missing and invalid transaction dates.

6. Quality Validation:
   Identify missing, text-based and invalid moisture and foreign matter values.

7. Market Price Validation:
   Check whether the corresponding daily Indore Mandi modal price is available.

8. Monthly Reconciliation:
   Compare transaction counts and purchase totals across all twelve monthly files.

9. Wet Moisture Flag:
   Apply the client-confirmed 14% assumption and flag affected records.

10. Data Privacy:
    Ensure farmer personal information is protected in analytical outputs.

7. Decision Log
### Confirmed Decisions

1. Use the same-day Indore Mandi modal price.
2. Treat 14% moisture as the wet threshold and flag affected records.
3. Analyse Black Soybean separately.
4. Include agent commission of ₹15 per quintal.
| Standard Quality Benchmark | Moisture: 10%, Foreign Matter: 2% | Confirmed in BRD |
| Mandi Price Comparison | Use same-day Indore mandi modal price for comparison. Dewas market prices should also be recorded for market-level analysis. | Indore comparison confirmed by client; Dewas comparison basis to be verified |
### Pending Decisions

1. Payment Date and Days to Pay calculation.
2. Mandi Fees and Transportation calculation basis.
3. Standard Quality Adjustment Formula.
4. MSP Comparison Rules.
5. Missing and Invalid Data Handling.
All assumptions and pending business decisions will be documented.

Each assumption will include:

- Decision or assumption.
- Reason for selecting it.
- Impact on calculations.
- Client confirmation status.

Pending decisions will be shared with the client for approval before final implementation.

8. Approval
Daily_Public_Prices – Data Design

Purpose

To store daily soybean wholesale prices and arrivals for Indore and Dewas markets from Agmarknet.

Required Fields

Field Name| Description
Date| Date of the market report
Market| Indore or Dewas
Commodity| Soybean
Variety| Reported soybean variety
Minimum_Price| Minimum price
Maximum_Price| Maximum price
Modal_Price| Modal market price
Arrivals| Daily quantity of arrivals
Arrivals_Unit| Original arrivals unit (tonnes or quintals)
Price_Unit| Standard price unit: INR per quintal
Source_Name| Name of the data source
Download_Date| Date when the file was downloaded
Source_File| Original downloaded file name

Data Validation Rules

- Prices must be positive values.
- Minimum price must not exceed modal price.
- Modal price must not exceed maximum price.
- Price values must be standardized to INR per quintal.
- Arrivals must have a clearly recorded unit.
- Duplicate records for the same market, date and variety must be checked.
- Missing market dates must be recorded separately and must not be silently filled.

Source and Download Tracking

- Use one main source for the full period.
- Use other sources only to fill gaps or verify data.
- Keep original downloaded files unchanged.
- Record source name, download date and market name mapping.
- Download large datasets month-wise or quarter-wise.

Important Note

The fields above represent the proposed standardized table structure. Actual source column names must be verified from the downloaded Agmarknet files before implementation.

This document describes the proposed data flow, tables, business measures and validation checks for the HarvestIQ Market Analytics project.

The design will be updated based on client feedback and approval.
