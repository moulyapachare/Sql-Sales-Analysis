# Power BI dashboard build guide

The SQL layer does the heavy lifting. Power BI sits on top purely to visualise.
This guide rebuilds the dashboard from scratch in about 20 minutes. (The `.pbix`
file is binary and not committed; the charts in `reports/figures/` show the same
views so a reviewer sees the result without opening Power BI.)

## 1. Get the data in

You have two options, both fine to talk about in an interview:

**Option A - load the CSV results (simplest).**
Power BI Desktop -> Get Data -> Text/CSV -> load every file in
`reports/results/`. Each query result becomes a table.

**Option B - connect live to SQLite (more impressive).**
Install the SQLite ODBC driver, then Get Data -> ODBC -> point it at
`data/sales.db`. Import the `order_economics` view and build the measures below
yourself in DAX. This shows you can model, not just chart pre-aggregated CSVs.

If you use Option B, import `order_economics` as your single fact table.

## 2. Measures (DAX)

See `dax_measures.md` for the copy-paste measures (Total Revenue, Total Profit,
Margin %, AOV, MoM Growth %).

## 3. Pages and visuals

**Page 1 - Executive overview**
- Four KPI cards across the top: Total Revenue, Total Profit, Margin %, Avg Order Value.
- Line chart: Revenue by Month (`order_month` on axis, `Total Revenue` value).
- Bar chart: Revenue by Category.
- Map or bar: Revenue by Region / Country.
- Slicers: Category, Region, Year.

**Page 2 - Trend and growth**
- Line chart: Month-over-Month Growth % (uses the MoM measure).
- Area chart: Cumulative Revenue.
- Bar chart: Revenue by Discount Band (from `09_discount_impact`).

**Page 3 - Decision view (the differentiator)**
- Table: bottom-decile products from `99_decision_low_margin` with conditional
  formatting (red where margin % < 0).
- Card: count of products recommended to cut.
- Short text box with the three recommendations from `reports/recommendations.md`.

## 4. Design notes

- Keep one colour for revenue, one for profit, red reserved for losses.
- Sort bars by value, not alphabetically.
- Title every page with the question it answers, not the chart type.

The point of Page 3 is the part most dashboards skip: it turns the report into a
decision (what to cut), which is what makes this project stand out.
