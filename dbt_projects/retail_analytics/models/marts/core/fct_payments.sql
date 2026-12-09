WITH payments AS (

    SELECT *
    FROM {{ ref('stg_payments') }}

)

SELECT
    payment_id,

    order_id,

    CASE
        WHEN paid_at IS NOT NULL
            THEN TO_CHAR(paid_at::date, 'YYYYMMDD')::INTEGER
        ELSE NULL
    END AS payment_date_id,

    LOWER(TRIM(payment_method)) AS payment_method,

    LOWER(TRIM(payment_status)) AS payment_status,

    amount,

    transaction_ref,

    paid_at,

    created_at,
    updated_at

FROM payments