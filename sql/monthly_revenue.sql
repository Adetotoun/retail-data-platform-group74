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