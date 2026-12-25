# M5 – Zippto Night Owl Dashboard

## 1. Dashboard Objective

The dashboard provides an interactive view of Zippto's overall business performance, late-night order economics, city-level profitability and free-delivery experiment.

It helps stakeholders evaluate whether late-night operations are financially sustainable.

## 2. Dashboard Pages

### Page 1 – Overall Performance

Displays key business performance indicators and interactive filters.

### Page 2 – Profitability Analysis

Compares day and night contribution margins, city-level night profitability, weekly order trends and experiment group performance.

## 3. Key Performance Indicators

| KPI                    | Business Purpose                         |
|------------------------|------------------------------------------|
| Delivered Orders       | Measures completed order volume          |
| Total GMV              | Measures delivered order value           |
| AOV                    | Measures average order value             |
| Net Revenue            | Revenue after discounts                  |
| Rider Cost             | Tracks rider expenses                    |
| Packaging Cost         | Tracks packaging expenses                |
| Total Contribution     | Contribution after included costs        |
| Contribution per Order | Average contribution per delivered order |
| On-Time Delivery %     | Measures delivery reliability            |
| Night Repeat Rate      | Measures repeat night customers          |

## 4. Financial Calculation Logic

Net Revenue = 22% x (GMV - Discount) + Delivery Fee

Contribution = Net Revenue - Rider Cost - Packaging Cost - Night Store Cost

Night store cost is allocated across night-enabled stores for every calendar night, including nights with zero orders.

## 5. Interactive Filters

- City
- Hour Band (Day / Night)
- Week
- Experiment Group (Control / Free Delivery)
- Post Launch

These filters allow users to explore performance across different business dimensions.

## 6. Visualizations

1. Contribution per Order by Hour Band.
2. Night Contribution per Order by City.
3. Weekly Delivered Orders by Hour Band.
4. Delivered Orders by Experiment Group and Hour Band.
5. Night Orders per Assigned User.
6. Night Orders Lift Percentage.

## 7. Drill-down Functionality

The City-to-Store drill-down allows users to move from city-level night profitability to individual store-level contribution performance.

This helps identify stores that may be contributing to night-time losses.

## 8. Key Dashboard Findings

- Night contribution per delivered order since launch: approximately -Rs. 22.78.
- Day contribution per delivered order: approximately Rs. 97.17 in SQL analysis.
- Hyderabad has the most negative night contribution per order.
- Night repeat rate: 85.72%.
- Free Delivery group night orders per assigned user: approximately 0.73.
- Control group night orders per assigned user: approximately 0.64.
- Night order lift: 14.79%.

## 9. Limitations

Dashboard results depend on the available dataset and defined cost assumptions. Statistical experiment findings should be interpreted separately from descriptive dashboard comparisons.
