from sqlalchemy import text
import pandas as pd


SOURCE_TABLES = {
    "categories",
    "customers",
    "addresses",
    "products",
    "orders",
    "order_items",
    "payments"
}


def validate_table_name(table_name):
    if table_name not in SOURCE_TABLES:
        raise ValueError(f"Unsupported source table: {table_name}")

    
def extract_table(connection, table_name):

    validate_table_name(table_name)

    query = f"SELECT * FROM shop.{table_name}"

    df = pd.read_sql(query, connection)

    return df


def extract_table_in_chunks(connection, table_name, chunk_size=1000):

    validate_table_name(table_name)

    query = f"SELECT * FROM shop.{table_name}"

    chunks = pd.read_sql(
        query,
        connection,
        chunksize=chunk_size
    )

    return chunks

def extract_incremental(connection, table_name, last_updated_at):

    validate_table_name(table_name)

    query = text(f"""
        SELECT *
        FROM shop.{table_name}
        WHERE updated_at > :last_updated_at
        ORDER BY updated_at
    """)

    df = pd.read_sql(
        query,
        connection,
        params={"last_updated_at": last_updated_at}
    )

    return df

def extract_incremental_in_chunks(
        connection,
        table_name,
        last_updated_at,
        chunk_size=1000
    ):

    validate_table_name(table_name)

    query = text(f"""
        SELECT *
        FROM shop.{table_name}
        WHERE updated_at > :last_updated_at
        ORDER BY updated_at
    """)

    chunks = pd.read_sql(
        query,
        connection,
        params={"last_updated_at": last_updated_at},
        chunksize=chunk_size
    )

    return chunks