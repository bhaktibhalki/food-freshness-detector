"""Train the freshness classifier from data/sensor_data.csv.
Prints dataset size and accuracy - use THESE numbers in your README and resume."""
import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit, train_test_split

from features import FEATURES, add_features

DATA_PATH = "data/sensor_data.csv"
MODEL_PATH = "model/freshness_model.joblib"

df = pd.read_csv(DATA_PATH)
print(f"Dataset size: {len(df)} rows, {df['session'].nunique()} sessions")
print(df["label"].value_counts(), "\n")

df = add_features(df)
X, y = df[FEATURES], df["label"]

# Split by session so near-identical neighbouring readings do not leak into the test set
if df["session"].nunique() >= 4:
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=42)
    train_idx, test_idx = next(splitter.split(X, y, groups=df["session"]))
    X_train, X_test, y_train, y_test = X.iloc[train_idx], X.iloc[test_idx], y.iloc[train_idx], y.iloc[test_idx]
    if y_test.nunique() < y.nunique() or y_train.nunique() < y.nunique():
        # Pick another split that keeps every label in both train and test
        for seed in range(43, 143):
            splitter = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=seed)
            train_idx, test_idx = next(splitter.split(X, y, groups=df["session"]))
            if y.iloc[test_idx].nunique() == y.nunique() and y.iloc[train_idx].nunique() == y.nunique():
                break
        else:
            raise SystemExit("Could not make a split with every label in train and test. Record more sessions of each label.")
        X_train, X_test, y_train, y_test = X.iloc[train_idx], X.iloc[test_idx], y.iloc[train_idx], y.iloc[test_idx]
else:
    print("Warning: fewer than 4 sessions, using a random split (results may look too optimistic).")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X_train, y_train)
pred = model.predict(X_test)

print(f"Train rows: {len(X_train)} | Test rows: {len(X_test)}")
print(f"Accuracy: {accuracy_score(y_test, pred):.3f}\n")
print(classification_report(y_test, pred))
print("Confusion matrix:\n", confusion_matrix(y_test, pred))

os.makedirs("model", exist_ok=True)
joblib.dump(model, MODEL_PATH)
print(f"\nModel saved to {MODEL_PATH}")
