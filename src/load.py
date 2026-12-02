def load_table(df, table_name, connection, schema="staging"):

    df.to_sql(
        name=table_name,
        con=connection,
        schema=schema,
        if_exists="append",
        index=False
    )

    print(f"Successfully loaded {len(df)} records into {schema}.{table_name}")