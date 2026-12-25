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
2. Mandi_Prices
3. Quality_Adjustments
4. Market_Comparison
5. Decision_Log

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

7. Decision Log

All assumptions and pending business decisions will be documented.

Each assumption will include:

- Decision or assumption.
- Reason for selecting it.
- Impact on calculations.
- Client confirmation status.

Pending decisions will be shared with the client for approval before final implementation.

8. Approval

This document describes the proposed data flow, tables, business measures and validation checks for the HarvestIQ Market Analytics project.

The design will be updated based on client feedback and approval.
