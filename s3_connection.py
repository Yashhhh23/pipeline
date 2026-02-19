import boto3
import config
from io import StringIO
import pandas as pd
from logger_setup import get_logger

logger = get_logger("s3_connection")


class S3Client:
    def __init__(self):
        logger.info("Initialising S3 client...")
        try:
            self.s3 = boto3.client(
                "s3",
                aws_access_key_id     = config.AWS_ACCESS_KEY_ID,
                aws_secret_access_key = config.AWS_SECRET_ACCESS_KEY,
                region_name           = config.AWS_REGION,
            )
            self.bucket = config.AWS_BUCKET_NAME
            logger.info("Successfully connected to S3 (bucket: %s, region: %s)",
                        self.bucket, config.AWS_REGION)
        except Exception as e:
            logger.exception("Failed to connect to S3: %s", e)
            raise


    def read_csv(self, file_name: str) -> pd.DataFrame:
        logger.info("Reading '%s' from S3 bucket '%s'...", file_name, self.bucket)
        try:
            response = self.s3.get_object(Bucket=self.bucket, Key=file_name)
            content  = response["Body"].read().decode("utf-8")
            df       = pd.read_csv(StringIO(content))
            logger.info("Successfully read '%s' — shape: %s", file_name, df.shape)
            return df
        except Exception as e:
            logger.exception("Error reading '%s' from S3: %s", file_name, e)
            raise


    def upload_csv(self, df: pd.DataFrame, file_name: str) -> None:
        logger.info("Uploading DataFrame as '%s' to S3...", file_name)
        try:
            csv_buffer = StringIO()
            df.to_csv(csv_buffer, index=False)
            self.s3.put_object(
                Bucket      = self.bucket,
                Key         = file_name,
                Body        = csv_buffer.getvalue(),
                ContentType = "text/csv",
            )
            logger.info("'%s' successfully uploaded to S3 (rows: %d)", file_name, len(df))
        except Exception as e:
            logger.exception("Error uploading '%s' to S3: %s", file_name, e)
            raise


    def upload_raw(self, content: bytes, file_name: str) -> None:
        logger.info("Uploading raw content as '%s' to S3...", file_name)
        try:
            self.s3.put_object(
                Bucket      = self.bucket,
                Key         = file_name,
                Body        = content,
                ContentType = "text/csv",
            )
            logger.info("'%s' raw content successfully uploaded to S3", file_name)
        except Exception as e:
            logger.exception("Error uploading raw content '%s' to S3: %s", file_name, e)
            raise
