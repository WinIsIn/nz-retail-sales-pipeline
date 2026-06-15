-- Mart: daily sales aggregated by date and store

DROP TABLE IF EXISTS mart_daily_sales;

CREATE TABLE mart_daily_sales AS
SELECT
    t.date,
    t.store_id,
    s.store_name,
    s.city,
    s.region,

    ROUND(SUM(t.line_total), 2)                                  AS total_revenue,
    COUNT(DISTINCT t.transaction_id)                             AS total_transactions,
    ROUND(SUM(t.line_total) / COUNT(DISTINCT t.transaction_id), 2) AS avg_basket_size,
    SUM(t.quantity)                                              AS units_sold,
    ROUND(SUM(t.discount_amount), 2)                             AS discount_impact,

    t.is_weekend,
    t.day_of_week,
    t.month,
    t.quarter,
    t.year

FROM stg_transactions t
JOIN stg_stores s ON t.store_id = s.store_id
GROUP BY
    t.date,
    t.store_id,
    t.is_weekend,
    t.day_of_week,
    t.month,
    t.quarter,
    t.year
ORDER BY
    t.date,
    t.store_id;
