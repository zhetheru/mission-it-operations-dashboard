"""Tests for the dashboard's most important KPI calculations."""
import pandas as pd

from src.metrics import calculate_kpis, prepare_assets, prepare_tickets


def test_calculate_kpis_counts_inventory_and_resolution_time():
    """Verify that each KPI is calculated from a very small known dataset."""
    # Two assets: one stale, one missing. Both should be noncompliant.
    assets = prepare_assets(
        pd.DataFrame(
            [
                {
                    "asset_id": "1",
                    "warranty_end": "2026-07-01",
                    "last_check_in": "2026-05-01",
                    "status": "Active",
                    "inventory_compliant": False,
                },
                {
                    "asset_id": "2",
                    "warranty_end": "2025-01-01",
                    "last_check_in": "2026-06-27",
                    "status": "Missing",
                    "inventory_compliant": False,
                },
            ]
        )
    )

    # One ticket is resolved in 12 hours; one critical ticket stays open.
    tickets = prepare_tickets(
        pd.DataFrame(
            [
                {
                    "status": "Resolved",
                    "resolution_hours": 12,
                    "opened_at": "2026-06-01",
                    "resolved_at": "2026-06-01 12:00",
                    "severity": "Medium",
                },
                {
                    "status": "Open",
                    "resolution_hours": None,
                    "opened_at": "2026-06-02",
                    "resolved_at": None,
                    "severity": "Critical",
                },
            ]
        )
    )

    kpis = calculate_kpis(assets, tickets)

    # These assertions describe the expected behavior—not just the current output.
    assert kpis["total_assets"] == 2
    assert kpis["missing_assets"] == 1
    assert kpis["noncompliant_assets"] == 2
    assert kpis["warranty_risk"] == 2
    assert kpis["open_incidents"] == 1
    assert kpis["critical_open"] == 1
    assert kpis["mean_time_to_resolve"] == 12.0
