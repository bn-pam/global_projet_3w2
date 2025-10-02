from dotenv import load_dotenv
from sqlalchemy import create_engine
from .config import DB_PORT, DB_DRIVER, DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, query

# Charge les variables d'environnement à partir du fichier .env
load_dotenv()

server= DB_HOST
username = DB_USER
password = DB_PASSWORD
query = query

# Création de l'engine de connexion
def get_engine():  # La fonction doit s'appeler get_engine
    """Établit une connexion à la base de données SQL Server et retourne l'objet Engine."""
    try:
        # Chaîne de connexion SQLAlchemy pour SQL Server
        conn_str = f'mssql+pyodbc://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?driver={DB_DRIVER}'

        # Créer l'engine de connexion
        engine = create_engine(conn_str)

        # Test de connexion (facultatif, mais utile pour le débogage)
        with engine.connect() as conn:
            print("Connexion réussie !")

        return engine  # Retourne l'objet Engine

    except Exception as e:
        print(f"⛔ Erreur de connexion : {e}")
        return None

# Vous n'avez *pas* besoin de la session ici.  La session est créée par DatabaseLoader.

def get_pyodbc_connection_string():
    """
    Construit et renvoie la chaîne de connexion ODBC pour pyodbc.connect().
    """
    # Important: Échapper le mot de passe avec des accolades pour les caractères spéciaux
    # Si le port est 1433, il n'est généralement pas nécessaire de l'inclure dans SERVER.
    # Si c'était un port différent: f"SERVER={DB_HOST},{DB_PORT};"
    connection_string = (
        f"DRIVER={{{DB_DRIVER}}};"
        f"SERVER={DB_HOST};"
        f"DATABASE={DB_NAME};"
        f"UID={DB_USER};"
        f"PWD={{{DB_PASSWORD}}};"
        f"Connect Timeout=60" # Temps d'attente pour la connexion
    )
    return connection_string

if __name__ == "__main__":
    # Pour faire le test de la connexion : exécuter le script db_connection.py directement
    engine = get_engine()
    if engine:
        print("L'engine de connexion a été créé avec succès.")
    else:
        print("Échec de la création de l'engine de connexion.")