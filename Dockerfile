# Étape 1 : Utilise une image Python légère comme base pour la phase de construction
FROM python:3.10-slim AS builder

# Définit des variables d'environnement pour optimiser Python et pip
# PYTHONDONTWRITEBYTECODE=1 : Empêche Python d'écrire les fichiers .pyc (gain de place)
# PYTHONUNBUFFERED=1 : Désactive la mise en tampon de la sortie Python (utile pour les logs en temps réel)
# PIP_NO_CACHE_DIR=1 : Désactive le cache de pip (réduit la taille de l'image)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Définit le répertoire de travail dans le conteneur
WORKDIR /app

# Étape 2 : Installe les dépendances système nécessaires à la compilation de certains packages Python
# --no-install-recommends : Évite d'installer des paquets recommandés mais non essentiels
# rm -rf /var/lib/apt/lists/* : Nettoie le cache d'apt pour réduire la taille de l'image
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Étape 3 : Copie le fichier requirements.txt et installe les dépendances Python
# --user : Installe les packages dans l'espace utilisateur pour éviter les conflits
# --no-cache-dir : Désactive le cache de pip pour réduire la taille de l'image
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Étape 4 : Image finale pour l'exécution de l'application
# Utilise une nouvelle image Python légère pour réduire la taille et la surface d'attaque
FROM python:3.10-slim

# Définit le répertoire de travail dans le conteneur final
WORKDIR /app

# Copie les dépendances Python installées depuis la phase de construction (builder)
# Cela permet de ne garder que les fichiers nécessaires dans l'image finale
COPY --from=builder /root/.local /root/.local
# Ajoute le chemin des binaires Python au PATH pour que les commandes soient accessibles
ENV PATH=/root/.local/bin:$PATH

# Copie le code source de l'application dans le conteneur
COPY app/ ./app/
COPY src/ ./src/

# Crée un utilisateur non-root pour des raisons de sécurité
# et lui donne la propriété du répertoire /app
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
# Exécute les commandes suivantes en tant qu'utilisateur non-root
USER appuser

# Indique que le conteneur écoute sur le port 8000
# (ne publie pas le port, utilisez -p dans docker run pour cela)
EXPOSE 8000

# Définit des variables d'environnement pour l'application
ENV APP_NAME="iris-ml-api" \
    APP_ENV="production" \
    APP_HOST="0.0.0.0" \
    APP_PORT=8000

# Commande de démarrage du conteneur : lance l'application avec Uvicorn
# --host 0.0.0.0 : Écoute sur toutes les interfaces réseau
# --port 8000 : Sur le port 8000
# --proxy-headers : Accepte les en-têtes de proxy
CMD ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]