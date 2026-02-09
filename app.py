import streamlit as st
import pandas as pd

from run_analysis import analyze

st.set_page_config(page_title="Uncertainty-Aware Analytics Assistant", layout="wide")

st.title("Uncertainty-Aware Analytics Assistant")
st.write("This app calculates KPIs and clearly shows when conclusions are weak or unreliable.")

# -------- Sidebar controls --------
st.sidebar.header("Controls")

kpi = st.sidebar.selectbox(
    "Select KPI",
    ["revenue", "orders", "conversion_rate", "aov", "revenue_per_session"]
)

comparison = st.sidebar.selectbox("Comparison", ["WoW (7 days)", "MoM (30 days)"])
days = 7 if comparison.startswith("WoW") else 30

# Optional filters
use_filters = st.sidebar.checkbox("Filter by segment (optional)", value=False)

filters = None
if use_filters:
    region = st.sidebar.selectbox("Region", ["NA", "EU", "APAC"])
    channel = st.sidebar.selectbox("Channel", ["Organic", "Paid", "Email", "Social"])
    product_category = st.sidebar.selectbox("Product Category", ["A", "B", "C", "D"])

    filters = {
        "region": region,
        "channel": channel,
        "product_category": product_category
    }

run_btn = st.sidebar.button("Run analysis")

# -------- Main area --------
if run_btn:
    daily, payload, explanation = analyze(kpi_name=kpi, days=days, filters=filters)

    # Show key summary numbers
    c1, c2, c3 = st.columns(3)
    c1.metric("Current", f"{payload['current_total']:,}")
    c2.metric("Previous", f"{payload['previous_total']:,}")

    pct = payload["percent_change"]
    pct_str = "N/A" if pct is None else f"{pct*100:.2f}%"
    c3.metric("Change", pct_str)

    st.divider()

    # Uncertainty status
    status = payload["uncertainty"]["status"]
    if status == "OK":
        st.success(f"Status: {status}")
    elif status == "WARN":
        st.warning(f"Status: {status}")
    else:
        st.error(f"Status: {status}")

    # Chart
        # If there's no usable data, don't try to chart
    if daily.empty or daily["date"].nunique() < 2:
        st.subheader("Daily trend")
        st.info("Not enough data to show a trend chart for this selection.")
    else:
        st.subheader("Daily trend")
        chart_df = daily[["date", "value"]].copy()
        chart_df = chart_df.sort_values("date").set_index("date")
        st.line_chart(chart_df)

    # Explanation
    st.subheader("Explanation")
    st.markdown(explanation)

    # Reasons (show them explicitly)
    with st.expander("Why this status? (uncertainty reasons)"):
        for r in payload["uncertainty"]["reasons"]:
            st.write(f"- {r}")

    # Debug payload (optional)
    with st.expander("Show raw payload (debug)"):
        st.json(payload)

else:
    st.info("Select options on the left and click **Run analysis**.")
