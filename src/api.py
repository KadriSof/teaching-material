from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List
import uvicorn
import logging
from app.model import model

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialiser l'application FastAPI
app = FastAPI(
    title="Iris Classification API",
    description="API pour classifier les fleurs d'Iris avec un modèle ML",
    version="1.0.0"
)


# Modèles Pydantic pour la validation
class IrisFeatures(BaseModel):
    """Modèle pour les features d'Iris"""
    sepal_length: float = Field(..., ge=4.0, le=8.0, description="Longueur du sépale en cm")
    sepal_width: float = Field(..., ge=2.0, le=4.5, description="Largeur du sépale en cm")
    petal_length: float = Field(..., ge=1.0, le=7.0, description="Longueur du pétale en cm")
    petal_width: float = Field(..., ge=0.1, le=2.5, description="Largeur du pétale en cm")

    def to_list(self) -> List[float]:
        """Convertit l'objet en liste de features"""
        return [self.sepal_length, self.sepal_width,
                self.petal_length, self.petal_width]


class PredictionResponse(BaseModel):
    """Modèle pour la réponse de prédiction"""
    prediction: int
    class_name: str
    confidence: float
    probabilities: dict


# Routes de l'API
@app.get("/")
async def root():
    """Endpoint racine avec informations de l'API"""
    return {
        "message": "Bienvenue sur l'API de classification Iris!",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
async def health_check():
    """Vérification de l'état de l'API"""
    return {"status": "healthy", "service": "iris-ml-api"}


@app.get("/model/info")
async def get_model_info():
    """Retourne les informations du modèle"""
    return model.get_model_info()


@app.post("/predict", response_model=PredictionResponse)
async def predict(features: IrisFeatures):
    """
    Prédit la classe d'une fleur d'Iris

    - **sepal_length**: Longueur du sépale (4.0-8.0 cm)
    - **sepal_width**: Largeur du sépale (2.0-4.5 cm)
    - **petal_length**: Longueur du pétale (1.0-7.0 cm)
    - **petal_width**: Largeur du pétale (0.1-2.5 cm)
    """
    logger.info(f"Prédiction demandée: {features.dict()}")

    try:
        # Convertir et prédire
        features_list = features.to_list()
        result = model.predict(features_list)

        logger.info(f"Prédiction réussie: {result}")
        return result

    except Exception as e:
        logger.error(f"Erreur de prédiction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )