import pandas as pd

df = pd.read_csv(
    "data/raw/01_Dynamic_Supply_Chain/"
    "dynamic_supply_chain_logistics_dataset.csv"
)

# Convert timestamp into datetime format
df["timestamp"] = pd.to_datetime(
    df["timestamp"], errors="coerce"
)

print("\n===== TIMESTAMP VALIDATION =====")
print("Invalid timestamps:", df["timestamp"].isna().sum())
print("Duplicate timestamps:", df["timestamp"].duplicated().sum())
print("Earliest date:", df["timestamp"].min())
print("Latest date:", df["timestamp"].max())

# Validate GPS coordinates
print("\n===== GPS VALIDATION =====")

invalid_latitude = ~df["vehicle_gps_latitude"].between(-90, 90)
invalid_longitude = ~df["vehicle_gps_longitude"].between(-180, 180)

print("Invalid latitudes:", invalid_latitude.sum())
print("Invalid longitudes:", invalid_longitude.sum())

# Investigate the relationship between risk and score
print("\n===== RISK SCORE ANALYSIS =====")

print(
    df.groupby("risk_classification")[
        "disruption_likelihood_score"
    ].agg(["min", "max", "count"])
)