# config.py pour la configuration de l'application FastAPI

from pydantic_settings import BaseSettings
import urllib.parse # Pour encoder les caractères spéciaux (mot de passe, nom driver)
import os
from dotenv import load_dotenv # Pour charger les variables d'environnement depuis le fichier .env

load_dotenv()  # Charge les variables d'environnement depuis le fichier .env

class Settings(BaseSettings):
    DB_HOST: str # Nom ou adresse IP du serveur de base de données
    DB_NAME: str # Nom de la base de données
    DB_USER: str # Nom d'utilisateur pour la connexion à la base de données
    DB_PASSWORD: str # Mot de passe pour la connexion à la base de données
    DB_DRIVER: str  # Nom du driver ODBC pour MSSQL
    #DB_PORT : str  # Port par défaut pour MSSQL, peut être modifié si nécessaire

    # Construit l'URL de connexion SQLAlchemy pour Azure SQL (MSSQL) avec pyodbc
    # Utilise une property pour qu'elle soit calculée après chargement des variables
    @property
    def DATABASE_URL(self) -> str:
        #Encode le mot de passe et le nom du driver pour l'URL
        encoded_password = urllib.parse.quote_plus(self.DB_PASSWORD)
        # N'encodez le driver que s'il contient des caractères spéciaux (accolades etc)
        # Généralement, quote_plus est sûr même s'il n'y a rien à encoder.
        encoded_driver = urllib.parse.quote_plus(self.DB_DRIVER)

        return (
            f"mssql+pyodbc://{self.DB_USER}:{encoded_password}@"
            f"{self.DB_HOST}/{self.DB_NAME}?"
            f"driver={encoded_driver}"
        )

    class Config:
        env_file = "app_fast_api/.env"  # Indique à Pydantic de charger depuis le fichier .env dans le dossier supérieur

# Crée l'instance unique des paramètres pour l'application
print("Tentative de création de l'objet settings...")
settings = Settings()
print("Objet settings créé avec succès (si pas d'erreur avant).")

# Test rapide pour vérifier l'URL (optionnel)
#print("Connection URL:", settings.DATABASE_URL) # Décommentez si besoin après résolution