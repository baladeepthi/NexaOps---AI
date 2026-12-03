from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent

DATASET_PATH = BASE_DIR / "data" / "incident_priority_dataset.csv"
MODEL_PATH = BASE_DIR / "data" / "incident_priority_torch.pth"
VECTORIZER_PATH = BASE_DIR / "data" / "incident_priority_vectorizer.pkl"
ENCODER_PATH = BASE_DIR / "data" / "incident_priority_encoder.pkl"

DEVICE = torch.device("cpu")

RANDOM_STATE = 42
EPOCHS = 100
torch.manual_seed(RANDOM_STATE)
np.random.seed(RANDOM_STATE)


# Reproducibility
torch.manual_seed(RANDOM_STATE)
np.random.seed(RANDOM_STATE)


# Neural network architecture
class IncidentPriorityNetwork(nn.Module):

    def __init__(self, input_size, output_size):
        super().__init__()

        self.network = nn.Sequential(
            nn.Linear(input_size, 128),
            nn.ReLU(),
            nn.Dropout(0.2),

            nn.Linear(128, 64),
            nn.ReLU(),

            nn.Linear(64, output_size)
        )

    def forward(self, x):
        return self.network(x)


# Prepare incident text
def prepare_text(data):

    return (
        data["title"].fillna("").astype(str)
        + " "
        + data["description"].fillna("").astype(str)
    )


# Train and evaluate the model
def train_deep_learning_model():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    data = pd.read_csv(DATASET_PATH)

    required_columns = {"title", "description", "priority"}

    if not required_columns.issubset(data.columns):
        raise ValueError(
            "Dataset must contain title, description and priority columns."
        )

    data = data.dropna(subset=["priority"]).copy()

    texts = prepare_text(data)
    labels = data["priority"].astype(str).str.strip()

    if len(data) < 10:
        raise ValueError(
            "At least 10 labeled incidents are required for this evaluation."
        )

    if labels.nunique() < 2:
        raise ValueError("At least 2 priority classes are required.")

    if labels.value_counts().min() < 2:
        raise ValueError(
            "Each priority class needs at least 2 examples for stratified splitting."
        )

    # Encode priority labels
    encoder = LabelEncoder()
    y = encoder.fit_transform(labels)

    # Split data before fitting the text vectorizer
    X_train_text, X_test_text, y_train, y_test = train_test_split(
        texts,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=y



    )

    # Fit TF-IDF only on training data
    vectorizer = TfidfVectorizer(
        max_features=2000,
        ngram_range=(1, 2)
    )

    X_train = vectorizer.fit_transform(X_train_text).toarray()
    X_test = vectorizer.transform(X_test_text).toarray()

    # Convert data into PyTorch tensors
    X_train_tensor = torch.tensor(
        X_train, dtype=torch.float32
    ).to(DEVICE)

    X_test_tensor = torch.tensor(
        X_test, dtype=torch.float32
    ).to(DEVICE)

    y_train_tensor = torch.tensor(
        y_train, dtype=torch.long
    ).to(DEVICE)

    y_test_tensor = torch.tensor(
        y_test, dtype=torch.long
    ).to(DEVICE)

    # Initialize neural network
    model = IncidentPriorityNetwork(
        input_size=X_train.shape[1],
        output_size=len(encoder.classes_)
    ).to(DEVICE)

    criterion = nn.CrossEntropyLoss()

    optimizer = optim.Adam(
        model.parameters(),
        lr=0.001
    )

    # Training
    model.train()

    for epoch in range(EPOCHS):

        optimizer.zero_grad()

        outputs = model(X_train_tensor)

        loss = criterion(outputs, y_train_tensor)

        loss.backward()

        optimizer.step()

        if (epoch + 1) % 20 == 0:
            print(
                f"Epoch [{epoch + 1}/{EPOCHS}], "
                f"Loss: {loss.item():.4f}"
            )

    # Evaluate on unseen test data
    model.eval()

    with torch.no_grad():

        test_outputs = model(X_test_tensor)

        predictions = torch.argmax(
            test_outputs, dim=1
        ).cpu().numpy()

    accuracy = accuracy_score(y_test, predictions)

    print("\n--- Deep Learning Evaluation ---")

    print("Priority classes:", list(encoder.classes_))
    print("Training samples:", len(X_train))
    print("Testing samples:", len(X_test))

    print(f"\nTest Accuracy: {accuracy:.2%}")

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            labels=np.arange(len(encoder.classes_)),
            target_names=encoder.classes_,
            zero_division=0
        )
    )

    print("Confusion Matrix:")

    print(
        confusion_matrix(
            y_test,
            predictions,
            labels=np.arange(len(encoder.classes_))
        )
    )

    # Save model and preprocessing objects
    torch.save(
        {
            "model_state_dict": model.state_dict(),
            "input_size": X_train.shape[1],
            "output_size": len(encoder.classes_)
        },
        MODEL_PATH
    )

    joblib.dump(vectorizer, VECTORIZER_PATH)
    joblib.dump(encoder, ENCODER_PATH)

    print("\nTraining and evaluation completed.")
    print("Model saved:", MODEL_PATH)


# Predict incident priority
def predict_deep_learning_priority(title, description):

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Model not found. Train the model first."
        )

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    vectorizer = joblib.load(VECTORIZER_PATH)
    encoder = joblib.load(ENCODER_PATH)

    model = IncidentPriorityNetwork(
        input_size=checkpoint["input_size"],
        output_size=checkpoint["output_size"]
    ).to(DEVICE)

    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

    text = str(title) + " " + str(description)

    features = vectorizer.transform([text]).toarray()

    input_tensor = torch.tensor(
        features,
        dtype=torch.float32
    ).to(DEVICE)

    with torch.no_grad():

        logits = model(input_tensor)

        probabilities = torch.softmax(logits, dim=1)[0]

        predicted_index = torch.argmax(probabilities).item()

    return {
        "predicted_priority": str(
            encoder.inverse_transform([predicted_index])[0]
        ),
        "probabilities": {
            str(label): round(float(probability), 4)
            for label, probability in zip(
                encoder.classes_,
                probabilities.tolist()
            )
        }
    }


if __name__ == "__main__":
    train_deep_learning_model()