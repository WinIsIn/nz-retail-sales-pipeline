-- Staging: clean and enrich raw transactions
-- Filters out returns, calculates line totals, adds time dimensions

DROP TABLE IF EXISTS stg_transactions;

CREATE TABLE stg_transactions AS
SELECT
    transaction_id,
    date(t.date)                                                      AS date,
    t.store_id,
    t.customer_id,
    t.product_id,
    t.quantity,
    t.unit_price,
    t.discount_pct,
    t.payment_method,

    -- Revenue calculation
    ROUND(
        t.quantity * t.unit_price * (1.0 - t.discount_pct / 100.0),
        2
    )                                                                  AS line_total,

    -- Revenue lost to discount
    ROUND(
        t.quantity * t.unit_price * (t.discount_pct / 100.0),
        2
    )                                                                  AS discount_amount,

    -- Time dimensions
    CAST(strftime('%Y', t.date) AS INTEGER)                            AS year,
    CAST(strftime('%m', t.date) AS INTEGER)                            AS month,
    CAST(strftime('%W', t.date) AS INTEGER)                            AS week_of_year,
    CAST(strftime('%j', t.date) AS INTEGER)                            AS day_of_year,

    -- weekday: 0=Sunday, 1=Monday, ... 6=Saturday (SQLite strftime %w)
    CAST(strftime('%w', t.date) AS INTEGER)                            AS day_of_week,
    CASE
        WHEN strftime('%w', t.date) IN ('0', '6') THEN 1
        ELSE 0
    END                                                                AS is_weekend,

    CASE strftime('%m', t.date)
        WHEN '01' THEN 'Q1' WHEN '02' THEN 'Q1' WHEN '03' THEN 'Q1'
        WHEN '04' THEN 'Q2' WHEN '05' THEN 'Q2' WHEN '06' THEN 'Q2'
        WHEN '07' THEN 'Q3' WHEN '08' THEN 'Q3' WHEN '09' THEN 'Q3'
        ELSE 'Q4'
    END                                                                AS quarter

FROM raw_transactions t
WHERE
    t.is_return = 0          -- exclude returns
    AND t.unit_price > 0
    AND t.quantity  > 0
    AND t.date IS NOT NULL;
