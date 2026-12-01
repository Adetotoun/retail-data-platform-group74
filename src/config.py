import os 
from dotenv import load_dotenv

load_dotenv(override=True)

def get_config():

    config = {
        "SOURCE_DB_HOST": os.getenv("SOURCE_DB_HOST"),
        "SOURCE_DB_PORT": os.getenv("SOURCE_DB_PORT", "5432"),
        "SOURCE_DB_NAME": os.getenv("SOURCE_DB_NAME"),
        "SOURCE_DB_USER": os.getenv("SOURCE_DB_USER"),
        "SOURCE_DB_PASSWORD": os.getenv("SOURCE_DB_PASSWORD"),
        "SOURCE_DB_SCHEMA": os.getenv("SOURCE_DB_SCHEMA", "shop")
    }

    required = ["SOURCE_DB_HOST", "SOURCE_DB_NAME", "SOURCE_DB_USER", "SOURCE_DB_PASSWORD" ]

    missing = [
        key for key in required if not config[key]
    ]

    if missing:
        raise ValueError(
            "Missing environment variable(s): " + ", ".join(missing)
        )

    return config


        