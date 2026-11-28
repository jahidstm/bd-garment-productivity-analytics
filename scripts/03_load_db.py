# Load the clean CSV into PostgreSQL. The password is read from pgpass.conf by libpq.
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
engine = create_engine("postgresql+psycopg2://postgres@localhost:5432/garment_db")
df = pd.read_csv(ROOT / "data" / "processed" / "garment_clean.csv")

with engine.begin() as conn:
    conn.exec_driver_sql((ROOT / "sql" / "00_schema.sql").read_text())
    df.to_sql("production", conn, if_exists="append", index=False)
    loaded = conn.execute(text("SELECT COUNT(*) FROM production")).scalar()

assert loaded == len(df)
print("loaded", loaded, "rows into production")
