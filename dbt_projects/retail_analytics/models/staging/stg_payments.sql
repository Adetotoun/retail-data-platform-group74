SELECT *
FROM {{ source('retail_source', 'payments') }}