WITH first_purchase AS (
    SELECT
        canonical_customer_id,
        MIN(order_date) AS first_purchase_date
    FROM analytics.fct_orders
    WHERE order_status = 'completed'
    GROUP BY canonical_customer_id
),

monthly_customer_activity AS (
    SELECT
        DATE_TRUNC('month', o.order_date)::DATE AS order_month,
        o.canonical_customer_id,
        fp.first_purchase_date
    FROM analytics.fct_orders o
    INNER JOIN first_purchase fp
        ON o.canonical_customer_id = fp.canonical_customer_id
    WHERE o.order_status = 'completed'
    GROUP BY
        DATE_TRUNC('month', o.order_date)::DATE,
        o.canonical_customer_id,
        fp.first_purchase_date
)

SELECT
    order_month,

    COUNT(*) FILTER (
        WHERE DATE_TRUNC('month', first_purchase_date) = order_month
    ) AS new_customers,

    COUNT(*) FILTER (
        WHERE DATE_TRUNC('month', first_purchase_date) < order_month
    ) AS returning_customers,

    COUNT(*) AS total_unique_customers

FROM monthly_customer_activity
GROUP BY order_month
ORDER BY order_month;