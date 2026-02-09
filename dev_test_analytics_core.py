from analytics_core import load_daily_kpi, split_periods, compute_kpi_summary

# 1. Load recent data (last ~30 days)
daily = load_daily_kpi(
    kpi_name="revenue",
    start_date="2025-12-01",
    end_date="2026-01-27"
)

# 2. Split into WoW (7 days)
current, previous = split_periods(daily, days=7)

# 3. Compute summary
summary = compute_kpi_summary(current, previous)

print("Current total:", round(summary["current_total"], 2))
print("Previous total:", round(summary["previous_total"], 2))
print("Percent change:", summary["percent_change"])
print("Orders (current):", summary["orders_current"])
print("Sessions (current):", summary["sessions_current"])
print("Days present:", summary["days_present_current"])
