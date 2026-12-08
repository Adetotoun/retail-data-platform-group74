WITH customers AS (

    SELECT *
    FROM {{ ref('stg_customers') }}

),

customer_mapping AS (

    SELECT *
    FROM {{ ref('map_customer_identity') }}

),

canonical_customers AS (

    SELECT
        c.customer_id,
        c.first_name,
        c.last_name,
        c.email,
        c.phone,
        c.signup_date,
        c.is_active,
        c.created_at,
        c.updated_at

    FROM customers c

    INNER JOIN customer_mapping m
        ON c.customer_id = m.customer_id

    WHERE m.is_duplicate = FALSE

)

SELECT
    customer_id,
    INITCAP(TRIM(first_name)) AS first_name,
    INITCAP(TRIM(last_name)) AS last_name,
    NULLIF(LOWER(TRIM(email)), '') AS email,
    NULLIF(TRIM(phone), '') AS phone,
    signup_date,
    is_active,
    created_at,
    updated_at

FROM canonical_customers