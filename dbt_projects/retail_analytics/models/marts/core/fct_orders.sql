WITH orders AS (

    SELECT *
    FROM {{ ref('stg_orders') }}

),

customer_mapping AS (

    SELECT *
    FROM {{ ref('map_customer_identity') }}

)

SELECT
    o.order_id,

    o.customer_id AS original_customer_id,
    m.canonical_customer_id,

    o.shipping_address_id,

    TO_CHAR(o.order_date::date, 'YYYYMMDD')::INTEGER AS order_date_id,
    o.order_date,

    CASE
    WHEN LOWER(TRIM(o.status)) IN ('completed', 'complete')
        THEN 'completed'
    ELSE LOWER(TRIM(o.status))
    END AS order_status,

    o.total_amount AS order_total,

    o.created_at,
    o.updated_at

FROM orders o

LEFT JOIN customer_mapping m
    ON o.customer_id = m.customer_id