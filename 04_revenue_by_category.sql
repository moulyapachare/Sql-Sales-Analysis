-- Q3. Revenue and margin by category.
-- Which categories carry the business, and which look big but earn little?
SELECT
    category,
    ROUND(SUM(revenue), 2)                        AS revenue,
    ROUND(SUM(profit), 2)                         AS profit,
    ROUND(100.0 * SUM(profit) / SUM(revenue), 1)  AS margin_pct,
    ROUND(100.0 * SUM(revenue)
          / (SELECT SUM(revenue) FROM order_economics), 1) AS pct_of_total_revenue
FROM order_economics
GROUP BY category
ORDER BY revenue DESC;
