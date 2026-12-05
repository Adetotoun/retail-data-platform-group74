SELECT *
FROM {{ source('retail_source', 'categories') }}