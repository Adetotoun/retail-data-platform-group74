SELECT *
FROM {{ source('retail_source', 'customers') }}