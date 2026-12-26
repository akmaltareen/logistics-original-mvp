import json
import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

# Load the trained Decision Tree model
model = joblib.load(
    "models/dataco_decision_tree.joblib"
)

# Load validation data only
validation = pd.read_csv("data/ml/validation.csv")

features = [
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

X_val = validation[features]
y_val = validation["late_delivery_risk"]

# Calculate delay probabilities
probabilities = model.predict_proba(X_val)[:, 1]

results = []

# Evaluate different thresholds
for threshold in np.arange(0.05, 1.00, 0.05).round(2):

    predictions = (probabilities >= threshold).astype(int)

    results.append({
        "threshold": threshold,
        "accuracy": accuracy_score(y_val, predictions),
        "balanced_accuracy": balanced_accuracy_score(
            y_val, predictions
        ),
        "precision": precision_score(
            y_val, predictions, zero_division=0
        ),
        "recall": recall_score(y_val, predictions),
        "f1": f1_score(y_val, predictions)
    })

# Convert evaluation results into a table
results_df = pd.DataFrame(results)

print("\n===== THRESHOLD COMPARISON =====")
print(results_df.round(4).to_string(index=False))

# Select the best balanced accuracy
best = results_df.sort_values(
    ["balanced_accuracy", "recall"],
    ascending=False
).iloc[0]

best_threshold = float(best["threshold"])

print("\n===== SELECTED THRESHOLD =====")
print(best.round(4))

# Generate predictions using the selected threshold
final_predictions = (
    probabilities >= best_threshold
).astype(int)

print("\n===== CONFUSION MATRIX =====")
print(confusion_matrix(y_val, final_predictions))

# Save threshold evaluation results
results_df.to_csv(
    "reports/decision_tree_thresholds.csv",
    index=False
)

# Save selected threshold for backend use
with open(
    "models/dataco_decision_tree_threshold.json",
    "w"
) as file:

    json.dump({
        "model": "dataco_decision_tree.joblib",
        "threshold": best_threshold,
        "selection_metric": "balanced_accuracy"
    }, file, indent=4)

print("\nThreshold optimization completed successfully.")