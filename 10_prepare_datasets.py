import pandas as pd
from pathlib import Path

output = Path("data/processed")
output.mkdir(parents=True, exist_ok=True)

# ==========================================
# 1. PREPARE PRIMARY LOGISTICS DATASET
# ==========================================

primary = pd.read_csv(
    "data/raw/01_Dynamic_Supply_Chain/"
    "dynamic_supply_chain_logistics_dataset.csv"
)

# Preserve original row identity
primary.insert(0, "source_row_number",
               range(1, len(primary) + 1))

primary["timestamp"] = pd.to_datetime(
    primary["timestamp"]
)

primary.to_csv(
    output / "primary_logistics.csv",
    index=False
)

print("Primary logistics shape:", primary.shape)

# ==========================================
# 2. PREPARE DATACO DATASET
# ==========================================

dataco = pd.read_csv(
    "data/raw/02_DataCo/DataCoSupplyChainDataset.csv",
    encoding="latin1",
    low_memory=False
)

dataco.insert(0, "source_row_number",
              range(1, len(dataco) + 1))

# Identify canceled deliveries
dataco["quality_canceled_delivery"] = (
    dataco["Delivery Status"] == "Shipping canceled"
)

# Identify disagreements in delivery labels
calculated_late = (
    dataco["Days for shipping (real)"] >
    dataco["Days for shipment (scheduled)"]
).astype(int)

dataco["quality_label_disagreement"] = (
    calculated_late != dataco["Late_delivery_risk"]
)

# Flag records suitable for delay analysis
dataco["valid_for_delay_analysis"] = ~dataco[
    [
        "quality_canceled_delivery",
        "quality_label_disagreement"
    ]
].any(axis=1)

# Remove unnecessary customer-identifying fields
columns_to_remove = [
    col for col in dataco.columns
    if col.startswith("Customer ")
    and col != "Customer Segment"
]

columns_to_remove += [
    "Order Customer Id",
    "Order Zipcode",
    "Product Description",
    "Product Image"
]

dataco = dataco.drop(columns=columns_to_remove)

# Convert dates
for col in [
    "order date (DateOrders)",
    "shipping date (DateOrders)"
]:
    dataco[col] = pd.to_datetime(
        dataco[col],
        format="%m/%d/%Y %H:%M"
    )

# Standardize column names
dataco.columns = (
    dataco.columns.str.lower()
    .str.replace(r"[^a-z0-9]+", "_", regex=True)
    .str.strip("_")
)

assert dataco.columns.is_unique

# Save processed data
dataco.to_csv(
    output / "dataco_processed.csv",
    index=False
)

print("DataCo shape:", dataco.shape)
print("Valid delivery analysis records:",
      dataco["valid_for_delay_analysis"].sum())

print("\nAll datasets prepared successfully.")