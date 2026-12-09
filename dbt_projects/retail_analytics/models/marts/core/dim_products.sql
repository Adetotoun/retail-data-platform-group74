WITH products AS (

    SELECT *
    FROM {{ ref('stg_products') }}

),

categories AS (

    SELECT *
    FROM {{ ref('stg_categories') }}

)

SELECT
    p.product_id,
    p.sku,
    INITCAP(TRIM(p.product_name)) AS product_name,

    p.category_id,
    INITCAP(TRIM(c.category_name)) AS category_name,
    c.description AS category_description,

    p.unit_price,
    p.cost_price,
    p.is_active,

    p.created_at,
    p.updated_at

FROM products p

LEFT JOIN categories c
    ON p.category_id = c.category_id