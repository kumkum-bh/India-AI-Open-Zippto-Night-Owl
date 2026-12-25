# M2 – Financial Analysis and Unit Economics

## 1. Objective

The objective is to evaluate whether Zippto's late-night grocery operations generate positive contribution or result in financial losses.

## 2. Financial Assumptions

| Cost Component                       | Assumption |
|--------------------------------------|------------|
| Gross margin on goods                | 22%        |
| Packaging cost per order             | Rs. 7      |
| Night store cost per store per night | Rs. 2300   |

Rider cost varies by delivery hour:

| Hour  | Rider Cost |
|-------|------------|
| 00–03 | Rs. 58     |
| 04–05 | Rs. 42     |
| 06–21 | Rs. 34     |
| 22–23 | Rs. 42     |

## 3. Financial Formulas

Net Revenue:

0.22 x (GMV - Discount) + Delivery Fee

Contribution Margin:

Net Revenue - Rider Cost - Packaging Cost - Allocated Night Store Cost

Contribution per Order:

Total Contribution / Delivered Orders

Night period: 00:00 to before 04:00 IST.

## 4. Analysis Period

The broader Python financial analysis covered 3 August 2026 to 23 November 2026.

Total analysis duration: 113 calendar days.

Night-enabled stores: 16.

Night store overhead:

16 x 113 x Rs. 2300 = Rs. 41,58,400

This includes store-night combinations with zero orders.

## 5. Night versus Non-Night Economics

| Metric                 | Night           | Non-Night                |
|------------------------|-----------------|--------------------------|
| Delivered Orders       | 29343 | 287638  |
| Net Revenue            | Rs. 3336581.57  | Rs. 40020959.42          |
| Rider Cost             | Rs. 1701894     | Included in contribution |
| Packaging Cost         | Rs. 205401      | Included in contribution |
| Night Store Overhead   | Rs. 4158400     | Rs. 0                    |
| Total Contribution     | -Rs. 2729113.43 | Rs. 27994417.42          |
| Contribution per Order | -Rs. 93.01      | Rs. 97.33                |

## 6. City-Level Night Profitability

| City      | Night Contribution per Order |
|-----------|------------------------------|
| Bengaluru | -Rs. 53.84                   |
| Gurugram  | -Rs. 150.75                  |
| Hyderabad | -Rs. 155.76                  |
| Mumbai    | -Rs. 67.85                   |

Hyderabad and Gurugram show particularly weak night economics under the broader fully-loaded cost allocation.

## 7. Important Period Definition

The SQL business-question analysis uses the period beginning 28 September 2026, the defined launch date.

For that period:
- Night delivered orders: 29343
- Night contribution: -Rs. 668313.43
- Night contribution per order: -Rs. 22.78
- Day contribution per order: Rs. 97.17

This SQL period covers 57 calendar nights.

The broader Python analysis starts on 3 August 2026 and covers 113 calendar days. These two analyses use different periods and their contribution figures should not be mixed.

## 8. Key Business Interpretation

- Night orders have lower average order value than day orders.
- Night operations become loss-making after allocating fixed store overhead.
- Day orders generate positive contribution under the stated assumptions.
- City-level economics vary significantly.
- Fixed store overhead, including zero-order nights, is an important driver of night losses.

## 9. Limitations

- Results depend on the supplied cost assumptions.
- Cancellation operational costs were not included where no reliable cost assumption was available.
- Contribution margin is not the same as net profit because other corporate and operating expenses may be excluded.
- The analysis period must be stated whenever financial results are compared.

