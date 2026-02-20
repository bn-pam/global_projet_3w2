from .db_connection import get_connection
from .db_models import Base

SessionLocal = get_connection() # Récupérer la session
session = SessionLocal()  # Créer la session
engine = session.get_bind() # Récupérer l'engine de la session

def create_tables():
    """Crée toutes les tables de la base de données."""
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    create_tables()
    print("✅ Tables créées avec succès.")
