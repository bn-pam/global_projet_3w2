#### pour une utilisation sur du local

import requests
import pandas as pd
import io


def generate_snowflake_sql(github_api_url):
    """
    Génère les commandes SQL CREATE TABLE et COPY INTO pour chaque fichier CSV
    trouvé dans un répertoire GitHub.
    """

    # 1. Obtenir la liste des fichiers depuis l'API GitHub
    try:
        response = requests.get(github_api_url)
        response.raise_for_status()  # Lève une exception si la requête échoue
        files = response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erreur: Impossible d'accéder à l'API GitHub. {e}")
        return

    print("-- Script SQL généré automatiquement pour Snowflake\n")

    # 2. Itérer sur chaque fichier du répertoire
    for file in files:
        if file['type'] == 'file' and file['name'].endswith('.csv'):
            file_name = file['name']
            table_name = file_name.replace('.csv', '')
            raw_url = file['download_url']

            print(f"-- Commandes pour la table : {table_name}")

            try:
                # 3. Utiliser Pandas pour lire les 100 premières lignes et déduire le schéma
                # On lit un échantillon pour des raisons de performance.
                response_csv = requests.get(raw_url).content
                df = pd.read_csv(io.StringIO(response_csv.decode('utf-8')), nrows=100)

                # Conversion des types Pandas en types SQL Snowflake
                type_mapping = {
                    'int64': 'NUMBER',
                    'float64': 'FLOAT',
                    'bool': 'BOOLEAN',
                    'datetime64[ns]': 'TIMESTAMP',
                    'object': 'VARCHAR'  # Type par défaut pour les chaînes de caractères
                }

                # 4. Générer l'instruction CREATE TABLE
                create_statement = f"CREATE OR REPLACE TABLE {table_name} (\n"
                columns_definitions = []
                for col_name, dtype in df.dtypes.items():
                    # Nettoyer les noms de colonnes pour éviter les problèmes en SQL
                    clean_col_name = f'"{col_name.strip()}"'
                    sql_type = type_mapping.get(str(dtype), 'VARCHAR')
                    columns_definitions.append(f"    {clean_col_name} {sql_type}")

                create_statement += ",\n".join(columns_definitions)
                create_statement += "\n);"

                print(create_statement)
                print("\n")

                # 5. Générer l'instruction COPY INTO
                copy_statement = (
                    f"COPY INTO {table_name}\n"
                    f"FROM '{raw_url}'\n"
                    "FILE_FORMAT = (TYPE = 'CSV' FIELD_OPTIONALLY_ENCLOSED_BY = '\"' SKIP_HEADER = 1);"
                )

                print(copy_statement)
                print("\n" + "-" * 50 + "\n")

            except Exception as e:
                print(f"-- Erreur lors du traitement du fichier {file_name}: {e}\n")


# URL de l'API GitHub pour le répertoire contenant les données
# Format : https://api.github.com/repos/{propriétaire}/{nom_repo}/contents/{chemin}
API_URL = "https://api.github.com/repos/gsoulat/Snowflake_and_Dbt/contents/SNOWFLAKE/DATA/airbnb/"

# Lancer la génération du script
generate_snowflake_sql(API_URL)