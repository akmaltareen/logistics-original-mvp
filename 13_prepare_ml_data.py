import sqlite3
import pandas as pd
from pathlib import Path

conn = sqlite3.connect("data/fyp_logistics.sqlite")

# Retrieve candidate predictors and target
query = """
SELECT
    order_id,
    order_item_id,
    order_date_dateorders AS order_datetime,
    days_for_shipment_scheduled,
    shipping_mode,
    market,
    order_region,
    order_country,
    category_name,
    customer_segment,
    order_item_quantity,
    order_item_product_price,
    order_item_discount_rate,
    late_delivery_risk
FROM dataco_delay_analysis
"""

df = pd.read_sql_query(query, conn)
conn.close()

# Convert order date
df["order_datetime"] = pd.to_datetime(
    df["order_datetime"],
    errors="coerce"
)

# Create features from known order time
df["order_month"] = df["order_datetime"].dt.month
df["order_day_of_week"] = df["order_datetime"].dt.dayofweek
df["order_hour"] = df["order_datetime"].dt.hour

print("\n===== ML DATASET SHAPE =====")
print(df.shape)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== TARGET DISTRIBUTION =====")
print(df["late_delivery_risk"].value_counts())

print("\n===== DATE RANGE =====")
print("Start:", df["order_datetime"].min())
print("End:", df["order_datetime"].max())

print("\n===== ORDER GROUP VALIDATION =====")

print("Unique orders:", df["order_id"].nunique())

print("Orders with multiple timestamps:",
      (df.groupby("order_id")["order_datetime"]
       .nunique() > 1).sum())

print("Orders with inconsistent labels:",
      (df.groupby("order_id")["late_delivery_risk"]
       .nunique() > 1).sum())

# Save machine learning preparation data
Path("data/ml").mkdir(parents=True, exist_ok=True)

df.to_csv("data/ml/dataco_model_data.csv", index=False)

print("\nML preparation data saved successfully.")