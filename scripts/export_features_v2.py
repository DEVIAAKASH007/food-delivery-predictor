
import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def export_features():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    print("Connected to PostgreSQL!")

    query = """
        SELECT *
        FROM public.delivery_features_v2
        ORDER BY order_timestamp, order_id;
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    os.makedirs("data/processed", exist_ok=True)

    output_path = "data/processed/sql_features_v2.csv"
    df.to_csv(output_path, index=False)

    print("Export completed!")
    print("Dataset shape:", df.shape)
    print("Saved to:", output_path)
    print("\nColumns:")
    print(df.columns.tolist())

if __name__ == "__main__":
    export_features()
