SELECT *
FROM {{ source('retail_source', 'orders') }}