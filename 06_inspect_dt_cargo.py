import pandas as pd

# Load both original files
fleet = pd.read_csv("data/raw/03_DT-CARGO/fleet.csv")
tracks = pd.read_csv("data/raw/03_DT-CARGO/tracks.csv")

print("\n===== FLEET DATASET =====")
print("Shape:", fleet.shape)
print("Columns:", fleet.columns.tolist())
print("Unique vehicles:", fleet["vehicle_id"].nunique())

print("\n===== TRACKS DATASET =====")
print("Shape:", tracks.shape)
print("Columns:", tracks.columns.tolist())

print("\n===== MISSING VALUES =====")
missing = tracks.isnull().sum()
print(missing[missing > 0])

print("\n===== IDENTIFIER VALIDATION =====")
print("Duplicate vehicle IDs:",
      fleet["vehicle_id"].duplicated().sum())

print("Duplicate track IDs:",
      tracks["track_id"].duplicated().sum())

# Check whether every movement record has a matching vehicle
unmatched = ~tracks["vehicle_id"].isin(fleet["vehicle_id"])

print("Unmatched vehicle records:", unmatched.sum())

print("\n===== SPEED VALIDATION =====")
invalid_speed = tracks["avg_speed"] > tracks["max_speed"]

print("Average speed exceeds maximum speed:",
      invalid_speed.sum())