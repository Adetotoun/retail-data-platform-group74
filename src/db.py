from sqlalchemy import create_engine, URL


def create_db_engine(config):

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=config["SOURCE_DB_USER"],
        password=config["SOURCE_DB_PASSWORD"],
        host=config["SOURCE_DB_HOST"],
        port=int(config["SOURCE_DB_PORT"]),
        database=config["SOURCE_DB_NAME"],
        query={"sslmode": "require"}
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True
    )
