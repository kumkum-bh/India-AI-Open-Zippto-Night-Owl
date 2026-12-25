# M1 – Data Quality and Cleaning Log

## 1. Project Dataset

Project: Zippto Night Owl

Raw data files:
- orders.csv
- customers.csv
- experiment_assignment.csv
- riders.csv
- stores.csv
- cost_rider_by_hour.csv
- cost_sheet.json

## 2. Orders Data Before and After Cleaning

| Description            | Rows   |
|------------------------|--------|
| Raw orders             | 340249 |
| Duplicate rows removed | 3702   |
| Test orders removed    | 900    |
| Final cleaned orders   | 335647 |

## 3. Data Quality Issues Identified

### A. Duplicate Records
- Exact duplicate rows and duplicate order IDs were identified.
- 3702 duplicate rows were removed.
- Final cleaned data contains 335647 unique order IDs.

### B. Test Orders
- 900 test orders were removed.
- Test records were excluded from business performance analysis.

### C. Inconsistent City Names
- 13 raw city-name variants were standardized.
- Final city names:
  - Bengaluru
  - Mumbai
  - Gurugram
  - Hyderabad

### D. Timestamp Inconsistency
- App source timestamps were interpreted as IST.
- Legacy POS timestamps were stored in UTC.
- Legacy POS timestamps were converted to Asia/Kolkata time.
- Raw legacy POS records: 102224.

### E. Refund Records
- Refunds were represented as negative GMV records.
- 10005 unique refund records were retained.
- Refunds were not treated as normal delivered orders.
- Negative GMV was preserved for financial analysis.

### F. Missing Values
- promo_code contained missing values because many orders had no promotional code.
- delivered_minutes was missing for 18666 records, mainly cancelled and refunded orders.
- Missing values were not blindly replaced with zero.

### G. Status Validation

Final cleaned status counts:

| Status    | Rows   |
|-----------|--------|
| DELIVERED | 316981 |
| REFUNDED  | 10005  |
| CANCELLED | 8661   |
| Total     | 335647 |

## 4. Final Validation

After cleaning:

- Total rows: 335647
- Unique order IDs: 335647
- Duplicate order IDs: 0
- Unknown customer IDs: 0
- Unknown store IDs: 0
- Unknown rider IDs: 0
- Store-city mismatches: 0
- Test orders: 0
- Invalid IST timestamps: 0

## 5. Output

Final cleaned dataset:

data/cleaned/cleaned_orders.csv

Shape: 335647 rows x 16 columns.

## 6. Business Impact of Cleaning

Cleaning improved the reliability of:
- Order volume calculations.
- City-level comparisons.
- Day versus night analysis.
- Refund and revenue calculations.
- Delivery performance metrics.
- Experiment analysis.

Refund records were retained separately as negative GMV so that financial impact was not lost.

