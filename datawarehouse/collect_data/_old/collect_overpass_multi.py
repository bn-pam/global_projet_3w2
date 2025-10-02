# -*- coding: utf-8 -*-

import requests
import time
from concurrent.futures import ThreadPoolExecutor

# URL de l'api Overpass
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# Liste des départements de France métropolitaine
# J'ai mis des noms compatibles avec OpenStreetMap, notamment pour la Côte-d'Or.
DEPARTMENTS = [
    "Ain"
    #, "Aisne", "Allier", "Alpes-de-Haute-Provence", "Hautes-Alpes", "Alpes-Maritimes", "Ardèche", "Ardennes",
    #"Ariège", "Aube", "Aude", "Aveyron", "Bouches-du-Rhône", "Calvados", "Cantal", "Charente", "Charente-Maritime", "Cher", "Corrèze",
    #"Corse-du-Sud", "Haute-Corse", "Côte-d'Or", "Côtes-d'Armor", "Creuse", "Dordogne", "Doubs", "Drôme", "Eure", "Eure-et-Loir",
    #"Finistère", "Gard", "Haute-Garonne", "Gers", "Gironde", "Hérault", "Ille-et-Vilaine", "Indre", "Indre-et-Loire", "Isère", "Jura",
    #"Landes", "Loir-et-Cher", "Loire", "Haute-Loire", "Loire-Atlantique", "Loiret", "Lot", "Lot-et-Garonne", "Lozère", "Maine-et-Loire",
    #"Manche", "Marne", "Haute-Marne", "Mayenne", "Meurthe-et-Moselle", "Meuse", "Morbihan", "Moselle", "Nièvre", "Nord", "Oise",
    #"Orne", "Pas-de-Calais", "Puy-de-Dôme", "Pyrénées-Atlantiques", "Hautes-Pyrénées", "Pyrénées-Orientales", "Bas-Rhin",
    #"Haut-Rhin", "Rhône", "Haute-Saône", "Saône-et-Loire", "Sarthe", "Savoie", "Haute-Savoie", "Paris", "Seine-Maritime", "Seine-et-Marne",
    #"Yvelines", "Deux-Sèvres", "Somme", "Tarn", "Tarn-et-Garonne", "Var", "Vaucluse", "Vendée", "Vienne", "Haute-Vienne", "Vosges",
    #"Yonne", "Territoire de Belfort", "Essonne", "Hauts-de-Seine", "Seine-Saint-Denis", "Val-de-Marne", "Val-d'Oise", "Guadeloupe",
    #"Martinique", "Guyane", "La Réunion", "Mayotte"
]

# Modèle de la requête Overpass.
# On utilise une "f-string" avec un placeholder {department_name} qui sera remplacé pour chaque département.
# La sortie est directement formatée en CSV propre.
QUERY_TEMPLATE = """
[out:csv(::type, ::id, "brand", "name", "addr:street", "addr:housenumber", "addr:postcode", "addr:city", "phone", "website", "opening_hours", ::lat, ::lon; true; ",")][timeout:180];
(
  area[name="{department_name}"][admin_level="6"];
)->.searchArea;
(
  nwr(area.searchArea)
     ["shop"~"^(doityourself|hardware|garden_centre|houseware|trade)$"]
     [~"^(brand|name)$"~"^(Castorama|Brico Dépôt|Bricomarché|Mr.Bricolage|Weldom|Bricoman|Bricorama)$",i];
);
out;
"""

MAX_WORKERS = 2

def fetch_all_departments_data(DEPARTMENTS):
    # Pour stocker tous les résultats CSV
    all_csv_data = []
    print(f"Lancement de l'extraction pour {len(DEPARTMENTS)} départements...")
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
       results = executor.map(fetch_one_department_data,DEPARTMENTS)
       for departement_actuel in results :
            if departement_actuel:
                if not all_csv_data:
                    # Si c'est le premier département, on ajoute l'en-tête
                    all_csv_data.append(get_header())
                # On ajoute les données du département actuel en sautant l'en-tête du CSV
                all_csv_data.extend(departement_actuel[1:])
            else:
                print(f"   *** Aucune donnée trouvée pour {departement_actuel} ou erreur lors de la requête.")

            # Petite pause pour ne pas surcharger le serveur de l'API
            time.sleep(2)

    print("\n----------------------------------------------------")
    print("Toutes les requêtes sont terminées.")
    print("Écriture du fichier final...")
    # On assemble les données de tous les départements en une seule chaîne de caractères
    final_content = assemble_csv_data(all_csv_data)
    return final_content

def get_header():
    """
    Retourne l'en-tête du CSV.
    """
    return "type,id,brand,name,addr:street,addr:housenumber,addr:postcode,addr:city,phone,website,opening_hours,lat,lon"

def fetch_one_department_data(dep_name):
    query = QUERY_TEMPLATE.format(department_name=dep_name)
    one_dept_csv_data = []
    max_retries = 3  # Nombre maximum de tentatives en cas d'échec
    delay_in_seconds = 20  # Délai entre les tentatives
    print (f"\n----------------------------------------------------")
    print(f"Extraction des données pour le département : {dep_name}")
    for retry in range(max_retries):
        try:
            # On envoie la requête à l'API Overpass
            response = requests.post(OVERPASS_URL, data={'data': query}, timeout=200)

            # On vérifie si la requête a réussi (code 200 OK)
            response.raise_for_status()
            if response.status_code == 429:
                print(f"   *** ERREUR pour {dep_name}: Trop de requêtes, attente de {delay_in_seconds} secondes avant de réessayer...")
                time.sleep(delay_in_seconds)
                delay_in_seconds = delay_in_seconds * 2
                continue

            # On récupère le texte de la réponse (qui est au format CSV)
            csv_text = response.text

            # On sépare le texte en lignes
            lines = csv_text.strip().split('\n')

            # On ajoute les lignes de données (tout sauf l'en-tête)
            # On vérifie qu'il y a bien des données (plus qu'une seule ligne d'en-tête)
            if len(lines) >= 1:
                one_dept_csv_data.extend(lines[1:])
                print(f"   ... Succès ! {len(lines)} magasins trouvés.")

        except requests.exceptions.RequestException as e:
            # En cas d'erreur (timeout, etc.), on affiche un message et on continue
            print(f"   *** ERREUR pour {dep_name}: {e}")
            # On peut optionnellement ajouter le département à une liste d'échecs pour le relancer plus tard
            # failed_departments.append(dep_name)

    # Petite pause pour ne pas surcharger le serveur de l'API
    time.sleep(2)

    print("\n----------------------------------------------------")
    print("Toutes les requêtes sont terminées.")
    print("Écriture du fichier final...")

    return one_dept_csv_data


def assemble_csv_data(all_csv_data):
    """
    Assemble les données CSV de tous les départements en une seule chaîne de caractères.
    """
    final_csv_content = "\n".join(all_csv_data)
    return final_csv_content

def save_data(final_csv_content):
    # On écrit le contenu dans un fichier. 'utf-8' est important pour les accents.
    output_filename = "concurrents_leroy_merlin.csv"
    with open(output_filename, "w", encoding="utf-8") as f:
        f.write(final_csv_content)

    print(f"\nFichier '{output_filename}' créé avec succès !")
    print(f"Nombre total de magasins récupérés : {len(final_csv_content) - 1}")

def main():
    all_dept_data = fetch_all_departments_data(DEPARTMENTS)
    save_data(all_dept_data)

if __name__ == "__main__":
    main()