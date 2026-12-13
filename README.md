# Retail Data Platform

An end-to-end retail data engineering project that extracts data from a Supabase PostgreSQL source, loads it into a local PostgreSQL data warehouse using a Python ETL pipeline, and transforms it with dbt into analytics-ready dimensional models and reporting tables.

The project demonstrates incremental data extraction, watermark-based loading, data quality testing, dimensional modelling, and business-focused reporting.

## Business Objectives

The platform is designed to support retail business analysis by providing reliable, structured, and analytics-ready data.

It focuses on answering key business questions:

1. **Revenue Analysis:** How does monthly revenue change over time, and how does it compare with the previous month?
2. **Product Performance:** Which five products generate the highest revenue within each product category?
3. **Customer Lifetime Value:** How much revenue does each customer generate, and how can customers be segmented into value-based tiers?
4. **Payment Performance:** What is the payment success rate across different payment methods?
5. **Customer Retention:** How many customers are making their first purchase compared with returning customers each month?

These business questions are addressed through SQL analysis and reusable dbt reporting models.

## System Architecture

The platform follows a simple data engineering architecture consisting of three main stages:

1. **Source:** Retail operational data is stored in a Supabase-hosted PostgreSQL database under the `shop` schema.
2. **Data Ingestion and Storage:** A Python ETL pipeline extracts data from the source database and loads it into a local PostgreSQL data warehouse. Raw data is stored in the `staging` schema.
3. **Data Transformation and Analytics:** dbt transforms the staged data into intermediate models, dimensional models, and reporting tables within the `analytics` schema.

### Architecture Flow

```text
Supabase PostgreSQL
        |
        v
   Python ETL Pipeline
   (Extract and Load)
        |
        v
 Local PostgreSQL
   Data Warehouse
        |
        v
    Staging Schema
        |
        v
       dbt
        |
        v
 Intermediate Models
        |
        v
   Core Data Marts
        |
        v
 Reporting Data Marts
```
The resulting reporting tables provide structured datasets for business analysis and downstream reporting tools.

## Data Ingestion Pipeline

The data ingestion layer is implemented in Python and uses SQLAlchemy and pandas to extract and load data between PostgreSQL databases.

### ELT Implementation Choice: Python and dbt

This project implements an ELT (Extract, Load, Transform) architecture using a custom Python pipeline and dbt rather than an orchestration or ingestion platform such as Airbyte.

**Why Python was chosen**

- It provides greater control over extraction logic and incremental loading.
- It allows custom implementation of watermark management and UPSERT operations.
- It supports chunked extraction for larger tables, such as `order_items`.
- It provides an opportunity to demonstrate practical Python, SQLAlchemy, and database engineering skills.

Key pipeline features include:

- **Full Data Extraction:** Loads reference tables such as categories and products.
- **Incremental Extraction:** Uses the `updated_at` timestamp to identify records that have changed since the previous successful load.
- **Watermark Management:** Stores extraction progress in a control table (`control.watermarks`) to support incremental processing.
- **Chunked Extraction:** Processes large tables such as order items in manageable batches.
- **Upsert Loading:** Inserts new records and updates existing records using primary keys to avoid duplicate records.
- **Logging:** Records pipeline execution details, warnings, and errors in both the console and a log file.

**How to run the pipeline**

The ELT pipeline is executed from the project root directory using:

```bash
python -m src.main
```

The pipeline connects to the Supabase PostgreSQL source, extracts the required data, and loads it into the local PostgreSQL data warehouse.

## Data Transformation with dbt

dbt Core is used to transform raw data in the warehouse's `staging` schema into structured, analytics-ready datasets in the `analytics` schema.

The transformation layer is organised into four levels:

- **Staging Models:** Clean and standardise raw source data into consistent views.
- **Intermediate Models:** Handle reusable transformation logic, including customer identity mapping to identify duplicate customer records.
- **Core Data Marts:** Build dimensional models consisting of dimension tables and fact tables for analytical queries.
- **Reporting Data Marts:** Provide reusable business-focused tables for revenue, product performance, customer lifetime value, payment success, and customer retention analysis.

### dbt Execution

Run the following commands from the dbt project directory:

```bash
dbt run
```

Build models and execute their associated data quality tests:

```bash
dbt build
```

Generate dbt documentation:

```bash
dbt docs generate
```

The project uses dbt tests to validate data quality, including uniqueness and not-null constraints.

### Error Handling (Incorrect Password)

Attached is an image of the ternimal error message that indicated incorrect warehouse password for the local warehouse connection which prompted the need to correct the warehouse password that resulted to succesful connection of the pipeline to the warehouse.

![dbt lineage graph](docs/images/password_error.png)

![dbt lineage graph](docs/images/password_correction.png)

### Dimensional Modelling: Grain and Design Decisions

**Fact table grain**

Each row in `fct_orders` represents one individual customer order, while each row in `fct_order_items` represents one product line within an order. Each row in `fct_payments` represents one payment transaction or payment record associated with an order.

**Design decision**

I separated orders, order items, and payments into different fact tables because they represent different business processes and have different levels of detail. This prevents double-counting when analysing order values, product sales, and payment activity.

## Data Quality and Validation

Data quality checks are integrated into the transformation layer to improve the reliability and consistency of analytical datasets.

The project applies the following validation practices:

- **Uniqueness Tests:** Ensure key columns contain no duplicate values where uniqueness is expected.
- **Not-Null Tests:** Verify that important fields contain valid values.
- **Customer Identity Resolution:** Maps duplicate customer records to canonical customer IDs to provide more consistent customer-level analysis.
- **Data Standardisation:** Standardises order statuses and other fields used in reporting.
- **Data Reconciliation:** Examines relationships between orders, order items, and payments to identify inconsistencies.
- **Pipeline Logging:** Captures execution details to support monitoring and troubleshooting.

### Test Results

The full dbt build completed successfully:

- Models built: 20
- Data tests passed: 67
- Total successful build and test operations: 87
- Warnings: 0
- Errors: 0

These checks help ensure that the reporting models are built on structured and validated data.

## Warehouse Entity Relationship Diagram (ERD)

The diagram below illustrates the relationships between the dimension and fact tables in the analytics warehouse.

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
```

For the complete table definitions and design notes, see the [Warehouse ERD documentation](docs/warehouse_erd.md).

## dbt Data Lineage

The following diagram illustrates the data transformation workflow in this project, from the source tables through staging and intermediate models to the core and reporting marts.

![dbt lineage graph](docs/images/lineage-graph.png)

## Business Reporting

The project includes five dbt reporting models designed to answer key retail business questions.

| Reporting Model | Purpose |
|---|---|
| `rpt_monthly_revenue` | Tracks completed-order revenue by month and compares it with the previous month. |
| `rpt_product_performance` | Ranks the top five revenue-generating products within each category. |
| `rpt_customer_lifetime_value` | Calculates customer lifetime value and assigns Gold, Silver, and Bronze tiers. |
| `rpt_payment_success` | Measures payment success rates across different payment methods. |
| `rpt_customer_retention` | Tracks new and returning customers on a monthly basis. |

These reporting models are materialised as tables in the warehouse's `analytics` schema, making the results available for business analysis and downstream reporting tools.

## Technologies Used

The following technologies and tools were used to build the retail data platform:

| Technology | Purpose |
|---|---|
| Python | Data extraction and loading |
| pandas | Data manipulation and processing |
| SQLAlchemy | PostgreSQL database connectivity and interaction |
| PostgreSQL | Source database and local data warehouse |
| Supabase | Hosted PostgreSQL source database |
| dbt Core | Data transformation and testing |
| SQL | Data modelling and business analysis |
| Git and GitHub | Version control and project collaboration |
| VS Code | Development environment |

## Project Setup

### Prerequisites

Before running the project, ensure you have:

- Python 3.14 or later
- PostgreSQL
- A Supabase PostgreSQL source database
- dbt Core with the PostgreSQL adapter
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Adetotoun/retail-data-platform-group74.git
cd retail-data-platform-group74
```

### 2. Create and Activate a Virtual Environment

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

Provide your own Supabase source database and local PostgreSQL warehouse credentials.

### 5. Run the Python ETL Pipeline

From the project root:

```bash
python -m src.main
```

### 6. Install dbt

Install dbt Core and the PostgreSQL adapter:

```bash
pip install dbt-core==1.12.8 dbt-postgres==1.11.0
```
### 7. Configure dbt

Configure the `retail_analytics` profile in `~/.dbt/profiles.yml`.

The profile should use:
- **Profile name:** `retail_analytics`
- **Target:** `dev`
- **Database:** `retail_dw`
- **Schema:** `analytics`

Provide the connection details and credentials for your local PostgreSQL warehouse. Keep this file outside the Git repository and never commit database passwords.

Before running transformations, verify the connection:

```bash
dbt debug
```

### 8. Run dbt Transformations

Navigate to the dbt project directory:

```bash
cd dbt_projects/retail_analytics
```

Build the models and run the associated tests:

```bash
dbt build
```

Generate the dbt documentation:

```bash
dbt docs generate
```