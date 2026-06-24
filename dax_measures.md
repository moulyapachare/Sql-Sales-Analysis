# DAX measures

Copy these into Power BI if you connect live to the `order_economics` view
(Option B in the build guide). They reproduce the same numbers the SQL queries
return, but recomputed by Power BI so slicers update them interactively.

```dax
Total Revenue = SUM(order_economics[revenue])

Total Profit = SUM(order_economics[profit])

Total Cost = SUM(order_economics[cost])

Order Count = DISTINCTCOUNT(order_economics[order_id])

Customer Count = DISTINCTCOUNT(order_economics[customer_id])

Margin % =
DIVIDE([Total Profit], [Total Revenue], 0)

Avg Order Value =
DIVIDE([Total Revenue], [Order Count], 0)

Units Sold = SUM(order_economics[quantity])
```

Month-over-month growth needs a proper date column. If you import `order_date`
as a date and mark a date table, this works:

```dax
Revenue Prev Month =
CALCULATE([Total Revenue], DATEADD('Date'[Date], -1, MONTH))

MoM Growth % =
DIVIDE([Total Revenue] - [Revenue Prev Month], [Revenue Prev Month], BLANK())
```

Cumulative revenue (running total):

```dax
Cumulative Revenue =
CALCULATE(
    [Total Revenue],
    FILTER(
        ALLSELECTED('Date'[Date]),
        'Date'[Date] <= MAX('Date'[Date])
    )
)
```

Tip for the interview: the SQL version uses `LAG()` and
`SUM() OVER (ORDER BY ...)`; the DAX version uses `DATEADD` and a filtered
`CALCULATE`. Being able to say "here is the same calculation in both window-
function SQL and DAX" is exactly the cross-tool fluency BI interviews look for.
