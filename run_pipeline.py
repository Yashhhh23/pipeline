
import sys
import time
from logger_setup import get_logger
from data_ingestion  import ingest_data
from data_extraction_ import get_data_from_s3
from cleanning       import clean_and_upload
from data_to_pssql   import load_to_postgresql

logger = get_logger("run_pipeline")


def run_step(step_number: int, step_name: str, fn, *args, **kwargs):
    separator = "=" * 60
    logger.info(separator)
    logger.info("PIPELINE STEP %d — %s", step_number, step_name)
    logger.info(separator)

    start = time.time()
    try:
        result = fn(*args, **kwargs)
        elapsed = time.time() - start
        logger.info("  Step %d ('%s') completed in %.2f seconds", step_number, step_name, elapsed)
        return result
    except Exception as e:
        elapsed = time.time() - start
        logger.error("  Step %d ('%s') FAILED after %.2f seconds: %s",
                     step_number, step_name, elapsed, e)
        raise


def main():
    pipeline_start = time.time()
    logger.info("=" * 60)
    logger.info("  TITANIC ETL PIPELINE — STARTING")
    logger.info("=" * 60)

    try:
        run_step(1, "Data Ingestion (Web → S3)", ingest_data)

        df_raw = run_step(2, "Data Extraction (S3 → DataFrame)", get_data_from_s3)
        logger.info("Raw data shape: %s | nulls:\n%s",
                    df_raw.shape, df_raw.isnull().sum()[df_raw.isnull().sum() > 0])

        run_step(3, "Data Cleaning & Upload (Transform → S3)", clean_and_upload)

        run_step(4, "Load to PostgreSQL (S3 → PostgreSQL)", load_to_postgresql)

    except Exception as e:
        logger.error("Pipeline aborted due to an error: %s", e)
        sys.exit(1)

    total_time = time.time() - pipeline_start
    logger.info("=" * 60)
    logger.info("  PIPELINE COMPLETED SUCCESSFULLY in %.2f seconds", total_time)
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
