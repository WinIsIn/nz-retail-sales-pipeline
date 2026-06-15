-- Report: weekly business summary
-- Groups revenue, transactions, and top performers by ISO week

SELECT
    t.year,
    t.week_of_year,
    -- Week label for readability
    MIN(t.date)                                                    AS week_start,
    MAX(t.date)                                                    AS week_end,

    -- Volume
    ROUND(SUM(t.line_total), 2)                                    AS weekly_revenue,
    COUNT(DISTINCT t.transaction_id)                               AS weekly_transactions,
    ROUND(SUM(t.line_total) / COUNT(DISTINCT t.transaction_id), 2) AS avg_basket_size,
    SUM(t.quantity)                                                AS units_sold,
    ROUND(SUM(t.discount_amount), 2)                               AS total_discount_given,

    -- Top store by revenue this week
    (
        SELECT t2.store_id
        FROM stg_transactions t2
        WHERE t2.year = t.year AND t2.week_of_year = t.week_of_year
        GROUP BY t2.store_id
        ORDER BY SUM(t2.line_total) DESC
        LIMIT 1
    )                                                              AS top_store_id,

    -- Top category by revenue this week
    (
        SELECT p2.category
        FROM stg_transactions t3
        JOIN stg_products p2 ON t3.product_id = p2.product_id
        WHERE t3.year = t.year AND t3.week_of_year = t.week_of_year
        GROUP BY p2.category
        ORDER BY SUM(t3.line_total) DESC
        LIMIT 1
    )                                                              AS top_category,

    -- Weekend vs weekday split
    ROUND(
        SUM(CASE WHEN t.is_weekend = 1 THEN t.line_total ELSE 0 END) /
        NULLIF(SUM(t.line_total), 0) * 100.0,
        1
    )                                                              AS weekend_revenue_pct

FROM stg_transactions t
GROUP BY
    t.year,
    t.week_of_year
ORDER BY
    t.year,
    t.week_of_year;
