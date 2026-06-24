-- Q2. Top 10 products by revenue.
-- Where does the money actually come from? Classic ranking / GROUP BY question.
SELECT
    product_name,
    category,
    ROUND(SUM(revenue), 2)  AS revenue,
    ROUND(SUM(profit), 2)   AS profit,
    SUM(quantity)           AS units_sold
FROM order_economics
GROUP BY product_id, product_name, category
ORDER BY revenue DESC
LIMIT 10;
