-- QUESTION 1: Monthly Revenue and Previous Month Comparison
-- Revenue definition: completed orders only.
-- December 2026 is a partial month.

WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS revenue_month,
        COUNT(*) AS completed_orders,
        SUM(order_total) AS monthly_revenue
    FROM analytics.fct_orders
    WHERE order_status = 'completed'
    GROUP BY 1
),

revenue_comparison AS (
    SELECT
        revenue_month,
        completed_orders,
        monthly_revenue,

        LAG(monthly_revenue) OVER (
            ORDER BY revenue_month
        ) AS previous_month_revenue

    FROM monthly_revenue
)

SELECT
    revenue_month,
    completed_orders,
    monthly_revenue,
    previous_month_revenue,

    monthly_revenue - previous_month_revenue
        AS revenue_difference,

    ROUND(
    (
        (
            monthly_revenue - previous_month_revenue
        ) / NULLIF(previous_month_revenue, 0)
    )::NUMERIC * 100,
    2
        ) AS percentage_change

FROM revenue_comparison
ORDER BY revenue_month;


-- QUESTION 2: Top 5 Products by Revenue Within Each Category
-- Revenue is calculated using net_amount (after discounts).
-- RANK() identifies the highest-revenue products within each category.
WITH product_revenue AS (
    SELECT
        p.category_name,
        p.product_id,
        p.product_name,
        SUM(oi.quantity) AS units_sold,
        SUM(oi.net_amount) AS total_revenue
    FROM analytics.fct_order_items oi
    INNER JOIN analytics.dim_products p
        ON oi.product_id = p.product_id
    GROUP BY
        p.category_name,
        p.product_id,
        p.product_name
),

ranked_products AS (
    SELECT
        category_name,
        product_id,
        product_name,
        units_sold,
        total_revenue,

        RANK() OVER (
            PARTITION BY category_name
            ORDER BY total_revenue DESC
        ) AS product_rank

    FROM product_revenue
)

SELECT *
FROM ranked_products
WHERE product_rank <= 5
ORDER BY category_name, product_rank;


-- QUESTION 3: Customer Lifetime Value and Customer Segmentation
-- Lifetime value is based on completed orders.
-- Duplicate customer records are consolidated using canonical_customer_id.
-- NTILE(3) divides customers into Gold, Silver and Bronze tiers.
-- Customers with no completed orders are retained with a lifetime value of zero.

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


-- QUESTION 4: Payment Success Rate by Payment Method
-- Success rate = successful payments / (successful + failed payments) * 100.
-- Pending and refunded payments are excluded from the success-rate denominator.
-- Pending and refunded payments are reported separately.

SELECT
    payment_method,

    COUNT(*) FILTER (
        WHERE payment_status = 'successful'
    ) AS successful_payments,

    COUNT(*) FILTER (
        WHERE payment_status = 'failed'
    ) AS failed_payments,

    COUNT(*) FILTER (
        WHERE payment_status = 'pending'
    ) AS pending_payments,

    COUNT(*) FILTER (
        WHERE payment_status = 'refunded'
    ) AS refunded_payments,

    ROUND(
        COUNT(*) FILTER (
            WHERE payment_status = 'successful'
        )::NUMERIC
        /
        NULLIF(
            COUNT(*) FILTER (
                WHERE payment_status IN ('successful', 'failed')
            ),
            0
        ) * 100,
        2
    ) AS success_rate_percentage

FROM analytics.fct_payments
GROUP BY payment_method
ORDER BY success_rate_percentage DESC;


-- QUESTION 5: New vs Returning Customers Each Month
-- New customers are those making their first completed purchase in that month.
-- Returning customers purchased in an earlier month and purchased again.
-- canonical_customer_id is used to consolidate duplicate customer identities.
-- Customers are counted once per month, regardless of their number of orders.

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