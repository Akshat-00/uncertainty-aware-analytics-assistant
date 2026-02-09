from analytics_core import load_daily_kpi, split_periods, compute_kpi_summary
from uncertainty_rules import assess_uncertainty
from fallback_explainer import fallback_explain
import pandas as pd


THRESHOLDS = {
    "revenue": {"orders": 30},
    "orders": {"orders": 30},
    "conversion_rate": {"sessions": 1000, "orders": 30},
    "aov": {"orders": 50},
    "revenue_per_session": {"sessions": 1000},
}


def refuse_payload(kpi_name: str, comparison_type: str, filters, reason: str):
    return {
        "kpi_name": kpi_name,
        "comparison_type": comparison_type,
        "current_period": {"start": None, "end": None},
        "previous_period": {"start": None, "end": None},
        "current_total": 0.0,
        "previous_total": 0.0,
        "percent_change": None,
        "supporting_totals": {
            "orders_current": 0,
            "sessions_current": 0,
            "days_present_current": 0,
            "days_expected": 0,
        },
        "uncertainty": {
            "status": "REFUSE",
            "reasons": [reason],
        },
        "filters": filters,
    }


def analyze(
    kpi_name: str,
    days: int = 7,
    start_date="2025-09-01",
    end_date="2026-01-27",
    filters=None,
):
    daily = load_daily_kpi(
        kpi_name="revenue" if kpi_name == "revenue" else kpi_name,
        start_date=start_date,
        end_date=end_date,
        filters=filters,
    )

    comparison_type = "WoW" if days == 7 else "MoM"

    if daily.empty:
        payload = refuse_payload(
            kpi_name,
            comparison_type,
            filters,
            "No data available for this selection and time range.",
        )
        return daily, payload, fallback_explain(payload)

    # Need at least 2 * days to compare (current + previous)
    if daily["date"].nunique() < 2 * days:
        payload = refuse_payload(
            kpi_name,
            comparison_type,
            filters,
            f"Not enough days of data to compare {comparison_type}. Need at least {2 * days} days.",
        )
        return daily, payload, fallback_explain(payload)

    # Ratio KPIs
    if kpi_name == "conversion_rate":
        denom = daily["sessions"].replace(0, pd.NA)
        daily["value"] = (daily["orders"] / denom).astype("float").fillna(0.0)

    elif kpi_name == "aov":
        denom = daily["orders"].replace(0, pd.NA)
        daily["value"] = (daily["value"] / denom).astype("float").fillna(0.0)

    elif kpi_name == "revenue_per_session":
        denom = daily["sessions"].replace(0, pd.NA)
        daily["value"] = (daily["value"] / denom).astype("float").fillna(0.0)

    current, previous = split_periods(daily, days=days)

    if current.empty or previous.empty:
        payload = refuse_payload(
            kpi_name,
            comparison_type,
            filters,
            "Not enough data in one of the comparison periods (current or previous).",
        )
        return daily, payload, fallback_explain(payload)

    summary = compute_kpi_summary(current, previous)

    # Build uncertainty report
    current_totals = {
        "orders": summary["orders_current"],
        "sessions": summary["sessions_current"],
        "revenue": summary["current_total"],
    }

    report = assess_uncertainty(
        kpi_name=kpi_name,
        current_totals=current_totals,
        daily_values_current=summary["daily_values_current"],
        days_present_current=summary["days_present_current"],
        days_expected=days,
        percent_change=summary["percent_change"],
        thresholds=THRESHOLDS,
    )

    payload = {
        "kpi_name": kpi_name,
        "comparison_type": comparison_type,
        "current_period": {
            "start": str(current["date"].min().date()),
            "end": str(current["date"].max().date()),
        },
        "previous_period": {
            "start": str(previous["date"].min().date()),
            "end": str(previous["date"].max().date()),
        },
        "current_total": round(summary["current_total"], 2),
        "previous_total": round(summary["previous_total"], 2),
        "percent_change": summary["percent_change"],
        "supporting_totals": {
            "orders_current": summary["orders_current"],
            "sessions_current": summary["sessions_current"],
            "days_present_current": summary["days_present_current"],
            "days_expected": days,
        },
        "uncertainty": {
            "status": report.status,
            "reasons": report.reasons,
        },
        "filters": filters,
    }

    explanation = fallback_explain(payload)
    return daily, payload, explanation


if __name__ == "__main__":
    daily, payload, explanation = analyze(kpi_name="revenue", days=7)
    print(explanation)
