SELECT *
FROM {{ source('retail_source', 'order_items') }}