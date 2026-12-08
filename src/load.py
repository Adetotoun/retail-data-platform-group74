import pandas as pd
from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.postgresql import insert

from src.logger import logger

TABLE_PRIMARY_KEYS = {
    "categories": "category_id",
    "customers": "customer_id",
    "addresses": "address_id",
    "products": "product_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id"
}


def load_table(df, table_name, connection, schema="staging",
               batch_size=1000):

    if table_name not in TABLE_PRIMARY_KEYS:
        raise ValueError(f"Unsupported table: {table_name}")
    
    if df.empty:
        logger.info(f"No records to load into {schema}.{table_name}")
        return 0

    primary_key = TABLE_PRIMARY_KEYS[table_name]

    metadata = MetaData()

    table = Table(
        table_name,
        metadata,
        schema=schema,
        autoload_with=connection
    )

    df = df.astype(object).where(pd.notna(df), None)

    records = df.to_dict(orient="records")

    insert_statement = insert(table)

    update_columns = {
        column.name: insert_statement.excluded[column.name]
        for column in table.columns
        if column.name != primary_key
    }

    upsert_statement = insert_statement.on_conflict_do_update(
        index_elements=[table.c[primary_key]],
        set_=update_columns
    )

    for start in range(0, len(records), batch_size):

        batch = records[start:start + batch_size]

        connection.execute(
            upsert_statement,
            batch
        )

    logger.info(
        f"Successfully upserted {len(records)} records "
        f"into {schema}.{table_name}"
    )

    return len(records)
