import pandas as pd
import joblib
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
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

# Define numerical features
numeric_features = [
    "days_for_shipment_scheduled",
    "order_item_quantity",
    "order_item_product_price",
    "order_item_discount_rate",
    "order_month",
    "order_day_of_week",
    "order_hour"
]

# Define categorical features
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

# Separate inputs and target
X_train = train[features]
y_train = train[target]

X_val = validation[features]
y_val = validation[target]

# Numerical preprocessing
numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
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

# Create complete machine learning pipeline
model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", LogisticRegression(
        max_iter=1000,
        random_state=42
    ))
])

# Train the dummy baseline
dummy = DummyClassifier(strategy="most_frequent")
dummy.fit(
    X_train[["days_for_shipment_scheduled"]],
    y_train
)

dummy_predictions = dummy.predict(
    X_val[["days_for_shipment_scheduled"]]
)

print("\n===== DUMMY CLASSIFIER =====")
print("Accuracy:", accuracy_score(y_val, dummy_predictions))
print("F1 Score:", f1_score(y_val, dummy_predictions))

# Train Logistic Regression
print("\nTraining Logistic Regression...")
model.fit(X_train, y_train)

# Make validation predictions
predictions = model.predict(X_val)
probabilities = model.predict_proba(X_val)[:, 1]

print("\n===== LOGISTIC REGRESSION =====")

metrics = {
    "accuracy": accuracy_score(y_val, predictions),
    "precision": precision_score(
        y_val, predictions, zero_division=0
    ),
    "recall": recall_score(y_val, predictions),
    "f1": f1_score(y_val, predictions),
    "roc_auc": roc_auc_score(y_val, probabilities)
}

for name, value in metrics.items():
    print(f"{name}: {value:.4f}")

print("\n===== CONFUSION MATRIX =====")
print(confusion_matrix(y_val, predictions))

print("\n===== CLASSIFICATION REPORT =====")
print(classification_report(
    y_val, predictions, zero_division=0
))

# Save trained candidate model
Path("models").mkdir(exist_ok=True)

joblib.dump(
    model,
    "models/dataco_logistic_regression.joblib"
)

# Save validation metrics
Path("reports").mkdir(exist_ok=True)

pd.DataFrame([metrics]).to_csv(
    "reports/logistic_regression_validation.csv",
    index=False
)

print("\nModel and validation results saved successfully.")