# M4 — Experiment Readout

## 1. Experiment Objective

Zippto tested whether offering free delivery during the night could increase customer activity and improve business performance.

Two customer groups were created:

- **Control:** Customers continued with the regular delivery fee.
- **Free delivery:** Customers were assigned to the free-delivery experiment group.

The assignment was randomized on 28 September 2026.

## 2. Experiment Dataset

| Metric                          | Value                           |
|---------------------------------|---------------------------------|
| Total assigned customers        | 42,000                          |
| Control customers               | 20,902                          |
| Free-delivery customers         | 21,098                          |
| Assignment date                 | 28 September 2026               |
| Post-assignment analysis period | 29 September – 23 November 2026 |

The assignment-day orders were excluded because the exact assignment time was unavailable.

## 3. Randomization Check

The customer assignment was distributed across two nearly equal groups.

| Group         | Assigned customers | Share  |
|---------------|--------------------|--------|
| Control       | 20,902             | 49.77% |
| Free delivery | 21,098             | 50.23% |
| Total         | 42,000             | 100%   |

The group sizes are close to a 50:50 split.

City-level assignment distribution was also inspected and was approximately balanced.

**Interpretation:** The assignment counts are consistent with the intended randomized split. Similar group sizes alone do not prove that every customer characteristic was balanced, so city distribution was checked separately as well.





## 4. Conversion Rate Analysis

Conversion rate = Customers who placed at least one order ÷ Total assigned customers × 100.

| Metric                | Control | Free delivery |
|-----------------------|---------|---------------|
| Assigned customers    | 20,902  | 21,098        |
| Customers who ordered | 18,730  | 18,896        |
| Conversion rate       | 89.61%  | 89.56%        |

**Statistical test:** Two-proportion z-test

- Z-statistic: −0.1532
- P-value: 0.8783

**Interpretation:** The conversion-rate difference is not statistically significant. The experiment does not provide evidence of a conversion improvement from free delivery.

## 5. Order Frequency Analysis

Order frequency = Total post-assignment orders ÷ Total assigned customers.

| Metric                       | Control | Free delivery |
|------------------------------|---------|---------------|
| Assigned customers           | 20,902  | 21,098        |
| Total orders                 | 88,758  | 92,337        |
| Orders per assigned customer | 4.2464  | 4.3766        |

- Difference: +0.1302 orders per assigned customer.
- Welch's t-test p-value: 0.0002.

**Interpretation:** The free-delivery group recorded higher order frequency. The observed difference is statistically significant at the 5% level.

## 6. Average Order Value Analysis

Customer-level AOV was calculated using each customer's delivered orders.

| Metric                     | Control | Free delivery |
|----------------------------|---------|---------------|
| Average customer-level AOV | ₹560.68 | ₹562.90       |

- Difference: +₹2.23.
- Welch's t-test p-value: 0.1999.
- 95% confidence interval for the difference: −₹1.18 to +₹5.63.

**Interpretation:** The AOV difference is not statistically significant. There is insufficient evidence that free delivery changed average order value.

**Methodology note:** These are averages of customer-level AOVs. The pooled delivered-order AOVs were ₹558.21 for control and ₹558.51 for free delivery. These are different metrics because they use different weighting methods.







## 7. Experiment Profitability Analysis

The experiment's financial impact was evaluated using delivered-order contribution and refund impact.

### 7.1 Delivered-order economics

| Metric                             | Control        | Free delivery  |
|------------------------------------|----------------|----------------|
| Delivered orders                   | 83,601         | 87,048         |
| Net revenue                        | ₹11,440,615.53 | ₹11,548,016.07 |
| Rider cost                         | ₹3,219,122     | ₹3,388,176     |
| Packaging cost                     | ₹585,207       | ₹609,336       |
| Contribution before store overhead | ₹7,636,286.53  | ₹7,550,504.07  |
| Contribution per delivered order   | ₹91.34         | ₹86.74         |

The free-delivery group had lower contribution per delivered order.

### 7.2 Delivery fee impact

| Metric                                  | Control | Free delivery |
|-----------------------------------------|---------|---------------|
| Average delivery fee                    | ₹16.59  | ₹12.34        |
| Delivered orders with zero delivery fee | 0       | 15,438        |
| Share of delivered orders with zero fee | 0%      | 17.74%        |

The free-delivery assignment did not mean every delivered order had a zero delivery fee. The analysis uses the actual delivery fee recorded for each order.

### 7.3 Refund impact

| Metric                        | Control       | Free delivery |
|-------------------------------|---------------|---------------|
| Refund records                | 2,765 | 2,847 |
| Refunded GMV                  | −₹910,841.61  | −₹948,999.68  |
| Net revenue impact of refunds | −₹200,385.15  | −₹208,779.93  |

Refund impacts were included in the corrected customer-level contribution comparison.

### 7.4 Night-store fixed costs

The post-assignment experiment period covered 56 calendar nights, from 29 September to 23 November 2026.

- Night-enabled stores: 16
- Cost per store per night: ₹2,300
- Total fixed night-store cost: ₹2,060,800

This fixed cost is common to the experiment period and is not directly caused by a customer's experiment assignment. Therefore, it was excluded from the corrected treatment-effect comparison rather than allocated by group night-order share.

### 7.5 Corrected contribution per assigned customer

The corrected comparison includes:
- Delivered-order contribution.
- Refund impact.
- All assigned customers, including customers with zero orders.
- No allocation of common fixed night-store overhead.
- No cancellation operational costs because the required cost assumptions were unavailable.

| Metric                             | Control | Free delivery |
|------------------------------------|---------|---------------|
| Contribution per assigned customer | ₹355.75 | ₹347.98       |

**Treatment effect:**

Free delivery − Control = ₹347.98 − ₹355.75 = **−₹7.77 per assigned customer**.

### 7.6 Statistical significance

Welch's t-test was applied to customer-level contribution.

- Difference: −₹7.77 per assigned customer.
- P-value: 0.01258.
- 95% confidence interval: −₹13.87 to −₹1.67.

**Interpretation:** The estimated contribution per assigned customer was lower in the free-delivery group. The difference is statistically significant at the 5% level because the p-value is below 0.05 and the confidence interval does not include zero.

**Important limitation:** This is not fully realized company profit. It excludes common fixed night-store overhead and cancellation operational costs. The comparison should be interpreted as an estimated treatment effect on the measured contribution components.





## 8. Weekly Order Frequency and Novelty Effect

Weekly orders per assigned customer were compared between the control and free-delivery groups to check whether the treatment effect remained consistent over time.

| Week starting | Control | Free delivery | Difference |
|---------------|---------|---------------|------------|
| Sep 28*       | 0.4630  | 0.4910        | +0.0280    |
| Oct 5         | 0.5433  | 0.5633        | +0.0199    |
| Oct 12        | 0.5499  | 0.5605        | +0.0106    |
| Oct 19        | 0.5391  | 0.5571        | +0.0180    |
| Oct 26        | 0.5298  | 0.5517        | +0.0219    |
| Nov 2         | 0.5458  | 0.5556        | +0.0098    |
| Nov 9         | 0.5320  | 0.5560        | +0.0240    |
| Nov 16        | 0.5424  | 0.5406        | −0.0018    |
| Nov 23*       | 0.0010  | 0.0008        | −0.0002    |

\*The first and last weeks are partial weeks.

### Weekly statistical test results

| Week starting | P-value |
|---------------|---------|
| Sep 28        | 0.0002  |
| Oct 5         | 0.0158  |
| Oct 12        | 0.2030  |
| Oct 19        | 0.0307  |
| Oct 26        | 0.0076  |
| Nov 2         | 0.2353  |
| Nov 9         | 0.0036  |
| Nov 16        | 0.8243  |
| Nov 23        | 0.4873  |

### Novelty-effect interpretation

- The free-delivery group generally had higher weekly order frequency during most of the experiment.
- The difference became very small in the week starting 16 November.
- The final week is incomplete and should not be treated as a full-week result.
- Some weeks show statistically significant differences, while others do not.
- Nine weekly comparisons increase the chance of false-positive findings because of multiple testing.

**Conclusion:** The weekly pattern does not establish a definitive novelty effect. The observed difference may have weakened over time, but more experimental data and a pre-specified time-trend analysis would be needed to confirm this.

## 9. Overall Experiment Conclusion

### What did the experiment show?

1. **Conversion:** No statistically significant improvement was observed.
2. **Order frequency:** The free-delivery group placed more orders per assigned customer.
3. **AOV:** No statistically significant difference was observed.
4. **Night-order volume:** Free delivery recorded 14.79% more delivered night orders per assigned user.
5. **Contribution:** Corrected contribution per assigned customer was ₹7.77 lower in the free-delivery group.
6. **Novelty effect:** Weekly results do not provide definitive evidence of a novelty effect.

### Business recommendation

The results do not support an immediate universal free-delivery rollout.

Free delivery was associated with higher order activity, but the measured contribution per assigned customer was lower. Further testing should focus on targeted customer segments, delivery-fee thresholds, and city-level profitability before expanding the offer.

### 10. Experiment limitations

- Assignment-day orders were excluded because exact assignment timestamps were unavailable.
- The analysis period is limited to the available experiment data.
- Weekly comparisons are exploratory and involve multiple statistical tests.
- Common fixed night-store costs were excluded from the corrected treatment-effect comparison.
- Cancellation operational costs were not included because cost assumptions were unavailable.
- Statistical significance does not automatically imply business significance.

