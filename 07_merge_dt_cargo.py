import pandas as pd
from pathlib import Path

# Load original datasets
fleet = pd.read_csv("data/raw/03_DT-CARGO/fleet.csv")
tracks = pd.read_csv("data/raw/03_DT-CARGO/tracks.csv")

# Merge using the verified common identifier
merged = tracks.merge(
    fleet,
    on="vehicle_id",
    how="left",
    validate="many_to_one",
    indicator=True
)

# Ensure all movement records matched
assert (merged["_merge"] == "both").all()
assert len(merged) == len(tracks)

merged = merged.drop(columns=["_merge"])

print("\n===== MERGE RESULTS =====")
print("Merged shape:", merged.shape)

# Flag inconsistent speed measurements
merged["quality_speed_inconsistent"] = (
    merged["avg_speed"] > merged["max_speed"]
)

# Flag missing speed or distance measurements
merged["quality_missing_measurement"] = (
    merged[["avg_speed", "max_speed", "distance"]]
    .isnull()
    .any(axis=1)
)

# Flag negative measurements
merged["quality_negative_measurement"] = (
    merged[["avg_speed", "max_speed", "distance"]] < 0
).any(axis=1)

# Identify records that pass these speed data checks
merged["valid_for_speed_analysis"] = ~merged[
    [
        "quality_speed_inconsistent",
        "quality_missing_measurement",
        "quality_negative_measurement"
    ]
].any(axis=1)

print("\n===== QUALITY RESULTS =====")
print("Total records:", len(merged))
print("Valid for speed analysis:",
      merged["valid_for_speed_analysis"].sum())

# Create processed data folder
Path("data/processed").mkdir(
    parents=True,
    exist_ok=True
)

# Save the merged dataset
merged.to_csv(
    "data/processed/dt_cargo_merged.csv",
    index=False
)

print("\nMerged dataset saved successfully.")