import pyodbc
import pandas as pd
import csv
from .db_connection import get_pyodbc_connection_string, query
from .config import OUTPUT_CSV as output_csv

def export_azure_db_to_csv():
    """
    Copie des données depuis une base de données Azure SQL et les exporte dans un fichier CSV.

    Args:
        server (str): L'adresse du serveur Azure SQL (par exemple, 'votre_serveur.database.windows.net').
        database (str): Le nom de la base de données.
        username (str): Le nom d'utilisateur pour la connexion à la base de données.
        password (str): Le mot de passe pour la connexion à la base de données.
        query (str): La requête SQL à exécuter pour récupérer les données.
        output_csv_file (str): Le chemin et le nom du fichier CSV de sortie.
    """
    connection_string = None # Initialisation de la variable connection_string

    try:
        # Connexion à la base de données Azure SQL
        connection_string = get_pyodbc_connection_string()
        print(f"Tentative de connexion à la base de données Azure SQL")
        cnxn = pyodbc.connect(connection_string)
        cursor = cnxn.cursor()
        print("Connexion établie avec succès.")

        # Exécution de la requête SQL
        print(f"Exécution de la requête SQL :\n{query}")
        cursor.execute(query)

        # Récupération des données dans un DataFrame pandas
        # Récupérer les noms de colonnes
        columns = [column[0] for column in cursor.description]
        print(f"Colonnes récupérées : {columns}")

        # Récupérer toutes les lignes
        rows = cursor.fetchall()
        print(f"Nombre de lignes récupérées : {len(rows)}")

        df = pd.DataFrame.from_records(rows, columns=columns) # Créer un DataFrame à partir des lignes récupérées

        # Vérification si le DataFrame est vide
        if df.empty:
            print("Aucune donnée n'a été récupérée de la base de données. Le fichier CSV ne sera pas créé.")
            return

        # Exportation des données vers un fichier CSV
        print(f"Exportation des données vers le fichier CSV : {output_csv}...")
        df.to_csv(output_csv, index=False, encoding='utf-8', sep=';', quoting=csv.QUOTE_MINIMAL) # Exporter le DataFrame vers un fichier CSV, csv.QUOTE_MINIMAL pour éviter les guillemets inutiles
        print(f"Données exportées avec succès dans {output_csv}")

    except pyodbc.Error as ex:
        sqlstate = ex.args[0]
        print(f"Erreur de base de données : {sqlstate}")
        print(f"Message d'erreur : {ex.args[1]}")
    except Exception as e:
        print(f"Une erreur inattendue est survenue : {e}")
    finally:
        if 'cnxn' in locals() and cnxn:
            cnxn.close()
            print("Connexion à la base de données fermée.")