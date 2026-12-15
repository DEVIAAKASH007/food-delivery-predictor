
import pandas as pd
import numpy as np

old_path = "data/processed/sql_features_v2.csv"
new_path = "data/processed/sql_window_features_v2.csv"

old_df = pd.read_csv(old_path)
new_df = pd.read_csv(new_path)

feature_columns = [
    "previous_20_delivery_avg",
    "previous_delivery_count",
    "previous_20_prep_avg",
    "previous_prep_count"
]

# Match records using order_id
merged = old_df[
    ["order_id"] + feature_columns
].merge(
    new_df[["order_id"] + feature_columns],
    on="order_id",
    how="inner",
    suffixes=("_old", "_new"),
    validate="one_to_one"
)

print("Old rows:", len(old_df))
print("New rows:", len(new_df))
print("Matched rows:", len(merged))

print("\nFeature comparison:")

for feature in feature_columns:
    old_values = merged[f"{feature}_old"].fillna(0)
    new_values = merged[f"{feature}_new"].fillna(0)

    differences = np.abs(
        old_values.astype(float) -
        new_values.astype(float)
    )

    print(f"\n{feature}")
    print("Maximum absolute difference:", differences.max())
    print("Matching records:", (differences < 1e-6).sum())
    print("Different records:", (differences >= 1e-6).sum())
