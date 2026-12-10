WITH customer_revenue AS (
    SELECT
        canonical_customer_id,
        COUNT(*) AS completed_orders,
        SUM(order_total) AS lifetime_value
    FROM analytics.fct_orders
    WHERE order_status = 'completed'
    GROUP BY canonical_customer_id
),

customer_lifetime_value AS (
    SELECT
        c.customer_id,
        c.first_name,
        c.last_name,
        COALESCE(cr.completed_orders, 0) AS completed_orders,
        COALESCE(cr.lifetime_value, 0) AS lifetime_value
    FROM analytics.dim_customers c
    LEFT JOIN customer_revenue cr
        ON c.customer_id = cr.canonical_customer_id
),

customer_tiers AS (
    SELECT
        *,
        NTILE(3) OVER (
            ORDER BY lifetime_value DESC
        ) AS tier_number
    FROM customer_lifetime_value
)

SELECT
    customer_id,
    first_name,
    last_name,
    completed_orders,
    lifetime_value,
    CASE
        WHEN tier_number = 1 THEN 'Gold'
        WHEN tier_number = 2 THEN 'Silver'
        WHEN tier_number = 3 THEN 'Bronze'
    END AS customer_tier
FROM customer_tiers
ORDER BY lifetime_value DESC;