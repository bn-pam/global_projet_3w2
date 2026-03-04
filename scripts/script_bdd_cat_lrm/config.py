import os
from dotenv import load_dotenv
import datetime

load_dotenv()  # Load environment variables from .env file

today = datetime.datetime.now().strftime("%Y-%m-%d")

# Paramètres de connexion (informations relatives à Azure SQL Server)
DB_HOST = os.getenv("DB_HOST_2")
DB_NAME = os.getenv("DB_NAME_2")
DB_USER = os.getenv("DB_USER_2")
DB_PASSWORD = os.getenv("DB_PASSWORD_2")
DB_PORT = os.getenv("DB_PORT_2")
DB_DRIVER = os.getenv("DB_DRIVER_2")
DB_TABLE_NAME = os.getenv('DB_TABLE_NAME_2')
dbnametablename = (f"{DB_NAME}.{DB_TABLE_NAME}")
# Chemin du fichier de sortie CSV
repertoire = "data" # Répertoire local pour stocker le fichier CSV
directory = os.getenv("LOCAL_DATA_DIRECTORY", "data")  # Répertoire pour stocker les fichiers récupérés, par défaut "data"
subrepertoire = "category"
OUTPUT_CSV = f"{directory}/{today}_cat_produits.csv" # Nom du fichier CSV de sortie
#query = f"SELECT univers_produit, cat, sous_cat, url_sous_cat, type_condition FROM {dbnametablename} WHERE type_condition IS NULL;"
query = f"SELECT univers_produit, cat, sous_cat, url_sous_cat, type_condition FROM {dbnametablename};"