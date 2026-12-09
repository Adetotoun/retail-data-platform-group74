import os 
from dotenv import load_dotenv
from src.logger import logger

load_dotenv(override=True)

def get_config():

    config = {
        "host": os.getenv("SOURCE_DB_HOST"),
        "port": os.getenv("SOURCE_DB_PORT", "5432"),
        "database": os.getenv("SOURCE_DB_NAME"),
        "username": os.getenv("SOURCE_DB_USER"),
        "password": os.getenv("SOURCE_DB_PASSWORD"),
        "schema": os.getenv("SOURCE_DB_SCHEMA", "shop"),
        "query": {"sslmode": "require"}
    }

    required = ["host", "database", "username", "password"]

    missing = [
        key for key in required if not config[key]
    ]

    if missing:
        raise ValueError(
            "Missing environment variable(s): " + ", ".join(missing)
        )

    logger.info("Source database configuration loaded successfully")

    return config

def get_warehouse_config():
    config = {
        "host": os.getenv("WAREHOUSE_DB_HOST"),
        "port": os.getenv("WAREHOUSE_DB_PORT", "5432"),
        "database": os.getenv("WAREHOUSE_DB_NAME"),
        "username": os.getenv("WAREHOUSE_DB_USER"),
        "password": os.getenv("WAREHOUSE_DB_PASSWORD"),
        "query": {}
    }

    required = ["host", "database", "username", "password"]

    missing = [key for key in required if not config[key]]

    if missing:
        raise ValueError(
            "Missing warehouse environment variable(s): " + ", ".join(missing)
        )

    logger.info("Warehouse database configuration loaded successfully")

    return config


        