-- Mart: store-level monthly performance with MoM growth

DROP TABLE IF EXISTS mart_store_comparison;

CREATE TABLE mart_store_comparison AS
WITH monthly AS (
    SELECT
        t.store_id,
        s.store_name,
        s.city,
        s.region,
        s.store_size,
        s.floor_sqm,
        s.is_north_island,
        s.store_age_years,
        t.year,
        t.month,

        ROUND(SUM(t.line_total), 2)                                    AS total_revenue,
        COUNT(DISTINCT t.transaction_id)                               AS transactions,
        ROUND(SUM(t.line_total) / COUNT(DISTINCT t.transaction_id), 2) AS avg_basket_size,
        SUM(t.quantity)                                                AS units_sold,
        ROUND(SUM(t.discount_amount), 2)                               AS total_discount

    FROM stg_transactions t
    JOIN stg_stores s ON t.store_id = s.store_id
    GROUP BY
        t.store_id,
        s.store_name,
        s.city,
        s.region,
        s.store_size,
        s.floor_sqm,
        s.is_north_island,
        s.store_age_years,
        t.year,
        t.month
),
with_growth AS (
    SELECT
        m.*,
        ROUND(m.total_revenue / m.floor_sqm, 2)                        AS revenue_per_sqm,
        LAG(m.total_revenue) OVER (
            PARTITION BY m.store_id
            ORDER BY m.year, m.month
        )                                                               AS prev_month_revenue,
        ROUND(
            (m.total_revenue - LAG(m.total_revenue) OVER (
                PARTITION BY m.store_id ORDER BY m.year, m.month
            )) / NULLIF(LAG(m.total_revenue) OVER (
                PARTITION BY m.store_id ORDER BY m.year, m.month
            ), 0) * 100.0,
            2
        )                                                               AS mom_growth_pct
    FROM monthly m
)
SELECT * FROM with_growth
ORDER BY year, month, total_revenue DESC;
