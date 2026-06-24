-- Q9. Cumulative (running) revenue over time.
-- Another window-function pattern: SUM(...) OVER (ORDER BY month) gives the
-- running total, which on the dashboard becomes the "revenue to date" area chart.
WITH monthly AS (
    SELECT order_month, SUM(revenue) AS revenue
    FROM order_economics
    GROUP BY order_month
)
SELECT
    order_month,
    ROUND(revenue, 2)                                                AS revenue,
    ROUND(SUM(revenue) OVER (ORDER BY order_month
                             ROWS BETWEEN UNBOUNDED PRECEDING
                             AND CURRENT ROW), 2)                    AS cumulative_revenue
FROM monthly
ORDER BY order_month;
