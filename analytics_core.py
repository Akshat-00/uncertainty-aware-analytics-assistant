import pandas as pd
from sqlalchemy import create_engine


# ----------------------------
# Load daily KPI data from SQL
# ----------------------------

def load_daily_kpi(
    kpi_name: str,
    start_date,
    end_date,
    filters: dict | None = None
) -> pd.DataFrame:
    """
    Returns daily KPI values between start_date and end_date.
    """

    engine = create_engine("sqlite:///data/analytics.db", echo=False)

    where_clauses = []
    if filters:
        for col, val in filters.items():
            where_clauses.append(f"{col} = '{val}'")

    where_sql = ""
    if where_clauses:
        where_sql = "AND " + " AND ".join(where_clauses)

    query = f"""
    SELECT
      date,
      SUM({kpi_name}) AS value,
      SUM(orders)    AS orders,
      SUM(sessions)  AS sessions
    FROM fact_events
    WHERE date BETWEEN '{start_date}' AND '{end_date}'
    {where_sql}
    GROUP BY date
    ORDER BY date;
    """

    return pd.read_sql(query, engine, parse_dates=["date"])


# ----------------------------
# Split into current vs previous
# ----------------------------

def split_periods(daily_df: pd.DataFrame, days: int):
    """
    Splits the dataframe into:
    - current period (last N days)
    - previous period (N days before that)
    """

    end_date = daily_df["date"].max()

    current_start = end_date - pd.Timedelta(days=days - 1)
    prev_start = end_date - pd.Timedelta(days=2 * days - 1)
    prev_end = current_start - pd.Timedelta(days=1)

    current = daily_df[
        (daily_df["date"] >= current_start) &
        (daily_df["date"] <= end_date)
    ]

    previous = daily_df[
        (daily_df["date"] >= prev_start) &
        (daily_df["date"] <= prev_end)
    ]

    return current, previous


# ----------------------------
# Compute totals + deltas
# ----------------------------

def compute_kpi_summary(current: pd.DataFrame, previous: pd.DataFrame) -> dict:
    """
    Computes totals and percent change.
    """

    current_total = current["value"].sum()
    previous_total = previous["value"].sum()

    if previous_total == 0:
        percent_change = None
    else:
        percent_change = (current_total - previous_total) / previous_total

    return {
        "current_total": float(current_total),
        "previous_total": float(previous_total),
        "percent_change": percent_change,
        "daily_values_current": current["value"].to_numpy(),
        "orders_current": int(current["orders"].sum()),
        "sessions_current": int(current["sessions"].sum()),
        "days_present_current": current["date"].nunique()
    }
