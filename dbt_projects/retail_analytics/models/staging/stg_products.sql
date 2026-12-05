SELECT *
FROM {{ source('retail_source', 'products') }}