import pandas as pd

def extract_table(connection, table_name):

    query = f"SELECT * FROM shop.{table_name}"

    df = pd.read_sql(query, connection)

    return df


def extract_in_chunks(connection, table_name, chunk_size=1000):

    query = f"SELECT * FROM shop.{table_name}"

    chunks = pd.read_sql(
        query,
        connection,
        chunksize=chunk_size
    )

    return chunks
