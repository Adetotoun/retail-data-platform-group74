from datetime import timedelta
from src.logger import logger

from src.config import get_config, get_warehouse_config
from src.db import create_db_engine

from src.extract import (
    extract_table,
    extract_table_in_chunks,
    extract_incremental,
    extract_incremental_in_chunks
)

from src.load import load_table

from src.watermark import (
    create_watermark_table,
    get_last_watermark,
    save_watermark,
    get_max_updated_at,
    get_safe_watermark,
    get_source_current_time
)


def main():
    logger.info("Starting retail data pipeline")

    source_config = get_config()
    warehouse_config = get_warehouse_config()

    source_engine = create_db_engine(source_config)
    warehouse_engine = create_db_engine(warehouse_config)

    logger.info("Source database engine created successfully")
    logger.info("Warehouse database engine created successfully")

    try:
        with source_engine.connect() as source_connection:
            logger.info("Successfully connected to source database")

            source_current_time = get_source_current_time(source_connection)
            logger.info("Retrieved current time from source database")

            logger.info(f"source database time: {source_current_time}")

            with warehouse_engine.begin() as warehouse_connection:
                logger.info("Successfully connected to warehouse database")

                create_watermark_table(warehouse_connection)
                logger.info("Watermark table created or verified successfully")

                full_load_tables = [
                    "categories",
                    "products"
                ]

                incremental_tables = [
                    "customers",
                    "addresses",
                    "orders",
                    "payments"
                ]

                for table in full_load_tables:
                    logger.info(f"Starting full extraction for {table}")

                    df = extract_table(source_connection, table)

                    logger.info(f"{table}: {len(df)} records extracted")

                    load_table(
                        df,
                        table,
                        warehouse_connection
                    )

                for table in incremental_tables:
                    logger.info(f"Starting incremental processing for {table}")

                    last_watermark = get_last_watermark(
                        warehouse_connection,
                        table
                    )
                    logger.info(f"Retrieved last watermark for {table}: {last_watermark}")

                    if last_watermark is None:
                        logger.warning(f"No watermark found for {table}. Performing initial load")

                        df = extract_table(source_connection, table)

                        logger.info(f"{table}: {len(df)} records extracted during initial load")

                        load_table(df, table, warehouse_connection)
                        logger.info(f"{table}: {len(df)} records loaded successfully")

                        max_updated_at = get_safe_watermark(df, source_current_time)

                        if max_updated_at is not None:
                            save_watermark(
                                 warehouse_connection,
                                table,
                                max_updated_at
                            )
                            logger.info(f"{table}: watermark saved successfully at {max_updated_at}")
                    else:
                        overlap_watermark = last_watermark - timedelta(minutes=5)
                        logger.info(f"Extracting {table} records updated after {overlap_watermark}")

                        df = extract_incremental(
                            source_connection,
                            table,
                            overlap_watermark
                        )

                        logger.info(f"{table}: {len(df)} changed records extracted")

                        if not df.empty:
                            load_table(df, table, warehouse_connection)

                            logger.info(f"{table}: {len(df)} changed records loaded successfully")

                            max_updated_at = get_safe_watermark(df, source_current_time)

                            if max_updated_at is not None and max_updated_at > last_watermark:
                                save_watermark(
                                    warehouse_connection,
                                    table,
                                    max_updated_at
                                )

                                logger.info(f"{table}: watermark updated successfully to {max_updated_at}")

                logger.info("Starting order_items processing")

                order_items_watermark = get_last_watermark(
                                             warehouse_connection,
                                            "order_items"
                                        )
                logger.info(f"Retrieved last watermark for order_items: {order_items_watermark}")

                if order_items_watermark is None:
                    logger.warning("No watermark found for order_items. Performing initial load.")

                    chunks = extract_table_in_chunks(
                                source_connection,
                                "order_items",
                                chunk_size=1000
                            )
                    logger.info("Started extracting order_items in chunks of 1000")

                    total_records = 0
                    max_updated_at = None

                    for chunk_number, chunk in enumerate(chunks, start=1):
                        logger.info(f"Chunk {chunk_number}: {len(chunk)} records extracted")

                        load_table(chunk, "order_items", warehouse_connection)
                        logger.info(f"order_items chunk {chunk_number}: {len(chunk)} records loaded successfully")

                        chunk_max_updated_at = get_safe_watermark(chunk, source_current_time)

                        if chunk_max_updated_at is not None:
                            if max_updated_at is None or chunk_max_updated_at > max_updated_at:
                                max_updated_at = chunk_max_updated_at

                        total_records += len(chunk)

                    logger.info(f"Total order_items records loaded: {total_records}")

                    if max_updated_at is not None:
                        save_watermark(
                            warehouse_connection,
                            "order_items",
                            max_updated_at
                        )
                        logger.info(f"order_items watermark saved successfully at {max_updated_at}")
                else:
                    overlap_watermark = order_items_watermark - timedelta(minutes=5)

                    logger.info(f"Extracting order_items updated after {overlap_watermark}")

                    chunks = extract_incremental_in_chunks(
                                source_connection,
                                "order_items",
                                overlap_watermark,
                                chunk_size=1000
                            )
                    logger.info("Started incremental order_items extraction in chunks of 1000")

                    total_records = 0
                    max_updated_at = None

                    for chunk_number, chunk in enumerate(chunks, start=1):
                        logger.info(f"order_items incremental chunk {chunk_number}: {len(chunk)} records extracted")

                        load_table(chunk, "order_items", warehouse_connection)
                        logger.info(f"order_items incremental chunk {chunk_number}: {len(chunk)} records loaded successfully")

                        chunk_max_updated_at = get_safe_watermark(chunk, source_current_time)

                        if chunk_max_updated_at is not None:
                            if max_updated_at is None or chunk_max_updated_at > max_updated_at:
                                max_updated_at = chunk_max_updated_at

                        total_records += len(chunk)

                    logger.info(f"Total changed order_items records loaded: {total_records}")

                    if max_updated_at is not None and max_updated_at > order_items_watermark:
                        save_watermark(
                             warehouse_connection,
                             "order_items",
                             max_updated_at
                        )
                        logger.info(f"order_items watermark updated successfully to {max_updated_at}")

        logger.info("Data pipeline completed successfully!")

    except Exception as error:
        logger.exception("Data pipeline failed.")
        raise

    finally:
        source_engine.dispose()
        warehouse_engine.dispose()


if __name__ == "__main__":
    main()
