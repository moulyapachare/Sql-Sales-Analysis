-- ============================================================================
-- 00_schema.sql  ->  star schema for the sales data warehouse
-- ----------------------------------------------------------------------------
-- Two dimension tables (product, region) and one fact table (orders).
-- This is the classic shape an analyst joins against: facts hold the numbers,
-- dimensions hold the descriptive attributes you group and filter by.
-- ============================================================================

DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_region;

CREATE TABLE dim_product (
    product_id    INTEGER PRIMARY KEY,
    product_name  TEXT    NOT NULL,
    category      TEXT    NOT NULL,
    unit_cost     REAL    NOT NULL,   -- what it costs us
    unit_price    REAL    NOT NULL    -- list price to the customer
);

CREATE TABLE dim_region (
    region_id  INTEGER PRIMARY KEY,
    region     TEXT NOT NULL,
    country    TEXT NOT NULL
);

CREATE TABLE fact_orders (
    order_id     INTEGER,
    order_date   TEXT,                -- ISO date stored as TEXT (SQLite convention)
    customer_id  INTEGER,
    product_id   INTEGER,
    region_id    INTEGER,
    quantity     INTEGER,
    discount     REAL,
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (region_id)  REFERENCES dim_region(region_id)
);

-- Indexes that speed up the group-bys and joins used in the analysis.
CREATE INDEX idx_orders_product ON fact_orders(product_id);
CREATE INDEX idx_orders_region  ON fact_orders(region_id);
CREATE INDEX idx_orders_date    ON fact_orders(order_date);
