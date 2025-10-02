from db_insert import create_table, insert_data, import_file
from db_connection import get_connection

if __name__ == "__main__":
    # Récupérer la classe de session depuis get_connection
    SessionLocal = get_connection()

    # Créer une session
    session = SessionLocal()  # Créer l'instance de session

    try:
        # Appeler create_table pour créer la table si elle n'existe pas
        create_table()

        # Charger le fichier CSV
        df = import_file()  # Exemple d'appel pour charger les données depuis un fichier

        # Insérer les données dans la base de données
        insert_data(session, df)

    except Exception as e:
        print(f"⛔ Erreur lors du traitement : {e}")
    finally:
        # Fermer la session à la fin
        session.close()
