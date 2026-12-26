from pathlib import Path

import pandas as pd
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

# Load training and validation datasets
train = pd.read_csv("data/ml/train.csv")
validation = pd.read_csv("data/ml/validation.csv")

# Numerical features
numeric_features = [
    "days_for_shipment_scheduled",
    "order_item_quantity",
    "order_item_product_price",
    "order_item_discount_rate",
    "order_month",
    "order_day_of_week",
    "order_hour"
]

# Categorical features
categorical_features = [
    "shipping_mode",
    "market",
    "order_region",
    "order_country",
    "category_name",
    "customer_segment"
]

features = numeric_features + categorical_features

target = "late_delivery_risk"

# Separate features and target
X_train = train[features]
y_train = train[target]

X_val = validation[features]
y_val = validation[target]

# Numerical preprocessing
numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

# Categorical preprocessing
categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

# Combine preprocessing
preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_features),
    ("categorical", categorical_pipeline, categorical_features)
])

# Create Decision Tree model
model = DecisionTreeClassifier(
    max_depth=6,
    min_samples_leaf=100,
    random_state=42
)

# Combine preprocessing and model
pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("model", model)
])

# Train model
print("Training Decision Tree...")

pipeline.fit(X_train, y_train)

# Generate validation predictions
predictions = pipeline.predict(X_val)
probabilities = pipeline.predict_proba(X_val)[:, 1]

# Calculate evaluation metrics
results = {
    "accuracy": accuracy_score(y_val, predictions),
    "precision": precision_score(y_val, predictions),
    "recall": recall_score(y_val, predictions),
    "f1": f1_score(y_val, predictions),
    "roc_auc": roc_auc_score(y_val, probabilities)
}

print("\n===== DECISION TREE =====")

for metric, value in results.items():
    print(f"{metric}: {value:.4f}")

print("\n===== CONFUSION MATRIX =====")
print(confusion_matrix(y_val, predictions))

print("\n===== CLASSIFICATION REPORT =====")
print(classification_report(y_val, predictions))

# Create output folders if needed
Path("models").mkdir(exist_ok=True)
Path("reports").mkdir(exist_ok=True)

# Save trained model
joblib.dump(
    pipeline,
    "models/dataco_decision_tree.joblib"
)

# Save evaluation results
pd.DataFrame([results]).to_csv(
    "reports/decision_tree_validation.csv",
    index=False
)

print("\nModel and validation results saved successfully.")