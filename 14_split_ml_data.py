import pandas as pd

# Load prepared machine learning data
df = pd.read_csv(
    "data/ml/dataco_model_data.csv",
    parse_dates=["order_datetime"]
)

# Sort observations chronologically
df = df.sort_values("order_datetime")

# Obtain unique orders and their dates
orders = df[
    ["order_id", "order_datetime"]
].drop_duplicates("order_id")

# Determine chronological boundaries
train_end = orders.iloc[
    int(len(orders) * 0.70)
]["order_datetime"]

validation_end = orders.iloc[
    int(len(orders) * 0.85)
]["order_datetime"]

# Split into three subsets
train = df[df["order_datetime"] < train_end]

validation = df[
    (df["order_datetime"] >= train_end) &
    (df["order_datetime"] < validation_end)
]

test = df[df["order_datetime"] >= validation_end]

# Verify no order appears in multiple subsets
train_ids = set(train["order_id"])
validation_ids = set(validation["order_id"])
test_ids = set(test["order_id"])

assert train_ids.isdisjoint(validation_ids)
assert train_ids.isdisjoint(test_ids)
assert validation_ids.isdisjoint(test_ids)

assert len(train) + len(validation) + len(test) == len(df)

# Inspect and save each subset
for name, subset in [
    ("train", train),
    ("validation", validation),
    ("test", test)
]:

    print(f"\n===== {name.upper()} SET =====")
    print("Records:", len(subset))
    print("Unique orders:", subset["order_id"].nunique())
    print("Start date:", subset["order_datetime"].min())
    print("End date:", subset["order_datetime"].max())

    print("Class distribution:")
    print(subset["late_delivery_risk"].value_counts())

    subset.to_csv(f"data/ml/{name}.csv", index=False)

print("\nOrder overlap: None")
print("All datasets saved successfully.")