# Retail Data Warehouse ERD

## Overview

This Entity Relationship Diagram (ERD) illustrates the structure of the retail analytics warehouse. It shows the relationships between dimension tables and fact tables in the `analytics` schema.

The warehouse follows a dimensional modelling approach, with dimensions providing descriptive business context and fact tables storing measurable business events.

## Warehouse ERD

```mermaid
erDiagram

    dim_customers ||--o{ fct_orders : places
    dim_customers ||--o{ dim_addresses : has
    dim_addresses ||--o{ fct_orders : ships_to
    dim_date ||--o{ fct_orders : order_date
    dim_date o|--o{ fct_payments : payment_date
    fct_orders ||--o{ fct_order_items : contains
    dim_products ||--o{ fct_order_items : identifies
    fct_orders ||--o{ fct_payments : has

    dim_customers {
        bigint customer_id PK
        text first_name
        text last_name
        text email
        text phone
        date signup_date
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }

    dim_addresses {
        bigint address_id PK
        bigint customer_id
        bigint canonical_customer_id FK
        text address_type
        text address_line
        text city
        text state
        text country
        text postal_code
        boolean is_default
        timestamp created_at
        timestamp updated_at
    }

    dim_products {
        bigint product_id PK
        text sku
        text product_name
        bigint category_id
        text category_name
        text category_description
        numeric unit_price
        numeric cost_price
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }

    dim_date {
        integer date_id PK
        date full_date
        integer day_of_month
        integer month_number
        text month_name
        integer quarter_number
        integer year
        integer day_of_week
        text day_name
        boolean is_weekend
    }

    fct_orders {
        bigint order_id PK
        bigint original_customer_id
        bigint canonical_customer_id FK
        bigint shipping_address_id FK
        integer order_date_id FK
        timestamp order_date
        text order_status
        numeric order_total
        timestamp created_at
        timestamp updated_at
    }

    fct_order_items {
        bigint order_item_id PK
        bigint order_id FK
        bigint product_id FK
        integer quantity
        numeric unit_price
        numeric discount_pct
        numeric gross_amount
        numeric net_amount
        timestamp created_at
        timestamp updated_at
    }

    fct_payments {
        bigint payment_id PK
        bigint order_id FK
        integer payment_date_id FK
        text payment_method
        text payment_status
        numeric amount
        text transaction_ref
        timestamp paid_at
        timestamp created_at
        timestamp updated_at
    }
```

## Table Descriptions

| Table | Description |
|---|---|
| `dim_customers` | Contains one record per canonical customer. |
| `dim_addresses` | Contains customer address information. |
| `dim_products` | Contains product details and category information. |
| `dim_date` | Provides calendar attributes for date-based analysis. |
| `fct_orders` | Stores one record per order. |
| `fct_order_items` | Stores individual items belonging to orders. |
| `fct_payments` | Stores payment transactions and attempts associated with orders. |

## Design Notes

1. Customer identity is consolidated using `canonical_customer_id` to account for duplicate customer records in the source system.
2. `fct_orders` retains both the original customer identifier and the canonical customer identifier.
3. An order can contain multiple order items.
4. An order can have multiple payment records because different payment attempts are retained.
5. Payment date keys can be null when a payment has no recorded payment date.
6. Category attributes are incorporated into `dim_products` rather than maintained in a separate category dimension.
7. The PK and FK labels represent the intended logical warehouse relationships. The dbt column tests currently verify uniqueness and non-null requirements for the documented primary keys; explicit relationship tests can be added separately.