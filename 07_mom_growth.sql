-- Q6. Month-over-month revenue growth %.
-- Uses the LAG window function to compare each month to the one before it.
-- This is the query that separates "I can GROUP BY" from "I know window functions".
WITH monthly AS (
    SELECT order_month, SUM(revenue) AS revenue
    FROM order_economics
    GROUP BY order_month
)
SELECT
    order_month,
    ROUND(revenue, 2)                                         AS revenue,
    ROUND(LAG(revenue) OVER (ORDER BY order_month), 2)        AS prev_month_revenue,
    ROUND(
        100.0 * (revenue - LAG(revenue) OVER (ORDER BY order_month))
        / LAG(revenue) OVER (ORDER BY order_month), 1
    )                                                         AS mom_growth_pct
FROM monthly
ORDER BY order_month;
