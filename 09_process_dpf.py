import pandas as pd
from zipfile import ZipFile
from pathlib import Path
from io import BytesIO

zip_path = (
    "data/raw/05_DPF/"
    "A Reproducible Pipeline for Leveraging Operational.zip"
)

datasets = []
expected_columns = None

with ZipFile(zip_path, "r") as archive:

    files = sorted([
        name for name in archive.namelist()
        if name.endswith(".xlsx")
    ])

    print("Number of Excel files:", len(files))

    for filename in files:

        df = pd.read_excel(
            BytesIO(archive.read(filename)),
            engine="openpyxl"
        )

        print("\nFile:", Path(filename).name)
        print("Shape:", df.shape)
        print("Missing values:", df.isnull().sum().sum())
        print("Duplicate rows:", df.duplicated().sum())

        # Verify both batches have the same columns
        if expected_columns is None:
            expected_columns = df.columns.tolist()

        assert df.columns.tolist() == expected_columns

        # Preserve original source information
        df["source_batch"] = Path(filename).stem
        df["source_file"] = filename
        df["source_row_number"] = range(1, len(df) + 1)

        datasets.append(df)

# Combine the two batches
combined = pd.concat(datasets, ignore_index=True)

combined = combined.rename(
    columns={"Unnamed: 0": "original_row_index"}
)

print("\n===== COMBINED DPF DATASET =====")
print("Shape:", combined.shape)

print("\n===== BATCH DISTRIBUTION =====")
print(combined["source_batch"].value_counts())

print("\n===== MISSING VALUES =====")
missing = combined.isnull().sum()
print(missing[missing > 0])

# Save the combined dataset
Path("data/processed").mkdir(
    parents=True, exist_ok=True
)

combined.to_csv(
    "data/processed/dpf_combined.csv",
    index=False
)

print("\nDPF dataset saved successfully.")