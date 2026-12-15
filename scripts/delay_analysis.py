
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "train.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load training data only
df = pd.read_csv(DATA_PATH)

df["order_timestamp"] = pd.to_datetime(df["order_timestamp"])
df["order_hour"] = df["order_timestamp"].dt.hour

print("DATA SHAPE:", df.shape)


def analyze_group(column):
    result = (
        df.groupby(column, dropna=False)
        ["actual_delivery_time_min"]
        .agg(["count", "mean", "median", "std"])
        .round(2)
        .sort_values("mean", ascending=False)
    )

    print(f"\nDELIVERY ANALYSIS BY {column.upper()}")
    print(result)

    result.to_csv(OUTPUT_DIR / f"analysis_{column}.csv")

    return result


# 1. Traffic analysis
traffic = analyze_group("traffic_level")

# 2. Weather analysis
weather = analyze_group("weather")

# 3. Vehicle analysis
vehicle = analyze_group("vehicle_type")

# 4. City zone analysis
zone = analyze_group("city_zone")

# 5. Festival analysis
festival = analyze_group("festival_period")

# 6. Rider workload analysis
workload = analyze_group("active_orders")

# 7. Peak-hour analysis
hourly = analyze_group("order_hour")


# 8. Distance analysis
df["distance_group"] = pd.cut(
    df["distance_km"],
    bins=[0, 2, 5, 10, 15, 20],
    labels=["0-2 km", "2-5 km", "5-10 km", "10-15 km", "15-20 km"]
)

distance = analyze_group("distance_group")


# 9. Visualizations
plots = [
    ("traffic_level", "Average Delivery Time by Traffic"),
    ("weather", "Average Delivery Time by Weather"),
    ("vehicle_type", "Average Delivery Time by Vehicle"),
    ("city_zone", "Average Delivery Time by City Zone"),
    ("festival_period", "Festival vs Non-Festival Delivery Time"),
    ("distance_group", "Average Delivery Time by Distance"),
    ("order_hour", "Average Delivery Time by Order Hour")
]

for column, title in plots:
    values = (
        df.groupby(column, observed=True)["actual_delivery_time_min"]
        .mean()
        .sort_index()
    )

    plt.figure(figsize=(9, 5))
    values.plot(kind="bar")

    plt.title(title)
    plt.xlabel(column)
    plt.ylabel("Average Delivery Time (minutes)")
    plt.xticks(rotation=30)
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / f"{column}_delivery_analysis.png",
        dpi=300
    )

    plt.close()

print("\nDelay analysis completed successfully!")
print("Results saved in:", OUTPUT_DIR)
