"""Build the SQLite database from the raw CSVs.

SQLite is used on purpose: it ships with Python (no server to install), the whole
database is a single file anyone can open, and it supports the window functions
the analysis relies on. The exact same SQL runs against Postgres or SQL Server
with only cosmetic changes.

Steps:
  1. Run sql/00_schema.sql to create the star schema.
  2. Load the three CSVs into their tables.
  3. Run sql/01_clean.sql to create the cleaning views.

Run from the project root:
    python scripts/build_db.py
"""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
SQL_DIR = ROOT / "sql"
DB_PATH = ROOT / "data" / "sales.db"


def run_sql_file(conn, path: Path):
    conn.executescript(path.read_text())


def load_csv(conn, table: str, path: Path):
    with open(path, newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)
    placeholders = ",".join("?" for _ in header)
    # Empty strings -> None so SQL sees real NULLs for the cleaning step.
    cleaned = [[(v if v != "" else None) for v in row] for row in rows]
    conn.executemany(
        f"INSERT INTO {table} ({','.join(header)}) VALUES ({placeholders})", cleaned
    )
    print(f"  loaded {table:14s} {len(cleaned):>6} rows")


def main():
    if not (RAW_DIR / "fact_orders.csv").exists():
        raise FileNotFoundError(
            "Raw CSVs missing. Run `python scripts/generate_data.py` first."
        )

    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    try:
        print("1. Creating schema ...")
        run_sql_file(conn, SQL_DIR / "00_schema.sql")

        print("2. Loading raw data ...")
        load_csv(conn, "dim_product", RAW_DIR / "dim_product.csv")
        load_csv(conn, "dim_region", RAW_DIR / "dim_region.csv")
        load_csv(conn, "fact_orders", RAW_DIR / "fact_orders.csv")

        print("3. Building cleaning views ...")
        run_sql_file(conn, SQL_DIR / "01_clean.sql")
        conn.commit()

        raw = conn.execute("SELECT COUNT(*) FROM fact_orders").fetchone()[0]
        clean = conn.execute("SELECT COUNT(*) FROM orders_clean").fetchone()[0]
        print(f"   raw rows={raw}  ->  clean rows={clean}  "
              f"({raw - clean} dropped as dirty)")
        print(f"Database ready at {DB_PATH}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
