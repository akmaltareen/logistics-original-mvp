import sqlite3
import json
from typing import Literal
from fastapi.middleware.cors import CORSMiddleware

import joblib
import pandas as pd
from functools import lru_cache
from pathlib import Path
from contextlib import closing
from fastapi import FastAPI, HTTPException, Query

# Locate the existing SQLite database
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "fyp_logistics.sqlite"

# Create the FastAPI application
app = FastAPI(
    title="Logistics Risk Monitoring API",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"]
)


# Home endpoint
@app.get("/")
def home():
    return {
        "project": "AI-Assisted Supply Chain Logistics Risk Monitoring",
        "status": "running"
    }


# Database health endpoint
@app.get("/health")
def health():

    try:

        database_uri = DB_PATH.as_uri() + "?mode=ro"

        with closing(
            sqlite3.connect(database_uri, uri=True)
        ) as connection:

            connection.execute(
                "SELECT 1 FROM primary_logistics LIMIT 1"
            ).fetchone()

        return {
            "status": "ok",
            "database": "connected"
        }

    except sqlite3.Error:

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )# Dashboard summary endpoint
@app.get("/summary")
def get_summary():

    database_uri = DB_PATH.as_uri() + "?mode=ro"

    try:

        with closing(
            sqlite3.connect(database_uri, uri=True)
        ) as connection:

            connection.row_factory = sqlite3.Row

            # Retrieve record counts from each source
            tables = [
                "primary_logistics",
                "dataco_order_items",
                "truck_mobility",
                "cold_chain_readings",
                "dpf_observations"
            ]

            source_counts = {}

            for table in tables:

                count = connection.execute(
                    f"SELECT COUNT(*) FROM {table}"
                ).fetchone()[0]

                source_counts[table] = count

            # Historical logistics risk distribution
            risk_rows = connection.execute("""
                SELECT
                    risk_classification,
                    COUNT(*) AS records
                FROM primary_logistics
                GROUP BY risk_classification
            """).fetchall()

            risk_distribution = [
                dict(row) for row in risk_rows
            ]

            # Historical delivery risk distribution
            delivery_rows = connection.execute("""
                SELECT
                    late_delivery_risk,
                    COUNT(*) AS records
                FROM dataco_delay_analysis
                GROUP BY late_delivery_risk
            """).fetchall()

            delivery_distribution = [
                dict(row) for row in delivery_rows
            ]

            # Valid truck mobility measurements
            valid_truck_tracks = connection.execute("""
                SELECT COUNT(*)
                FROM truck_speed_analysis
            """).fetchone()[0]

        return {
            "total_records": sum(source_counts.values()),
            "total_sources": len(source_counts),
            "source_counts": source_counts,
            "risk_distribution": risk_distribution,
            "delivery_distribution": delivery_distribution,
            "valid_truck_tracks": valid_truck_tracks
        }

    except sqlite3.Error:

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve dashboard summary"
        )# Retrieve historical DataCo delivery records
@app.get("/records/dataco")
def get_dataco_records(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0)
):

    database_uri = DB_PATH.as_uri() + "?mode=ro"

    try:

        with closing(
            sqlite3.connect(database_uri, uri=True)
        ) as connection:

            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT
                    order_id,
                    order_item_id,
                    order_date_dateorders AS order_datetime,
                    shipping_mode,
                    order_country,
                    days_for_shipment_scheduled,
                    days_for_shipping_real,
                    delivery_status,
                    late_delivery_risk
                FROM dataco_delay_analysis
                ORDER BY order_item_id
                LIMIT ? OFFSET ?
            """, (limit, offset)).fetchall()

            records = [dict(row) for row in rows]

        return {
            "source": "DataCo Supply Chain",
            "limit": limit,
            "offset": offset,
            "returned_records": len(records),
            "records": records
        }

    except sqlite3.Error:

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve delivery records"
        )# Features used by the trained ML model
ML_FEATURES = [
    "days_for_shipment_scheduled",
    "order_item_quantity",
    "order_item_product_price",
    "order_item_discount_rate",
    "order_month",
    "order_day_of_week",
    "order_hour",
    "shipping_mode",
    "market",
    "order_region",
    "order_country",
    "category_name",
    "customer_segment"
]


# Load saved model and configuration
@lru_cache(maxsize=1)
def load_prediction_assets():

    model = joblib.load(
        BASE_DIR / "models" / "dataco_decision_tree.joblib"
    )

    with open(
        BASE_DIR / "models" /
        "dataco_decision_tree_threshold.json"
    ) as file:

        config = json.load(file)

    # Identify records belonging to the held-out test set
    test_ids = set(
        pd.read_csv(
            BASE_DIR / "data" / "ml" / "test.csv",
            usecols=["order_item_id"]
        )["order_item_id"]
    )

    return model, config["threshold"], test_ids


# Predict delay risk for an individual order item
@app.get("/predict/dataco/{order_item_id}")
def predict_dataco(order_item_id: int):

    database_uri = DB_PATH.as_uri() + "?mode=ro"

    try:

        with closing(
            sqlite3.connect(database_uri, uri=True)
        ) as connection:

            connection.row_factory = sqlite3.Row

            row = connection.execute("""
                SELECT
                    order_id,
                    order_item_id,
                    order_date_dateorders AS order_datetime,
                    days_for_shipment_scheduled,
                    order_item_quantity,
                    order_item_product_price,
                    order_item_discount_rate,
                    shipping_mode,
                    market,
                    order_region,
                    order_country,
                    category_name,
                    customer_segment
                FROM dataco_delay_analysis
                WHERE order_item_id = ?
            """, (order_item_id,)).fetchone()

    except sqlite3.Error:

        raise HTTPException(
            status_code=500,
            detail="Database retrieval failed"
        )

    # Return an error if the eligible record does not exist
    if row is None:

        raise HTTPException(
            status_code=404,
            detail="Eligible order item not found"
        )

    record = dict(row)

    # Recreate date-related features
    order_date = pd.Timestamp(record["order_datetime"])

    record["order_month"] = order_date.month
    record["order_day_of_week"] = order_date.weekday()
    record["order_hour"] = order_date.hour

    # Prepare model input
    model_input = pd.DataFrame(
        [record],
        columns=ML_FEATURES
    )

    # Load model and selected threshold
    model, threshold, test_ids = load_prediction_assets()

    # Generate delay probability
    probability = float(
        model.predict_proba(model_input)[0, 1]
    )

    # Apply selected threshold
    prediction = int(probability >= threshold)

    if prediction == 1:
        risk_label = "Predicted Late Delivery"
    else:
        risk_label = "Predicted Non-Late Delivery"

    # Return prediction result
    return {
        "source": "DataCo Supply Chain",
        "model": "Decision Tree",
        "order_id": record["order_id"],
        "order_item_id": order_item_id,
        "predicted_delay_probability": round(
            probability, 4
        ),
        "threshold": threshold,
        "predicted_late_delivery": prediction,
        "prediction_label": risk_label,
        "held_out_test_record": order_item_id in test_ids
    }# Evidence-based incident investigation
@app.get("/investigate/dataco/{order_item_id}")
def investigate_dataco(order_item_id: int):

    database_uri = DB_PATH.as_uri() + "?mode=ro"

    try:

        with closing(
            sqlite3.connect(database_uri, uri=True)
        ) as connection:

            connection.row_factory = sqlite3.Row

            row = connection.execute("""
                SELECT
                    order_id,
                    order_item_id,
                    order_date_dateorders AS order_datetime,
                    shipping_mode,
                    order_country,
                    category_name,
                    days_for_shipment_scheduled,
                    days_for_shipping_real,
                    delivery_status,
                    late_delivery_risk
                FROM dataco_delay_analysis
                WHERE order_item_id = ?
            """, (order_item_id,)).fetchone()

    except sqlite3.Error:

        raise HTTPException(
            status_code=500,
            detail="Incident evidence retrieval failed"
        )

    if row is None:

        raise HTTPException(
            status_code=404,
            detail="Eligible order item not found"
        )

    record = dict(row)

    # Retrieve model prediction
    prediction = predict_dataco(order_item_id)

    # Calculate observed shipping deviation
    scheduled = record["days_for_shipment_scheduled"]
    actual = record["days_for_shipping_real"]

    deviation = actual - scheduled

    actual_label = record["late_delivery_risk"]
    predicted_label = prediction["predicted_late_delivery"]

    # Generate evidence-based observation
    if deviation > 0:

        observation = (
            f"The recorded shipping duration exceeded "
            f"the scheduled duration by {deviation} day(s)."
        )

    elif deviation < 0:

        observation = (
            f"The recorded shipping duration was "
            f"{abs(deviation)} day(s) shorter than scheduled."
        )

    else:

        observation = (
            "The recorded shipping duration matched "
            "the scheduled duration."
        )

    # Compare prediction with historical outcome
    if actual_label == 1 and predicted_label == 0:

        assessment = "False Negative"

        conclusion = (
            "The historical record confirms a late delivery, "
            "but the model did not predict the delay."
        )

    elif actual_label == 0 and predicted_label == 1:

        assessment = "False Positive"

        conclusion = (
            "The model predicted a delay, but the historical "
            "record indicates a non-late delivery."
        )

    elif actual_label == 1 and predicted_label == 1:

        assessment = "True Positive"

        conclusion = (
            "The model correctly identified the historical "
            "late delivery."
        )

    else:

        assessment = "True Negative"

        conclusion = (
            "The model correctly identified a historical "
            "non-late delivery."
        )

    # Recommended further investigation
    if actual_label == 1:

        recommended_checks = [
            "Review carrier dispatch and arrival records.",
            "Compare planned and actual transport milestones.",
            "Check operational incident reports if available."
        ]

    else:

        recommended_checks = [
            "Continue routine delivery monitoring."
        ]

    # Return structured investigation report
    return {
        "source": "DataCo Supply Chain",
        "evidence_table": "dataco_delay_analysis",
        "investigation_type": "Historical delivery analysis",
        "observed_record": record,
        "shipping_deviation_days": deviation,
        "observation": observation,
        "model_prediction": prediction,
        "prediction_assessment": assessment,
        "conclusion": conclusion,
        "recommended_checks": recommended_checks,
        "limitations": [
            "The exact cause of a delay cannot be established "
            "from the available record alone.",

            "Model probabilities are estimates, not guarantees.",

            "Independent datasets are not assumed to describe "
            "the same shipment or vehicle."
        ]
    }# Approved independent data sources
SOURCE_CONFIG = {
    "primary": {
        "table": "primary_logistics",
        "name": "Dynamic Supply Chain Logistics",
        "description": "Historical logistics risk observations"
    },
    "truck": {
        "table": "truck_mobility",
        "name": "DT-CARGO",
        "description": "Historical truck mobility records"
    },
    "cold-chain": {
        "table": "cold_chain_readings",
        "name": "Cold Chain",
        "description": "Research refrigerator sensor measurements"
    },
    "dpf": {
        "table": "dpf_observations",
        "name": "DPF Operational Data",
        "description": "Independent operational research observations"
    }
}


# Retrieve records from approved data sources
@app.get("/records/source/{source}")
def get_source_records(
    source: Literal["primary", "truck", "cold-chain", "dpf"],
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0)
):

    config = SOURCE_CONFIG[source]

    table = config["table"]

    database_uri = DB_PATH.as_uri() + "?mode=ro"

    try:

        with closing(
            sqlite3.connect(database_uri, uri=True)
        ) as connection:

            connection.row_factory = sqlite3.Row

            # Count source records
            total_records = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            # Retrieve a limited page of records
            cursor = connection.execute(
                f"""
                SELECT *
                FROM {table}
                ORDER BY rowid
                LIMIT ? OFFSET ?
                """,
                (limit, offset)
            )

            rows = cursor.fetchall()

            columns = [
                column[0] for column in cursor.description
            ]

            records = [dict(row) for row in rows]

        return {
            "source": config["name"],
            "description": config["description"],
            "total_records": total_records,
            "returned_records": len(records),
            "limit": limit,
            "offset": offset,
            "columns": columns,
            "records": records
        }

    except sqlite3.Error:

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve source records"
        )# Retrieve saved ML evaluation results
@app.get("/model/performance")
def get_model_performance():

    try:

        reports_dir = BASE_DIR / "reports"

        # Load validation results
        logistic = pd.read_csv(
            reports_dir / "logistic_regression_validation.csv"
        ).to_dict(orient="records")[0]

        decision_tree = pd.read_csv(
            reports_dir / "decision_tree_validation.csv"
        ).to_dict(orient="records")[0]

        # Load independent test results
        test_metrics = pd.read_csv(
            reports_dir / "final_model_test_results.csv"
        ).to_dict(orient="records")[0]

        # Load previously saved independent predictions
        predictions = pd.read_csv(
            BASE_DIR / "data" / "ml" /
            "dataco_test_predictions.csv"
        )

        actual = predictions["actual_late_delivery"]

        predicted = predictions["predicted_late_delivery"]

        # Calculate confusion matrix values
        true_negative = int(
            ((actual == 0) & (predicted == 0)).sum()
        )

        false_positive = int(
            ((actual == 0) & (predicted == 1)).sum()
        )

        false_negative = int(
            ((actual == 1) & (predicted == 0)).sum()
        )

        true_positive = int(
            ((actual == 1) & (predicted == 1)).sum()
        )

        return {
            "selected_model": "Decision Tree",
            "evaluation_scope": "Independent historical test set",

            "validation_metrics": [
                {
                    **logistic,
                    "model": "Logistic Regression"
                },
                {
                    **decision_tree,
                    "model": "Decision Tree"
                }
            ],

            "test_metrics": test_metrics,

            "confusion_matrix": {
                "true_negative": true_negative,
                "false_positive": false_positive,
                "false_negative": false_negative,
                "true_positive": true_positive
            },

            "baseline_accuracy": float(actual.mean())
        }

    except (OSError, ValueError, KeyError, IndexError):

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve model performance"
        )