from sqlalchemy.orm import sessionmaker
import pandas as pd
from db_connection import get_connection
from db_setup import Base, Magasin
from sqlalchemy import exc
import db_config

# Récupérer la session
SessionLocal = get_connection()

# Créer une session
session = SessionLocal()  # Créer la session

def create_table():
    """Crée la table 'magasins' si elle n'existe pas."""
    try:
        Base.metadata.create_all(bind=session.get_bind())  # Utiliser l'engine de session
        print("✅ Table 'magasins' créée ou déjà existante.")
    except Exception as e:
        print(f"⛔ Erreur lors de la création de la table : {e}")

# Charger le fichier CSV
def import_file():
    """Charge le fichier CSV et retourne un DataFrame."""
    csv_file = db_config.file
    df = pd.read_csv(csv_file, sep='|', quotechar='"')
    return df

def insert_data(session, df):
    inserts = 0
    for _, row in df.iterrows():
        try:
            # Si le téléphone est NaN ou vide, on laisse la valeur comme None
            telephone = row["telephone"] if pd.notna(row["telephone"]) else None
            url = row["url"] if pd.notna(row["url"]) else None

            # Vérifier s'il existe déjà un magasin avec le même URL
            existing_magasin = session.query(Magasin).filter(
                (Magasin.url == url)
            ).first()

            #si le magasin n'existe pas, on l'ajoute avec une instance de sa classe
            if not existing_magasin:
                magasin = Magasin(
                    adresse=row["adresse"],
                    code_postal=row["code_postal"],
                    ville=row["ville"],
                    telephone=telephone,
                    url=url
                )
                session.add(magasin)
                inserts += 1
        except exc.IntegrityError:
            session.rollback()
            print(f"⛔ Le magasin de {row['ville']} existe déjà, insertion ignorée.")
        except Exception as e:
            session.rollback()
            print(f"⛔ Erreur d'insertion pour {row['ville']}: {e}")

    # Commit de toutes les transactions
    session.commit()

    # Vérification du nombre de lignes insérées
    total = session.query(Magasin).count()
    print(f"✅ {inserts} lignes insérées dans la table 'magasins'.")

    # Fermer la session
    session.close()