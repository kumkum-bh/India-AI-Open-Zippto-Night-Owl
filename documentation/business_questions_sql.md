Q1. Total delivered orders after cleaning — all 16 weeks 
SELECT
    COUNT(*) AS total_delivered_orders
FROM cleaned_orders
WHERE status = 'DELIVERED'; 

Expected answer: 316,981


Q2. Net GMV by city since launch, ranked
Refunds ko negative GMV ke form mein include kiya hai.
SELECT
    city,
    ROUND(SUM(gmv), 2) AS net_gmv,
    COUNT(*) AS total_records
FROM cleaned_orders
WHERE status IN ('DELIVERED', 'REFUNDED')
  AND created_at_ist >= '2026-09-28 00:00:00+05:30'
GROUP BY city
ORDER BY net_gmv DESC; 




Q3. Share of delivered orders that are night orders
SELECT
    COUNT(*) AS total_delivered_orders,
    COUNT(*) FILTER (
        WHERE EXTRACT(
            HOUR FROM (created_at_ist AT TIME ZONE 'Asia/Kolkata')
        ) < 4
    ) AS night_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE EXTRACT(
                HOUR FROM (created_at_ist AT TIME ZONE 'Asia/Kolkata')
            ) < 4
        ) / COUNT(*),
        2
    ) AS night_order_percentage
FROM cleaned_orders
WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00+05:30';

Expected answer: 16.89%




Q4. Average order value — night vs day
SELECT
    CASE
        WHEN EXTRACT(
            HOUR FROM (created_at_ist AT TIME ZONE 'Asia/Kolkata')
        ) < 4 THEN 'Night'
        ELSE 'Day'
    END AS hour_band,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS average_order_value,
    ROUND(SUM(gmv), 2) AS total_gmv
FROM cleaned_orders
WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00+05:30'
GROUP BY hour_band
ORDER BY hour_band;

Expected answers:
- Day: ₹575.30
- Night: ₹475.08





Q5. On-time delivery percentage — night vs day
On-time means delivered_minutes is less than or equal to promised_minutes.
SELECT
    CASE
        WHEN EXTRACT(
            HOUR FROM (created_at_ist AT TIME ZONE 'Asia/Kolkata')
        ) < 4 THEN 'Night'
        ELSE 'Day'
    END AS hour_band,
    COUNT(*) AS total_delivered_orders,
    COUNT(*) FILTER (
        WHERE delivered_minutes <= promised_minutes
    ) AS on_time_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE delivered_minutes <= promised_minutes
        ) / COUNT(*),
        2
    ) AS on_time_percentage
FROM cleaned_orders
WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00+05:30'
GROUP BY hour_band
ORDER BY hour_band; 

Expected answers:
- Day: 66.58%
- Night: 80.31% 







Q6. Contribution margin per order — night vs day
Business formula: Net Revenue = 22% × (GMV − Discount) + Delivery Fee

Contribution = Net Revenue − Rider Cost − Packaging Cost − Allocated Night Store Cost

Packaging cost = ₹7 per delivered order.

Night store cost = ₹2,300 per night-enabled store per night.

Fixed store cost includes nights with zero orders. 


WITH order_economics AS (
    SELECT
        CASE
            WHEN EXTRACT(
                HOUR FROM (o.created_at_ist AT TIME ZONE 'Asia/Kolkata')
            ) < 4 THEN 'Night'
            ELSE 'Day'
        END AS hour_band,

        0.22 * (o.gmv - o.discount) + o.delivery_fee AS net_revenue,
        c.rider_cost_inr AS rider_cost,
        7.0 AS packaging_cost

    FROM cleaned_orders o
    JOIN cost_rider_by_hour c
      ON EXTRACT(
          HOUR FROM (o.created_at_ist AT TIME ZONE 'Asia/Kolkata')
      )::INTEGER = c.hour

    WHERE o.status = 'DELIVERED'
      AND o.created_at_ist >= '2026-09-28 00:00:00+05:30'
      AND o.created_at_ist < '2026-11-24 00:00:00+05:30'
),
business_margin AS (
    SELECT
        hour_band,
        COUNT(*) AS total_orders,
        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost
    FROM order_economics
    GROUP BY hour_band
),
night_overhead AS (
    SELECT
        COUNT(*) * 2300.0 AS total_store_cost
    FROM stores s
    CROSS JOIN generate_series(
        DATE '2026-09-28',
        DATE '2026-11-23',
        INTERVAL '1 day'
    ) AS n(night_date)
    WHERE s.night_enabled = TRUE
)
SELECT
    b.hour_band,
    b.total_orders,
    ROUND(b.net_revenue::numeric, 2) AS net_revenue,
    ROUND(b.rider_cost::numeric, 2) AS rider_cost,
    ROUND(b.packaging_cost::numeric, 2) AS packaging_cost,

    ROUND(
        CASE
            WHEN b.hour_band = 'Night'
            THEN n.total_store_cost
            ELSE 0
        END::numeric, 2
    ) AS store_cost,

    ROUND(
        (
            b.net_revenue
            - b.rider_cost
            - b.packaging_cost
            - CASE
                WHEN b.hour_band = 'Night'
                THEN n.total_store_cost
                ELSE 0
              END
        )::numeric, 2
    ) AS total_contribution,

    ROUND(
        (
            b.net_revenue
            - b.rider_cost
            - b.packaging_cost
            - CASE
                WHEN b.hour_band = 'Night'
                THEN n.total_store_cost
                ELSE 0
              END
        )::numeric / b.total_orders,
        2
    ) AS contribution_per_order

FROM business_margin b
CROSS JOIN night_overhead n
ORDER BY b.hour_band;

Expected result:

Hour band        Contribution per order

Day              +₹97.17

Night            −₹22.78  

There are 16 night-enabled stores and 57 nights in the analysis period. Total allocated night-store cost = 16 × 57 × ₹2,300 = ₹20,97,600.









Q7. Which city has the most negative night contribution per order? 
WITH night_orders AS (
    SELECT
        o.city,
        o.store_id,
        0.22 * (o.gmv - o.discount) + o.delivery_fee AS net_revenue,
        c.rider_cost_inr AS rider_cost,
        7.0 AS packaging_cost

    FROM cleaned_orders o
    JOIN cost_rider_by_hour c
      ON EXTRACT(
          HOUR FROM (o.created_at_ist AT TIME ZONE 'Asia/Kolkata')
      )::INTEGER = c.hour

    WHERE o.status = 'DELIVERED'
      AND o.created_at_ist >= '2026-09-28 00:00:00+05:30'
      AND o.created_at_ist < '2026-11-24 00:00:00+05:30'
      AND EXTRACT(
          HOUR FROM (o.created_at_ist AT TIME ZONE 'Asia/Kolkata')
      ) < 4
),
city_overhead AS (
    SELECT
        s.city,
        COUNT(*) * 2300.0 AS total_store_cost
    FROM stores s
    CROSS JOIN generate_series(
        DATE '2026-09-28',
        DATE '2026-11-23',
        INTERVAL '1 day'
    ) AS n(night_date)
    WHERE s.night_enabled = TRUE
    GROUP BY s.city
),
city_margin AS (
    SELECT
        o.city,
        COUNT(*) AS night_orders,
        SUM(o.net_revenue) AS net_revenue,
        SUM(o.rider_cost) AS rider_cost,
        SUM(o.packaging_cost) AS packaging_cost,
        COALESCE(MAX(c.total_store_cost), 0) AS store_cost

    FROM night_orders o
    LEFT JOIN city_overhead c
      ON o.city = c.city
    GROUP BY o.city
)
SELECT
    city,
    night_orders,
    ROUND(
        (
            net_revenue
            - rider_cost
            - packaging_cost
            - store_cost
        )::numeric, 2
    ) AS total_contribution,

    ROUND(
        (
            net_revenue
            - rider_cost
            - packaging_cost
            - store_cost
        )::numeric / night_orders,
        2
    ) AS contribution_per_night_order

FROM city_margin
ORDER BY contribution_per_night_order ASC; 

Expected result: Hyderabad has the most negative night contribution at −₹53.96 per order.





Q8. Night repeat rate

A repeat night customer is a customer who placed at least two delivered night orders since launch. 

WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM cleaned_orders
    WHERE status = 'DELIVERED'
      AND created_at_ist >= '2026-09-28 00:00:00+05:30'
      AND EXTRACT(
          HOUR FROM (created_at_ist AT TIME ZONE 'Asia/Kolkata')
      ) < 4
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_night_customers,

    COUNT(*) FILTER (
        WHERE night_orders >= 2
    ) AS repeat_night_customers,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE night_orders >= 2
        ) / COUNT(*),
        2
    ) AS night_repeat_rate_percentage

FROM customer_night_orders;

Expected result:

Night customers: 8,968

Repeat night customers: 7,687

Night repeat rate: 85.72%











Q9. Refund rate — night vs day

Refund rate = Refunded GMV ÷ Delivered GMV × 100.

Refund records are negative GMV. The refund record's timestamp determines its night/day band in this query. 

WITH delivered_gmv AS (
    SELECT
        CASE
            WHEN EXTRACT(
                HOUR FROM (created_at_ist AT TIME ZONE 'Asia/Kolkata')
            ) < 4 THEN 'Night'
            ELSE 'Day'
        END AS hour_band,
        SUM(gmv) AS total_delivered_gmv
    FROM cleaned_orders
    WHERE status = 'DELIVERED'
      AND created_at_ist >= '2026-09-28 00:00:00+05:30'
    GROUP BY hour_band
),
refunded_gmv AS (
    SELECT
        CASE
            WHEN EXTRACT(
                HOUR FROM (created_at_ist AT TIME ZONE 'Asia/Kolkata')
            ) < 4 THEN 'Night'
            ELSE 'Day'
        END AS hour_band,
        ABS(SUM(gmv)) AS total_refunded_gmv
    FROM cleaned_orders
    WHERE status = 'REFUNDED'
      AND created_at_ist >= '2026-09-28 00:00:00+05:30'
    GROUP BY hour_band
)
SELECT
    d.hour_band,
    ROUND(d.total_delivered_gmv::numeric, 2) AS delivered_gmv,
    ROUND(COALESCE(r.total_refunded_gmv, 0)::numeric, 2)
        AS refunded_gmv,
    ROUND(
        100.0 * COALESCE(r.total_refunded_gmv, 0)
        / NULLIF(d.total_delivered_gmv, 0),
        2
    ) AS refund_rate_percentage
FROM delivered_gmv d
LEFT JOIN refunded_gmv r
  ON d.hour_band = r.hour_band
ORDER BY d.hour_band; 


Expected result:
Hour band           Refund rate

Day                 1.66%

Night               3.71%

Limitation: Refunds are grouped by the timestamp of the refund record, not necessarily the original order's timestamp. Therefore, this is a refund-record time-band comparison.







Q10. How many duplicate order rows were removed?

Final answer: 3,702 duplicate rows.

This number was obtained during Python data cleaning and verified in the cleaning audit log.

Duplicate rows were removed before importing the cleaned dataset into PostgreSQL. Therefore, this is an audit-log result, not a query against the cleaned table.

Important: 900 test orders were removed separately. They are not included in the 3,702 duplicate rows.






Q11. How many raw rows have timestamps in UTC?

Final answer: 102,224 rows.

The raw orders.csv file was inspected using Python. 

Source system                      Raw rows

app (IST)                          238,025

legacy_pos (UTC)                   102,224

Total                              340,249

The legacy_pos source used UTC timestamps, while the app source used IST timestamps.

UTC timestamps were converted to Asia/Kolkata time during cleaning. 



Q12. Experiment — night orders per assigned user

Business question: Compare night orders per assigned user between free delivery and control groups since the experiment assignment.

Assignment date: 28 September 2026.

For a fair post-assignment comparison, orders on the assignment date are excluded because the exact assignment time is unavailable. Analysis period: 29 September to 23 November 2026.

Night orders include delivered orders placed from 00:00 to 03:59 IST. 

WITH night_orders_per_customer AS (
    SELECT
        o.customer_id,
        COUNT(*) AS night_orders
    FROM cleaned_orders o
    WHERE o.status = 'DELIVERED'
      AND o.created_at_ist >= '2026-09-29 00:00:00+05:30'
      AND o.created_at_ist < '2026-11-24 00:00:00+05:30'
      AND EXTRACT(
          HOUR FROM (o.created_at_ist AT TIME ZONE 'Asia/Kolkata')
      ) < 4
    GROUP BY o.customer_id
),
group_metrics AS (
    SELECT
        e.experiment_group,
        COUNT(*) AS assigned_users,
        SUM(COALESCE(n.night_orders, 0)) AS total_night_orders
    FROM experiment_assignment e
    LEFT JOIN night_orders_per_customer n
      ON e.customer_id = n.customer_id
    WHERE e.assigned_at = DATE '2026-09-28'
    GROUP BY e.experiment_group
),
rates AS (
    SELECT
        MAX(assigned_users) FILTER (
            WHERE experiment_group = 'control'
        ) AS control_users,
        MAX(total_night_orders) FILTER (
            WHERE experiment_group = 'control'
        ) AS control_night_orders,
        MAX(assigned_users) FILTER (
            WHERE experiment_group = 'free_delivery'
        ) AS free_users,
        MAX(total_night_orders) FILTER (
            WHERE experiment_group = 'free_delivery'
        ) AS free_night_orders
    FROM group_metrics
)
SELECT
    control_users,
    control_night_orders,
    ROUND(
        control_night_orders::numeric / control_users, 4
    ) AS control_orders_per_user,

    free_users,
    free_night_orders,
    ROUND(
        free_night_orders::numeric / free_users, 4
    ) AS free_delivery_orders_per_user,

    ROUND(
        100.0 * (
            (free_night_orders::numeric / free_users)
            /
            (control_night_orders::numeric / control_users)
            - 1
        ), 2
    ) AS lift_percentage
FROM rates; 



WITH night_orders_per_customer AS (
    SELECT
        o.customer_id,
        COUNT(*) AS night_orders
    FROM cleaned_orders o
    WHERE o.status = 'DELIVERED'
      AND o.created_at_ist >= '2026-09-29 00:00:00+05:30'
      AND o.created_at_ist < '2026-11-24 00:00:00+05:30'
      AND EXTRACT(
          HOUR FROM (o.created_at_ist AT TIME ZONE 'Asia/Kolkata')
      ) < 4
    GROUP BY o.customer_id
),
group_metrics AS (
    SELECT
        e.experiment_group,
        COUNT(*) AS assigned_users,
        SUM(COALESCE(n.night_orders, 0)) AS total_night_orders
    FROM experiment_assignment e
    LEFT JOIN night_orders_per_customer n
      ON e.customer_id = n.customer_id
    WHERE e.assigned_at = DATE '2026-09-28'
    GROUP BY e.experiment_group
),
rates AS (
    SELECT
        MAX(assigned_users) FILTER (
            WHERE experiment_group = 'control'
        ) AS control_users,
        MAX(total_night_orders) FILTER (
            WHERE experiment_group = 'control'
        ) AS control_night_orders,
        MAX(assigned_users) FILTER (
            WHERE experiment_group = 'free_delivery'
        ) AS free_users,
        MAX(total_night_orders) FILTER (
            WHERE experiment_group = 'free_delivery'
        ) AS free_night_orders
    FROM group_metrics
)
SELECT
    control_users,
    control_night_orders,
    ROUND(
        control_night_orders::numeric / control_users, 4
    ) AS control_orders_per_user,

    free_users,
    free_night_orders,
    ROUND(
        free_night_orders::numeric / free_users, 4
    ) AS free_delivery_orders_per_user,

    ROUND(
        100.0 * (
            (free_night_orders::numeric / free_users)
            /
            (control_night_orders::numeric / control_users)
            - 1
        ), 2
    ) AS lift_percentage
FROM rates;



Final result:

Metric                               Control                    Free delivery

Assigned users                       20,902                     21,098

Delivered night orders               13,324                     15,438

Night orders per assigned user       0.6375                     0.7317

Lift calculation:
Lift = ((Free delivery orders per user / Control orders per user) − 1) × 100

Result: +14.79%

The free-delivery group recorded 14.79% more delivered night orders per assigned user than the control group.

This is a descriptive volume comparison. It does not establish that free delivery improved profitability.

5. Data sources and methodology

Source                                 Purpose

cleaned_orders                         Main cleaned order-level dataset

stores                                 Store city and night-enabled information

cost_rider_by_hour                     Rider cost by hour

experiment_assignment                  Randomized experiment groups

cost_sheet.json                        Gross margin, packaging and store-cost assumptions

cleaning_log.md                        Data quality fixes and duplicate audit

financial_analysis_log.md              Financial analysis methodology

experiment_analysis_log.md             Experiment analysis and statistical tests


6. Important limitations

1. Night-store fixed costs are allocated across all night-enabled stores and all calendar nights in the selected analysis period, including zero-order nights.

2. The profitability analysis depends on the supplied cost assumptions.

3. Refund rates use refund-record timestamps, which may differ from original order timestamps.

4. Assignment-day orders are excluded from the experiment comparison because exact assignment times are unavailable.

5. The experiment's order-volume lift should not be interpreted as a profitability lift.

6. Duplicate and UTC raw-row counts come from the cleaning audit and raw-data inspection, not the cleaned PostgreSQL table.


7. M3 completion summary

All 12 requested business questions have been answered using SQL analysis or documented Python data-quality checks.

The results show that night demand has meaningful repeat behaviour, but night contribution margin remains negative after allocating fixed store costs. The experiment shows higher night-order volume per assigned user in the free-delivery group, while profitability needs to be evaluated separately.










