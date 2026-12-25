# Pandas DataFrame kya hai?

# DataFrame ek table-like structure hai, bilkul Excel worksheet ki tarah, jisme rows aur columns hote hain. 


import pandas as pd
import json
from pathlib import Path

# Project data folder
DATA_PATH = Path("data/raw")

# Read CSV files
orders = pd.read_csv(DATA_PATH / "orders.csv")
customers = pd.read_csv(DATA_PATH / "customers.csv")
experiment = pd.read_csv(DATA_PATH / "experiment_assignment.csv")
riders = pd.read_csv(DATA_PATH / "riders.csv")
stores = pd.read_csv(DATA_PATH / "stores.csv")
rider_cost = pd.read_csv(DATA_PATH / "cost_rider_by_hour.csv")

# Read JSON file
with open(DATA_PATH / "cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

# Display dataset shapes
print("\n--- DATASET SHAPES ---")

datasets = {
    "Orders": orders,
    "Customers": customers,
    "Experiment": experiment,
    "Riders": riders,
    "Stores": stores,
    "Rider Cost": rider_cost
}

for name, df in datasets.items():
    print(f"{name}: {df.shape}")

print("\n--- COST SHEET ---")
print(cost_sheet)



# Code ka purpose:
# - read_csv() CSV files ko DataFrame mein convert karta hai.
# - json.load() JSON file read karta hai.
# - shape rows aur columns ki count deta hai.
# - for loop sabhi datasets ka overview print karta hai. 



print("\n========== COLUMN INSPECTION ==========")

for name, df in datasets.items():

    print(f"\n--- {name.upper()} ---")

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nData Types:")
    print(df.dtypes)

    print("\nFirst 3 Records:")
    print(df.head(3))




print("\n========== MISSING VALUE ANALYSIS ==========")

for name, df in datasets.items():

    print(f"\n--- {name.upper()} ---")

    missing = df.isnull().sum()

    missing = missing[missing > 0]

    if missing.empty:
        print("No missing values found.")
    else:
        print(missing.sort_values(ascending=False))

# Code mein kya ho raha hai?
# - isnull() – Missing cells identify karta hai.
# - sum() – Har column mein missing cells count karta hai.
# - missing > 0 – Sirf missing values wale columns rakhta hai.
# - sort_values() – Highest missing count pehle dikhata hai.





print("\n========== ORDER STATUS ANALYSIS ==========")

print("\n1. Order Status Count:")
print(orders["status"].value_counts(dropna=False))

print("\n2. Missing Delivery Time by Status:")
print(
    orders.groupby("status")["delivered_minutes"]
    .apply(lambda x: x.isnull().sum())
)

print("\n3. Total Orders by Status:")
print(orders.groupby("status").size())




print("\n========== DUPLICATE ANALYSIS ==========")

# 1. Exact duplicate rows
exact_duplicates = orders.duplicated().sum()

print("\n1. Exact duplicate rows:")
print(exact_duplicates)

# 2. Duplicate order IDs
duplicate_order_rows = orders.duplicated(
    subset=["order_id"], keep=False
)

print("\n2. Rows having duplicate order IDs:")
print(duplicate_order_rows.sum())

print("\n3. Number of duplicated order IDs:")
print(
    orders.loc[duplicate_order_rows, "order_id"].nunique()
)

# 3. Display sample duplicate order IDs
print("\n4. Sample duplicate order records:")

print(
    orders.loc[duplicate_order_rows]
    .sort_values("order_id")
    .head(10)
)





print("\n========== DUPLICATE ORDER INVESTIGATION ==========")

duplicate_orders = orders[
    orders.duplicated(subset=["order_id"], keep=False)
].copy()

# 1. Status distribution in duplicate records
print("\n1. Status distribution:")
print(duplicate_orders["status"].value_counts())

# 2. Duplicate order IDs with multiple statuses
status_variation = (
    duplicate_orders.groupby("order_id")["status"]
    .nunique()
)

print("\n2. Order IDs having multiple statuses:")
print((status_variation > 1).sum())

# 3. Order IDs appearing more than twice
order_frequency = duplicate_orders.groupby("order_id").size()

print("\n3. Order IDs appearing more than twice:")
print((order_frequency > 2).sum())

# 4. Negative GMV in duplicate records
print("\n4. Negative GMV rows in duplicate records:")
print((duplicate_orders["gmv"] < 0).sum())

# 5. Sample records with different statuses
multiple_status_ids = status_variation[
    status_variation > 1
].index[:5]

print("\n5. Sample duplicate orders with different statuses:")

print(
    duplicate_orders[
        duplicate_orders["order_id"].isin(multiple_status_ids)
    ][
        ["order_id", "status", "gmv", "discount",
         "delivery_fee", "city", "created_at", "is_test"]
    ].sort_values("order_id").to_string(index=False)
)





print("\n========== REFUND ANALYSIS ==========")

# 1. Negative GMV count
negative_gmv = orders[orders["gmv"] < 0]

print("\n1. Total negative GMV rows:")
print(len(negative_gmv))

# 2. Status of negative GMV records
print("\n2. Status of negative GMV records:")
print(negative_gmv["status"].value_counts())

# 3. GMV summary by status
print("\n3. GMV summary by status:")
print(
    orders.groupby("status")["gmv"]
    .agg(["count", "sum", "min", "max"])
)

# 4. Sample negative GMV records
print("\n4. Sample negative GMV records:")

print(
    negative_gmv[
        ["order_id", "status", "gmv", "discount",
         "delivery_fee", "created_at", "source_system"]
    ].head(10).to_string(index=False)
)

# 5. Exact duplicate rows containing negative GMV
print("\n5. Exact duplicate negative GMV rows:")

print(
    negative_gmv.duplicated(keep=False).sum()
)






print("\n========== REFUND DUPLICATE & LINKAGE CHECK ==========")

# Separate refund records
refunds = orders[orders["status"] == "REFUNDED"].copy()

# Remove -R suffix to identify original order ID
refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

# 1. Unique refund order IDs
print("\n1. Total refund records:", len(refunds))
print("Unique refund IDs:", refunds["order_id"].nunique())

# 2. Duplicate refund IDs
print("\n2. Refund IDs appearing more than once:")
print(
    (refunds["order_id"].value_counts() > 1).sum()
)

# 3. Exact duplicate refund rows
print("\n3. Exact duplicate refund rows:")
print(refunds.duplicated().sum())

# 4. Check if original orders exist
original_order_ids = set(
    orders.loc[orders["status"] != "REFUNDED", "order_id"]
)

refunds["original_exists"] = refunds["original_order_id"].isin(
    original_order_ids
)

print("\n4. Refunds with matching original orders:")
print(refunds["original_exists"].value_counts())

# 5. Sample refund records
print("\n5. Sample refund linkage:")
print(
    refunds[
        ["order_id", "original_order_id", "gmv", "original_exists"]
    ].head(10).to_string(index=False)
)






print("\n========== REPEATED REFUND ID DETAILS ==========")

repeated_refund_ids = (
    refunds["order_id"].value_counts()
)

repeated_refund_ids = repeated_refund_ids[
    repeated_refund_ids > 1
].index

repeated_refunds = refunds[
    refunds["order_id"].isin(repeated_refund_ids)
].sort_values("order_id")

print("\n1. Total rows belonging to repeated refund IDs:")
print(len(repeated_refunds))

print("\n2. Sample repeated refund records:")

print(
    repeated_refunds[
        ["order_id", "customer_id", "city", "created_at",
         "gmv", "discount", "delivery_fee", "source_system"]
    ].head(12).to_string(index=False)
)

print("\n3. Number of repeated IDs with different GMV values:")

gmv_variation = repeated_refunds.groupby("order_id")["gmv"].nunique()

print((gmv_variation > 1).sum())

print("\n4. Number of repeated IDs with different timestamps:")

time_variation = repeated_refunds.groupby("order_id")["created_at"].nunique()

print((time_variation > 1).sum())







print("\n========== CITY STANDARDIZATION CHECK ==========")

print("\n1. City values in Orders:")
print(orders["city"].value_counts(dropna=False).to_string())

print("\n2. City values in Customers:")
print(customers["city"].value_counts(dropna=False).to_string())

print("\n3. City values in Stores:")
print(stores["city"].value_counts(dropna=False).to_string())


print("\n========== TIMESTAMP FORMAT CHECK ==========")

print("\n1. Timestamp examples by source system:")

for source in orders["source_system"].unique():
    print(f"\nSource: {source}")
    print(
        orders.loc[
            orders["source_system"] == source,
            ["created_at"]
        ].head(5).to_string(index=False)
    )

print("\n2. Timestamp values ending with Z:")
print(orders["created_at"].astype(str).str.endswith("Z").sum())

print("\n3. Timestamp values without Z:")
print((~orders["created_at"].astype(str).str.endswith("Z")).sum())







print("\n========== TIMESTAMP TIMEZONE INVESTIGATION ==========")

# Check timestamp format by source system
print("\n1. Timestamp format by source system:")

print(
    orders.groupby("source_system")["created_at"]
    .agg(
        total_records="count",
        ending_with_Z=lambda x: x.str.endswith("Z").sum(),
        without_Z=lambda x: (~x.str.endswith("Z")).sum()
    )
)

# Check repeated order IDs across source systems
print("\n2. Duplicate order IDs across source systems:")

duplicate_orders = orders[
    orders.duplicated(subset=["order_id"], keep=False)
].copy()

source_variation = (
    duplicate_orders.groupby("order_id")["source_system"]
    .nunique()
)

print("IDs appearing in multiple source systems:")
print((source_variation > 1).sum())

# Check whether app timestamps are 5:30 ahead of UTC
print("\n3. Sample timestamps from duplicate IDs:")

sample_ids = source_variation[source_variation > 1].head(5).index

print(
    duplicate_orders[
        duplicate_orders["order_id"].isin(sample_ids)
    ][
        ["order_id", "source_system", "created_at", "city"]
    ].sort_values("order_id").to_string(index=False)
)








print("\n========== CROSS-SYSTEM DUPLICATE VALIDATION ==========")

check_orders = orders.copy()

# Convert app timestamps: already IST
app_mask = check_orders["source_system"] == "app"

check_orders.loc[app_mask, "created_at_ist"] = (
    pd.to_datetime(check_orders.loc[app_mask, "created_at"])
    .dt.tz_localize("Asia/Kolkata")
)

# Convert legacy_pos timestamps: UTC to IST
legacy_mask = check_orders["source_system"] == "legacy_pos"

check_orders.loc[legacy_mask, "created_at_ist"] = (
    pd.to_datetime(
        check_orders.loc[legacy_mask, "created_at"],
        utc=True
    ).dt.tz_convert("Asia/Kolkata")
)

# Find IDs present in both systems
cross_system = check_orders[
    check_orders.duplicated("order_id", keep=False)
].copy()

cross_system_ids = (
    cross_system.groupby("order_id")["source_system"]
    .nunique()
)

cross_system_ids = cross_system_ids[
    cross_system_ids > 1
].index

cross_system = cross_system[
    cross_system["order_id"].isin(cross_system_ids)
]

print("\n1. Cross-system order IDs:")
print(len(cross_system_ids))

print("\n2. IDs with matching IST timestamps:")

timestamp_check = (
    cross_system.groupby("order_id")["created_at_ist"]
    .nunique()
)

print((timestamp_check == 1).sum())

print("\n3. IDs with different IST timestamps:")
print((timestamp_check > 1).sum())

print("\n4. Sample normalized timestamps:")

print(
    cross_system[
        ["order_id", "source_system", "created_at",
         "created_at_ist", "gmv", "discount", "delivery_fee"]
    ].sort_values("order_id").head(10).to_string(index=False)
)







print("\n========== CROSS-SYSTEM FIELD COMPARISON ==========")

compare_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

# Count unique values for each field per order ID
field_variation = (
    cross_system.groupby("order_id")[compare_columns]
    .nunique(dropna=False)
)

print("\n1. Order IDs with differences in each field:")

for column in compare_columns:
    different = (field_variation[column] > 1).sum()
    print(f"{column}: {different}")

print("\n2. Order IDs where all business fields match:")

all_match = (field_variation == 1).all(axis=1)

print(all_match.sum())

print("\n3. Order IDs where at least one field differs:")

print((~all_match).sum())








print("\n========== REMAINING DUPLICATE INVESTIGATION ==========")

# Duplicated order IDs ko select karo
remaining_duplicates = check_orders[
    check_orders["order_id"].isin(
        check_orders[
            check_orders.duplicated("order_id", keep=False)
        ]["order_id"]
    )
]

# Already validated cross-system IDs ko exclude karo
remaining_duplicates = remaining_duplicates[
    ~remaining_duplicates["order_id"].isin(cross_system_ids)
]

print("\n1. Remaining duplicate order IDs:")
print(remaining_duplicates["order_id"].nunique())

print("\n2. Source system distribution:")
print(
    remaining_duplicates.groupby("source_system")["order_id"]
    .nunique()
)

print("\n3. Duplicate IDs by source-system combination:")
print(
    remaining_duplicates.groupby("order_id")["source_system"]
    .apply(lambda x: " + ".join(sorted(x)))
    .value_counts()
)

print("\n4. Sample remaining duplicate records:")
print(
    remaining_duplicates[
        ["order_id", "source_system", "city", "created_at",
         "status", "gmv", "discount", "delivery_fee"]
    ].head(12).to_string(index=False)
)







print("\n========== SAME-SYSTEM FIELD COMPARISON ==========")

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

field_variation_same = (
    remaining_duplicates.groupby("order_id")[compare_columns]
    .nunique(dropna=False)
)

print("\n1. Order IDs with differences in each field:")

for column in compare_columns:
    different = (field_variation_same[column] > 1).sum()
    print(f"{column}: {different}")

all_match_same = (field_variation_same == 1).all(axis=1)

print("\n2. IDs where all fields match:")
print(all_match_same.sum())

print("\n3. IDs where at least one field differs:")
print((~all_match_same).sum())








print("\n========== TEST ORDER INVESTIGATION ==========")

print("\n1. Test vs non-test records:")
print(orders["is_test"].value_counts(dropna=False))

print("\n2. Test orders by status:")
print(
    orders[orders["is_test"] == True]["status"].value_counts()
)

print("\n3. Test orders by source system:")
print(
    orders[orders["is_test"] == True]["source_system"].value_counts()
)

print("\n4. Test order financial summary:")
print(
    orders[orders["is_test"] == True][
        ["gmv", "discount", "delivery_fee"]
    ].describe()
)

print("\n5. Sample test orders:")
print(
    orders[orders["is_test"] == True].head(10).to_string(index=False)
)









print("\n========== ID & RELATIONSHIP VALIDATION ==========")

# 1. Customer ID validation
print("\n1. Orders with unknown customer IDs:")
print(
    (~orders["customer_id"].isin(customers["customer_id"])).sum()
)

# 2. Store ID validation
print("\n2. Orders with unknown store IDs:")
print(
    (~orders["store_id"].isin(stores["store_id"])).sum()
)

# 3. Rider ID validation
print("\n3. Orders with unknown rider IDs:")
print(
    (~orders["rider_id"].isin(riders["rider_id"])).sum()
)

# 4. Customer experiment assignment validation
print("\n4. Customers missing experiment assignment:")
print(
    (~customers["customer_id"].isin(experiment["customer_id"])).sum()
)

# 5. Duplicate IDs in master tables
print("\n5. Duplicate customer IDs:")
print(customers["customer_id"].duplicated().sum())

print("\n6. Duplicate experiment customer IDs:")
print(experiment["customer_id"].duplicated().sum())

print("\n7. Duplicate store IDs:")
print(stores["store_id"].duplicated().sum())

print("\n8. Duplicate rider IDs:")
print(riders["rider_id"].duplicated().sum())

# 6. Experiment group distribution
print("\n9. Experiment group distribution:")
print(experiment["experiment_group"].value_counts())

# 7. City mismatch between orders and store master
print("\n10. Order city vs store city mismatch:")

city_map = {
    "Bengaluru": "Bengaluru",
    "bengaluru": "Bengaluru",
    "Bangalore": "Bengaluru",
    "BLR": "Bengaluru",
    "Mumbai": "Mumbai",
    "mumbai": "Mumbai",
    "Bombay": "Mumbai",
    "Gurugram": "Gurugram",
    "gurugram": "Gurugram",
    "Gurgaon": "Gurugram",
    "Hyderabad": "Hyderabad",
    "hyderabad": "Hyderabad",
    "Hyd": "Hyderabad"
}

check = orders.copy()
check["city_standard"] = check["city"].map(city_map)

check = check.merge(
    stores[["store_id", "city"]].rename(
        columns={"city": "store_city"}
    ),
    on="store_id",
    how="left"
)

print(
    (check["city_standard"] != check["store_city"]).sum()
)








# print("\n========== CITY-STORE MISMATCH INVESTIGATION ==========")

# # Standardize order city
# check = orders.copy()
# check["city_standard"] = check["city"].map(city_map)

# # Attach store master city
# check = check.merge(
#     stores[["store_id", "city"]].rename(
#         columns={"city": "store_city"}
#     ),
#     on="store_id",
#     how="left"
# )

# # Mismatch records
# mismatch = check[
#     check["city_standard"] != check["store_city"]
# ].copy()

# print("\n1. Total mismatch rows:")
# print(len(mismatch))

# print("\n2. Mismatch by city combination:")
# print(
#     mismatch.groupby(
#         ["city_standard", "store_city"]
#     ).size().sort_values(ascending=False)
# )

# print("\n3. Mismatch by test/non-test:")
# print(mismatch["is_test"].value_counts())

# print("\n4. Mismatch by status:")
# print(mismatch["status"].value_counts())

# print("\n5. Sample mismatch records:")
# print(
#     mismatch[
#         [
#             "order_id", "city", "city_standard",
#             "store_city", "store_id", "is_test"
#         ]
#     ].head(20).to_string(index=False)
# )





print("\n========== CITY-STORE MISMATCH INVESTIGATION ==========")

check = orders.copy()

# Normalize city spelling before mapping
city_map_clean = {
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

check["city_standard"] = (
    check["city"]
    .str.strip()
    .str.lower()
    .map(city_map_clean)
)

# Attach store master city
check = check.merge(
    stores[["store_id", "city"]].rename(
        columns={"city": "store_city"}
    ),
    on="store_id",
    how="left"
)

# Identify actual mismatches
mismatch = check[
    check["city_standard"] != check["store_city"]
].copy()

print("\n1. Total mismatch rows:")
print(len(mismatch))

print("\n2. Mismatch by city combination:")
print(
    mismatch.groupby(
        ["city_standard", "store_city"],
        dropna=False
    ).size().sort_values(ascending=False)
)

print("\n3. Unmapped city values:")
print(
    check.loc[
        check["city_standard"].isna(),
        "city"
    ].value_counts()
)

print("\n4. Mismatch by test/non-test:")
print(mismatch["is_test"].value_counts())

print("\n5. Sample mismatch records:")
print(
    mismatch[
        [
            "order_id", "city", "city_standard",
            "store_city", "store_id", "is_test"
        ]
    ].head(20).to_string(index=False)
)








print("\n========== FINANCIAL DATA QUALITY CHECK ==========")

financial_columns = ["gmv", "discount", "delivery_fee"]

# 1. Summary statistics
print("\n1. Financial column summary:")
print(orders[financial_columns].describe().round(2))

# 2. Negative values
print("\n2. Negative value counts:")
for col in financial_columns:
    print(f"{col}: {(orders[col] < 0).sum()}")

# 3. Zero values
print("\n3. Zero value counts:")
for col in financial_columns:
    print(f"{col}: {(orders[col] == 0).sum()}")

# 4. Discount greater than GMV
discount_exceeds_gmv = orders[
    orders["discount"] > orders["gmv"]
]

print("\n4. Discount greater than GMV:")
print("Count:", len(discount_exceeds_gmv))

# 5. Financial values by order status
print("\n5. Financial summary by status:")
print(
    orders.groupby("status")[financial_columns]
    .agg(["count", "sum", "min", "max"])
    .round(2)
)

# 6. Sample suspicious records
suspicious = orders[
    (orders["gmv"] < 0) |
    (orders["discount"] < 0) |
    (orders["delivery_fee"] < 0) |
    (orders["discount"] > orders["gmv"])
]

print("\n6. Sample suspicious records:")
print(
    suspicious[
        [
            "order_id", "status", "gmv",
            "discount", "delivery_fee", "is_test"
        ]
    ].head(20).to_string(index=False)
)










print("\n========== DISCOUNT VALIDATION INVESTIGATION ==========")

# Only positive GMV records where discount exceeds GMV
suspicious_discount = orders[
    (orders["gmv"] > 0) &
    (orders["discount"] > orders["gmv"])
].copy()

print("\n1. Positive GMV records with discount > GMV:")
print(len(suspicious_discount))

print("\n2. Status distribution:")
print(suspicious_discount["status"].value_counts())

print("\n3. Test vs non-test:")
print(suspicious_discount["is_test"].value_counts())

print("\n4. Source system distribution:")
print(suspicious_discount["source_system"].value_counts())

print("\n5. Experiment-related customer IDs:")
print(
    suspicious_discount["customer_id"]
    .isin(experiment["customer_id"]).value_counts()
)

print("\n6. Sample suspicious records:")
print(
    suspicious_discount[
        [
            "order_id", "customer_id", "gmv",
            "discount", "delivery_fee", "promo_code",
            "status", "is_test", "source_system"
        ]
    ].head(20).to_string(index=False)
)









print("\n========== DELIVERY TIME VALIDATION ==========")

delivered_orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["is_test"] == False)
].copy()

print("\n1. Delivered non-test orders:")
print(len(delivered_orders))

print("\n2. Promised minutes summary:")
print(delivered_orders["promised_minutes"].describe())

print("\n3. Actual delivered minutes summary:")
print(delivered_orders["delivered_minutes"].describe())

print("\n4. Invalid promised time (zero or negative):")
print(
    (delivered_orders["promised_minutes"] <= 0).sum()
)

print("\n5. Invalid actual delivery time (zero or negative):")
print(
    (delivered_orders["delivered_minutes"] <= 0).sum()
)

print("\n6. Orders delivered after promised time:")
late_orders = delivered_orders[
    delivered_orders["delivered_minutes"] >
    delivered_orders["promised_minutes"]
]
print(len(late_orders))

print("\n7. Delivery time greater than 60 minutes:")
print(
    (delivered_orders["delivered_minutes"] > 60).sum()
)

print("\n8. Sample invalid delivery records:")
invalid_delivery = delivered_orders[
    (delivered_orders["promised_minutes"] <= 0) |
    (delivered_orders["delivered_minutes"] <= 0)
]

print(
    invalid_delivery[
        [
            "order_id", "promised_minutes",
            "delivered_minutes", "city", "source_system"
        ]
    ].head(15).to_string(index=False)
)








print("\n========== TIMESTAMP VALIDATION ==========")

# App timestamps are already in IST (without timezone)
app_dates = pd.to_datetime(
    orders.loc[orders["source_system"] == "app", "created_at"],
    errors="coerce"
)

# Legacy POS timestamps are in UTC
legacy_dates = pd.to_datetime(
    orders.loc[orders["source_system"] == "legacy_pos", "created_at"],
    utc=True,
    errors="coerce"
).dt.tz_convert("Asia/Kolkata")

print("\n1. App invalid timestamps:")
print(app_dates.isna().sum())

print("\n2. Legacy POS invalid timestamps:")
print(legacy_dates.isna().sum())

# Convert both sources into comparable IST timestamps
all_dates = pd.concat([
    app_dates.dt.tz_localize("Asia/Kolkata"),
    legacy_dates
])

print("\n3. Overall valid timestamps:")
print(all_dates.notna().sum())

print("\n4. Earliest timestamp (IST):")
print(all_dates.min())

print("\n5. Latest timestamp (IST):")
print(all_dates.max())

print("\n6. Records by year-month:")
print(
    all_dates.dt.strftime("%Y-%m")
    .value_counts()
    .sort_index()
)








print("\n========== REFUND AMOUNT VALIDATION ==========")

refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

original_orders = orders[
    orders["status"] != "REFUNDED"
][["order_id", "gmv"]].drop_duplicates(
    subset="order_id"
)

refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

refund_check = refunds.merge(
    original_orders,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original")
)

refund_check["amount_difference"] = (
    refund_check["gmv_refund"] +
    refund_check["gmv_original"]
)

print("\n1. Total refund records:")
print(len(refund_check))

print("\n2. Refunds with missing original GMV:")
print(refund_check["gmv_original"].isna().sum())

print("\n3. Exact full refunds:")
print(
    (refund_check["amount_difference"].abs() < 0.01).sum()
)

print("\n4. Partial or different amount refunds:")
print(
    (refund_check["amount_difference"].abs() >= 0.01).sum()
)

print("\n5. Sample refund comparison:")
print(
    refund_check[
        [
            "order_id_refund",
            "gmv_refund",
            "gmv_original",
            "amount_difference"
        ]
    ].head(10)
)








print("\n========== REFUND CONSISTENCY CHECK ==========")

originals = orders[
    orders["status"] != "REFUNDED"
][
    ["order_id", "customer_id", "store_id", "gmv"]
].drop_duplicates(subset="order_id")

refunds_check = orders[
    orders["status"] == "REFUNDED"
].copy()

refunds_check["original_order_id"] = (
    refunds_check["order_id"].str.replace(
        r"-R$", "", regex=True
    )
)

refunds_check = refunds_check.merge(
    originals,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original")
)

print("\n1. Refund amount greater than original GMV:")
print(
    (
        refunds_check["gmv_refund"].abs() >
        refunds_check["gmv_original"]
    ).sum()
)

print("\n2. Customer ID mismatch:")
print(
    (
        refunds_check["customer_id_refund"] !=
        refunds_check["customer_id_original"]
    ).sum()
)

print("\n3. Store ID mismatch:")
print(
    (
        refunds_check["store_id_refund"] !=
        refunds_check["store_id_original"]
    ).sum()
)

print("\n4. Refund amount as percentage of original GMV:")
print(
    (
        refunds_check["gmv_refund"].abs() /
        refunds_check["gmv_original"] * 100
    ).describe()
)









print("\n========== EXPERIMENT TIMING CHECK ==========")

# Convert assignment date
experiment_check = experiment.copy()
experiment_check["assigned_at"] = pd.to_datetime(
    experiment_check["assigned_at"],
    errors="coerce"
)

print("\n1. Assignment date range:")
print(experiment_check["assigned_at"].min())
print(experiment_check["assigned_at"].max())

print("\n2. Assignment date distribution:")
print(experiment_check["assigned_at"].value_counts().sort_index())

# Merge experiment assignment with orders
experiment_orders = orders.merge(
    experiment_check[
        ["customer_id", "experiment_group", "assigned_at"]
    ],
    on="customer_id",
    how="inner"
)

# Convert order timestamps to IST
app_mask = experiment_orders["source_system"] == "app"
legacy_mask = experiment_orders["source_system"] == "legacy_pos"

app_time = pd.to_datetime(
    experiment_orders.loc[app_mask, "created_at"]
).dt.tz_localize("Asia/Kolkata")

legacy_time = pd.to_datetime(
    experiment_orders.loc[legacy_mask, "created_at"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

# Store timestamps as strings to avoid timezone dtype conflict
experiment_orders["order_time_ist"] = ""

experiment_orders.loc[app_mask, "order_time_ist"] = (
    app_time.astype(str)
)

experiment_orders.loc[legacy_mask, "order_time_ist"] = (
    legacy_time.astype(str)
)

# Extract IST order date
experiment_orders["order_date_ist"] = pd.to_datetime(
    experiment_orders["order_time_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata").dt.date

experiment_orders["assigned_date"] = (
    experiment_orders["assigned_at"].dt.date
)

before_assignment = (
    experiment_orders["order_date_ist"] <
    experiment_orders["assigned_date"]
)

on_assignment_date = (
    experiment_orders["order_date_ist"] ==
    experiment_orders["assigned_date"]
)

after_assignment = (
    experiment_orders["order_date_ist"] >
    experiment_orders["assigned_date"]
)

print("\n3. Orders relative to assignment date:")
print("Before assignment:", before_assignment.sum())
print("On assignment date:", on_assignment_date.sum())
print("After assignment:", after_assignment.sum())

print("\n4. Orders by experiment group:")
print(
    experiment_orders.groupby("experiment_group").size()
)







print("\n========== EXPERIMENT RANDOMIZATION CHECK ==========")

experiment_balance = experiment.merge(
    customers,
    on="customer_id",
    how="left"
)

print("\n1. Customer count by experiment group:")
print(
    experiment_balance.groupby(
        "experiment_group"
    )["customer_id"].nunique()
)

print("\n2. City distribution by experiment group:")
print(
    pd.crosstab(
        experiment_balance["city"],
        experiment_balance["experiment_group"],
        margins=True
    )
)

print("\n3. City percentage distribution:")
print(
    pd.crosstab(
        experiment_balance["city"],
        experiment_balance["experiment_group"],
        normalize="columns"
    ).round(4) * 100
)








print("\n========== NIGHT STORE & RIDER COST CHECK ==========")

print("\n1. Night-enabled store count:")
print(stores["night_enabled"].value_counts())

print("\n2. Night-enabled stores by city:")
print(
    stores.groupby("city")["night_enabled"]
    .agg(
        total_stores="count",
        night_enabled="sum"
    )
)

print("\n3. Rider cost by hour:")
print(
    rider_cost.sort_values("hour").to_string(index=False)
)

print("\n4. Rider cost summary:")
print(
    rider_cost["rider_cost_per_order"].describe()
)

print("\n5. Stores with night enabled:")
print(
    stores[stores["night_enabled"] == True]
    .sort_values(["city", "store_id"])
    .to_string(index=False)
)
























































































































































































