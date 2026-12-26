import sqlite3
import pandas as pd
from pathlib import Path

# Open the database in read-only mode
db_uri = Path("data/fyp_logistics.sqlite").resolve().as_uri()
conn = sqlite3.connect(db_uri + "?mode=ro", uri=True)

print("\n===== AVAILABLE TABLES AND VIEWS =====")

print(pd.read_sql_query("""
    SELECT name, type
    FROM sqlite_master
    WHERE type IN ('table', 'view')
""", conn))

print("\n===== LOGISTICS RISK SUMMARY =====")

print(pd.read_sql_query("""
    SELECT risk_classification, COUNT(*) AS records
    FROM primary_logistics
    GROUP BY risk_classification
    ORDER BY records DESC
""", conn))

print("\n===== DELIVERY DELAY SUMMARY =====")

print(pd.read_sql_query("""
    SELECT late_delivery_risk, COUNT(*) AS records
    FROM dataco_delay_analysis
    GROUP BY late_delivery_risk
""", conn))

print("\n===== TRUCK MOBILITY SUMMARY =====")

print(pd.read_sql_query("""
    SELECT COUNT(DISTINCT vehicle_id) AS total_trucks,
           COUNT(*) AS valid_tracks
    FROM truck_speed_analysis
""", conn))

print("\n===== COLD CHAIN SUMMARY =====")

print(pd.read_sql_query("""
    SELECT COUNT(DISTINCT refrigerator_id) AS refrigerators,
           COUNT(*) AS total_readings
    FROM cold_chain_readings
""", conn))

print("\n===== DPF BATCH SUMMARY =====")

print(pd.read_sql_query("""
    SELECT source_batch, COUNT(*) AS records
    FROM dpf_observations
    GROUP BY source_batch
""", conn))

conn.close()