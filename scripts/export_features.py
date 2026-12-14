
import os
import pandas as pd
import psycopg2
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(BASE_DIR / ".env", override=True)

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

print("Connected to PostgreSQL!")

query = """
SELECT *
FROM public.delivery_features
ORDER BY order_timestamp, order_id;
"""

df = pd.read_sql_query(query, conn)
conn.close()

output_path = OUTPUT_DIR / "sql_features.csv"
df.to_csv(output_path, index=False)

print("Export completed!")
print("Dataset shape:", df.shape)
print("Saved to:", output_path)
print(df.head())
