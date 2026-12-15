
import pandas as pd
import numpy as np

old_path = "data/processed/validation_features_v2.csv"
new_path = "data/processed/sql_window_validation_features_v2.csv"

feature_columns = [
    "previous_20_delivery_avg",
    "previous_delivery_count",
    "previous_20_prep_avg",
    "previous_prep_count"
]

old_df = pd.read_csv(old_path)
new_df = pd.read_csv(new_path)

merged = old_df[["order_id"] + feature_columns].merge(
    new_df[["order_id"] + feature_columns],
    on="order_id",
    how="inner",
    suffixes=("_old", "_new"),
    validate="one_to_one"
)

print("Old validation rows:", len(old_df))
print("New validation rows:", len(new_df))
print("Matched rows:", len(merged))

if len(merged) != len(old_df) or len(merged) != len(new_df):
    raise ValueError("Validation order IDs do not match!")

all_match = True

print("\nFeature comparison:")

for feature in feature_columns:
    old_values = merged[f"{feature}_old"].fillna(0).astype(float)
    new_values = merged[f"{feature}_new"].fillna(0).astype(float)

    differences = np.abs(old_values - new_values)

    matching = int((differences < 1e-6).sum())
    different = int((differences >= 1e-6).sum())

    print(f"\n{feature}")
    print("Maximum absolute difference:", differences.max())
    print("Matching records:", matching)
    print("Different records:", different)

    if different > 0:
        all_match = False

if not all_match:
    raise AssertionError("Feature comparison failed!")

print("\nSUCCESS: All four validation features match!")
