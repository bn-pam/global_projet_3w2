from load_dotenv import load_dotenv
import os
# Charger les variables d'environnement depuis le fichier .env

load_dotenv()

storage_account = os.getenv("STORAGE_ACCOUNT")  # Nom du compte de stockage Azure
container_name = os.getenv("CONTAINER_NAME")  # Nom du conteneur dans Azure Data Lake
directory = os.getenv("LOCAL_DATA_DIRECTORY")  # Répertoire pour stocker les fichiers récupérés localement
dist_dir = os.getenv("DIST_DATA_DIRECTORY")  # Répertoire pour stocker les fichiers dans le Data Lake