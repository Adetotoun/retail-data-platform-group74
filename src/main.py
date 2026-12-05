from src.config import get_config, get_warehouse_config
from src.db import create_db_engine
from src.extract import extract_table, extract_table_in_chunks
from src.load import load_table
from src.watermark import create_watermark_table, get_last_watermark, save_watermark, get_latest_updated_at, get_max_updated_at
def main():
    source_config = get_config()
    warehouse_config = get_warehouse_config()

    source_engine = create_db_engine(source_config)
    warehouse_engine = create_db_engine(warehouse_config)

    try:
        with source_engine.connect() as source_connection:
            customers_df = extract_table(source_connection, "customers")
            max_customer_update = get_max_updated_at(customers_df)
            print(f"Maximum extracted customer update: {max_customer_update}")
            with warehouse_engine.begin() as warehouse_connection:

                create_watermark_table(warehouse_connection)

                tables = [
                    "categories",
                    "addresses",
                    "products",
                    "orders",
                    "payments",
                    "customers"
                ]

                for table in tables:

                    df = extract_table(
                        source_connection,
                        table
                    )

                    print(
                        f"{table}: {len(df)} records extracted"
                    )

                    load_table(
                        df,
                        table,
                        warehouse_connection
                    )

                print("\nExtracting order_items in chunks...")

                chunks = extract_table_in_chunks(
                    source_connection,
                    "order_items",
                    chunk_size=1000
                )

                total_records = 0

                for chunk_number, chunk in enumerate(chunks, start=1):

                    print(
                        f"Chunk {chunk_number}: "
                        f"{len(chunk)} records extracted"
                    )

                    load_table(
                        chunk,
                        "order_items",
                        warehouse_connection
                    )

                    total_records += len(chunk)

                print(
                    f"Total order_items records loaded: "
                    f"{total_records}"
                )

        print("\nInitial full load completed successfully!")

    except Exception as error:
        print("Data pipeline failed.")
        print(f"Error: {error}")
        raise

    finally:
        source_engine.dispose()
        warehouse_engine.dispose()


if __name__ == "__main__":
    main()
