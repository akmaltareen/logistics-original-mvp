import pandas as pd

# Load the original DataCo dataset
df = pd.read_csv(
    "data/raw/02_DataCo/DataCoSupplyChainDataset.csv",
    encoding="latin1",
    low_memory=False
)

print("\n===== DATASET SHAPE =====")
print(df.shape)

print("\n===== COLUMN NAMES =====")
print(df.columns.tolist())

print("\n===== MISSING VALUES =====")
missing = df.isnull().sum()
print(missing[missing > 0])

print("\n===== DUPLICATE ROWS =====")
print(df.duplicated().sum())

print("\n===== UNIQUE ORDERS =====")
print(df["Order Id"].nunique())

print("\n===== UNIQUE ORDER ITEMS =====")
print(df["Order Item Id"].nunique())

print("\n===== DELIVERY STATUS =====")
print(df["Delivery Status"].value_counts())

print("\n===== LATE DELIVERY RISK =====")
print(df["Late_delivery_risk"].value_counts())