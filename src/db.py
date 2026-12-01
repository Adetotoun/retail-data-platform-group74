from sqlalchemy import create_engine, URL


def create_db_engine(config):

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=config["username"],
        password=config["password"],
        host=config["host"],
        port=int(config["port"]),
        database=config["database"],
        query=config.get("query", {})
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True
    )
