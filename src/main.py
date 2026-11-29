from sqlalchemy import text
from src.config import get_config
from src.db import create_db_engine
from src.extract import extract_table
from src.extract import extract_in_chunks


def main():
    config = get_config()
    engine = create_db_engine(config)

    """source_tables = [
        "categories",
        "customers",
        "addresses",
        "products",
        "orders",
        "order_items",
        "payments"
    ]

    try:
        with engine.connect() as connection:

            for table in source_tables:

                df = extract_table(connection, table)

                print(f"{table}: {len(df)} records extracted")

    except Exception as error:
        print("Data extraction failed.")
        print(f"Error: {error}")
        raise

    finally:
        engine.dispose()"""

    """try:
        with engine.connect() as connection:

            total_records = 0
            chunk_number = 0

            chunks = extract_in_chunks(
                connection,
                "order_items",
                chunk_size=1000
            )

            for chunk in chunks:

                chunk_number += 1
                records = len(chunk)
                total_records += records

                print(
                    f"Chunk {chunk_number}: "
                    f"{records} records extracted"
                )

            print("\nChunked extraction successful!")
            print(f"Total records: {total_records}")

    except Exception as error:
        print("Data extraction failed.")
        print(f"Error: {error}")
        raise

    finally:
        engine.dispose()"""

    try:
        with engine.connect() as connection:

            query = text("""
                SELECT
                    MIN(updated_at) AS earliest_update,
                    MAX(updated_at) AS latest_update,
                    COUNT(*) AS total_records
                FROM shop.orders
            """)

            result = connection.execute(query)
            row = result.fetchone()

            print("Orders timestamp inspection:")
            print(f"Earliest update: {row.earliest_update}")
            print(f"Latest update: {row.latest_update}")
            print(f"Total records: {row.total_records}")

    except Exception as error:
        print(f"Error: {error}")
        raise

    finally:
        engine.dispose()

if __name__ == "__main__":
    main()
