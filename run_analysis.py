"""Run every analysis query, print the results, and export them.

For each sql/NN_*.sql analysis file this:
  * runs the query against data/sales.db,
  * prints the result as a table,
  * saves the result to reports/results/NN_*.csv,
and then renders a few charts (reports/figures/) used in the README and as a
preview of what the Power BI / Streamlit dashboard shows.

Run from the project root (after build_db.py):
    python scripts/run_analysis.py
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "sql"
DB_PATH = ROOT / "data" / "sales.db"
RESULTS_DIR = ROOT / "reports" / "results"
FIG_DIR = ROOT / "reports" / "figures"

# Analysis files in run order (schema/clean are handled by build_db.py).
ANALYSIS_FILES = [
    "02_kpis.sql",
    "03_top_products.sql",
    "04_revenue_by_category.sql",
    "05_revenue_by_region.sql",
    "06_monthly_trend.sql",
    "07_mom_growth.sql",
    "08_top_customers.sql",
    "09_discount_impact.sql",
    "10_running_revenue.sql",
    "99_decision_low_margin.sql",
]


def run_query(conn, path: Path) -> pd.DataFrame:
    return pd.read_sql_query(path.read_text(), conn)


def make_charts(results: dict):
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    # Monthly revenue trend.
    m = results["06_monthly_trend.sql"]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(m["order_month"], m["revenue"], marker="o", ms=3)
    ax.set_title("Monthly revenue")
    ax.set_xlabel("Month"); ax.set_ylabel("Revenue")
    ax.tick_params(axis="x", rotation=90)
    fig.tight_layout(); fig.savefig(FIG_DIR / "monthly_revenue.png", dpi=120); plt.close(fig)

    # Revenue by category.
    c = results["04_revenue_by_category.sql"]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(c["category"], c["revenue"])
    ax.set_title("Revenue by category"); ax.set_ylabel("Revenue")
    ax.tick_params(axis="x", rotation=20)
    fig.tight_layout(); fig.savefig(FIG_DIR / "revenue_by_category.png", dpi=120); plt.close(fig)

    # Top 10 products.
    t = results["03_top_products.sql"]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(t["product_name"][::-1], t["revenue"][::-1])
    ax.set_title("Top 10 products by revenue"); ax.set_xlabel("Revenue")
    fig.tight_layout(); fig.savefig(FIG_DIR / "top_products.png", dpi=120); plt.close(fig)

    # Bottom-decile margin products (the decision layer).
    d = results["99_decision_low_margin.sql"]
    fig, ax = plt.subplots(figsize=(7, 4))
    colors = ["#c0392b" if v < 0 else "#e67e22" for v in d["margin_pct"]]
    ax.barh(d["product_name"][::-1], d["margin_pct"][::-1], color=colors[::-1])
    ax.axvline(0, color="black", lw=0.8)
    ax.set_title("Bottom 10% products by margin (cut / review)")
    ax.set_xlabel("Margin %")
    fig.tight_layout(); fig.savefig(FIG_DIR / "low_margin_products.png", dpi=120); plt.close(fig)

    print(f"  charts saved to {FIG_DIR}")


def main():
    if not DB_PATH.exists():
        raise FileNotFoundError("data/sales.db missing. Run scripts/build_db.py first.")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    results = {}
    try:
        for name in ANALYSIS_FILES:
            df = run_query(conn, SQL_DIR / name)
            results[name] = df
            out = RESULTS_DIR / name.replace(".sql", ".csv")
            df.to_csv(out, index=False)
            print(f"\n=== {name} ===")
            print(df.to_string(index=False, max_rows=12))
    finally:
        conn.close()

    print("\nRendering charts ...")
    make_charts(results)
    print("\nAll analysis exported to reports/results/ and reports/figures/.")


if __name__ == "__main__":
    main()
