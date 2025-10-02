# -*- coding: utf-8 -*-
import requests
import time
import csv
import io

# --- CONFIGURATION ---
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
DEPARTMENTS = [
    "Ain"
    #,"Aisne", "Allier", "Alpes-de-Haute-Provence", "Hautes-Alpes", "Alpes-Maritimes", "Ardèche", "Ardennes",
    #"Ariège", "Aube","Aude", "Aveyron", "Bouches-du-Rhône", "Calvados", "Cantal", "Charente", "Charente-Maritime", "Cher", "Corrèze",
    #"Corse-du-Sud", "Haute-Corse", "Côte-d'Or", "Côtes-d'Armor", "Creuse", "Dordogne", "Doubs", "Drôme", "Eure", "Eure-et-Loir",
    #"Finistère", "Gard", "Haute-Garonne", "Gers", "Gironde", "Hérault", "Ille-et-Vilaine", "Indre", "Indre-et-Loire", "Isère", "Jura",
    #"Landes", "Loir-et-Cher", "Loire", "Haute-Loire", "Loire-Atlantique", "Loiret", "Lot", "Lot-et-Garonne", "Lozère",
    #"Maine-et-Loire", "Manche", "Marne", "Haute-Marne", "Mayenne", "Meurthe-et-Moselle", "Meuse", "Morbihan", "Moselle", "Nièvre", "Nord", "Oise",
    #"Orne", "Pas-de-Calais", "Puy-de-Dôme", "Pyrénées-Atlantiques", "Hautes-Pyrénées", "Pyrénées-Orientales", "Bas-Rhin",
    #"Haut-Rhin", "Rhône", "Haute-Saône", "Saône-et-Loire", "Sarthe", "Savoie", "Haute-Savoie", "Paris", "Seine-Maritime", "Seine-et-Marne",
    #"Yvelines", "Deux-Sèvres", "Somme", "Tarn", "Tarn-et-Garonne", "Var", "Vaucluse", "Vendée", "Vienne", "Haute-Vienne", "Vosges",
    #"Yonne", "Territoire de Belfort", "Essonne", "Hauts-de-Seine", "Seine-Saint-Denis", "Val-de-Marne", "Val-d'Oise"
]

QUERY_TEMPLATE = """
[out:csv(::type, ::id, "brand", "name", "addr:street", "addr:housenumber", "addr:postcode", "addr:city", "phone", "website", "opening_hours", ::clat, ::clon; true; ",")][timeout:180];
(
  area[name="{department_name}"][admin_level="6"];
)->.searchArea;
nwr(area.searchArea)
   ["shop"~"^(doityourself|hardware|garden_centre|houseware|trade)$"]
   [~"^(brand|name)$"~"^(Castorama|Brico Dépôt|Bricomarché|Mr.Bricolage|Weldom|Bricoman|Bricorama)$",i];
out center;
"""

# --- SCRIPT PRINCIPAL ---

def main():
    magasins_uniques = {} # Dictionnaire pour stocker les magasins uniques

    print(f"Lancement de la collecte pour {len(DEPARTMENTS)} départements...")
    print("-" * 50) # Ligne de séparation pour la lisibilité

    #for i, (dep_name, dep_id) in enumerate(DEPARTMENTS.items()): # itération sur les départements
    #    print(f"[{i + 1}/{len(DEPARTMENTS)}] Requête pour : {dep_name}") # Affichage du département en cours
    #    query = QUERY_TEMPLATE.format(department_id=dep_id) # Formattage de la requête avec l'ID du département
    #    # On parcourt la liste des noms de départements

    for i, dep_name in enumerate(DEPARTMENTS):
        # Affichage du département en cours
        print(f"[{i + 1}/{len(DEPARTMENTS)}] Requête pour : {dep_name}")
        # On formate la requête avec le nom du département
        query = QUERY_TEMPLATE.format(department_name=dep_name)

        try:
            response = requests.post(OVERPASS_URL, data=query, timeout=200) # Envoi de la requête POST à l'API Overpass
            response.raise_for_status() # Vérification des erreurs HTTP

            csv_file = io.StringIO(response.text) # Conversion de la réponse en fichier CSV dans une chaîne de caractères
            reader = csv.reader(csv_file) # Création d'un lecteur CSV

            try:
                header = next(reader) # Lecture de l'en-tête du CSV
                brand_idx = header.index('brand') # Index de la colonne 'brand'
                lat_idx = header.index('@clat') # Index des colonnes de latitude
                lon_idx = header.index('@clon') # Index des colonnes de longitude
                city_idx = header.index('addr:city') # Index de la colonne 'addr:city'
                street_idx = header.index('addr:street') # Index de la colonne 'addr:street'
            except (StopIteration, ValueError):
                print("   ... Réponse vide ou en-tête invalide, on continue.")
                continue

            count_in_dep = 0 # Compteur pour le nombre de magasins traités dans le département
            for ligne_actuelle in reader: # Lecture de chaque ligne du CSV
                if not ligne_actuelle: continue # Ignorer les lignes vides

                cle_unique = None # Initialisation de la clé unique pour le magasin

                # --- NOUVELLE LOGIQUE DE CLÉ FLEXIBLE ---
                try:
                    # Priorité 1: Coordonnées (le plus fiable)
                    if len(ligne_actuelle) > max(lat_idx, lon_idx) and ligne_actuelle[lat_idx] and ligne_actuelle[ # Vérification des coordonnées
                        lon_idx]: # On vérifie que les indices existent et que les valeurs ne sont pas vides
                        brand = ligne_actuelle[brand_idx] if brand_idx < len(ligne_actuelle) else "unknown" # On récupère la marque, avec une valeur par défaut si l'index n'existe pas
                        lat = round(float(ligne_actuelle[lat_idx]), 3) # On arrondit les coordonnées pour éviter les doublons
                        lon = round(float(ligne_actuelle[lon_idx]), 3) # On arrondit les coordonnées pour éviter les doublons
                        cle_unique = f"coord-{brand}-{lat}-{lon}" # Création de la clé unique basée sur les coordonnées et la marque
                except (ValueError, IndexError):
                    pass  # On continue si les coordonnées ne sont pas valides

                # Priorité 2: Adresse (si pas de coordonnées)
                if not cle_unique:
                    try:
                        if len(ligne_actuelle) > max(brand_idx, city_idx, street_idx) and ligne_actuelle[brand_idx] and \
                                ligne_actuelle[city_idx] and ligne_actuelle[street_idx]:
                            brand = ligne_actuelle[brand_idx].strip()
                            city = ligne_actuelle[city_idx].strip()
                            street = ligne_actuelle[street_idx].strip()
                            if city and street:  # On ne crée une clé que si l'adresse est significative
                                cle_unique = f"addr-{brand}-{city}-{street}"
                    except IndexError:
                        pass  # La ligne n'a pas assez de colonnes

                # Si on a pu créer une clé, on traite la ligne
                if cle_unique:
                    count_in_dep += 1
                    if cle_unique not in magasins_uniques:
                        magasins_uniques[cle_unique] = ligne_actuelle
                    else:
                        ligne_existante = magasins_uniques[cle_unique]

                        # Logique de fusion qui choisit la meilleure ligne comme base
                        score_existant = sum(1 for field in ligne_existante if field)
                        score_actuel = sum(1 for field in ligne_actuelle if field)

                        if score_actuel > score_existant:
                            base = ligne_actuelle
                            source_pour_completer = ligne_existante
                        else:
                            base = ligne_existante
                            source_pour_completer = ligne_actuelle

                        ligne_fusionnee = list(base)
                        for j in range(len(ligne_fusionnee)):
                            if not ligne_fusionnee[j] and j < len(source_pour_completer) and source_pour_completer[j]:
                                ligne_fusionnee[j] = source_pour_completer[j]

                        magasins_uniques[cle_unique] = ligne_fusionnee

            print(f"   ... Succès ! {count_in_dep} résultats valides traités.")

        except requests.exceptions.RequestException as e:
            print(f"   *** ERREUR pour {dep_name}: {e}")

        time.sleep(1)

    print("\n----------------------------------------------------")
    print("Collecte terminée.")

    header_final = ["type", "id", "brand", "name", "addr:street", "addr:housenumber", "addr:postcode", "addr:city",
                    "phone", "website", "opening_hours", "clat", "clon"]
    output_filename = "concurrents_final.csv"

    print(f"Écriture de {len(magasins_uniques)} magasins uniques dans '{output_filename}'...")
    with open(output_filename, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header_final)
        writer.writerows(magasins_uniques.values())

    print("Sauvegarde terminée avec succès !")


if __name__ == "__main__":
    main()
