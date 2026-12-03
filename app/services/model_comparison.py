from pathlib import Path
import time

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)

from app.services.priority_prediction import extract_severity_features
from app.services.deep_learning_model import IncidentPriorityNetwork


BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATASET_PATH = BASE_DIR / "data" / "incident_priority_dataset.csv"

RANDOM_STATE = 42
EPOCHS = 100
DEVICE = torch.device("cpu")


def load_data():
    data = pd.read_csv(DATASET_PATH)

    required_columns = {"title", "description", "priority"}

    if not required_columns.issubset(data.columns):
        raise ValueError(
            "Dataset must contain title, description and priority columns."
        )

    data = data.dropna(subset=["priority"]).copy()

    texts = (
        data["title"].fillna("").astype(str)
        + " "
        + data["description"].fillna("").astype(str)
    )

    labels = data["priority"].astype(str).str.strip()

    if len(data) < 10 or labels.nunique() < 2:
        raise ValueError("Insufficient data for model comparison.")

    if labels.value_counts().min() < 2:
        raise ValueError(
            "Each priority class needs at least 2 examples."
        )

    return texts, labels


def evaluate_predictions(model_name, y_test, predictions, labels):
    results = {
        "Model": model_name,
        "Accuracy": accuracy_score(y_test, predictions),
        "Precision": precision_score(
            y_test, predictions, average="weighted", zero_division=0
        ),
        "Recall": recall_score(
            y_test, predictions, average="weighted", zero_division=0
        ),
        "F1 Score": f1_score(
            y_test, predictions, average="weighted", zero_division=0
        ),
    }

    print(f"\n--- {model_name} Classification Report ---")
    print(
        classification_report(
            y_test,
            predictions,
            labels=labels,
            target_names=[str(label) for label in labels],
            zero_division=0,
        )
    )

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, predictions, labels=labels))

    return results


def compare_models():
    texts, labels = load_data()

    # One shared split for both models
    X_train_text, X_test_text, y_train, y_test = train_test_split(
        texts,
        labels,
        test_size=0.25,
        random_state=RANDOM_STATE,
        stratify=labels,
    )

    print("\nDataset Information")
    print("-------------------")
    print("Total samples:", len(texts))
    print("Training samples:", len(X_train_text))
    print("Testing samples:", len(X_test_text))
    print("Priority classes:", sorted(labels.unique()))




    results = []

    # ----------------------------------
    # 1. Traditional Machine Learning
    # ----------------------------------

    print("\nTraining Traditional ML Model...")

    ml_model = Pipeline([
        (
            "features",
            FeatureUnion([
                ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
                (
                    "severity",
                    __import__(
                        "sklearn.preprocessing", fromlist=["FunctionTransformer"]
                    ).FunctionTransformer(
                        extract_severity_features, validate=False
                    ),
                ),
            ]),
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
            ),
        ),
    ])

    start_time = time.perf_counter()
    ml_model.fit(X_train_text, y_train)
    ml_training_time = time.perf_counter() - start_time

    ml_predictions = ml_model.predict(X_test_text)

    ml_results = evaluate_predictions(
        "Traditional ML - Logistic Regression",
        y_test,
        ml_predictions,
        sorted(labels.unique()),
    )

    ml_results["Training Time (seconds)"] = ml_training_time
    results.append(ml_results)

    # ----------------------------------
    # 2. PyTorch Neural Network
    # ----------------------------------

    print("\nTraining PyTorch Neural Network...")

    torch.manual_seed(RANDOM_STATE)
    np.random.seed(RANDOM_STATE)

    encoder = LabelEncoder()
    y_train_encoded = encoder.fit_transform(y_train)
    y_test_encoded = encoder.transform(y_test)

    vectorizer = TfidfVectorizer(
        max_features=2000,
        ngram_range=(1, 2),
    )

    X_train = vectorizer.fit_transform(X_train_text).toarray()
    X_test = vectorizer.transform(X_test_text).toarray()

    X_train_tensor = torch.tensor(X_train, dtype=torch.float32).to(DEVICE)
    X_test_tensor = torch.tensor(X_test, dtype=torch.float32).to(DEVICE)
    y_train_tensor = torch.tensor(
        y_train_encoded, dtype=torch.long
    ).to(DEVICE)

    torch_model = IncidentPriorityNetwork(
        input_size=X_train.shape[1],
        output_size=len(encoder.classes_),
    ).to(DEVICE)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(torch_model.parameters(), lr=0.001)

    start_time = time.perf_counter()

    torch_model.train()

    for epoch in range(EPOCHS):
        optimizer.zero_grad()

        outputs = torch_model(X_train_tensor)
        loss = criterion(outputs, y_train_tensor)

        loss.backward()
        optimizer.step()

    torch_training_time = time.perf_counter() - start_time

    torch_model.eval()

    with torch.no_grad():
        outputs = torch_model(X_test_tensor)
        torch_predictions_encoded = torch.argmax(
            outputs, dim=1
        ).cpu().numpy()

    torch_predictions = encoder.inverse_transform(
        torch_predictions_encoded
    )

    torch_results = evaluate_predictions(
        "PyTorch Neural Network",
        y_test,
        torch_predictions,
        sorted(labels.unique()),
    )

    torch_results["Training Time (seconds)"] = torch_training_time
    results.append(torch_results)

    # ----------------------------------
    # 3. Final Comparison
    # ----------------------------------

    comparison = pd.DataFrame(results)

    metric_columns = [
        "Accuracy",
        "Precision",
        "Recall",
        "F1 Score",
    ]

    comparison[metric_columns] = comparison[metric_columns].round(4)
    comparison["Training Time (seconds)"] = (
        comparison["Training Time (seconds)"].round(4)
    )

    print("\n===================================")
    print("       MODEL COMPARISON")
    print("===================================")
    print(comparison.to_string(index=False))

    print("\nNote: Both models used the same train/test split.")
    print("This is a preliminary comparison on a small dataset.")

    return {
        "dataset": {
            "total_samples": len(texts),
            "training_samples": len(X_train_text),
            "testing_samples": len(X_test_text),
            "priority_classes": sorted(labels.unique()),
        },
        "comparison": comparison.to_dict(orient="records"),
        "note": "Both models used the same train/test split. This is a preliminary comparison on a small dataset.",
    }


if __name__ == "__main__":
    compare_models()
