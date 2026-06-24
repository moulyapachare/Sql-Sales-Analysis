-- Q7. Top 10 customers by lifetime revenue, with their share of the total.
-- Shows customer concentration: how much of revenue rides on a few accounts.
WITH customer_rev AS (
    SELECT customer_id,
           SUM(revenue) AS revenue,
           COUNT(DISTINCT order_id) AS orders
    FROM order_economics
    GROUP BY customer_id
)
SELECT
    customer_id,
    orders,
    ROUND(revenue, 2)                                          AS revenue,
    ROUND(100.0 * revenue / (SELECT SUM(revenue) FROM customer_rev), 2) AS pct_of_total
FROM customer_rev
ORDER BY revenue DESC
LIMIT 10;
