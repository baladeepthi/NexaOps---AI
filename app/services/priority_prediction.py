import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.pipeline import FeatureUnion

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_val_score
)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import FunctionTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)


BASE_DIR = Path(__file__).resolve().parent.parent.parent

DATASET_PATH = BASE_DIR / "data" / "incident_priority_dataset.csv"

MODEL_PATH = BASE_DIR / "data" / "incident_priority_model_balanced.pkl"


def load_dataset():

    data = pd.read_csv(DATASET_PATH)

    data["text"] = (
        data["title"].fillna("")
        + " "
        + data["description"].fillna("")
    )

    return data

def extract_severity_features(texts):
    patterns = [
        ["all employees", "all users", "entire organization", "across all business units"],
        ["production", "production server", "production database"],
        ["outage", "unavailable", "completely unavailable"],
        ["single user", "one user", "one employee"],
        ["intermittent", "occasionally", "some employees", "some users"],
        ["slow", "slowdown", "slower", "latency"],
        ["critical", "failure", "down"],
    ]

    features = []

    for text in texts:
        normalized = str(text).lower()

        row = [
            1.0 if any(keyword in normalized for keyword in group) else 0.0
            for group in patterns
        ]

        features.append(row)

    return np.asarray(features, dtype=float)


def create_pipeline(class_weight=None):

    return Pipeline([
    ("features", FeatureUnion([
        ("tfidf", TfidfVectorizer()),
        ("severity", FunctionTransformer(
            extract_severity_features,
            validate=False
        ))
    ])),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight=class_weight
    ))
])


def evaluate_model(name, pipeline, X_train, X_test, y_train, y_test):

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print(f"\n{'=' * 50}")
    print(f"{name} MODEL RESULTS")
    print(f"{'=' * 50}")

    print("\nAccuracy:", accuracy)

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            labels=["High", "Medium", "Low"],
            zero_division=0
        )
    )

    cm = confusion_matrix(
        y_test,
        predictions,
        labels=["High", "Medium", "Low"]
    )

    print("Confusion Matrix:")
    print(cm)

    return {
        "model": pipeline,
        "accuracy": accuracy,
        "predictions": predictions
    }


def train_priority_model():

    data = load_dataset()

    X = data["text"]
    y = data["priority"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    baseline_pipeline = create_pipeline()

    balanced_pipeline = create_pipeline(
        class_weight="balanced"
    )

    print("\nBASELINE CROSS-VALIDATION")

    baseline_scores = cross_val_score(
        baseline_pipeline,
        X_train,
        y_train,
        cv=cv,
        scoring="accuracy"
    )

    print("Scores:", baseline_scores)
    print("Mean accuracy:", baseline_scores.mean())

    print("\nBALANCED CROSS-VALIDATION")

    balanced_scores = cross_val_score(
        balanced_pipeline,
        X_train,
        y_train,
        cv=cv,
        scoring="accuracy"
    )

    print("Scores:", balanced_scores)
    print("Mean accuracy:", balanced_scores.mean())

    baseline_result = evaluate_model(
        "BASELINE",
        baseline_pipeline,
        X_train,
        X_test,
        y_train,
        y_test
    )

    baseline_result = evaluate_model(
        "BASELINE", baseline_pipeline, X_train, X_test, y_train, y_test
    )

    balanced_result = evaluate_model(
        "BALANCED", balanced_pipeline, X_train, X_test, y_train, y_test
    )

    print("\nMODEL COMPARISON")
    print("-" * 40)
    print("Baseline Accuracy:", baseline_result["accuracy"])
    print("Balanced Accuracy:", balanced_result["accuracy"])

    # Save both models separately
    joblib.dump(
        baseline_result["model"],
        BASE_DIR / "data" / "incident_priority_model_baseline.pkl"
    )

    joblib.dump(
        balanced_result["model"],
        BASE_DIR / "data" / "incident_priority_model_balanced.pkl"
    )

    print("\nBoth models saved successfully.")

    return baseline_result, balanced_result


def predict_incident_priority(
    title: str,
    description: str,
    return_probabilities: bool = False
):
    model = joblib.load(MODEL_PATH)

    incident_text = title + " " + description

    prediction = model.predict([incident_text])[0]

    if return_probabilities:
        probabilities = model.predict_proba([incident_text])[0]

        probability_result = {
            label: round(float(probability), 3)
            for label, probability in zip(
                model.classes_,
                probabilities
            )
        }

        return {
            "predicted_priority": prediction,
            "probabilities": probability_result
        }

    return prediction

if __name__ == "__main__":

    train_priority_model()
