import pandas as pd
from sqlalchemy import exc
from db_connection import get_connection
from sqlalchemy.orm import sessionmaker
from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base

# Définir la base pour les modèles SQLAlchemy
Base = declarative_base()

# Connexion à la base de données via la fonction get_connection
engine = get_connection()

# Créer la session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Définition de la classe Magasin
class Magasin(Base):
    __tablename__ = "magasins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    adresse = Column(Text, nullable=False)
    code_postal = Column(String(10), nullable=False)
    ville = Column(String(100), nullable=False)
    telephone = Column(String(20), unique=True, nullable=False)
    url = Column(String(255), unique=True, nullable=False)


# Créer la table si elle n'existe pas
Base.metadata.create_all(bind=engine)

# Charger le fichier CSV
csv_file = "../output/2025-03-25_data_magasins.csv"
df = pd.read_csv(csv_file, quotechar='"')

# Créer une session SQLAlchemy
session = SessionLocal()

# Insérer les données en évitant les doublons
inserts = 0
for _, row in df.iterrows():
    try:
        magasin = Magasin(
            adresse=row["adresse"],
            code_postal=row["code_postal"],
            ville=row["ville"],
            telephone=row["telephone"],
            url=row["url"]
        )
        session.add(magasin)
        session.commit()
        inserts += 1
    except exc.IntegrityError:
        session.rollback()  # Annuler la transaction en cas de doublon
        print(f"⛔ Le magasin de {row['ville']} existe déjà, insertion ignorée.")

# Vérification du nombre de lignes insérées
total = session.query(Magasin).count()
print(f"✅ {total} lignes insérées dans la table 'magasins'.")

# Fermer la session
session.close()
