-- Q1. Headline KPIs: how big is the business?
-- Total revenue, total profit, order count, unique customers, average order value.
SELECT
    COUNT(DISTINCT order_id)                       AS orders,
    COUNT(DISTINCT customer_id)                     AS customers,
    ROUND(SUM(revenue), 2)                          AS total_revenue,
    ROUND(SUM(profit), 2)                           AS total_profit,
    ROUND(100.0 * SUM(profit) / SUM(revenue), 1)    AS profit_margin_pct,
    ROUND(SUM(revenue) / COUNT(DISTINCT order_id), 2) AS avg_order_value
FROM order_economics;
