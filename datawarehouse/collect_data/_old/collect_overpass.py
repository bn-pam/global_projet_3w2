#-*- coding: utf-8 -*-

import requests
import time
import csv

# URL de l'api Overpass
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# Liste des départements de France métropolitaine
# J'ai mis des noms compatibles avec OpenStreetMap, notamment pour la Côte-d'Or.
DEPARTMENTS = [
    "Nord"
]

# Modèle de la requête Overpass.
# On utilise une "f-string" avec un placeholder {department_name} qui sera remplacé pour chaque département.
# La sortie est directement formatée en CSV propre.
QUERY_TEMPLATE = """
[out:csv(::type, ::id, "brand", "name", "addr:street", "addr:housenumber", "addr:postcode", "addr:city", "phone", "website", "opening_hours", ::clat, ::clon; true; ",")][timeout:180];
(
  area[name="{nom_dep}"][admin_level="6"];
)->.searchArea;
(
  nwr(area.searchArea)
     ["shop"~"^(doityourself|hardware|garden_centre|houseware|trade)$"]
     [~"^(brand|name)$"~"^(Castorama|Brico Dépôt|Bricomarché|Mr.Bricolage|Weldom|Bricoman|Bricorama)$",i];
);
out;
"""

# Pour stocker tous les résultats CSV
all_csv_data = []
header_saved = False

print(f"Lancement de l'extraction pour {len(DEPARTMENTS)} départements...")

# On boucle sur chaque département de la liste
for i, nom_dep in enumerate(DEPARTMENTS): #enumerate permet d'avoir un compteur pour l'affichage, dep_name est le nom du département, i est l'index
    print(f"[{i + 1}/{len(DEPARTMENTS)}] Requête pour le département : {nom_dep}...")

    # On remplit le modèle avec le nom du département actuel
    query = QUERY_TEMPLATE.format(nom_dep=nom_dep)

    try:
        # On envoie la requête à l'API Overpass
        response = requests.post(OVERPASS_URL, data={'data': query}, timeout=200)

        # On vérifie si la requête a réussi (code 200 OK)
        response.raise_for_status()

        # On récupère le texte de la réponse (qui est au format CSV)
        csv_text = response.text

        # On sépare le texte en lignes
        lines = csv_text.strip().split('\n')

        # Si l'en-tête n'a pas encore été sauvegardé, on le fait.
        if not header_saved:
            all_csv_data.append(lines[0])  # Ajoute la ligne d'en-tête
            header_saved = True

        # On ajoute les lignes de données (tout sauf l'en-tête)
        # On vérifie qu'il y a bien des données (plus qu'une seule ligne d'en-tête)
        if len(lines) > 1:
            all_csv_data.extend(lines[1:])

        print(f"   ... Succès ! {len(lines) - 1} magasins trouvés.")

    except requests.exceptions.RequestException as e:
        # En cas d'erreur (timeout, etc.), on affiche un message et on continue
        print(f"erreur pour {nom_dep}: {e}")
        # On peut optionnellement ajouter le département à une liste d'échecs pour le relancer plus tard
        # failed_departments.append(dep_name)

    # Petite pause pour ne pas surcharger le serveur de l'API
    time.sleep(2)

print("\n----------------------------------------------------")
print("Toutes les requêtes sont terminées.")
print("Écriture du fichier final...")

# On assemble toutes les lignes CSV en un seul bloc de texte
final_csv_content = "\n".join(all_csv_data)

# On écrit le contenu dans un fichier. 'utf-8' est important pour les accents.
output_filename = "concurrents_leroy_merlin.csv"
with open(output_filename, "w", encoding="utf-8-sig") as f:
    f.write(final_csv_content)

print(f"\nFichier '{output_filename}' créé avec succès !")
print(f"Nombre total de magasins récupérés : {len(all_csv_data) - 1}")