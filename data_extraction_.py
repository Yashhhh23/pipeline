import pandas as pd
from s3_connection import S3Client
from logger_setup import get_logger

logger = get_logger("data_extraction")

SOURCE_FILE = "titanic.csv"


def get_data_from_s3() -> pd.DataFrame:
    logger.info("=== STEP 2 — DATA EXTRACTION ===")
    logger.info("Extracting '%s' from S3...", SOURCE_FILE)

    try:
        s3 = S3Client()
        df = s3.read_csv(SOURCE_FILE)
        logger.info("Extraction successful — %d rows, %d columns", *df.shape)
        logger.debug("Columns: %s", df.columns.tolist())
        return df

    except Exception as e:
        logger.exception("Error during data extraction: %s", e)
        raise


if __name__ == "__main__":
    df = get_data_from_s3()
    print(df.head())
