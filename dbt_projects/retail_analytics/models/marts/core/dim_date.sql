WITH date_range AS (

    SELECT
        DATE '2025-04-05' AS start_date,
        DATE '2026-12-13' AS end_date

),

date_spine AS (

    SELECT
        generate_series(
            start_date,
            end_date,
            INTERVAL '1 day'
        )::date AS date_day

    FROM date_range

)

SELECT
    TO_CHAR(date_day, 'YYYYMMDD')::INTEGER AS date_id,

    date_day AS full_date,

    EXTRACT(DAY FROM date_day)::INTEGER AS day_of_month,

    EXTRACT(MONTH FROM date_day)::INTEGER AS month_number,

    TO_CHAR(date_day, 'FMMonth') AS month_name,

    EXTRACT(QUARTER FROM date_day)::INTEGER AS quarter_number,

    EXTRACT(YEAR FROM date_day)::INTEGER AS year,

    EXTRACT(ISODOW FROM date_day)::INTEGER AS day_of_week,

    TO_CHAR(date_day, 'FMDay') AS day_name,

    CASE
        WHEN EXTRACT(ISODOW FROM date_day) IN (6, 7)
            THEN TRUE
        ELSE FALSE
    END AS is_weekend

FROM date_spine