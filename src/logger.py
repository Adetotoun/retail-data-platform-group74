import logging
from pathlib import Path

# Create a logger
logger = logging.getLogger("retail_etl")
logger.setLevel(logging.INFO)

# Prevent duplicate handlers
if not logger.handlers:

    # Create logs directory
    log_directory = Path(__file__).resolve().parent.parent / "logs"
    log_directory.mkdir(exist_ok=True)

    # Create handlers
    file_handler = logging.FileHandler(
        log_directory / "etl_pipeline.log",
        encoding="utf-8"
    )

    console_handler = logging.StreamHandler()

    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    # Attach formatter to handlers
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Attach handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


#logger.info("Logging system initialized successfully")
#logger.warning("This is a sample warning message")
