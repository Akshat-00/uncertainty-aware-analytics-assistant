def _fmt_money(x: float) -> str:
    return f"${x:,.2f}"

def _fmt_pct(p: float | None) -> str:
    if p is None:
        return "N/A (previous period is 0)"
    return f"{p*100:.1f}%"

def fallback_explain(payload: dict) -> str:
    """
    Deterministic explanation (no AI). Always honest.
    Output:
      Title line
      3 bullets
    """
    kpi = payload.get("kpi_name", "kpi")
    comp = payload.get("comparison_type", "")
    cur = payload.get("current_total", 0.0)
    prev = payload.get("previous_total", 0.0)
    pct = payload.get("percent_change", None)

    unc = payload.get("uncertainty", {}) or {}
    status = unc.get("status", "OK")
    reasons = unc.get("reasons", []) or []

    # Build "what changed"
    if kpi in ("revenue", "profit", "cost"):
        change_line = (
            f"{kpi.title()} is {_fmt_money(cur)} vs {_fmt_money(prev)} ({_fmt_pct(pct)})."
        )
    else:
        change_line = f"{kpi.title()} is {cur:,.2f} vs {prev:,.2f} ({_fmt_pct(pct)})."

    # Decide confidence text
    if status == "REFUSE":
        sure_line = "I can’t make a reliable conclusion from this data."
    elif status == "WARN":
        sure_line = "This conclusion is weak. Treat it as a tentative signal."
    else:
        sure_line = "This looks reliable enough to summarize."

    # Convert reasons into a short sentence
    if reasons:
        reason_text = " ".join(reasons[:2])  # keep it short
    else:
        reason_text = "No major data quality issues were detected."

    # What to do next
    if status == "REFUSE":
        next_line = "Get more data (more days or higher volume) before making decisions."
    elif status == "WARN":
        next_line = "Wait for more data or check the metric again across another period."
    else:
        next_line = "If this trend continues, consider a small follow-up action or deeper drill-down."

    title = f"{kpi.title()} ({comp}) Summary"

    return (
        f"{title}\n"
        f"- **What changed:** {change_line}\n"
        f"- **How sure are we:** {sure_line} {reason_text}\n"
        f"- **What to do next:** {next_line}\n"
    )
