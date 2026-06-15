-- Mart: product-level performance by month with revenue ranking

DROP TABLE IF EXISTS mart_product_performance;

CREATE TABLE mart_product_performance AS
WITH base AS (
    SELECT
        t.product_id,
        p.product_name,
        p.category,
        p.subcategory,
        p.price_tier,
        p.is_organic,
        t.month,
        t.year,

        ROUND(SUM(t.line_total), 2)          AS total_revenue,
        SUM(t.quantity)                       AS units_sold,
        ROUND(AVG(p.margin_pct), 2)           AS avg_margin_pct,
        COUNT(DISTINCT t.transaction_id)      AS transaction_count

    FROM stg_transactions t
    JOIN stg_products p ON t.product_id = p.product_id
    GROUP BY
        t.product_id,
        p.product_name,
        p.category,
        p.subcategory,
        p.price_tier,
        p.is_organic,
        t.month,
        t.year
)
SELECT
    b.*,
    RANK() OVER (
        PARTITION BY b.month, b.year
        ORDER BY b.total_revenue DESC
    )                                         AS revenue_rank
FROM base b
ORDER BY
    b.year,
    b.month,
    b.total_revenue DESC;
