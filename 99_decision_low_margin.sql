-- ============================================================================
-- Q10 (the decision layer).  Which products should we consider cutting?
-- ----------------------------------------------------------------------------
-- A dashboard shows what happened. This query says what to DO about it.
--
-- We rank every product by its realised profit margin, take the bottom 10%, and
-- surface the ones that still consume real volume. Those are the prime
-- candidates to renegotiate cost, reprice, or discontinue, because they tie up
-- sales and fulfilment effort while earning little or losing money.
--
-- NTILE(10) splits products into ten equal margin buckets; bucket 1 is the
-- worst-margin decile.
-- ============================================================================
WITH product_perf AS (
    SELECT
        product_id,
        product_name,
        category,
        SUM(revenue)                       AS revenue,
        SUM(profit)                         AS profit,
        SUM(quantity)                       AS units_sold,
        100.0 * SUM(profit) / SUM(revenue)  AS margin_pct
    FROM order_economics
    GROUP BY product_id, product_name, category
),
ranked AS (
    SELECT *,
           NTILE(10) OVER (ORDER BY margin_pct) AS margin_decile
    FROM product_perf
)
SELECT
    product_name,
    category,
    ROUND(revenue, 2)     AS revenue,
    ROUND(profit, 2)      AS profit,
    units_sold,
    ROUND(margin_pct, 1)  AS margin_pct,
    CASE
        WHEN margin_pct < 0 THEN 'CUT - selling at a loss'
        ELSE 'REVIEW - thin margin, renegotiate cost or reprice'
    END                   AS recommendation
FROM ranked
WHERE margin_decile = 1            -- bottom 10% by margin
ORDER BY margin_pct ASC;
