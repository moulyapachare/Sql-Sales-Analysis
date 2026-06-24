-- Q8. Does discounting actually pay off?
-- Group orders by discount band and compare volume against realised margin.
-- The question behind it: are deeper discounts buying us enough extra volume
-- to justify the margin we give away?
SELECT
    CASE
        WHEN discount = 0      THEN '0% (none)'
        WHEN discount <= 0.05  THEN '1-5%'
        WHEN discount <= 0.10  THEN '6-10%'
        WHEN discount <= 0.15  THEN '11-15%'
        ELSE '16-20%'
    END                                            AS discount_band,
    COUNT(DISTINCT order_id)                        AS orders,
    ROUND(SUM(revenue), 2)                          AS revenue,
    ROUND(SUM(profit), 2)                           AS profit,
    ROUND(100.0 * SUM(profit) / SUM(revenue), 1)    AS margin_pct
FROM order_economics
GROUP BY discount_band
ORDER BY discount_band;
