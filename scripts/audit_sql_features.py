
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "sql_features.csv"

df = pd.read_csv(DATA_PATH)

print("DATASET SHAPE:", df.shape)

print("\nCOLUMNS:")
print(df.columns.tolist())

print("\nMISSING VALUES:")
print(df.isnull().sum())

print("\nDUPLICATE ORDER IDs:")
print(df["order_id"].duplicated().sum())

print("\nHISTORICAL FEATURE SUMMARY:")
print(
    df[
        [
            "rider_previous_20_avg",
            "restaurant_previous_20_prep_avg",
            "rider_previous_order_count"
        ]
    ].describe()
)

print("\nAUDIT COMPLETED!")
