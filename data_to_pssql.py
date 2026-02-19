from sqlalchemy import create_engine, text
import config
from s3_connection import S3Client
from logger_setup import get_logger

logger = get_logger("data_to_postgresql")

CLEANED_FILE = "titanic_cleaned.csv"
PG_SCHEMA    = "Titanic"
PG_TABLE     = "titanic"


def load_to_postgresql() -> None:
    logger.info("=== STEP 5 — LOAD TO POSTGRESQL ===")

    try:
        s3 = S3Client()
        df = s3.read_csv(CLEANED_FILE)
        logger.info("Read '%s' from S3 — %d rows, %d columns", CLEANED_FILE, *df.shape)
    except Exception as e:
        logger.exception("Failed to read '%s' from S3: %s", CLEANED_FILE, e)
        raise


    logger.info("Casting column data types...")
    try:
        df["PassengerId"] = df["PassengerId"].astype(int)
        df["Survived"]    = df["Survived"].astype(int)
        df["Pclass"]      = df["Pclass"].astype(int)
        df["Name"]        = df["Name"].fillna("").astype(str)
        df["Sex"]         = df["Sex"].fillna("").astype(str)
        df["Age"]         = df["Age"].fillna(0).astype(int)
        df["SibSp"]       = df["SibSp"].astype(int)
        df["Parch"]       = df["Parch"].astype(int)
        df["Ticket"]      = df["Ticket"].fillna("").astype(str)
        df["Fare"]        = df["Fare"].round(1).astype(float)
        df["Cabin"]       = df["Cabin"].fillna("").astype(str)
        df["Embarked"]    = df["Embarked"].fillna("").astype(str)
        df.columns        = df.columns.str.lower()
        logger.info("Column types cast successfully")
    except Exception as e:
        logger.exception("Error casting column types: %s", e)
        raise

    # ── 3. Connect to PostgreSQL ───────────────────────────────────────
    conn_str = (
        f"postgresql://{config.PG_USER}:{config.PG_PASSWORD}"
        f"@{config.PG_HOST}:{config.PG_PORT}/{config.PG_DATABASE}"
    )
    logger.info("Connecting to PostgreSQL at %s:%s/%s...",
                config.PG_HOST, config.PG_PORT, config.PG_DATABASE)
    try:
        engine = create_engine(conn_str)
        logger.info("PostgreSQL connection established")
    except Exception as e:
        logger.exception("Failed to create PostgreSQL engine: %s", e)
        raise

    # ── 4. Create table if it doesn't exist ───────────────────────────
    logger.info("Ensuring table '%s.%s' exists...", PG_SCHEMA, PG_TABLE)
    try:
        with engine.connect() as conn:
            conn.execute(text(f"""
                CREATE TABLE IF NOT EXISTS "{PG_SCHEMA}".{PG_TABLE} (
                    passengerid   INT PRIMARY KEY,
                    survived      INT,
                    pclass        INT,
                    name          TEXT,
                    sex           TEXT,
                    age           INT,
                    sibsp         INT,
                    parch         INT,
                    ticket        TEXT,
                    fare          FLOAT,
                    cabin         TEXT,
                    embarked      TEXT
                )
            """))
            conn.commit()
        logger.info("Table '%s.%s' is ready", PG_SCHEMA, PG_TABLE)
    except Exception as e:
        logger.exception("Error creating table: %s", e)
        raise

    # ── 5. Insert data ─────────────────────────────────────────────────
    logger.info("Inserting %d rows into '%s.%s'...", len(df), PG_SCHEMA, PG_TABLE)
    try:
        df.to_sql(
            name      = PG_TABLE,
            con       = engine,
            schema    = PG_SCHEMA,
            if_exists = "replace",
            index     = False,
        )
        logger.info("Successfully inserted %d rows into PostgreSQL", len(df))
    except Exception as e:
        logger.exception("Error inserting data into PostgreSQL: %s", e)
        raise


if __name__ == "__main__":
    load_to_postgresql()
