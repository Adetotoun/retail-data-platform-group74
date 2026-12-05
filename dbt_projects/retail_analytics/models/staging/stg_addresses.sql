SELECT *
FROM {{ source('retail_source', 'addresses') }}