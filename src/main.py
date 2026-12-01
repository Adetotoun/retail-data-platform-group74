from sqlalchemy import text
from src.config import get_config
from src.config import get_warehouse_config
from src.db import create_db_engine
from src.extract import extract_table
from src.extract import extract_in_chunks
from src.extract import extract_incremental
from src.extract import extract_incremental_in_chunks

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

    """last_updated_at = "2026-11-01 00:00:00+00:00"

    incremental_tables = [
        "customers",
        "addresses",
        "orders",
        "order_items",
        "payments"
    ]

    try:
        with engine.connect() as connection:

            for table in incremental_tables:

                df = extract_incremental(
                    connection,
                    table,
                    last_updated_at
                )

                print(f"{table}: {len(df)} records extracted")

        print("\nIncremental extraction completed!")

    except Exception as error:
        print("Incremental extraction failed.")
        print(f"Error: {error}")
        raise

    finally:
        engine.dispose()"""
    """try:
            with engine.connect() as connection:
                
                total_records = 0
                chunk_number = 0
                last_updated_at = "2026-11-01 00:00:00+00:00"
    
                chunks = extract_incremental_in_chunks(
                    connection,
                    "order_items",
                    last_updated_at,
                    chunk_size=100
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

            query = text("SELECT current_database()")

            result = connection.execute(query)

            database_name = result.scalar()

            print("Warehouse connection successful!")
            print(f"Connected database: {database_name}")

    except Exception as error:
        print("Warehouse connection failed.")
        print(f"Error: {error}")
        raise

    finally:
        engine.dispose()

if __name__ == "__main__":
    main()
