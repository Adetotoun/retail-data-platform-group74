from sqlalchemy import text
from src.logger import logger

def create_watermark_table(connection):

    query = text("""
        CREATE SCHEMA IF NOT EXISTS control;

        CREATE TABLE IF NOT EXISTS control.watermarks (
            table_name VARCHAR(100) PRIMARY KEY,
            last_updated_at TIMESTAMPTZ,
            updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
        );
    """)

    connection.execute(query)

    logger.info("Watermark table is ready.")


def get_last_watermark(connection, table_name):

    query = text("""
        SELECT last_updated_at
        FROM control.watermarks
        WHERE table_name = :table_name
    """)

    result = connection.execute(
        query,
        {"table_name": table_name}
    )

    watermark = result.scalar_one_or_none()

    return watermark

def save_watermark(connection, table_name, last_updated_at):

    query = text("""
        INSERT INTO control.watermarks (
            table_name,
            last_updated_at
        )
        VALUES (
            :table_name,
            :last_updated_at
        )
        ON CONFLICT (table_name)
        DO UPDATE SET
            last_updated_at = EXCLUDED.last_updated_at,
            updated_at = CURRENT_TIMESTAMP
    """)

    connection.execute(
        query,
        {
            "table_name": table_name,
            "last_updated_at": last_updated_at
        }
    )

    logger.info(f"Watermark saved for {table_name}")

def get_latest_updated_at(connection, table_name):

    allowed_tables = {
        "customers",
        "addresses",
        "orders",
        "order_items",
        "payments"
    }

    if table_name not in allowed_tables:
        raise ValueError(f"Unsupported table: {table_name}")

    query = text(f"""
        SELECT MAX(updated_at)
        FROM shop.{table_name}
    """)

    result = connection.execute(query)

    return result.scalar_one_or_none()

def get_max_updated_at(df):

    if df.empty:
        return None

    return df["updated_at"].max()

def get_safe_watermark(df, current_time):
    if df.empty:
        return None

    valid_records = df[df["updated_at"] <= current_time]

    if valid_records.empty:
        return None

    return valid_records["updated_at"].max()

def get_source_current_time(connection):
    query = text("SELECT CURRENT_TIMESTAMP")

    result = connection.execute(query)

    return result.scalar_one()