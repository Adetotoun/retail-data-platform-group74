WITH order_items AS (

    SELECT *
    FROM {{ ref('stg_order_items') }}

)

SELECT
    oi.order_item_id,

    oi.order_id,
    oi.product_id,

    oi.quantity,
    oi.unit_price,
    oi.discount_pct,

    oi.quantity * oi.unit_price AS gross_amount,

    oi.quantity * oi.unit_price
        * (1 - oi.discount_pct / 100.0) AS net_amount,

    oi.created_at,
    oi.updated_at

FROM order_items oi