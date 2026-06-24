"""Runnable BI dashboard on the same SQLite warehouse.

This is the Power BI dashboard's twin: same data, same questions, but it runs
anywhere with `streamlit run` so a reviewer who does not have Power BI can still
click through the project live.

Run from the project root (after build_db.py):
    streamlit run dashboard/streamlit_dashboard.py
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "sales.db"
SQL_DIR = ROOT / "sql"

st.set_page_config(page_title="Sales & Operations Dashboard", page_icon="📊", layout="wide")


@st.cache_data
def q(sql_file: str) -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    try:
        return pd.read_sql_query((SQL_DIR / sql_file).read_text(), conn)
    finally:
        conn.close()


if not DB_PATH.exists():
    st.error("data/sales.db not found. Run `python scripts/build_db.py` first.")
    st.stop()

st.title("📊 Sales & Operations Dashboard")
st.caption("SQL-first analysis of 2023-2024 sales. Every chart is backed by a query in sql/.")

# --- KPI cards --------------------------------------------------------------
kpi = q("02_kpis.sql").iloc[0]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue", f"${kpi['total_revenue']:,.0f}")
c2.metric("Profit", f"${kpi['total_profit']:,.0f}")
c3.metric("Margin", f"{kpi['profit_margin_pct']:.1f}%")
c4.metric("Avg order value", f"${kpi['avg_order_value']:,.0f}")

st.divider()

# --- Trend + category -------------------------------------------------------
left, right = st.columns(2)
with left:
    st.subheader("Monthly revenue")
    m = q("06_monthly_trend.sql").set_index("order_month")
    st.line_chart(m["revenue"])
with right:
    st.subheader("Revenue by category")
    cat = q("04_revenue_by_category.sql").set_index("category")
    st.bar_chart(cat["revenue"])

# --- Region + growth --------------------------------------------------------
left, right = st.columns(2)
with left:
    st.subheader("Revenue by region")
    reg = q("05_revenue_by_region.sql")
    st.dataframe(reg, use_container_width=True, hide_index=True)
with right:
    st.subheader("Month-over-month growth %")
    mom = q("07_mom_growth.sql").set_index("order_month")
    st.bar_chart(mom["mom_growth_pct"])

st.divider()

# --- Decision layer ---------------------------------------------------------
st.subheader("⚠️ Decision layer: bottom 10% of products by margin")
st.caption("These tie up volume while earning little or losing money. Cut or renegotiate.")
low = q("99_decision_low_margin.sql")


def _highlight(row):
    color = "background-color: #fdecea" if row["margin_pct"] < 0 else ""
    return [color] * len(row)


st.dataframe(low.style.apply(_highlight, axis=1), use_container_width=True, hide_index=True)

with st.expander("Top 10 products and top customers"):
    st.write("**Top products by revenue**")
    st.dataframe(q("03_top_products.sql"), use_container_width=True, hide_index=True)
    st.write("**Top customers by revenue**")
    st.dataframe(q("08_top_customers.sql"), use_container_width=True, hide_index=True)
