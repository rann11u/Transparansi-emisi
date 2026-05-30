import pandas as pd
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

import joblib

# =====================================================
# PATH
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
    BASE_DIR /
    "data" /
    "processed" /
    "cleaned_emisi.csv"
)

MODEL_FILE = (
    BASE_DIR /
    "models" /
    "emisi_model.pkl"
)

# =====================================================
# LOAD DATA
# =====================================================

df = pd.read_csv(DATA_FILE)

print("=" * 50)
print("TRAINING RANDOM FOREST")
print("=" * 50)

print(f"Jumlah Data: {len(df)}")

# =====================================================
# FEATURE & TARGET
# =====================================================

features = [
    "jumlah_kendaraan",
    "jumlah_industri",
    "suhu",
    "kelembaban",
    "pm25",
    "co2"
]

X = df[features]

y = df["status_udara"]

# =====================================================
# SPLIT DATA
# =====================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print(f"Training : {len(X_train)}")
print(f"Testing  : {len(X_test)}")

# =====================================================
# MODEL
# =====================================================

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    random_state=42
)

model.fit(X_train, y_train)

# =====================================================
# PREDIKSI
# =====================================================

y_pred = model.predict(X_test)

# =====================================================
# EVALUASI
# =====================================================

accuracy = accuracy_score(
    y_test,
    y_pred
)

print("\nAccuracy:")
print(f"{accuracy:.4f}")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred
    )
)

print("\nConfusion Matrix:")
print(
    confusion_matrix(
        y_test,
        y_pred
    )
)

# =====================================================
# FEATURE IMPORTANCE
# =====================================================

importance = pd.DataFrame({
    "Feature": features,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nFeature Importance:")
print(importance)

# =====================================================
# SAVE MODEL
# =====================================================

joblib.dump(
    model,
    MODEL_FILE
)

print("\nModel berhasil disimpan:")
print(MODEL_FILE)