import pandas as pd
import psycopg2 as pg

df = pd.read_csv("../data/tests/data_meteo.csv") # Charger le fichier CSV dans un DataFrame
print(df.head())  # Affiche les 5 premières lignes
print(df.dtypes)  # Affiche les types détectés

# fonction pour se connecter à une BDD PostgreSQL
def connect_to_db(dbname, user, password, host, port):
    conn = pg.connect(
        dbname=dbname,
        user=user,
        password=password,
        host=host,
        port=port
    )
    return conn # Retourne la connexion

# Création de la base de données
def create_db(dbname, user, password, host, port):
    conn = connect_to_db(dbname="postgres", user="ton_utilisateur", password="ton_mot_de_passe", host="localhost", port="5432") # Connexion à la base de données PostgreSQL
    cur = conn.cursor() # Création d'un curseur pour exécuter des requêtes SQL
    cur.execute(f"CREATE DATABASE {dbname};") # Création de la base de données
    conn.commit() # Validation des modifications
    cur.close() # Fermeture du curseur
    conn.close() # Fermeture de la connexion
    print(f"Database {dbname} created successfully!") # Affichage d'un message de confirmation pour la création de la base de données

# création de la table
def create_table(nom_table, sql_types):
    conn = connect_to_db(dbname="ma_base", user="ton_utilisateur", password="ton_mot_de_passe", host="localhost", port="5432") # Connexion à la base de données PostgreSQL
    cur = conn.cursor() # Création d'un curseur pour exécuter des requêtes SQL
    columns = [f"{col} {typ}" for col, typ in sql_types.items()] # Créer une liste de colonnes avec leur type SQL stockés dans le dictionnaire sql_types
    query = f"CREATE TABLE {nom_table} ({', '.join(columns)});" # Créer la requête SQL pour créer la table avec les colonnes et types correspondants (séparés par des virgules)
    cur.execute(query) # Exécuter la requête SQL
    conn.commit() # Validation des modifications
    cur.close() # Fermeture du curseur
    conn.close() # Fermeture de la connexion
    print(f"Table {nom_table} created successfully!") # Affichage d'un message de confirmation pour la création de la table


def infer_sql_types(df): # Fonction pour traduire en types SQL les types pandas
    mapping = {
        "int64": "INT",
        "float64": "FLOAT",
        "object": "VARCHAR(255)",
        "bool": "BIT",
        "datetime64": "DATETIME"
    }
    return {col: mapping.get(str(dtype), "VARCHAR(255)") for col, dtype in df.dtypes.items()} # Retourne un dictionnaire avec les types SQL pour chaque colonne du DataFrame donné

sql_types = infer_sql_types(df) # Appeler la fonction pour obtenir les types SQL
print(sql_types)

#creation de table SQL
def create_sql_table(table_name, sql_types):
    columns = [f"{col} {typ}" for col, typ in sql_types.items()] # Créer une liste de colonnes avec leur type SQL stockés dans le dictionnaire sql_types
    query = f"CREATE TABLE {table_name} ({', '.join(columns)});" # Créer la requête SQL pour créer la table avec les colonnes et types correspondants (séparés par des virgules)
    return query


table_name = "weather_data" # Nom de la table
query = create_sql_table(table_name, sql_types) # Appeler la fonction pour obtenir la requête SQL


