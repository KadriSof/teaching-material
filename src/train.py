import pandas as pd
import numpy as np
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os


def train_model():
    """Entraîne un modèle Random Forest sur le dataset Iris"""

    # Charger les données
    print("📊 Chargement du dataset Iris...")
    iris = load_iris()
    X = iris.data
    y = iris.target

    # Séparer en train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Entraîner le modèle
    print("🤖 Entraînement du modèle Random Forest...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=5,
        random_state=42
    )

    model.fit(X_train, y_train)

    # Évaluer le modèle
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(f"✅ Modèle entraîné avec succès!")
    print(f"📈 Accuracy sur le test set: {accuracy:.4f}")
    print("\n📋 Rapport de classification:")
    print(classification_report(y_test, y_pred, target_names=iris.target_names))

    # Sauvegarder le modèle
    os.makedirs('models', exist_ok=True)
    model_path = 'models/iris_model.joblib'
    joblib.dump(model, model_path)
    print(f"\n💾 Modèle sauvegardé dans: {model_path}")

    # Sauvegarder les métadonnées
    metadata = {
        'feature_names': iris.feature_names,
        'target_names': iris.target_names.tolist(),
        'accuracy': float(accuracy),
        'n_samples': len(X),
        'n_features': X.shape[1]
    }

    import json
    with open('models/model_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)

    return model, metadata


if __name__ == "__main__":
    train_model()