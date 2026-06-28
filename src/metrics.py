"""KPI, exception, and operational-recommendation calculations."""
from __future__ import annotations

import pandas as pd


# The fixed as-of date matches the reproducible synthetic dataset.
DEFAULT_AS_OF_DATE = "2026-06-27"


def prepare_assets(
    assets: pd.DataFrame,
    as_of: str = DEFAULT_AS_OF_DATE,
) -> pd.DataFrame:
    """Convert asset date strings and calculate analysis-ready numeric fields."""
    frame = assets.copy()

    # CSV files store dates as text. Convert them before subtracting dates.
    frame["warranty_end"] = pd.to_datetime(frame["warranty_end"])
    frame["last_check_in"] = pd.to_datetime(frame["last_check_in"])

    cutoff = pd.Timestamp(as_of)
    frame["days_to_warranty_end"] = (frame["warranty_end"] - cutoff).dt.days
    frame["days_since_check_in"] = (cutoff - frame["last_check_in"]).dt.days

    return frame


def prepare_tickets(tickets: pd.DataFrame) -> pd.DataFrame:
    """Convert ticket date and duration fields to analysis-ready data types."""
    frame = tickets.copy()
    frame["opened_at"] = pd.to_datetime(frame["opened_at"])
    frame["resolved_at"] = pd.to_datetime(frame["resolved_at"])

    # `errors="coerce"` turns blank unresolved values into NaN instead of crashing.
    frame["resolution_hours"] = pd.to_numeric(
        frame["resolution_hours"],
        errors="coerce",
    )

    return frame


def calculate_kpis(
    assets: pd.DataFrame,
    tickets: pd.DataFrame,
) -> dict[str, float | int]:
    """Return the dashboard's core numerical KPIs.

    Mean time to resolve (MTTR) uses completed tickets only. Open tickets have no
    final resolution time and therefore should not be included in that average.
    """
    resolved_durations = tickets.loc[
        tickets["status"] == "Resolved",
        "resolution_hours",
    ].dropna()

    open_tickets = tickets[tickets["status"] != "Resolved"]

    return {
        "total_assets": int(len(assets)),
        "missing_assets": int((assets["status"] == "Missing").sum()),
        "noncompliant_assets": int((~assets["inventory_compliant"].astype(bool)).sum()),
        # This includes expired assets because expired is more urgent than ≤90 days.
        "warranty_risk": int((assets["days_to_warranty_end"] <= 90).sum()),
        "open_incidents": int(len(open_tickets)),
        "critical_open": int((open_tickets["severity"] == "Critical").sum()),
        "mean_time_to_resolve": (
            round(float(resolved_durations.mean()), 1)
            if not resolved_durations.empty
            else 0.0
        ),
    }


def recommended_actions(
    assets: pd.DataFrame,
    tickets: pd.DataFrame,
) -> list[str]:
    """Convert dashboard evidence into concise, prioritized next actions."""
    kpis = calculate_kpis(assets, tickets)
    actions: list[str] = []

    if kpis["missing_assets"]:
        actions.append(
            f"Reconcile {kpis['missing_assets']} missing asset(s) and escalate "
            "records not checked in within 30 days."
        )

    if kpis["warranty_risk"]:
        actions.append(
            f"Prioritize procurement planning for {kpis['warranty_risk']} device(s) "
            "with warranty coverage ending within 90 days."
        )

    recurring = tickets[tickets["recurring_issue"].astype(bool)]
    if not recurring.empty:
        leading_issue = recurring["issue_type"].value_counts().idxmax()
        actions.append(
            f"Run root-cause analysis for recurring {leading_issue.lower()} "
            "tickets and publish a support playbook."
        )

    if kpis["critical_open"]:
        actions.append(
            f"Assign an incident commander to {kpis['critical_open']} unresolved "
            "critical incident(s) and update stakeholders."
        )

    return actions or [
        "No immediate operational action is indicated by the current filtered data."
    ]
