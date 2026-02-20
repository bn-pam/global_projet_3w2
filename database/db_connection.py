import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import logging
# Charge les variables d'environnement à partir du fichier .env
load_dotenv()


# Paramètres de connexion (informations relatives à Azure SQL Server)
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_PORT = os.getenv("DB_PORT")
DB_DRIVER = os.getenv("DB_DRIVER")

# Création de l'engine de connexion
def get_engine():  # La fonction doit s'appeler get_engine
    """Établit une connexion à la base de données SQL Server et retourne l'objet Engine."""
    try:
        # Chaîne de connexion SQLAlchemy pour SQL Server
        conn_str = f'mssql+pyodbc://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?driver={DB_DRIVER}'

        # Créer l'engine de connexion
        engine = create_engine(conn_str)
        # Afficher un message de succès précisant la base de données connectée et l'hôte
        logging.info(f"🔌 Connecté à la base : {engine.url.database} sur {engine.url.host}")

        # Test de connexion (facultatif, mais utile pour le débogage)
        with engine.connect() as conn:
            print("Connexion réussie !")

        return engine  # Retourne l'objet Engine

    except Exception as e:
        print(f"⛔ Erreur de connexion : {e}")
        return None

# Vous n'avez *pas* besoin de la session ici.  La session est créée par DatabaseLoader.