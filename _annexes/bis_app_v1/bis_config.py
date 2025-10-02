from pydantic_settings import BaseSettings
import urllib.parse # Pour encoder les caractères spéciaux (mot de passe, nom driver)

class Settings(BaseSettings):
    DB_SERVER: str
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str
    ODBC_DRIVER: str

    # Construit l'URL de connexion SQLAlchemy pour Azure SQL (MSSQL) avec pyodbc
    # Utilise une property pour qu'elle soit calculée après chargement des variables
    @property
    def DATABASE_URL(self) -> str:
        # Encode le mot de passe et le nom du driver pour l'URL
        encoded_password = urllib.parse.quote_plus(self.DB_PASSWORD)
        # N'encodez le driver que s'il contient des caractères spéciaux (accolades etc)
        # Généralement, quote_plus est sûr même s'il n'y a rien à encoder.
        encoded_driver = urllib.parse.quote_plus(self.ODBC_DRIVER)

        return (
            f"mssql+pyodbc://{self.DB_USER}:{encoded_password}@"
            f"{self.DB_SERVER}/{self.DB_NAME}?"
            f"driver={encoded_driver}"
        )

    class Config:
        env_file = "../../app_fast_api/app/.env"  # Indique à Pydantic de charger depuis le fichier .env

# Crée une instance unique des paramètres pour l'application
settings = Settings()

# Test rapide pour vérifier l'URL (optionnel)
# print("Connection URL:", settings.DATABASE_URL)