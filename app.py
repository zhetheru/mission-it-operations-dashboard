"""Interactive Streamlit dashboard for the Mission IT Operations portfolio project.

This application uses fictional, reproducible data. It is designed to demonstrate
IT asset operations, service-management analytics, and reporting—not to connect
to real government or organizational systems.
"""
from __future__ import annotations

# Path lets us build file locations that work on Windows, macOS, and Linux.
from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

# ROOT is the folder containing app.py. We use it to locate data/ and src/.
ROOT = Path(__file__).resolve().parent

# Add the project folder to Python's import path so app.py can import src modules.
sys.path.append(str(ROOT))

# Import our project's reusable helper functions.
from src.data_generator import write_data
from src.database import build_database, query_table
from src.metrics import (
    calculate_kpis,
    prepare_assets,
    prepare_tickets,
    recommended_actions,
)

# Streamlit configuration must be the first Streamlit command in the app.
st.set_page_config(
    page_title="Mission IT Operations Dashboard",
    page_icon="🛡️",
    layout="wide",
)


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Create the local sample data when needed, then return cleaned DataFrames.

    Streamlit re-runs the script after every filter change. Caching this function
    prevents unnecessary file/database work while the source data is unchanged.
    """
    data_dir = ROOT / "data"
    asset_csv = data_dir / "assets.csv"
    ticket_csv = data_dir / "tickets.csv"

    # First-run setup: generate the two synthetic CSV files only if they are absent.
    if not asset_csv.exists() or not ticket_csv.exists():
        write_data(data_dir)

    # Rebuild the small SQLite database from the reproducible CSV seed files.
    build_database()

    # Query each table, then convert date/number fields before analysis.
    assets = prepare_assets(query_table("assets"))
    tickets = prepare_tickets(query_table("tickets"))
    return assets, tickets


# Load data once and reuse it everywhere below.
assets, tickets = load_data()

# ----- Page heading -----
st.title("🛡️ Mission IT Operations Dashboard")
st.caption(
    "Synthetic data only — a portfolio prototype for asset accountability, "
    "help-desk operations, and service-readiness analytics."
)

# ----- Sidebar filters -----
# We start every filter with every option selected. This makes the opening view
# show the entire fictional organization instead of accidentally showing nothing.
with st.sidebar:
    st.header("Operational Filters")
    selected_sites = st.multiselect(
        "Site",
        options=sorted(assets["site"].unique()),
        default=sorted(assets["site"].unique()),
    )
    selected_sections = st.multiselect(
        "Section",
        options=sorted(assets["section"].unique()),
        default=sorted(assets["section"].unique()),
    )
    selected_devices = st.multiselect(
        "Device type",
        options=sorted(assets["device_type"].unique()),
        default=sorted(assets["device_type"].unique()),
    )

# Apply the same operational filters to both assets and service tickets.
# .isin(...) means: keep rows whose value exists in the selected list.
filtered_assets = assets[
    assets["site"].isin(selected_sites)
    & assets["section"].isin(selected_sections)
    & assets["device_type"].isin(selected_devices)
].copy()

filtered_tickets = tickets[
    tickets["site"].isin(selected_sites)
    & tickets["section"].isin(selected_sections)
    & tickets["device_type"].isin(selected_devices)
].copy()

# Calculate the summary values once so every KPI card uses consistent logic.
kpis = calculate_kpis(filtered_assets, filtered_tickets)

# ----- KPI cards -----
metric_columns = st.columns(4)
metric_columns[0].metric("Managed assets", f"{kpis['total_assets']:,}")
metric_columns[1].metric(
    "Open incidents",
    f"{kpis['open_incidents']:,}",
    help="All tickets whose status is not Resolved.",
)
metric_columns[2].metric("Critical unresolved", f"{kpis['critical_open']:,}")
metric_columns[3].metric(
    "Mean time to resolve",
    f"{kpis['mean_time_to_resolve']:.1f} hrs",
)

alert_columns = st.columns(3)
alert_columns[0].metric(
    "Inventory exceptions",
    kpis["noncompliant_assets"],
    help="Assets marked missing or not verified within 30 days.",
)
alert_columns[1].metric("Missing devices", kpis["missing_assets"])
alert_columns[2].metric("Warranty risk (≤90 days)", kpis["warranty_risk"])

st.divider()

# ----- Chart row 1: open incidents and warranty exposure -----
left, right = st.columns(2)

with left:
    # Reindex makes sure every severity appears, even when a user filter gives
    # a severity category zero incidents. That keeps chart order stable.
    severity_order = ["Critical", "High", "Medium", "Low"]
    severity = (
        filtered_tickets[filtered_tickets["status"] != "Resolved"]
        .groupby("severity")
        .size()
        .reindex(severity_order, fill_value=0)
        .reset_index(name="open_incidents")
    )
    severity_chart = px.bar(
        severity,
        x="severity",
        y="open_incidents",
        title="Open incidents by severity",
        text_auto=True,
    )
    st.plotly_chart(severity_chart, use_container_width=True)

with right:
    # pd.cut converts a numeric days-to-warranty value into understandable bands.
    warranty = (
        filtered_assets.assign(
            warranty_band=pd.cut(
                filtered_assets["days_to_warranty_end"],
                bins=[-9999, 0, 90, 365, 9999],
                labels=["Expired", "≤90 days", "91–365 days", ">365 days"],
            )
        )
        .groupby("warranty_band", observed=False)
        .size()
        .reset_index(name="assets")
    )
    warranty_chart = px.bar(
        warranty,
        x="warranty_band",
        y="assets",
        title="Warranty and replacement exposure",
        text_auto=True,
    )
    st.plotly_chart(warranty_chart, use_container_width=True)

# ----- Chart row 2: recurring issues and ticket volume -----
left, right = st.columns(2)

with left:
    # bool conversion protects us if recurring_issue was read from CSV as text.
    recurring = (
        filtered_tickets[filtered_tickets["recurring_issue"].astype(bool)]
        .groupby("issue_type")
        .size()
        .sort_values(ascending=False)
        .reset_index(name="recurring_tickets")
    )
    recurring_chart = px.bar(
        recurring,
        x="recurring_tickets",
        y="issue_type",
        orientation="h",
        title="Recurring issues requiring root-cause review",
    )
    st.plotly_chart(recurring_chart, use_container_width=True)

with right:
    # Convert each ticket open time to a YYYY-MM month, then count tickets per month.
    ticket_trend = (
        filtered_tickets.assign(
            month=filtered_tickets["opened_at"].dt.to_period("M").astype(str)
        )
        .groupby("month")
        .size()
        .reset_index(name="tickets")
    )
    trend_chart = px.line(
        ticket_trend,
        x="month",
        y="tickets",
        markers=True,
        title="Ticket volume trend",
    )
    st.plotly_chart(trend_chart, use_container_width=True)

# ----- Operational recommendations -----
st.subheader("Operational recommendations")
for action in recommended_actions(filtered_assets, filtered_tickets):
    st.info(action)

# ----- Asset exceptions table and export -----
st.subheader("Priority asset exceptions")

# A priority exception is missing, has not checked in for 30+ days, or has a
# warranty ending within 90 days. The .copy() makes later sorting safe.
exceptions = filtered_assets[
    (filtered_assets["status"] == "Missing")
    | (filtered_assets["days_since_check_in"] > 30)
    | (filtered_assets["days_to_warranty_end"] <= 90)
].copy()

# Display only decision-useful fields in a reader-friendly order.
exception_columns = [
    "asset_id",
    "site",
    "section",
    "device_type",
    "status",
    "last_check_in",
    "days_since_check_in",
    "warranty_end",
    "days_to_warranty_end",
    "replacement_risk",
]
exceptions = exceptions[exception_columns].sort_values(
    ["status", "days_to_warranty_end"]
)

st.dataframe(exceptions, use_container_width=True, hide_index=True)
st.download_button(
    "Export filtered asset exceptions",
    data=exceptions.to_csv(index=False).encode("utf-8"),
    file_name="asset_exceptions.csv",
    mime="text/csv",
)

# ----- Active incident table and export -----
st.subheader("Active incident queue")
active_tickets = filtered_tickets[
    filtered_tickets["status"] != "Resolved"
].copy()

active_ticket_columns = [
    "ticket_id",
    "site",
    "section",
    "asset_id",
    "issue_type",
    "severity",
    "status",
    "opened_at",
    "assigned_group",
]
active_tickets = active_tickets[active_ticket_columns].sort_values(
    "opened_at", ascending=False
)

st.dataframe(active_tickets, use_container_width=True, hide_index=True)
st.download_button(
    "Export active incidents",
    data=active_tickets.to_csv(index=False).encode("utf-8"),
    file_name="active_incidents.csv",
    mime="text/csv",
)
