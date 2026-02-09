import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from uncertainty_rules import assess_uncertainty

engine = create_engine("sqlite:///data/analytics.db", echo=False)

# Pull daily totals (overall)
# The WHERE clause below is intentionally used to test uncertainty behavior on a very small data slice.Uncomment when testing low-volume scenarios.
daily_query = """
SELECT
  date,
  SUM(revenue) AS revenue,
  SUM(orders)  AS orders,
  SUM(sessions) AS sessions
FROM fact_events
-- WHERE region = 'APAC'
--   AND channel = 'Email'
--   AND product_category = 'D'
GROUP BY date
ORDER BY date;
"""
daily = pd.read_sql(daily_query, engine, parse_dates=["date"])

# Choose comparison: WoW (7 vs 7) using the most recent date in your dataset
end_date = daily["date"].max()
current_start = end_date - pd.Timedelta(days=6)
prev_start = end_date - pd.Timedelta(days=13)
prev_end = end_date - pd.Timedelta(days=7)

current = daily[(daily["date"] >= current_start) & (daily["date"] <= end_date)].copy()
previous = daily[(daily["date"] >= prev_start) & (daily["date"] <= prev_end)].copy()

# KPI we are testing first
kpi_name = "revenue"

current_value = current["revenue"].sum()
previous_value = previous["revenue"].sum()

# safe percent change
if previous_value == 0:
    percent_change = None
else:
    percent_change = (current_value - previous_value) / previous_value

# thresholds (simple + explainable)
thresholds = {
    "revenue": {"orders": 30},           # need at least 30 orders to trust revenue trend
    "orders": {"orders": 30},            # need at least 30 orders
    "conversion_rate": {"sessions": 1000, "orders": 30},  # ratios need more volume
    "aov": {"orders": 50},               # AOV needs enough orders
    "revenue_per_session": {"sessions": 1000}
}

# What the rules need
current_totals = {
    "orders": int(current["orders"].sum()),
    "sessions": int(current["sessions"].sum()),
    "revenue": float(current["revenue"].sum())
}

daily_values_current = current["revenue"].to_numpy()

days_expected = 7
days_present_current = current["date"].nunique()

report = assess_uncertainty(
    kpi_name=kpi_name,
    current_totals=current_totals,
    daily_values_current=daily_values_current,
    days_present_current=days_present_current,
    days_expected=days_expected,
    percent_change=percent_change,
    thresholds=thresholds
)

print("=== WoW Revenue Summary ===")
print("End date:", end_date.date())
print("Current week:", current_start.date(), "to", end_date.date())
print("Previous week:", prev_start.date(), "to", prev_end.date())
print()

print("Current revenue:", round(current_value, 2))
print("Previous revenue:", round(previous_value, 2))
if percent_change is None:
    print("Percent change: N/A (previous is 0)")
else:
    print("Percent change:", f"{percent_change*100:.2f}%")

print()
print("Uncertainty Status:", report.status)

if report.reasons:
    print("Reasons:")
    for r in report.reasons:
        print("-", r)
else:
    print("Reasons: none (looks reliable)")
