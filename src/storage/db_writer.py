import sqlite3
import pandas as pd
from loguru import logger

class DBWriter:
    def __init__(self, db_path="data/processed/harvester.db"):
        self.db_path = db_path

    def save_df(self, df, table_name="books"):
        """Saves a DataFrame to a SQLite table. Overwrites existing data."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                df.to_sql(table_name, conn, if_exists='replace', index=False)
            logger.success(f"🗄️ Database updated: {self.db_path}")
        except Exception as e:
            logger.error(f"💥 Database error: {e}")