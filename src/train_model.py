import os
import json
import joblib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# CREATE REQUIRED FOLDERS
os.makedirs("models", exist_ok=True)
os.makedirs("static", exist_ok=True)

print("\n===================================")
print("       NEWS AI MODEL TRAINING")
print("===================================\n")

# LOAD DATASET
data = pd.read_csv("dataset/cleaned_news.csv")

data = data.dropna(subset=["content", "label"])
data["content"] = data["content"].astype(str)

X = data["content"]
Y = data["label"]

print("Dataset loaded successfully!")
print("Total articles:", len(data))

# SPLIT DATASET
X_train, X_test, Y_train, Y_test = train_test_split(
    X,
    Y,
    test_size=0.2,
    random_state=42,
    stratify=Y
)

# TF-IDF VECTORIZATION
print("\nPreparing TF-IDF features...")

vectorizer = TfidfVectorizer(
    max_features=50000,
    ngram_range=(1, 2),
    stop_words="english"
)

X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

# TRAIN MODEL
print("\nTraining Logistic Regression model...")

model = LogisticRegression(max_iter=1000)

model.fit(X_train_tfidf, Y_train)

# PREDICTIONS
y_pred = model.predict(X_test_tfidf)

# MODEL EVALUATION
accuracy = accuracy_score(Y_test, y_pred)
precision = precision_score(Y_test, y_pred, average="weighted", zero_division=0)
recall = recall_score(Y_test, y_pred, average="weighted", zero_division=0)
f1 = f1_score(Y_test, y_pred, average="weighted", zero_division=0)

print("\n===================================")
print("       MODEL PERFORMANCE")
print("===================================")

print(f"Accuracy  : {accuracy * 100:.2f}%")
print(f"Precision : {precision * 100:.2f}%")
print(f"Recall    : {recall * 100:.2f}%")
print(f"F1 Score  : {f1 * 100:.2f}%")

print("\nClassification Report:")
print(classification_report(Y_test, y_pred, zero_division=0))

# CONFUSION MATRIX
cm = confusion_matrix(Y_test, y_pred)

print("\nConfusion Matrix:")
print(cm)

plt.figure(figsize=(8, 6))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues"
)

plt.title("NEWS AI - Confusion Matrix")
plt.xlabel("Predicted Label")
plt.ylabel("Actual Label")
plt.tight_layout()

plt.savefig("static/confusion_matrix.png", dpi=300)
plt.close()

print("\nConfusion matrix saved successfully!")

# SAVE MODEL AND VECTORIZER
joblib.dump(model, "models/fake_news_model.pkl")
joblib.dump(vectorizer, "models/tfidf_vectorizer.pkl")

# SAVE PERFORMANCE METRICS
metrics = {
    "accuracy": round(accuracy * 100, 2),
    "precision": round(precision * 100, 2),
    "recall": round(recall * 100, 2),
    "f1_score": round(f1 * 100, 2),
    "training_articles": int(len(X_train)),
    "testing_articles": int(len(X_test)),
    "total_articles": int(len(data))
}

with open("models/model_metrics.json", "w") as file:
    json.dump(metrics, file, indent=4)

print("\nModel performance saved successfully!")

# DATASET DISTRIBUTION
print("\nDataset Label Distribution:")
print(data["label"].value_counts())

print("\nPrediction Distribution:")
print(pd.Series(y_pred).value_counts())

# FINAL INFORMATION
print("\n===================================")
print("       TRAINING COMPLETED")
print("===================================")

print("Training articles:", len(X_train))
print("Testing articles:", len(X_test))
print("TF-IDF features:", X_train_tfidf.shape[1])

print("\nSaved Files:")
print("- models/fake_news_model.pkl")
print("- models/tfidf_vectorizer.pkl")
print("- models/model_metrics.json")
print("- static/confusion_matrix.png")

print("\nNEWS AI MODEL READY!")