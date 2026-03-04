import pandas as pd
import os
from sqlalchemy import create_engine, types
from dotenv import load_dotenv

# 1. Chargement des variables d'environnement
load_dotenv()

DB_USER = os.getenv('DB_USER')
DB_PASS = os.getenv('DB_PASS')
DB_HOST = os.getenv('DB_HOST')
DB_NAME = os.getenv('DB_NAME')
DB_PORT = os.getenv('DB_PORT', '3306')
DB_DRIVER = os.getenv('DB_DRIVER', 'ODBC Driver 17 for SQL Server')
TABLE_NAME = os.getenv('DB_TABLE_NAME', 'cat_produits')

# 2. Configuration
FILE_PATH = 'cat_produits.csv'
TABLE_NAME = TABLE_NAME

# 3. Lecture du CSV (tout en string pour éviter les erreurs de type)
df = pd.read_csv(FILE_PATH, dtype=str)

# 4. Connexion et injection
try:
    # Ajuste l'URL selon ton moteur (ici MySQL/MariaDB)
    engine = f'mssql+pyodbc://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}?driver={DB_DRIVER}'

    # On force le type SQL à TEXT pour toutes les colonnes
    # Comme ça, aucune erreur de format (dates, nombres chelous, etc.)
    dtype_dict = {col: types.Text for col in df.columns}

    df.to_sql(
        TABLE_NAME,
        con=engine,
        if_exists='replace',  # 'replace' crée la table ou l'écrase si elle existe
        index=False,
        dtype=dtype_dict
    )

    print(f"✅ Succès ! La table '{TABLE_NAME}' a été créée avec {len(df)} lignes.")

except Exception as e:
    print(f"❌ Erreur : {e}")