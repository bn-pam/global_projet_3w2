import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Charge les variables d'environnement à partir du fichier .env
load_dotenv()

# Paramètres de connexion (informations relatives à Azure SQL Server)
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_PORT = os.getenv("DB_PORT")  # Assure-toi que le port est correct (par défaut 1433 pour SQL Server)
DB_DRIVER = os.getenv("DB_DRIVER")  # Driver ODBC pour SQL Server

# Création de l'engine de connexion
def get_connection():
    """Établit une connexion à la base de données SQL Server via SQLAlchemy."""
    try:
        # Chaîne de connexion SQLAlchemy pour SQL Server
        conn_str = f'mssql+pyodbc://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?driver={DB_DRIVER}'

        # Créer l'engine de connexion
        engine = create_engine(conn_str)

        # Créer la session
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

        # Test de connexion
        with engine.connect() as conn:
            print("Connexion réussie !")

        return SessionLocal  # Retourne la session

    except Exception as e:
        print(f"⛔ Erreur de connexion : {e}")
        return None