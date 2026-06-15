-- Staging: clean store dimension, add derived columns

DROP TABLE IF EXISTS stg_stores;

CREATE TABLE stg_stores AS
SELECT
    store_id,
    store_name,
    city,
    region,
    store_size,
    opening_year,
    has_cafe,
    has_pharmacy,

    -- Geography flag
    CASE
        WHEN region = 'North Island' THEN 1
        ELSE 0
    END                                     AS is_north_island,

    -- Store maturity
    (2024 - opening_year)                   AS store_age_years,

    -- Estimated floor size (sqm) for revenue-per-sqm calculation
    CASE store_size
        WHEN 'Large'  THEN 3500
        WHEN 'Medium' THEN 2000
        WHEN 'Small'  THEN 900
        ELSE               1500
    END                                     AS floor_sqm

FROM raw_stores
WHERE store_id IS NOT NULL;
