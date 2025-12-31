import re
import json
import pandas as pd
from .config import csv_data_mag, json_maglist  # imports spécifiques pour les chemins de fichiers et répertoires

def pipeline(json_data): # fonction de nettoyage des données pour le scrapping magasin leroy merlin
    cleaned_data = [] # initialisation de la liste des données nettoyées

    for entry in json_data: # pour chaque entrée dans les données JSON
        raw_text = entry["nom"] # on récupère le nom du magasin
        url = entry["url"] # on récupère l'URL du magasin

        # Extraction des informations (téléphone et lignes d'adresse brutes)
        phone_match = re.search(r'\+33\s\d{1}\s\d{2}\s\d{2}\s\d{2}\s\d{2}', raw_text) # reconnaît un numéro du type +33 suivi de 1 chiffre espace et de 4 groupes de 2 chiffres séparés par un espace
        phone = phone_match.group() if phone_match else None # récupère le numéro de téléphone
        raw_text = re.sub(re.escape(phone), '', raw_text) if phone else raw_text # supprime le numéro de téléphone de la ligne d'adresse

        # Extraction du code postal et de la ville
        postal_city_match = re.search(r'((?:0[1-9]|[1-8]\d|9[0-8])\d{3})\s+([A-Za-zÀ-ÿ-\s]+)', raw_text) # récupère un code postal de 4 à 5 chiffres suivi d'un espace et d'une ville
        postal_code = postal_city_match.group(1) if postal_city_match else None # récupère le code postal
        city = postal_city_match.group(2) if postal_city_match else None # récupère la ville

        # Suppression du code postal et de la ville des lignes d'adresse
        if postal_code and city: # si on a récupéré le code postal et la ville
            raw_text = raw_text.replace(f"{postal_code} {city}", "").strip() # on supprime le code postal et la ville de la ligne d'adresse

        # Nettoyage de l'adresse
        address_parts = [part.strip() for part in raw_text.split("\n") if part.strip()] # on récupère les lignes d'adresse non vides
        if postal_code and city: # si on a récupéré le code postal et la ville
            address_parts = [part for part in address_parts if not part.startswith(postal_code) and not part.endswith(city)] # on supprime les lignes d'adresse qui contiennent le code postal ou la ville

        # Construction de l'adresse
        address = ", ".join(address_parts)

        # Suppression des sauts de ligne et espaces inutiles dans les champs texte
        address = " ".join(address.splitlines()).strip()  # Convertit les \n en espaces
        city = " ".join(city.splitlines()).strip() if city else None # Convertit les \n en espaces
        postal_code = postal_code.strip() if postal_code else None # Supprime les espaces inutiles
        phone = phone.strip() if phone else None # Supprime les espaces inutiles

        # Stockage des données nettoyées
        cleaned_data.append({
            "adresse": address,
            "code_postal": postal_code,
            "ville": city,
            "telephone": phone,
            "url": url
        })

    return cleaned_data

def clean_json_data(json_filepath): # fonction de nettoyage des données JSON pour le scrapping magasin leroy merlin
    # Charger les données JSON
    try :
        with open(json_filepath, "r", encoding="utf-8") as f: # Ouvre le fichier JSON en lecture
            data = json.load(f) # Charge les données JSON
    except :
        raise FileNotFoundError(f"erreur : Le fichier JSON '{json_filepath}' n'a pas été trouvé.")

    cleaned = pipeline(data) # Appel de la fonction pour nettoyer les données
    df = pd.DataFrame(cleaned) # Création d'un DataFrame à partir des données nettoyées

    # Exporter en CSV
    df.to_csv(csv_data_mag, index=False, encoding="utf-8", sep='|', lineterminator="\n") # Exporte les données nettoyées en CSV
    print("Données nettoyées et enregistrées dans data_magasins.csv") # Affiche un message de confirmation
    return csv_data_mag

# assigner un ID unique à chaque magasin présent dans les données nettoyées d'une liste de magasins au format JSON et générer un nouveau fichier JSON avec ces IDs
def assign_unique_ids_to_maglist(cleaned): # fonction pour assigner des IDs uniques aux magasins
    for idx, entry in enumerate(cleaned): # pour chaque entrée dans les données nettoyées
        entry["id_magasin"] = idx + 1  # Assigner un ID unique (commençant à 1)
    return cleaned

if __name__ == "__main__":
   clean_json_data(json_maglist)
   # écrire un csv avec les données nettoyées et les IDs uniques pour tester la fonction assign_unique_ids_to_maglist
   # pd.DataFrame(assign_unique_ids_to_maglist(cleaned=pipeline(json.load(open("/Users/pamelabonneau/Documents/git/global_projet_3w/scripts/data/2025-08-14_mags.json", "r", encoding="utf-8"))))).to_csv(
   #    "/scripts/data/data_magasins_new.csv", index=False, encoding="utf-8", sep='|', lineterminator="\n")