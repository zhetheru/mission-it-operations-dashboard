"""Create deterministic, synthetic IT asset and support-ticket data.

"Deterministic" means the same random seed produces the same records each time.
That makes testing and portfolio demonstrations repeatable.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
import random

import pandas as pd

# Keep the date and seed fixed so dashboard results are reproducible.
RANDOM_SEED = 20260627
ASSET_COUNT = 500
TICKET_COUNT = 210
TODAY = datetime(2026, 6, 27)

# Fictional sites and organizational sections. These are not real locations.
SITES = [
    "Mission Northstar",
    "Mission Meridian",
    "Mission Harbor",
    "Mission Summit",
    "Mission Atlas",
]
SECTIONS = [
    "Management",
    "Consular",
    "Political-Economic",
    "Public Diplomacy",
    "Regional Security",
    "Facilities",
    "Medical",
]

DEVICE_TYPES = ["Laptop", "Mobile Phone", "Radio", "Printer", "Network Device"]
MANUFACTURERS = {
    "Laptop": ["Dell", "Lenovo", "HP"],
    "Mobile Phone": ["Apple", "Samsung"],
    "Radio": ["Motorola", "Harris"],
    "Printer": ["HP", "Brother"],
    "Network Device": ["Cisco", "Fortinet", "Ubiquiti"],
}

# Repeated values in STATUSES create simple weighting: Active appears three times
# and is therefore more likely than the other options.
STATUSES = ["Active", "Active", "Active", "Repair", "In Storage", "Missing"]
PRIORITIES = ["Critical", "High", "Medium", "Low"]
ISSUE_TYPES = [
    "VPN access",
    "Authentication",
    "Malware alert",
    "Hardware failure",
    "Network latency",
    "Printer outage",
    "Radio battery",
    "Mobile device management",
]


def _risk(warranty_end: datetime, status: str) -> str:
    """Assign a simple lifecycle-risk level for a simulated asset."""
    days_remaining = (warranty_end - TODAY).days

    # Missing and already-expired assets are the highest operational risk.
    if status == "Missing" or days_remaining < 0:
        return "High"

    # An asset nearing warranty loss is a moderate planning priority.
    if days_remaining <= 90:
        return "Medium"

    return "Low"


def generate_assets(
    count: int = ASSET_COUNT,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Return a DataFrame containing fictional asset-inventory records."""
    rng = random.Random(seed)
    rows: list[dict[str, object]] = []

    for number in range(1, count + 1):
        # choices lets us make laptops most common in the fictional organization.
        device = rng.choices(
            DEVICE_TYPES,
            weights=[50, 20, 10, 8, 12],
            k=1,
        )[0]
        status = rng.choice(STATUSES)

        # Device age, warranty duration, and last check-in are generated from
        # plausible ranges for demonstration purposes only.
        purchase_date = TODAY - timedelta(days=rng.randint(45, 1750))
        warranty_end = purchase_date + timedelta(days=rng.choice([730, 1095, 1460]))
        last_check_in = TODAY - timedelta(
            days=rng.choices(
                range(0, 75),
                weights=list(range(75, 0, -1)),
                k=1,
            )[0]
        )

        # A missing device should be stale by definition in this data model.
        if status == "Missing":
            last_check_in = TODAY - timedelta(days=rng.randint(31, 120))

        manufacturer = rng.choice(MANUFACTURERS[device])
        days_since_check_in = (TODAY - last_check_in).days

        rows.append(
            {
                "asset_id": f"MIT-{number:04d}",
                "site": rng.choice(SITES),
                "section": rng.choice(SECTIONS),
                "device_type": device,
                "manufacturer": manufacturer,
                "model": f"{manufacturer}-{rng.randint(100, 999)}",
                # This is a synthetic identifier, not a real serial number.
                "serial_number": f"SN{rng.randint(10_000_000, 99_999_999)}",
                "assigned_to": f"User {rng.randint(1, 390):03d}",
                "status": status,
                "purchase_date": purchase_date.date().isoformat(),
                "warranty_end": warranty_end.date().isoformat(),
                "last_check_in": last_check_in.date().isoformat(),
                "replacement_risk": _risk(warranty_end, status),
                # Inventory is compliant only when the asset is not missing AND
                # its last check-in is within the dashboard's 30-day threshold.
                "inventory_compliant": status != "Missing" and days_since_check_in <= 30,
            }
        )

    return pd.DataFrame(rows)


def generate_tickets(
    assets: pd.DataFrame,
    count: int = TICKET_COUNT,
    seed: int = RANDOM_SEED + 1,
) -> pd.DataFrame:
    """Return synthetic help-desk tickets associated with the asset inventory."""
    rng = random.Random(seed)
    rows: list[dict[str, object]] = []

    # Convert once so selecting a related asset inside the loop is inexpensive.
    asset_records = assets.to_dict("records")

    for number in range(1, count + 1):
        asset = rng.choice(asset_records)
        severity = rng.choices(PRIORITIES, weights=[7, 18, 45, 30], k=1)[0]
        issue = rng.choice(ISSUE_TYPES)
        opened = TODAY - timedelta(days=rng.randint(0, 180), hours=rng.randint(0, 23))

        # Twenty-five percent of tickets stay open to create an active queue.
        is_open = rng.random() < 0.25
        if is_open:
            resolved = None
            resolution_hours = None
            status = rng.choice(["Open", "In Progress", "Awaiting User"])
        else:
            # Use faster target times for higher-severity incidents.
            expected_hours = {
                "Critical": 9,
                "High": 16,
                "Medium": 29,
                "Low": 42,
            }[severity]
            resolution_hours = round(max(0.5, rng.gauss(expected_hours, 8)), 1)
            resolved = opened + timedelta(hours=resolution_hours)
            status = "Resolved"

        # A few common issue categories are eligible to be recurring problems.
        recurring_issue = issue in {
            "VPN access",
            "Network latency",
            "Printer outage",
        } and rng.random() < 0.55

        rows.append(
            {
                "ticket_id": f"INC-{number:05d}",
                "asset_id": asset["asset_id"],
                "site": asset["site"],
                "section": asset["section"],
                "device_type": asset["device_type"],
                "issue_type": issue,
                "severity": severity,
                "status": status,
                "opened_at": opened.strftime("%Y-%m-%d %H:%M:%S"),
                "resolved_at": (
                    resolved.strftime("%Y-%m-%d %H:%M:%S") if resolved else None
                ),
                "resolution_hours": resolution_hours,
                "assigned_group": rng.choice(
                    [
                        "Service Desk",
                        "Network Operations",
                        "Endpoint Support",
                        "Security Operations",
                    ]
                ),
                "recurring_issue": recurring_issue,
            }
        )

    return pd.DataFrame(rows)


def write_data(output_dir: str | Path) -> tuple[Path, Path]:
    """Write asset and ticket CSV files, then return the file paths."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    assets = generate_assets()
    tickets = generate_tickets(assets)

    asset_path = output_dir / "assets.csv"
    ticket_path = output_dir / "tickets.csv"
    assets.to_csv(asset_path, index=False)
    tickets.to_csv(ticket_path, index=False)

    return asset_path, ticket_path


# This lets you run `python -m src.data_generator` from the project root.
if __name__ == "__main__":
    write_data(Path(__file__).parents[1] / "data")
