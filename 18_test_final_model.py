import json
import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

# Load selected trained model
model = joblib.load(
    "models/dataco_decision_tree.joblib"
)

# Load selected prediction threshold
with open(
    "models/dataco_decision_tree_threshold.json"
) as file:
    config = json.load(file)

threshold = config["threshold"]

# Load independent test dataset
test = pd.read_csv("data/ml/test.csv")

# Use the same features used during training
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

X_test = test[features]
y_test = test["late_delivery_risk"]

# Generate probabilities and predictions
probabilities = model.predict_proba(X_test)[:, 1]

predictions = (
    probabilities >= threshold
).astype(int)

# Calculate final test metrics
results = {
    "model": "Decision Tree",
    "threshold": threshold,
    "test_records": len(test),
    "accuracy": accuracy_score(y_test, predictions),
    "balanced_accuracy": balanced_accuracy_score(
        y_test, predictions
    ),
    "precision": precision_score(
        y_test, predictions, zero_division=0
    ),
    "recall": recall_score(y_test, predictions),
    "f1": f1_score(y_test, predictions),
    "roc_auc": roc_auc_score(y_test, probabilities)
}

print("\n===== FINAL TEST RESULTS =====")

for metric, value in results.items():
    if isinstance(value, float):
        print(f"{metric}: {value:.4f}")
    else:
        print(f"{metric}: {value}")

print("\n===== CONFUSION MATRIX =====")
print(confusion_matrix(y_test, predictions))

print("\n===== CLASSIFICATION REPORT =====")
print(classification_report(y_test, predictions))

# Calculate majority-class baseline accuracy
print("\n===== BASELINE COMPARISON =====")
print("Always-late accuracy:", round(y_test.mean(), 4))

# Save final evaluation metrics
pd.DataFrame([results]).to_csv(
    "reports/final_model_test_results.csv",
    index=False
)

# Preserve identifiers for record-level investigation
output = test[
    ["order_id", "order_item_id", "order_datetime"]
].copy()

output["actual_late_delivery"] = y_test
output["predicted_late_delivery"] = predictions
output["predicted_delay_probability"] = probabilities

output["prediction_correct"] = (
    y_test == predictions
)

# Save individual test predictions
output.to_csv(
    "data/ml/dataco_test_predictions.csv",
    index=False
)

print("\nFinal model evaluation completed successfully.")
print("Test predictions and evaluation results saved.")