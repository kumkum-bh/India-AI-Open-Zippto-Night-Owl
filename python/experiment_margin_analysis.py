import pandas as pd
import json
from scipy import stats
import numpy as np
from pathlib import Path

# File paths
DATA_PATH = Path("data/raw")
CLEAN_PATH = Path("data/cleaned")

# Load datasets
orders = pd.read_csv(CLEAN_PATH / "cleaned_orders.csv")
experiment = pd.read_csv(DATA_PATH / "experiment_assignment.csv")
stores = pd.read_csv(DATA_PATH / "stores.csv")
rider_cost = pd.read_csv(DATA_PATH / "cost_rider_by_hour.csv")

with open(DATA_PATH / "cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

# Convert timestamps
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
experiment["assigned_at"] = pd.to_datetime(experiment["assigned_at"])

# Join experiment assignment
experiment_orders = orders.merge(
    experiment,
    on="customer_id",
    how="inner"
)

# Keep post-assignment orders only
experiment_orders = experiment_orders[
    experiment_orders["created_at_ist"].dt.date
    > pd.Timestamp("2026-09-28").date()
].copy()

print("Post-assignment orders:", len(experiment_orders))
print("Experiment groups:")
print(experiment_orders["experiment_group"].value_counts())

print("\nCost assumptions:")
print(cost_sheet) 







# ==========================================
# STEP 2: REVENUE AND OPERATING COSTS
# ==========================================

# Extract hour from IST timestamp
experiment_orders["order_hour"] = (
    experiment_orders["created_at_ist"].dt.hour
)

# Map rider cost according to order hour
rider_cost_map = rider_cost.set_index(
    "hour"
)["rider_cost_per_order"]

experiment_orders["rider_cost"] = (
    experiment_orders["order_hour"].map(rider_cost_map)
)

# Packaging cost
experiment_orders["packaging_cost"] = (
    cost_sheet["packaging_cost_per_order"]
)

# Net revenue
experiment_orders["net_revenue"] = (
    cost_sheet["gross_margin_on_goods"]
    * (experiment_orders["gmv"] - experiment_orders["discount"])
    + experiment_orders["delivery_fee"]
)

# Keep delivered orders for initial unit economics
delivered = experiment_orders[
    experiment_orders["status"] == "DELIVERED"
].copy()

# Calculate contribution before store overhead
delivered["contribution_before_store"] = (
    delivered["net_revenue"]
    - delivered["rider_cost"]
    - delivered["packaging_cost"]
)

# Group comparison
margin_summary = delivered.groupby(
    "experiment_group"
).agg(
    delivered_orders=("order_id", "count"),
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    contribution=("contribution_before_store", "sum")
)

margin_summary["margin_per_order"] = (
    margin_summary["contribution"]
    / margin_summary["delivered_orders"]
)

print("\n========== EXPERIMENT UNIT ECONOMICS ==========")
print(margin_summary.round(2))










# ==========================================
# STEP 3: NIGHT STORE OVERHEAD CHECK
# ==========================================

# Identify night orders (00:00 to 03:59)
experiment_orders["is_night"] = (
    experiment_orders["order_hour"].between(0, 3)
)

night_orders = experiment_orders[
    experiment_orders["is_night"]
].copy()

# Night-enabled stores
night_stores = stores[
    stores["night_enabled"] == True
].copy()

# Analysis period
start_date = experiment_orders["created_at_ist"].min().date()
end_date = experiment_orders["created_at_ist"].max().date()

number_of_nights = (
    pd.Timestamp(end_date) - pd.Timestamp(start_date)
).days + 1

# Fixed cost assumptions
cost_per_store_night = (
    cost_sheet["night_store_cost_per_store_per_night_inr"]
)

total_fixed_store_cost = (
    len(night_stores)
    * number_of_nights
    * cost_per_store_night
)

print("\n========== NIGHT STORE OVERHEAD CHECK ==========")

print("Analysis start date:", start_date)
print("Analysis end date:", end_date)
print("Number of nights:", number_of_nights)
print("Night-enabled stores:", len(night_stores))
print("Post-assignment night orders:", len(night_orders))

print("Cost per store per night: ₹", cost_per_store_night)
print("Expected total fixed store cost: ₹", total_fixed_store_cost)

print("\nNight orders by experiment group:")
print(night_orders["experiment_group"].value_counts())

print("\nNight orders by store:")
print(
    night_orders.groupby("store_id")
    .size()
    .sort_values(ascending=False)
)







# ==========================================
# STEP 4: ALLOCATE NIGHT STORE OVERHEAD
# ==========================================

# Identify night-enabled stores
night_store_ids = stores.loc[
    stores["night_enabled"] == True,
    "store_id"
]

# Keep only night orders from night-enabled stores
eligible_night_orders = experiment_orders[
    (experiment_orders["is_night"])
    & (experiment_orders["store_id"].isin(night_store_ids))
].copy()

# Count eligible night orders by experiment group
group_night_orders = (
    eligible_night_orders.groupby("experiment_group")
    .size()
    .rename("eligible_night_orders")
)

# Calculate each group's share
group_night_orders = group_night_orders.to_frame()

group_night_orders["order_share"] = (
    group_night_orders["eligible_night_orders"]
    / group_night_orders["eligible_night_orders"].sum()
)

# Allocate full fixed store overhead
group_night_orders["allocated_store_cost"] = (
    group_night_orders["order_share"]
    * total_fixed_store_cost
)

print("\n========== STORE COST ALLOCATION ==========")
print(group_night_orders.round(4))

print(
    "\nTotal allocated cost: ₹",
    round(group_night_orders["allocated_store_cost"].sum(), 2)
)

# Adjust previous contribution summary
margin_summary["allocated_store_cost"] = (
    group_night_orders["allocated_store_cost"]
)

margin_summary["final_contribution"] = (
    margin_summary["contribution"]
    - margin_summary["allocated_store_cost"]
)

print("\n========== CONTRIBUTION AFTER STORE OVERHEAD ==========")
print(
    margin_summary[
        [
            "delivered_orders",
            "contribution",
            "allocated_store_cost",
            "final_contribution"
        ]
    ].round(2)
)










# ==========================================
# STEP 5: REFUND AND CANCELLATION IMPACT
# ==========================================

# Refund records
refunds = experiment_orders[
    experiment_orders["status"] == "REFUNDED"
].copy()

# Refund impact on net revenue
refunds["refund_impact"] = (
    cost_sheet["gross_margin_on_goods"]
    * (refunds["gmv"] - refunds["discount"])
    + refunds["delivery_fee"]
)

refund_summary = refunds.groupby("experiment_group").agg(
    refund_orders=("order_id", "count"),
    refund_gmv=("gmv", "sum"),
    refund_impact=("refund_impact", "sum")
)

print("\n========== REFUND IMPACT ==========")
print(refund_summary.round(2))

# Cancelled orders
cancelled = experiment_orders[
    experiment_orders["status"] == "CANCELLED"
]

cancelled_summary = cancelled.groupby("experiment_group").agg(
    cancelled_orders=("order_id", "count"),
    cancelled_gmv=("gmv", "sum")
)

print("\n========== CANCELLED ORDERS ==========")
print(cancelled_summary.round(2))










# ==========================================
# STEP 6: CUSTOMER-LEVEL CONTRIBUTION
# ==========================================

# 1. Delivered contribution by customer
customer_margin = delivered.groupby(
    ["customer_id", "experiment_group"]
).agg(
    delivered_contribution=("contribution_before_store", "sum"),
    delivered_orders=("order_id", "count")
).reset_index()

# 2. Refund impact by customer
customer_refunds = refunds.groupby(
    ["customer_id", "experiment_group"]
)["refund_impact"].sum().reset_index()

# 3. Eligible night orders by customer
customer_night = eligible_night_orders.groupby(
    ["customer_id", "experiment_group"]
).size().reset_index(name="night_orders")

# 4. Merge customer-level components
customer_margin = customer_margin.merge(
    customer_refunds,
    on=["customer_id", "experiment_group"],
    how="outer"
)

customer_margin = customer_margin.merge(
    customer_night,
    on=["customer_id", "experiment_group"],
    how="outer"
)

# Fill missing values
customer_margin = customer_margin.fillna(0)

# 5. Allocate store overhead to each customer
customer_margin["store_cost"] = (
    customer_margin["experiment_group"].map(
        group_night_orders["allocated_store_cost"]
    )
    * customer_margin["night_orders"]
    / customer_margin["experiment_group"].map(
        group_night_orders["eligible_night_orders"]
    )
).fillna(0)

# 6. Calculate final customer contribution
customer_margin["final_contribution"] = (
    customer_margin["delivered_contribution"]
    + customer_margin["refund_impact"]
    - customer_margin["store_cost"]
)

# 7. Include all assigned customers, even zero-order customers
customer_margin = experiment[
    ["customer_id", "experiment_group"]
].merge(
    customer_margin,
    on=["customer_id", "experiment_group"],
    how="left"
)

customer_margin = customer_margin.fillna(0)

# 8. Group comparison
customer_summary = customer_margin.groupby(
    "experiment_group"
).agg(
    assigned_customers=("customer_id", "count"),
    total_contribution=("final_contribution", "sum"),
    avg_contribution_per_customer=("final_contribution", "mean")
)

print("\n========== CUSTOMER-LEVEL PROFITABILITY ==========")
print(customer_summary.round(2))










# ==========================================
# STEP 7: PROFITABILITY SIGNIFICANCE TEST
# ==========================================

control_margin = customer_margin.loc[
    customer_margin["experiment_group"] == "control",
    "final_contribution"
].values

treatment_margin = customer_margin.loc[
    customer_margin["experiment_group"] == "free_delivery",
    "final_contribution"
].values

# Welch's t-test
test_result = stats.ttest_ind(
    treatment_margin,
    control_margin,
    equal_var=False
)

# Difference: Treatment - Control
difference = (
    treatment_margin.mean() - control_margin.mean()
)

# Standard error
se = np.sqrt(
    treatment_margin.var(ddof=1) / len(treatment_margin)
    + control_margin.var(ddof=1) / len(control_margin)
)

# Welch-Satterthwaite degrees of freedom
a = treatment_margin.var(ddof=1) / len(treatment_margin)
b = control_margin.var(ddof=1) / len(control_margin)

df = (a + b) ** 2 / (
    (a ** 2 / (len(treatment_margin) - 1))
    + (b ** 2 / (len(control_margin) - 1))
)

# 95% Confidence Interval
critical_value = stats.t.ppf(0.975, df)

lower_ci = difference - critical_value * se
upper_ci = difference + critical_value * se

print("\n========== PROFITABILITY SIGNIFICANCE TEST ==========")

print("Control contribution/customer: ₹", round(control_margin.mean(), 2))
print("Free delivery contribution/customer: ₹", round(treatment_margin.mean(), 2))

print("Difference (Free delivery - Control): ₹", round(difference, 2))
print("T-statistic:", round(test_result.statistic, 4))
print("P-value:", round(test_result.pvalue, 4))

print("95% Confidence Interval:")
print("(₹", round(lower_ci, 2), ", ₹", round(upper_ci, 2), ")")

if test_result.pvalue < 0.05:
    print("Result: Statistically significant difference")
else:
    print("Result: No statistically significant difference")








# ==========================================
# STEP 8: CORRECTED EXPERIMENT IMPACT
# ==========================================

# Exclude allocated fixed store overhead from treatment comparison
customer_margin["contribution_before_fixed_store"] = (
    customer_margin["delivered_contribution"]
    + customer_margin["refund_impact"]
)

control_values = customer_margin.loc[
    customer_margin["experiment_group"] == "control",
    "contribution_before_fixed_store"
].values

treatment_values = customer_margin.loc[
    customer_margin["experiment_group"] == "free_delivery",
    "contribution_before_fixed_store"
].values

# Welch's t-test
result = stats.ttest_ind(
    treatment_values,
    control_values,
    equal_var=False
)

difference = treatment_values.mean() - control_values.mean()

se = np.sqrt(
    treatment_values.var(ddof=1) / len(treatment_values)
    + control_values.var(ddof=1) / len(control_values)
)

a = treatment_values.var(ddof=1) / len(treatment_values)
b = control_values.var(ddof=1) / len(control_values)

df = (a + b) ** 2 / (
    a**2 / (len(control_values) - 1)
    + b**2 / (len(treatment_values) - 1)
)

critical = stats.t.ppf(0.975, df)

lower = difference - critical * se
upper = difference + critical * se

print("\n========== CORRECTED EXPERIMENT IMPACT ==========")

print("Control contribution/customer: ₹", round(control_values.mean(), 2))
print("Free delivery contribution/customer: ₹", round(treatment_values.mean(), 2))
print("Difference: ₹", round(difference, 2))
print("P-value:", result.pvalue)
print("95% CI: (₹", round(lower, 2), ", ₹", round(upper, 2), ")")


























































































