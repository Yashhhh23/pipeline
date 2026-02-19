import pandas as pd
from data_extraction_ import get_data_from_s3
from logger_setup import get_logger

logger = get_logger("ETL_MAIN")

class DataTransformer:

    def __init__(self):
        logger.info("=== STEP 3 — DATA TRANSFORMATION ===")
        logger.info("Loading raw data from S3 into transformer...")
        self.df = get_data_from_s3()
        logger.info("DataTransformer ready — %d rows loaded", len(self.df))

    def drop_duplicates(self) -> "DataTransformer":
        before = len(self.df)
        self.df = self.df.drop_duplicates()
        after   = len(self.df)
        removed = before - after
        logger.info("drop_duplicates: removed %d duplicate row(s) (%d → %d)", removed, before, after)
        return self

    def encode_gender(self) -> "DataTransformer":
        mapping = {"male": "M", "female": "F"}
        self.df["Sex"] = self.df["Sex"].replace(mapping)
        counts = self.df["Sex"].value_counts().to_dict()
        logger.info("encode_gender: 'male' → 'M', 'female' → 'F' | distribution: %s", counts)
        return self

    def age_to_int(self) -> "DataTransformer":
        nulls_before = self.df["Age"].isnull().sum()
        self.df["Age"] = self.df["Age"].fillna(0).astype(int)
        logger.info("age_to_int: filled %d null Age value(s) with 0 and cast to int", nulls_before)
        return self

    def round_fare(self) -> "DataTransformer":
        self.df["Fare"] = self.df["Fare"].round(1)
        logger.info("round_fare: Fare column rounded to 1 decimal place")
        return self

    def get_df(self) -> pd.DataFrame:
        logger.info("Transformation complete — final shape: %s", self.df.shape)
        null_summary = self.df.isnull().sum()
        logger.debug("Null counts after transformation:\n%s", null_summary[null_summary > 0])
        return self.df

    def run_all(self) -> pd.DataFrame:
        logger.info("Running all transformation steps...")
        return (
            self.drop_duplicates()
                .encode_gender()
                .age_to_int()
                .round_fare()
                .get_df()
        )


if __name__ == "__main__":
    transformer = DataTransformer()
    df = transformer.run_all()
    print(df.head())
