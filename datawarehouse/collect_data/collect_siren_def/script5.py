import pandas as pd
from pyproj import Transformer
import requests
import time
import re
import logging


# ce script transforme les données SIRET de l'INSEE pour extraire les établissements des grandes enseignes de bricolage


# cette fonction convertit les coordonnées Lambert 93 (EPSG:2154) en latitude et longitude (EPSG:4326)
def convert_lambert93_to_gps(x_lambert, y_lambert):
    if pd.isna(x_lambert) or pd.isna(y_lambert) or x_lambert == '' or y_lambert == '': return None, None
    try:
        transformer = Transformer.from_crs("EPSG:2154", "EPSG:4326", always_xy=False) # Crée un transformateur pour convertir les coordonnées Lambert 93 en GPS
        lat, lon = transformer.transform(float(x_lambert), float(y_lambert)) # Effectue la transformation des coordonnées
        return lat, lon # Retourne les coordonnées GPS (latitude, longitude)
    except (ValueError, TypeError):
        return None, None

# cette fonction interroge l'API Adresse du gouvernement pour trouver les coordonnées d'une adresse (car certaines adresses n'ont pas de coordonnées Lambert)
def geocode_address(address):
    api_url = f"https://api-adresse.data.gouv.fr/search/?q={address}" # Prépare l'URL de l'API avec l'adresse à géocoder
    try:
        response = requests.get(api_url, timeout=10) # Effectue une requête GET à l'API avec un délai d'attente de 10 secondes
        response.raise_for_status() # Vérifie si la requête a réussi (code de statut HTTP 200)
        data = response.json() # Convertit la réponse JSON en dictionnaire Python
        if data.get('features'): # Vérifie si des résultats ont été trouvés
            feature = data['features'][0] # Prend le premier résultat de la liste des features
            if feature.get('geometry') and feature['geometry'].get('coordinates'): # Vérifie si la géométrie et les coordonnées existent
                coords = feature['geometry']['coordinates'] # Récupère les coordonnées (longitude, latitude)
                if isinstance(coords, list) and len(coords) == 2: # Vérifie que les coordonnées sont une liste de deux éléments
                    longitude, latitude = coords[0], coords[1] # Assigne la longitude et la latitude
                    print(f"  -> Coordonnées trouvées pour '{address[:50]}...'") # Affiche un message indiquant que les coordonnées ont été trouvées
                    return latitude, longitude # Retourne la latitude et la longitude
    except requests.exceptions.RequestException as e: # Gère les exceptions liées à la requête HTTP
        logging.info(f"  -> Erreur API pour l'adresse '{address[:50]}...': {e}") # Affiche un message d'erreur si l'API ne répond pas ou si une erreur se produit
    logging.info(f"  -> Coordonnées non trouvées pour '{address[:50]}...'") # Affiche un message indiquant que les coordonnées n'ont pas été trouvées
    return None, None