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