import requests
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, dbnametablename


server= DB_HOST
username = DB_USER
password = DB_PASSWORD
query = f"SELECT univers_produit, cat, sous_cat, url_sous_cat, type_condition FROM {dbnametablename};"
output_csv = "cat_lrm.csv"

def get_public_ip():
    """Récupère l'adresse IP publique de la machine."""
    try:
        response = requests.get('https://api.ipify.org?format=json')
        response.raise_for_status()
        ip_data = response.json()
        return ip_data['ip']
    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de la récupération de l'adresse IP publique : {e}")
        return None

def export_azure_db_to_csv(server, database, username, password, query, output_csv_file):
    # ... (le reste de votre fonction export_azure_db_to_csv, inchangée)
    connection_string = (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={server};"
        f"DATABASE={DB_NAME};"
        f"UID={username};"
        f"PWD={password}"
    )

if __name__ == "__main__":

    # --- Étape cruciale pour le diagnostic d'IP changeante ---
    current_public_ip = get_public_ip()
    if current_public_ip:
        print(f"\n--- VERIFICATION IP ---")
        print(f"L'adresse IP publique détectée pour cette exécution est : {current_public_ip}")
        print(f"Vérifiez que cette IP est authorisée dans les règles de pare-feu du serveur Azure SQL.")
        print(f"Si ce n'est pas le cas, ajoutez-la et relancez le script.")
        print(f"-----------------\n")
    else:
        print("Impossible de détecter l'IP publique. Cela pourrait être la cause du problème de connexion.")