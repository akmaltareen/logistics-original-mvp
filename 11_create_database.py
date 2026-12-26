import sqlite3
import pandas as pd
from pathlib import Path

# Database location
db_path = Path("data/fyp_logistics.sqlite")

# Prevent accidental overwriting
if db_path.exists():
    raise FileExistsError("Database already exists.")

# Define processed files and their database tables
datasets = {
    "primary_logistics": "primary_logistics.csv",
    "dataco_order_items": "dataco_processed.csv",
    "truck_mobility": "dt_cargo_merged.csv",
    "cold_chain_readings": "cold_chain_combined.csv",
    "dpf_observations": "dpf_combined.csv"
}

# Define valid record identifiers
keys = {
    "primary_logistics": ["source_row_number"],
    "dataco_order_items": ["order_item_id"],
    "truck_mobility": ["track_id"],
    "cold_chain_readings": ["refrigerator_id", "Time"],
    "dpf_observations": ["source_file", "source_row_number"]
}

conn = sqlite3.connect(db_path)

total_records = 0

try:

    for table_name, filename in datasets.items():

        file_path = Path("data/processed") / filename

        # Preserve refrigerator identifiers such as "001"
        if table_name == "cold_chain_readings":
            df = pd.read_csv(
                file_path,
                dtype={"refrigerator_id": "string"}
            )
        else:
            df = pd.read_csv(file_path, low_memory=False)

        # Validate record identifiers before storing
        assert not df[keys[table_name]].isnull().any().any()
        assert not df.duplicated(keys[table_name]).any()

        # Store dataset as a SQL table
        df.to_sql(
            table_name,
            conn,
            if_exists="fail",
            index=False
        )

        # Enforce identifier uniqueness
        key_columns = ", ".join(
            f'"{col}"' for col in keys[table_name]
        )

        conn.execute(
            f'CREATE UNIQUE INDEX idx_{table_name}_key '
            f'ON {table_name} ({key_columns})'
        )

        # Verify stored row count
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table_name}"
        ).fetchone()[0]

        assert count == len(df)

        total_records += count

        print(table_name, ":", count, "records stored")

    # Create filtered analytical views
    conn.execute("""
        CREATE VIEW dataco_delay_analysis AS
        SELECT * FROM dataco_order_items
        WHERE valid_for_delay_analysis = 1
    """)

    conn.execute("""
        CREATE VIEW truck_speed_analysis AS
        SELECT * FROM truck_mobility
        WHERE valid_for_speed_analysis = 1
    """)

    conn.commit()

    # Check database integrity
    integrity = conn.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    print("\n===== FINAL RESULTS =====")
    print("Total records:", total_records)
    print("Database integrity:", integrity)

    assert integrity == "ok"

    print("Database created successfully.")

finally:
    conn.close()