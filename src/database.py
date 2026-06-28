"""SQLite persistence helpers for the synthetic mission IT data.

SQLite is a lightweight relational database stored in one local file. It is useful
for this portfolio prototype because it demonstrates SQL-backed reporting without
requiring a separate database server.
"""
from __future__ import annotations

from pathlib import Path
import sqlite3

import pandas as pd

# Resolve project locations relative to this file, not the current terminal folder.
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "mission_ops.db"


def build_database(db_path: Path = DB_PATH) -> Path:
    """Load the synthetic CSV seed data into a local SQLite database.

    `if_exists="replace"` intentionally refreshes the two small tables from the
    reproducible source CSVs. In production, use migrations and protected writes.
    """
    assets = pd.read_csv(DATA_DIR / "assets.csv")
    tickets = pd.read_csv(DATA_DIR / "tickets.csv")

    # The context manager automatically closes the connection, even on an error.
    with sqlite3.connect(db_path) as connection:
        assets.to_sql("assets", connection, if_exists="replace", index=False)
        tickets.to_sql("tickets", connection, if_exists="replace", index=False)

    return db_path


def query_table(table_name: str, db_path: Path = DB_PATH) -> pd.DataFrame:
    """Read an approved table into a pandas DataFrame.

    Table names cannot be supplied as SQL parameters. We therefore allow only a
    fixed whitelist before placing the name in the SQL query. This is a small but
    meaningful defensive-coding pattern.
    """
    allowed_tables = {"assets", "tickets"}
    if table_name not in allowed_tables:
        raise ValueError("Only assets and tickets tables are available.")

    # Create the database automatically if a user has not built it yet.
    if not db_path.exists():
        build_database(db_path)

    with sqlite3.connect(db_path) as connection:
        return pd.read_sql_query(f"SELECT * FROM {table_name}", connection)
