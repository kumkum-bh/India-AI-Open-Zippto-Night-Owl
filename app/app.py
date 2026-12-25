import requests
import streamlit as st

st.set_page_config(
    page_title="Ask Zippto",
    page_icon="🌙",
    layout="wide"
)

# st.title("🌙 Ask Zippto")
# st.subheader("AI Data Assistant")
# st.caption("Ask questions about Zippto Night Owl's business performance.")

# st.divider()

st.header("📊 Zippto Night Owl Dashboard")
st.caption("Verified business results | Launch period: 28 Sep – 23 Nov 2026")

# Main business KPIs
col1, col2, col3, col4 = st.columns(4)

col1.metric("Night Contribution / Order", "₹ -22.78")
col2.metric("Day Contribution / Order", "₹ 97.17")
col3.metric("Night Store Overhead", "₹ 20.98 L")
col4.metric("Night Repeat Rate", "85.72%")

st.divider()

st.subheader("🌙 Night vs Day Profitability")

profit_col1, profit_col2 = st.columns(2)

with profit_col1:
    st.metric("Night", "₹ -22.78", help="Contribution per delivered order")

with profit_col2:
    st.metric("Day", "₹ 97.17", help="Contribution per delivered order")

st.bar_chart({
    "Contribution per delivered order (₹)": {
        "Night": -22.78,
        "Day": 97.17
    }
})

st.subheader("🏙️ City-wise Night Contribution")

st.bar_chart({
    "Contribution per delivered order (₹)": {
        "Hyderabad": -53.96,
        "Gurugram": -52.41,
        "Mumbai": -10.43,
        "Bengaluru": -2.68
    }
})

st.divider()

st.subheader("🧪 Free Delivery Experiment")

exp1, exp2, exp3 = st.columns(3)

exp1.metric("Night Order Frequency Lift", "+14.79%")
exp2.metric("Contribution / Customer Difference", "₹ -7.77")
exp3.metric("Statistical Significance", "p = 0.01258")


st.divider()

st.title("🌙 Ask Zippto")
st.subheader("AI Data Assistant")
st.caption("Ask questions about Zippto Night Owl's business performance.")

FACTS = """
You are Ask Zippto, an AI assistant explaining the verified results
of the Zippto Night Owl data analytics project.

IMPORTANT RULES:
1. Use only the facts provided below.
2. Never invent numbers or calculate new financial metrics.
3. If a question cannot be answered from these facts, say so clearly.
4. Always distinguish the analysis periods.
5. Explain in simple language.
6. Contribution margin is not the same as net profit.
7. Do not claim statistical significance unless the provided result says so.

PROJECT FINANCIAL ASSUMPTIONS:
- Gross margin on goods: 22%.
- Packaging cost: Rs 7 per order.
- Night store fixed cost: Rs 2,300 per enabled store per night.
- Night period: 00:00 to before 04:00 IST.
- Net revenue = 22% x (GMV - discount) + delivery fee.
- Contribution margin = net revenue - rider cost - packaging cost
  - allocated night store cost.

FULL-PERIOD PYTHON ANALYSIS (3 Aug to 23 Nov 2026):
- Period: 113 calendar days.
- Night-enabled stores: 16.
- Total fixed night store overhead: Rs 4,158,400.
- Night delivered orders: 29,343.
- Night net revenue: Rs 3,336,581.57.
- Night rider cost: Rs 1,701,894.
- Night packaging cost: Rs 205,401.
- Night contribution margin: -Rs 2,729,113.43.
- Night contribution per delivered order: -Rs 93.01.
- Non-night contribution per delivered order: Rs 97.33.
- Night city contribution per order:
  Bengaluru: -Rs 53.84.
  Gurugram: -Rs 150.75.
  Hyderabad: -Rs 155.76.
  Mumbai: -Rs 67.85.

LAUNCH-PERIOD SQL ANALYSIS (28 Sep to 23 Nov 2026):
- Period: 57 nights.
- Night delivered orders: 29,343.
- Night store overhead: Rs 2,097,600.
- Night contribution margin: -Rs 668,313.43.
- Night contribution per delivered order: -Rs 22.78.
- Day contribution per delivered order: Rs 97.17.
- Night order share among delivered orders: 16.89%.
- Night refund rate: 3.71%.
- Day refund rate: 1.66%.
- Night repeat customers: 7,687 out of 8,968 (85.72%).
- Night city contribution per order:
  Hyderabad: -Rs 53.96.
  Gurugram: -Rs 52.41.
  Mumbai: -Rs 10.43.
  Bengaluru: -Rs 2.68.

IMPORTANT PERIOD WARNING:
The full-period Python result (-Rs 93.01 per night order) and
launch-period SQL result (-Rs 22.78 per night order) cover different
periods and must not be compared as if they were the same analysis.

EXPERIMENT ANALYSIS:
- 42,000 customers assigned:
  Control: 20,902.
  Free delivery: 21,098.
- Post-assignment analysis period: 29 Sep to 23 Nov 2026.
- Assignment day was excluded because exact assignment time was unknown.
- Conversion:
  Control: 89.61%.
  Free delivery: 89.56%.
  p-value: 0.8783 (not statistically significant).
- Orders per assigned customer:
  Control: 4.2464.
  Free delivery: 4.3766.
  Difference: +0.1302.
  p-value: 0.0002 (statistically significant).
- Customer-level AOV:
  Control: Rs 560.68.
  Free delivery: Rs 562.90.
  p-value: 0.1999 (not statistically significant).
- Night orders per assigned customer:
  Control: 0.6375.
  Free delivery: 0.7317.
  Lift: 14.79%.
- Corrected contribution per assigned customer:
  Control: Rs 355.75.
  Free delivery: Rs 347.98.
  Difference: -Rs 7.77.
  p-value: 0.01258.
  95% confidence interval for difference: -Rs 13.87 to -Rs 1.67.
- This experiment contribution comparison excludes common fixed night store
  overhead and cancellation operating costs because the required assumptions
  were unavailable.
- Free delivery assignment did not mean every order had zero delivery fee.

BUSINESS INTERPRETATION:
- Night operations have negative contribution in the analyzed periods.
- Hyderabad and Gurugram were the weakest night cities in the launch-period SQL view.
- Free delivery increased night order frequency but reduced contribution per assigned customer.
- Do not recommend universal free delivery rollout based only on higher order volume.
- Contribution margin is not net profit; corporate overhead and some other expenses
  are not included.

ZERO-ORDER STORE-NIGHTS:
Night store cost is fixed at Rs 2,300 per enabled store per night.
A store incurs this cost even if it receives zero orders.
Therefore, zero-order store-nights must be included in fixed overhead.
"""

SYSTEM_PROMPT = f"""
{FACTS}

Answer the user's question using only these facts.
Be accurate, clear and concise.
If relevant, state which analysis period a number belongs to.
Do not confuse the full-period Python analysis with the launch-period SQL analysis.

Never describe Rs 7 as the delivery fee. It is the packaging cost per order.
Never invent a delivery fee amount.
When asked about the main launch-period business result, use the SQL
launch-period result of -Rs 22.78 per night delivered order.
Use -Rs 93.01 only when explicitly discussing the full-period Python analysis.
Never repeat the same metric as two separate facts.

For a general question about whether night orders are profitable,
ALWAYS lead with the launch-period SQL analysis:
- Night contribution per delivered order: -Rs 22.78.
- Day contribution per delivered order: +Rs 97.17.
- Night store overhead: Rs 2,097,600.

Mention the full-period Python result (-Rs 93.01 per order)
only as a separate additional analysis if useful.

A negative average contribution per order does not mean every
individual order lost exactly that amount.

Never call contribution margin net profit or cash loss.
Explain that it is contribution after the costs included in this analysis.

For experiment questions, use these exact distinctions:

- Orders per assigned customer increased from 4.2464 to 4.3766.
  Difference +0.1302, p-value 0.0002.
- Night orders per assigned customer increased by 14.79%.
  Do not assign a p-value to this result because one is not provided.
- Conversion p-value is 0.8783: not statistically significant.
- Customer-level AOV p-value is 0.1999: not statistically significant.
- Contribution per assigned customer:
  Control Rs 355.75; free delivery Rs 347.98.
  Difference -Rs 7.77; p-value 0.01258.
- The contribution comparison excludes common fixed night store
  overhead and cancellation operating costs.
- Rs 22.78 is night contribution per delivered order in the
  launch-period SQL analysis. It is NOT experiment contribution
  per assigned customer.
- Never claim that free delivery improved overall profit or revenue.
- Higher order frequency does not automatically mean better profitability.

For statistical interpretation, follow these rules strictly:

- A negative difference means the treatment value is LOWER than control.
- A p-value below 0.05 indicates a statistically significant difference.
- Statistical significance does not mean improvement.
- For contribution per assigned customer, the difference is -Rs 7.77.
  Therefore, free delivery REDUCED contribution per customer.
- Since p-value is 0.01258, this reduction is statistically significant.
- Never describe the -Rs 7.77 result as an improvement.
- Never combine the -Rs 93.01 full-period Python result with
  the launch-period SQL experiment results.
- If uncertain, state the exact numbers without inventing an interpretation.

Additional experiment interpretation rules:

- The 14.79% lift refers ONLY to night orders per assigned customer.
  It is NOT a contribution margin lift.
- AOV increased from Rs 560.68 to Rs 562.90,
  but p-value 0.1999 means this increase is NOT statistically significant.
- Experiment analysis was performed using Python.
  Do not call the experiment analysis launch-period SQL analysis.
- The experiment's -Rs 7.77 is a difference in contribution
  per assigned customer, not per delivered order.
- Overall conclusion: order frequency increased, but contribution
  per assigned customer significantly decreased.
- Do not say free delivery improved overall business performance.

- Never guess why two analysis results differ.
- Always compare their time periods, order counts,
  and fixed-cost allocations before explaining differences.
- Full-period Python: 113 days, ₹41,58,400
  night store overhead, contribution/order -₹93.01.
- Launch-period SQL: 57 nights, ₹20,97,600
  night store overhead, contribution/order -₹22.78.
- Explain that the difference is primarily due to
  the longer fixed-cost allocation period.
- Do not invent market-context or assumption differences.

If the user asks for a recommendation, explain the evidence and its limitations.
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ask about night orders, margins, cities or the experiment...")

if question:
    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user"):
        st.markdown(question)

    conversation = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ] + st.session_state.messages[-10:]

    with st.chat_message("assistant"):
        with st.spinner("Analyzing the project facts..."):
            try:
                response = requests.post(
                    "http://localhost:11434/api/chat",
                    json={
                        "model": "qwen2.5:1.5b",
                        "messages": conversation,
                        "stream": False
                    },
                    timeout=120
                )
                response.raise_for_status()

                answer = response.json()["message"]["content"]
                st.markdown(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except requests.exceptions.ConnectionError:
                answer = (
                    "Ollama se connection nahi ho pa raha. "
                    "Please check that Ollama is running."
                )
                st.error(answer)

            except requests.exceptions.RequestException as error:
                st.error(f"Request error: {error}")

            except (KeyError, ValueError):
                st.error("AI response ko read nahi kar paaye. Please try again.")

if st.button("Clear conversation"):
    st.session_state.messages = []
    st.rerun()
