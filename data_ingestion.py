import requests
from s3_connection import S3Client
from logger_setup import get_logger

logger = get_logger("data_ingestion")

SOURCE_URL  = "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"
TARGET_FILE = "titanic.csv"


def ingest_data() -> None:
    logger.info("=== STEP 1 — DATA INGESTION ===")
    logger.info("Fetching data from: %s", SOURCE_URL)

    try:
        response = requests.get(SOURCE_URL, timeout=30)
        response.raise_for_status()
        logger.info("HTTP %d — received %d bytes", response.status_code, len(response.content))

        s3 = S3Client()
        s3.upload_raw(response.content, TARGET_FILE)

        logger.info("Data ingestion complete — '%s' is now in S3.", TARGET_FILE)

    except requests.RequestException as e:
        logger.exception("Network error during data ingestion: %s", e)
        raise
    except Exception as e:
        logger.exception("Unexpected error during data ingestion: %s", e)
        raise


if __name__ == "__main__":
    ingest_data()
