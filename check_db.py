
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv(".env", override=True)

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

cur = conn.cursor()

cur.execute("""
    SELECT
        current_database(),
        current_user,
        current_schema(),
        inet_server_port();
""")

print("Connection details:", cur.fetchone())

cur.execute("""
    SELECT table_schema, table_name
    FROM information_schema.tables
    WHERE table_name = 'delivery_orders';
""")

print("Matching tables:", cur.fetchall())

cur.close()
conn.close()
