import pandas as pd
import json
from pathlib import Path

# Project paths
DATA_PATH = Path("data/raw")
CLEAN_PATH = Path("data/cleaned")

# Load cleaned orders
orders = pd.read_csv(
    CLEAN_PATH / "cleaned_orders.csv"
)

# Load supporting datasets
stores = pd.read_csv(DATA_PATH / "stores.csv")
rider_cost = pd.read_csv(DATA_PATH / "cost_rider_by_hour.csv")

# Load cost assumptions
with open(DATA_PATH / "cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

print("Financial analysis datasets loaded!")

print("\nOrders:", orders.shape)
print("Stores:", stores.shape)
print("Rider Cost:", rider_cost.shape)

print("\nCost assumptions:")
print(cost_sheet)

print("\nRider cost by hour:")
print(rider_cost) 







# STEP 2: Extract IST hour and date

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

orders["order_hour"] = orders["created_at_ist"].dt.hour

orders["order_date"] = (
    orders["created_at_ist"].dt.date
)

# Identify night orders: 00:00 to 03:59 IST
orders["is_night"] = orders["order_hour"].between(0, 3)

print("\n========== NIGHT ORDER IDENTIFICATION ==========")

print("\nOrders by hour:")
print(orders["order_hour"].value_counts().sort_index())

print("\nNight vs non-night orders:")
print(orders["is_night"].value_counts())

print("\nNight order percentage:")
print(
    round(orders["is_night"].mean() * 100, 2),
    "%"
)

print("\nNight orders by city:")
print(
    orders[orders["is_night"]]
    .groupby("city")
    .size()
)










# STEP 3: Attach rider cost to every order

rider_cost_map = rider_cost.set_index(
    "hour"
)["rider_cost_per_order"]

orders["rider_cost"] = orders["order_hour"].map(
    rider_cost_map
)

print("\n========== RIDER COST VALIDATION ==========")

print("Orders with missing rider cost:",
      orders["rider_cost"].isna().sum())

print("\nRider cost distribution:")
print(orders["rider_cost"].value_counts().sort_index())

print("\nNight order rider cost:")
print(
    orders[orders["is_night"]]["rider_cost"]
    .value_counts()
    .sort_index()
)

print("\nAverage rider cost per order:")
print(round(orders["rider_cost"].mean(), 2))








# STEP 4: Add packaging cost

orders["packaging_cost"] = cost_sheet[
    "packaging_cost_per_order"
]

print("\n========== PACKAGING COST ==========")

print("Packaging cost per order:",
      orders["packaging_cost"].iloc[0])

print("Total packaging cost:",
      round(orders["packaging_cost"].sum(), 2))

print("\nNight orders packaging cost:",
      round(
          orders.loc[orders["is_night"], "packaging_cost"].sum(),
          2
      ))









# # STEP 5: Allocate night store overhead

# print("\n========== NIGHT STORE COST ALLOCATION ==========")

# # Add night-enabled information to orders
# orders = orders.merge(
#     stores[["store_id", "night_enabled"]],
#     on="store_id",
#     how="left"
# )

# # Select night orders from night-enabled stores
# night_store_orders = orders[
#     (orders["is_night"]) &
#     (orders["night_enabled"] == True)
# ].copy()

# # Count orders per store per night
# store_night_counts = (
#     night_store_orders
#     .groupby(["store_id", "order_date"])
#     .size()
#     .reset_index(name="night_order_count")
# )

# # Calculate overhead per order
# store_night_counts["store_cost_per_order"] = (
#     cost_sheet["night_store_cost_per_store_per_night_inr"]
#     / store_night_counts["night_order_count"]
# )

# # Merge allocated cost back to night orders
# night_store_orders = night_store_orders.merge(
#     store_night_counts[
#         ["store_id", "order_date", "store_cost_per_order"]
#     ],
#     on=["store_id", "order_date"],
#     how="left"
# )

# # Initialize store cost as zero
# orders["store_cost"] = 0.0

# # Assign allocated cost to eligible night orders
# orders.loc[
#     night_store_orders.index,
#     "store_cost"
# ] = night_store_orders["store_cost_per_order"].values

# print("Night orders:", len(night_store_orders))

# print(
#     "Night-enabled stores:",
#     night_store_orders["store_id"].nunique()
# )

# print(
#     "Store-night combinations:",
#     len(store_night_counts)
# )

# print(
#     "Total allocated store cost:",
#     round(orders["store_cost"].sum(), 2)
# )

# print("\nStore cost per order summary:")
# print(orders.loc[orders["store_cost"] > 0, "store_cost"].describe())




# STEP 5: Correct night store overhead allocation

print("\n========== NIGHT STORE COST ALLOCATION ==========")

# Attach night-enabled status
orders = orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

# Eligible night orders only
eligible_mask = (
    (orders["is_night"]) &
    (orders["night_enabled"] == True)
)

night_store_orders = orders[eligible_mask].copy()

# Count orders per store per night
store_night_counts = (
    night_store_orders
    .groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="night_order_count")
)

# Allocate ₹2300 across each store-night
store_night_counts["store_cost_per_order"] = (
    cost_sheet["night_store_cost_per_store_per_night_inr"]
    / store_night_counts["night_order_count"]
)

# Create allocation lookup
allocation_map = store_night_counts.set_index(
    ["store_id", "order_date"]
)["store_cost_per_order"]

# Initialize store cost
orders["store_cost"] = 0.0

# Assign cost to correct original order rows
orders.loc[eligible_mask, "store_cost"] = [
    allocation_map.loc[(store_id, order_date)]
    for store_id, order_date in zip(
        orders.loc[eligible_mask, "store_id"],
        orders.loc[eligible_mask, "order_date"]
    )
]

print("Total night orders:", orders["is_night"].sum())
print("Eligible night orders:", eligible_mask.sum())
print("Night-enabled stores:", night_store_orders["store_id"].nunique())
print("Store-night combinations:", len(store_night_counts))

print(
    "Total allocated store cost:",
    round(orders["store_cost"].sum(), 2)
)

print(
    "Non-night orders with store cost:",
    ((~orders["is_night"]) & (orders["store_cost"] > 0)).sum()
)

print(
    "Non-enabled night orders with store cost:",
    (
        (orders["is_night"]) &
        (orders["night_enabled"] == False) &
        (orders["store_cost"] > 0)
    ).sum()
)







# STEP 6: Calculate Net Revenue and Contribution Margin

print("\n========== CONTRIBUTION MARGIN CALCULATION ==========")

# Net Revenue = 22% of (GMV - Discount) + Delivery Fee
orders["net_revenue"] = (
    cost_sheet["gross_margin_on_goods"]
    * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

# Contribution Margin = Net Revenue - Variable Costs - Store Cost
orders["contribution_margin"] = (
    orders["net_revenue"]
    - orders["rider_cost"]
    - orders["packaging_cost"]
    - orders["store_cost"]
)

print("\nTotal Net Revenue:", round(orders["net_revenue"].sum(), 2))

print(
    "Total Contribution Margin:",
    round(orders["contribution_margin"].sum(), 2)
)

print("\nContribution Margin by Status:")

print(
    orders.groupby("status")["contribution_margin"]
    .agg(["count", "sum", "mean"])
    .round(2)
)







# STEP 7: Night vs Non-night profitability
# Delivered orders only

print("\n========== NIGHT VS NON-NIGHT PROFITABILITY ==========")

delivered_orders = orders[
    orders["status"] == "DELIVERED"
].copy()

comparison = (
    delivered_orders
    .groupby("is_night")
    .agg(
        total_orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        total_net_revenue=("net_revenue", "sum"),
        total_contribution_margin=("contribution_margin", "sum"),
        avg_contribution_margin=("contribution_margin", "mean")
    )
    .round(2)
)

comparison.index = ["Non-night", "Night"]

print(comparison)





# STEP 8: Validate store-night coverage

print("\n========== STORE-NIGHT COVERAGE CHECK ==========")

night_stores = stores.loc[
    stores["night_enabled"] == True, "store_id"
].nunique()

start_date = pd.to_datetime(orders["created_at_ist"]).min().normalize()
end_date = pd.to_datetime(orders["created_at_ist"]).max().normalize()

total_calendar_nights = len(
    pd.date_range(start_date, end_date, freq="D")
)

expected_store_nights = night_stores * total_calendar_nights

actual_store_nights = (
    orders.loc[
        (orders["is_night"]) &
        (orders["night_enabled"] == True)
    ]
    .groupby(["store_id", "order_date"])
    .ngroups
)

expected_total_cost = (
    expected_store_nights
    * cost_sheet["night_store_cost_per_store_per_night_inr"]
)

print("First date:", start_date.date())
print("Last date:", end_date.date())
print("Night-enabled stores:", night_stores)
print("Calendar nights:", total_calendar_nights)
print("Expected store-night combinations:", expected_store_nights)
print("Store-night combinations with orders:", actual_store_nights)
print("Store-nights with zero orders:", expected_store_nights - actual_store_nights)
print("Expected total fixed store cost:", expected_total_cost)
print("Currently allocated store cost:", round(orders["store_cost"].sum(), 2))






# STEP 9: Corrected night profitability

print("\n========== CORRECTED NIGHT PROFITABILITY ==========")

delivered_night = orders[
    (orders["status"] == "DELIVERED") &
    (orders["is_night"])
].copy()

full_night_store_cost = (
    16 * 113 *
    cost_sheet["night_store_cost_per_store_per_night_inr"]
)

night_net_revenue = delivered_night["net_revenue"].sum()
night_rider_cost = delivered_night["rider_cost"].sum()
night_packaging_cost = delivered_night["packaging_cost"].sum()

# Store overhead already included in delivered-order margin
included_store_cost = delivered_night["store_cost"].sum()

# Corrected contribution margin:
# Remove partial allocated overhead and deduct full overhead
corrected_night_margin = (
    night_net_revenue
    - night_rider_cost
    - night_packaging_cost
    - full_night_store_cost
)

print("Delivered night orders:", len(delivered_night))
print("Night net revenue:", round(night_net_revenue, 2))
print("Night rider cost:", round(night_rider_cost, 2))
print("Night packaging cost:", round(night_packaging_cost, 2))
print("Full night store overhead:", round(full_night_store_cost, 2))
print("Store cost already included:", round(included_store_cost, 2))

print("\nCorrected total night contribution margin:",
      round(corrected_night_margin, 2))

print("Corrected margin per delivered night order:",
      round(corrected_night_margin / len(delivered_night), 2))








# STEP 10: City-wise night profitability

print("\n========== CITY-WISE NIGHT PROFITABILITY ==========")

# Delivered night orders
delivered_night = orders[
    (orders["status"] == "DELIVERED") &
    (orders["is_night"])
].copy()

# Count night-enabled stores in each city
night_store_city = (
    stores[stores["night_enabled"] == True]
    .groupby("city")["store_id"]
    .nunique()
    .reset_index(name="night_enabled_stores")
)

# Full store overhead per city
night_store_city["full_store_cost"] = (
    night_store_city["night_enabled_stores"]
    * total_calendar_nights
    * cost_sheet["night_store_cost_per_store_per_night_inr"]
)

# Calculate city-wise delivered night economics
city_analysis = (
    delivered_night
    .groupby("city")
    .agg(
        orders=("order_id", "count"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum")
    )
    .reset_index()
)

city_analysis = city_analysis.merge(
    night_store_city,
    on="city",
    how="left"
)

city_analysis["contribution_margin"] = (
    city_analysis["net_revenue"]
    - city_analysis["rider_cost"]
    - city_analysis["packaging_cost"]
    - city_analysis["full_store_cost"]
)

city_analysis["margin_per_order"] = (
    city_analysis["contribution_margin"]
    / city_analysis["orders"]
)

print(city_analysis.round(2).to_string(index=False))







# STEP 11: Hour-wise night profitability

print("\n========== HOUR-WISE NIGHT PROFITABILITY ==========")

hour_analysis = (
    delivered_night
    .groupby("order_hour")
    .agg(
        orders=("order_id", "count"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        allocated_store_cost=("store_cost", "sum")
    )
    .reset_index()
)

hour_analysis["contribution_margin_before_full_overhead"] = (
    hour_analysis["net_revenue"]
    - hour_analysis["rider_cost"]
    - hour_analysis["packaging_cost"]
    - hour_analysis["allocated_store_cost"]
)

hour_analysis["margin_per_order"] = (
    hour_analysis["contribution_margin_before_full_overhead"]
    / hour_analysis["orders"]
)

print(hour_analysis.round(2).to_string(index=False))













































































































































