from dataclasses import dataclass
import numpy as np

# ----------------------------
# Output format (what the rules return)
# ----------------------------

@dataclass
class UncertaintyReport:
    status: str          # "OK", "WARN", or "REFUSE"
    reasons: list        # list of human-readable reasons


# ----------------------------
# Helper: decide final status
# ----------------------------

def _combine_status(has_refuse: bool, has_warn: bool) -> str:
    if has_refuse:
        return "REFUSE"
    if has_warn:
        return "WARN"
    return "OK"


# ----------------------------
# Rule checks
# ----------------------------

def check_minimum_volume(kpi_name: str, current_totals: dict, thresholds: dict) -> list:
    """
    Checks if we have enough data volume to trust the KPI.
    Returns a list of reasons (empty if no issues).
    """
    reasons = []
    rule = thresholds.get(kpi_name, {})

    for field, minimum in rule.items():
        value = current_totals.get(field, 0)
        if value < minimum:
            reasons.append(
                f"Too little data for {kpi_name}: {field} is {value}, need at least {minimum}."
            )
    return reasons


def check_missing_days(days_present: int, days_expected: int,
                       warn_if_below: float = 0.80,
                       refuse_if_below: float = 0.60) -> list:
    """
    Checks if many days are missing.
    coverage = days_present / days_expected
    """
    reasons = []
    if days_expected <= 0:
        reasons.append("Invalid time period (expected days is 0).")
        return reasons

    coverage = days_present / days_expected

    if coverage < refuse_if_below:
        reasons.append(
            f"Too many missing days: only {days_present}/{days_expected} days present ({coverage:.0%} coverage)."
        )
    elif coverage < warn_if_below:
        reasons.append(
            f"Some days are missing: {days_present}/{days_expected} days present ({coverage:.0%} coverage)."
        )
    return reasons


def check_volatility(daily_values: np.ndarray,
                     warn_cv: float = 0.25,
                     strong_warn_cv: float = 0.50) -> list:
    """
    Checks if daily values are very jumpy.
    CV = std / mean. Higher = noisier.
    """
    reasons = []
    daily_values = np.asarray(daily_values, dtype=float)

    # ignore empty or all-zero
    if daily_values.size < 2:
        return reasons

    mean = daily_values.mean()
    if mean <= 0:
        return reasons

    cv = daily_values.std(ddof=1) / mean

    if cv > strong_warn_cv:
        reasons.append(f"Daily values are very unstable (high noise). CV={cv:.2f}.")
    elif cv > warn_cv:
        reasons.append(f"Daily values are somewhat unstable (possible noise). CV={cv:.2f}.")

    return reasons


def check_outlier_dominance(daily_values: np.ndarray,
                            warn_share: float = 0.40) -> list:
    """
    Checks if one day is dominating the period total.
    Example: one day = 45% of all weekly revenue.
    """
    reasons = []
    daily_values = np.asarray(daily_values, dtype=float)

    total = daily_values.sum()
    if total <= 0:
        return reasons

    max_share = daily_values.max() / total
    if max_share > warn_share:
        reasons.append(
            f"One day dominates the period ({max_share:.0%} of total). Could be a spike/promo."
        )

    return reasons


def check_small_change(percent_change: float, flat_threshold: float = 0.05) -> list:
    """
    If change is small (< 5% by default), we call it 'basically flat'.
    """
    reasons = []
    if percent_change is None:
        return reasons

    if abs(percent_change) < flat_threshold:
        reasons.append(
            f"Change is small ({percent_change*100:.1f}%), may not be meaningful."
        )
    return reasons


# ----------------------------
# Main function: run all rules
# ----------------------------

def assess_uncertainty(
    kpi_name: str,
    current_totals: dict,
    daily_values_current: np.ndarray,
    days_present_current: int,
    days_expected: int,
    percent_change: float,
    thresholds: dict
) -> UncertaintyReport:
    """
    Runs all checks and decides OK/WARN/REFUSE.

    - REFUSE when: not enough data OR too many missing days
    - WARN when: noisy OR one-day spike OR tiny change
    """
    reasons = []

    # Rule 1: minimum volume (this can cause REFUSE)
    volume_reasons = check_minimum_volume(kpi_name, current_totals, thresholds)
    reasons.extend(volume_reasons)

    # Rule 2: missing days (can cause WARN or REFUSE)
    missing_reasons = check_missing_days(days_present_current, days_expected)
    reasons.extend(missing_reasons)

    # Rule 3: volatility (WARN)
    reasons.extend(check_volatility(daily_values_current))

    # Rule 4: outlier day dominance (WARN)
    reasons.extend(check_outlier_dominance(daily_values_current))

    # Rule 5: tiny change (WARN)
    reasons.extend(check_small_change(percent_change))

    # Decide final status:
    # REFUSE if volume is too low OR missing days coverage is very bad
    has_refuse = any(
        r.startswith("Too little data") or r.startswith("Too many missing days") or r.startswith("Invalid time period")
        for r in reasons
    )

    # WARN if any warning-type reasons exist
    has_warn = any(
        ("missing" in r.lower() and "too many" not in r.lower())
        or ("unstable" in r.lower())
        or ("dominates" in r.lower())
        or ("small" in r.lower())
        for r in reasons
    )

    status = _combine_status(has_refuse, has_warn)

    return UncertaintyReport(status=status, reasons=reasons)
