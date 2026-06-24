-- Q4. Regional performance: revenue, profit and order count by region and country.
SELECT
    region,
    country,
    COUNT(DISTINCT order_id)                       AS orders,
    ROUND(SUM(revenue), 2)                          AS revenue,
    ROUND(SUM(profit), 2)                           AS profit,
    ROUND(SUM(revenue) / COUNT(DISTINCT order_id), 2) AS avg_order_value
FROM order_economics
GROUP BY region, country
ORDER BY revenue DESC;
