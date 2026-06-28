# Intermediate Build Walkthrough: Mission IT Operations Dashboard

This guide explains how to build the project yourself, what each application does, and why each file exists. Every dataset is fictional and generated locally.

## Applications you will use

1. **Google Chrome or Microsoft Edge** — create/view the GitHub repository and run the local Streamlit page.
2. **Visual Studio Code** — create files, edit Python, use source control, and open an integrated terminal.
3. **Python 3.10+** — executes the dashboard, data generator, and tests.
4. **PowerShell** (through VS Code's terminal) — runs installation, test, and Git commands.
5. **Git** — tracks project history locally.
6. **GitHub** — hosts the final portfolio repository.

## Skills the project demonstrates

- IT asset management
- Incident and service-management reporting
- Basic SQL/SQLite data persistence
- Business analytics and KPI design
- Security-aware documentation and safe synthetic-data practices
- Version control, testing, and deployment readiness

## What you will build

The dashboard reads synthetic asset and help-desk ticket data, stores it in SQLite, calculates KPIs with Pandas, and presents the results through Streamlit. Users can filter fictional sites, sections, and device types, then export exceptions and unresolved tickets.

## Important terminology

| Term | Meaning in this project |
|---|---|
| **Asset** | A managed technology item, such as a laptop, phone, radio, printer, or network device. |
| **Asset lifecycle** | The stages of an asset: acquisition, assignment, active use, repair, storage, and replacement. |
| **Inventory compliance** | Whether an asset has been verified according to the project rule: not missing and checked in within 30 days. |
| **Incident** | A support ticket describing an interruption or degradation of IT service. |
| **Severity** | Priority level used to help decide what should be handled first. |
| **MTTR** | Mean Time To Resolve: the average number of hours required to close resolved tickets. |
| **KPI** | Key Performance Indicator: a measurable value used to evaluate operations. |
| **Warranty exposure** | The risk created when device coverage is ending soon or has expired. |
| **Exception report** | A focused list of records needing attention, not a dump of every record. |
| **Root-cause analysis** | Investigating the underlying reason a problem keeps recurring. |
| **Synthetic data** | Invented data designed for testing and portfolio demonstration. |
| **SQLite** | A compact relational database stored in a single local `.db` file. |
| **Streamlit** | A Python framework that turns data scripts into interactive web apps. |
| **README** | The repository front page explaining the project, value, setup, and limitations. |

## Step-by-step build sequence

### Step 1: Install and verify the tools

In PowerShell, confirm Python and Git work:

```powershell
python --version
git --version
```

If PowerShell says it cannot find either command, install Python from python.org and Git from git-scm.com, then restart VS Code.

### Step 2: Create the GitHub repository

On GitHub, create a **public** repository named `mission-it-operations-dashboard`.

Do **not** add a README, `.gitignore`, or license in GitHub during creation. You will add the project files from VS Code so your first commit represents the complete working application.

### Step 3: Open the project in Visual Studio Code

Download/extract the project folder, then use **File → Open Folder** in VS Code. Select the folder named `mission-it-operations-dashboard`.

Open **Terminal → New Terminal**. The terminal should show that you are working from the project folder.

### Step 4: Create a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

A virtual environment isolates this project's libraries from the rest of your computer. Once activated, your terminal prompt should start with `(.venv)`.

If the activation script is blocked, run this once in PowerShell, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Step 5: Install libraries

```powershell
pip install -r requirements.txt
```

This reads `requirements.txt` and installs:

- `streamlit` for the web dashboard
- `pandas` for tabular data and calculations
- `plotly` for charts
- `pytest` for automated tests

### Step 6: Understand the project folders before you code

- `src/` contains reusable logic, separated from the user interface.
- `data/` contains generated CSV files and the SQLite database.
- `tests/` checks critical calculations.
- `assets/` contains README images.
- `docs/` holds learning and implementation notes.
- `app.py` assembles the dashboard people interact with.

This separation makes the project easier to test, extend, and explain to recruiters.

### Step 7: Generate synthetic data

```powershell
python -m src.data_generator
```

This runs the `if __name__ == "__main__"` block in `src/data_generator.py`. It creates 500 fictional asset records and 210 fictional ticket records in `data/assets.csv` and `data/tickets.csv`.

The code uses a fixed random seed. The same seed produces the same rows, which makes the demo repeatable.

### Step 8: Build the local SQLite database

```powershell
python -c "from src.database import build_database; build_database()"
```

This loads each CSV file into a table in `data/mission_ops.db`:

- `assets.csv` becomes the `assets` table.
- `tickets.csv` becomes the `tickets` table.

The dashboard uses this small SQLite layer to demonstrate database-backed reporting instead of reading only raw spreadsheets.

### Step 9: Run the test before starting the application

```powershell
python -m pytest
```

Testing first confirms your most important calculations work before you look at visual charts. A pretty chart built on incorrect math is a very expensive lie.

### Step 10: Launch the Streamlit dashboard

```powershell
streamlit run app.py
```

Streamlit starts a local web server and opens the dashboard in your browser. The default address is usually `http://localhost:8501`.

Explore the sidebar filters, select a single site, inspect the exception table, and use the CSV export buttons.

### Step 11: Explain the results like an analyst

When showing the dashboard, do not simply say “I made a dashboard.” Use this structure:

1. **Problem:** Asset and ticket data in separate files makes risk hard to see.
2. **Method:** I created reproducible synthetic data, stored it in SQLite, calculated KPIs in Pandas, and presented results in Streamlit.
3. **Evidence:** The dashboard surfaces stale device check-ins, warranty exposure, unresolved incidents, and recurring issues.
4. **Action:** A manager can reconcile exceptions, plan replacements, and run root-cause analysis for recurring support problems.
5. **Limitation:** The dataset is synthetic and the app is a portfolio prototype, not a production system.

### Step 12: Commit and push to GitHub

Run these commands in the VS Code terminal after you replace the repository URL with your repository's URL:

```powershell
git init -b main
git add .
git commit -m "Build mission IT operations dashboard"
git remote add origin https://github.com/zhetheru/mission-it-operations-dashboard.git
git push -u origin main
```

What each command does:

- `git init -b main`: creates a local Git repository with `main` as the first branch.
- `git add .`: stages all project files for the next snapshot.
- `git commit -m ...`: saves a named snapshot in local Git history.
- `git remote add origin ...`: connects your local project to the GitHub repository.
- `git push -u origin main`: uploads the branch and remembers the connection for future pushes.

### Step 13: Make a second, meaningful commit

After you have run the dashboard, make one small improvement such as adding a filter description, a screenshot, or a test. Then run:

```powershell
git add .
git commit -m "Document dashboard setup and add preview"
git push
```

Two intentional commits look more authentic and professional than one giant mystery upload.

## README terminology and recommended section order

A good README answers the questions a recruiter has before they read your code.

1. **Title:** clear project name.
2. **Synthetic-data disclaimer:** says exactly what is fictional and excluded.
3. **One-paragraph description:** what the app does in plain English.
4. **Business problem:** why the tool matters operationally.
5. **Portfolio context:** connects the project to your experience without overstating it.
6. **Skills demonstrated:** translates technical work into job-relevant capabilities.
7. **Architecture:** shows data flow from source to dashboard/export.
8. **Features:** lists concrete functionality.
9. **Technology stack:** identifies tools and why they were used.
10. **Local setup:** lets another person run the project.
11. **Project structure:** helps reviewers navigate quickly.
12. **Security and data considerations:** shows professional judgment.
13. **Findings/recommendations:** proves you can interpret data, not just display it.
14. **Testing:** proves you verified core behavior.
15. **Future improvements:** demonstrates practical next-step thinking.
16. **Resume bullet:** makes reuse effortless during applications.

## Common issues and fixes

### `python` is not recognized

Close and reopen VS Code after installing Python. Then select the installed interpreter using **Ctrl+Shift+P → Python: Select Interpreter**.

### PowerShell blocks `.venv\Scripts\Activate.ps1`

Run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### `streamlit` is not recognized

Confirm `(.venv)` appears in the prompt, then run:

```powershell
pip install -r requirements.txt
python -m streamlit run app.py
```

### The page runs but looks unchanged after modifying data

Streamlit caches `load_data()`. Use the three-dot menu in the upper-right of the Streamlit page and choose **Clear cache**, then rerun the app.

### GitHub asks for a password

GitHub no longer accepts account passwords for Git over HTTPS. Complete sign-in through the browser prompt or use GitHub Desktop. You may need to use a personal access token if Git asks for credentials in the terminal.

## Optional upgrade ideas after the first GitHub push

1. Add a date filter for the ticket trend.
2. Add a section-level SLA target and a breach indicator.
3. Add a small SQL query screen for the top five most common incident categories.
4. Add a GitHub Actions workflow that runs `pytest` automatically on every push.
5. Deploy the Streamlit app through Streamlit Community Cloud after confirming that only synthetic data is included.
