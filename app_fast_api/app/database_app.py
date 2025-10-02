# database_app.py pour la connexion à la base de données
from config import settings # Importe les paramètres (qui contiennent DATABASE_URL)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session as DBSession # Renomme Session pour éviter conflit


# Crée le moteur SQLAlchemy synchrone en utilisant l'URL de connexion
# echo=True pour voir les requêtes SQL générées (utile au début)
engine = create_engine(settings.DATABASE_URL, echo=True)

# Crée une "fabrique" de sessions (SessionLocal)
# C'est elle qui créera les sessions individuelles pour chaque requête API

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Dépendance FastAPI pour obtenir une session BDD par requête
def get_db():
    """
    Fonction de dépendance FastAPI qui fournit une session SQLAlchemy
    et s'assure qu'elle est fermée après la requête.
    """
    db: DBSession = SessionLocal() # Crée une nouvelle session
    try:
        yield db # Fournit la session à la fonction de route
    finally:
        db.close() # Ferme la session après que la requête API est terminée