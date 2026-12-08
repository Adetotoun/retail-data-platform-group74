WITH addresses AS (

    SELECT *
    FROM {{ ref('stg_addresses') }}

),

customer_mapping AS (

    SELECT *
    FROM {{ ref('map_customer_identity') }}

)

SELECT
    a.address_id,
    a.customer_id,
    m.canonical_customer_id,

    INITCAP(TRIM(a.address_type)) AS address_type,
    TRIM(a.address_line) AS address_line,
    INITCAP(TRIM(a.city)) AS city,
    INITCAP(TRIM(a.state)) AS state,
    INITCAP(TRIM(a.country)) AS country,
    TRIM(a.postal_code) AS postal_code,

    a.is_default,

    a.created_at,
    a.updated_at

FROM addresses a

LEFT JOIN customer_mapping m
    ON a.customer_id = m.customer_id