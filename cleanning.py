from ETL_MAIN import DataTransformer
from s3_connection import S3Client
from logger_setup import get_logger

logger = get_logger("cleaning")

CLEANED_FILE = "titanic_cleaned.csv"


def clean_and_upload() -> None:
    logger.info("=== STEP 4 — CLEANING & UPLOAD TO S3 ===")

    try:
        transformer = DataTransformer()
        df = transformer.run_all()

        logger.info("Cleaned data preview (first 5 rows):\n%s", df.head())
        logger.info("Null counts after cleaning:\n%s", df.isnull().sum())

        s3 = S3Client()
        s3.upload_csv(df, CLEANED_FILE)

        logger.info("Cleaning step complete — '%s' uploaded to S3.", CLEANED_FILE)

    except Exception as e:
        logger.exception(".Error during cleaning/upload step: %s", e)
        raise


if __name__ == "__main__":
    clean_and_upload()
