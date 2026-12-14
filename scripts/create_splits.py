
import pandas as pd
import json
from pathlib import Path

# =====================================
# CONFIGURATION
# =====================================

INPUT_PATH = Path("data/raw/food_delivery_orders.csv")
OUTPUT_DIR = Path("data/processed")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# =====================================
# LOAD AND SORT
# =====================================

df = pd.read_csv(INPUT_PATH)

df["order_timestamp"] = pd.to_datetime(
    df["order_timestamp"]
)

df = df.sort_values(
    ["order_timestamp", "order_id"]
).reset_index(drop=True)

# =====================================
# CHRONOLOGICAL SPLIT
# =====================================

n = len(df)

train_end = int(n * 0.70)
val_end = int(n * 0.85)

train_df = df.iloc[:train_end].copy()

val_df = df.iloc[train_end:val_end].copy()

test_df = df.iloc[val_end:].copy()

# =====================================
# SAVE SPLITS
# =====================================

train_df.to_csv(
    OUTPUT_DIR / "train.csv",
    index=False
)

val_df.to_csv(
    OUTPUT_DIR / "validation.csv",
    index=False
)

# Sealed test: never use for training or tuning
test_df.to_csv(
    OUTPUT_DIR / "sealed_test.csv",
    index=False
)

# =====================================
# SAVE SPLIT METADATA
# =====================================

metadata = {
    "random_seed": 42,
    "split_strategy": "chronological",
    "train_rows": len(train_df),
    "validation_rows": len(val_df),
    "sealed_test_rows": len(test_df),
    "train_start": str(train_df["order_timestamp"].min()),
    "train_end": str(train_df["order_timestamp"].max()),
    "validation_start": str(val_df["order_timestamp"].min()),
    "validation_end": str(val_df["order_timestamp"].max()),
    "test_start": str(test_df["order_timestamp"].min()),
    "test_end": str(test_df["order_timestamp"].max()),
    "test_usage": "Final evaluation only. Never use for tuning."
}

with open(
    OUTPUT_DIR / "split_metadata.json",
    "w"
) as f:
    json.dump(metadata, f, indent=4)

# =====================================
# VALIDATION
# =====================================

assert len(train_df) + len(val_df) + len(test_df) == n

assert (
    train_df["order_timestamp"].max()
    <= val_df["order_timestamp"].min()
)

assert (
    val_df["order_timestamp"].max()
    <= test_df["order_timestamp"].min()
)

print("CHRONOLOGICAL SPLIT COMPLETED")
print("--------------------------------")
print("Training records:", len(train_df))
print("Validation records:", len(val_df))
print("Sealed test records:", len(test_df))
print("\nSplit metadata saved successfully.")
print("\nDo not inspect or tune against sealed_test.csv.")
