WITH product_revenue AS (
    SELECT
        p.category_name,
        p.product_id,
        p.product_name,
        SUM(oi.quantity) AS units_sold,
        SUM(oi.net_amount) AS total_revenue
    FROM analytics.fct_order_items oi
    INNER JOIN analytics.dim_products p
        ON oi.product_id = p.product_id
    GROUP BY
        p.category_name,
        p.product_id,
        p.product_name
),

ranked_products AS (
    SELECT
        category_name,
        product_id,
        product_name,
        units_sold,
        total_revenue,

        RANK() OVER (
            PARTITION BY category_name
            ORDER BY total_revenue DESC
        ) AS product_rank

    FROM product_revenue
)

SELECT *
FROM ranked_products
WHERE product_rank <= 5
ORDER BY category_name, product_rank;