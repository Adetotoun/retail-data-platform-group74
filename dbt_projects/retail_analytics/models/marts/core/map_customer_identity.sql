WITH customer_mapping AS (

    SELECT
        customer_id,
        CASE
            WHEN customer_id = 301 THEN 33
            WHEN customer_id = 302 THEN 35
            WHEN customer_id = 303 THEN 42
            WHEN customer_id = 304 THEN 36
            WHEN customer_id = 305 THEN 38
            WHEN customer_id = 306 THEN 34
            WHEN customer_id = 307 THEN 41
            WHEN customer_id = 308 THEN 37
            WHEN customer_id = 309 THEN 39
            WHEN customer_id = 310 THEN 32
            ELSE customer_id
        END AS canonical_customer_id

    FROM {{ ref('stg_customers') }}

)

SELECT
    customer_id,
    canonical_customer_id,
    customer_id <> canonical_customer_id AS is_duplicate

FROM customer_mapping