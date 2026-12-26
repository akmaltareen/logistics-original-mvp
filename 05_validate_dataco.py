import pandas as pd

df = pd.read_csv(
    "data/raw/02_DataCo/DataCoSupplyChainDataset.csv",
    encoding="latin1",
    low_memory=False
)

print("\n===== DATE VALIDATION =====")

order_date = pd.to_datetime(
    df["order date (DateOrders)"],
    format="%m/%d/%Y %H:%M",
    errors="coerce"
)

shipping_date = pd.to_datetime(
    df["shipping date (DateOrders)"],
    format="%m/%d/%Y %H:%M",
    errors="coerce"
)

print("Invalid order dates:", order_date.isna().sum())
print("Invalid shipping dates:", shipping_date.isna().sum())
print("Shipping before order:", (shipping_date < order_date).sum())

print("\n===== DELIVERY VALIDATION =====")

actual_days = df["Days for shipping (real)"]
scheduled_days = df["Days for shipment (scheduled)"]

print("Negative actual days:", (actual_days < 0).sum())
print("Negative scheduled days:", (scheduled_days < 0).sum())

# Compare original labels with actual delivery durations
calculated_late = (actual_days > scheduled_days).astype(int)

mismatch = calculated_late != df["Late_delivery_risk"]
canceled = df["Delivery Status"] == "Shipping canceled"

print("Label disagreements:", mismatch.sum())
print("Canceled delivery records:", canceled.sum())
print("Disagreements in non-canceled deliveries:",
      (mismatch & ~canceled).sum())

print("\n===== TARGET LEAKAGE CHECK =====")

status_late = (df["Delivery Status"] == "Late delivery").astype(int)

print("Label and status disagreements:",
      (status_late != df["Late_delivery_risk"]).sum())