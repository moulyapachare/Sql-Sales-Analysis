-- Q5. Monthly revenue trend across the whole period.
-- Feeds the main time-series line chart on the dashboard.
SELECT
    order_month,
    COUNT(DISTINCT order_id)  AS orders,
    ROUND(SUM(revenue), 2)    AS revenue,
    ROUND(SUM(profit), 2)     AS profit
FROM order_economics
GROUP BY order_month
ORDER BY order_month;
