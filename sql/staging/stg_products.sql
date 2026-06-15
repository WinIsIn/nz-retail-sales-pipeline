-- Staging: clean product catalog, add margin and price tier

DROP TABLE IF EXISTS stg_products;

CREATE TABLE stg_products AS
SELECT
    product_id,
    product_name,
    category,
    subcategory,
    supplier,
    unit_cost,
    unit_price,
    is_organic,

    -- Gross margin percentage
    ROUND(
        (unit_price - unit_cost) / unit_price * 100.0,
        2
    )                                                       AS margin_pct,

    -- Price tier based on NZD unit price
    CASE
        WHEN unit_price < 5.00  THEN 'Budget'
        WHEN unit_price <= 15.00 THEN 'Mid'
        ELSE                          'Premium'
    END                                                     AS price_tier

FROM raw_products
WHERE
    unit_price IS NOT NULL
    AND unit_cost IS NOT NULL
    AND unit_price > 0
    AND unit_cost  > 0;
