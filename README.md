# Mission IT Operations Dashboard

> **Portfolio prototype — all data is synthetic.** This project does not use State Department data, systems, operational procedures, credentials, or real personal information.

An interactive Streamlit dashboard that models how a distributed IT support team could monitor asset accountability, service tickets, warranty exposure, and operational risk across fictional sites.

![Local dashboard preview](assets/dashboard_preview.png)

## 1. Business problem

IT operations teams often manage assets and support requests across multiple locations. When asset records, warranty dates, device check-ins, and ticket logs live in disconnected spreadsheets, it becomes harder to identify missing equipment, recurring failures, unresolved critical work, and replacement needs early enough to act.

This prototype transforms synthetic asset and ticket records into decision-ready operational KPIs, visualizations, recommendations, and exportable exception lists.

## 2. Portfolio context

This project extends prior device-tracking and operations-improvement experience in hospitality into a formal enterprise IT-operations scenario. It is intentionally framed as a fictional mission-like environment and does not claim use by, affiliation with, or endorsement from the U.S. Department of State.

## 3. What this project demonstrates

- **IT systems administration:** asset lifecycle tracking, user assignment, inventory status, warranty monitoring, and replacement planning.
- **Business analytics:** KPIs, issue trends, mean time to resolve (MTTR), exception reporting, and recommendations.
- **Cybersecurity mindset:** incident-severity triage, audit-friendly exports, synthetic-data handling, and a least-privilege-oriented data scope.
- **Project management:** measurable operational risks, prioritized actions, assumptions, and a future improvement roadmap.

## 4. Architecture

```mermaid
flowchart LR
    A[Synthetic asset CSV] --> B[SQLite operational data store]
    C[Synthetic ticket CSV] --> B
    B --> D[Python / Pandas KPI layer]
    D --> E[Streamlit dashboard]
    E --> F[Asset exception export]
    E --> G[Active incident export]
```

## 5. Features

- Tracks **500 simulated IT assets**: laptops, phones, radios, printers, and network devices.
- Filters data by fictional site, organizational section, and device type.
- Surfaces missing assets, stale check-ins, warranty exposure, unresolved incidents, severity, MTTR, and recurring issue categories.
- Generates operational recommendations from the filtered data.
- Exports asset exceptions and active incidents as CSV files.
- Seeds a lightweight SQLite database from reproducible CSV sample data.

## 6. Technology stack

| Tool | Purpose |
|---|---|
| Python 3.10+ | Application language |
| Streamlit | Interactive web dashboard |
| Pandas | Data cleaning, transformation, and KPI calculations |
| SQLite | Local relational database |
| Plotly | Interactive charts |
| Pytest | Automated KPI tests |
| Git and GitHub | Version control and portfolio hosting |

## 7. Local setup

### Prerequisites

Install Python 3.10 or newer, Git, and Visual Studio Code. In VS Code, install the **Python** extension by Microsoft.

### Run the application

```bash
# 1. Clone your own repository after it is pushed to GitHub.
git clone https://github.com/zhetheru/mission-it-operations-dashboard.git
cd mission-it-operations-dashboard

# 2. Create and activate a private project environment.
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

# 3. Install the project libraries.
pip install -r requirements.txt

# 4. Build the reproducible sample data and local SQLite database.
python -m src.data_generator
python -c "from src.database import build_database; build_database()"

# 5. Verify core KPI logic.
python -m pytest

# 6. Start the dashboard.
streamlit run app.py
```

Open the local URL shown by Streamlit, usually `http://localhost:8501`.

## 8. Project structure

```text
mission-it-operations-dashboard/
├── app.py                    # Streamlit user interface and charts
├── assets/
│   └── dashboard_preview.png # Local screenshot for the README
├── data/
│   ├── assets.csv            # Synthetic asset inventory
│   ├── tickets.csv           # Synthetic help-desk tickets
│   └── mission_ops.db        # Local SQLite database
├── docs/
│   └── BUILD_WALKTHROUGH.md  # Step-by-step learning guide
├── src/
│   ├── data_generator.py     # Reproducible sample-data generator
│   ├── database.py           # SQLite build/query helpers
│   └── metrics.py            # KPI and recommendation logic
├── tests/
│   └── test_metrics.py       # Automated KPI test
├── requirements.txt          # Python dependencies
├── .gitignore                # Files Git should not upload
├── LICENSE                   # MIT license
└── README.md                 # Project documentation
```

## 9. Security and data considerations

- All records are generated deterministically and are fictional.
- No real people, locations, asset serial numbers, passwords, secrets, or government data are included.
- The project deliberately does **not** perform scanning, remote control, surveillance, penetration testing, or offensive security functions.
- In production, the system would require SSO, role-based access control, encryption in transit and at rest, centralized audit logs, vetted retention controls, secret management, and a protected database service rather than local CSV and SQLite files.

## 10. Example operational findings

The supplied sample dataset can identify inventory exceptions, warranty exposure, recurring support categories, and unresolved incidents. A realistic team could use this evidence to:

1. Reconcile devices not checked in within 30 days.
2. Plan lifecycle replacements before warranty loss disrupts service.
3. Root-cause recurring ticket categories and publish support playbooks.
4. Escalate unresolved critical incidents through a documented response workflow.

## 11. Testing

Run the test suite with:

```bash
python -m pytest
```

The included test verifies that the KPI layer correctly counts inventory exceptions, missing devices, warranty risk, open critical incidents, and mean time to resolve.

## 12. Future improvements

- Replace CSV seed data with PostgreSQL and managed database migrations.
- Add role-based authentication and an asset check-in workflow.
- Integrate an approved ticketing platform through an API.
- Add SLA breach alerts, scheduled reporting, and GitHub Actions CI.
- Deploy in a hardened environment with secret management and centralized logging.

## 13. Resume-ready bullet

> Built an IT asset and incident-management dashboard using Python, SQLite, Streamlit, and Plotly to monitor 500 simulated mission devices, ticket severity, warranty risk, inventory compliance, and service-resolution KPIs; generated operational recommendations and exportable exception reports to improve accountability and response time.
