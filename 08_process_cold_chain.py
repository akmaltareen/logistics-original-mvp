import pandas as pd
from zipfile import ZipFile
from pathlib import Path

zip_path = "data/raw/04_Cold_Chain/dataverse_files.zip"

datasets = []
expected_columns = None

# Open the original ZIP without modifying it
with ZipFile(zip_path, "r") as archive:

    files = sorted([
        name for name in archive.namelist()
        if "/01_src/" in name and name.endswith(".txt")
    ])

    print("Number of measurement files:", len(files))

    for filename in files:

        with archive.open(filename) as file:
            df = pd.read_csv(file, sep="\t")

        # Verify consistent column structure
        if expected_columns is None:
            expected_columns = df.columns.tolist()

        assert df.columns.tolist() == expected_columns

        # Identify the refrigerator
        refrigerator_id, refrigerator_type = (
            Path(filename).stem.split("_", 1)
        )

        df["refrigerator_id"] = refrigerator_id
        df["refrigerator_type"] = refrigerator_type
        df["source_file"] = filename

        datasets.append(df)

# Combine records vertically
combined = pd.concat(datasets, ignore_index=True)

print("\n===== COLD CHAIN DATASET =====")
print("Shape:", combined.shape)

print("Unique refrigerators:",
      combined["refrigerator_id"].nunique())

print("\n===== DATA QUALITY =====")
print("Missing values:", combined.isnull().sum().sum())

print("Duplicate refrigerator-time records:",
      combined.duplicated(
          ["refrigerator_id", "Time"]
      ).sum())

# Validate relative humidity
humidity_columns = [
    col for col in combined.columns
    if col.startswith("RH_")
]

humidity = combined[humidity_columns]

invalid_humidity = (
    (humidity < 0) | (humidity > 100)
).sum().sum()

print("Invalid humidity measurements:", invalid_humidity)

# Save processed dataset
Path("data/processed").mkdir(
    parents=True, exist_ok=True
)

combined.to_csv(
    "data/processed/cold_chain_combined.csv",
    index=False
)

print("\nCold Chain dataset saved successfully.")