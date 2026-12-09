from sqlalchemy import create_engine, URL
from src.logger import logger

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

    engine = create_engine(
    connection_url,
    pool_pre_ping=True
    )

    logger.info(f"Database engine created successfully for {config['database']}")

    return engine
