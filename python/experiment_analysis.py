# STEP 0: Imports and file paths

import pandas as pd
import json
from pathlib import Path

DATA_PATH = Path("data/raw")
CLEAN_PATH = Path("data/cleaned")

# Load cleaned orders
orders = pd.read_csv(
    CLEAN_PATH / "cleaned_orders.csv"
)

# Load experiment assignment
experiment = pd.read_csv(
    DATA_PATH / "experiment_assignment.csv"
)

# Load stores
stores = pd.read_csv(
    DATA_PATH / "stores.csv"
)

# Load rider cost
rider_cost = pd.read_csv(
    DATA_PATH / "cost_rider_by_hour.csv"
)

# Load cost assumptions
with open(DATA_PATH / "cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

print("\n========== EXPERIMENT DATA OVERVIEW ==========")

print("Orders shape:", orders.shape)
print("Experiment shape:", experiment.shape)

print("\nExperiment columns:")
print(experiment.columns.tolist())

print("\nExperiment group distribution:")
print(experiment["experiment_group"].value_counts())

print("\nAssignment dates:")
print(experiment["assigned_at"].value_counts())

print("\nMissing values:")
print(experiment.isnull().sum()) 





# STEP 2: Join orders with experiment assignment

print("\n========== EXPERIMENT ORDER JOIN ==========")

experiment["assigned_at"] = pd.to_datetime(
    experiment["assigned_at"]
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

experiment_orders = orders.merge(
    experiment,
    on="customer_id",
    how="left",
    validate="many_to_one"
)

print("Total cleaned orders:", len(orders))
print("Orders after join:", len(experiment_orders))

print("\nMissing experiment assignment:")
print(experiment_orders["experiment_group"].isna().sum())

# Separate orders by assignment date
experiment_orders["period"] = "before_assignment"

experiment_orders.loc[
    experiment_orders["created_at_ist"].dt.date
    == pd.Timestamp("2026-09-28").date(),
    "period"
] = "assignment_day"

experiment_orders.loc[
    experiment_orders["created_at_ist"].dt.date
    > pd.Timestamp("2026-09-28").date(),
    "period"
] = "after_assignment"

print("\nOrders by period:")
print(experiment_orders["period"].value_counts())

print("\nOrders by experiment group:")
print(
    experiment_orders.groupby(
        ["period", "experiment_group"]
    ).size().unstack(fill_value=0)
)










# STEP 3: Post-assignment customer-level metrics

print("\n========== CUSTOMER-LEVEL EXPERIMENT METRICS ==========")

# 1. Keep only post-assignment orders
post_orders = experiment_orders[
    experiment_orders["period"] == "after_assignment"
].copy()

# 2. Calculate customer-level order metrics
customer_metrics = (
    post_orders
    .groupby(["customer_id", "experiment_group"])
    .agg(
        total_orders=("order_id", "count"),
        total_gmv=("gmv", "sum")
    )
    .reset_index()
)

# 3. Keep only delivered orders for AOV
post_delivered = post_orders[
    post_orders["status"] == "DELIVERED"
].copy()

# 4. Calculate delivered-order financial metrics
financial_metrics = (
    post_delivered
    .groupby("customer_id")
    .agg(
        delivered_orders=("order_id", "count"),
        delivered_gmv=("gmv", "sum")
    )
    .reset_index()
)

# 5. Merge customer and delivered-order metrics
customer_metrics = customer_metrics.merge(
    financial_metrics,
    on="customer_id",
    how="left"
)

# 6. Fill zero for customers without delivered orders
customer_metrics[
    ["delivered_orders", "delivered_gmv"]
] = customer_metrics[
    ["delivered_orders", "delivered_gmv"]
].fillna(0)

# 7. Include ALL assigned customers
# Even customers who placed zero post-assignment orders

all_customers = experiment[
    ["customer_id", "experiment_group"]
].merge(
    customer_metrics,
    on=["customer_id", "experiment_group"],
    how="left"
)

# 8. Fill zero values for non-ordering customers
metric_columns = [
    "total_orders",
    "total_gmv",
    "delivered_orders",
    "delivered_gmv"
]

all_customers[metric_columns] = (
    all_customers[metric_columns].fillna(0)
)

# 9. Group-level experiment summary
summary = (
    all_customers
    .groupby("experiment_group")
    .agg(
        assigned_customers=("customer_id", "count"),

        ordering_customers=(
            "total_orders",
            lambda x: (x > 0).sum()
        ),

        total_orders=("total_orders", "sum"),

        total_gmv=("total_gmv", "sum"),

        delivered_orders=("delivered_orders", "sum"),

        delivered_gmv=("delivered_gmv", "sum")
    )
)

# 10. Calculate conversion rate
summary["conversion_rate_pct"] = (
    summary["ordering_customers"]
    / summary["assigned_customers"] * 100
)

# 11. Calculate orders per assigned customer
summary["orders_per_customer"] = (
    summary["total_orders"]
    / summary["assigned_customers"]
)

# 12. Calculate AOV using delivered orders only
summary["aov"] = (
    summary["delivered_gmv"]
    / summary["delivered_orders"]
)

# 13. Display final results
print("\nExperiment Group Comparison:")

print(summary.round(2))

print("\nCustomer-level validation:")
print("Total assigned customers:", len(all_customers))
print(
    "Duplicate customers:",
    all_customers["customer_id"].duplicated().sum()
)
print(
    "Customers in each group:"
)
print(all_customers["experiment_group"].value_counts())









# STEP 4: Statistical Significance Tests

import numpy as np
from scipy import stats
from math import sqrt, erfc

# Only orders after experiment assignment
post_orders = experiment_orders[
    experiment_orders["period"] == "after_assignment"
].copy()

# Count orders per customer
customer_orders = (
    post_orders.groupby("customer_id")
    .agg(
        total_orders=("order_id", "count"),
        total_gmv=("gmv", "sum")
    )
    .reset_index()
)

# Include customers who placed zero orders
test_data = experiment[
    ["customer_id", "experiment_group"]
].merge(
    customer_orders,
    on="customer_id",
    how="left"
)

test_data[["total_orders", "total_gmv"]] = (
    test_data[["total_orders", "total_gmv"]].fillna(0)
)

# Customer-level conversion
test_data["converted"] = (
    test_data["total_orders"] > 0
).astype(int)

# # Customer-level average order value
# test_data["customer_aov"] = np.where(
#     test_data["total_orders"] > 0,
#     test_data["total_gmv"] / test_data["total_orders"],
#     0
# )

# Delivered-order AOV at customer level

delivered_customer_metrics = (
    post_orders[
        post_orders["status"] == "DELIVERED"
    ]
    .groupby("customer_id")
    .agg(
        delivered_orders=("order_id", "count"),
        delivered_gmv=("gmv", "sum")
    )
    .reset_index()
)

test_data = test_data.merge(
    delivered_customer_metrics,
    on="customer_id",
    how="left"
)

test_data[
    ["delivered_orders", "delivered_gmv"]
] = test_data[
    ["delivered_orders", "delivered_gmv"]
].fillna(0)

test_data["customer_aov"] = np.where(
    test_data["delivered_orders"] > 0,
    test_data["delivered_gmv"] / test_data["delivered_orders"],
    0
)



control = test_data[
    test_data["experiment_group"] == "control"
]

treatment = test_data[
    test_data["experiment_group"] == "free_delivery"
]

# 1. Conversion rate: two-proportion z-test
p1 = control["converted"].mean()
p2 = treatment["converted"].mean()

n1 = len(control)
n2 = len(treatment)

pooled_p = (
    control["converted"].sum() +
    treatment["converted"].sum()
) / (n1 + n2)

se = sqrt(pooled_p * (1 - pooled_p) * (1/n1 + 1/n2))

z_score = (p2 - p1) / se
p_value_conversion = erfc(abs(z_score) / sqrt(2))

# 2. Orders per customer: Welch's t-test
orders_test = stats.ttest_ind(
    treatment["total_orders"],
    control["total_orders"],
    equal_var=False
)

# # 3. Customer-level AOV: Welch's t-test
# aov_test = stats.ttest_ind(
#     treatment["customer_aov"],
#     control["customer_aov"],
#     equal_var=False
# )

# 3. Customer-level AOV: Welch's t-test
# Include only customers with at least one delivered order

control_aov = control.loc[
    control["delivered_orders"] > 0,
    "customer_aov"
]

treatment_aov = treatment.loc[
    treatment["delivered_orders"] > 0,
    "customer_aov"
]

aov_test = stats.ttest_ind(
    treatment_aov,
    control_aov,
    equal_var=False
)


print("\n========== STATISTICAL SIGNIFICANCE ==========")

print("\n1. CONVERSION RATE")
print(f"Control: {p1 * 100:.2f}%")
print(f"Free delivery: {p2 * 100:.2f}%")
print(f"Z-score: {z_score:.4f}")
print(f"P-value: {p_value_conversion:.4f}")

print("\n2. ORDERS PER CUSTOMER")
print(f"Control: {control['total_orders'].mean():.4f}")
print(f"Free delivery: {treatment['total_orders'].mean():.4f}")
print(f"P-value: {orders_test.pvalue:.4f}")

print("\n3. CUSTOMER-LEVEL AOV")
print(f"Control: ₹{control_aov.mean():.2f}")
print(f"Free delivery: ₹{treatment_aov.mean():.2f}")
print(f"P-value: {aov_test.pvalue:.4f}")

print("\nSignificance rule: p-value < 0.05")











# STEP 5: 95% Confidence Intervals

print("\n========== 95% CONFIDENCE INTERVALS ==========")

def calculate_ci(treatment_values, control_values):

    treatment_mean = treatment_values.mean()
    control_mean = control_values.mean()

    difference = treatment_mean - control_mean

    treatment_se = (
        treatment_values.std(ddof=1)
        / np.sqrt(len(treatment_values))
    )

    control_se = (
        control_values.std(ddof=1)
        / np.sqrt(len(control_values))
    )

    standard_error = np.sqrt(
        treatment_se**2 + control_se**2
    )

    degrees_freedom = (
        (treatment_se**2 + control_se**2)**2
        /
        (
            treatment_se**4 / (len(treatment_values)-1)
            +
            control_se**4 / (len(control_values)-1)
        )
    )

    critical_value = stats.t.ppf(
        0.975,
        degrees_freedom
    )

    lower = difference - critical_value * standard_error
    upper = difference + critical_value * standard_error

    return difference, lower, upper


# 1. Orders per customer
orders_ci = calculate_ci(
    treatment["total_orders"],
    control["total_orders"]
)

# 2. Customer-level AOV
aov_ci = calculate_ci(
    treatment_aov,
    control_aov
)

print("\n1. ORDERS PER CUSTOMER")
print(f"Difference: {orders_ci[0]:.4f}")
print(f"95% CI: ({orders_ci[1]:.4f}, {orders_ci[2]:.4f})")

print("\n2. CUSTOMER-LEVEL AOV")
print(f"Difference: ₹{aov_ci[0]:.2f}")
print(f"95% CI: (₹{aov_ci[1]:.2f}, ₹{aov_ci[2]:.2f})")

# 3. Conversion rate confidence interval

conversion_ci = calculate_ci(
    treatment["converted"],
    control["converted"]
)

print("\n3. CONVERSION RATE")
print(f"Difference: {conversion_ci[0] * 100:.2f} percentage points")
print(
    f"95% CI: "
    f"({conversion_ci[1] * 100:.2f}, "
    f"{conversion_ci[2] * 100:.2f}) percentage points"
)










# STEP 6: Weekly Novelty Effect Analysis

print("\n========== WEEKLY NOVELTY EFFECT ANALYSIS ==========")

# 1. Keep only post-assignment orders
weekly_orders = experiment_orders[
    experiment_orders["period"] == "after_assignment"
].copy()

# 2. Create week start date (Monday)

# Remove timezone information first
weekly_orders["created_at_ist"] = (
    weekly_orders["created_at_ist"].dt.tz_localize(None)
)

# Then calculate week start date
weekly_orders["week_start"] = (
    weekly_orders["created_at_ist"]
    .dt.to_period("W-SUN")
    .dt.start_time
)

# 3. Count orders per customer per week
weekly_customer = (
    weekly_orders
    .groupby(
        ["customer_id", "experiment_group", "week_start"]
    )
    .agg(
        weekly_orders=("order_id", "count")
    )
    .reset_index()
)

# 4. Create all customer-week combinations
weeks = sorted(weekly_orders["week_start"].unique())

all_customer_weeks = experiment[
    ["customer_id", "experiment_group"]
].merge(
    pd.DataFrame({"week_start": weeks}),
    how="cross"
)

# 5. Merge actual weekly orders
all_customer_weeks = all_customer_weeks.merge(
    weekly_customer,
    on=["customer_id", "experiment_group", "week_start"],
    how="left"
)

# 6. Fill zero-order customers
all_customer_weeks["weekly_orders"] = (
    all_customer_weeks["weekly_orders"].fillna(0)
)

# 7. Calculate weekly group metrics
weekly_summary = (
    all_customer_weeks
    .groupby(["week_start", "experiment_group"])
    .agg(
        assigned_customers=("customer_id", "count"),
        total_orders=("weekly_orders", "sum"),
        orders_per_customer=("weekly_orders", "mean")
    )
    .reset_index()
)

# 8. Compare control and free delivery
weekly_comparison = weekly_summary.pivot(
    index="week_start",
    columns="experiment_group",
    values="orders_per_customer"
)

weekly_comparison["difference"] = (
    weekly_comparison["free_delivery"]
    - weekly_comparison["control"]
)

print("\nWeekly Orders Per Customer:")
print(weekly_comparison.round(4))

print("\nWeekly Customer Counts:")
print(
    weekly_summary[
        ["week_start", "experiment_group", "assigned_customers"]
    ].drop_duplicates().to_string(index=False)
)







# STEP 7: Weekly Statistical Significance

print("\n========== WEEKLY STATISTICAL TESTS ==========")

weekly_test_results = []

for week in weeks:

    week_data = all_customer_weeks[
        all_customer_weeks["week_start"] == week
    ]

    control_week = week_data.loc[
        week_data["experiment_group"] == "control",
        "weekly_orders"
    ]

    treatment_week = week_data.loc[
        week_data["experiment_group"] == "free_delivery",
        "weekly_orders"
    ]

    test = stats.ttest_ind(
        treatment_week,
        control_week,
        equal_var=False
    )

    difference = (
        treatment_week.mean() - control_week.mean()
    )

    weekly_test_results.append({
        "week_start": week,
        "control_orders_per_customer": control_week.mean(),
        "free_delivery_orders_per_customer": treatment_week.mean(),
        "difference": difference,
        "p_value": test.pvalue,
        "significant": test.pvalue < 0.05
    })

    weekly_tests = pd.DataFrame(weekly_test_results)

    weekly_tests_display = weekly_tests.copy()

    numeric_columns = weekly_tests_display.select_dtypes(
        include="number"
    ).columns

    weekly_tests_display[numeric_columns] = (
        weekly_tests_display[numeric_columns].round(4)
    )

    print(weekly_tests_display.to_string(index=False))









# ==========================================
# STEP 8: DELIVERY FEE IMPLEMENTATION CHECK
# ==========================================

print("\n========== DELIVERY FEE CHECK ==========")

post_orders = experiment_orders[
    experiment_orders["period"] == "after_assignment"
].copy()

# Delivered orders only
delivered_post = post_orders[
    post_orders["status"] == "DELIVERED"
].copy()

# Compare delivery fee by experiment group
delivery_fee_summary = delivered_post.groupby(
    "experiment_group"
).agg(
    delivered_orders=("order_id", "count"),
    total_delivery_fee=("delivery_fee", "sum"),
    average_delivery_fee=("delivery_fee", "mean"),
    zero_fee_orders=("delivery_fee", lambda x: (x == 0).sum())
)

delivery_fee_summary["zero_fee_pct"] = (
    delivery_fee_summary["zero_fee_orders"]
    / delivery_fee_summary["delivered_orders"] * 100
)

print("\nDelivery Fee by Experiment Group:")
print(delivery_fee_summary.round(2))

# Compare order status distribution
print("\nOrder Status by Experiment Group:")
print(
    post_orders.groupby(
        ["experiment_group", "status"]
    ).size().unstack(fill_value=0)
)














































































































