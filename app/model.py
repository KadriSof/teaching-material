import joblib
import json
import numpy as np
from typing import List, Dict, Any


class IrisModel:
    """Classe pour charger et utiliser le modèle Iris"""

    def __init__(self, model_path: str = 'models/iris_model.joblib'):
        """Initialise le modèle et ses métadonnées"""
        self.model = joblib.load(model_path)

        # Charger les métadonnées
        with open('models/model_metadata.json', 'r') as f:
            self.metadata = json.load(f)

        self.feature_names = self.metadata['feature_names']
        self.target_names = self.metadata['target_names']

    def predict(self, features: List[float]) -> Dict[str, Any]:
        """Prédit la classe des fleurs d'Iris"""
        # Convertir en numpy array
        features_array = np.array(features).reshape(1, -1)

        # Faire la prédiction
        prediction = self.model.predict(features_array)[0]
        probabilities = self.model.predict_proba(features_array)[0]

        return {
            'prediction': int(prediction),
            'class_name': self.target_names[prediction],
            'probabilities': {
                self.target_names[i]: float(prob)
                for i, prob in enumerate(probabilities)
            },
            'confidence': float(max(probabilities))
        }

    def get_model_info(self) -> Dict[str, Any]:
        """Retourne les informations du modèle"""
        return self.metadata


# Instance globale du modèle
model = IrisModel()