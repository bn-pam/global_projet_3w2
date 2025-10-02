# bis_main.py
import sqlalchemy
from fastapi import FastAPI, HTTPException
import os # Pour vérifier si le fichier DB existe

# --- 1. Configuration ---
DATABASE_URL = "sqlite:///./simple.db" # Chemin vers notre fichier SQLite
DATABASE_FILE = "../simple.db"

# --- 2. Moteur SQLAlchemy ---
# On crée un "moteur" qui sait comment parler à notre BDD SQLite.
# echo=True: SQLAlchemy affichera les requêtes SQL qu'il exécute (super utile !)
engine = sqlalchemy.create_engine(DATABASE_URL, echo=True)

# --- 3. (Optionnel) Création des tables et données au démarrage ---
def setup_database():
    """Crée les tables et insère des données si la BDD n'existe pas."""
    if not os.path.exists(DATABASE_FILE):
        print(f"Base de données {DATABASE_FILE} non trouvée, création...")
        try:
            # Décrit nos tables (similaire à CREATE TABLE)
            metadata = sqlalchemy.MetaData()
            users = sqlalchemy.Table('users', metadata,
                                     sqlalchemy.Column('id', sqlalchemy.Integer, primary_key=True),
                                     sqlalchemy.Column('name', sqlalchemy.String(50)))
            orders = sqlalchemy.Table('orders', metadata,
                                      sqlalchemy.Column('id', sqlalchemy.Integer, primary_key=True),
                                      sqlalchemy.Column('product', sqlalchemy.String(50)),
                                      sqlalchemy.Column('user_id', sqlalchemy.Integer, sqlalchemy.ForeignKey('users.id')))

            # Crée réellement les tables dans la BDD
            metadata.create_all(engine)
            print("Tables 'users' et 'orders' créées.")

            # Insère des données d'exemple
            with engine.connect() as connection:
                # Utilise .begin() pour démarrer une transaction explicite
                with connection.begin():
                    connection.execute(users.insert(), [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}])
                    connection.execute(orders.insert(), [{"id": 101, "product": "Ordinateur", "user_id": 1},
                                                        {"id": 102, "product": "Clavier", "user_id": 1},
                                                        {"id": 103, "product": "Souris", "user_id": 2}])
                # La transaction est automatiquement commitée à la sortie du bloc 'with connection.begin()'
                print("Données d'exemple insérées.")

        except Exception as e:
            print(f"Erreur lors de la création/configuration de la BDD: {e}")
            raise # Important: Arrête l'appli si la BDD ne peut pas être initialisée
    else:
        print(f"La base de données {DATABASE_FILE} existe déjà.")

# Exécute la fonction de setup au moment où le script est chargé
setup_database()

# --- 4. Application FastAPI ---
app = FastAPI(title="API Très Simple avec SQLAlchemy")

# --- 5. Route avec la requête JOIN ---
@app.get("/user-orders-simple/{user_id}")
def get_user_orders_simple(user_id: int):
    """
    Récupère le nom de l'utilisateur et ses produits commandés.
    Utilise SQLAlchemy Core avec une requête textuelle.
    """
    print(f"Début de la requête pour user_id: {user_id}")

    # La requête SQL que l'on veut exécuter, avec JOIN
    # On utilise sqlalchemy.text() pour l'envoyer via SQLAlchemy
    # ":user_id_param" est un placeholder sécurisé pour notre variable user_id
    query = sqlalchemy.text("""
        SELECT users.name, orders.product
        FROM users
        JOIN orders ON users.id = orders.user_id
        WHERE users.id = :user_id_param
    """)

    results = []
    try:
        # Connexion à la BDD DANS la fonction de route
        # NOTE: Dans une vraie appli, on utilise Depends pour gérer ça mieux,
        # mais ici on fait simple pour montrer le flux.
        # Le 'with' garantit que la connexion est fermée après.
        with engine.connect() as connection:
            print(f"Connexion ouverte pour user_id: {user_id}")

            # Exécute la requête en passant les paramètres dans un dictionnaire
            # La clé "user_id_param" correspond au placeholder :user_id_param
            cursor_result = connection.execute(query, {"user_id_param": user_id})

            # Récupère toutes les lignes du résultat
            rows = cursor_result.fetchall()
            print(f"Lignes brutes reçues de la BDD: {rows}")

            # Met en forme les résultats (liste de dictionnaires)
            for row in rows:
                # Les lignes ('row') permettent d'accéder aux colonnes par nom
                results.append({
                    "utilisateur": row.name,
                    "produit": row.product
                })

            print(f"Connexion fermée pour user_id: {user_id}")

    except sqlalchemy.exc.SQLAlchemyError as db_err:
        print(f"*** Erreur SQLAlchemy: {db_err} ***")
        # Renvoie une erreur HTTP 500 (erreur serveur) en cas de problème BDD
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'accès à la base de données.")
    except Exception as e:
        print(f"*** Autre Erreur: {e} ***")
        raise HTTPException(status_code=500, detail=f"Erreur interne du serveur.")

    print(f"Résultats finaux pour user_id {user_id}: {results}")
    # Si 'results' est vide, FastAPI renverra simplement un JSON '[]'
    return results

# --- Pour lancer l'application ---
# 1. Sauvegardez ce code dans un fichier `bis_main.py`.
# 2. Ouvrez un terminal dans le même dossier.
# 3. Lancez la commande : uvicorn main:bis_app_v1 --reload
# 4. Ouvrez votre navigateur à http://127.0.0.1:8000/user-orders-simple/1 (ou /2)