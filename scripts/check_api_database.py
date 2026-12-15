
import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from api.database import get_db_connection


try:
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT current_database(), COUNT(*)
        FROM public.delivery_orders
    """)

    result = cursor.fetchone()

    print("Database connection successful!")
    print("Database:", result[0])
    print("Training orders:", result[1])

    cursor.close()
    connection.close()

except Exception as error:
    print("Connection test failed:", error)
