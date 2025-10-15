import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("❌ DATABASE_URL not found in .env file.")

if DATABASE_URL.startswith("postgresql//"):
    DATABASE_URL = DATABASE_URL.replace("postgresql//", "postgresql+psycopg2://")

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        print("✅ Connected to PostgreSQL database successfully!")
except Exception as e:
    print("❌ Failed to connect to database:", e)
    exit()


def load_to_postgres(df: pd.DataFrame, table_name: str, chunk_size: int = 100000):
    """Load DataFrame into PostgreSQL in chunks."""
    if df.empty:
        print(f"⚠️ Skipping {table_name}: DataFrame is empty.")
        return

    print(f"🚀 Loading {len(df)} rows into '{table_name}' table...")

    try:
        for i in range(0, len(df), chunk_size):
            chunk = df.iloc[i:i + chunk_size]
            chunk.to_sql(table_name, engine, if_exists="replace" if i == 0 else "append", index=False)
            print(f"✅ Inserted rows {i}–{i + len(chunk)} into {table_name}")

        print(f"🎯 Successfully loaded '{table_name}' table.")
    except Exception as e:
        print(f"❌ Failed to load {table_name}: {e}")
