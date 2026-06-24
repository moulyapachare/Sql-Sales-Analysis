-- ============================================================================
-- 01_clean.sql  ->  cleaning layer
-- ----------------------------------------------------------------------------
-- The raw fact table has the kind of mess every real export has:
--   * duplicate order rows  (double-counted)
--   * negative quantities   (returns logged as sales)
--   * missing region_id     (not captured at point of sale)
--   * null discounts        (should be treated as 0)
--
-- We do NOT delete from the raw table. Instead we build a clean VIEW that every
-- downstream query reads from. The raw data stays auditable, and the cleaning
-- rules live in exactly one place.
-- ============================================================================

DROP VIEW IF EXISTS orders_clean;

CREATE VIEW orders_clean AS
WITH deduped AS (
    -- Collapse exact duplicate order lines to a single row.
    SELECT DISTINCT order_id, order_date, customer_id, product_id,
                    region_id, quantity, discount
    FROM fact_orders
)
SELECT
    o.order_id,
    DATE(o.order_date)                          AS order_date,
    o.customer_id,
    o.product_id,
    o.region_id,
    o.quantity,
    COALESCE(o.discount, 0)                      AS discount        -- null -> 0
FROM deduped o
WHERE o.quantity > 0                                                -- drop returns/negatives
  AND o.region_id IS NOT NULL                                       -- drop rows with no region
  AND o.region_id <> '';

-- A convenience view that pre-computes revenue, cost and margin per order line.
-- revenue = qty * price * (1 - discount);  cost = qty * unit_cost.
DROP VIEW IF EXISTS order_economics;

CREATE VIEW order_economics AS
SELECT
    o.order_id,
    o.order_date,
    strftime('%Y-%m', o.order_date)              AS order_month,
    o.customer_id,
    p.product_id,
    p.product_name,
    p.category,
    r.region,
    r.country,
    o.quantity,
    o.discount,
    ROUND(o.quantity * p.unit_price * (1 - o.discount), 2)          AS revenue,
    ROUND(o.quantity * p.unit_cost, 2)                              AS cost,
    ROUND(o.quantity * p.unit_price * (1 - o.discount)
          - o.quantity * p.unit_cost, 2)                           AS profit
FROM orders_clean o
JOIN dim_product p ON p.product_id = o.product_id
JOIN dim_region  r ON r.region_id  = o.region_id;
