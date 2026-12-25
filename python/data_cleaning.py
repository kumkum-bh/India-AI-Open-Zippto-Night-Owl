
import pandas as pd
import json
from pathlib import Path

# Project paths
DATA_PATH = Path("data/raw")
CLEAN_PATH = Path("data/cleaned")

# Create cleaned folder if it does not exist
CLEAN_PATH.mkdir(parents=True, exist_ok=True)

# Load raw datasets
orders = pd.read_csv(DATA_PATH / "orders.csv")
customers = pd.read_csv(DATA_PATH / "customers.csv")
experiment = pd.read_csv(DATA_PATH / "experiment_assignment.csv")
riders = pd.read_csv(DATA_PATH / "riders.csv")
stores = pd.read_csv(DATA_PATH / "stores.csv")
rider_cost = pd.read_csv(DATA_PATH / "cost_rider_by_hour.csv")

# Load cost assumptions
with open(DATA_PATH / "cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

print("All raw datasets loaded successfully!")

print("\nOriginal dataset shapes:")
print("Orders:", orders.shape)
print("Customers:", customers.shape)
print("Experiment:", experiment.shape)
print("Riders:", riders.shape)
print("Stores:", stores.shape)
print("Rider Cost:", rider_cost.shape)


# Is code mein kya ho raha hai?
# - Path() — folder ka path define karta hai.
# - mkdir() — cleaned folder missing ho toh create karta hai.
# - read_csv() — CSV files load karta hai.
# - json.load() — cost assumptions load karta hai.
# - .shape — rows aur columns count batata hai.








# STEP 2: Standardize city names

city_map = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",

    "mumbai": "Mumbai",
    "bombay": "Mumbai",

    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",

    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

orders["city"] = (
    orders["city"]
    .str.strip()
    .str.lower()
    .map(city_map)
)

print("\nCity standardization completed!")
print("\nStandardized city counts:")
print(orders["city"].value_counts())

print("\nUnmapped city values:")
print(orders[orders["city"].isna()].shape[0]) 





# STEP 3: Standardize timestamps to IST

# Convert all timestamps to string first
orders["created_at"] = orders["created_at"].astype(str)

# Separate app and legacy_pos records
app_mask = orders["source_system"] == "app"
legacy_mask = orders["source_system"] == "legacy_pos"

# App timestamps are already in IST
orders.loc[app_mask, "created_at_ist"] = pd.to_datetime(
    orders.loc[app_mask, "created_at"],
    errors="coerce"
).dt.tz_localize("Asia/Kolkata").astype(str)

# Legacy POS timestamps are in UTC
orders.loc[legacy_mask, "created_at_ist"] = pd.to_datetime(
    orders.loc[legacy_mask, "created_at"],
    utc=True,
    errors="coerce"
).dt.tz_convert("Asia/Kolkata").astype(str)

# Convert standardized column back to datetime
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    errors="coerce"
)

print("\nTimestamp standardization completed!")

print("Total records:", len(orders))
print("Valid IST timestamps:", orders["created_at_ist"].notna().sum())
print("Invalid timestamps:", orders["created_at_ist"].isna().sum())

print("\nSample standardized timestamps:")
print(orders[["source_system", "created_at", "created_at_ist"]].head(10))







# STEP 4: Duplicate order analysis

print("\n========== DUPLICATE ANALYSIS ==========")

# Count exact duplicate rows
exact_duplicates = orders.duplicated().sum()

# Count all rows belonging to duplicate order IDs
duplicate_id_rows = orders[
    orders.duplicated(subset=["order_id"], keep=False)
]

# Count unique duplicated order IDs
duplicate_id_count = duplicate_id_rows["order_id"].nunique()

# Count duplicate groups appearing more than twice
order_id_frequency = orders["order_id"].value_counts()

more_than_two = (order_id_frequency > 2).sum()

print("Exact duplicate rows:", exact_duplicates)
print("Rows with duplicate order IDs:", len(duplicate_id_rows))
print("Unique duplicate order IDs:", duplicate_id_count)
print("Order IDs appearing more than twice:", more_than_two)

# Check duplicate IDs having multiple statuses
status_check = (
    duplicate_id_rows.groupby("order_id")["status"]
    .nunique()
)

print(
    "Duplicate IDs with multiple statuses:",
    (status_check > 1).sum()
)

# Show sample duplicate records
print("\nSample duplicate records:")
print(
    duplicate_id_rows[
        ["order_id", "source_system", "city", "status", "gmv"]
    ].head(10)
)






# STEP 5: Compare duplicate order records

print("\n========== DUPLICATE COMPARISON ==========")

compare_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "city",
    "created_at_ist",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

# Keep only duplicate order IDs
duplicate_data = orders[
    orders["order_id"].isin(duplicate_id_rows["order_id"])
]

# Count distinct values in each field for every order ID
comparison = (
    duplicate_data
    .groupby("order_id")[compare_columns]
    .nunique(dropna=False)
)

# Identify fields that differ within duplicate pairs
different_fields = comparison.gt(1)

# Count how many duplicate IDs differ in each field
print("\nDuplicate IDs with differences by field:")
print(different_fields.sum())

# Count duplicate IDs with no differences
no_difference = (~different_fields.any(axis=1)).sum()

# Count duplicate IDs with at least one difference
with_difference = different_fields.any(axis=1).sum()

print("\nDuplicate IDs with no differences:", no_difference)
print("Duplicate IDs with differences:", with_difference)

# Show sample IDs where differences exist
different_ids = different_fields[
    different_fields.any(axis=1)
].index

print("\nSample duplicate records with differences:")
print(
    duplicate_data[
        duplicate_data["order_id"].isin(different_ids[:5])
    ][["order_id", "source_system", "city", "created_at_ist", "gmv"]]
) 




# STEP 6: Save duplicate audit and remove duplicates

print("\n========== SAFE DEDUPLICATION ==========")

# Save all duplicate records for audit
duplicate_audit_path = CLEAN_PATH / "duplicate_orders_audit.csv"

duplicate_data.to_csv(
    duplicate_audit_path,
    index=False
)

print("Duplicate audit saved:", duplicate_audit_path)

# Remove repeated order IDs, keeping first occurrence
orders_before = len(orders)

orders = orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

orders_after = len(orders)

print("\nRecords before deduplication:", orders_before)
print("Records after deduplication:", orders_after)
print("Rows removed:", orders_before - orders_after)

print(
    "Remaining duplicate order IDs:",
    orders["order_id"].duplicated().sum()
) 






# STEP 7: Exclude test orders

print("\n========== TEST ORDER REMOVAL ==========")

before_test_removal = len(orders)

# Count test orders
test_order_count = orders["is_test"].sum()

# Keep only non-test orders
orders = orders[
    orders["is_test"] == False
].copy()

after_test_removal = len(orders)

print("Test orders identified:", test_order_count)
print("Records before removal:", before_test_removal)
print("Records after removal:", after_test_removal)
print("Test orders removed:", before_test_removal - after_test_removal)

print(
    "Remaining test orders:",
    orders["is_test"].sum()
) 







# STEP 8: Refund validation

print("\n========== REFUND VALIDATION ==========")

# Separate refund records
refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

# Separate non-refund records
original_orders = orders[
    orders["status"] != "REFUNDED"
].copy()

# Remove -R suffix to identify original order
refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

# Check whether original orders exist
refunds["original_found"] = (
    refunds["original_order_id"].isin(
        original_orders["order_id"]
    )
)

print("Total refund records:", len(refunds))

print(
    "Refunds with negative GMV:",
    (refunds["gmv"] < 0).sum()
)

print(
    "Refunds with positive or zero GMV:",
    (refunds["gmv"] >= 0).sum()
)

print(
    "Refunds linked to original orders:",
    refunds["original_found"].sum()
)

print(
    "Refunds without original orders:",
    (~refunds["original_found"]).sum()
)

print("\nRefund status counts:")
print(orders["status"].value_counts()) 







# STEP 9: Missing value analysis

print("\n========== MISSING VALUE ANALYSIS ==========")

print("\nMissing values in each column:")
print(orders.isnull().sum())

print("\nMissing delivered_minutes by status:")
print(
    orders.groupby("status")["delivered_minutes"]
    .apply(lambda x: x.isna().sum())
)

print("\nMissing promo_code by status:")
print(
    orders.groupby("status")["promo_code"]
    .apply(lambda x: x.isna().sum())
)

print("\nTotal records:", len(orders))









# STEP 10: Financial data validation

print("\n========== FINANCIAL DATA VALIDATION ==========")

financial_columns = [
    "gmv",
    "discount",
    "delivery_fee"
]

print("\nFinancial summary:")
print(orders[financial_columns].describe())

print("\nNegative values:")
print((orders[financial_columns] < 0).sum())

print("\nZero values:")
print((orders[financial_columns] == 0).sum())

# Check discount greater than GMV
discount_issue = orders[
    orders["discount"] > orders["gmv"]
]

print(
    "\nRecords where discount > GMV:",
    len(discount_issue)
)

print("\nFinancial summary by status:")
print(
    orders.groupby("status")[
        financial_columns
    ].sum()
) 







# STEP 11: Delivery time validation

print("\n========== DELIVERY TIME VALIDATION ==========")

delivered = orders[
    orders["status"] == "DELIVERED"
].copy()

print("Total delivered orders:", len(delivered))

print("\nPromised minutes summary:")
print(delivered["promised_minutes"].describe())

print("\nActual delivery minutes summary:")
print(delivered["delivered_minutes"].describe())

# Invalid delivery times
print(
    "\nInvalid promised minutes:",
    (delivered["promised_minutes"] <= 0).sum()
)

print(
    "Invalid delivered minutes:",
    (delivered["delivered_minutes"] <= 0).sum()
)

# Calculate on-time and late orders
delivered["is_late"] = (
    delivered["delivered_minutes"] >
    delivered["promised_minutes"]
)

late_orders = delivered["is_late"].sum()
on_time_orders = len(delivered) - late_orders

print("\nOn-time orders:", on_time_orders)
print("Late orders:", late_orders)

print(
    "On-time delivery rate:",
    round(on_time_orders / len(delivered) * 100, 2),
    "%"
)

print(
    "Late delivery rate:",
    round(late_orders / len(delivered) * 100, 2),
    "%"
)








# STEP 12: Final consistency checks

print("\n========== FINAL CONSISTENCY CHECKS ==========")

# Check unique order IDs
print(
    "Duplicate order IDs:",
    orders["order_id"].duplicated().sum()
)

# Check customer IDs
print(
    "Unknown customer IDs:",
    (~orders["customer_id"].isin(customers["customer_id"])).sum()
)

# Check store IDs
print(
    "Unknown store IDs:",
    (~orders["store_id"].isin(stores["store_id"])).sum()
)

# Check rider IDs
print(
    "Unknown rider IDs:",
    (~orders["rider_id"].isin(riders["rider_id"])).sum()
)

# Check order city against store city
store_city_map = stores.set_index("store_id")["city"]

orders["store_city"] = orders["store_id"].map(store_city_map)

print(
    "Order-store city mismatches:",
    (orders["city"] != orders["store_city"]).sum()
)

# Check remaining test orders
print(
    "Remaining test orders:",
    orders["is_test"].sum()
)

# Check invalid timestamps
print(
    "Invalid IST timestamps:",
    orders["created_at_ist"].isna().sum()
)

# Check status values
print("\nStatus counts:")
print(orders["status"].value_counts())

print("\nFinal record count:", len(orders))






# STEP 13: Export cleaned dataset

print("\n========== EXPORT CLEANED DATA ==========")

# Remove temporary validation column
orders = orders.drop(columns=["store_city"])

# Save cleaned orders
output_path = CLEAN_PATH / "cleaned_orders.csv"

orders.to_csv(
    output_path,
    index=False
)

print("Cleaned dataset exported successfully!")
print("File:", output_path)
print("Total records:", len(orders))
print("Total columns:", len(orders.columns))

print("\nFinal columns:")
print(orders.columns.tolist())







# STEP 14: Verify exported cleaned dataset

print("\n========== EXPORTED FILE VERIFICATION ==========")

verified_orders = pd.read_csv(
    CLEAN_PATH / "cleaned_orders.csv"
)

print("Exported file shape:", verified_orders.shape)

print(
    "Duplicate order IDs:",
    verified_orders["order_id"].duplicated().sum()
)

print(
    "Missing IST timestamps:",
    verified_orders["created_at_ist"].isna().sum()
)

print(
    "Test orders:",
    verified_orders["is_test"].sum()
)

print(
    "Original and exported row counts match:",
    len(orders) == len(verified_orders)
)

print("\nExport verification completed!")







































