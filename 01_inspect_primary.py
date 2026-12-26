import pandas as pd
from pathlib import Path

# Locate the original dataset
dataset_path = Path(
    "data/raw/01_Dynamic_Supply_Chain/"
    "dynamic_supply_chain_logistics_dataset.csv"
)

# Load the dataset
df = pd.read_csv(dataset_path)

print("\n===== DATASET SHAPE =====")
print(df.shape)

print("\n===== FIRST 5 RECORDS =====")
print(df.head())

print("\n===== COLUMN NAMES =====")
print(df.columns.tolist())

print("\n===== DATA TYPES =====")
print(df.dtypes)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== DUPLICATE ROWS =====")
print(df.duplicated().sum())

print("\n===== RISK DISTRIBUTION =====")
print(df["risk_classification"].value_counts())
