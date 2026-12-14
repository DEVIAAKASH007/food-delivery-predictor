
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

# ==========================================
# CONFIGURATION
# ==========================================

DATA_PATH = "data/processed/train.csv"

OUTPUT_DIR = Path("data/processed/eda")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

# ==========================================
# 1. LOAD DATA
# ==========================================

df = pd.read_csv(DATA_PATH)

df["order_timestamp"] = pd.to_datetime(
    df["order_timestamp"]
)

print("\nDATASET INFORMATION")
print("=" * 50)

print("Shape:", df.shape)
print("\nData types:")
print(df.dtypes)

# ==========================================
# 2. MISSING VALUES
# ==========================================

print("\nMISSING VALUE ANALYSIS")
print("=" * 50)

missing = pd.DataFrame({
    "missing_count": df.isnull().sum(),
    "missing_percentage": df.isnull().mean() * 100
})

print(missing[missing["missing_count"] > 0])

# ==========================================
# 3. DUPLICATES
# ==========================================

print("\nDUPLICATE ANALYSIS")
print("=" * 50)

print("Duplicate rows:", df.duplicated().sum())
print("Duplicate order IDs:", df["order_id"].duplicated().sum())

# ==========================================
# 4. TARGET DISTRIBUTION
# ==========================================

print("\nTARGET STATISTICS")
print("=" * 50)

target = "actual_delivery_time_min"

print(df[target].describe())

plt.figure(figsize=(10, 5))

sns.histplot(
    df[target],
    bins=50,
    kde=True
)

plt.title("Delivery Time Distribution")
plt.xlabel("Delivery Time (minutes)")
plt.ylabel("Number of Orders")

plt.savefig(
    OUTPUT_DIR / "target_distribution.png",
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 5. DISTANCE VS DELIVERY TIME
# ==========================================

plt.figure(figsize=(9, 5))

sns.scatterplot(
    data=df.sample(10000, random_state=42),
    x="distance_km",
    y=target,
    alpha=0.3
)

plt.title("Distance vs Delivery Time")

plt.savefig(
    OUTPUT_DIR / "distance_vs_delivery.png",
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 6. TRAFFIC VS DELIVERY TIME
# ==========================================

plt.figure(figsize=(9, 5))

sns.boxplot(
    data=df,
    x="traffic_level",
    y=target,
    order=["Low", "Medium", "High"]
)

plt.title("Traffic Level vs Delivery Time")

plt.savefig(
    OUTPUT_DIR / "traffic_vs_delivery.png",
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 7. WEATHER VS DELIVERY TIME
# ==========================================

plt.figure(figsize=(9, 5))

sns.boxplot(
    data=df,
    x="weather",
    y=target,
    order=["Clear", "Cloudy", "Rainy", "Stormy"]
)

plt.title("Weather vs Delivery Time")

plt.savefig(
    OUTPUT_DIR / "weather_vs_delivery.png",
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 8. PEAK HOURS ANALYSIS
# ==========================================

df["order_hour"] = df["order_timestamp"].dt.hour

hourly_delivery = (
    df.groupby("order_hour")[target]
    .mean()
)

plt.figure(figsize=(11, 5))

sns.lineplot(
    x=hourly_delivery.index,
    y=hourly_delivery.values,
    marker="o"
)

plt.title("Average Delivery Time by Order Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Average Delivery Time (minutes)")

plt.xticks(range(24))

plt.savefig(
    OUTPUT_DIR / "hourly_delivery.png",
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 9. FESTIVAL VS NORMAL DAYS
# ==========================================

festival_analysis = (
    df.groupby("festival_period")[target]
    .agg(["mean", "median", "count"])
)

print("\nFESTIVAL ANALYSIS")
print("=" * 50)

print(festival_analysis)

plt.figure(figsize=(8, 5))

sns.boxplot(
    data=df,
    x="festival_period",
    y=target
)

plt.title("Festival vs Normal Delivery Time")
plt.xticks([0, 1], ["Normal", "Festival"])

plt.savefig(
    OUTPUT_DIR / "festival_analysis.png",
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 10. RIDER WORKLOAD ANALYSIS
# ==========================================

workload_analysis = (
    df.groupby("active_orders")[target]
    .mean()
)

plt.figure(figsize=(9, 5))

sns.lineplot(
    x=workload_analysis.index,
    y=workload_analysis.values,
    marker="o"
)

plt.title("Rider Workload vs Delivery Time")
plt.xlabel("Active Orders")
plt.ylabel("Average Delivery Time")

plt.savefig(
    OUTPUT_DIR / "rider_workload.png",
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 11. NUMERICAL CORRELATION
# ==========================================

numerical_columns = [
    "distance_km",
    "prep_time_min",
    "rider_rating",
    "active_orders",
    "festival_period",
    target
]

correlation = df[numerical_columns].corr()

print("\nCORRELATION MATRIX")
print("=" * 50)

print(correlation.round(3))

plt.figure(figsize=(10, 7))

sns.heatmap(
    correlation,
    annot=True,
    cmap="coolwarm",
    fmt=".2f"
)

plt.title("Feature Correlation Matrix")

plt.savefig(
    OUTPUT_DIR / "correlation_matrix.png",
    bbox_inches="tight"
)

plt.close()

# ==========================================
# 12. SAVE ANALYSIS
# ==========================================

correlation.to_csv(
    OUTPUT_DIR / "correlation_matrix.csv"
)

print("\nEDA COMPLETED SUCCESSFULLY")
print("Charts saved in:", OUTPUT_DIR)
