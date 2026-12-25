# M7 – AI Judgment

## 1. Where AI Helped

AI was used as an assistance tool during the project for:

- Understanding data quality issues.
- Writing and debugging Python code for data cleaning and analysis.
- Developing SQL queries for business questions.
- Understanding financial formulas and contribution margin.
- Interpreting A/B experiment results and statistical tests.
- Creating Power BI measures and dashboard calculations.
- Organizing project documentation.

A user-facing AI feature, **Ask Zippto – AI Data Assistant**, was also developed.

- Streamlit was used to create the chat interface.
- Ollama was used to run the Qwen 2.5 1.5B model locally.
- The assistant receives predefined, verified project findings as context.
- It explains business metrics and experiment results in natural language.

The assistant uses the supplied project facts. It does not directly query the live database or recalculate financial metrics.

## 2. How AI Outputs Were Verified

AI-generated outputs were not accepted blindly.

Verification methods included:

- Comparing raw and cleaned row counts.
- Checking duplicate order IDs and missing values.
- Validating Python calculations against SQL results.
- Comparing Power BI KPI values with SQL outputs.
- Checking experiment group counts and statistical results.
- Recalculating financial assumptions manually.
- Testing Ask Zippto with business and experiment questions and comparing its responses with project documentation.

## 3. One Important AI Mistake in Analysis

An initial night store cost calculation allocated fixed store overhead only across store-nights that had orders.

This excluded store-nights with zero orders and understated the actual fixed operating cost.

The calculation was corrected to include every night for all night-enabled stores during the analysis period.

## 4. AI Assistant Testing and Limitations

During Ask Zippto testing, the model made some interpretation mistakes:

- It initially described the Rs 7 packaging cost as a delivery fee.
- It confused the full-period Python result of -Rs 93.01 per night order with the launch-period SQL result of -Rs 22.78.
- It initially assigned the experiment orders-per-customer p-value to the night-order frequency lift.
- It incorrectly described a statistically significant reduction in contribution per customer as an improvement.
- It confused the 14.79% increase in night orders per assigned customer with contribution margin improvement.

Additional instructions were added to the system prompt to reduce these errors.

However, repeated testing showed that prompt instructions alone cannot guarantee correct answers.

Therefore, important financial figures and statistical interpretations must still be checked against the original Python analysis, SQL outputs and project documentation.

## 5. Human Judgment

Business recommendations were made after reviewing the dataset, cost assumptions, statistical evidence and limitations.

AI was used to support analysis and explain results, not as a replacement for data validation or business judgment.

The final business recommendation does not support a universal free-delivery rollout based only on higher order frequency because contribution per assigned customer declined by Rs 7.77, with a statistically significant difference.

## 6. Conclusion

AI improved development speed and helped explain technical concepts. The Ask Zippto feature demonstrates how a local language model can make verified business findings easier to understand.

Testing also showed that AI can misinterpret financial metrics, mix analysis periods and make statistical interpretation errors.

Independent verification and human judgment remain essential for reliable business decisions.