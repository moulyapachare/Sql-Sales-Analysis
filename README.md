# SQL + Power BI Sales & Operations Analysis

End-to-end analysis of a transactional sales dataset, done **SQL-first**: all
cleaning and analysis happens in SQL, the results feed a Power BI / Streamlit
dashboard, and the project ends with three concrete business recommendations,
including which products to cut.

[![CI](https://github.com/YOUR_USERNAME/sql-sales-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/sql-sales-analysis/actions)
![SQL](https://img.shields.io/badge/SQL-SQLite-blue)
![Power BI](https://img.shields.io/badge/BI-Power%20BI%20%2F%20Streamlit-yellow)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

> Companion project to my [customer churn model](https://github.com/YOUR_USERNAME/telco-customer-churn).
> That one is Python-and-modeling heavy. This one is SQL-and-BI heavy. Together
> they cover the full analyst stack: extract and clean in SQL, analyze,
> visualize, recommend.

---

## The point of this project

Most dashboard projects stop at "here is what happened." This one goes one step
further to "here is what to do about it." All the analysis lives in SQL (not
drag-and-drop), and the final page flags the **bottom 10% of products by margin**
and says whether to cut or renegotiate each one. That decision layer is the part
that turns a report into something a manager can act on.

## What it answers

Ten business questions, each a standalone query in `sql/`:

| # | Question | Query | SQL technique |
|---|----------|-------|---------------|
| 1 | How big is the business (revenue, profit, AOV)? | `02_kpis.sql` | aggregate |
| 2 | Top 10 products by revenue? | `03_top_products.sql` | GROUP BY, rank, LIMIT |
| 3 | Revenue and margin by category? | `04_revenue_by_category.sql` | GROUP BY, subquery |
| 4 | Which regions perform best? | `05_revenue_by_region.sql` | JOIN, GROUP BY |
| 5 | Monthly revenue trend? | `06_monthly_trend.sql` | date grouping |
| 6 | Month-over-month growth %? | `07_mom_growth.sql` | `LAG()` window |
| 7 | Top customers and their share? | `08_top_customers.sql` | CTE, subquery |
| 8 | Do discounts pay off? | `09_discount_impact.sql` | CASE banding |
| 9 | Cumulative revenue to date? | `10_running_revenue.sql` | running-total window |
| 10 | Which products to cut? | `99_decision_low_margin.sql` | `NTILE(10)` window |

## Headline results

From the synthetic dataset (5,970 clean orders, 2023-2024):

- **$3.42M revenue at a 32.9% margin.**
- **Electronics drives 57% of revenue** at a healthy 35.7% margin.
- **Four products sell at a loss.** Worst is one electronics SKU losing $10.8K on
  $260K of revenue (cost set too high).
- **Deep discounts do not pay.** Margin falls from 37.5% (no discount) to 22.8%
  (16-20% band) for roughly the same order count.

Full write-up and the three recommendations: [reports/recommendations.md](reports/recommendations.md).

<p align="center">
  <img src="reports/figures/monthly_revenue.png" width="48%" />
  <img src="reports/figures/revenue_by_category.png" width="48%" />
  <img src="reports/figures/top_products.png" width="48%" />
  <img src="reports/figures/low_margin_products.png" width="48%" />
</p>

## Quickstart

```bash
pip install -r requirements.txt

python scripts/generate_data.py     # reproducible synthetic sales data
python scripts/build_db.py          # build SQLite warehouse + cleaning views
python scripts/run_analysis.py      # run all 10 queries, export CSVs + charts

streamlit run dashboard/streamlit_dashboard.py   # interactive dashboard
```

No database server to install. SQLite ships with Python.

## How the SQL is organised

```
sql/
├── 00_schema.sql            star schema (2 dimensions + 1 fact table)
├── 01_clean.sql             cleaning VIEW + an economics VIEW (revenue/cost/profit)
├── 02_kpis.sql ... 10_*.sql nine business-question queries
└── 99_decision_low_margin.sql   the "what to cut" decision query
```

The cleaning step does not delete from the raw table. It builds an
`orders_clean` view that drops duplicates, negative quantities and rows with no
region, and an `order_economics` view that pre-computes revenue, cost and profit
per order line. Every analysis query reads from those views, so the business
logic lives in exactly one place.

## The BI layer

The `.pbix` file is binary, so it is not committed. The dashboard is documented
and reproduced three ways:

- **[dashboard/powerbi_build_guide.md](dashboard/powerbi_build_guide.md)** -
  step-by-step rebuild in Power BI, with both a CSV-import and a live-SQLite path.
- **[dashboard/dax_measures.md](dashboard/dax_measures.md)** - the DAX measures
  (Revenue, Margin %, MoM Growth, Cumulative Revenue), shown next to their SQL
  equivalents.
- **[dashboard/streamlit_dashboard.py](dashboard/streamlit_dashboard.py)** - a
  fully runnable dashboard on the same SQLite data, for anyone without Power BI.

## Project structure

```
sql-sales-analysis/
├── data/
│   ├── raw/                 generated CSVs (gitignored)
│   └── README.md            dataset + schema description
├── sql/                     all schema, cleaning and analysis queries
├── scripts/
│   ├── generate_data.py     create reproducible synthetic data
│   ├── build_db.py          load CSVs into SQLite, build views
│   └── run_analysis.py      run queries, export results + charts
├── dashboard/               Power BI guide, DAX, runnable Streamlit app
├── reports/
│   ├── figures/             generated charts
│   ├── results/             one CSV per query
│   └── recommendations.md   findings + 3 recommendations
├── requirements.txt
└── .github/workflows/ci.yml runs the whole pipeline on every push
```

## Talking points for an interview

- **SQL-first, not dashboard-first.** Cleaning, joins and window functions
  (`LAG`, `NTILE`, running `SUM OVER`) all happen in SQL, not in the BI tool.
- **Views over deletes.** Raw data stays auditable; cleaning rules live in one
  view that every query reuses.
- **Star schema.** Facts hold the numbers, dimensions hold the attributes you
  group and filter by.
- **Same metric in two languages.** Each KPI exists as both a SQL window query
  and a DAX measure.
- **A decision, not just a report.** The bottom-decile margin query names the
  products to cut, with a recommendation per row.

## Tech stack

SQL (SQLite, portable to Postgres / SQL Server), Python (pandas, numpy,
matplotlib), Power BI (DAX), Streamlit, GitHub Actions.

## License

MIT. See [LICENSE](LICENSE).
