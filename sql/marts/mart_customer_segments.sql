-- Mart: RFM customer segmentation
-- Recency = days since last purchase (relative to 2024-12-31)
-- Frequency = number of distinct transactions
-- Monetary = total spend

DROP TABLE IF EXISTS mart_customer_segments;

CREATE TABLE mart_customer_segments AS
WITH rfm_raw AS (
    SELECT
        customer_id,
        CAST(
            julianday('2024-12-31') - julianday(MAX(date))
        AS INTEGER)                               AS recency_days,
        COUNT(DISTINCT transaction_id)            AS frequency,
        ROUND(SUM(line_total), 2)                 AS monetary_value
    FROM stg_transactions
    GROUP BY customer_id
),
rfm_scored AS (
    SELECT
        r.*,
        -- Score each dimension 1-4 (4 = best)
        NTILE(4) OVER (ORDER BY recency_days ASC)      AS r_score,  -- lower recency is better
        NTILE(4) OVER (ORDER BY frequency DESC)         AS f_score,
        NTILE(4) OVER (ORDER BY monetary_value DESC)    AS m_score
    FROM rfm_raw r
),
rfm_segmented AS (
    SELECT
        rs.*,
        (r_score + f_score + m_score)                  AS rfm_total,
        CASE
            WHEN r_score = 4 AND f_score >= 3 AND m_score >= 3 THEN 'Champions'
            WHEN f_score >= 3 AND m_score >= 3              THEN 'Loyal'
            WHEN r_score >= 3 AND f_score <= 2              THEN 'Potential Loyalist'
            WHEN r_score <= 2 AND f_score >= 3              THEN 'At Risk'
            WHEN r_score = 1 AND f_score = 1                THEN 'Lost'
            ELSE                                                  'Occasional'
        END                                            AS rfm_segment
    FROM rfm_scored rs
)
SELECT
    customer_id,
    recency_days,
    frequency,
    monetary_value,
    r_score,
    f_score,
    m_score,
    rfm_total,
    rfm_segment
FROM rfm_segmented
ORDER BY rfm_total DESC, monetary_value DESC;
